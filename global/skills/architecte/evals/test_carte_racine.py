"""Tests de outils/carte.py : racine et lecture sûres.

fsmonitor jamais lancé, jonctions Windows, racine passée par un lien, git en erreur.
"""
import os
import shutil
import subprocess
import unittest

from test_carte import Base, environnement

WINDOWS = os.name == "nt"
GIT = shutil.which("git")


class AvecGit(Base):
    def git(self, *args, check=True):
        return subprocess.run(["git", *args], cwd=self.racine, env=environnement(),
                              check=check, capture_output=True)

    def jonction(self, lien, cible):
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(lien), str(cible)],
                           capture_output=True)
        if r.returncode:
            self.skipTest(f"jonction impossible ici : {r.stderr!r}")

    def dehors(self):
        dehors = self.base / "dehors"
        dehors.mkdir()
        (dehors / "f.txt").write_bytes(b"s\n" * 1000)
        return dehors

    def verifier_seul_app(self, carte, source):
        self.assertEqual(carte["source"], source)
        self.assertEqual(carte["fichiers"], 1)
        app = self.bloc(carte, "app")
        self.assertEqual((app["fichiers"], app["lignes"]), (1, 1))
        self.assertEqual(carte["hors_carte"]["nombre"], 0)


@unittest.skipUnless(GIT, "git absent")
class Fsmonitor(AvecGit):
    """Un core.fsmonitor du dépôt n'est jamais lancé par la carte."""

    def test_fsmonitor_jamais_lance(self):
        temoin = self.base / "temoin"
        self.ecrire("app/a.txt", b"a\n")
        self.git("init", "-q")
        self.git("add", "app/a.txt")
        # git ajoute des arguments à la commande : le « # » les neutralise.
        self.git("config", "core.fsmonitor", f"touch '{temoin.as_posix()}'; exit 1 #")
        self.git("ls-files", check=False)
        if not temoin.exists():
            self.skipTest("git ls-files ne lance pas core.fsmonitor sur cette plateforme")
        temoin.unlink()
        self.declarer([{"nom": "app", "chemins": ["app/**"]}])
        carte = self.carte()
        self.assertFalse(temoin.exists(), "la carte a lancé core.fsmonitor")
        self.assertEqual(carte["source"], "git")


@unittest.skipUnless(WINDOWS, "jonctions : Windows seulement")
class Jonctions(AvecGit):
    """Une jonction hors racine n'est jamais lue ; une jonction intérieure ne double rien."""

    def projet_dehors(self):
        self.ecrire("app/a.txt", b"a\n")
        self.jonction(self.racine / "app" / "jonc", self.dehors())
        self.declarer([{"nom": "app", "chemins": ["app/**"]}])

    def test_dehors_sur_le_disque(self):
        self.projet_dehors()
        self.verifier_seul_app(self.carte(), "disque")

    @unittest.skipUnless(GIT, "git absent")
    def test_dehors_en_mode_git(self):
        self.projet_dehors()
        self.git("init", "-q")
        self.git("add", "app/a.txt", "app/jonc/f.txt")
        self.assertIn(b"app/jonc/f.txt", self.git("ls-files").stdout)
        self.verifier_seul_app(self.carte(), "git")

    def projet_interieur(self):
        self.ecrire("app/a.txt", b"a\n")
        self.ecrire("lib/b.txt", b"b\nb\nb\n")
        self.jonction(self.racine / "app" / "vers_lib", self.racine / "lib")
        self.jonction(self.racine / "app" / "vers_racine", self.racine)
        self.declarer([{"nom": "app", "chemins": ["app/**"]},
                       {"nom": "lib", "chemins": ["lib/**"]}])

    def verifier_une_fois(self, carte):
        self.assertEqual(carte["fichiers"], 2)
        blocs = carte["blocs"]
        self.assertEqual(sum(b["fichiers"] for b in blocs) + carte["hors_carte"]["nombre"], 2)
        self.assertEqual(sum(b["lignes"] for b in blocs), 4)

    def test_interieures_sur_le_disque(self):
        self.projet_interieur()
        self.verifier_une_fois(self.carte())

    @unittest.skipUnless(GIT, "git absent")
    def test_interieures_en_mode_git(self):
        self.projet_interieur()
        self.git("init", "-q")
        self.git("add", "app/a.txt", "lib/b.txt", "app/vers_lib/b.txt",
                 "app/vers_racine/lib/b.txt")
        self.assertEqual(len(self.git("ls-files").stdout.split()), 4)
        carte = self.carte()
        self.assertEqual(carte["source"], "git")
        self.verifier_une_fois(carte)


class RacineResolue(AvecGit):
    """--racine passée par un lien : même carte que par le chemin réel."""

    def projet(self):
        self.ecrire("app/a.js", "import { b } from \"../lib/b.js\";\n")
        self.ecrire("lib/b.js", "export const b = 1;\n")
        self.ecrire("seul.txt", "x\ny\n")
        self.declarer([{"nom": "app", "chemins": ["app/**"], "lignes": 10},
                       {"nom": "lib", "chemins": ["lib/**"]}], plafond_lignes=100)

    def comparer(self, lien):
        reelle = self.carte()
        par_lien = self.carte("--racine", str(lien))
        self.assertEqual(par_lien, reelle)
        self.assertEqual(reelle["fichiers"], 3)
        self.assertEqual(len(reelle["dependances"]), 1)

    def test_par_lien_symbolique(self):
        self.projet()
        lien = self.base / "lien_projet"
        try:
            os.symlink(self.racine, lien, target_is_directory=True)
        except (OSError, NotImplementedError) as e:
            self.skipTest(f"lien symbolique impossible ici : {e}")
        self.comparer(lien)

    @unittest.skipUnless(WINDOWS, "jonctions : Windows seulement")
    def test_par_jonction(self):
        self.projet()
        lien = self.base / "jonc_projet"
        self.jonction(lien, self.racine)
        self.comparer(lien)


@unittest.skipIf(WINDOWS, "faux git : un .cmd n'est pas trouvé par subprocess sous Windows")
@unittest.skipUnless(GIT, "git absent")
class GitEnErreur(AvecGit):
    """Un dépôt dont git échoue : la sortie le dit, et les fichiers viennent du disque."""

    def test_git_qui_echoue(self):
        self.ecrire("app/a.txt", b"a\n")
        self.git("init", "-q")
        self.git("add", "app/a.txt")
        faux = self.base / "fauxbin"
        faux.mkdir()
        (faux / "git").write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        (faux / "git").chmod(0o755)
        env = dict(environnement(), PATH=str(faux))
        self.declarer([{"nom": "app", "chemins": ["app/**"]}])
        carte = self.carte(env=env)
        self.assertEqual(carte["source"], "disque")
        self.assertEqual(self.bloc(carte, "app")["fichiers"], 1)
        texte = self.texte(env=env)
        self.assertNotIn("aucun suivi par git", texte)
        lignes = [l.lower() for l in texte.splitlines()]
        self.assertTrue(any("erreur" in l and "git" in l for l in lignes), texte)


if __name__ == "__main__":
    unittest.main()
