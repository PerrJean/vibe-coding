"""Tests de outils/carte.py : compression par fichier, entrée, poids servi (critères 12 à 15 de
registre/0049), sur des projets jetables.
"""
import gzip
import re
import unittest

from aide_carte import BaseEnProcessus
from test_carte import lignes_code, texte_de


def gz(contenu):
    """Octets d'un fichier compressé seul ; un fichier vide compte 0."""
    return len(gzip.compress(contenu, compresslevel=9, mtime=0)) if contenu else 0


def corps(tag, n):
    return texte_de(lignes_code(tag, n))


class CompressionParFichier(BaseEnProcessus):
    """Critère 12 (le cas de deux fichiers texte : test_carte.Mesures.test_compression_gzip)."""

    def test_fichier_vide_et_binaire(self):
        contenus = {"g/a.txt": corps("a", 40).encode("utf-8"), "g/vide.txt": b"",
                    "g/img.bin": b"\x00\x01" + bytes(range(256)) * 8}
        for chemin, contenu in contenus.items():
            self.ecrire(chemin, contenu)
        self.declarer([{"nom": "g", "chemins": ["g/**"], "octets": 100000,
                        "compression": "gzip"}])
        g = self.bloc(self.carte(), "g")
        attendu = sum(gz(c) for c in contenus.values())
        self.assertEqual(g["octets"], attendu)
        self.assertEqual(g["budgets"]["octets"]["mesure"], attendu)


class Entree(BaseEnProcessus):
    """Critère 13 : entree, chaîne, chemin relatif en « / » d'un fichier lu, rangé dans ce bloc."""

    def projet(self, entree, **bloc):
        self.ecrire("app/accueil/index.html", "<script src=\"a.js\"></script>\n")
        self.ecrire("app/accueil/a.js", "export const a = 1;\n")
        self.ecrire("app/autre/b.html", "<p>b</p>\n")
        self.ecrire(".cache/c.html", "<p>c</p>\n")
        self.ecrire("x.html", "<p>x</p>\n")
        self.declarer([dict({"nom": "accueil", "chemins": ["app/accueil/**", ".cache/**"],
                             "entree": entree}, **bloc),
                       {"nom": "autre", "chemins": ["app/autre/**"]}])

    def test_entree_valide_rendue(self):
        self.projet("app/accueil/index.html")
        self.assertEqual(self.bloc(self.carte(), "accueil").get("entree"),
                         "app/accueil/index.html")

    def test_entree_absente_ou_non_lue(self):
        for entree in ("app/accueil/absent.html", ".cache/c.html"):
            with self.subTest(entree=entree):
                self.projet(entree)
                self.verifier_code(2)

    def test_entree_hors_du_bloc(self):
        for entree in ("app/autre/b.html", "x.html"):
            with self.subTest(entree=entree):
                self.projet(entree)
                self.verifier_code(2)

    def test_entree_de_type_ou_de_forme_faux(self):
        for entree in (3, True, ["app/accueil/index.html"], {"x": 1},
                       "app\\accueil\\index.html", "/app/accueil/index.html"):
            with self.subTest(entree=entree):
                self.projet(entree)
                self.verifier_code(2)


class PoidsServi(BaseEnProcessus):
    """Critères 14 et 15 : entrée HTML, chaîne de trois imports dont deux dans un autre bloc,
    un cycle, un import hors carte, un import() tardif, un lien vers une autre page."""

    SERVIS = ("ecran/index.html", "ecran/style.css", "ecran/main.js", "ecran/tardif.js",
              "commun/a.js", "commun/b.js", "vendeur/v.js")
    SOCLE = ("commun/a.js", "commun/b.js", "vendeur/v.js")
    PROPRES = ("ecran/index.html", "ecran/style.css", "ecran/main.js", "ecran/tardif.js",
               "ecran/orphelin.js")
    BUDGET = 3000

    def projet(self, compression="gzip"):
        contenus = {
            "ecran/index.html": "<!doctype html>\n<link rel=\"stylesheet\" href=\"style.css\">\n"
                                "<script type=\"module\" src=\"./main.js\"></script>\n"
                                "<a href=\"../autre/index.html\">autre page</a>\n",
            "ecran/style.css": corps("s", 8),
            "ecran/main.js": "import { a } from \"../commun/a.js\";\n"
                             "const t = () => import(\"./tardif.js\");\n" + corps("m", 30),
            "ecran/tardif.js": corps("t", 5),
            "ecran/orphelin.js": corps("o", 50),
            "commun/a.js": "import { b } from \"./b.js\";\n"
                           "import { v } from \"../vendeur/v.js\";\n" + corps("a", 20),
            "commun/b.js": "import { a } from \"./a.js\";\n" + corps("b", 12),
            "vendeur/v.js": corps("v", 40),
            "autre/index.html": "<script src=\"autre.js\"></script>\n",
            "autre/autre.js": corps("x", 60),
        }
        self.contenus = {k: v.encode("utf-8") for k, v in contenus.items()}
        for chemin, contenu in self.contenus.items():
            self.ecrire(chemin, contenu)
        ecran = {"nom": "ecran", "chemins": ["ecran/**"], "entree": "ecran/index.html",
                 "octets": self.BUDGET, "lignes": 1000}
        if compression:
            ecran["compression"] = compression
        self.declarer([ecran, {"nom": "commun", "chemins": ["commun/**"]},
                       {"nom": "autre", "chemins": ["autre/**"]}])
        self.taille = gz if compression else len
        return self.carte()

    def attendu(self):
        tailles = {f: self.taille(self.contenus[f]) for f in self.SERVIS}
        total = sum(tailles.values())
        lourds = sorted(tailles, key=lambda f: (-tailles[f], f))[:3]
        return {"octets": total, "fichiers": len(self.SERVIS),
                "socle_pct": sum(tailles[f] for f in self.SOCLE) * 100 // total,
                "lourds": [{"chemin": f, "octets": tailles[f], "pct": tailles[f] * 100 // total}
                           for f in lourds]}

    def servi(self, carte, nom="ecran"):
        bloc = self.bloc(carte, nom)
        self.assertIn("servi", bloc, "poids servi absent du bloc à entrée")
        return bloc["servi"]

    def test_ensemble_servi_compresse(self):
        servi = self.servi(self.projet())
        attendu = self.attendu()
        self.assertEqual((servi["octets"], servi["fichiers"]),
                         (attendu["octets"], attendu["fichiers"]))

    def test_ensemble_servi_brut(self):
        servi = self.servi(self.projet(compression=None))
        self.assertEqual(servi["octets"], sum(len(self.contenus[f]) for f in self.SERVIS))
        self.assertEqual(servi["fichiers"], len(self.SERVIS))

    def test_budget_octets_sur_le_servi_lignes_sur_le_bloc(self):
        carte = self.projet()
        ecran, servi = self.bloc(carte, "ecran"), self.attendu()["octets"]
        self.assertEqual(ecran["budgets"]["octets"],
                         {"budget": self.BUDGET, "mesure": servi,
                          "pct": servi * 100 // self.BUDGET})
        lignes = sum(self.contenus[f].count(b"\n") for f in self.PROPRES)
        self.assertEqual(ecran["budgets"]["lignes"]["mesure"], lignes)
        proches = [p for p in carte["plus_proches"] if p["quoi"] == "bloc ecran, octets"]
        self.assertEqual([p["mesure"] for p in proches], [servi])

    def test_json_entree_servi_socle_lourds(self):
        carte = self.projet()
        ecran = self.bloc(carte, "ecran")
        self.assertEqual(ecran.get("entree"), "ecran/index.html")
        self.assertEqual(self.servi(carte), self.attendu())
        self.assertEqual(ecran["octets"], sum(gz(self.contenus[f]) for f in self.PROPRES))
        for nom in ("commun", "autre"):
            self.assertNotIn("servi", self.bloc(carte, nom))
            self.assertNotIn("entree", self.bloc(carte, nom))

    def test_texte_section_poids_servi(self):
        self.projet()
        attendu = self.attendu()
        lignes = self.texte().splitlines()
        tout = "\n".join(lignes)
        titres = [i for i, l in enumerate(lignes) if l.strip() == "Poids servi, par entrée :"]
        self.assertEqual(len(titres), 1, tout)
        suite = [l for l in lignes[titres[0] + 1:titres[0] + 3] if "ecran" in l]
        self.assertEqual(len(suite), 1, tout)
        ligne = suite[0]
        self.assertRegex(ligne, rf"\b{attendu['octets']}\b gz")
        self.assertRegex(ligne, rf"\b{attendu['fichiers']}\b")
        self.assertIn(f"{attendu['socle_pct']} %", ligne)
        positions = [ligne.find(l["chemin"]) for l in attendu["lourds"]]
        self.assertTrue(all(p >= 0 for p in positions) and positions == sorted(positions), ligne)
        for lourd, debut, fin in zip(attendu["lourds"], positions, positions[1:] + [len(ligne)]):
            self.assertIn(f"{lourd['pct']} %", ligne[debut:fin])
        tableau = [l for l in lignes
                   if re.match(r"\s+ecran\s+(ok|alerte|dépassé|sans budget)\s", l)]
        self.assertEqual(len(tableau), 1, tout)
        self.assertRegex(tableau[0], rf"\b{attendu['octets']}\S*( gz)? servi\b")

    def test_poids_servi_nul(self):
        self.ecrire("vide/index.html", b"")
        self.declarer([{"nom": "vide", "chemins": ["vide/**"], "entree": "vide/index.html",
                        "compression": "gzip"}])
        servi = self.servi(self.carte(), "vide")
        self.assertEqual(servi, {"octets": 0, "fichiers": 1, "socle_pct": 0,
                                 "lourds": [{"chemin": "vide/index.html", "octets": 0,
                                             "pct": 0}]})
        lignes = self.texte().splitlines()
        titres = [i for i, l in enumerate(lignes) if l.strip() == "Poids servi, par entrée :"]
        self.assertEqual(len(titres), 1, "\n".join(lignes))
        self.assertIn("0 %", lignes[titres[0] + 1])


class LourdsAEgalite(BaseEnProcessus):
    """Revue 0049, critère 15 : deux fichiers servis de même taille se départagent par chemin."""

    def test_departage_par_chemin(self):
        self.ecrire("e/index.html", "<script src=\"b.js\"></script>\n<script src=\"a.js\">"
                                    "</script>\n")
        for nom in ("b.js", "a.js"):
            self.ecrire("e/" + nom, "x" * 200 + "\n")
        self.declarer([{"nom": "e", "chemins": ["e/**"], "entree": "e/index.html",
                        "octets": 100000}])
        bloc = [b for b in self.carte()["blocs"] if b["nom"] == "e"][0]
        self.assertEqual([l["chemin"] for l in bloc["servi"]["lourds"]][:2], ["e/a.js", "e/b.js"])


if __name__ == "__main__":
    unittest.main()
