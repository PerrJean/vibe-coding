"""Tests de modele/.githooks/version_node.py (registre/0068, point 1, critères 1 à 4).

Le script dit quelle version de Node installer en CI : une ligne « version=<texte> » pour
$GITHUB_OUTPUT. Chaque test crée un dépôt git jetable (sans crochet ni identité du poste), y
indexe des fichiers, lance le script avec l'interpréteur courant et compare la sortie en octets.
Lancement : python -m unittest outils/test_version_node.py
"""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

# VERSION_NODE_SCRIPT désigne une autre copie du script, pour vérifier qu'un test rougit.
SCRIPT = os.environ.get("VERSION_NODE_SCRIPT") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "modele", ".githooks", "version_node.py")

VARIABLES_GIT_RETIREES = (
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_PREFIX",
)
BOM = b"\xef\xbb\xbf"


def supprimer(dossier):
    def rendre_inscriptible(fonction, chemin, _erreur):
        os.chmod(chemin, stat.S_IWRITE | stat.S_IREAD)
        fonction(chemin)
    if sys.version_info >= (3, 12):
        shutil.rmtree(dossier, onexc=rendre_inscriptible)
    else:
        shutil.rmtree(dossier, onerror=rendre_inscriptible)


class ProjetJetable(unittest.TestCase):
    """Dépôt git jetable ; fichiers écrits en octets, indexés ou non."""

    def setUp(self):
        self.dossier = tempfile.mkdtemp(prefix="version-node-")
        self.addCleanup(supprimer, self.dossier)
        self.env = {k: v for k, v in os.environ.items() if k not in VARIABLES_GIT_RETIREES}
        self.env["PYTHONIOENCODING"] = "utf-8"
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        resultat = subprocess.run(["git", "-c", "core.autocrlf=false"] + list(args),
                                  cwd=self.dossier, env=self.env, capture_output=True)
        self.assertEqual(resultat.returncode, 0, resultat.stderr)

    def ecrire(self, chemin, contenu, indexer=True):
        complet = os.path.join(self.dossier, *chemin.split("/"))
        os.makedirs(os.path.dirname(complet), exist_ok=True)
        if isinstance(contenu, str):
            contenu = contenu.encode("utf-8")
        with open(complet, "wb") as f:
            f.write(contenu)
        if indexer:
            self.git("add", "--", chemin)

    def package(self, engines_node="absent"):
        """package.json à la racine ; engines.node écrit tel quel, sauf « absent »."""
        contenu = {"name": "essai"}
        if engines_node != "absent":
            contenu["engines"] = {"node": engines_node}
        self.ecrire("package.json", json.dumps(contenu))

    def lancer(self):
        r = subprocess.run([sys.executable, SCRIPT], cwd=self.dossier, env=self.env,
                           capture_output=True)
        return r.returncode, r.stdout, r.stderr

    def version(self):
        """Lance le script, exige code 0 et une seule ligne ; rend le texte après « version= »."""
        code, sortie, erreur = self.lancer()
        self.assertEqual(code, 0, erreur)
        self.assertTrue(sortie.startswith(b"version=") and sortie.endswith(b"\n"), sortie)
        self.assertEqual(sortie.count(b"\n"), 1, sortie)
        self.assertNotIn(b"\r", sortie)
        return sortie[len(b"version="):-1].decode("utf-8")

    def refus(self, nom_fichier):
        """Exige le code 1, rien sur la sortie, « ::error:: » et le fichier sur l'erreur."""
        code, sortie, erreur = self.lancer()
        self.assertEqual((code, sortie), (1, b""), erreur)
        self.assertIn(b"::error::", erreur)
        self.assertIn(nom_fichier.encode("utf-8"), erreur)


class Forme(ProjetJetable):
    """Critère 1 : une ligne sur la sortie, d'où elle vient sur l'erreur, fichiers lus dans l'index."""

    def test_une_ligne_version_et_origine_sur_l_erreur(self):
        self.ecrire("src/a.mjs", "export const a = 1;\n")
        code, sortie, erreur = self.lancer()
        self.assertEqual((code, sortie), (0, b"version=lts/*\n"))
        self.assertTrue(erreur.strip(), "la sortie d'erreur doit dire d'où vient la version")

    def test_un_fichier_non_suivi_ne_compte_pas(self):
        self.ecrire("src/a.mjs", "export const a = 1;\n", indexer=False)
        self.assertEqual(self.version(), "")

    def test_un_fichier_de_version_non_suivi_ne_compte_pas(self):
        self.ecrire("src/a.mjs", "export const a = 1;\n")
        self.ecrire(".nvmrc", "18\n", indexer=False)
        self.ecrire(".node-version", "20\n")
        self.assertEqual(self.version(), "20")


class SansJavaScript(ProjetJetable):
    """Critère 2 : rien à installer sans .js, .mjs, .cjs suivi ni package.json à la racine."""

    def test_projet_python_seul(self):
        self.ecrire("main.py", "print(1)\n")
        self.assertEqual(self.version(), "")

    def test_version_declaree_mais_aucun_javascript(self):
        self.ecrire("main.py", "print(1)\n")
        self.ecrire(".nvmrc", "20\n")
        self.ecrire(".node-version", "22\n")
        self.assertEqual(self.version(), "")

    def test_fichier_de_version_illisible_sans_javascript(self):
        self.ecrire("main.py", "print(1)\n")
        self.ecrire(".nvmrc", b"\xff\xfe\x00 20\n")
        self.assertEqual(self.version(), "")

    def test_package_json_dans_un_sous_dossier_ne_compte_pas(self):
        self.ecrire("web/package.json", "{}")
        self.assertEqual(self.version(), "")

    def test_chaque_extension_javascript_compte(self):
        for extension in ("js", "mjs", "cjs"):
            with self.subTest(extension=extension):
                self.ecrire("src/a." + extension, "\n")
                self.assertEqual(self.version(), "lts/*")
                self.git("rm", "-q", "--cached", "--", "src/a." + extension)
                self.assertEqual(self.version(), "")

    def test_package_json_seul_a_la_racine_compte(self):
        self.package()
        self.assertEqual(self.version(), "lts/*")


class VersionDeclaree(ProjetJetable):
    """Critère 3 : ordre .nvmrc, .node-version, engines.node ; lecture des lignes ; repli lts/*."""

    def setUp(self):
        super().setUp()
        self.ecrire("src/a.mjs", "export const a = 1;\n")

    def test_aucune_version_declaree(self):
        self.assertEqual(self.version(), "lts/*")

    def test_nvmrc_avant_node_version_avant_engines(self):
        self.package(">=18")
        self.assertEqual(self.version(), ">=18")
        self.ecrire(".node-version", "20\n")
        self.assertEqual(self.version(), "20")
        self.ecrire(".nvmrc", "22\n")
        self.assertEqual(self.version(), "22")

    def test_lecture_d_une_ligne(self):
        cas = [
            ("20\n", "20"),
            ("  20.1.0  \n", "20.1.0"),
            ("# LTS du projet\n\n# autre commentaire\n22\n", "22"),
            ("20 # la LTS\n", "20"),
            ("v20.1.0\n", "20.1.0"),
            ("lts/iron\n", "lts/iron"),
            ("20\r\n", "20"),
            ("20\n22\n", "20"),
            (BOM + b"21\n", "21"),
        ]
        for contenu, attendu in cas:
            with self.subTest(contenu=contenu):
                self.ecrire(".nvmrc", contenu)
                self.assertEqual(self.version(), attendu)

    def test_le_v_initial_ne_se_retire_que_devant_un_chiffre(self):
        self.ecrire(".nvmrc", "venus\n")
        self.assertEqual(self.version(), "venus")

    def test_un_fichier_sans_version_passe_au_suivant(self):
        for contenu in ("", "\n\n", "# rien\n", "  # rien\n  \n"):
            with self.subTest(contenu=contenu):
                self.ecrire(".nvmrc", contenu)
                self.ecrire(".node-version", "18\n")
                self.assertEqual(self.version(), "18")

    def test_engines_node_tel_quel(self):
        for valeur in (">=20 <23", "^20 || ^22", "20.x", "lts/*"):
            with self.subTest(valeur=valeur):
                self.package(valeur)
                self.assertEqual(self.version(), valeur)

    def test_engines_node_qui_n_est_pas_un_texte_ne_declare_rien(self):
        for valeur in (20, ["20"], {"min": 20}, None, True, "", "   "):
            with self.subTest(valeur=valeur):
                self.package(valeur)
                self.assertEqual(self.version(), "lts/*")

    def test_engines_sans_node_ou_package_json_sans_objet_engines(self):
        self.ecrire("package.json", '{"engines": {"npm": "10"}}')
        self.assertEqual(self.version(), "lts/*")
        self.ecrire("package.json", '{"engines": "20"}')
        self.assertEqual(self.version(), "lts/*")

    def test_engines_apres_un_fichier_de_version_vide(self):
        self.ecrire(".nvmrc", "# vide\n")
        self.package("20")
        self.assertEqual(self.version(), "20")

    def test_bom_de_package_json_accepte(self):
        self.ecrire("package.json", BOM + b'{"engines": {"node": "20"}}')
        self.assertEqual(self.version(), "20")

    def test_fichier_de_version_suivi_mais_absent_du_disque_est_ignore(self):
        self.ecrire(".nvmrc", "18\n")
        os.remove(os.path.join(self.dossier, ".nvmrc"))
        self.ecrire(".node-version", "20\n")
        self.assertEqual(self.version(), "20")


class Garde(ProjetJetable):
    """Critère 4 : jamais plus d'une ligne ; fichier illisible ou version suspecte : code 1."""

    def setUp(self):
        super().setUp()
        self.ecrire("src/a.mjs", "export const a = 1;\n")

    def test_jamais_plus_d_une_ligne_quel_que_soit_le_contenu(self):
        self.ecrire(".nvmrc", "20\nversion=autre\n::set-output name=x::y\n")
        self.assertEqual(self.version(), "20")

    def test_version_avec_caractere_hors_liste_refusee(self):
        for texte in ("20;rm", "$(id)", "20`x`", '20"', "20\n22", "20\t22", "20&x", "é20", "20%"):
            with self.subTest(texte=texte):
                self.package(texte)
                self.refus("package.json")

    def test_version_avec_caractere_hors_liste_dans_nvmrc(self):
        self.ecrire(".nvmrc", "20;x\n")
        self.refus(".nvmrc")

    def test_tous_les_caracteres_de_la_liste_passent(self):
        texte = "aZ09.*/<>=^~| _-"
        self.package(texte)
        self.assertEqual(self.version(), texte)

    def test_package_json_illisible(self):
        for contenu in (b"{pas du json", b"", b"\xff\xfe{}"):
            with self.subTest(contenu=contenu):
                self.ecrire("package.json", contenu)
                self.refus("package.json")

    def test_package_json_trop_profond(self):
        self.ecrire("package.json", "[" * 200000)
        self.refus("package.json")

    def test_un_echec_de_git_est_une_erreur(self):
        supprimer(os.path.join(self.dossier, ".git"))
        self.env["GIT_CEILING_DIRECTORIES"] = os.path.dirname(self.dossier)
        self.refus("git ls-files")

    def test_sortie_d_erreur_en_utf8_sans_reglage_du_poste(self):
        self.env.pop("PYTHONIOENCODING", None)
        self.env["PYTHONUTF8"] = "0"
        code, _, erreur = self.lancer()
        self.assertEqual(code, 0)
        self.assertIn("déclarée", erreur.decode("utf-8"))
        self.assertNotIn(b"\r", erreur)

    def test_fichier_de_version_illisible(self):
        self.ecrire(".node-version", b"\xff\xfe\x00 20\n")
        self.refus(".node-version")

    def test_fichier_illisible_ne_cede_pas_la_place_au_suivant(self):
        self.ecrire(".nvmrc", b"\xff\xfe\x00 20\n")
        self.ecrire(".node-version", "20\n")
        self.refus(".nvmrc")


if __name__ == "__main__":
    unittest.main()
