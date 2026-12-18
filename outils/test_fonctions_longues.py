"""Tests de modele/.githooks/fonctions_longues.py (registre/0068, critère 6) : noms par l'argument
ou par l'entrée standard, sans limite de longueur de ligne de commande ; fichiers illisibles ignorés.
Lancement : python -m unittest outils/test_fonctions_longues.py
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.environ.get("FONCTIONS_LONGUES_SCRIPT") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "modele", ".githooks", "fonctions_longues.py")
LONGUE = "def longue():\n" + "    x = 1\n" * 90
COURTE = "def courte():\n    return 1\n"


class FonctionsLongues(unittest.TestCase):

    def setUp(self):
        self.dossier = tempfile.mkdtemp(prefix="fonctions-longues-")
        self.addCleanup(shutil.rmtree, self.dossier, True)

    def ecrire(self, nom, contenu):
        with open(os.path.join(self.dossier, nom), "wb") as f:
            f.write(contenu.encode("utf-8") if isinstance(contenu, str) else contenu)

    def lancer(self, *args, entree=b""):
        r = subprocess.run([sys.executable, "-I", SCRIPT, "80"] + list(args), cwd=self.dossier,
                           input=entree, capture_output=True)
        return r.returncode, r.stdout, r.stderr

    def test_par_argument(self):
        self.ecrire("a.py", LONGUE)
        self.ecrire("b.py", COURTE)
        self.assertEqual(self.lancer("a.py", "b.py"),
                         (0, b"a.py:1 longue : 91 lignes. Scinder ou justifier\n", b""))

    def test_par_l_entree_standard_sans_limite_de_ligne_de_commande(self):
        noms = []
        for i in range(1500):   # environ 50 Ko de noms : au-delà de la limite de Windows
            nom = "module_au_nom_assez_long_pour_la_limite_%04d.py" % i
            self.ecrire(nom, LONGUE if i == 1499 else COURTE)
            noms.append(nom)
        code, sortie, erreur = self.lancer(entree="\n".join(noms).encode() + b"\n")
        self.assertEqual((code, erreur), (0, b""))
        self.assertEqual(sortie, b"%s:1 longue : 91 lignes. Scinder ou justifier\n" % noms[-1].encode())

    def test_nom_accentue_en_utf8(self):
        self.ecrire("été.py", LONGUE)
        code, sortie, _ = self.lancer(entree="été.py\n".encode())
        self.assertEqual((code, sortie), (0, "été.py:1 longue : 91 lignes. Scinder ou justifier\n".encode()))

    def test_fichiers_illisibles_ignores(self):
        self.ecrire("nul.py", b"x = 1\x00\n")
        self.ecrire("syntaxe.py", "def (:\n")
        self.ecrire("octets.py", b"\xff\xfe x\n")
        self.assertEqual(self.lancer("nul.py", "syntaxe.py", "octets.py", "absent.py"), (0, b"", b""))


if __name__ == "__main__":
    unittest.main()
