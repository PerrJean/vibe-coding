"""Tests de modele/.githooks/verrou_poste.py (registre/0033, point 1, critères V1 à V4, V10, V11).

Chaque test a son dossier de places jetable, passé par VIBE_PLACES. Un processus qui tient une
place lance une commande enfant qui crée pret-<nom>, puis attend fin-<nom> : le test attend des
conditions, jamais une durée. Les aides communes (Places, HorlogeFactice) servent aussi à
outils/test_verrou_poste_contrat.py. Lancement des deux fichiers :
python -m unittest outils/test_verrou_poste.py outils/test_verrou_poste_contrat.py -v
"""
import contextlib
import importlib
import io
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

# VERROU_POSTE_SCRIPT désigne une autre copie du script, pour vérifier qu'un test rougit.
SCRIPT = os.path.abspath(os.environ.get("VERROU_POSTE_SCRIPT") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), os.pardir, "modele", ".githooks", "verrou_poste.py"))
sys.path.insert(0, os.path.dirname(SCRIPT))
verrou_poste = importlib.import_module(os.path.splitext(os.path.basename(SCRIPT))[0])

ECHEANCE = 10.0          # échéance de sécurité d'une attente de condition, en secondes
SONDAGE = 0.01           # pas de sondage d'une condition
HEURE = re.compile(r"\b\d{2}:\d{2}:\d{2}\b")

VARIABLES_GIT_RETIREES = (
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_PREFIX",
)

# Commande enfant : crée pret-<nom>, attend fin-<nom> (60 s au plus, pour ne laisser aucun orphelin).
# Avec un troisième argument <petit>, lance d'abord un petit-enfant (python -c, stdout hérité) qui
# attend fin-<petit>.
ENFANT = '''import os, subprocess, sys, time
ATTENDRE = """import os, sys, time
limite = time.monotonic() + 60
while not os.path.exists(sys.argv[1]) and time.monotonic() < limite:
    time.sleep(0.02)
"""
dossier, nom = sys.argv[1], sys.argv[2]
if len(sys.argv) > 3:
    subprocess.Popen([sys.executable, "-c", ATTENDRE, os.path.join(dossier, "fin-" + sys.argv[3])])
open(os.path.join(dossier, "pret-" + nom), "w").close()
fin = os.path.join(dossier, "fin-" + nom)
limite = time.monotonic() + 60
while not os.path.exists(fin) and time.monotonic() < limite:
    time.sleep(0.02)
'''
PETIT = "petit"          # nom du petit-enfant, débloqué par fin-petit au nettoyage


def rendre_inscriptible(fonction, chemin, _erreur):
    os.chmod(chemin, stat.S_IWRITE | stat.S_IREAD)
    fonction(chemin)


def supprimer(dossier):
    """Supprime un dossier ; un petit-enfant orphelin peut tenir un fichier quelques instants."""
    limite = time.monotonic() + 5
    while True:
        try:
            if sys.version_info >= (3, 12):
                shutil.rmtree(dossier, onexc=rendre_inscriptible)
            else:
                shutil.rmtree(dossier, onerror=rendre_inscriptible)
            return
        except FileNotFoundError:
            return
        except OSError:
            if time.monotonic() > limite:
                raise
            time.sleep(0.05)


class HorlogeFactice:
    """Horloge que seul dormir avance ; aucune vraie attente."""

    def __init__(self, pas_fixe=None, appels_max=100000):
        self.instant = 5000.0
        self.pas_fixe = pas_fixe
        self.appels_max = appels_max
        self.durees = []

    def __call__(self):
        return self.instant

    def dormir(self, duree):
        self.durees.append(duree)
        if len(self.durees) > self.appels_max:
            raise AssertionError("plus de %d appels à dormir : l'horloge factice est ignorée"
                                 % self.appels_max)
        self.instant += self.pas_fixe if self.pas_fixe is not None else duree


class Places(unittest.TestCase):
    """Dossier de places jetable, processus lancés par la ligne de commande réelle."""

    def setUp(self):
        self.places = tempfile.mkdtemp(prefix="places-")
        self.addCleanup(supprimer, self.places)
        self.signaux = tempfile.mkdtemp(prefix="signaux-")
        self.addCleanup(supprimer, self.signaux)
        self.enfant = os.path.join(self.signaux, "enfant.py")
        with open(self.enfant, "w", encoding="utf-8") as f:
            f.write(ENFANT)
        self.env = {k: v for k, v in os.environ.items() if k not in VARIABLES_GIT_RETIREES}
        self.env.update({verrou_poste.VARIABLE_DOSSIER: self.places, "PYTHONIOENCODING": "utf-8"})
        self.lances = []
        self.lecteurs = []
        self.fins_de_fichier = {}
        # Dossiers de travail des processus (dépôts jetables) : supprimés après terminer.
        self.jetables = []
        self.addCleanup(self.supprimer_jetables)
        self.addCleanup(self.terminer)

    def supprimer_jetables(self):
        for dossier in self.jetables:
            supprimer(dossier)

    def terminer(self):
        """fin-* pour tous, attente des processus, puis de la fin de leur stdout (commandes comprises)."""
        for nom in [nom for nom, _ in self.lances] + [PETIT]:
            open(os.path.join(self.signaux, "fin-" + nom), "w").close()
        for _, processus in self.lances:
            try:
                processus.wait(timeout=5)
            except subprocess.TimeoutExpired:
                processus.kill()
                processus.wait(timeout=5)
        for fil, processus in self.lecteurs:
            fil.join(timeout=5)
            # Un tube dont la lecture bloque encore n'est pas fermé : close attendrait le fil.
            if not fil.is_alive():
                processus.stdout.close()

    def lire_jusqu_a_la_fin(self, nom, processus):
        """Lit le stdout du processus dans un fil ; l'événement marque la fin de fichier."""
        fin_de_fichier = threading.Event()

        def lire():
            try:
                processus.stdout.read()
            except (OSError, ValueError):
                return
            fin_de_fichier.set()

        fil = threading.Thread(target=lire, daemon=True)
        fil.start()
        self.lecteurs.append((fil, processus))
        self.fins_de_fichier[nom] = fin_de_fichier

    def ecrire_places(self, contenu):
        with open(os.path.join(self.places, "places"), "w", encoding="utf-8", newline="") as f:
            f.write(contenu)

    def lancer(self, nom, depot=None, mode=None, cwd=None, petit=None):
        """Ligne de commande réelle ; stdout en tube, hérité par la commande : sa fin de fichier
        dit que le processus et sa commande sont morts."""
        commande = [sys.executable, SCRIPT]
        if depot is not None:
            commande += ["--depot", depot]
        if mode is not None:
            commande += ["--mode", mode]
        commande += ["--", sys.executable, self.enfant, self.signaux, nom]
        if petit is not None:
            commande.append(petit)
        with open(self.chemin_erreur(nom), "wb") as erreur:
            processus = subprocess.Popen(commande, cwd=cwd, env=self.env, stdin=subprocess.DEVNULL,
                                         stdout=subprocess.PIPE, stderr=erreur)
        self.lances.append((nom, processus))
        self.lire_jusqu_a_la_fin(nom, processus)
        return processus

    def chemin_erreur(self, nom):
        return os.path.join(self.signaux, "stderr-" + nom + ".txt")

    def erreur(self, nom):
        with open(self.chemin_erreur(nom), "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    def pret(self, nom):
        return os.path.exists(os.path.join(self.signaux, "pret-" + nom))

    def finir(self, nom):
        open(os.path.join(self.signaux, "fin-" + nom), "w").close()

    def attendre(self, condition, quoi, nom, processus):
        """Sonde condition jusqu'à ECHEANCE ; échoue tout de suite si le processus s'arrête."""
        limite = time.monotonic() + ECHEANCE
        while not condition():
            if processus.poll() is not None and not condition():
                self.fail("%s : processus %s arrêté (code %s) avant ; stderr :\n%s"
                          % (quoi, nom, processus.returncode, self.erreur(nom)))
            if time.monotonic() > limite:
                self.fail("%s : échéance de %s s passée ; stderr de %s :\n%s"
                          % (quoi, ECHEANCE, nom, self.erreur(nom)))
            time.sleep(SONDAGE)

    def attendre_pret(self, nom, processus):
        self.attendre(lambda: self.pret(nom), "place tenue par " + nom, nom, processus)

    def attendre_attente(self, nom, processus):
        self.attendre(lambda: "tenue par" in self.erreur(nom), nom + " en attente", nom, processus)

    def git(self, dossier, *args):
        commande = ["git", "-c", "core.hooksPath=" + os.path.join(self.signaux, "hooks-vides"),
                    "-c", "commit.gpgsign=false"] + list(args)
        env = dict(self.env, GIT_AUTHOR_NAME="Essai", GIT_AUTHOR_EMAIL="essai",
                   GIT_COMMITTER_NAME="Essai", GIT_COMMITTER_EMAIL="essai")
        resultat = subprocess.run(commande, cwd=dossier, env=env, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace")
        if resultat.returncode != 0:
            self.fail("git %s : %s%s" % (" ".join(args), resultat.stdout, resultat.stderr))

    def depot_git(self, prefixe):
        """Dépôt git jetable, supprimé après l'arrêt des processus."""
        dossier = tempfile.mkdtemp(prefix=prefixe)
        self.jetables.append(dossier)
        self.git(dossier, "init", "-q")
        return dossier

    def attendre_fin(self, nom, processus, code=0):
        try:
            processus.wait(timeout=ECHEANCE)
        except subprocess.TimeoutExpired:
            self.fail("%s ne finit pas ; stderr :\n%s" % (nom, self.erreur(nom)))
        self.assertEqual(processus.returncode, code, "stderr de %s :\n%s" % (nom, self.erreur(nom)))


class Attente(Places):
    """V1, V2, V3 : une place, prise, attendue, rendue, relâchée par la mort du processus."""

    def test_v1_le_second_attend_puis_obtient_la_place_rendue(self):
        premier = self.lancer("a", depot="depot-premier", mode="verification")
        self.attendre_pret("a", premier)
        qui = os.path.join(self.places, "place-1.qui")
        self.assertTrue(os.path.exists(qui), "place-1.qui absent pendant que la place est tenue")
        with open(qui, encoding="utf-8", errors="replace") as f:
            contenu = f.read()
        self.assertIn("depot-premier", contenu)
        self.assertIn("verification", contenu)
        self.assertRegex(contenu, HEURE)

        second = self.lancer("b", depot="depot-second", mode="verification")
        self.attendre_attente("b", second)
        message = self.erreur("b")
        self.assertIn("tenue par depot-premier", message)
        self.assertIn("verification", message)
        self.assertRegex(message, HEURE)
        self.assertFalse(self.pret("b"), "le second tient la place alors qu'elle est prise")

        self.finir("a")
        self.attendre_fin("a", premier)
        self.attendre_pret("b", second)
        self.finir("b")
        self.attendre_fin("b", second)

    def test_v2_premier_tue_le_second_obtient_la_place_en_moins_d_une_seconde(self):
        premier = self.lancer("a", depot="depot-tue", mode="verification")
        self.attendre_pret("a", premier)
        second = self.lancer("b", depot="depot-survivant", mode="verification")
        self.attendre_attente("b", second)
        self.assertFalse(self.pret("b"))

        premier.kill()
        debut = time.monotonic()
        self.attendre_pret("b", second)
        duree = time.monotonic() - debut
        self.assertLess(duree, 1.0, "place obtenue %.2f s après la mort du premier" % duree)
        self.finir("b")
        self.attendre_fin("b", second)

    def test_v3_deux_places_deux_tiennent_le_troisieme_attend(self):
        self.ecrire_places("2\n")
        a = self.lancer("a", depot="depot-a", mode="verification")
        b = self.lancer("b", depot="depot-b", mode="verification")
        self.attendre_pret("a", a)
        self.attendre_pret("b", b)
        c = self.lancer("c", depot="depot-c", mode="verification")
        self.attendre_attente("c", c)
        message = self.erreur("c")
        self.assertIn("tenue par depot-a", message)
        self.assertIn("tenue par depot-b", message)
        self.assertFalse(self.pret("c"), "le troisième tient une place alors que les deux sont prises")

        self.finir("a")
        self.attendre_fin("a", a)
        self.attendre_pret("c", c)


class NombreDePlaces(Places):
    """V11 : le fichier places du dossier des places, commun au poste."""

    def chemin_places(self):
        return os.path.join(self.places, "places")

    def test_v11_fichier_places_absent_une_place_sans_avertissement(self):
        sortie = io.StringIO()
        self.assertEqual(verrou_poste.lire_places(Path(self.places), sortie=sortie), 1)
        self.assertEqual(sortie.getvalue(), "")

    def test_v11_fichier_places_lisible(self):
        # Octets écrits tels quels ; le dernier commence par la BOM qu'écrit PowerShell 5.1.
        for contenu, attendu in ((b"2", 2), (b" 2 \n", 2), (b"1\r\n", 1), (b"3", 3),
                                 (b"\xef\xbb\xbf2\r\n", 2)):
            with self.subTest(contenu=contenu):
                Path(self.chemin_places()).write_bytes(contenu)
                sortie = io.StringIO()
                self.assertEqual(verrou_poste.lire_places(Path(self.places), sortie=sortie), attendu)
                self.assertEqual(sortie.getvalue(), "")

    def test_v11_contenu_illisible_une_place_et_avertissement_qui_nomme_le_fichier(self):
        chemin = self.chemin_places()
        for contenu in ("abc", "0", "", "-1", "2.5"):
            with self.subTest(contenu=contenu):
                self.ecrire_places(contenu)
                sortie = io.StringIO()
                self.assertEqual(verrou_poste.lire_places(Path(self.places), sortie=sortie), 1)
                avertissement = sortie.getvalue()
                self.assertTrue(chemin in avertissement or os.path.realpath(chemin) in avertissement,
                                "avertissement sans le chemin %s :\n%s" % (chemin, avertissement))

    def test_v11_avertissement_sur_stderr_par_defaut(self):
        self.ecrire_places("abc")
        erreur = io.StringIO()
        with contextlib.redirect_stderr(erreur):
            self.assertEqual(verrou_poste.lire_places(Path(self.places)), 1)
        self.assertIn("places", erreur.getvalue())

    def test_v11_deux_places_deux_depots_git_le_troisieme_attend_et_nomme_les_deux(self):
        self.ecrire_places("2")
        depot_a = self.depot_git("depot-a-")
        depot_b = self.depot_git("depot-b-")
        a = self.lancer("a", cwd=depot_a)
        b = self.lancer("b", cwd=depot_b)
        self.attendre_pret("a", a)
        self.attendre_pret("b", b)
        c = self.lancer("c", depot="depot-c", mode="verification")
        self.attendre_attente("c", c)
        message = self.erreur("c")
        self.assertIn("tenue par " + os.path.basename(depot_a), message)
        self.assertIn("tenue par " + os.path.basename(depot_b), message)
        self.assertIn("commande", message, "mode par défaut absent du message")
        self.assertFalse(self.pret("c"))


class AttenteMaximale(Places):
    """V4 : attente maximale dépassée, horloge injectée."""

    def tenir(self):
        tenant = self.lancer("tenant", depot="depot-tenant", mode="verification")
        self.attendre_pret("tenant", tenant)

    def test_v4_main_rend_place_non_obtenue_code_distinct(self):
        self.assertNotIn(verrou_poste.CODE_PLACE_NON_OBTENUE, (0, 1, 2))
        self.tenir()
        horloge = HorlogeFactice(pas_fixe=1.0)
        temoin = os.path.join(self.signaux, "commande-lancee")
        argv = ["--depot", "depot-attendant", "--mode", "essai", "--", sys.executable, "-c",
                "open(%r, 'w').close()" % temoin]
        erreur = io.StringIO()
        with contextlib.redirect_stderr(erreur), \
                mock.patch.object(verrou_poste.time, "sleep",
                                  side_effect=AssertionError("vraie attente")):
            code = verrou_poste.main(argv, environ={"VIBE_PLACES": self.places},
                                     horloge=horloge, dormir=horloge.dormir)
        self.assertEqual(code, verrou_poste.CODE_PLACE_NON_OBTENUE, "stderr :\n" + erreur.getvalue())
        self.assertIn("place non obtenue", erreur.getvalue())
        self.assertIn("tenue par depot-tenant", erreur.getvalue())
        self.assertFalse(os.path.exists(temoin), "la commande a été lancée sans place")

    def test_v4_rythme_message_toutes_les_30_s_puis_place_non_obtenue(self):
        self.tenir()
        horloge = HorlogeFactice()
        sortie = io.StringIO()
        with mock.patch.object(verrou_poste.time, "sleep",
                               side_effect=AssertionError("vraie attente")):
            with self.assertRaises(verrou_poste.PlaceNonObtenue):
                verrou_poste.prendre_place(Path(self.places), "depot-attendant", "essai",
                                           horloge=horloge, dormir=horloge.dormir,
                                           attente_max=1800, sortie=sortie)
        messages = sortie.getvalue().count("tenue par depot-tenant")
        self.assertGreaterEqual(messages, 59, sortie.getvalue()[-500:])
        self.assertLessEqual(messages, 62, sortie.getvalue()[-500:])
        self.assertTrue(horloge.durees, "dormir jamais appelé")
        self.assertTrue(all(0 < d <= verrou_poste.INTERVALLE_ESSAI for d in horloge.durees),
                        "durées passées à dormir : %s" % sorted(set(horloge.durees))[:10])
        self.assertGreaterEqual(horloge.instant - 5000.0, 1800)

    def test_v4_attente_max_90_respectee(self):
        self.tenir()
        horloge = HorlogeFactice()
        sortie = io.StringIO()
        with mock.patch.object(verrou_poste.time, "sleep",
                               side_effect=AssertionError("vraie attente")):
            with self.assertRaises(verrou_poste.PlaceNonObtenue):
                verrou_poste.prendre_place(Path(self.places), "depot-attendant", "essai",
                                           horloge=horloge, dormir=horloge.dormir,
                                           attente_max=90, sortie=sortie)
        ecoule = horloge.instant - 5000.0
        self.assertGreaterEqual(ecoule, 90)
        self.assertLessEqual(ecoule, 90 + verrou_poste.INTERVALLE_ESSAI + 1e-6)
        messages = sortie.getvalue().count("tenue par depot-tenant")
        self.assertGreaterEqual(messages, 3, sortie.getvalue())
        self.assertLessEqual(messages, 5, sortie.getvalue())


if __name__ == "__main__":
    unittest.main()
