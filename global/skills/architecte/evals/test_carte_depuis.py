"""Tests de outils/carte.py : --depuis (critère 20 de registre/0049) et une page (critère 21).

Un dépôt git jetable, construit une fois : la racine de la carte est un sous-dossier du dépôt,
les dates des commits sont fixées (heure locale), un fichier y porte un accent, un autre est
renommé, un autre supprimé, une branche est fusionnée sans avance rapide.
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from aide_carte import BaseEnProcessus, appeler
from test_carte import environnement, lignes_code, texte_de
from test_carte_racine import WINDOWS, faux_git

GIT = shutil.which("git")
CLES_1_0 = {"blocs", "plus_proches", "hors_carte", "dependances", "doublons", "sans_blocs",
            "fichiers", "plafond_lignes", "seuil", "source"}
LIGNE_SANS_GIT = "--depuis : aucun dépôt git lu, modifications non comptées."


def git(dossier, *args, date=None):
    env = environnement()
    if date:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=essai",
                    "-c", "core.autocrlf=false", "-c", "commit.gpgsign=false", *args],
                   cwd=dossier, env=env, check=True, capture_output=True)


def js(n, version):
    """n lignes, la première porte la version : chaque version change le contenu."""
    return texte_de([f"// version {version}"] + lignes_code("j", n - 1))


@unittest.skipUnless(GIT, "git absent")
class Depuis(unittest.TestCase):
    """Critère 20, source git. Depuis le 2026-03-01 : a.js 2 commits × 10 lignes,
    nouveau.js 2 × 7 (renommé le 03-03), lib/c.js 2 × 7 (dont un sur la branche fusionnée),
    donnée.js 1 × 5, d1.js 1 × 2, d2.js 1 × 1, img.bin 1 × 0 lignes ; vieux.txt supprimé ;
    dehors.txt hors de la racine."""

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.depot = Path(tmp.name) / "depot"
        cls.racine = cls.depot / "projet"
        cls.racine.mkdir(parents=True)
        cls.blocs = Path(tmp.name) / "blocs.json"
        cls.blocs.write_text(json.dumps({"blocs": [{"nom": "app", "chemins": ["app/**"]},
                                                   {"nom": "lib", "chemins": ["lib/**"]}]}),
                             encoding="utf-8")
        git(cls.depot, "init", "-q", "-b", "principal")
        cls.etape("2026-01-10 12:00:00", {"app/a.js": js(10, 0), "app/b.js": js(3, 0),
                                          "app/donnée.js": js(5, 0), "app/ancien.js": js(7, 0),
                                          "app/d1.js": js(2, 0), "app/d2.js": js(1, 0),
                                          "app/img.bin": b"\x00\x00", "lib/c.js": js(7, 0),
                                          "app/vieux.txt": "v0\n", "../dehors.txt": "0\n"})
        cls.etape("2026-02-28 23:59:00", {"app/a.js": js(10, 1), "../dehors.txt": "1\n"})
        cls.etape("2026-03-01 00:00:00", {"app/a.js": js(10, 2), "app/donnée.js": js(5, 2),
                                          "../dehors.txt": "2\n"})
        cls.etape("2026-03-02 10:00:00", {"app/ancien.js": js(7, 3), "app/vieux.txt": "v3\n"})
        git(cls.racine, "mv", "app/ancien.js", "app/nouveau.js")
        cls.etape("2026-03-03 10:00:00", {})
        cls.etape("2026-03-04 10:00:00", {"app/nouveau.js": js(7, 5), "app/a.js": js(10, 5),
                                          "app/d1.js": js(2, 5)})
        cls.etape("2026-03-05 10:00:00", {"lib/c.js": js(7, 6), "app/d2.js": js(1, 6)})
        git(cls.depot, "checkout", "-q", "-b", "cote")
        cls.etape("2026-03-06 09:00:00", {"lib/c.js": js(7, 7)})
        git(cls.depot, "checkout", "-q", "principal")
        cls.etape("2026-03-06 10:00:00", {"app/img.bin": b"\x00\x08"})
        git(cls.depot, "merge", "-q", "--no-ff", "-m", "fusion", "cote",
            date="2026-03-07 10:00:00")
        git(cls.racine, "rm", "-q", "app/vieux.txt")
        cls.etape("2026-03-08 10:00:00", {})

    @classmethod
    def etape(cls, date, contenus):
        for rel, contenu in contenus.items():
            chemin = cls.racine / rel
            chemin.parent.mkdir(parents=True, exist_ok=True)
            chemin.write_bytes(contenu.encode("utf-8") if isinstance(contenu, str) else contenu)
        git(cls.depot, "add", "-A")
        git(cls.depot, "commit", "-q", "-m", date, date=date)

    def appeler(self, *args):
        code, sortie, err, appels = appeler(["--racine", self.racine, "--blocs", self.blocs,
                                             *args])
        self.assertEqual(code, 0, err)
        return sortie, appels

    def carte(self, *args):
        sortie, _ = self.appeler("--json", *args)
        return json.loads(sortie)

    def commits(self, carte):
        return {b["nom"]: b.get("commits") for b in carte["blocs"]}

    def test_un_seul_git_log_avec_l_option_aucun_sans(self):
        self.assertEqual(self.appeler("--json")[1], 0)
        self.assertEqual(self.appeler("--json", "--depuis", "2026-03-01")[1], 1)

    def test_commits_par_bloc(self):
        self.assertEqual(self.commits(self.carte("--depuis", "2026-03-01")),
                         {"app": 5, "lib": 2})

    def test_hotspots(self):
        depuis = self.carte("--depuis", "2026-03-01")["depuis"]
        self.assertEqual(set(depuis), {"date", "git", "hotspots"})
        self.assertEqual(depuis["date"], "2026-03-01")
        self.assertTrue(depuis["git"])
        attendus = [("app/a.js", 2, 10), ("app/nouveau.js", 2, 7), ("lib/c.js", 2, 7),
                    ("app/donnée.js", 1, 5), ("app/d1.js", 1, 2)]
        self.assertEqual(depuis["hotspots"],
                         [{"chemin": c, "commits": n, "lignes": l, "produit": n * l}
                          for c, n, l in attendus])

    def test_produit_nul_exclu(self):
        carte = self.carte("--depuis", "2026-03-05")
        self.assertEqual(self.commits(carte), {"app": 2, "lib": 2})
        self.assertEqual([h["chemin"] for h in carte["depuis"]["hotspots"]],
                         ["lib/c.js", "app/d2.js"])

    def test_git_log_par_un_chemin_absolu(self):
        """Revue 0049 : le git log passe par trouver_git, jamais par « git » cherché au lancement."""
        vrai_run, programmes = subprocess.run, []

        def noter(*args, **kwargs):
            commande = args[0] if args else kwargs.get("args")
            if isinstance(commande, (list, tuple)) and "log" in [str(c) for c in commande]:
                programmes.append(str(commande[0]))
            return vrai_run(*args, **kwargs)

        with mock.patch("subprocess.run", side_effect=noter):
            self.carte("--depuis", "2026-03-01")
        self.assertEqual(len(programmes), 1, programmes)
        self.assertTrue(os.path.isabs(programmes[0]), programmes)

    def test_variables_git_heritees_sans_effet(self):
        """Revue 0049 : un GIT_DIR hérité qui vise un autre dépôt ne change pas les commits."""
        with tempfile.TemporaryDirectory() as tmp:
            autre = Path(tmp)
            (autre / "app").mkdir()
            (autre / "app" / "a.js").write_text("x\n", encoding="utf-8")
            git(autre, "init", "-q")
            git(autre, "add", "-A")
            git(autre, "commit", "-q", "-m", "autre", date="2026-03-02 10:00:00")
            with mock.patch.dict(os.environ, {"GIT_DIR": str(autre / ".git")}):
                carte = self.carte("--depuis", "2026-03-01")
        self.assertEqual(self.commits(carte), {"app": 5, "lib": 2})

    def test_texte_colonne_commits_et_hotspots(self):
        lignes = self.appeler("--depuis", "2026-03-01")[0].splitlines()
        tout = "\n".join(lignes)
        entete = [l for l in lignes if l.strip().startswith("bloc ") and "état" in l]
        self.assertEqual(len(entete), 1, tout)
        self.assertIn("commits", entete[0])
        titres = [i for i, l in enumerate(lignes) if l.startswith("Hotspots")]
        self.assertEqual(len(titres), 1, tout)
        suite = [l for l in lignes[titres[0] + 1:titres[0] + 6] if "app/a.js" in l]
        self.assertEqual(len(suite), 1, tout)
        self.assertRegex(suite[0], r"\b2\b.*\b10\b.*\b20\b")

    def test_json_sans_option_inchange(self):
        self.assertIn("depuis", self.carte("--depuis", "2026-03-01"))
        carte = self.carte()
        self.assertEqual(set(carte), CLES_1_0)
        self.assertTrue(all("commits" not in b for b in carte["blocs"]))


class DepuisSansGit(BaseEnProcessus):
    """Critère 20 : date invalide, source disque, git en erreur."""

    def projet(self):
        self.ecrire("app/a.js", "export const a = 1;\n")
        self.declarer([{"nom": "app", "chemins": ["app/**"]}])

    def test_date_invalide(self):
        self.projet()
        self.verifier_code(0, "--depuis", "2026-03-01")
        for date in ("2026-02-30", "2026-3-1", "hier", "2026-03-01T00:00", "01/03/2026",
                     "２０２６-０３-０１"):
            with self.subTest(date=date):
                self.verifier_code(2, "--depuis", date)

    def test_source_disque(self):
        self.projet()
        lignes = [l.strip() for l in self.texte("--depuis", "2026-03-01").splitlines()]
        self.assertIn(LIGNE_SANS_GIT, lignes)
        self.assertFalse(self.carte("--depuis", "2026-03-01")["depuis"]["git"])

    @unittest.skipUnless(GIT, "git absent")
    def test_git_en_erreur(self):
        self.projet()
        (self.racine / ".git").mkdir()
        faux_git(self.base / "fauxbin", ("exit 1", "exit /b 1"))
        chemin = os.pathsep.join([str(self.base / "fauxbin")]
                                 + ([os.environ.get("SystemRoot", r"C:\Windows") + r"\System32"]
                                    if WINDOWS else []))
        with mock.patch.dict(os.environ, {"PATH": chemin}):
            sortie = self.texte("--depuis", "2026-03-01")
        self.assertIn(LIGNE_SANS_GIT, [l.strip() for l in sortie.splitlines()])


@unittest.skipUnless(GIT, "git absent")
class UnePageAvecOptions(BaseEnProcessus):
    """Critère 21 : vingt blocs, trois entrées, --depuis, --paires 8 : 75 lignes au plus."""

    def projet(self, entrees):
        blocs = []
        for i in range(20):
            nom = f"b{i:02d}"
            self.ecrire(f"{nom}/x.txt", b"ligne\n" * ((i * 7) % 20 * 5 + 2))
            bloc = {"nom": nom, "chemins": [f"{nom}/**"], "lignes": 100, "octets": 100000}
            if i < entrees:
                self.ecrire(f"{nom}/index.html", "<script type=\"module\" src=\"m.js\"></script>\n")
                self.ecrire(f"{nom}/m.js", "export const m = 1;\n")
                bloc["entree"] = f"{nom}/index.html"
            if 3 <= i < 8:
                self.ecrire(f"{nom}/d.py", texte_de(lignes_code(f"u{i}", 2) + lignes_code("C", 6)
                                                    + lignes_code(f"v{i}", 2)))
            blocs.append(bloc)
        self.declarer(blocs)

    def test_soixante_quinze_lignes_au_plus(self):
        self.projet(3)
        git(self.racine, "init", "-q")
        git(self.racine, "add", "-A")
        git(self.racine, "commit", "-q", "-m", "un", date="2026-03-10 10:00:00")
        lignes = self.texte("--depuis", "2026-03-01", "--paires", "8").splitlines()
        tout = "\n".join(lignes)
        self.assertLessEqual(len(lignes), 75, tout)
        for titre in ("Poids servi, par entrée :", "Hotspots"):
            self.assertTrue(any(l.startswith(titre) for l in lignes), tout)
        self.assertEqual(len([l for l in lignes if "fenêtre" in l]), 8, tout)

    def test_json_sans_option_nouvelle_garde_les_cles(self):
        self.projet(1)
        carte = self.carte()
        self.assertIn("servi", self.bloc(carte, "b00"))
        self.assertEqual(set(carte), CLES_1_0)


if __name__ == "__main__":
    unittest.main()
