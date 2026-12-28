"""Tests de outils/inscrire_projet.py et de la liste locale (registre/0057, I1 à I9).

Lancement : python -m unittest outils/test_inscrire_projet.py. Projets jetables et dossier
personnel jetable ; la liste est passée par --liste, sauf pour I7, joué dans un dépôt du modèle
jetable où les scripts sont copiés.
"""
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from depots_jetables import (OUTILS, commit, ecrire_liste, empreinte, git, lancer,  # noqa: E402
                             lire_json, nouveau)

INSCRIRE = OUTILS / "inscrire_projet.py"
LIRE = OUTILS / "lire_projets.py"
JOURNAL = "JOURNAL_METHODE.md"
FICHIERS = {"journal": [JOURNAL], "registre": ["registre/"], "passation": ["PASSATION.md"],
            "idees": ["IDEES.md"]}
PRESENTS = {JOURNAL: "# Journal\n", "registre/0001-essai.md": "# 0001 — Essai\n",
            "PASSATION.md": "# Passation\n", "IDEES.md": "# Idées\n"}
DATES = ("2026-03-01T12:00:00 +0000", "2026-05-01T12:00:00 +0000")


def barres(chemin):
    return str(chemin).replace("\\", "/")


class Base(unittest.TestCase):
    def setUp(self):
        self.racine = Path(tempfile.mkdtemp(prefix="inscrire-")).resolve()
        self.addCleanup(shutil.rmtree, self.racine, True)
        self.maison = self.racine / "maison"
        self.maison.mkdir()
        self.liste = self.racine / "liste.json"

    def projet(self, nom="p", fichiers=None, branche="main", sous=None):
        d = nouveau(sous or self.racine, nom, branche)
        rev = commit(d, PRESENTS if fichiers is None else fichiers, branche=branche)
        return d, rev

    def inscrire(self, dossier, *args, liste=None):
        return lancer(INSCRIRE, dossier, *args, "--liste", liste or self.liste,
                      maison=self.maison)

    def lire(self, *args, liste=None):
        return lancer(LIRE, "--liste", liste or self.liste, *args, maison=self.maison)

    def projets(self):
        self.assertTrue(self.liste.is_file(), "liste non écrite")
        return lire_json(self.liste)["projets"]

    def reussi(self, resultat):
        code, sortie = resultat
        self.assertEqual(code, 0, sortie)
        self.assertNotIn("Traceback", sortie)
        return sortie

    def refuse(self, resultat, code_attendu=1):
        code, sortie = resultat
        self.assertEqual(code, code_attendu, sortie)
        self.assertNotIn("Traceback", sortie)
        self.assertTrue(sortie.strip(), "aucun message")
        return sortie


class Inscription(Base):
    def test_i1_liste_absente_puis_second_projet(self):
        a, rev_a = self.projet("a")
        b, rev_b = self.projet("b")
        sortie = self.reussi(self.inscrire(a, "--depuis", rev_a[:8]))
        self.assertIn("cré", sortie.lower())
        for element in (rev_a[:7], "main", JOURNAL):
            self.assertIn(element, sortie)
        self.assertEqual(self.projets(), {"A": {
            "dossier": barres(a), "branche": "main", "fichiers": FICHIERS,
            "dernier_commit": rev_a}})
        self.reussi(self.inscrire(b, "--depuis", rev_b))
        self.assertEqual(sorted(self.projets()), ["A", "B"])
        sortie = self.reussi(self.lire())
        self.assertIn("# Projet A", sortie)
        self.assertIn("# Projet B", sortie)

    def test_i2_lettre_suivante_et_autres_champs(self):
        d, rev = self.projet()
        autre = {"dossier": "~/ailleurs", "fichiers": {"journal": ["x.md"]},
                 "dernier_commit": "abc", "sources_vues": ["- n.md"], "note": "à garder"}
        for avant, lettre in (({"A": autre, "C": autre}, "D"), ({"B": autre}, "C"), ({}, "A")):
            with self.subTest(avant=list(avant)):
                ecrire_liste(self.liste, avant)
                self.reussi(self.inscrire(d, "--depuis", rev))
                apres = self.projets()
                self.assertEqual(sorted(apres), sorted([*avant, lettre]))
                self.assertEqual({k: apres[k] for k in avant}, avant)
        ecrire_liste(self.liste, {"Z": autre})
        octets = self.liste.read_bytes()
        self.refuse(self.inscrire(d, "--depuis", rev))
        self.assertEqual(self.liste.read_bytes(), octets)

    def test_i3_meme_dossier_deux_fois(self):
        d, rev = self.projet("perso", sous=self.maison)
        self.reussi(self.inscrire(d, "--depuis", rev))
        self.assertEqual(self.projets()["A"]["dossier"], "~/perso")
        octets = self.liste.read_bytes()
        variantes = [str(d), barres(d) + "/"]
        if os.name == "nt":
            variantes.append(str(d).upper())
        for dossier in variantes:
            with self.subTest(dossier=dossier):
                sortie = self.reussi(self.inscrire(dossier, "--depuis", rev))
                self.assertRegex(sortie, r"\bA\b")
                self.assertEqual(self.liste.read_bytes(), octets)

    def test_i4_dossiers_et_arguments_refuses(self):
        d, rev = self.projet()
        git(d, "worktree", "add", "-q", "-b", "lie", str(self.racine / "lie"))
        (d / "sous").mkdir(exist_ok=True)
        vide = nouveau(self.racine, "vide")
        ferme, rev_ferme = self.projet("ferme", {
            **PRESENTS, "CLAUDE.md": "Ne lis jamais `JOURNAL_METHODE.md`, `registre/`, "
                                     "`PASSATION.md`, `IDEES.md`.\n"})
        cas = (("worktree lié", (self.racine / "lie", "--depuis", rev), 1),
               ("sous-dossier", (d / "sous", "--depuis", rev), 1),
               ("dossier absent", (self.racine / "absent", "--depuis", rev), 1),
               ("sans commit", (vide, "--depuis", "HEAD"), 1),
               ("tous interdits", (ferme, "--depuis", rev_ferme), 1),
               ("sans départ", (d,), 2),
               ("départ inconnu", (d, "--depuis", "0" * 40), 1),
               ("sorte inconnue", (d, "--depuis", rev, "--fichier", "autre=a.md"), 1))
        for nom, args, code in cas:
            with self.subTest(nom):
                self.refuse(self.inscrire(*args), code)
                self.assertFalse(self.liste.exists())

    def test_i4_liste_mal_formee_ou_dans_un_projet(self):
        d, rev = self.projet()
        for texte in ("[]", '{"projets": []}', '{"projets": null}', '{"projets": {"A": null}}',
                      "{", '{"projets": {"é": '):
            with self.subTest(texte=texte):
                self.liste.write_bytes(texte.encode("cp1252"))
                self.refuse(self.inscrire(d, "--depuis", rev))
                self.assertEqual(self.liste.read_bytes(), texte.encode("cp1252"))
        autre, rev_autre = self.projet("autre")
        dedans = d / "liste.json"
        with self.subTest("liste absente, dans le projet inscrit"):
            self.refuse(self.inscrire(d, "--depuis", rev, liste=dedans))
            self.assertFalse(dedans.exists())
        with self.subTest("liste dans le dossier d'un projet déjà listé"):
            ecrire_liste(dedans, {"A": {"dossier": str(d), "fichiers": FICHIERS}})
            octets = dedans.read_bytes()
            self.refuse(self.inscrire(autre, "--depuis", rev_autre, liste=dedans))
            self.assertEqual(dedans.read_bytes(), octets)

    def test_i5_branche_trouvee(self):
        for nom in ("main", "master", "tronc"):
            with self.subTest(branche=nom):
                d, rev = self.projet(f"p-{nom}", branche=nom)
                self.reussi(self.inscrire(d, "--depuis", rev, liste=self.liste))
                trouves = [p for p in self.projets().values() if p["dossier"] == barres(d)]
                self.assertEqual([p["branche"] for p in trouves], [nom])

    def branche_inscrite(self, d, *args):
        self.liste.unlink(missing_ok=True)
        self.reussi(self.inscrire(d, *args))
        return self.projets()["A"]["branche"]

    def test_i5_tete_detachee_origin_et_option(self):
        d, rev = self.projet("avec-main")
        git(d, "update-ref", "--no-deref", "HEAD", rev)
        with self.subTest("tête détachée avec main"):
            self.assertEqual(self.branche_inscrite(d, "--depuis", rev), "main")
        git(d, "branch", "tronc", rev)
        with self.subTest("--branche"):
            self.assertEqual(self.branche_inscrite(d, "--depuis", rev, "--branche", "tronc"),
                             "tronc")
        with self.subTest("origin/HEAD"):
            git(d, "update-ref", "refs/remotes/origin/tronc", rev)
            git(d, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/tronc")
            self.assertEqual(self.branche_inscrite(d, "--depuis", rev), "tronc")
        with self.subTest("tête détachée sans main ni master"):
            seul, rev_seul = self.projet("sans", branche="tronc")
            git(seul, "update-ref", "--no-deref", "HEAD", rev_seul)
            self.liste.unlink(missing_ok=True)
            sortie = self.refuse(self.inscrire(seul, "--depuis", rev_seul))
            self.assertIn("--branche", sortie)
            self.assertFalse(self.liste.exists())

    def test_i6_projet_intact(self):
        d, rev = self.projet()
        avant = empreinte(d)
        for depart in (("--depuis", rev), ("--depuis-date", "2100-01-01")):
            with self.subTest(depart=depart[0]):
                self.liste.unlink(missing_ok=True)
                self.reussi(self.inscrire(d, *depart))
                self.assertEqual(self.projets()["A"]["dernier_commit"], rev)
                self.assertEqual(empreinte(d), avant)

    def test_i7_depuis_un_worktree_du_modele_la_liste_va_au_dossier_principal(self):
        modele = nouveau(self.racine, "modele")
        (modele / "outils").mkdir()
        for source in [*OUTILS.glob("*.py"), OUTILS / "projets-lus.exemple.json"]:
            if not source.name.startswith("test_"):
                shutil.copy(source, modele / "outils" / source.name)
        git(modele, "add", "-A")
        git(modele, "commit", "-qm", "modèle")
        lie = self.racine / "modele-lie"
        git(modele, "worktree", "add", "-q", "-b", "chantier", str(lie))
        d, rev = self.projet()
        self.reussi(lancer(lie / "outils" / "inscrire_projet.py", d, "--depuis", rev,
                           maison=self.maison, cwd=lie))
        self.liste = modele / "outils" / "projets-lus.json"
        self.assertEqual(list(self.projets()), ["A"])
        self.assertFalse((lie / "outils" / "projets-lus.json").exists())
        sortie = self.reussi(lancer(lie / "outils" / "lire_projets.py", maison=self.maison))
        self.assertIn("# Projet A", sortie)


class Fichiers(Base):
    def test_i9_absent_nomme_et_interdit_ecarte(self):
        d, rev = self.projet("p", {
            JOURNAL: "# Journal\n", "IDEES.md": "# Idées\n",
            "CLAUDE.md": "Ne lis jamais `IDEES.md`.\n",
            ".claude/settings.json": json.dumps(
                {"permissions": {"deny": ["Read(./coffre/**)"]}})})
        sortie = self.reussi(self.inscrire(d, "--depuis", rev, "--fichier",
                                           "passation=coffre/p.md"))
        fichiers = self.projets()["A"]["fichiers"]
        self.assertEqual(fichiers.get("journal"), [JOURNAL])
        self.assertEqual(fichiers.get("registre"), ["registre/"])
        self.assertFalse(fichiers.get("idees"))
        self.assertFalse(fichiers.get("passation"))
        for nomme in ("registre/", "IDEES.md", "coffre/p.md"):
            self.assertIn(nomme, sortie)
        self.reussi(self.lire())

    def test_i9_fichier_remplace_puis_lu(self):
        d, rev = self.projet("p", {"docs/journal.md": "# Journal\n", "notes.md": "x\n"})
        self.reussi(self.inscrire(d, "--depuis", rev, "--fichier", "journal=docs/journal.md",
                                  "--fichier", "idees=notes.md"))
        fichiers = self.projets()["A"]["fichiers"]
        self.assertEqual(fichiers["journal"], ["docs/journal.md"])
        self.assertEqual(fichiers["idees"], ["notes.md"])
        commit(d, {"docs/journal.md": "# Journal\nligne neuve\n"}, [rev])
        self.assertIn("ligne neuve", self.reussi(self.lire()))

    def test_i9_source_hors_de_vue_signalee_sans_bloquer(self):
        d, rev = self.projet("p")
        commit(d, {"AGENTS.md": "SENTINELLE\n"}, [rev])  # arrivée après le départ
        sortie = self.reussi(self.inscrire(d, "--depuis", rev))
        self.assertIn("AGENTS.md", sortie)
        self.assertNotIn("SENTINELLE", sortie)
        self.assertFalse(self.projets()["A"].get("sources_vues"))


class Gestes(Base):
    def test_inscrire_deux_fois_avec_d_autres_options(self):
        d, rev = self.projet()
        self.reussi(self.inscrire(d, "--depuis", rev))
        octets = self.liste.read_bytes()
        for options in (("--fichier", "journal=autre.md"), ("--branche", "main")):
            with self.subTest(options=options):
                self.reussi(self.inscrire(d, "--depuis", rev, *options))
                self.assertEqual(self.liste.read_bytes(), octets)

    def test_fichier_repete_barres_inverses_et_dossier(self):
        d, rev = self.projet()
        self.reussi(self.inscrire(d, "--depuis", rev, "--fichier", "journal=docs\\j.md",
                                  "--fichier", "journal=./" + JOURNAL,
                                  "--fichier", "registre=.\\fiches\\"))
        fichiers = self.projets()["A"]["fichiers"]
        self.assertEqual(fichiers["journal"], ["docs/j.md", JOURNAL])
        self.assertEqual(fichiers["registre"], ["fiches/"])

    def test_fichier_au_chemin_vide_refuse(self):
        d, rev = self.projet()
        for texte in ("journal=", "journal"):
            with self.subTest(texte=texte):
                self.refuse(self.inscrire(d, "--depuis", rev, "--fichier", texte))
                self.assertFalse(self.liste.exists())

    def test_sorte_entierement_ecartee_omise(self):
        d, rev = self.projet("p", {**PRESENTS, "CLAUDE.md": "Ne lis jamais `IDEES.md`.\n"})
        self.reussi(self.inscrire(d, "--depuis", rev))
        self.assertEqual(sorted(self.projets()["A"]["fichiers"]),
                         ["journal", "passation", "registre"])

    def test_master_passe_avant_la_branche_sortie(self):
        d, rev = self.projet("p", branche="master")
        git(d, "branch", "travail", rev)
        git(d, "symbolic-ref", "HEAD", "refs/heads/travail")
        self.reussi(self.inscrire(d, "--depuis", rev))
        self.assertEqual(self.projets()["A"]["branche"], "master")

    def test_absents_juges_a_la_tete_de_la_branche_inscrite(self):
        d, rev = self.projet()
        autre = commit(d, {"IDEES.md": None}, [rev], branche="tronc")
        sortie = self.reussi(self.inscrire(d, "--depuis", autre, "--branche", "tronc"))
        absents = [l for l in sortie.split("\n") if l.startswith("Absents")]
        self.assertEqual(len(absents), 1, sortie)
        self.assertTrue(absents[0].endswith(": IDEES.md"), absents[0])

    def test_depuis_hors_de_la_branche(self):
        d, rev = self.projet()
        hors = commit(d, {"x.md": "x\n"}, [rev], branche="hors")
        sortie = self.reussi(self.inscrire(d, "--depuis", hors))
        self.assertIn("Attention", sortie)
        self.assertEqual(self.projets()["A"]["dernier_commit"], rev)

    def test_liste_sans_cle_projets_ou_dans_un_dossier_absent(self):
        d, rev = self.projet()
        absent = self.racine / "nulle-part" / "liste.json"
        self.refuse(self.inscrire(d, "--depuis", rev, liste=absent))
        self.liste.write_text("{}", encoding="utf-8")
        self.reussi(self.inscrire(d, "--depuis", rev))
        self.assertEqual(list(self.projets()), ["A"])


class Dates(Base):
    def historique(self):
        d = nouveau(self.racine, "p")
        c1 = commit(d, {JOURNAL: "# Journal\nligne une\n"}, date=DATES[0])
        c2 = commit(d, {JOURNAL: "# Journal\nligne une\nligne deux\n"}, [c1], date=DATES[1])
        return d, c1, c2

    def liste_sur(self, d, rev):
        ecrire_liste(self.liste, {"A": {"dossier": str(d), "branche": "main",
                                        "dernier_commit": rev,
                                        "fichiers": {"journal": [JOURNAL]}}})

    def test_i8_date_avant_le_premier_commit(self):
        d, c1, c2 = self.historique()
        # Une histoire sans lien, fusionnée : la racine des premiers parents reste c1.
        autre = commit(d, {"autre.md": "x\n"}, branche="autre", date="2025-01-01T12:00:00 +0000")
        commit(d, {"autre.md": "x\n"}, [c2, autre], date=DATES[1])
        self.liste_sur(d, c2)
        sortie = self.reussi(self.lire("--depuis-date", "2020-01-01"))
        attention = [l for l in sortie.split("\n") if l.startswith("Attention")]
        self.assertEqual(len(attention), 1, sortie)
        self.assertIn(c1[:7], attention[0])
        self.assertIn(f"# Projet A : {c1[:7]}..", sortie)
        self.assertIn("ligne deux", sortie)
        self.assertNotIn("ligne une", sortie)

    def test_i8_inscription_avant_le_premier_commit(self):
        d, c1, _ = self.historique()
        self.reussi(self.inscrire(d, "--depuis-date", "2020-01-01"))
        self.assertEqual(self.projets()["A"]["dernier_commit"], c1)

    def test_i8_date_ordinaire_inchangee(self):
        d, c1, c2 = self.historique()
        self.liste_sur(d, c2)
        sortie = self.reussi(self.lire("--depuis-date", "2026-04-01T00:00:00 +0000"))
        self.assertNotIn("Attention", sortie)
        self.assertIn(f"# Projet A : {c1[:7]}..{c2[:7]}", sortie)


class ListeLue(Base):
    def test_forme_inattendue(self):
        d, rev = self.projet()

        def projet(**champs):
            base = {"dossier": str(d), "fichiers": {"journal": [JOURNAL]}, "dernier_commit": rev}
            return {"projets": {"A": {**base, **champs}}}

        cas = [[], "x", 3, None, {"projets": []}, {"projets": None}, {"projets": "x"},
               {"projets": {"A": None}}, {"projets": {"A": "x"}}, {"projets": {"A": []}},
               *[projet(fichiers=v) for v in ([], None, "x", 3)],
               *[projet(sources_vues=v) for v in ("x", None, {}, 3, [1])]]
        for contenu in cas:
            with self.subTest(contenu=json.dumps(contenu)[-60:]):
                self.liste.write_text(json.dumps(contenu), encoding="utf-8")
                sortie = self.refuse(self.lire())
                self.assertIn("Erreur", sortie)

    def test_liste_absente_donne_la_commande(self):
        sortie = self.refuse(self.lire())
        self.assertIn("inscrire_projet.py", sortie)
        self.assertNotIn("projets-lus.exemple.json", sortie)


if __name__ == "__main__":
    unittest.main()
