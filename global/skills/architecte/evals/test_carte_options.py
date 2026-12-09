"""Tests de outils/carte.py : plafonds par extension et par bloc, doublons réglables (critères 18
et 19 de registre/0049), sur des projets jetables.
"""
import unittest

from aide_carte import BaseEnProcessus
from test_carte import lignes_code, texte_de


def proches_fichiers(carte):
    """« fichier X, lignes » des plus proches -> (budget, pct)."""
    rendu = {}
    for p in carte["plus_proches"]:
        if p["quoi"].startswith("fichier "):
            rendu[p["quoi"][len("fichier "):].rsplit(",", 1)[0]] = (p["budget"], p["pct"])
    return rendu


class Plafonds(BaseEnProcessus):
    """Critère 18."""

    def lignes(self, chemin, n):
        self.ecrire(chemin, b"l\n" * n)

    def test_objet_par_extension(self):
        self.lignes("app/a.js", 40)
        self.lignes("app/b.css", 30)
        self.lignes("app/c.txt", 90)
        self.declarer([{"nom": "app", "chemins": ["app/**"]}],
                      plafond_lignes={".js": 100, ".css": 50})
        carte = self.carte()
        self.assertEqual(self.bloc(carte, "app")["plus_gros"],
                         {"chemin": "app/b.css", "lignes": 30, "pct": 60})
        self.assertEqual(proches_fichiers(carte), {"app/b.css": (50, 60), "app/a.js": (100, 40)})

    def test_extension_en_minuscules_dernier_suffixe(self):
        self.lignes("app/X.JS", 10)
        self.lignes("app/y.min.js", 20)
        self.lignes("app/z.js.txt", 30)
        self.declarer([{"nom": "app", "chemins": ["app/**"]}], plafond_lignes={".js": 100})
        self.assertEqual(proches_fichiers(self.carte()),
                         {"app/X.JS": (100, 10), "app/y.min.js": (100, 20)})

    def test_null_ou_extension_absente_non_confronte(self):
        self.lignes("app/a.js", 40)
        self.lignes("app/b.css", 30)
        self.lignes("sans/b.css", 30)
        self.lignes("sans/c.txt", 90)
        self.declarer([{"nom": "app", "chemins": ["app/**"]},
                       {"nom": "sans", "chemins": ["sans/**"]}],
                      plafond_lignes={".js": 100, ".css": None})
        carte = self.carte()
        self.assertEqual(proches_fichiers(carte), {"app/a.js": (100, 40)})
        self.assertEqual(self.bloc(carte, "app")["plus_gros"],
                         {"chemin": "app/a.js", "lignes": 40, "pct": 40})
        self.assertEqual(self.bloc(carte, "sans")["plus_gros"],
                         {"chemin": "sans/c.txt", "lignes": 90, "pct": None})

    def test_plus_gros_egalite_puis_lignes_puis_chemin(self):
        for chemin, n in (("p/a.js", 40), ("p/e.css", 20), ("q/h.js", 10), ("q/i.js", 10)):
            self.lignes(chemin, n)
        self.declarer([{"nom": "p", "chemins": ["p/**"]}, {"nom": "q", "chemins": ["q/**"]}],
                      plafond_lignes={".js": 100, ".css": 50})
        carte = self.carte()
        self.assertEqual(self.bloc(carte, "p")["plus_gros"]["chemin"], "p/a.js")
        self.assertEqual(self.bloc(carte, "q")["plus_gros"]["chemin"], "q/h.js")

    def test_plafond_de_bloc_prime_sur_option_et_tete(self):
        self.lignes("app/a.js", 40)
        self.lignes("lib/d.js", 50)
        self.lignes("h.js", 25)
        self.declarer([{"nom": "app", "chemins": ["app/**"], "plafond_lignes": 80},
                       {"nom": "lib", "chemins": ["lib/**"]}], plafond_lignes=1000)
        carte = self.carte("--plafond-lignes", "500")
        self.assertEqual(self.bloc(carte, "app")["plus_gros"]["pct"], 50)
        self.assertEqual(self.bloc(carte, "lib")["plus_gros"]["pct"], 10)
        self.assertEqual(proches_fichiers(carte),
                         {"app/a.js": (80, 50), "lib/d.js": (500, 10), "h.js": (500, 5)})

    def test_plafond_de_bloc_null_non_confronte(self):
        self.lignes("app/a.js", 40)
        self.lignes("lib/d.js", 5)
        self.declarer([{"nom": "app", "chemins": ["app/**"], "plafond_lignes": None},
                       {"nom": "lib", "chemins": ["lib/**"]}])
        carte = self.carte("--plafond-lignes", "10")
        self.assertIsNone(self.bloc(carte, "app")["plus_gros"]["pct"])
        self.assertEqual(proches_fichiers(carte), {"lib/d.js": (10, 50)})

    def test_hors_carte_option_puis_tete(self):
        self.lignes("app/a.txt", 1)
        self.lignes("h.js", 25)
        self.declarer([{"nom": "app", "chemins": ["app/**"]}], plafond_lignes={".js": 50})
        self.assertEqual(proches_fichiers(self.carte())["h.js"], (50, 50))
        self.assertEqual(proches_fichiers(self.carte("--plafond-lignes", "100"))["h.js"],
                         (100, 25))

    def test_binaire_jamais_confronte(self):
        self.ecrire("app/x.bin", b"\x00" + b"y\n" * 40)
        self.lignes("app/a.js", 40)
        self.declarer([{"nom": "app", "chemins": ["app/**"]}],
                      plafond_lignes={".bin": 5, ".js": 100})
        self.assertEqual(proches_fichiers(self.carte()), {"app/a.js": (100, 40)})

    def test_json_et_entete_du_texte(self):
        self.lignes("app/a.js", 4)
        tete = {".js": 400, ".css": None}
        self.declarer([{"nom": "app", "chemins": ["app/**"]}], plafond_lignes=tete)
        self.assertEqual(self.carte()["plafond_lignes"], tete)
        self.assertEqual(self.carte("--plafond-lignes", "7")["plafond_lignes"], 7)
        self.assertIn("plafond par fichier : .css aucun, .js 400", self.texte())

    def test_erreurs_de_tete(self):
        self.lignes("app/a.js", 4)
        self.declarer([{"nom": "app", "chemins": ["app/**"]}], plafond_lignes={".js": 4})
        self.verifier_code(0)
        for tete in (True, "300", 2.5, 0, -1, {".js": True}, {".js": "4"}, {".js": 1.5},
                     {".js": 0}, {".js": -2}, {"js": 4}, {".": 4}):
            with self.subTest(plafond_lignes=tete):
                self.declarer([{"nom": "app", "chemins": ["app/**"]}], plafond_lignes=tete)
                self.verifier_code(2)

    def test_erreurs_de_bloc(self):
        self.lignes("app/a.js", 4)
        for valeur in (True, "300", 2.5, 0, -1, {".js": 3}):
            with self.subTest(plafond_lignes=valeur):
                self.declarer([{"nom": "app", "chemins": ["app/**"], "plafond_lignes": valeur}])
                self.verifier_code(2)


class BlocsTropProfonds(BaseEnProcessus):
    """Revue 0049 : un blocs.json imbriqué au point de dépasser la récursion est une erreur
    d'usage, code 2, sans trace."""

    def test_code_deux(self):
        self.ecrire("a.txt", "a\n")
        self.fichier_blocs.write_text("[" * 200000 + "]" * 200000, encoding="utf-8")
        self.verifier_code(2)


class DoublonsReglables(BaseEnProcessus):
    """Critère 19."""

    def avec(self, chemin, *fenetres):
        """Écrit un fichier : lignes propres, puis chaque fenêtre de six lignes, séparées."""
        tag = chemin.replace("/", "_").replace(".", "_")
        lignes = lignes_code(tag + "_d", 2)
        for i, f in enumerate(fenetres):
            lignes += lignes_code(f, 6) + lignes_code(f"{tag}_s{i}", 2)
        self.ecrire(chemin, texte_de(lignes))

    def paires(self, carte):
        return {frozenset((d["a"], d["b"])) for d in carte["doublons"] or []}

    def sept_copies(self):
        for i in range(7):
            self.avec(f"t/f{i}.py", "C")
        self.declarer([{"nom": "t", "chemins": ["t/**"]}])

    def test_paires_par_defaut_et_en_option(self):
        self.sept_copies()
        self.assertEqual(len(self.carte()["doublons"]), 5)
        self.assertEqual(len(self.carte("--paires", "8")["doublons"]), 8)
        self.assertEqual(len(self.carte("--paires", "3")["doublons"]), 3)

    def test_paires_zero_rien_n_est_calcule(self):
        self.sept_copies()
        self.assertFalse(self.carte("--paires", "0").get("doublons"))
        lignes = [l.strip() for l in self.texte("--paires", "0").splitlines()]
        self.assertIn("Doublons : non calculés (--paires 0).", lignes)

    def test_paires_invalides(self):
        self.sept_copies()
        self.verifier_code(0, "--paires", "2")
        for valeur in ("-1", "x", "2.5"):
            with self.subTest(paires=valeur):
                self.verifier_code(2, f"--paires={valeur}")

    def projet_trois_blocs(self):
        self.avec("a/1.py", "W1", "W2", "W4")
        self.avec("a/2.py", "W4", "W5")
        self.avec("b/1.py", "W1")
        self.avec("c/1.py", "W2", "W3")
        self.avec("c/2.py", "W3")
        self.avec("h.py", "W5")
        self.declarer([{"nom": n, "chemins": [f"{n}/**"]} for n in "abc"])

    def test_doublons_blocs_ne_garde_que_ces_blocs(self):
        self.projet_trois_blocs()
        self.assertEqual(len(self.paires(self.carte())), 5)
        self.assertEqual(self.paires(self.carte("--doublons-blocs", "a,b")),
                         {frozenset(("a/1.py", "b/1.py")), frozenset(("a/1.py", "a/2.py"))})

    def test_doublons_blocs_invalides(self):
        self.projet_trois_blocs()
        self.verifier_code(0, "--doublons-blocs", "a,b")
        for valeur in ("", ",", "a,inconnu"):
            with self.subTest(doublons_blocs=valeur):
                self.verifier_code(2, f"--doublons-blocs={valeur}")

    def test_bloc_doublons_false_vingt_copies(self):
        for i in range(20):
            self.avec(f"vendeur/v{i:02d}.py", "W")
        self.avec("app/a.py", "W")
        self.avec("app/b.py", "W")
        self.declarer([{"nom": "vendeur", "chemins": ["vendeur/**"], "doublons": False},
                       {"nom": "app", "chemins": ["app/**"]}])
        self.assertEqual(self.paires(self.carte()), {frozenset(("app/a.py", "app/b.py"))})

    def test_option_l_emporte_sur_doublons_false(self):
        self.avec("vendeur/x.py", "V")
        self.avec("app/a.py", "V")
        self.declarer([{"nom": "vendeur", "chemins": ["vendeur/**"], "doublons": False},
                       {"nom": "app", "chemins": ["app/**"]}])
        paire = frozenset(("app/a.py", "vendeur/x.py"))
        self.assertNotIn(paire, self.paires(self.carte()))
        self.assertIn(paire, self.paires(self.carte("--doublons-blocs", "vendeur,app")))

    def test_doublons_booleen_seul(self):
        self.avec("app/a.py", "V")
        for valeur in ("false", 0, 1, [False]):
            with self.subTest(doublons=valeur):
                self.declarer([{"nom": "app", "chemins": ["app/**"], "doublons": valeur}])
                self.verifier_code(2)


if __name__ == "__main__":
    unittest.main()
