"""Tests de modele/.githooks/tests_modules.py (registre/0068, point 2, critères 7 à 11).

Le script choisit les tests à jouer pour les fichiers touchés : le test lui-même, ceux au nom
du module, sinon les plus proches qui l'importent. Chaque test crée un dépôt git jetable (sans
crochet ni identité du poste), y indexe des fichiers, puis lance le script avec l'interpréteur
courant ; entrée et sortie sont des octets : un « \\r\\n » ferait rougir.
Lancement : python -m unittest outils/test_tests_modules.py
"""
import fnmatch
import os
import random
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

# TESTS_MODULES_SCRIPT désigne une autre copie du script, pour vérifier qu'un test rougit.
SCRIPT = os.environ.get("TESTS_MODULES_SCRIPT") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "modele", ".githooks", "tests_modules.py")

VARIABLES_GIT_RETIREES = (
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_PREFIX",
)
MOTIFS_TESTS = ("tests/test_*.py", "tests/*_test.py", "tests/*.test.js", "tests/*.test.mjs")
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
    """Dépôt git jetable. `choisir` rend l'ensemble des lignes écrites, et exige qu'il n'y ait
    aucun doublon, que des « \\n », le code 0 et rien sur la sortie d'erreur."""

    def setUp(self):
        self.env = {k: v for k, v in os.environ.items() if k not in VARIABLES_GIT_RETIREES}
        self.env["PYTHONIOENCODING"] = "utf-8"
        self.neuf()

    def neuf(self):
        """Un dépôt vide, pour les tests qui en jouent plusieurs."""
        self.dossier = tempfile.mkdtemp(prefix="tests-modules-")
        self.addCleanup(supprimer, self.dossier)
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        r = subprocess.run(["git", "-c", "core.autocrlf=false"] + list(args), cwd=self.dossier,
                           env=self.env, capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def ecrire(self, chemin, contenu="", indexer=True):
        complet = os.path.join(self.dossier, *chemin.split("/"))
        os.makedirs(os.path.dirname(complet), exist_ok=True)
        if isinstance(contenu, str):
            contenu = contenu.encode("utf-8")
        with open(complet, "wb") as f:
            f.write(contenu)
        if indexer:
            self.git("add", "--", chemin)

    def fichiers_de_test(self):
        """Fichiers de test suivis, comme `lister_tests` de ./verifier (le motif * franchit les /)."""
        suivis = self.git("ls-files", "-z").decode("utf-8").split("\0")
        return sorted(f for f in suivis if any(fnmatch.fnmatchcase(f, m) for m in MOTIFS_TESTS))

    def lancer(self, touches, tests=None):
        """Entrée en octets : touchés, ligne vide, tests (par défaut ceux de l'index)."""
        if tests is None:
            tests = self.fichiers_de_test()
        octets = [x if isinstance(x, bytes) else x.encode("utf-8")
                  for x in list(touches) + [""] + list(tests)]
        entree = b"".join(x + b"\n" for x in octets)
        r = subprocess.run([sys.executable, SCRIPT], cwd=self.dossier, env=self.env,
                           input=entree, capture_output=True)
        return r.returncode, r.stdout, r.stderr

    def choisir(self, touches, tests=None):
        code, sortie, erreur = self.lancer(touches, tests)
        self.assertEqual(code, 0, erreur)
        self.assertEqual(erreur, b"", "rien attendu sur la sortie d'erreur")
        self.assertNotIn(b"\r", sortie, "fins de ligne « \\n » seulement")
        self.assertTrue(sortie == b"" or sortie.endswith(b"\n"))
        lignes = sortie.decode("utf-8", "surrogateescape").split("\n")[:-1]
        self.assertEqual(len(lignes), len(set(lignes)), "chaque ligne une fois : %r" % lignes)
        return set(lignes)


class Entree(ProjetJetable):
    """Critère 7 : entrée, sortie, noms non UTF-8."""

    def test_entree_vide_rien_en_sortie(self):
        self.assertEqual(self.choisir([]), set())

    def test_module_sans_aucun_test_donne_point_d_exclamation(self):
        self.ecrire("src/seul.mjs", "export const a = 1;\n")
        self.assertEqual(self.choisir(["src/seul.mjs"]), {"!src/seul.mjs"})

    def test_nom_non_utf8_passe_sans_erreur_par_l_entree_standard(self):
        module = b"src/\xff\xfe.mjs"
        test = b"tests/\xff\xfe.test.mjs"
        code, sortie, erreur = self.lancer([module], tests=[test])
        self.assertEqual((code, erreur), (0, b""))
        self.assertEqual(sortie, test + b"\n")
        code, sortie, erreur = self.lancer([module, b"src/\xe9.py"], tests=[])
        self.assertEqual((code, erreur), (0, b""))
        self.assertEqual(sorted(sortie.split(b"\n")[:-1]), [b"!src/\xe9.py", b"!src/\xff\xfe.mjs"])

    def test_chaque_test_une_seule_fois(self):
        self.ecrire("src/a.mjs")
        self.ecrire("src/b.mjs")
        self.ecrire("tests/t.test.mjs", 'import "../src/a.mjs";\nimport "../src/b.mjs";\n')
        self.ecrire("tests/a.test.mjs")
        code, sortie, _ = self.lancer(["src/b.mjs", "src/b.mjs", "src/a.mjs", "tests/a.test.mjs"])
        self.assertEqual(code, 0)
        self.assertEqual(sorted(sortie.split(b"\n")[:-1]),
                         [b"tests/a.test.mjs", b"tests/t.test.mjs"])


class Identite(ProjetJetable):
    """Critère 8 : un test touché, un fichier d'aide, le test au nom du module."""

    def test_un_test_touche_se_joue(self):
        self.ecrire("tests/a.test.mjs")
        self.ecrire("tests/test_b.py")
        self.assertEqual(self.choisir(["tests/a.test.mjs", "tests/test_b.py"]),
                         {"tests/a.test.mjs", "tests/test_b.py"})

    def test_fichier_d_aide_ou_de_crochet_touche_ne_donne_rien(self):
        self.ecrire("tests/aide.mjs")
        self.ecrire("tests/conftest.py")
        self.ecrire(".githooks/outil.py")
        self.ecrire(".githooks/outil.mjs")
        self.ecrire("tests/t.test.mjs", 'import "./aide.mjs";\n')
        self.assertEqual(self.choisir(["tests/aide.mjs", "tests/conftest.py",
                                       ".githooks/outil.py", ".githooks/outil.mjs"]), set())

    def test_les_tests_au_nom_du_module_et_eux_seuls(self):
        self.ecrire("src/a.py")
        self.ecrire("tests/test_a.py")
        self.ecrire("tests/a_test.py")
        self.ecrire("tests/unit/a_test.py")
        self.ecrire("tests/test_autre.py", "import a\nfrom src import a\n")
        self.ecrire("tests/beta_test.py")
        self.assertEqual(self.choisir(["src/a.py"]),
                         {"tests/test_a.py", "tests/a_test.py", "tests/unit/a_test.py"})

    def test_test_javascript_au_nom_du_module_malgre_un_importeur(self):
        self.ecrire("src/a.mjs")
        self.ecrire("tests/a.test.mjs")
        self.ecrire("tests/b.test.mjs", 'import "../src/a.mjs";\n')
        self.ecrire("tests/beta.test.mjs")
        self.assertEqual(self.choisir(["src/a.mjs"]), {"tests/a.test.mjs"})

    def test_noms_speciaux_de_la_spec(self):
        cas = [
            ("src/a.b.mjs", ["tests/a.b.test.mjs", "tests/a_b.test.mjs"], {"tests/a.b.test.mjs"}),
            ("src/c++.py", ["tests/test_c++.py", "tests/test_c.py"], {"tests/test_c++.py"}),
            ("src/[id].js", ["tests/[id].test.js", "tests/i.test.js", "tests/d.test.js"],
             {"tests/[id].test.js"}),
            ("src/$lib.js", ["tests/$lib.test.js", "tests/lib.test.js"], {"tests/$lib.test.js"}),
            ("src/café.mjs", ["tests/café.test.mjs"], {"tests/café.test.mjs"}),
            ("src/mon module.py", ["tests/test_mon module.py", "tests/test_mon_module.py"],
             {"tests/test_mon module.py"}),
        ]
        for module, tests, attendu in cas:
            with self.subTest(module=module):
                self.ecrire(module)
                for t in tests:
                    self.ecrire(t)
                self.assertEqual(self.choisir([module]), attendu)

    def test_meme_ensemble_que_l_ancienne_regle_pour_les_noms_simples(self):
        """Noms en lettres, chiffres, _, - et espace : tirage au hasard, graine fixée."""
        hasard = random.Random(68)
        alphabet = "abcXYZ019_- "
        noms = sorted({"".join(hasard.choice(alphabet) for _ in range(hasard.randint(1, 4))).strip()
                       or "m" for _ in range(40)})
        modeles = ["tests/test_%s.py", "tests/%s_test.py", "tests/%s.test.mjs", "tests/%s.test.js"]
        tests = set()
        for nom in noms:
            for modele in modeles:
                if hasard.random() < 0.3:
                    tests.add(modele % nom)
        attendu = set()
        for nom in noms:
            self.ecrire("src/%s.py" % nom)
            propres = {t for t in tests if t.rsplit("/", 1)[-1] in
                       ("test_%s.py" % nom, "%s_test.py" % nom, "%s.test.mjs" % nom, "%s.test.js" % nom)}
            attendu |= propres or {"!src/%s.py" % nom}
        for t in tests:
            self.ecrire(t)
        self.assertEqual(self.choisir(["src/%s.py" % n for n in noms]), attendu)

    def hors_depot(self):
        """Retire .git : toute lecture de la liste des fichiers par git échoue."""
        supprimer(os.path.join(self.dossier, ".git"))
        self.env["GIT_CEILING_DIRECTORIES"] = os.path.dirname(self.dossier)

    def test_les_imports_ne_sont_pas_lus_quand_chaque_module_a_son_test(self):
        self.hors_depot()
        self.assertEqual(self.choisir(["src/a.mjs"], tests=["tests/a.test.mjs"]), {"tests/a.test.mjs"})

    def test_un_echec_de_git_est_une_erreur_sans_liste_partielle(self):
        self.hors_depot()
        code, sortie, _ = self.lancer(["src/a.mjs", "src/b.mjs"], tests=["tests/a.test.mjs"])
        self.assertNotEqual(code, 0)
        self.assertEqual(sortie, b"")


class RemonterLesImports(ProjetJetable):
    """Critère 9 : les plus proches des fichiers qui importent le module."""

    def test_le_test_qui_importe_le_module(self):
        self.ecrire("src/a.mjs")
        self.ecrire("tests/x.test.mjs", 'import "../src/a.mjs";\n')
        self.ecrire("tests/y.test.mjs", 'import "../src/autre.mjs";\n')
        self.assertEqual(self.choisir(["src/a.mjs"]), {"tests/x.test.mjs"})

    def test_deux_niveaux_en_remontant(self):
        self.ecrire("src/a.mjs")
        self.ecrire("src/b.mjs", 'import "./a.mjs";\n')
        self.ecrire("tests/t.test.mjs", 'import "../src/b.mjs";\n')
        self.assertEqual(self.choisir(["src/a.mjs"]), {"tests/t.test.mjs"})

    def test_arret_au_premier_niveau_qui_a_des_tests(self):
        self.ecrire("src/a.mjs")
        self.ecrire("src/b.mjs", 'import "./a.mjs";\n')
        self.ecrire("tests/proche.test.mjs", 'import "../src/a.mjs";\n')
        self.ecrire("tests/loin.test.mjs", 'import "../src/b.mjs";\n')
        self.assertEqual(self.choisir(["src/a.mjs"]), {"tests/proche.test.mjs"})

    def test_tous_les_tests_du_niveau_et_pas_un_fichier_source_du_niveau(self):
        self.ecrire("src/a.mjs")
        self.ecrire("src/c.mjs", 'import "./a.mjs";\n')
        self.ecrire("tests/un.test.mjs", 'import "../src/a.mjs";\n')
        self.ecrire("tests/deux.test.mjs", 'import "../src/a.mjs";\n')
        self.ecrire("tests/trois.test.mjs", 'import "../src/c.mjs";\n')
        self.assertEqual(self.choisir(["src/a.mjs"]), {"tests/un.test.mjs", "tests/deux.test.mjs"})

    def test_les_fichiers_d_aide_de_tests_se_traversent(self):
        self.ecrire("src/a.mjs")
        self.ecrire("tests/aide.mjs", 'import "../src/a.mjs";\n')
        self.ecrire("tests/x.test.mjs", 'import "./aide.mjs";\n')
        self.assertEqual(self.choisir(["src/a.mjs"]), {"tests/x.test.mjs"})

    def test_une_boucle_d_imports_finit(self):
        self.ecrire("src/a.mjs", 'import "./b.mjs";\n')
        self.ecrire("src/b.mjs", 'import "./a.mjs";\n')
        self.ecrire("tests/t.test.mjs", 'import "../src/b.mjs";\n')
        self.assertEqual(self.choisir(["src/a.mjs"]), {"tests/t.test.mjs"})

    def test_une_boucle_sans_test_donne_point_d_exclamation(self):
        self.ecrire("src/a.mjs", 'import "./b.mjs";\n')
        self.ecrire("src/b.mjs", 'import "./a.mjs";\n')
        self.assertEqual(self.choisir(["src/a.mjs"]), {"!src/a.mjs"})

    def test_un_importeur_non_suivi_n_est_pas_traverse(self):
        self.ecrire("src/a.mjs")
        self.ecrire("src/u.mjs", 'import "./a.mjs";\n', indexer=False)
        self.ecrire("tests/t.test.mjs", 'import "../src/u.mjs";\n')
        self.assertEqual(self.choisir(["src/a.mjs"]), {"!src/a.mjs"})

    def test_plusieurs_modules_touches_chacun_pour_soi(self):
        self.ecrire("src/a.mjs")
        self.ecrire("src/b.mjs")
        self.ecrire("src/c.mjs")
        self.ecrire("tests/b.test.mjs")
        self.ecrire("tests/x.test.mjs", 'import "../src/a.mjs";\n')
        self.assertEqual(self.choisir(["src/a.mjs", "src/b.mjs", "src/c.mjs"]),
                         {"tests/x.test.mjs", "tests/b.test.mjs", "!src/c.mjs"})


class ImportsJavaScript(ProjetJetable):
    """Critère 10 : formes d'import lues, commentaires et chaînes."""

    def importe(self, ligne, module="src/a.mjs", test="tests/t.test.mjs"):
        """Vrai si le test, qui contient `ligne`, est choisi pour le module touché (dépôt neuf)."""
        self.neuf()
        self.ecrire(module)
        self.ecrire(test, ligne)
        choisi = self.choisir([module])
        self.assertIn(choisi, ({test}, {"!" + module}))
        return choisi == {test}

    def test_formes_lues(self):
        formes = [
            'import x from "../src/a.mjs";',
            "import { x } from '../src/a.mjs'",
            'import * as x from "../src/a.mjs";',
            'import "../src/a.mjs";',
            'const m = await import("../src/a.mjs");',
            "const m = import('../src/a.mjs')",
            'const m = require("../src/a.mjs");',
            'export * from "../src/a.mjs";',
            "export { x } from '../src/a.mjs';",
            'import {\n  un,\n  deux,\n} from "../src/a.mjs";',
            'import x from "../src/a.mjs?v=2";',
            'import x from "../src/a.mjs#haut";',
            'const u = "http://exemple";\nimport x from "../src/a.mjs";',
            'const s = "/*";\nimport x from "../src/a.mjs";\nconst t = "*/";',
            "const s = '//';\nimport x from '../src/a.mjs';",
        ]
        for forme in formes:
            with self.subTest(forme=forme):
                self.assertTrue(self.importe(forme))

    def test_sans_extension(self):
        self.assertTrue(self.importe('import x from "../src/a";'))
        self.assertTrue(self.importe('import x from "../src/b";', module="src/b.js"))
        self.assertTrue(self.importe('import x from "../src/c";', module="src/c.cjs"))

    def test_dossier_avec_index(self):
        self.assertTrue(self.importe('import x from "../src/lib";', module="src/lib/index.js"))
        self.assertTrue(self.importe('import x from "../src/lib/";', module="src/lib/index.mjs"))

        self.assertTrue(self.importe('import x from "../src/lib";', module="src/lib/index.cjs"))

    def test_dossier_racine_avec_index(self):
        self.assertTrue(self.importe("const m = require('..');", module="index.js"))
        self.assertTrue(self.importe("import '../';", module="index.mjs"))

    def test_expression_reguliere_ou_gabarit_n_ouvre_ni_commentaire_ni_chaine(self):
        for debut in ("const r = /^\\/*/;", "const r = s.replace(/['\"`]/g, '');", "f(/[/*]/);",
                      "const g = () => /\\/\\/*x/;", "const s = `/*`;", "const s = `//`;"):
            with self.subTest(debut=debut):
                self.assertTrue(self.importe(debut + " await import('../src/a.mjs');"))
        self.assertFalse(self.importe("const q = a / b; // import('../src/a.mjs') / 2"))

    def test_division_apres_incrementation(self):
        self.assertFalse(self.importe('n++ / 2; // require("../src/a.mjs")'))
        self.assertTrue(self.importe('i++/2,u="a/b",v="https://x",import("../src/a.mjs")'))
        self.assertTrue(self.importe('j--/2; const s = "//"; import("../src/a.mjs")'))
        for debut in ("if (x) f(); else /[/*]/.test(s);", "throw /['/*]/;"):
            with self.subTest(debut=debut):
                self.assertTrue(self.importe(debut + "\nimport('../src/a.mjs');"))

    def test_fichier_absent_du_disque_ou_non_utf8(self):
        self.ecrire("src/a.mjs")
        self.ecrire("tests/parti.test.mjs", 'import "../src/a.mjs";')
        os.remove(os.path.join(self.dossier, "tests", "parti.test.mjs"))
        self.ecrire("tests/latin.test.mjs", b"// \xe9t\xe9\nimport '../src/a.mjs';\n")
        self.assertEqual(self.choisir(["src/a.mjs"]), {"tests/latin.test.mjs"})

    def test_chemin_relatif_au_dossier_du_fichier(self):
        self.assertTrue(self.importe('import x from "../../src/a.mjs";', test="tests/sous/t.test.mjs"))
        self.assertFalse(self.importe('import x from "../src/a.mjs";', test="tests/sous/u.test.mjs"))

    def test_rien_d_un_commentaire(self):
        commentaires = [
            '// import x from "../src/a.mjs";',
            '/* import x from "../src/a.mjs"; */',
            '/*\n import x from "../src/a.mjs";\n*/',
            'const x = 1; // import "../src/a.mjs"',
        ]
        for texte in commentaires:
            with self.subTest(texte=texte):
                self.assertFalse(self.importe(texte))

    def test_ce_qui_n_est_pas_un_import_relatif(self):
        autres = [
            'import x from "lodash";',
            'import fs from "node:fs";',
            'import x from "/src/a.mjs";',
            'const u = new URL("../src/a.mjs", import.meta.url);',
            'const s = "../src/a.mjs";',
        ]
        for texte in autres:
            with self.subTest(texte=texte):
                self.assertFalse(self.importe(texte))


class ImportsPython(ProjetJetable):
    """Critère 11 : imports Python lus par ast, résolution des modules."""

    def importe(self, ligne, module="pkg/mod.py", test="tests/test_t.py", contenu_module=""):
        self.neuf()
        self.ecrire(module, contenu_module)
        self.ecrire(test, ligne)
        choisi = self.choisir([module])
        self.assertIn(choisi, ({test}, {"!" + module}))
        return choisi == {test}

    def test_formes_absolues(self):
        formes = [
            "import pkg.mod",
            "import os, pkg.mod",
            "import pkg.mod as m",
            "from pkg.mod import f",
            "from pkg.mod import (\n    f,\n    g,\n)",
            "from pkg import mod",
            "from pkg import mod as m, autre",
            "def f():\n    import pkg.mod\n",
            "try:\n    from pkg.mod import f\nexcept ImportError:\n    pass",
        ]
        for forme in formes:
            with self.subTest(forme=forme):
                self.assertTrue(self.importe(forme + "\n"))

    def test_from_package_import_nom_qui_n_est_pas_un_module(self):
        self.assertTrue(self.importe("from pkg import fonction\n", module="pkg/__init__.py",
                                     test="tests/test_i.py"))

    def test_relatifs_a_toute_profondeur(self):
        """Le test importe `importeur` par son nom absolu ; l'importeur lit `ligne` vers pkg/mod.py."""
        cas = [
            ("from . import mod\n", "pkg/user.py", "import pkg.user\n"),
            ("from .mod import f\n", "pkg/user.py", "import pkg.user\n"),
            ("from .. import mod\n", "pkg/sub/user.py", "import pkg.sub.user\n"),
            ("from ..mod import f\n", "pkg/sub/user.py", "import pkg.sub.user\n"),
            ("from ...mod import f\n", "pkg/sub/deep/user.py", "import pkg.sub.deep.user\n"),
            ("from ....pkg.mod import f\n", "pkg/sub/deep/user.py", "import pkg.sub.deep.user\n"),
        ]
        for ligne, importeur, import_du_test in cas:
            with self.subTest(ligne=ligne, importeur=importeur):
                self.neuf()
                self.ecrire("pkg/mod.py")
                self.ecrire(importeur, ligne)
                self.ecrire("tests/test_t.py", import_du_test)
                self.assertEqual(self.choisir(["pkg/mod.py"]), {"tests/test_t.py"})

    def test_relatif_depuis_le_fichier_de_test_lui_meme(self):
        for ligne in ("from ...pkg import mod\n", "from ...pkg.mod import f\n"):
            with self.subTest(ligne=ligne):
                self.assertTrue(self.importe(ligne, test="tests/sous/r_test.py"))

    def test_octets_avec_bom_lus_par_ast(self):
        self.assertTrue(self.importe(BOM + b"import pkg.mod\n"))

    def test_fichier_python_illisible_ignore_sans_rien_ecrire(self):
        self.ecrire("pkg/mod.py")
        self.ecrire("tests/test_syntaxe.py", "def (:\n")
        self.ecrire("tests/test_octets.py", b"\xff\xfe\x00 import pkg.mod\n")
        self.ecrire("tests/test_bon.py", "import pkg.mod\n")
        code, sortie, erreur = self.lancer(["pkg/mod.py"])
        self.assertEqual((code, sortie, erreur), (0, b"tests/test_bon.py\n", b""))

    def test_import_absolu_cherche_depuis_la_racine(self):
        self.assertTrue(self.importe("import outil\n", module="outil.py"))

    def test_import_absolu_cherche_depuis_le_dossier_du_fichier(self):
        self.ecrire("scripts/util.py")
        self.ecrire("autre/util.py")
        self.ecrire("scripts/outil.py", "import util\n")
        self.ecrire("tests/test_o.py", "import scripts.outil\n")
        self.assertEqual(self.choisir(["scripts/util.py"]), {"tests/test_o.py"})
        self.assertEqual(self.choisir(["autre/util.py"]), {"!autre/util.py"})

    def test_la_racine_avant_le_dossier_du_fichier(self):
        self.ecrire("util.py")
        self.ecrire("scripts/util.py")
        self.ecrire("scripts/outil.py", "import util\n")
        self.ecrire("tests/test_o.py", "import scripts.outil\n")
        self.assertEqual(self.choisir(["util.py"]), {"tests/test_o.py"})
        self.assertEqual(self.choisir(["scripts/util.py"]), {"!scripts/util.py"})

    def test_repli_sur_un_paquet(self):
        self.assertTrue(self.importe("import paquet\n", module="src/paquet/__init__.py"))

    def test_le_paquet_parent_compte_aussi(self):
        self.neuf()
        self.ecrire("pkg/__init__.py", "X = 1\n")
        self.ecrire("pkg/sous/__init__.py")
        self.ecrire("pkg/sous/mod.py")
        self.ecrire("tests/test_t.py", "from pkg.sous import mod\n")
        self.assertEqual(self.choisir(["pkg/__init__.py", "pkg/sous/__init__.py"]), {"tests/test_t.py"})

    def test_le_paquet_parent_compte_meme_sans_init_intermediaire(self):
        self.neuf()
        self.ecrire("a/__init__.py")
        self.ecrire("a/b/c.py")
        self.ecrire("tests/test_t.py", "import a.b.c\n")
        self.assertEqual(self.choisir(["a/__init__.py"]), {"tests/test_t.py"})

    def test_avertissement_de_syntaxe_tu(self):
        self.assertTrue(self.importe("import pkg.mod\nx = '\\d'\ny = 1 is 1\n"))

    def test_repli_sur_le_chemin_qui_finit_par_le_module_a_une_frontiere_de_dossier(self):
        self.assertTrue(self.importe("import pkg.mod\n", module="src/pkg/mod.py"))
        self.assertFalse(self.importe("import kg.mod\n", module="src/pkg/mod.py", test="tests/test_k.py"))

    @unittest.skipUnless(hasattr(sys, "stdlib_module_names"), "liste absente avant Python 3.10")
    def test_jamais_ce_repli_pour_un_module_de_la_bibliotheque_standard(self):
        self.assertFalse(self.importe("import json\nfrom json import loads\nimport os.path\n",
                                      module="vendor/json.py"))
        self.assertTrue(self.importe("import jsonx\n", module="vendor/jsonx.py", test="tests/test_x.py"))


if __name__ == "__main__":
    unittest.main()
