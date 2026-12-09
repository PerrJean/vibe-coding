"""Tests de la section « Migrations » de outils/lire_projets.py (registre/0053, C2 à C8).

Lancement : python -m unittest outils/test_lire_projets_migrations.py. lire_projets.py lit le
guide et le CHANGELOG sur le disque du dépôt qui le porte : il se lance donc depuis un dépôt du
modèle jetable (copie de outils/*.py hors tests, guide et CHANGELOG de fixture), sur des projets
jetables, dans un dossier temporaire, la liste passée par --liste. Jamais ce dépôt.
"""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import migrations  # noqa: E402
import test_migrations as tm  # noqa: E402

GUIDE = """# Migrer un projet

## De 4.7 à la version suivante (à paraître)

Actions à noter au journal :

| Action | À faire dans le projet | Mesure attendue en retour |
| --- | --- | --- |
| `M48-1` | Typer les lignes de refacto. | Au premier chantier : remplacements faits. |
| `M51-1` | Ajouter la septième puce. | aucune |
| `M45-1` | Reprendre `verifier`. | `./verifier --mesures` après une vague |
| `M46-2` | Ajouter la sixième puce. | Une ligne de mesure. |
| `M47-1` | Faire e. |  Aucune  |

## De 4.6 à 4.7

| Action | À faire dans le projet | Mesure attendue en retour |
| --- | --- | --- |
| `M40-1` | Faire a. | Une mesure de a. |

## De 4.5 à 4.6

| Action | À faire dans le projet | Mesure attendue en retour |
| --- | --- | --- |
| `M39-1` | Faire z. | Une mesure de z. |
"""

GABARIT = ("6. `Mesures pour le modèle :`, puis une sous-puce par mesure : l'identifiant de "
           "l'action en tête (`M45-1, verifier`).\n"
           "7. `Migrations appliquées :`, puis une sous-puce par action notée (`M45-1`).\n")

MESURES = ("- Mesures pour le modèle :\n"
           "  - M48-1, refacto au fil des chantiers | 2 remplacements (registre) | moins de copies"
           " | atteint\n"
           "  - `M40-1`, a | m | e | atteint\n"
           "  - 4.8, verifier | M45-1 mesuré par ./verifier --mesures | e | non\n"
           "  - M46-2, sixième puce | m | e | atteint\n")

APPLIQUEES = ("- Migrations appliquées :\n"
              "  - `M48-1` | appliquée | lignes typées\n"
              "  - M46-2 | écartée | pas de backlog\n"
              "  - M45-1 | adaptée | verifier repris\n"
              "  - M40-1 | reportée | plus tard\n")


def journal(version="4.6", mesures=MESURES, appliquees=APPLIQUEES):
    """Journal de projet : tampon, gabarit, un bloc de vague ; mentions hors puce 6 de M45-1."""
    tete = f"# Journal de méthode : essai\n\nModèle vibe-coding {version}\n\n" if version else \
        "# Journal de méthode : essai\n\nSans tampon.\n\n"
    return (tete + GABARIT + "\n## Vagues\n\n### 2026-12-01 — essai\n\n"
            "Récit : M45-1 reste à mesurer.\n\n#### Bloc de vague\n\n- Constats :\n"
            "  - mineur | migration | M45-1 non mesurée | cause | correctif | rien\n"
            "- Fiches closes : aucun\n" + mesures + appliquees)


SANS_NOTE = journal(mesures="- Mesures pour le modèle : aucun\n",
                    appliquees="- Migrations appliquées : aucune\n")

ATTENDU_C2 = [
    "- M48-1 : appliquée ; mesure : revenue",
    "- M51-1 : non notée ; mesure : sans objet",
    "- M45-1 : adaptée ; mesure : non revenue",
    "- M46-2 : écartée ; mesure : sans objet",
    "- M47-1 : non notée ; mesure : sans objet",
    "- M40-1 : reportée ; mesure : revenue",
]
TETE_C2 = ("## Migrations : projet en 4.6, modèle en 4.7 (guide et CHANGELOG lus sur le disque "
           "du dépôt) ; 6 dues, dont 2 non notées, 1 mesures non revenues")
BLOCS = "## Blocs de vague ajoutés : "
LIGNE_ACTION = re.compile(r"^- M\d+-\d+ :")


def section(sortie):
    """(en-tête « ## Migrations », lignes d'action qui suivent, première ligne non vide après)."""
    lignes = sortie.splitlines()
    i = next((k for k, l in enumerate(lignes) if l.startswith("## Migrations")), None)
    if i is None:
        return None, [], None
    j = i + 1
    while j < len(lignes) and LIGNE_ACTION.match(lignes[j]):
        j += 1
    suite = next((l for l in lignes[j:] if l.strip()), None)
    return lignes[i], lignes[i + 1:j], suite


BLOCS_SUIVENT = "(blocs)"


def non_lues(sortie):
    """(lignes de la section après les lignes d'action, jusqu'à la ligne vide ; BLOCS_SUIVENT si
    la première ligne non vide qui suit est celle des blocs de vague, sinon cette ligne)."""
    lignes = sortie.splitlines()
    i = next(k for k, l in enumerate(lignes) if l.startswith("## Migrations"))
    j = i + 1
    while j < len(lignes) and LIGNE_ACTION.match(lignes[j]):
        j += 1
    k = j
    while k < len(lignes) and lignes[k].strip():
        k += 1
    suite = next((l for l in lignes[k:] if l.strip()), "")
    return lignes[j:k], BLOCS_SUIVENT if suite.startswith(BLOCS) else suite


# --- mesures_revenues, sur du texte -----------------------------------------------------------


class MesuresRevenues(unittest.TestCase):
    def test_premier_champ_seulement_et_backticks(self):
        self.assertEqual(migrations.mesures_revenues(journal()), {"M48-1", "M40-1", "M46-2"})

    def test_plusieurs_puces_6_et_plusieurs_identifiants(self):
        texte = journal() + ("\n### 2026-12-05 — seconde\n\n#### Bloc de vague\n\n"
                             "- Mesures pour le modèle :\n"
                             "\t- `M51-1` et M47-1, puces | m | M39-1 en effet | atteint\n"
                             "  - Aucune.\n- Migrations appliquées : aucune\n")
        self.assertEqual(migrations.mesures_revenues(texte),
                         {"M48-1", "M40-1", "M46-2", "M51-1", "M47-1"})

    def test_migrations_constats_et_recit_ne_comptent_pas(self):
        self.assertEqual(migrations.mesures_revenues(journal(mesures="- Mesures pour le modèle :"
                                                                     " aucun\n")), set())
        self.assertEqual(migrations.mesures_revenues(SANS_NOTE), set())


# --- lire_projets.py, sur des dépôts jetables -------------------------------------------------


class Lecture(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.racine = Path(self._tmp.name).resolve()
        self.modele = tm.batir_modele(self.racine, guide=GUIDE)

    def tearDown(self):
        self._tmp.cleanup()

    def projet(self, nom, *etapes):
        """Projet jetable : un premier commit sans journal, puis un commit par dict d'étapes.
        Rend (dossier, [premier commit, commits suivants])."""
        d, premier = tm.batir_projet(self.racine, nom)
        return d, [premier] + [tm.commit(d, e) for e in etapes]

    def liste(self, dossier, depuis, fichiers):
        chemin = self.racine / f"liste-{dossier.name}.json"
        chemin.write_bytes(json.dumps({"projets": {"P": {
            "dossier": str(dossier), "branche": "main", "dernier_commit": depuis,
            "fichiers": fichiers}}}, indent=2).encode("utf-8"))
        return chemin

    def lire(self, liste, *args):
        """lire_projets.py du dépôt du modèle jetable ; rend (code, sortie, erreurs)."""
        env = dict(tm.ENV_GIT, PYTHONIOENCODING="utf-8")
        r = subprocess.run([sys.executable, "-B", str(self.modele / "outils" / "lire_projets.py"),
                            "--liste", str(liste), "--projet", "P", *args],
                           capture_output=True, env=env, timeout=60)
        return r.returncode, r.stdout.decode("utf-8"), r.stderr.decode("utf-8")

    def lire_c2(self, **autres):
        d, commits = self.projet("p", {"JOURNAL_METHODE.md": journal(), **autres})
        fichiers = {"journal": ["JOURNAL_METHODE.md"]}
        if "PASSATION.md" in autres:
            fichiers["passation"] = ["PASSATION.md"]
        return d, self.lire(self.liste(d, commits[0], fichiers))


class Section(Lecture):
    def test_c2_statuts_mesures_et_en_tete(self):
        projet, (code, sortie, erreurs) = self.lire_c2()
        tete, lignes, suite = section(sortie)
        self.assertEqual(code, 0, erreurs)
        self.assertEqual(tete, TETE_C2, sortie)
        self.assertEqual(lignes, ATTENDU_C2, sortie)
        self.assertTrue((suite or "").startswith(BLOCS), suite)

    def test_c2_lecture_seule(self):
        d, commits = self.projet("p", {"JOURNAL_METHODE.md": journal()})
        liste = self.liste(d, commits[0], {"journal": ["JOURNAL_METHODE.md"]})
        avant = (tm.empreinte(d), liste.read_bytes())
        code, sortie, _ = self.lire(liste)
        self.assertEqual(section(sortie)[0], TETE_C2, sortie)
        self.assertEqual((tm.empreinte(d), liste.read_bytes()), avant)

    def test_c3_aucune_et_ecartee_sans_objet(self):
        _, (_, sortie, _) = self.lire_c2()
        lignes = section(sortie)[1]
        self.assertIn("- M51-1 : non notée ; mesure : sans objet", lignes, sortie)
        self.assertIn("- M47-1 : non notée ; mesure : sans objet", lignes, sortie)
        self.assertIn("- M46-2 : écartée ; mesure : sans objet", lignes, sortie)

    def test_c4_fichiers_tamponnes_hors_journal(self):
        tampon = "# Règles\n\nModèle vibe-coding 4.9\n"
        _, (code, sortie, _) = self.lire_c2(**{"CLAUDE.md": tampon, "PASSATION.md": tampon})
        self.assertEqual(code, 0, sortie)
        self.assertEqual(section(sortie)[0], TETE_C2, sortie)

    def test_plusieurs_journaux_dossier_et_absent(self):
        notes = ("# Notes\n\nSans tampon.\n\n- Mesures pour le modèle :\n  - M45-1, v | m | e | x\n"
                 "- Migrations appliquées :\n  - M51-1 | appliquée | puce\n")
        d, commits = self.projet("p", {
            "carnet/a.md": "Modèle vibe-coding 4.9\n\n- Migrations appliquées :\n"
                           "  - M47-1 | appliquée | x\n",
            "NOTES.md": notes, "JOURNAL_METHODE.md": journal(),
            "AUTRE.md": journal("4.8", "- Mesures pour le modèle : aucun\n",
                                "- Migrations appliquées : aucune\n")})
        liste = self.liste(d, commits[0], {"journal": [
            "carnet/", "ABSENT.md", "NOTES.md", "JOURNAL_METHODE.md", "AUTRE.md"]})
        code, sortie, erreurs = self.lire(liste)
        tete, lignes, _ = section(sortie)
        self.assertEqual(code, 0, erreurs)
        self.assertEqual(tete, TETE_C2.replace("2 non notées, 1 mesures", "1 non notées, 0 mesures"),
                         sortie)
        self.assertIn("- M51-1 : appliquée (NOTES.md) ; mesure : sans objet", lignes, sortie)
        self.assertIn("- M45-1 : adaptée ; mesure : revenue", lignes, sortie)
        self.assertIn("- M47-1 : non notée ; mesure : sans objet", lignes, sortie)

    def test_version_inconnue(self):
        d, commits = self.projet("p", {"JOURNAL_METHODE.md": journal(None)})
        code, sortie, _ = self.lire(self.liste(d, commits[0], {"journal": ["JOURNAL_METHODE.md"]}))
        tete, lignes, _ = section(sortie)
        self.assertEqual(tete, "## Migrations : projet en version inconnue, modèle en 4.7 (guide "
                         "et CHANGELOG lus sur le disque du dépôt) ; 7 dues, dont 3 non notées, "
                         "2 mesures non revenues", sortie)
        self.assertEqual(lignes[-1], "- M39-1 : non notée ; mesure : non revenue", sortie)

    def test_c5_statut_au_commit_lu(self):
        d, (c0, c1, _) = self.projet("p", {"JOURNAL_METHODE.md": SANS_NOTE},
                                     {"JOURNAL_METHODE.md": journal("4.7")})
        liste = self.liste(d, c0, {"journal": ["JOURNAL_METHODE.md"]})
        code, sortie, erreurs = self.lire(liste, "--jusqua", c1)
        tete, lignes, _ = section(sortie)
        self.assertEqual(code, 0, erreurs)
        self.assertTrue((tete or "").startswith("## Migrations : projet en 4.6, modèle en 4.7"),
                        sortie)
        self.assertIn("- M48-1 : non notée ; mesure : non revenue", lignes, sortie)
        self.assertNotIn("- M48-1 : appliquée ; mesure : revenue", lignes, sortie)
        code, sortie, _ = self.lire(liste)
        tete, lignes, _ = section(sortie)
        self.assertTrue((tete or "").startswith("## Migrations : projet en 4.7, modèle en 4.7"),
                        sortie)
        self.assertIn("- M48-1 : appliquée ; mesure : revenue", lignes, sortie)

    def test_c6_pas_de_journal_dans_la_liste(self):
        d, commits = self.projet("p", {"JOURNAL_METHODE.md": journal(), "PASSATION.md": "# P\n"})
        for fichiers in ({"passation": ["PASSATION.md"]},
                         {"journal": [], "passation": ["PASSATION.md"]}):
            with self.subTest(fichiers=fichiers):
                code, sortie, erreurs = self.lire(self.liste(d, commits[0], fichiers))
                tete, lignes, suite = section(sortie)
                self.assertEqual(code, 0, erreurs)
                self.assertEqual(tete, "## Migrations : pas de journal dans la liste", sortie)
                self.assertEqual(lignes, [], sortie)
                self.assertTrue((suite or "").startswith(BLOCS), suite)

    def test_aucun_journal_lisible_au_commit_lu(self):
        d, commits = self.projet("p", {"NOTES.md": "# Notes\n"})
        code, sortie, erreurs = self.lire(self.liste(d, commits[0],
                                                     {"journal": ["JOURNAL_METHODE.md"]}))
        tete, lignes, suite = section(sortie)
        self.assertEqual(code, 0, erreurs)
        self.assertEqual(tete, "## Migrations : aucun journal lisible au commit lu", sortie)
        self.assertEqual(lignes, [], sortie)
        self.assertEqual(suite, "- `JOURNAL_METHODE.md` : absente au commit lu", sortie)
        self.assertEqual(non_lues(sortie)[1], BLOCS_SUIVENT, sortie)

    def test_c8_septieme_puce_ni_mesure_ni_constat(self):
        _, (_, sortie, _) = self.lire_c2()
        self.assertIn(BLOCS + "1 ; constats : mineur 1 ; mesures pour le modèle : 4", sortie)


class Refus(Lecture):
    INTERDIT = "# Règles\n\n- Ne lis jamais `JOURNAL_METHODE.md`.\n"

    def refus_du_journal(self, sortie):
        return [l for l in sortie.splitlines() if l.startswith("- JOURNAL_METHODE.md :")]

    def test_c7_journal_refuse_non_lu(self):
        d, commits = self.projet("p", {"JOURNAL_METHODE.md": journal(),
                                       "CLAUDE.md": self.INTERDIT})
        code, sortie, _ = self.lire(self.liste(d, commits[0], {"journal": ["JOURNAL_METHODE.md"]}))
        self.assertEqual(code, 2, sortie)
        self.assertEqual([l for l in sortie.splitlines() if LIGNE_ACTION.match(l)], [], sortie)
        self.assertEqual(len(self.refus_du_journal(sortie)), 1, sortie)
        self.assertIsNotNone(section(sortie)[0], sortie)

    def test_c7_journal_refuse_a_cote_d_un_journal_permis(self):
        d, commits = self.projet("p", {
            "JOURNAL_METHODE.md": journal(), "CLAUDE.md": self.INTERDIT,
            "NOTES.md": "# Notes\n\nModèle vibe-coding 4.8\n"})
        code, sortie, _ = self.lire(self.liste(d, commits[0], {"journal": [
            "JOURNAL_METHODE.md", "NOTES.md"]}))
        tete, lignes, _ = section(sortie)
        self.assertEqual(code, 2, sortie)
        self.assertTrue((tete or "").startswith("## Migrations : projet en 4.8, modèle en 4.7"),
                        sortie)
        self.assertIn("- M48-1 : non notée ; mesure : non revenue", lignes, sortie)
        self.assertEqual(len(self.refus_du_journal(sortie)), 1, sortie)


class GuideDuDisque(Lecture):
    def test_guide_lu_sur_le_disque(self):
        tm.ecrire(self.modele, {"guide/migration.md": GUIDE + (
            "\n## De 4.7 à la suite (à paraître)\n\n| Action | À faire | Mesure |\n"
            "| --- | --- | --- |\n| `M60-1` | Faire f. | aucune |\n")})
        _, (code, sortie, _) = self.lire_c2()
        self.assertIn("- M60-1 : non notée ; mesure : sans objet", section(sortie)[1], sortie)

    def test_guide_ou_changelog_illisible(self):
        d, commits = self.projet("p", {"JOURNAL_METHODE.md": journal()})
        liste = self.liste(d, commits[0], {"journal": ["JOURNAL_METHODE.md"]})
        for nom in ("guide/migration.md", "CHANGELOG.md"):
            with self.subTest(nom=nom):
                chemin = self.modele / nom
                contenu = chemin.read_bytes()
                chemin.unlink()
                try:
                    code, sortie, erreurs = self.lire(liste)
                finally:
                    chemin.write_bytes(contenu)
                tete, lignes, _ = section(sortie)
                self.assertEqual(code, 0, erreurs)
                self.assertTrue((tete or "").startswith("## Migrations : illisibles ("), sortie)
                self.assertTrue(tete.endswith(")"), tete)
                self.assertEqual(lignes, [], sortie)



# --- Revue 1 : entrées journal non lues, tolérances, doublons ----------------------------------


class NonLues(Refus):
    def lire_liste(self, entrees):
        d, commits = self.projet("p", {
            "JOURNAL_METHODE.md": journal(), "CLAUDE.md": self.INTERDIT,
            "NOTES.md": "# Notes\n\nModèle vibe-coding 4.8\n", "carnet/a.md": "# a\n"})
        return self.lire(self.liste(d, commits[0], {"journal": entrees}))

    def test_journal_refuse_sa_ligne(self):
        code, sortie, _ = self.lire_liste(["JOURNAL_METHODE.md", "NOTES.md"])
        tete, lignes, _ = section(sortie)
        self.assertEqual(code, 2, sortie)
        self.assertTrue((tete or "").startswith("## Migrations : projet en 4.8"), sortie)
        self.assertTrue(lignes, sortie)
        self.assertEqual(non_lues(sortie), (["- `JOURNAL_METHODE.md` : journal refusé"],
                                            BLOCS_SUIVENT), sortie)
        self.assertEqual(len(self.refus_du_journal(sortie)), 1, sortie)

    def test_absente_sa_ligne(self):
        code, sortie, erreurs = self.lire_liste(["ABSENT.md", "NOTES.md"])
        self.assertEqual(code, 0, erreurs)
        self.assertTrue(section(sortie)[1], sortie)
        self.assertEqual(non_lues(sortie), (["- `ABSENT.md` : absente au commit lu"],
                                            BLOCS_SUIVENT), sortie)

    def test_dossier_sa_ligne(self):
        code, sortie, erreurs = self.lire_liste(["carnet/", "NOTES.md"])
        self.assertEqual(code, 0, erreurs)
        self.assertTrue(section(sortie)[1], sortie)
        self.assertEqual(non_lues(sortie), (["- `carnet/` : dossier, non lu"], BLOCS_SUIVENT),
                         sortie)

    def test_ordre_de_la_liste(self):
        code, sortie, _ = self.lire_liste(["carnet", "JOURNAL_METHODE.md", "NOTES.md",
                                           "ABSENT.md"])
        self.assertEqual(code, 2, sortie)
        lignes, apres = non_lues(sortie)
        self.assertEqual(lignes, ["- `carnet` : dossier, non lu",
                                  "- `JOURNAL_METHODE.md` : journal refusé",
                                  "- `ABSENT.md` : absente au commit lu"], sortie)
        self.assertEqual(apres, BLOCS_SUIVENT, sortie)
        self.assertFalse([l for l in lignes if re.match(r"- M\d", l)], sortie)

    def test_tous_refuses(self):
        code, sortie, _ = self.lire_liste(["JOURNAL_METHODE.md"])
        tete, lignes, _ = section(sortie)
        self.assertEqual(code, 2, sortie)
        self.assertEqual(tete, "## Migrations : aucun journal lisible au commit lu", sortie)
        self.assertEqual(lignes, [], sortie)
        self.assertEqual(non_lues(sortie), (["- `JOURNAL_METHODE.md` : journal refusé"],
                                            BLOCS_SUIVENT), sortie)
        self.assertEqual(len(self.refus_du_journal(sortie)), 1, sortie)


class Tolerances(unittest.TestCase):
    def test_puce_mesures_tolerante(self):
        for tete in ("- **Mesures pour le modèle** :", "* `Mesures pour le modèle :`",
                     "- mesures pour le modele :", "- `Mesures pour le Modèle` :"):
            with self.subTest(tete=tete):
                texte = journal(mesures=f"{tete}\n  - M45-1, verifier | m | e | atteint\n")
                self.assertEqual(migrations.mesures_revenues(texte), {"M45-1"})
                self.assertIn("- M45-1 : adaptée ; mesure : revenue",
                              migrations.lignes_migrations(GUIDE, tm.CHANGELOG, [texte]))

    def test_aucune_avec_ponctuation_et_backticks(self):
        guide = GUIDE.replace("| aucune |", "| `aucune` |").replace("|  Aucune  |",
                                                                      "| Aucune. |")
        self.assertNotEqual(guide, GUIDE)
        lignes = migrations.lignes_migrations(guide, tm.CHANGELOG, [SANS_NOTE])
        self.assertIn("- M51-1 : non notée ; mesure : sans objet", lignes)
        self.assertIn("- M47-1 : non notée ; mesure : sans objet", lignes)
        guide = GUIDE.replace("| aucune |", "| **Aucune.** |")
        self.assertIn("- M51-1 : non notée ; mesure : sans objet",
                      migrations.lignes_migrations(guide, tm.CHANGELOG, [SANS_NOTE]))

    def test_identifiant_en_double_une_fois(self):
        guide = GUIDE.replace("| `M40-1` | Faire a. | Une mesure de a. |",
                              "| `M40-1` | Faire a. | Une mesure de a. |\n"
                              "| `M48-1` | Encore. | Autre mesure. |\n"
                              "| `M45-1` | Encore. | aucune |")
        self.assertNotEqual(guide, GUIDE)
        lignes = migrations.lignes_migrations(guide, tm.CHANGELOG, [journal()])
        self.assertEqual(lignes, [TETE_C2, *ATTENDU_C2])

    def test_note_d_un_autre_journal_nommee(self):
        notes = "- Migrations appliquées :\n  - M51-1 | appliquée | x\n  - M48-1 | écartée | y\n"
        lignes = migrations.lignes_migrations(GUIDE, tm.CHANGELOG, [
            ("NOTES.md", notes), ("JOURNAL_METHODE.md", journal())])
        self.assertIn("- M51-1 : appliquée (NOTES.md) ; mesure : sans objet", lignes)
        self.assertIn("- M48-1 : appliquée ; mesure : revenue", lignes)
        self.assertIn("- M45-1 : adaptée ; mesure : non revenue", lignes)


if __name__ == "__main__":
    unittest.main()
