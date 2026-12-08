"""Tests du contrat de modele/.githooks/verrou_poste.py hors critères V (registre/0033, point 1).

Dossier des places, place prise et rendue, code de main, commande arrêtée avec son lanceur,
dossier inutilisable, caractères de contrôle, dépôt par défaut d'un worktree. Aides communes :
outils/test_verrou_poste.py. Lancement des deux fichiers :
python -m unittest outils/test_verrou_poste.py outils/test_verrou_poste_contrat.py -v
"""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_verrou_poste as commun  # noqa: E402

verrou_poste = commun.verrou_poste
HorlogeFactice = commun.HorlogeFactice


class Dossier(unittest.TestCase):
    """Point 1.2 : dossier des places du compte, remplacé par VIBE_PLACES."""

    def test_dossier_places_variable_puis_defaut(self):
        self.assertEqual(verrou_poste.dossier_places({"VIBE_PLACES": "ailleurs"}), Path("ailleurs"))
        self.assertEqual(verrou_poste.dossier_places({}),
                         Path.home() / ".config" / "vibe-coding" / "places")
        with mock.patch.dict(os.environ, {"VIBE_PLACES": "par-environ"}):
            self.assertEqual(verrou_poste.dossier_places(), Path("par-environ"))


class Contrat(commun.Places):
    """Place prise et rendue, code de main, sortie sans place."""

    def prendre(self, depot):
        """Place prise dans le processus du test, rendue au nettoyage même si le test échoue."""
        horloge = HorlogeFactice(pas_fixe=1.0, appels_max=100)
        try:
            place = verrou_poste.prendre_place(Path(self.places), depot, "essai",
                                               horloge=horloge, dormir=horloge.dormir,
                                               attente_max=5, sortie=io.StringIO())
        except verrou_poste.PlaceNonObtenue:
            self.fail("place non obtenue par " + depot)
        self.addCleanup(place.rendre)
        return place

    def executer(self, commande, env=None):
        try:
            return subprocess.run(commande, env=self.env if env is None else env,
                                  stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=commun.ECHEANCE)
        except subprocess.TimeoutExpired:
            self.fail("verrou_poste.py ne finit pas en %s s" % commun.ECHEANCE)

    def test_contrat_prendre_place_ecrit_qui_et_rendre_libere(self):
        place = self.prendre("depot-seul")
        self.assertEqual(place.numero, 1)
        with open(os.path.join(self.places, "place-1.qui"), encoding="utf-8") as f:
            contenu = f.read()
        for attendu in ("depot-seul", "essai", str(os.getpid())):
            self.assertIn(attendu, contenu)
        self.assertRegex(contenu, commun.HEURE)
        place.rendre()
        self.assertEqual(self.prendre("depot-seul").numero, 1)

    def test_contrat_main_rend_le_code_de_la_commande(self):
        # Ligne de commande réelle, en sous-processus : sous POSIX, main remplace son processus
        # par la commande (exec), ce qui ne peut pas se faire dans le processus du test.
        resultat = self.executer([sys.executable, commun.SCRIPT, "--depot", "depot-code", "--",
                                  sys.executable, "-c", "import sys; sys.exit(3)"])
        self.assertEqual(resultat.returncode, 3, "stderr :\n" + resultat.stderr)
        self.assertEqual(self.prendre("depot-suivant").numero, 1,
                         "place non rendue après la fin de la commande")

    def test_contrat_commande_recoit_place_et_attente_dans_son_environnement(self):
        # Point 1, intégration : ./verifier lit VERROU_POSTE_PLACE (place déjà tenue) et
        # VERROU_POSTE_ATTENTE (secondes attendues, pour le journal des mesures).
        temoin = os.path.join(self.signaux, "environnement.txt")
        ecrire = ("import os; open(%r, 'w', encoding='utf-8').write("
                  "os.environ.get('VERROU_POSTE_PLACE', '<absente>') + '\\n' + "
                  "os.environ.get('VERROU_POSTE_ATTENTE', '<absente>'))" % temoin)
        resultat = self.executer([sys.executable, commun.SCRIPT, "--depot", "depot-env", "--",
                                  sys.executable, "-c", ecrire])
        self.assertEqual(resultat.returncode, 0, "stderr :\n" + resultat.stderr)
        with open(temoin, encoding="utf-8") as f:
            place, attente = f.read().split("\n")
        self.assertEqual(place, "1/1")
        self.assertRegex(attente, r"^[0-9]+$")

    def test_contrat_main_sans_commande_code_2(self):
        for argv in (["--depot", "x"], ["--depot", "x", "--"]):
            with self.subTest(argv=argv):
                with contextlib.redirect_stderr(io.StringIO()), \
                        contextlib.redirect_stdout(io.StringIO()):
                    try:
                        code = verrou_poste.main(argv, environ={"VIBE_PLACES": self.places})
                    except SystemExit as sortie:
                        code = sortie.code
                self.assertEqual(code, 2)

    def test_contrat_dossier_des_places_inutilisable_place_non_obtenue(self):
        fichier = os.path.join(self.signaux, "pas-un-dossier")
        open(fichier, "w").close()
        temoin = os.path.join(self.signaux, "commande-lancee")
        resultat = self.executer(
            [sys.executable, commun.SCRIPT, "--depot", "depot-x", "--",
             sys.executable, "-c", "open(%r, 'w').close()" % temoin],
            env=dict(self.env, VIBE_PLACES=fichier))
        self.assertEqual(resultat.returncode, verrou_poste.CODE_PLACE_NON_OBTENUE,
                         "stderr :\n" + resultat.stderr)
        self.assertNotIn("Traceback", resultat.stderr)
        self.assertIn("place non obtenue", resultat.stderr)
        self.assertTrue(fichier in resultat.stderr or os.path.realpath(fichier) in resultat.stderr,
                        "stderr sans le chemin %s :\n%s" % (fichier, resultat.stderr))
        self.assertFalse(os.path.exists(temoin), "la commande a été lancée sans place")


class Occupant(commun.Places):
    """Commande arrêtée avec son lanceur, nom de l'occupant dans le message d'attente."""

    def test_contrat_premier_tue_sa_commande_s_arrete(self):
        # La commande enfant hérite du tube stdout du premier : fin de fichier = plus d'écrivain vivant.
        premier = self.lancer("a", depot="depot-tue", mode="verification")
        self.attendre_pret("a", premier)
        premier.kill()
        self.assertTrue(self.fins_de_fichier["a"].wait(timeout=5),
                        "la commande du premier vit encore 5 s après sa mort (tube stdout ouvert)")

    def test_contrat_place_libre_aucun_descendant_vivant(self):
        # La commande du premier lance un petit-enfant qui hérite du tube stdout et attend fin-petit.
        premier = self.lancer("a", depot="depot-tue", mode="verification", petit=commun.PETIT)
        self.attendre_pret("a", premier)
        second = self.lancer("b", depot="depot-survivant", mode="verification")
        self.attendre_attente("b", second)
        premier.kill()
        if os.name == "nt":
            # Le job tue le petit-enfant avec le lanceur, avant tout signal de fin.
            self.assertTrue(self.fins_de_fichier["a"].wait(timeout=5),
                            "le petit-enfant du premier vit encore 5 s après sa mort")
        self.finir(commun.PETIT)
        self.attendre_pret("b", second)
        self.assertTrue(self.fins_de_fichier["a"].is_set(),
                        "place obtenue par le second alors qu'un descendant du premier vit encore")

    def test_contrat_caracteres_de_controle_du_depot_assainis(self):
        premier = self.lancer("a", depot="a\tb\x1b[31m", mode="verification")
        self.attendre_pret("a", premier)
        second = self.lancer("b", depot="depot-second", mode="verification")
        self.attendre_attente("b", second)
        message = self.erreur("b")
        self.assertNotIn("\t", message)
        self.assertNotIn("\x1b", message)
        self.assertIn("a?b?[31m", message)

    def test_contrat_depot_par_defaut_d_un_worktree_nomme_le_depot_principal(self):
        principal = self.depot_git("depot-principal-")
        self.git(principal, "commit", "-q", "--allow-empty", "-m", "Base.")
        arbre = tempfile.mkdtemp(prefix="arbre-")
        self.jetables.insert(0, arbre)  # supprimé après l'arrêt des processus, avant le principal
        self.git(principal, "worktree", "add", "-q", "--detach", arbre)
        premier = self.lancer("a", cwd=arbre)
        self.attendre_pret("a", premier)
        second = self.lancer("b", depot="depot-second", mode="verification")
        self.attendre_attente("b", second)
        message = self.erreur("b")
        self.assertIn("tenue par " + os.path.basename(principal), message)
        self.assertNotIn(os.path.basename(arbre), message)


if __name__ == "__main__":
    unittest.main()
