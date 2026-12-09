"""Tests de outils/carte.py (critères 1 à 9 de la spec), sur des projets jetables.

Lancement : python -m unittest discover -s global/skills/architecte/evals -v
"""
import gzip
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "outils" / "carte.py"
ETATS = {"ok", "alerte", "dépassé", "sans budget"}


def environnement():
    """Environnement du sous-processus : sortie UTF-8, aucune variable GIT_ héritée."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def lignes_code(tag, n):
    """n lignes de code distinctes, d'une soixantaine de caractères chacune."""
    return [f"resultat_{tag}_{i:02d} = calculer_la_somme_des_elements(tableau_{tag}, {i})"
            for i in range(n)]


def texte_de(lignes):
    return "".join(ligne + "\n" for ligne in lignes)


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.racine = self.base / "projet"
        self.racine.mkdir()
        self.fichier_blocs = self.base / "blocs.json"

    def ecrire(self, rel, contenu):
        chemin = self.racine / rel
        chemin.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(contenu, str):
            contenu = contenu.encode("utf-8")
        chemin.write_bytes(contenu)

    def declarer(self, blocs, **extra):
        donnees = dict(extra, blocs=blocs)
        self.fichier_blocs.write_text(json.dumps(donnees), encoding="utf-8")

    def options(self):
        opts = ["--racine", str(self.racine)]
        if self.fichier_blocs.exists():
            opts += ["--blocs", str(self.fichier_blocs)]
        return opts

    def lancer(self, *args, cwd=None, env=None):
        self.assertTrue(SCRIPT.is_file(), f"script absent : {SCRIPT}")
        r = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True,
                           env=env or environnement(), cwd=cwd or self.base, timeout=30)
        return r.returncode, r.stdout.decode("utf-8"), r.stderr.decode("utf-8", "replace")

    def carte(self, *args, std=True, cwd=None, env=None):
        opts = self.options() if std else []
        code, sortie, err = self.lancer(*opts, "--json", *args, cwd=cwd, env=env)
        self.assertEqual(code, 0, err)
        return json.loads(sortie)

    def texte(self, *args, std=True, cwd=None, env=None):
        opts = self.options() if std else []
        code, sortie, err = self.lancer(*opts, *args, cwd=cwd, env=env)
        self.assertEqual(code, 0, err)
        return sortie

    def bloc(self, carte, nom):
        for b in carte["blocs"]:
            if b["nom"] == nom:
                return b
        self.fail(f"bloc {nom} absent : {[b['nom'] for b in carte['blocs']]}")


class FichiersLus(Base):
    """Critère 1."""

    def test_dossiers_caches_et_node_modules_ignores(self):
        self.ecrire("app/a.py", "a\n")
        self.ecrire("app/sous/b.py", "b\nb\n")
        self.ecrire("app/.cache/c.py", "c\n")
        self.ecrire("app/node_modules/m/d.js", "d\n")
        self.ecrire(".cache/e.py", "e\n")
        self.ecrire("node_modules/m/f.js", "f\n")
        self.declarer([{"nom": "app", "chemins": ["app/**"]},
                       {"nom": "cache", "chemins": [".cache/**"]},
                       {"nom": "nm", "chemins": ["node_modules/**"]}])
        carte = self.carte()
        self.assertEqual(self.bloc(carte, "app")["fichiers"], 2)
        self.assertEqual(self.bloc(carte, "app")["lignes"], 3)
        self.assertEqual(self.bloc(carte, "cache")["fichiers"], 0)
        self.assertEqual(self.bloc(carte, "nm")["fichiers"], 0)
        self.assertEqual(carte["hors_carte"]["nombre"], 0)

    @unittest.skipUnless(shutil.which("git"), "git absent")
    def test_depot_git_seuls_les_fichiers_suivis(self):
        self.ecrire("app/suivi.py", "x\ny\n")
        self.ecrire("app/libre.py", "1\n2\n3\n4\n5\n")
        self.ecrire("autre/x.py", "z\n")
        self.ecrire("libre.txt", "w\n")
        env = environnement()
        for cmd in (["git", "init", "-q"], ["git", "add", "app/suivi.py", "autre/x.py"]):
            subprocess.run(cmd, cwd=self.racine, env=env, check=True, capture_output=True)
        self.declarer([{"nom": "app", "chemins": ["app/**"]}])
        carte = self.carte()
        app = self.bloc(carte, "app")
        self.assertEqual((app["fichiers"], app["lignes"], app["octets"]), (1, 2, 4))
        self.assertEqual(app["plus_gros"]["chemin"], "app/suivi.py")
        self.assertEqual(carte["hors_carte"]["nombre"], 1)
        self.assertEqual(carte["hors_carte"]["plus_gros"][0]["chemin"], "autre/x.py")

    def test_motifs_et_premier_bloc_gagnant(self):
        self.ecrire("src/a.py", "a\n")
        self.ecrire("src/sous/b.py", "b\n")
        self.ecrire("src/sous/plus/c.py", "c\n")
        self.ecrire("src/d.txt", "d\n")
        self.ecrire("x/f1.txt", "1\n")
        self.ecrire("x/f10.txt", "10\n")
        self.declarer([{"nom": "p1", "chemins": ["src/*.py"]},
                       {"nom": "p2", "chemins": ["src/**"]},
                       {"nom": "q", "chemins": ["x/f?.txt"]}])
        carte = self.carte()
        self.assertEqual(self.bloc(carte, "p1")["fichiers"], 1)
        self.assertEqual(self.bloc(carte, "p2")["fichiers"], 3)
        self.assertEqual(self.bloc(carte, "q")["fichiers"], 1)
        self.assertEqual(carte["hors_carte"]["nombre"], 1)
        self.assertEqual(carte["hors_carte"]["plus_gros"][0]["chemin"], "x/f10.txt")


class Mesures(Base):
    """Critère 2."""

    def test_sommes_budgets_et_plus_gros(self):
        self.ecrire("m/a.txt", b"a\nb\nc\n")
        self.ecrire("m/b.txt", b"x\n" * 5)
        self.ecrire("n/c.txt", b"yy\n" * 4)
        self.declarer([{"nom": "m", "chemins": ["m/**"], "lignes": 10, "octets": 1000},
                       {"nom": "n", "chemins": ["n/**"], "lignes": 8}],
                      plafond_lignes=20)
        carte = self.carte()
        m = self.bloc(carte, "m")
        self.assertEqual((m["fichiers"], m["lignes"], m["octets"]), (2, 8, 16))
        self.assertEqual(m["budgets"]["lignes"], {"budget": 10, "mesure": 8, "pct": 80})
        self.assertEqual(m["budgets"]["octets"], {"budget": 1000, "mesure": 16, "pct": 1})
        self.assertEqual(m["plus_gros"], {"chemin": "m/b.txt", "lignes": 5, "pct": 25})
        n = self.bloc(carte, "n")
        self.assertEqual(set(n["budgets"]), {"lignes"})
        self.assertEqual(n["budgets"]["lignes"]["pct"], 50)

    def test_pct_plus_gros_nul_sans_plafond(self):
        self.ecrire("m/a.txt", b"a\n" * 3)
        self.declarer([{"nom": "m", "chemins": ["m/**"], "lignes": 7}])
        m = self.bloc(self.carte(), "m")
        self.assertEqual(m["budgets"]["lignes"]["pct"], 42)
        self.assertEqual(m["plus_gros"]["lignes"], 3)
        self.assertIsNone(m["plus_gros"]["pct"])

    def test_plafond_en_option_prime_sur_le_fichier(self):
        self.ecrire("m/a.txt", b"a\n" * 5)
        self.declarer([{"nom": "m", "chemins": ["m/**"]}], plafond_lignes=1000)
        self.assertEqual(self.bloc(self.carte(), "m")["plus_gros"]["pct"], 0)
        carte = self.carte("--plafond-lignes", "10")
        self.assertEqual(self.bloc(carte, "m")["plus_gros"]["pct"], 50)
        self.assertEqual(carte["plus_proches"][0]["budget"], 10)
        self.assertEqual(carte["plus_proches"][0]["pct"], 50)

    def test_compression_gzip(self):
        a, b = b"abcdefgh\n" * 500, b"01234567\n" * 500
        for dossier in ("g", "brut"):
            self.ecrire(f"{dossier}/a.txt", a)
            self.ecrire(f"{dossier}/b.txt", b)
        self.declarer([{"nom": "g", "chemins": ["g/**"], "octets": 100000,
                        "compression": "gzip"},
                       {"nom": "brut", "chemins": ["brut/**"], "octets": 100000}])
        carte = self.carte()
        brut, g = self.bloc(carte, "brut"), self.bloc(carte, "g")
        self.assertEqual(brut["octets"], len(a) + len(b))
        self.assertEqual(g["lignes"], 1000)
        # Compression fichier par fichier (critère 12 de registre/0049), plus de concaténation.
        attendu = sum(len(gzip.compress(c, compresslevel=9, mtime=0)) for c in (a, b))
        self.assertEqual(g["octets"], attendu)
        self.assertEqual(g["budgets"]["octets"]["mesure"], g["octets"])


class Etats(Base):
    """Critère 3, et le seuil."""

    def projet(self):
        self.ecrire("bas/a.txt", b"l\n" * 10)
        self.ecrire("haut/a.txt", b"l\n" * 8)
        self.ecrire("plein/a.txt", b"l\n" * 10)
        self.ecrire("mixte/a.txt", b"l\n" * 2)
        self.ecrire("libre/a.txt", b"l\n" * 50)
        self.declarer([{"nom": "bas", "chemins": ["bas/**"], "lignes": 100},
                       {"nom": "haut", "chemins": ["haut/**"], "lignes": 10},
                       {"nom": "plein", "chemins": ["plein/**"], "lignes": 10},
                       {"nom": "mixte", "chemins": ["mixte/**"], "lignes": 100, "octets": 3},
                       {"nom": "libre", "chemins": ["libre/**"]}])

    def etats(self, carte):
        return {b["nom"]: b["etat"] for b in carte["blocs"]}

    def test_etats_au_seuil_par_defaut(self):
        self.projet()
        carte = self.carte()
        self.assertEqual(self.etats(carte), {"bas": "ok", "haut": "alerte", "plein": "dépassé",
                                             "mixte": "dépassé", "libre": "sans budget"})
        self.assertEqual(self.bloc(carte, "libre")["budgets"], {})

    def test_seuil_en_option(self):
        self.projet()
        self.assertEqual(self.etats(self.carte("--seuil", "90"))["haut"], "ok")
        etats = self.etats(self.carte("--seuil", "5"))
        self.assertEqual(etats["bas"], "alerte")
        self.assertEqual(etats["plein"], "dépassé")

    def test_code_zero_meme_depasse(self):
        self.projet()
        code, _, err = self.lancer(*self.options())
        self.assertEqual(code, 0, err)


class PlusProches(Base):
    """Critère 4."""

    def test_cinq_plus_forts_pourcentages(self):
        self.ecrire("alpha/x.txt", b"l\n" * 90)
        self.ecrire("beta/x.txt", b"l\n" * 70)
        self.ecrire("gamma/x.txt", b"abcdefghi\n" * 60)
        self.ecrire("delta/x.txt", b"l\n" * 190)
        self.ecrire("epsilon/x.txt", b"l\n" * 10)
        self.declarer([{"nom": "alpha", "chemins": ["alpha/**"], "lignes": 100},
                       {"nom": "beta", "chemins": ["beta/**"], "lignes": 100},
                       {"nom": "gamma", "chemins": ["gamma/**"], "octets": 1000},
                       {"nom": "delta", "chemins": ["delta/**"], "lignes": 1000},
                       {"nom": "epsilon", "chemins": ["epsilon/**"], "lignes": 100}],
                      plafond_lignes=200)
        proches = self.carte()["plus_proches"]
        self.assertEqual([p["pct"] for p in proches], [95, 90, 70, 60, 45])
        self.assertEqual([p["mesure"] for p in proches], [190, 90, 70, 600, 90])
        self.assertEqual([p["budget"] for p in proches], [200, 100, 100, 1000, 200])
        attendus = ["delta/x.txt", "alpha", "beta", "gamma", "alpha/x.txt"]
        for p, nom in zip(proches, attendus):
            self.assertIn(nom, p["quoi"])


class HorsCarte(Base):
    """Critère 5."""

    def test_nombre_et_cinq_plus_gros(self):
        self.ecrire("in/a.txt", b"a\n")
        chemins = {7: "z/sous/f7.txt", 6: "f6.txt", 5: "y/f5.txt", 4: "z/f4.txt",
                   3: "f3.txt", 2: "y/f2.txt", 1: "f1.txt"}
        for n, chemin in chemins.items():
            self.ecrire(chemin, b"x\n" * n)
        self.declarer([{"nom": "in", "chemins": ["in/**"]}])
        hors = self.carte()["hors_carte"]
        self.assertEqual(hors["nombre"], 7)
        self.assertEqual([f["chemin"] for f in hors["plus_gros"]],
                         [chemins[n] for n in (7, 6, 5, 4, 3)])
        self.assertEqual(hors["plus_gros"][0], {"chemin": "z/sous/f7.txt", "lignes": 7,
                                                "octets": 14})


class SansFichierDeBlocs(Base):
    """Critère 6."""

    def projet(self):
        self.ecrire("main.py", "print(1)\n")
        self.ecrire("app/a.py", "a\n")
        self.ecrire("lib/sous/b.py", "b\n")
        self.ecrire(".cache/c.py", "c\n")

    def test_dossiers_de_premier_niveau(self):
        self.projet()
        carte = self.carte(std=False, cwd=self.racine)
        self.assertTrue(carte["sans_blocs"])
        self.assertEqual({b["nom"] for b in carte["blocs"]}, {"app", "lib", "racine"})
        self.assertEqual({b["etat"] for b in carte["blocs"]}, {"sans budget"})
        self.assertEqual(self.bloc(carte, "racine")["plus_gros"]["chemin"], "main.py")
        self.assertIsNone(self.bloc(carte, "lib")["plus_gros"]["pct"])
        sortie = self.texte(std=False, cwd=self.racine)
        self.assertIn("déclar", sortie.lower())

    def test_blocs_json_a_la_racine_par_defaut(self):
        self.projet()
        self.ecrire("blocs.json", json.dumps({"blocs": [{"nom": "tout_app",
                                                         "chemins": ["app/**"]}]}))
        carte = self.carte("--racine", str(self.racine), std=False)
        self.assertFalse(carte["sans_blocs"])
        self.assertEqual(self.bloc(carte, "tout_app")["fichiers"], 1)
        self.assertNotIn("lib", {b["nom"] for b in carte["blocs"]})


class Dependances(Base):
    """Critère 7."""

    SOURCES = {
        "jsimp/a.js": "// rien\nimport { u } from \"../cible/u.js\";\n",
        "jsdyn/a.js": "const a = 1;\n\n\nconst m = await import(\"../cible/v.js\");\n",
        "jsreq/a.js": "const w = require('../cible/w.js');\n",
        "jsexp/a.js": "// un\n// deux\nexport { x } from \"../cible/x.js\";\n",
        "tsimp/a.ts": "// type\nimport { T } from \"../cible/t\";\n",
        "htsrc/p.html": ("<html>\n<script src=\"https://exemple.org/e.js\"></script>\n"
                         "<script src=\"../cible/s.js\"></script>\n</html>\n"),
        "hthref/p.html": "<html>\n<link rel=\"stylesheet\" href=\"../cible/style.css\">\n"
                         "<a href=\"#haut\">haut</a>\n</html>\n",
        "pyimp/m.py": "\"\"\"Doc.\"\"\"\nimport os\nimport cible.mod\n",
        "pyfrom/m.py": "from cible.mod2 import f\n",
        "pyrel/sous/x.py": "import sys\nfrom ..outil.aide import g\n",
    }
    ATTENDU = {"jsimp": ("jsimp/a.js", 2), "jsdyn": ("jsdyn/a.js", 4),
               "jsreq": ("jsreq/a.js", 1), "jsexp": ("jsexp/a.js", 3),
               "tsimp": ("tsimp/a.ts", 2), "htsrc": ("htsrc/p.html", 3),
               "hthref": ("hthref/p.html", 2), "pyimp": ("pyimp/m.py", 3),
               "pyfrom": ("pyfrom/m.py", 1), "pyrel": ("pyrel/sous/x.py", 2)}

    def test_imports_resolus_en_blocs(self):
        for chemin, contenu in self.SOURCES.items():
            self.ecrire(chemin, contenu)
        for cible in ("u.js", "v.js", "w.js", "x.js", "t.ts", "s.js", "style.css",
                      "mod.py", "mod2.py"):
            self.ecrire(f"cible/{cible}", "// cible\n")
        self.ecrire("pyrel/outil/aide.py", "def g():\n    pass\n")
        blocs = [{"nom": nom, "chemins": [f"{nom}/**"]} for nom in self.ATTENDU if nom != "pyrel"]
        blocs.append({"nom": "pyrel", "chemins": ["pyrel/sous/**"]})
        blocs.append({"nom": "cible", "chemins": ["cible/**", "pyrel/outil/**"]})
        self.declarer(blocs)
        deps = self.carte()["dependances"]
        noms = {b["nom"] for b in blocs}
        for d in deps:
            self.assertIn(d["de"], noms)
            self.assertIn(d["vers"], noms)
        for de, (fichier, ligne) in self.ATTENDU.items():
            trouves = [d for d in deps if d["de"] == de and d["vers"] == "cible"]
            self.assertEqual(len(trouves), 1, f"{de} -> cible : {deps}")
            self.assertEqual((trouves[0]["fichier"], trouves[0]["ligne"]), (fichier, ligne))

    def test_hors_du_sens_declare(self):
        self.ecrire("ui/a.js", "// a\n// b\nimport { d } from \"../donnees/d.js\";\n")
        self.ecrire("ui/b.js", "import { c } from \"../commun/c.js\";\n")
        self.ecrire("donnees/d.js", "export const d = 1;\n")
        self.ecrire("commun/c.js", "export const c = 1;\n")
        autres = [{"nom": "commun", "chemins": ["commun/**"]},
                  {"nom": "donnees", "chemins": ["donnees/**"]}]
        self.declarer([{"nom": "ui", "chemins": ["ui/**"], "depend_de": ["commun"]}] + autres)
        deps = self.carte()["dependances"]
        self.assertIn({"de": "ui", "vers": "donnees", "fichier": "ui/a.js", "ligne": 3}, deps)
        lignes = self.texte().splitlines()
        indices = [i for i, ligne in enumerate(lignes) if "hors du sens déclaré" in ligne]
        self.assertTrue(indices, "\n".join(lignes))
        extrait = "\n".join(lignes[indices[0]:indices[0] + 3])
        self.assertIn("donnees", extrait)
        self.assertIn("ui/a.js", extrait)
        self.assertRegex(extrait, r"\b3\b")
        self.declarer([{"nom": "ui", "chemins": ["ui/**"],
                        "depend_de": ["commun", "donnees"]}] + autres)
        self.assertNotIn("hors du sens déclaré", self.texte())


class Doublons(Base):
    """Critère 8."""

    def test_fenetres_de_six_lignes(self):
        commun, autre = lignes_code("C", 8), lignes_code("K", 6)
        courtes = [f"s{i} = {i}" for i in range(6)]
        self.ecrire("dup/a.py", texte_de(lignes_code("ua", 3) + commun + lignes_code("ub", 2)
                                         + autre + lignes_code("uc", 2) + courtes
                                         + lignes_code("ud", 2)))
        decale = []
        for i, ligne in enumerate(commun):
            decale += ["    " + ligne + "  "] + ([""] if i % 3 == 0 else [])
        self.ecrire("dup/b.py", texte_de(lignes_code("va", 3) + decale + lignes_code("vb", 3)))
        self.ecrire("dup/c.py", texte_de(lignes_code("wa", 2) + autre + lignes_code("wb", 2)))
        self.ecrire("dup/d.py", texte_de(lignes_code("xa", 2) + courtes + lignes_code("xb", 2)))
        self.declarer([{"nom": "dup", "chemins": ["dup/**"]}])
        doublons = self.carte()["doublons"]
        paires = [(frozenset((d["a"], d["b"])), d["fenetres"]) for d in doublons]
        self.assertEqual(paires, [(frozenset(("dup/a.py", "dup/b.py")), 3),
                                  (frozenset(("dup/a.py", "dup/c.py")), 1)])

    def test_cinq_paires_au_plus(self):
        commun = lignes_code("C", 6)
        for i in range(7):
            self.ecrire(f"t/f{i}.py", texte_de(lignes_code(f"u{i}", 2) + commun
                                               + lignes_code(f"v{i}", 2)))
        self.declarer([{"nom": "t", "chemins": ["t/**"]}])
        doublons = self.carte()["doublons"]
        self.assertEqual(len(doublons), 5)
        self.assertTrue(all(d["fenetres"] == 1 and d["a"] != d["b"] for d in doublons))


class UnePage(Base):
    """Critère 9."""

    def projet(self):
        pcts = {}
        for i in range(20):
            nom, pct = f"b{i:02d}", (i * 7) % 20 * 5 + 2
            pcts[nom] = pct
            self.ecrire(f"{nom}/x.txt", b"ligne\n" * pct)
        self.declarer([{"nom": nom, "chemins": [f"{nom}/**"], "lignes": 100} for nom in pcts])
        return pcts

    def test_vingt_blocs_en_soixante_lignes_triees(self):
        pcts = self.projet()
        lignes = self.texte().splitlines()
        self.assertLessEqual(len(lignes), 60, "\n".join(lignes))
        premieres = {}
        for i, ligne in enumerate(lignes):
            for nom in pcts:
                if nom not in premieres and re.search(rf"\b{nom}\b", ligne):
                    premieres[nom] = i
        self.assertEqual(set(premieres), set(pcts), "\n".join(lignes))
        ordre = sorted(premieres, key=lambda nom: (premieres[nom], -pcts[nom]))
        self.assertEqual(ordre, sorted(pcts, key=lambda nom: -pcts[nom]), "\n".join(lignes))

    def test_json_memes_donnees(self):
        pcts = self.projet()
        carte = self.carte()
        self.assertEqual({b["nom"]: b["budgets"]["lignes"]["pct"] for b in carte["blocs"]}, pcts)
        self.assertTrue(all(b["etat"] in ETATS for b in carte["blocs"]))
        self.assertEqual(set(carte), {"blocs", "plus_proches", "hors_carte", "dependances",
                                      "doublons", "sans_blocs", "fichiers", "plafond_lignes",
                                      "seuil", "source"})
        self.assertEqual(carte["fichiers"], 20)


class ErreursDUsage(Base):
    """Code 2 : racine absente, JSON illisible, bloc sans chemins."""

    def verifier_code_2(self, *args):
        code, _, err = self.lancer(*args)
        self.assertEqual(code, 2, err)
        self.assertNotIn("Traceback", err)

    def test_racine_absente(self):
        self.verifier_code_2("--racine", str(self.base / "inexistant"))

    def test_json_illisible(self):
        self.ecrire("a.txt", "a\n")
        self.fichier_blocs.write_text("{pas du json", encoding="utf-8")
        self.verifier_code_2(*self.options())

    def test_bloc_sans_chemins(self):
        self.ecrire("a.txt", "a\n")
        self.declarer([{"nom": "x"}])
        self.verifier_code_2(*self.options())


if __name__ == "__main__":
    unittest.main()
