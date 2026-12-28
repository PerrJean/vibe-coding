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
