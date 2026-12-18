"""Tests de outils/chemins_ci.py (registre/0038, partie (a), critères 1 à 5).

Le script dit quels groupes de contrôles la CI doit jouer, d'après les fichiers changés :
`bancs` (./verifier et crochets du modèle) et `ecrans` (essais Playwright de construire-ecran).
Chaque test d'intégration crée un dépôt git jetable, y committe des fichiers, puis lance le
script dans ce dépôt. Lancement : python -m unittest outils/test_chemins_ci.py
"""
import importlib.util
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

# CHEMINS_CI_SCRIPT désigne une autre copie du script, pour vérifier qu'un test rougit.
SCRIPT = os.environ.get("CHEMINS_CI_SCRIPT") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "chemins_ci.py")

NUL = "0" * 40
INCONNU = "1234567890abcdef1234567890abcdef12345678"
TOUT = {"bancs": True, "ecrans": True}
RIEN = {"bancs": False, "ecrans": False}

VARIABLES_GIT_RETIREES = (
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_PREFIX",
)


def environnement():
    env = {k: v for k, v in os.environ.items() if k not in VARIABLES_GIT_RETIREES}
    env.update({
        "GIT_AUTHOR_NAME": "Essai",
        "GIT_AUTHOR_EMAIL": "essai",
        "GIT_COMMITTER_NAME": "Essai",
        "GIT_COMMITTER_EMAIL": "essai",
        "PYTHONIOENCODING": "utf-8",
    })
    return env


def rendre_inscriptible(fonction, chemin, _erreur):
    os.chmod(chemin, stat.S_IWRITE | stat.S_IREAD)
    fonction(chemin)


def supprimer(dossier):
    if sys.version_info >= (3, 12):
        shutil.rmtree(dossier, onexc=rendre_inscriptible)
    else:
        shutil.rmtree(dossier, onerror=rendre_inscriptible)


def charger_module():
    """Charge outils/chemins_ci.py depuis son chemin ; échoue tant qu'il n'existe pas."""
    spec = importlib.util.spec_from_file_location("chemins_ci", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Groupes(unittest.TestCase):
    """Critère 2 : fichiers → groupes, par la fonction pure groupes()."""

    def verifier(self, chemins, attendu):
        groupes = charger_module().groupes
        for chemin in chemins:
            with self.subTest(chemin=chemin):
                self.assertEqual(groupes([chemin]), attendu)

    def test_bancs(self):
        self.verifier([
            "modele/x",
            "modele/sous/dossier/verifier",
            "outils/tester_verifier.sh",
            "outils/tester_verifier_modules.sh",
            "outils/tester_crochets.sh",
            "outils/tester_crochets_plage.sh",
            "outils/crochets_commun.sh",
            ".githooks/pre-push",
        ], {"bancs": True, "ecrans": False})

    def test_ecrans(self):
        self.verifier([
            "global/skills/construire-ecran/evals/x.mjs",
            "global/skills/construire-ecran/SKILL.md",
        ], {"bancs": False, "ecrans": True})

    def test_les_deux(self):
        self.verifier([
            ".github/workflows/x.yml",
            "outils/chemins_ci.py",
        ], TOUT)

    def test_aucun(self):
        self.verifier([
            "registre/0038-controles-proportionnes.md",
            "guide/outillage.md",
            "README.md",
            "CHANGELOG.md",
            "global/skills/chantier/SKILL.md",
            "global/skills/revue-ecran/SKILL.md",
            "outils/lire_projets.py",
            "outils/tester_installateur.sh",
        ], RIEN)

    def test_liste_vide(self):
        self.assertEqual(charger_module().groupes([]), RIEN)

    def test_union_de_plusieurs_fichiers(self):
        groupes = charger_module().groupes
        self.assertEqual(groupes(["README.md", "modele/x"]), {"bancs": True, "ecrans": False})
        self.assertEqual(groupes(["modele/x", "global/skills/construire-ecran/evals/x.mjs"]),
                         TOUT)


class DepotJetable(unittest.TestCase):
    """Dépôt git jetable et aides communes."""

    def setUp(self):
        self.depot = tempfile.mkdtemp(prefix="chemins-ci-")
        self.addCleanup(supprimer, self.depot)
        self.hooks_vides = tempfile.mkdtemp(prefix="hooks-vides-")
        self.addCleanup(supprimer, self.hooks_vides)
        self.env = environnement()
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        commande = ["git", "-c", "core.hooksPath=" + self.hooks_vides,
                    "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false"] + list(args)
        resultat = subprocess.run(commande, cwd=self.depot, env=self.env,
                                  capture_output=True, text=True, encoding="utf-8")
        if resultat.returncode != 0:
            self.fail("git %s : %s%s" % (" ".join(args), resultat.stdout, resultat.stderr))
        return resultat.stdout.strip()

    def ecrire(self, chemin, contenu="Contenu.\n"):
        complet = os.path.join(self.depot, *chemin.split("/"))
        os.makedirs(os.path.dirname(complet), exist_ok=True)
        with open(complet, "w", encoding="utf-8", newline="\n") as f:
            f.write(contenu)

    def commit(self, *chemins, message="Étape."):
        """Écrit chaque chemin (contenu nouveau) puis committe ; rend le sha."""
        for chemin in chemins:
            self.ecrire(chemin, "Contenu de %s, %s.\n" % (chemin, message))
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD")

    def base(self):
        """Commit de base : un peu de chaque groupe, pour que les diffs aient un point de départ."""
        return self.commit("README.md", "modele/a.txt", "registre/0001.md",
                           "global/skills/construire-ecran/SKILL.md", message="Base.")

    def principale(self, sha):
        """Référence de la branche principale, comme après un checkout de la CI."""
        self.git("update-ref", "refs/remotes/origin/main", sha)

    def lancer(self, *args, cwd=None):
        resultat = subprocess.run([sys.executable, SCRIPT] + list(args),
                                  cwd=cwd or self.depot, env=self.env, capture_output=True,
                                  text=True, encoding="utf-8", errors="replace")
        return resultat.returncode, resultat.stdout, resultat.stderr

    def sortie(self, *args, cwd=None):
        """Lance le script, vérifie le critère 1 (forme, code 0) et rend les groupes lus."""
        code, sortie, erreur = self.lancer(*args, cwd=cwd)
        self.assertEqual(code, 0, "code %d ; sortie : %s ; erreur : %s" % (code, sortie, erreur))
        for champ in ("base :", "fichiers :", "raison :"):
            self.assertIn(champ, erreur, "erreur standard sans %r : %r" % (champ, erreur))
        self.erreur = erreur
        lignes = sortie.splitlines()
        self.assertEqual(len(lignes), 2, "deux lignes attendues : %r" % sortie)
        self.assertRegex(lignes[0], r"^bancs=(true|false)$")
        self.assertRegex(lignes[1], r"^ecrans=(true|false)$")
        return {"bancs": lignes[0].endswith("=true"), "ecrans": lignes[1].endswith("=true")}


class Forme(DepotJetable):
    """Critère 1 : deux lignes sur la sortie standard, explication sur l'erreur, code 0."""

    def test_deux_lignes_et_code_zero(self):
        avant = self.base()
        self.commit("registre/0002.md")
        self.sortie("--evenement", "push", "--ref", "refs/heads/main", "--avant", avant)


class EnvoiSurMain(DepotJetable):
    """Critère 3 : envoi sur main → avant..HEAD ; tout si avant est nul ou inconnu."""

    def test_texte_seul_ne_joue_rien(self):
        avant = self.base()
        self.commit("registre/0002.md", "guide/page.md")
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/heads/main",
                                     "--avant", avant), RIEN)

    def test_modele_joue_les_bancs(self):
        avant = self.base()
        self.commit("modele/a.txt")
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/heads/main",
                                     "--avant", avant), {"bancs": True, "ecrans": False})

    def test_seul_le_diff_de_l_envoi_compte(self):
        self.base()
        self.commit("modele/a.txt")
        avant = self.commit("README.md")
        self.commit("registre/0002.md")
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/heads/main",
                                     "--avant", avant), RIEN)

    def test_workflow_joue_tout(self):
        avant = self.base()
        self.commit(".github/workflows/x.yml")
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/heads/main",
                                     "--avant", avant), TOUT)

    def test_avant_nul_joue_tout(self):
        self.base()
        self.commit("registre/0002.md")
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/heads/main",
                                     "--avant", NUL), TOUT)
        self.assertIn("::warning::", self.erreur)

    def test_avant_inconnu_joue_tout(self):
        self.base()
        self.commit("registre/0002.md")
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/heads/main",
                                     "--avant", INCONNU), TOUT)


class EnvoiSurBranche(DepotJetable):
    """Critère 3 : envoi sur une autre branche → merge-base principale HEAD ; tout sans elle."""

    def test_diff_depuis_la_principale_pas_depuis_le_dernier_envoi(self):
        self.principale(self.base())
        self.git("switch", "-q", "-c", "chantier/x")
        dernier_envoi = self.commit("modele/a.txt", message="Modèle.")
        self.commit("registre/0002.md", message="Texte seul.")
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/heads/chantier/x",
                                     "--avant", dernier_envoi),
                         {"bancs": True, "ecrans": False})

    def test_texte_seul_depuis_la_principale_ne_joue_rien(self):
        self.principale(self.base())
        self.git("switch", "-q", "-c", "chantier/x")
        self.commit("registre/0002.md")
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/heads/chantier/x",
                                     "--avant", NUL), RIEN)

    def test_principale_designee_par_option(self):
        base = self.base()
        self.git("update-ref", "refs/remotes/amont/tronc", base)
        self.git("switch", "-q", "-c", "chantier/x")
        self.commit("global/skills/construire-ecran/evals/x.mjs")
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/heads/chantier/x",
                                     "--avant", NUL, "--principale", "amont/tronc"),
                         {"bancs": False, "ecrans": True})

    def test_sans_merge_base_joue_tout(self):
        self.base()
        self.git("switch", "-q", "-c", "chantier/x")
        self.commit("registre/0002.md")
        # Aucune référence refs/remotes/origin/main : pas de merge-base possible.
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/heads/chantier/x",
                                     "--avant", NUL), TOUT)


class AutresEvenements(DepotJetable):
    """Critère 3 : nuit, étiquette, pull_request, lancement à la main."""

    def test_nuit_joue_tout(self):
        self.base()
        self.assertEqual(self.sortie("--evenement", "schedule", "--ref", "refs/heads/main"),
                         TOUT)

    def test_etiquette_joue_tout(self):
        self.base()
        tete = self.commit("registre/0002.md")
        self.git("tag", "v1")
        # La principale au commit de l'étiquette : la voie « branche » ne verrait aucun fichier,
        # seule la règle de l'étiquette rend tout.
        self.principale(tete)
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/tags/v1",
                                     "--avant", tete), TOUT)

    def test_pull_request_depuis_la_merge_base(self):
        fourche = self.base()
        # La principale avance avec un changement de modele/ après la fourche :
        # seul le diff merge-base..HEAD compte, pas base..HEAD.
        principale = self.commit("modele/a.txt", message="Modèle sur main.")
        self.git("switch", "-q", "-c", "chantier/x", fourche)
        self.commit("registre/0002.md")
        self.assertEqual(self.sortie("--evenement", "pull_request", "--ref",
                                     "refs/pull/1/merge", "--base", principale), RIEN)

    def test_pull_request_qui_touche_les_ecrans(self):
        fourche = self.base()
        self.git("switch", "-q", "-c", "chantier/x")
        self.commit("global/skills/construire-ecran/evals/x.mjs")
        self.assertEqual(self.sortie("--evenement", "pull_request", "--ref",
                                     "refs/pull/1/merge", "--base", fourche),
                         {"bancs": False, "ecrans": True})

    def test_a_la_main_sans_base_joue_tout(self):
        self.base()
        self.commit("registre/0002.md")
        self.assertEqual(self.sortie("--evenement", "workflow_dispatch",
                                     "--ref", "refs/heads/main"), TOUT)

    def test_a_la_main_avec_base_et_texte_seul_ne_joue_rien(self):
        base = self.base()
        self.commit("registre/0002.md", "CHANGELOG.md")
        self.assertEqual(self.sortie("--evenement", "workflow_dispatch",
                                     "--ref", "refs/heads/chantier/x", "--base", base), RIEN)

    def test_a_la_main_compare_a_la_base_meme_hors_ascendance(self):
        fourche = self.base()
        # Base sur une branche voisine qui a changé modele/ : le diff base..HEAD le voit,
        # une merge-base (la fourche) ne le verrait pas.
        self.git("switch", "-q", "-c", "voisine")
        voisine = self.commit("modele/a.txt", message="Modèle à côté.")
        self.git("switch", "-q", "-c", "chantier/x", fourche)
        self.commit("registre/0002.md")
        self.assertEqual(self.sortie("--evenement", "workflow_dispatch",
                                     "--ref", "refs/heads/chantier/x", "--base", voisine),
                         {"bancs": True, "ecrans": False})

    def test_a_la_main_avec_base_inconnue_joue_tout(self):
        self.base()
        self.commit("registre/0002.md")
        self.assertEqual(self.sortie("--evenement", "workflow_dispatch",
                                     "--ref", "refs/heads/main", "--base", INCONNU), TOUT)


class Renommage(DepotJetable):
    """Critère 4 : un renommage compte ses deux chemins."""

    def test_sortir_un_fichier_de_modele_joue_les_bancs(self):
        avant = self.base()
        os.makedirs(os.path.join(self.depot, "ailleurs"), exist_ok=True)
        self.git("mv", "modele/a.txt", "ailleurs/a.txt")
        self.git("commit", "-q", "-m", "Renommage.")
        self.assertEqual(self.sortie("--evenement", "push", "--ref", "refs/heads/main",
                                     "--avant", avant), {"bancs": True, "ecrans": False})


class EchecOuvert(DepotJetable):
    """Critère 5 : toute erreur rend tout, code 0."""

    def test_dossier_hors_depot_joue_tout(self):
        dossier = tempfile.mkdtemp(prefix="hors-depot-")
        self.addCleanup(supprimer, dossier)
        # Empêche git de remonter vers un dépôt parent du dossier temporaire.
        self.env["GIT_CEILING_DIRECTORIES"] = os.path.dirname(dossier)
        self.assertEqual(self.sortie("--evenement", "pull_request", "--ref",
                                     "refs/pull/1/merge", "--base", INCONNU, cwd=dossier), TOUT)

    def test_argument_manquant_joue_tout(self):
        # Sans --evenement, l'analyse des arguments lève : le script rend tout, en code 0,
        # avec un avertissement.
        self.base()
        self.assertEqual(self.sortie("--ref", "refs/heads/main"), TOUT)
        self.assertIn("::warning::", self.erreur)


if __name__ == "__main__":
    unittest.main()
