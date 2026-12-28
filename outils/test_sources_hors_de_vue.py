"""Tests des sources d'interdits hors de vue et des refus « Read » (registre/0080, S1 à S6, S8).

Lancement : python -m unittest outils/test_sources_hors_de_vue.py. Projets jetables dans un
dossier temporaire, liste passée par --liste.
"""
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from depots_jetables import (OUTILS, Lien, commit, ecrire_liste, empreinte, git,  # noqa: E402
                             lancer, lire_json, nouveau, objet)
from lecture_projet import Erreur, sources_hors_de_vue  # noqa: E402

SCRIPT = OUTILS / "lire_projets.py"
SENTINELLE = "SENTINELLE-A-NE-PAS-AFFICHER"
JOURNAL = "JOURNAL_METHODE.md"
ADRESSE = "contact" + "@" + "exemple.md"


class Projet(unittest.TestCase):
    """Un projet A par classe ; chaque cas est un commit posé sur le commit de base."""

    @classmethod
    def setUpClass(cls):
        cls.racine = Path(tempfile.mkdtemp(prefix="hors-de-vue-")).resolve()
        cls.maison = cls.racine / "maison"
        cls.maison.mkdir()
        cls.d = nouveau(cls.racine, "a")
        cls.base = commit(cls.d, {JOURNAL: "# Journal\n"})
        cls.n = 0

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.racine, ignore_errors=True)

    def cas(self, fichiers, parent=None):
        return commit(self.d, fichiers, [parent or self.base])

    def liste(self, dernier=None, journal=(JOURNAL,)):
        type(self).n += 1
        return ecrire_liste(self.racine / f"liste{self.n}.json", {"A": {
            "dossier": str(self.d), "branche": "main", "dernier_commit": dernier or self.base,
            "fichiers": {"journal": list(journal)}}})

    def lire(self, liste, *args):
        return lancer(SCRIPT, "--liste", liste, *args, maison=self.maison)

    def confirmer(self, liste, rev):
        return self.lire(liste, "--projet", "A", "--sources-vues", rev)

    def verifier_arret(self, resultat, rev, *chemins):
        code, sortie = resultat
        self.assertEqual(code, 1, sortie)
        self.assertNotIn("Traceback", sortie)
        self.assertNotIn("# Projet A", sortie)
        self.assertNotIn(SENTINELLE, sortie)
        self.assertRegex(sortie, rf"^Erreur : projet A\b.*{rev[:7]}")  # rien avant l'arrêt
        self.assertIn(rev[:7], sortie)
        self.assertIn("--sources-vues", sortie)
        for chemin in chemins:
            self.assertIn(chemin.lower(), sortie.lower())

    def verifier_lu(self, resultat):
        code, sortie = resultat
        self.assertEqual(code, 0, sortie)
        self.assertIn("# Projet A", sortie)

    def verifier_entree(self, entree, chemin, *contenus):
        """« empreinte chemin » : celle de l'entrée d'abord, puis celle de la cible d'un lien."""
        self.assertTrue(entree.endswith(" " + chemin), f"{entree!r} : chemin {chemin}")
        empreintes = [objet(self.d, c) for c in contenus]
        self.assertTrue(entree.startswith(empreintes[0]), f"{entree!r} : {empreintes[0]}")
        for e in empreintes[1:]:
            self.assertIn(e, entree)


class SourcesParNom(Projet):
    """S1 : les points 1 et 2 de la spec."""

    def test_s1_chaque_sorte_arrete_la_lecture(self):
        texte = SENTINELLE + "\n"
        chemins = ("AGENTS.md", "sous/AGENTS.md", ".claude/AGENTS.md", "CLAUDE.local.md",
                   "sous/CLAUDE.local.md", "sous/CLAUDE.md", "sous/.claude/CLAUDE.md",
                   ".claude/settings.local.json", "sous/.claude/settings.local.json",
                   "sous/.claude/settings.json", "sous/.claude/rules/a.md",
                   "sous/fond/.claude/rules/x/b.md", "agents.MD", "Sous/Claude.Local.md",
                   "sous/.Claude/Rules/Casse.MD", ".Claude/Settings.Local.json")
        for chemin in chemins:
            with self.subTest(chemin=chemin):
                rev = self.cas({chemin: texte})
                self.verifier_arret(self.lire(self.liste()), rev, chemin)
                sources = sources_hors_de_vue(self.d, rev)
                self.assertEqual(len(sources), 1, sources)
                self.verifier_entree(sources[0], chemin, texte)

    def test_s1_dossier_claude_ou_rules_lie_dans_un_sous_dossier(self):
        for chemin in ("sous/.claude", "sous/.claude/rules", "sous/.claude/rules/lien.md",
                       "AGENTS.md"):
            with self.subTest(chemin=chemin):
                rev = self.cas({chemin: Lien("../ailleurs")})
                self.verifier_arret(self.lire(self.liste()), rev, chemin)

    def test_s1_lien_vers_un_fichier_non_lu(self):
        rev = self.cas({"AGENTS.md": Lien("docs/x.txt"), "docs/x.txt": SENTINELLE})
        self.verifier_arret(self.lire(self.liste()), rev, "AGENTS.md")
        sources = sources_hors_de_vue(self.d, rev)
        self.assertEqual(len(sources), 1, sources)
        self.verifier_entree(sources[0], "AGENTS.md", "docs/x.txt", SENTINELLE)

    def test_s1_chaque_source_est_nommee_et_la_liste_est_triee(self):
        rev = self.cas({"z/AGENTS.md": "z\n", "AGENTS.md": "a\n", "CLAUDE.local.md": "c\n"})
        self.verifier_arret(self.lire(self.liste()), rev, "z/AGENTS.md", "AGENTS.md",
                            "CLAUDE.local.md")
        sources = sources_hors_de_vue(self.d, rev)
        self.assertEqual(len(sources), 3, sources)
        self.assertEqual(sources, sorted(sources))

    def test_s1_plusieurs_projets_rien_n_est_marque(self):
        autre = nouveau(self.racine, "b")
        debut = commit(autre, {JOURNAL: "# Journal\n"})
        commit(autre, {"AGENTS.md": SENTINELLE}, [debut])
        self.cas({JOURNAL: "# Journal\nsuite\n"})
        liste = self.liste()
        donnees = lire_json(liste)["projets"]
        donnees["B"] = {"dossier": str(autre), "dernier_commit": debut,
                        "fichiers": {"journal": [JOURNAL]}}
        ecrire_liste(liste, donnees)
        avant = liste.read_bytes()
        code, sortie = self.lire(liste, "--marquer")
        self.assertEqual(code, 1, sortie)
        self.assertIn("AGENTS.md", sortie)
        self.assertNotIn("# Projet B", sortie)
        self.assertEqual(liste.read_bytes(), avant)

    def test_s1_source_non_utf8_jamais_ouverte(self):
        rev = self.cas({"AGENTS.md": "interdits".encode("utf-16")})
        liste = self.liste()
        self.verifier_arret(self.lire(liste), rev, "AGENTS.md")
        code, sortie = self.confirmer(liste, rev)
        self.assertEqual(code, 0, sortie)
        self.verifier_lu(self.lire(liste))

    def test_s1_revision_introuvable(self):
        with self.assertRaises(Erreur):
            sources_hors_de_vue(self.d, "0" * 40)


class Imports(Projet):
    """S2 et S3 : le point 3 de la spec."""

    def un_import(self, fichiers, source, attendu, contenu=None):
        rev = self.cas(fichiers)
        self.verifier_arret(self.lire(self.liste()), rev, source)
        sources = sources_hors_de_vue(self.d, rev)
        self.assertEqual(len(sources), 1, sources)
        if contenu is not None:
            self.verifier_entree(sources[0], attendu, contenu)
        else:
            self.assertEqual(sources[0], f"- {attendu}")

    def test_s2_import_d_un_fichier_de_l_arbre(self):
        cas = (("CLAUDE.md", "@docs/r.txt", "docs/r.txt"),
               (".claude/CLAUDE.md", "Voir @../docs/r.txt", "docs/r.txt"),
               (".claude/CLAUDE.md", "Voir @r.txt", ".claude/r.txt"),
               (".claude/rules/sous/a.md", "Voir @r.txt", ".claude/rules/sous/r.txt"))
        for porteur, texte, cible in cas:
            with self.subTest(porteur=porteur, texte=texte):
                fichiers = {porteur: texte + "\n", cible: SENTINELLE}
                fichiers.setdefault("r.txt", "à la racine, pas visé\n")
                self.un_import(fichiers, cible, cible, SENTINELLE)

    def test_s2_ecritures_d_un_import(self):
        cas = (("Voir @docs/r.txt.", "docs/r.txt"), ("(voir @docs/r.txt)", "docs/r.txt"),
               ("@docs/r.txt, puis la suite", "docs/r.txt"), ("@docs/r.txt#ancre", "docs/r.txt"),
               ("Voir\t@docs/r.txt;", "docs/r.txt"), ("@./docs/r.txt", "docs/r.txt"),
               ("@docs\\r.txt", "docs/r.txt"), ("@mes\\ notes/r.txt", "mes notes/r.txt"),
               ("```\n@docs/r.txt\n```", "docs/r.txt"), ("\ufeff@docs/r.txt", "docs/r.txt"),
               ("@docs/n(1)", "docs/n(1)"), ("(voir @docs/n(1)).", "docs/n(1)"),
               ("@docs/n_", "docs/n_"), ("@docs/a#b.txt", "docs/a#b.txt"),
               ("@absent.txt,@docs/r.txt", "docs/r.txt"), ("@docs/r.txt,@absent.txt", "docs/r.txt"),
               ("<!--@docs/r.txt-->", "docs/r.txt"), ("@docs/r.txt?raw", "docs/r.txt"))
        for texte, cible in cas:
            with self.subTest(texte=texte):
                self.un_import({"CLAUDE.md": texte + "\n", cible: SENTINELLE}, cible, cible,
                               SENTINELLE)

    def test_s2_autre_casse(self):
        rev = self.cas({"CLAUDE.md": "@DOCS/R.TXT\n", "docs/r.txt": SENTINELLE})
        self.verifier_arret(self.lire(self.liste()), rev, "docs/r.txt")
        sources = sources_hors_de_vue(self.d, rev)
        self.assertEqual(len(sources), 1, sources)
        self.assertTrue(sources[0].startswith(objet(self.d, SENTINELLE)), sources)
        self.assertTrue(sources[0].lower().endswith(" docs/r.txt"), sources)

    def test_s2_hors_de_l_arbre(self):
        cas = (("CLAUDE.md", "@~/notes.md", "~/notes.md"),
               ("CLAUDE.md", "@~/notes", "~/notes"),
               ("CLAUDE.md", "@../voisin.txt", "../voisin.txt"),
               (".claude/CLAUDE.md", "@../../voisin.txt", "../voisin.txt"),
               ("CLAUDE.md", "@/etc/regles", "/etc/regles"),
               ("CLAUDE.md", "@C:/dossier/regles.md", "C:/dossier/regles.md"),
               ("CLAUDE.md", "@docs/absent.md", "docs/absent.md"),
               ("CLAUDE.md", "@docs/absent.md.#a", "docs/absent.md"),
               ("CLAUDE.md", "@docs/absent.md,@docs/absent.txt", "docs/absent.md"),
               (".claude/CLAUDE.md", "@absent.md", ".claude/absent.md"))
        for porteur, texte, attendu in cas:
            with self.subTest(texte=texte, porteur=porteur):
                self.un_import({porteur: texte + "\n"}, attendu, attendu)

    def test_s2_a_travers_un_lien(self):
        cas = (({"docs": Lien("ailleurs"), "ailleurs/r.txt": SENTINELLE}, "@docs/r.txt"),
               ({"r.txt": Lien("ailleurs/x"), "ailleurs/x": SENTINELLE}, "@r.txt"))
        for fichiers, texte in cas:
            with self.subTest(texte=texte):
                rev = self.cas({"CLAUDE.md": texte + "\n", **fichiers})
                self.verifier_arret(self.lire(self.liste()), rev, "r.txt")
                self.assertEqual(len(sources_hors_de_vue(self.d, rev)), 1)

    def test_s2_les_imports_d_une_source_ne_sont_pas_suivis(self):
        rev = self.cas({"AGENTS.md": "@suite.txt\n", "suite.txt": "x\n",
                        "sous/CLAUDE.md": "@absent.md\n"})
        sources = sources_hors_de_vue(self.d, rev)
        self.assertEqual([s.split()[-1] for s in sorted(sources, key=lambda s: s.split()[-1])],
                         ["AGENTS.md", "sous/CLAUDE.md"], sources)

    def aucun_arret(self, fichiers):
        rev = self.cas(fichiers)
        self.assertEqual(sources_hors_de_vue(self.d, rev), [])
        self.verifier_lu(self.lire(self.liste()))

    def test_s3_ce_qui_n_est_pas_un_import(self):
        textes = ("Demande à @equipe.", "Types : @types/node.", f"Écris à {ADRESSE}.",
                  "Le paquet `@docs/r.md` se cite.", "version2@docs/r.md", "Un @ seul.")
        with self.subTest("textes réunis"):
            self.aucun_arret({"CLAUDE.md": "\n".join(textes) + "\n",
                              "equipe/membres.txt": "x\n", "docs/r.md": "x\n"})

    def test_s3_ce_que_l_outil_lit_deja(self):
        cas = (("import d'une règle", {"CLAUDE.md": "@.claude/rules/a.md\n",
                                       ".claude/rules/a.md": "Règle.\n"}),
               ("import depuis une règle", {"CLAUDE.md": "Règles.\n",
                                            ".claude/rules/a.md": "@../../CLAUDE.md\n"}),
               ("import des réglages", {"CLAUDE.md": "@.claude/settings.json\n",
                                        ".claude/settings.json": "{}"}),
               ("AGENTS.md lié", {"CLAUDE.md": "Règles.\n", "AGENTS.md": Lien("CLAUDE.md")}),
               ("lié de sous-dossier", {"CLAUDE.md": "R.\n",
                                        "sous/AGENTS.md": Lien("../CLAUDE.md")}),
               ("lié au .claude/CLAUDE.md", {".claude/CLAUDE.md": "R.\n",
                                             "AGENTS.md": Lien(".claude/CLAUDE.md")}))
        for nom, fichiers in cas:
            with self.subTest(nom):
                self.aucun_arret(fichiers)

    def test_s3_fichiers_qui_ne_portent_pas_d_interdits(self):
        self.aucun_arret({
            "sous/.claude/skills/x/SKILL.md": "x\n", "sous/.claude/agents/a.md": "x\n",
            "sous/.claude/skills": Lien("../ailleurs"), ".claude/skills/y/SKILL.md": "x\n",
            "sous/.claude/rules/note.txt": "x\n", "docs/MES-AGENTS.md": "x\n",
            "docs/claude.md.txt": "x\n", "settings.local.json": "{}",
            "sous/settings.json": "{}", "docs/rules/a.md": "x\n"})


class Confirmation(Projet):
    """S4 et S5 : --sources-vues."""

    def confirmee(self, fichiers):
        rev = self.cas(fichiers)
        liste = self.liste()
        code, sortie = self.confirmer(liste, rev)
        self.assertEqual(code, 0, sortie)
        self.assertEqual(sorted(lire_json(liste)["projets"]["A"].get("sources_vues", [])),
                         sources_hors_de_vue(self.d, rev))
        self.assertTrue(lire_json(liste)["projets"]["A"].get("sources_vues"), sortie)
        self.verifier_lu(self.lire(liste))
        return liste, rev

    def test_s4_confirmer_puis_lire(self):
        cas = ({"AGENTS.md": "a\n"}, {"CLAUDE.md": "@~/notes.md\n"},
               {"CLAUDE.md": "@docs/absent.md\n"},
               {"AGENTS.md": Lien("docs/x.txt"), "docs/x.txt": "v1\n"},
               {"sous/.claude": Lien("../ailleurs")})
        for fichiers in cas:
            with self.subTest(fichiers=list(fichiers)):
                self.confirmee(fichiers)

    def test_s4_un_changement_arrete_de_nouveau(self):
        lie = {"AGENTS.md": Lien("docs/x.txt"), "docs/x.txt": "v1\n"}
        meme = {"CLAUDE.md": "@n.txt\n", "n.txt": "même\n"}
        cas = (("contenu", {"AGENTS.md": "v1\n"}, {"AGENTS.md": "v2\n"}, "AGENTS.md"),
               ("cible d'un lien", lie, {"docs/x.txt": "v2\n"}, "AGENTS.md"),
               ("dossier lié", {"sous/.claude": Lien("../regles"), "regles/a.md": "v1\n"},
                {"regles/a.md": "v2\n"}, "sous/.claude"),
               ("dossier lié, autre casse", {"sous/.claude": Lien("../Regles"), "regles/a.md": "v1\n"},
                {"regles/a.md": "v2\n"}, "sous/.claude"),
               ("même écriture hors du projet", {"CLAUDE.md": "@../../x.md\n"},
                {"CLAUDE.md": "R.\n", ".claude/CLAUDE.md": "@../../x.md\n"}, "../x.md"),
               ("lien retourné", lie, {"AGENTS.md": Lien("docs/y.txt"), "docs/y.txt": "v1\n"},
                "AGENTS.md"),
               ("cible d'un import", meme, {"n.txt": "autre\n"}, "n.txt"),
               ("même fichier, autre dossier", meme,
                {".claude/CLAUDE.md": "@n.txt\n", ".claude/n.txt": "même\n"}, ".claude/n.txt"),
               ("même nom absent, autre dossier", {"CLAUDE.md": "@n.md\n"},
                {".claude/CLAUDE.md": "@n.md\n"}, ".claude/n.md"))
        for nom, avant, apres, source in cas:
            with self.subTest(nom):
                liste, rev = self.confirmee(avant)
                suite = self.cas(apres, parent=rev)
                self.verifier_arret(self.lire(liste), suite, source)

    def test_s4_source_arrivee_apres_le_commit_confirme(self):
        c1 = self.cas({"AGENTS.md": "a\n"})
        c2 = self.cas({"sous/AGENTS.md": "b\n"}, parent=c1)
        liste = self.liste()
        code, sortie = self.confirmer(liste, c1[:10])
        self.assertEqual(code, 0, sortie)
        vues = lire_json(liste)["projets"]["A"].get("sources_vues", [])
        self.assertEqual(len(vues), 1, vues)
        self.verifier_arret(self.lire(liste), c2, "sous/AGENTS.md")

    def test_s4_jusqua_les_sources_des_deux_commits_comptent(self):
        c1 = self.cas({"AGENTS.md": "v1\n"})
        c2 = self.cas({"AGENTS.md": "v2\n"}, parent=c1)
        for confirme, manque in ((c2, c1), (c1, c2)):
            with self.subTest(confirme="tête" if confirme == c2 else "commit lu"):
                liste = self.liste()
                self.assertEqual(self.confirmer(liste, confirme)[0], 0)
                code, sortie = self.lire(liste, "--projet", "A", "--jusqua", c1)
                self.verifier_arret((code, sortie), manque, "AGENTS.md")
                self.assertEqual(self.confirmer(liste, manque)[0], 0)
                self.assertEqual(len(lire_json(liste)["projets"]["A"]["sources_vues"]), 2)
                self.verifier_lu(self.lire(liste, "--projet", "A", "--jusqua", c1))

    def test_s5_affiche_sources_et_interdits_de_la_tete_sans_lire(self):
        c1 = self.cas({"AGENTS.md": SENTINELLE})
        self.cas({"CLAUDE.md": "Ne lis jamais `coffre/cle.md`.\n", JOURNAL: "# J\nlue\n"},
                 parent=c1)
        liste, avant = self.liste(), empreinte(self.d)
        code, sortie = self.confirmer(liste, c1)
        self.assertEqual(code, 0, sortie)
        self.assertIn("AGENTS.md", sortie)
        self.assertIn("coffre/cle.md", sortie)
        self.assertNotIn(SENTINELLE, sortie)
        self.assertNotIn("## git log", sortie)
        self.assertEqual(lire_json(liste)["projets"]["A"]["dernier_commit"], self.base)
        self.assertEqual(empreinte(self.d), avant)

    def test_s5_refus_liste_inchangee(self):
        tete = self.cas({JOURNAL: "# Journal\nsuite\n"})
        hors = git(self.d, "commit-tree", f"{self.base}^{{tree}}", "-p", self.base, "-m", "hors")
        git(self.d, "branch", "-f", "hors", hors)
        liste = self.liste()
        donnees = lire_json(liste)["projets"]
        donnees["B"] = dict(donnees["A"])
        ecrire_liste(liste, donnees)
        vues = ("--sources-vues", tete)
        cas = (vues, ("--projet", "A", "--projet", "B", *vues),
               ("--projet", "A", "--marquer", *vues), ("--projet", "A", "--jusqua", tete, *vues),
               ("--projet", "A", "--depuis", self.base, *vues),
               ("--projet", "A", "--depuis-date", "2100-01-01", *vues),
               ("--projet", "A", "--sources-vues", "0" * 40),
               ("--projet", "A", "--sources-vues", hors))
        avant = (liste.read_bytes(), empreinte(self.d))
        for args in cas:
            with self.subTest(args=args):
                code, sortie = self.lire(liste, *args)
                self.assertEqual(code, 1, sortie)
                self.assertNotIn("Traceback", sortie)
                self.assertEqual((liste.read_bytes(), empreinte(self.d)), avant)


class Reglages(Projet):
    """S6 et S8 : .claude/settings.json."""

    def reglages(self, contenu):
        return self.cas({".claude/settings.json": json.dumps(contenu)})

    def test_s6_forme_inattendue(self):
        cas = [([], ""), ("texte", ""), (12, ""), (None, "")]
        cas += [({"permissions": v}, "permissions") for v in ([], "x", None, 3)]
        cas += [({"permissions": {"deny": v}}, "deny")
                for v in (None, "Read(a.md)", {"Read(a.md)": 1}, [1], ["Read(a.md)", None], 4)]
        for contenu, cle in cas:
            with self.subTest(contenu=contenu):
                self.reglages(contenu)
                code, sortie = self.lire(self.liste())
                self.assertEqual(code, 1, sortie)
                self.assertNotIn("Traceback", sortie)
                self.assertIn("settings.json", sortie)
                self.assertIn(cle, sortie)
                self.assertNotIn("# Projet A", sortie)

    def test_s6_absent_ou_vide(self):
        for contenu in ({}, {"permissions": {}}, {"permissions": {"deny": []}},
                        {"permissions": {"allow": ["Read(a.md)"]}}):
            with self.subTest(contenu=contenu):
                self.reglages(contenu)
                self.verifier_lu(self.lire(self.liste()))

    def test_s8_refus_read(self):
        voisins = ["public/secret.md.txt", "privee/a.md"]
        cas = (("Read(secret.md)", ["secret.md", "sous/secret.md"], voisins),
               ("Read(prive/**)", ["prive/a.md", "prive/b/c.md"], voisins),
               ("Read(./prive)", ["prive/a.md", "prive/b/c.md"], voisins),
               ("Read(prive)", ["prive/a.md"], voisins),
               ("Read", [JOURNAL, "secret.md", "prive/a.md", *voisins], []))
        for regle, refuses, lisibles in cas:
            with self.subTest(regle=regle):
                self.reglages({"permissions": {"deny": [regle]}})
                code, sortie = self.lire(self.liste(journal=[*refuses, *lisibles]))
                self.assertEqual(code, 2, sortie)
                ecartes = set(re.findall(r"^- (\S+) : ", sortie.partition("## Refusés")[2], re.M))
                self.assertEqual(ecartes, set(refuses), sortie)


if __name__ == "__main__":
    unittest.main()
