"""Bords de registre/0080, ajoutés après les cassures : sous-modules, commande recopiée,
formes refusées.

Lancement : python -m unittest outils/test_sources_hors_de_vue_bords.py.
"""
import shlex
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from depots_jetables import (Lien, SousModule, commit, ecrire_liste, lancer,  # noqa: E402
                             lire_json, nouveau)
from lecture_projet import sources_hors_de_vue  # noqa: E402
from test_sources_hors_de_vue import JOURNAL, SCRIPT, SENTINELLE, Projet  # noqa: E402


class Sources(Projet):
    def arret(self, fichiers, source):
        rev = self.cas(fichiers)
        self.verifier_arret(self.lire(self.liste()), rev, source)

    def test_sous_module_dans_le_claude_d_un_sous_dossier(self):
        for chemin in ("sous/.claude", "sous/.claude/rules", "sous/.claude/rules/module"):
            with self.subTest(chemin=chemin):
                self.arret({chemin: SousModule()}, chemin)

    def test_lien_sans_md_dans_les_regles_d_un_sous_dossier(self):
        self.arret({"sous/.claude/rules/equipe": Lien("../../../ailleurs")},
                   "sous/.claude/rules/equipe")

    def test_sous_module_dans_les_regles_de_la_racine(self):
        self.cas({".claude/rules/module": SousModule()})
        code, sortie = self.lire(self.liste())
        self.assertEqual(code, 1, sortie)
        self.assertNotIn("Traceback", sortie)
        self.assertIn(".claude/rules/module", sortie)
        self.assertNotIn("# Projet A", sortie)

    def test_import_a_travers_un_sous_module(self):
        for ecrit in ("module/regles.txt", "module/regles.md", "module", "docs/lie/r.txt"):
            with self.subTest(ecrit=ecrit):
                fichiers = {"CLAUDE.md": f"@{ecrit}\n", "module": SousModule(),
                            "docs/lie": Lien("../module")}
                self.arret(fichiers, ecrit)
                self.assertEqual(self.confirmer(self.liste(), "main")[0], 0)

    def test_arret_avant_l_avertissement_de_date(self):
        rev = self.cas({"AGENTS.md": SENTINELLE})
        self.verifier_arret(self.lire(self.liste(), "--depuis-date", "1990-01-01"), rev, "AGENTS.md")

    def test_import_d_un_md_de_claude_hors_des_regles(self):
        self.arret({"CLAUDE.md": "@.claude/notes.md\n", ".claude/notes.md": SENTINELLE},
                   ".claude/notes.md")

    def test_import_porte_par_le_second_texte_lu(self):
        for premier, second in (("CLAUDE.md", ".claude/rules/a.md"),
                                (".claude/rules/a.md", ".claude/rules/b.md")):
            with self.subTest(second=second):
                self.arret({premier: "Règles.\n", second: "@~/notes.md\n"}, "~/notes.md")

    def test_ancre_apres_une_ponctuation(self):
        self.arret({"CLAUDE.md": "@docs/r.txt.#a\n", "docs/r.txt": SENTINELLE}, "docs/r.txt")

    def test_chemin_avec_espace_nomme_en_entier(self):
        self.arret({"mes notes/AGENTS.md": SENTINELLE}, "- mes notes/AGENTS.md")

    def test_la_commande_affichee_se_recopie(self):
        """Arrêt, copier-coller de la commande, relance : la lecture passe. Liste avec une espace."""
        self.cas({"AGENTS.md": "a\n"})
        liste = self.liste()
        deplacee = liste.parent / "ma liste.json"
        liste.replace(deplacee)
        code, sortie = self.lire(deplacee)
        self.assertEqual(code, 1, sortie)
        commande = next(l for l in sortie.split("\n") if l.startswith("python "))
        _, script, *args = shlex.split(commande.replace("\\", "/"))
        self.assertEqual(script, "outils/lire_projets.py")
        code, sortie = lancer(SCRIPT, *args, maison=self.maison)
        self.assertEqual(code, 0, sortie)
        self.verifier_lu(self.lire(deplacee))

    def test_sources_vues_vide_refuse(self):
        """Sur un projet sans source hors de vue : une lecture ordinaire passerait."""
        self.cas({JOURNAL: "# Journal\nsuite\n"})
        liste = self.liste()
        avant = liste.read_bytes()
        code, sortie = self.confirmer(liste, "")
        self.assertEqual(code, 1, sortie)
        self.assertNotIn("Traceback", sortie)
        self.assertIn("--sources-vues", sortie)
        self.assertEqual(liste.read_bytes(), avant)

    def noms(self, fichiers):
        rev = self.cas(fichiers)
        return [s.partition(" ")[2] for s in sources_hors_de_vue(self.d, rev)]

    def test_nom_a_signe_a_travers_un_lien_ou_un_sous_module(self):
        """Le nom exact est noté, et un changement de la cible arrête de nouveau."""
        for ecrit, reel in (("C#/r.txt", "vrai/r.txt"), ("lie/n(1)", "vrai/n(1)"),
                            ("lie/a#b.txt#titre", "vrai/a#b.txt"), ("lie/r.txt?raw", "vrai/r.txt"),
                            ("LIE/r.txt", "vrai/r.txt"), ("lie/r.txt.", "vrai/r.txt"),
                            ("bout/r.txt", "vrai/r.txt")):
            with self.subTest(ecrit=ecrit):
                rev = self.cas({"CLAUDE.md": f"@{ecrit}\n", "C#": Lien("vrai"), "lie": Lien("vrai"),
                                "bout": Lien("lie"), reel: "v1\n"})
                sources = sources_hors_de_vue(self.d, rev)
                self.assertEqual(len(sources), 1, sources)
                self.assertTrue(ecrit.startswith(sources[0].partition(" ")[2]), sources)
                self.assertEqual(sources[0].partition(" ")[2].split("/")[-1], reel.split("/")[-1])
                suite = self.cas({reel: "v2\n"}, parent=rev)
                self.assertNotEqual(sources_hors_de_vue(self.d, suite), sources)
        self.assertEqual(self.noms({"CLAUDE.md": "@C#/r.txt\n", "C#": SousModule()}), ["C#/r.txt"])
        self.assertEqual(self.noms({"CLAUDE.md": "@C#/n(1)\n", "C#": SousModule()}), ["C#/n(1)"])
        self.assertEqual(self.noms({"CLAUDE.md": "@lie/CLAUDE.md.\n", "lie": Lien(".")}), [])

    def test_ressortir_d_un_lien_ou_d_un_sous_module(self):
        for ecrit in ("module/../docs/r.txt", "lie/../docs/r.txt"):
            with self.subTest(ecrit=ecrit):
                base = {"CLAUDE.md": f"@{ecrit}\n", "module": SousModule(), "lie": Lien("a/b"),
                        "docs/r.txt": "v1\n"}
                rev = self.cas(base)
                sources = sources_hors_de_vue(self.d, rev)
                self.assertEqual([s.partition(" ")[2] for s in sources], ["docs/r.txt"])
                suite = self.cas({"docs/r.txt": "v2\n"}, parent=rev)
                self.assertNotEqual(sources_hors_de_vue(self.d, suite), sources)
        self.assertEqual(self.noms({"CLAUDE.md": "@module/../CLAUDE.md\n", "module": SousModule()}), [])

    def test_lien_qui_sort_du_projet(self):
        """Une cible absolue ou au-dessus de la racine n'est pas le fichier du même nom de l'arbre."""
        for cible in ("/docs/r.txt", "../docs/r.txt", "C:/docs/r.txt"):
            with self.subTest(cible=cible):
                rev = self.cas({"AGENTS.md": Lien(cible), "docs/r.txt": "x\n", "C:/docs/r.txt": "x\n"}
                               if cible[0] == "C" else {"AGENTS.md": Lien(cible), "docs/r.txt": "x\n"})
                self.assertRegex(sources_hors_de_vue(self.d, rev)[0], r"^\w+\+- AGENTS\.md$")

    def test_boucle_de_liens(self):
        self.assertEqual(self.noms({"AGENTS.md": Lien("b"), "b": Lien("AGENTS.md")}), ["AGENTS.md"])

    def test_empreinte_d_un_dossier_lie(self):
        """Un renommage dedans change l'empreinte, un voisin au nom proche ne la change pas."""
        rev = self.cas({"sous/.claude": Lien("../regles"), "regles/a.md": "v1\n"})
        sources = sources_hors_de_vue(self.d, rev)
        renomme = self.cas({"regles/a.md": None, "regles/b.md": "v1\n"}, parent=rev)
        self.assertNotEqual(sources_hors_de_vue(self.d, renomme), sources)
        voisin = self.cas({"regles2/a.md": "x\n"}, parent=rev)
        self.assertEqual(sources_hors_de_vue(self.d, voisin), sources)

    def test_signes_a_la_fin(self):
        self.assertEqual(self.noms({"CLAUDE.md": "@docs/n_.\n", "docs/n_": "x\n"}), ["docs/n_"])
        self.assertEqual(self.noms({"CLAUDE.md": "@docs/r.txt?x.md\n", "docs/r.txt": "x\n"}),
                         ["docs/r.txt"])

    def test_deux_imports_colles_et_signes_qui_ne_coupent_pas(self):
        for signe in ",;|":
            with self.subTest(signe=signe):
                texte = f"@absent.md{signe}@autre.txt\n"
                self.assertEqual(self.noms({"CLAUDE.md": texte}), ["absent.md"])
        self.assertEqual(self.noms({"CLAUDE.md": "@makefile-equipe\n", "Makefile": "x\n"}), [])


class Regles(Projet):
    def reglages(self, *deny):
        texte = '{"permissions": {"deny": [%s]}}' % ", ".join(f'"{d}"' for d in deny)
        return self.cas({".claude/settings.json": texte})

    def test_read_entoure_d_espaces_et_dossier_fini_par_une_barre(self):
        for regle in (" Read ", "Read(prive/)", "Read(./prive/)"):
            with self.subTest(regle=regle):
                self.reglages(regle)
                code, sortie = self.lire(self.liste(journal=["prive/a.md", "sous/b.md"]))
                self.assertEqual(code, 2, sortie)
                self.assertIn("- prive/a.md : ", sortie)

    def test_les_regles_read_sont_affichees_a_la_confirmation(self):
        rev = self.reglages("Read", "Read(coffre/**)", "Bash(ls)")
        code, sortie = self.confirmer(self.liste(), rev)
        self.assertEqual(code, 0, sortie)
        self.assertIn("- Read\n", sortie)
        self.assertIn("- Read(coffre/**)", sortie)
        self.assertNotIn("Bash(ls)", sortie)


class Liste(Projet):
    def refus(self, liste):
        code, sortie = self.lire(liste)
        self.assertEqual(code, 1, sortie)
        self.assertNotIn("Traceback", sortie)
        self.assertNotIn("# Projet A", sortie)
        self.assertIn("Erreur", sortie)

    def test_dossier_et_fichiers_mal_formes(self):
        bon = {"dossier": str(self.d), "dernier_commit": self.base,
               "fichiers": {"journal": [JOURNAL]}}
        cas = [{"dossier": v} for v in (None, 3, [], {})]
        cas += [{"fichiers": v} for v in ({"autre": ["a.md"]}, {"journal": JOURNAL},
                                          {"journal": None}, {"journal": [1]})]
        cas += [{}]
        for i, champs in enumerate(cas):
            with self.subTest(champs=champs):
                projet = {**bon, **champs}
                if not champs:
                    del projet["dossier"]
                self.refus(ecrire_liste(self.racine / f"forme{i}.json", {"A": projet}))

    def test_liste_a_cote_du_projet_au_nom_voisin(self):
        """« a-notes » commence comme « a » sans être dedans : la liste s'y écrit."""
        voisin = self.racine / "a-notes"
        voisin.mkdir(exist_ok=True)
        liste = self.liste()
        deplacee = voisin / "liste.json"
        liste.replace(deplacee)
        code, sortie = self.lire(deplacee, "--marquer")
        self.assertEqual(code, 0, sortie)
        self.assertIn("dernier_commit", lire_json(deplacee)["projets"]["A"])


if __name__ == "__main__":
    unittest.main()
