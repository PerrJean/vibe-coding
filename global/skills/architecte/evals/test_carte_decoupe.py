"""Tests de la découpe de outils/ (critère 11 de registre/0049), lue sur le disque.

Sept modules ; aucun n'importe carte.py ; rendu.py n'importe aucun module local ; 400 lignes au
plus par fichier, 80 par fonction ; en-têtes de carte.py et imports.py à jour.
"""
import ast
import unittest
from pathlib import Path

OUTILS = Path(__file__).resolve().parent.parent / "outils"
MODULES = ("carte", "blocs", "imports", "fichiers", "doublons", "poids", "rendu")
LIGNES_MAX, FONCTION_MAX = 400, 80


def modules_importes(arbre):
    """Premiers noms des modules importés, relatifs compris (« from . import x » rend x)."""
    noms = set()
    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.Import):
            noms.update(a.name.split(".")[0] for a in noeud.names)
        elif isinstance(noeud, ast.ImportFrom):
            if noeud.module:
                noms.add(noeud.module.split(".")[0])
            if noeud.level and not noeud.module:
                noms.update(a.name for a in noeud.names)
    return noms


class Decoupe(unittest.TestCase):
    """Critère 11."""

    def sources(self):
        """nom -> texte de chaque module ; échoue si l'un manque."""
        absents = [m for m in MODULES if not (OUTILS / f"{m}.py").is_file()]
        self.assertEqual(absents, [], f"modules absents de {OUTILS}")
        return {m: (OUTILS / f"{m}.py").read_text(encoding="utf-8") for m in MODULES}

    def test_sept_modules(self):
        self.assertEqual(sorted(self.sources()), sorted(MODULES))

    def test_aucun_module_n_importe_carte(self):
        for nom, texte in self.sources().items():
            if nom != "carte":
                with self.subTest(module=nom):
                    self.assertNotIn("carte", modules_importes(ast.parse(texte)))

    def test_rendu_n_importe_aucun_module_local(self):
        importes = modules_importes(ast.parse(self.sources()["rendu"]))
        self.assertEqual(importes & set(MODULES), set())

    def test_400_lignes_au_plus_par_fichier(self):
        for nom, texte in self.sources().items():
            with self.subTest(module=nom):
                self.assertLessEqual(texte.count("\n"), LIGNES_MAX)

    def test_80_lignes_au_plus_par_fonction(self):
        for nom, texte in self.sources().items():
            for noeud in ast.walk(ast.parse(texte)):
                if isinstance(noeud, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    with self.subTest(fonction=f"{nom}.{noeud.name}"):
                        taille = noeud.end_lineno - noeud.lineno + 1
                        self.assertLessEqual(taille, FONCTION_MAX)


class EnTetes(unittest.TestCase):
    """Critère 11 : les en-têtes décrivent chaque option, champ et règle ajoutés."""

    def entete(self, nom):
        chemin = OUTILS / f"{nom}.py"
        self.assertTrue(chemin.is_file(), chemin)
        return (ast.get_docstring(ast.parse(chemin.read_text(encoding="utf-8"))) or "").lower()

    def test_entete_de_carte(self):
        entete = self.entete("carte")
        for mot in ("--paires", "--doublons-blocs", "--depuis", "entree", '"doublons"',
                    "servi", "socle", "hotspot", "renomm", '".js"', "fichier par fichier",
                    "racine_servie", "non compté"):
            with self.subTest(mot=mot):
                self.assertIn(mot, entete)

    def test_entete_de_imports(self):
        entete = self.entete("imports")
        for mot in ("importmap", "scopes", "<!--", "commentaire", "import type",
                    "expression régulière", "racine_servie"):
            with self.subTest(mot=mot):
                self.assertIn(mot, entete)


if __name__ == "__main__":
    unittest.main()
