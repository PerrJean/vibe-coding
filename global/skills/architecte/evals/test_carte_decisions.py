"""Tests de outils/carte.py : comportements tranchés après la première revue.

Binaires, liens hors racine, contexte du JSON, doublons (fréquence, lignes, borne),
imports complémentaires, tri du hors carte, erreurs d'usage complémentaires.
"""
import os
import shutil
import subprocess
import unittest

from test_carte import Base, environnement, lignes_code, texte_de


class Binaires(Base):
    """Un fichier binaire : 0 ligne, ses octets comptent, jamais face au plafond."""

    def test_binaire_sans_lignes_et_latin1_compte(self):
        binaire = b"\x00\x01\n\n\n" + b"x\n" * 50
        latin1 = "é\n".encode("latin-1") * 3
        self.ecrire("bin/img.bin", binaire)
        self.ecrire("bin/texte.txt", latin1)
        self.ecrire("autre.bin", b"\x00" + b"y\n" * 40)
        self.declarer([{"nom": "bin", "chemins": ["bin/**"], "lignes": 100}],
                      plafond_lignes=10)
        carte = self.carte()
        b = self.bloc(carte, "bin")
        self.assertEqual((b["fichiers"], b["lignes"]), (2, 3))
        self.assertEqual(b["octets"], len(binaire) + len(latin1))
        self.assertEqual(b["plus_gros"], {"chemin": "bin/texte.txt", "lignes": 3, "pct": 30})
        for p in carte["plus_proches"]:
            self.assertNotIn(".bin", p["quoi"])
        self.assertEqual(carte["hors_carte"]["plus_gros"],
                         [{"chemin": "autre.bin", "lignes": 0, "octets": 81}])

    def test_octet_nul_apres_8_ko_reste_texte(self):
        self.ecrire("t/long.txt", b"x\n" * 5000 + b"\0")
        self.declarer([{"nom": "t", "chemins": ["t/**"]}], plafond_lignes=10000)
        t = self.bloc(self.carte(), "t")
        self.assertEqual(t["lignes"], 5000)
        self.assertEqual(t["plus_gros"], {"chemin": "t/long.txt", "lignes": 5000, "pct": 50})

    def test_bloc_d_un_seul_binaire(self):
        self.ecrire("b/seul.bin", b"\x00" + b"z\n" * 30)
        self.declarer([{"nom": "b", "chemins": ["b/**"]}], plafond_lignes=10)
        b = self.bloc(self.carte(), "b")
        self.assertEqual((b["fichiers"], b["lignes"], b["octets"]), (1, 0, 61))
        self.assertIsNone(b["plus_gros"]["pct"])


class LiensHorsRacine(Base):
    """Un lien symbolique qui mène hors de la racine n'est jamais lu."""

    def projet(self):
        dehors = self.base / "dehors"
        (dehors / "d").mkdir(parents=True)
        (dehors / "secret.txt").write_bytes(b"s\n" * 1000)
        (dehors / "d" / "f.txt").write_bytes(b"t\n" * 500)
        self.ecrire("app/a.txt", b"a\n")
        try:
            os.symlink(dehors / "secret.txt", self.racine / "app" / "lien.txt")
            os.symlink(dehors / "d", self.racine / "app" / "lien_dossier",
                       target_is_directory=True)
        except (OSError, NotImplementedError) as e:
            self.skipTest(f"lien symbolique impossible ici : {e}")
        self.declarer([{"nom": "app", "chemins": ["app/**"]}])

    def verifier(self, carte):
        app = self.bloc(carte, "app")
        self.assertEqual((app["fichiers"], app["lignes"]), (1, 1))
        self.assertEqual(carte["fichiers"], 1)
        self.assertEqual(carte["hors_carte"]["nombre"], 0)
        for p in carte["plus_proches"]:
            self.assertNotIn("lien", p["quoi"])

    def test_sur_le_disque(self):
        self.projet()
        self.verifier(self.carte())

    @unittest.skipUnless(shutil.which("git"), "git absent")
    def test_en_mode_git(self):
        self.projet()
        env = environnement()
        subprocess.run(["git", "init", "-q"], cwd=self.racine, env=env, check=True,
                       capture_output=True)
        subprocess.run(["git", "add", "app/a.txt", "app/lien.txt"], cwd=self.racine, env=env,
                       check=True, capture_output=True)
        subprocess.run(["git", "add", "app/lien_dossier"], cwd=self.racine, env=env,
                       capture_output=True)
        carte = self.carte()
        self.assertEqual(carte["source"], "git")
        self.verifier(carte)


class Contexte(Base):
    """Premier niveau du JSON : fichiers, plafond_lignes, seuil, source ; le texte nomme la source."""

    def test_disque_et_valeurs_par_defaut(self):
        self.ecrire("app/a.txt", "a\n")
        self.ecrire("b.txt", "b\n")
        self.declarer([{"nom": "app", "chemins": ["app/**"]}])
        carte = self.carte()
        self.assertEqual((carte["fichiers"], carte["plafond_lignes"], carte["seuil"],
                          carte["source"]), (2, None, 80, "disque"))
        self.assertIn("disque", self.texte().lower())

    def test_valeurs_declarees_et_options(self):
        self.ecrire("app/a.txt", "a\n")
        self.declarer([{"nom": "app", "chemins": ["app/**"]}], plafond_lignes=300)
        carte = self.carte("--seuil", "70")
        self.assertEqual((carte["plafond_lignes"], carte["seuil"]), (300, 70))
        self.assertEqual(self.carte("--plafond-lignes", "40")["plafond_lignes"], 40)

    @unittest.skipUnless(shutil.which("git"), "git absent")
    def test_source_git(self):
        self.ecrire("app/a.txt", "a\n")
        env = environnement()
        for cmd in (["git", "init", "-q"], ["git", "add", "app/a.txt"]):
            subprocess.run(cmd, cwd=self.racine, env=env, check=True, capture_output=True)
        self.declarer([{"nom": "app", "chemins": ["app/**"]}])
        carte = self.carte()
        self.assertEqual((carte["source"], carte["fichiers"]), ("git", 1))
        texte = self.texte()
        self.assertIn("git ls-files", texte)
        self.assertNotIn("disque", texte)


class DoublonsPrecis(Base):
    """Fenêtres trop fréquentes, numéros de ligne, borne des 120 caractères."""

    def ecrire_avec_entete(self, nombre):
        entete = lignes_code("LICENCE", 6)
        for i in range(nombre):
            self.ecrire(f"t/f{i:02d}.py", texte_de(lignes_code(f"u{i}", 2) + entete
                                                   + lignes_code(f"v{i}", 2)))
        self.declarer([{"nom": "t", "chemins": ["t/**"]}])

    def test_fenetre_dans_plus_de_dix_fichiers_ignoree(self):
        self.ecrire_avec_entete(11)
        partage = lignes_code("K", 6)
        for i in (3, 7):
            chemin = self.racine / "t" / f"f{i:02d}.py"
            chemin.write_bytes(chemin.read_bytes() + texte_de(partage).encode("utf-8"))
        doublons = self.carte()["doublons"]
        self.assertEqual([(frozenset((d["a"], d["b"])), d["fenetres"]) for d in doublons],
                         [(frozenset(("t/f03.py", "t/f07.py")), 1)])

    def test_fenetre_dans_dix_fichiers_gardee(self):
        self.ecrire_avec_entete(10)
        self.assertEqual(len(self.carte()["doublons"]), 5)

    def test_ligne_a_et_ligne_b(self):
        commun = lignes_code("C", 8)
        self.ecrire("dup/a.py", texte_de(lignes_code("ua", 3) + [""] + commun))
        decale = []
        for ligne in commun:
            decale += ["  " + ligne, ""]
        self.ecrire("dup/b.py", texte_de(lignes_code("vb", 1) + decale))
        self.declarer([{"nom": "dup", "chemins": ["dup/**"]}])
        (d,) = self.carte()["doublons"]
        self.assertEqual(d["fenetres"], 3)
        self.assertEqual({d["a"]: d["ligne_a"], d["b"]: d["ligne_b"]},
                         {"dup/a.py": 5, "dup/b.py": 2})

    def test_borne_de_120_caracteres(self):
        # Longueur d'une fenêtre : somme des lignes nettoyées, sans séparateur.
        juste = [f"x{i}" + "=" * 18 for i in range(6)]
        court = [f"y{i}" + "=" * 18 for i in range(5)] + ["y5" + "=" * 17]
        self.assertEqual((len("".join(juste)), len("".join(court))), (120, 119))
        for nom, bloc in (("juste", juste), ("court", court)):
            for cote in ("a", "b"):
                self.ecrire(f"{nom}/{cote}.py", texte_de(["  " + l for l in bloc]))
        self.declarer([{"nom": "tout", "chemins": ["juste/**", "court/**"]}])
        doublons = self.carte()["doublons"]
        self.assertEqual([frozenset((d["a"], d["b"])) for d in doublons],
                         [frozenset(("juste/a.py", "juste/b.py"))])


class ImportsComplementaires(Base):
    """JS à effet de bord, HTML absolu depuis la racine, Python voisin."""

    SOURCES = {
        "jsfx/a.js": "// effet\nimport \"../cible/fx.js\";\n",
        "htabs/sous/p.html": "<html>\n<script src=\"/cible/abs.js\"></script>\n</html>\n",
        "pyvois/m.py": "\"\"\"Doc.\"\"\"\nimport voisin\n",
    }
    ATTENDU = {"jsfx": ("jsfx/a.js", 2), "htabs": ("htabs/sous/p.html", 2),
               "pyvois": ("pyvois/m.py", 2)}

    def test_imports_resolus(self):
        for chemin, contenu in self.SOURCES.items():
            self.ecrire(chemin, contenu)
        self.ecrire("cible/fx.js", "// fx\n")
        self.ecrire("cible/abs.js", "// abs\n")
        self.ecrire("pyvois/voisin.py", "X = 1\n")
        self.declarer([{"nom": "jsfx", "chemins": ["jsfx/**"]},
                       {"nom": "htabs", "chemins": ["htabs/**"]},
                       {"nom": "pyvois", "chemins": ["pyvois/m.py"]},
                       {"nom": "cible", "chemins": ["cible/**", "pyvois/voisin.py"]}])
        deps = self.carte()["dependances"]
        for de, (fichier, ligne) in self.ATTENDU.items():
            trouves = [d for d in deps if d["de"] == de and d["vers"] == "cible"]
            self.assertEqual(len(trouves), 1, f"{de} -> cible : {deps}")
            self.assertEqual((trouves[0]["fichier"], trouves[0]["ligne"]), (fichier, ligne))


class TriHorsCarte(Base):
    """Les cinq plus gros hors carte : par lignes, puis par octets."""

    def test_lignes_puis_octets(self):
        contenus = {"f_a.txt": b"x\n" * 10, "f_b.txt": (b"x" * 100 + b"\n") * 3,
                    "f_c.txt": b"xx\n" * 10, "f_d.txt": (b"x" * 249 + b"\n") * 2,
                    "f_e.txt": b"x" * 999 + b"\n", "f_f.txt": b"xxxx\n"}
        for chemin, contenu in contenus.items():
            self.ecrire(f"hors/{chemin}", contenu)
        self.ecrire("in/a.txt", "a\n")
        self.declarer([{"nom": "in", "chemins": ["in/**"]}])
        hors = self.carte()["hors_carte"]
        self.assertEqual(hors["nombre"], 6)
        self.assertEqual([f["chemin"] for f in hors["plus_gros"]],
                         [f"hors/{n}" for n in ("f_c.txt", "f_a.txt", "f_b.txt", "f_d.txt",
                                                "f_e.txt")])


class ErreursDUsageComplementaires(Base):
    """Code 2 : nom de bloc en double, depend_de inconnu, seuil négatif."""

    def verifier_code_2(self, *args):
        code, _, err = self.lancer(*self.options(), *args)
        self.assertEqual(code, 2, err)
        self.assertNotIn("Traceback", err)

    def test_deux_blocs_de_meme_nom(self):
        self.ecrire("a/x.txt", "a\n")
        self.declarer([{"nom": "a", "chemins": ["a/**"]}, {"nom": "a", "chemins": ["b/**"]}])
        self.verifier_code_2()

    def test_depend_de_inconnu(self):
        self.ecrire("a/x.txt", "a\n")
        self.declarer([{"nom": "a", "chemins": ["a/**"], "depend_de": ["fantome"]}])
        self.verifier_code_2()

    def test_seuil_negatif(self):
        self.ecrire("a/x.txt", "a\n")
        self.declarer([{"nom": "a", "chemins": ["a/**"]}])
        self.verifier_code_2("--seuil=-5")


if __name__ == "__main__":
    unittest.main()
