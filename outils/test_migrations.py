"""Tests de outils/migrations.py et outils/signal_demarrage.py (registre/0052, B1 à B7).

Lancement : python -m unittest outils/test_migrations.py. Les fonctions se testent sur du texte ;
le script se lance en sous-processus dans un dépôt du modèle jetable (copie de outils/*.py hors
tests, guide et CHANGELOG de fixture) et sur des projets jetables, dans un dossier temporaire.
Les aides de construction servent aussi à outils/test_maj_main.py.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parent
sys.path.insert(0, str(ICI))
import migrations  # noqa: E402

GUIDE = """# Migrer un projet

## De 4.7 à la version suivante (à paraître)

| Fichier | Ce qui change | Comment l'adopter |
| --- | --- | --- |
| `CLAUDE.md` | Une ligne change. | La remplacer. |

Actions à noter au journal :

| Action | À faire dans le projet | Mesure attendue en retour |
| --- | --- | --- |
| `M48-1` | Donner un type aux lignes de refacto. | Au premier chantier : remplacements faits. |
| `M51-1` | Ajouter la septième puce du bloc de vague. | aucune |

## De 4.6 à 4.7

| Fichier | Ce qui change | Comment l'adopter |
| --- | --- | --- |
| `verifier` | Python vérifié. | Le remplacer. |
"""

CHANGELOG = "# Historique\n\n## À paraître\n\n- à venir\n\n## 4.7\n\n- publié\n\n## 4.6\n\n- ancien\n"

GABARIT_7 = ("7. `Migrations appliquées :`, puis une sous-puce par action de migration notée : "
             "l'identifiant de l'action (`M48-1`) ; `appliquée`, `adaptée` ou `écartée`.\n")


def journal(version="4.6", migrations_appliquees=("  - `M51-1` | appliquée | puce ajoutée",),
            comprises=None):
    """Un journal de projet : tampon, gabarit, un bloc de vague avec mesures et migrations."""
    tete = f"# Journal de méthode : essai\n\nModèle vibe-coding {version}\n\n" if version else \
        "# Journal de méthode : essai\n\nSans tampon.\n\n"
    if comprises:
        tete += f"Migrations comprises à la copie : {comprises}.\n\n"
    return (tete + GABARIT_7 + "\n## Vagues\n\n### 2026-12-01 — essai\n\n#### Bloc de vague\n\n"
            "- Constats : aucun\n- Mesures pour le modèle :\n"
            "  - M48-1, refacto au fil des chantiers | mesure | effet | non atteint\n"
            "- Migrations appliquées :\n" + "\n".join(migrations_appliquees) + "\n")


def ligne(avant, apres=None):
    """La ligne attendue du signal de migration."""
    milieu = f" ; {apres}" if apres else ""
    return f"vibe-coding : {avant}{milieu} : voir guide/migration.md du dépôt du modèle."


# --- Dépôts jetables (partagés avec test_maj_main.py) ---------------------------------------

ENV_GIT = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_TERMINAL_PROMPT="0")


def git(dossier, *args):
    cmd = ["git", "-C", str(dossier), "-c", "user.name=essai", "-c", "user.email=essai@exemple",
           "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args]
    r = subprocess.run(cmd, capture_output=True, env=ENV_GIT)
    if r.returncode:
        raise AssertionError(f"git {' '.join(args)} : {r.stderr.decode('utf-8', 'replace')}")
    return r.stdout.decode("utf-8", "replace").strip()


def ecrire(dossier, fichiers):
    for nom, texte in fichiers.items():
        chemin = Path(dossier) / nom
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_bytes(texte.encode("utf-8"))


def commit(dossier, fichiers, message="suite"):
    ecrire(dossier, fichiers)
    git(dossier, "add", "-A")
    git(dossier, "commit", "-qm", message)
    return git(dossier, "rev-parse", "HEAD")


REGLE = "## Git\n- Commit après chaque étape.\n"  # la règle du modèle jetable et de son poste


def batir_modele(racine, guide=GUIDE, changelog=CHANGELOG):
    """Dépôt du modèle jetable : outils/*.py hors tests, le hook, guide et CHANGELOG."""
    d = Path(racine) / "modele"
    (d / "outils").mkdir(parents=True)
    for f in ICI.glob("*.py"):
        if not f.name.startswith(("test_", "tester_")):
            shutil.copy2(f, d / "outils" / f.name)
    (d / "global" / "hooks").mkdir(parents=True)
    shutil.copy2(RACINE / "global" / "hooks" / "maj-main.py", d / "global" / "hooks")
    shutil.copy2(RACINE / "global" / "regles_poste.py", d / "global")
    ecrire(racine, {"modele/global/CLAUDE.md": REGLE, "poste/CLAUDE.md": REGLE})
    git(d, "init", "-q", "-b", "main")
    commit(d, {"guide/migration.md": guide, "CHANGELOG.md": changelog}, "modèle")
    return d


def batir_projet(racine, nom, texte_journal=None, branche="main"):
    """Projet jetable ; rend (dossier, premier commit)."""
    d = Path(racine) / nom
    d.mkdir(parents=True)
    git(d, "init", "-q", "-b", branche)
    fichiers = {"README.md": "essai\n"}
    if texte_journal is not None:
        fichiers["JOURNAL_METHODE.md"] = texte_journal
    return d, commit(d, fichiers, "début")


def empreinte(dossier):
    """Chemin relatif → condensé de chaque fichier, .git compris ; les dossiers aussi."""
    resultat = {}
    for p in sorted(Path(dossier).rglob("*")):
        cle = str(p.relative_to(dossier))
        resultat[cle] = (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns) \
            if p.is_file() else "dossier"
    return resultat


def lancer_signal(modele, *args, **env_en_plus):
    """signal_demarrage.py du dépôt jetable ; rend (code, lignes non vides)."""
    poste = str(Path(modele).parent / "poste")
    env = dict(ENV_GIT, PYTHONIOENCODING="utf-8", CLAUDE_CONFIG_DIR=poste, **env_en_plus)
    r = subprocess.run([sys.executable, "-B", str(Path(modele) / "outils" / "signal_demarrage.py"),
                        *args], capture_output=True, env=env, timeout=60)
    return r.returncode, [l for l in r.stdout.decode("utf-8").splitlines() if l.strip()]


# --- Fonctions pures --------------------------------------------------------------------------


class Versions(unittest.TestCase):
    def test_version_tuple(self):
        self.assertEqual(migrations.version("4.7"), (4, 7))
        self.assertEqual(migrations.version("4.7.1"), (4, 7, 1))
        self.assertIsNone(migrations.version("à paraître"))

    def test_b3_410_apres_49(self):
        ordre = sorted(["4.10", "4.9", "4.7.1"], key=lambda t: migrations.version(t) or ())
        self.assertEqual(ordre, ["4.7.1", "4.9", "4.10"])

    def test_version_modele_saute_a_paraitre(self):
        self.assertEqual(migrations.version_modele(CHANGELOG), "4.7")
        self.assertIsNone(migrations.version_modele("# Historique\n\n## À paraître\n\n- x\n"))

    def test_version_projet_tampon(self):
        self.assertEqual(migrations.version_projet(journal("4.6")), "4.6")
        self.assertEqual(migrations.version_projet("# Modèle vibe-coding 4.10, adopté\n"), "4.10")

    def test_version_projet_absente_ou_trop_bas(self):
        self.assertIsNone(migrations.version_projet(journal(None)))
        loin = "# Journal\n\n\n\n\nModèle vibe-coding 4.6\n"
        self.assertIsNone(migrations.version_projet(loin))


class Actions(unittest.TestCase):
    def test_actions_du_guide(self):
        lues = migrations.actions(GUIDE)
        self.assertEqual([a["id"] for a in lues], ["M48-1", "M51-1"])
        self.assertEqual([a["cible"] for a in lues], [None, None])
        self.assertEqual(lues[0]["faire"].strip(), "Donner un type aux lignes de refacto.")
        self.assertEqual(lues[1]["mesure"].strip(), "aucune")

    def test_b3_cible_de_la_section(self):
        guide = ("## De 4.7 à 4.8\n\n| Action | À faire | Mesure |\n| --- | --- | --- |\n"
                 "| M47-9 | Faire a. | aucune |\n\n## De 4.7 à la version suivante\n\n"
                 "| Action | À faire | Mesure |\n| --- | --- | --- |\n| M50-1 | Faire b. | aucune |\n")
        self.assertEqual([(a["id"], a["cible"]) for a in migrations.actions(guide)],
                         [("M47-9", "4.8"), ("M50-1", None)])

    def test_b6_retiree_et_barre_echappee(self):
        guide = ("## De 4.7 à la version suivante (à paraître)\n\n| Action | À faire | Mesure |\n"
                 "| --- | --- | --- |\n| M60-1 | Remplacer `a \\| b` par c. | aucune |\n"
                 "| `M60-2` | (retirée) Ancienne action. | aucune |\n"
                 "| `M60-3` | Faire d. | `./verifier --mesures` après une vague |\n")
        lues = migrations.actions(guide)
        self.assertEqual([a["id"] for a in lues], ["M60-1", "M60-3"])
        self.assertIn("par c.", lues[0]["faire"])
        self.assertEqual(lues[0]["mesure"].strip(), "aucune")

    def test_b3_dues_selon_la_version(self):
        liste = [{"id": i, "cible": c, "faire": "", "mesure": ""}
                 for i, c in (("A", "4.7"), ("B", "4.8"), ("C", None), ("D", "4.10"))]
        ids = lambda v: [a["id"] for a in migrations.dues(liste, v)]  # noqa: E731
        self.assertEqual(ids("4.7"), ["B", "C", "D"])
        self.assertEqual(ids("4.8"), ["C", "D"])
        self.assertEqual(ids("4.9"), ["C", "D"])
        self.assertEqual(ids("4.10"), ["C"])
        self.assertEqual(ids(None), ["A", "B", "C", "D"])


class Notees(unittest.TestCase):
    JOURNAL = (journal("4.6", ("  - `M51-1` | Appliquee | puce ajoutée",
                               "  - M46-2 | ecartee | pas de backlog", "  - aucun"),
                       comprises="M42-1, M45-1")
               + "\n### 2026-12-05 — seconde\n\n#### Bloc de vague\n\n- Migrations appliquées :\n"
               "\t- M46-1 | ADAPTÉE | ligne reprise\n  - `M47-1` | reportée | plus tard\n"
               "- Constats :\n  - mineur | M99-9 | x | y | z | w\n"
               "- Migrations appliquées : aucune\n")

    def test_b6_statuts_et_tolerances(self):
        self.assertEqual(migrations.notees(self.JOURNAL), {
            "M42-1": "appliquée", "M45-1": "appliquée", "M51-1": "appliquée",
            "M46-2": "écartée", "M46-1": "adaptée", "M47-1": "reportée"})

    def test_gabarit_et_mesures_ne_notent_rien(self):
        self.assertNotIn("M48-1", migrations.notees(self.JOURNAL))
        self.assertEqual(migrations.notees(journal("4.6", ("  - aucun",))), {})


class LigneMigration(unittest.TestCase):
    def test_b1_une_action_non_notee(self):
        self.assertEqual(migrations.ligne_migration(GUIDE, CHANGELOG, journal("4.6")),
                         ligne("projet en 4.6, modèle en 4.7",
                               "1 action de migration non notée (M48-1)"))

    def test_pluriel_dans_l_ordre_du_guide(self):
        self.assertEqual(migrations.ligne_migration(GUIDE, CHANGELOG, journal("4.6", ())),
                         ligne("projet en 4.6, modèle en 4.7",
                               "2 actions de migration non notées (M48-1, M51-1)"))

    def test_b2_tout_note_dont_copie(self):
        texte = journal("4.7", ("  - M48-1 | adaptée | type « refacto »",), comprises="M51-1")
        self.assertIsNone(migrations.ligne_migration(GUIDE, CHANGELOG, texte))

    def test_en_retard_sans_action_non_notee(self):
        texte = journal("4.6", ("  - M48-1 | appliquée | x", "  - M51-1 | écartée | y"))
        self.assertEqual(migrations.ligne_migration(GUIDE, CHANGELOG, texte),
                         ligne("projet en 4.6, modèle en 4.7"))

    def test_b4_version_inconnue_toutes_les_actions(self):
        guide = GUIDE + ("\nActions à noter au journal :\n\n| Action | À faire | Mesure |\n"
                         "| --- | --- | --- |\n| `M47-1` | Faire e. | aucune |\n")
        self.assertEqual(migrations.ligne_migration(guide, CHANGELOG, journal(None, ())),
                         ligne("projet en version inconnue (pas de tampon dans "
                               "JOURNAL_METHODE.md), modèle en 4.7",
                               "3 actions de migration non notées (M48-1, M51-1, M47-1)"))

    def test_b3_section_47_48(self):
        guide = ("## De 4.7 à 4.8\n\n| Action | À faire | Mesure |\n| --- | --- | --- |\n"
                 "| M47-9 | Faire a. | aucune |\n")
        changelog = "# Historique\n\n## 4.8\n"
        self.assertIsNone(migrations.ligne_migration(guide, changelog, journal("4.8", ())))
        self.assertEqual(migrations.ligne_migration(guide, changelog, journal("4.7", ())),
                         ligne("projet en 4.7, modèle en 4.8",
                               "1 action de migration non notée (M47-9)"))

    def test_b3_section_49_410(self):
        guide = ("## De 4.9 à 4.10\n\n| Action | À faire | Mesure |\n| --- | --- | --- |\n"
                 "| M49-1 | Faire a. | aucune |\n")
        changelog = "# Historique\n\n## À paraître\n\n## 4.10\n\n## 4.9\n"
        self.assertIsNone(migrations.ligne_migration(guide, changelog, journal("4.10", ())))
        self.assertEqual(migrations.ligne_migration(guide, changelog, journal("4.9", ())),
                         ligne("projet en 4.9, modèle en 4.10",
                               "1 action de migration non notée (M49-1)"))

    def test_projet_en_avance_tout_note(self):
        texte = journal("4.8", ("  - M48-1 | appliquée | x", "  - M51-1 | appliquée | y"))
        self.assertIsNone(migrations.ligne_migration(GUIDE, CHANGELOG, texte))

    def test_fins_de_ligne_crlf(self):
        crlf = lambda t: t.replace("\n", "\r\n")  # noqa: E731
        self.assertEqual(migrations.ligne_migration(crlf(GUIDE), crlf(CHANGELOG),
                                                    crlf(journal("4.6"))),
                         ligne("projet en 4.6, modèle en 4.7",
                               "1 action de migration non notée (M48-1)"))


# --- Le script, sur des dépôts jetables -------------------------------------------------------


class Jetable(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.racine = Path(self._tmp.name)
        self.modele = batir_modele(self.racine)

    def tearDown(self):
        self._tmp.cleanup()


class SignalProjet(Jetable):
    B1 = ligne("projet en 4.6, modèle en 4.7", "1 action de migration non notée (M48-1)")

    def test_b1_lit_le_journal_du_commit_pas_le_disque(self):
        projet, _ = batir_projet(self.racine, "p", journal("4.6"))
        ecrire(projet, {"JOURNAL_METHODE.md": journal("4.8", ())})
        self.assertEqual(lancer_signal(self.modele, "--projet", str(projet)), (0, [self.B1]))

    def test_branche_master(self):
        projet, _ = batir_projet(self.racine, "p", journal("4.6"), branche="master")
        self.assertEqual(lancer_signal(self.modele, "--projet", str(projet)), (0, [self.B1]))

    def test_branche_head_en_dernier(self):
        projet, _ = batir_projet(self.racine, "p", journal("4.6"), branche="tronc")
        self.assertEqual(lancer_signal(self.modele, "--projet", str(projet)), (0, [self.B1]))

    def test_branche_d_origin_head_d_abord(self):
        projet, premier = batir_projet(self.racine, "p", journal("4.6"))
        commit(projet, {"JOURNAL_METHODE.md": journal("4.8", ())})
        git(projet, "branch", "dev", premier)
        git(projet, "update-ref", "refs/remotes/origin/dev", premier)
        git(projet, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/dev")
        self.assertEqual(lancer_signal(self.modele, "--projet", str(projet)), (0, [self.B1]))

    def test_journal_absent_du_commit(self):
        projet, _ = batir_projet(self.racine, "p")
        ecrire(projet, {"JOURNAL_METHODE.md": journal("4.6")})
        self.assertEqual(lancer_signal(self.modele, "--projet", str(projet)), (0, []))

    def test_projet_a_jour(self):
        projet, _ = batir_projet(self.racine, "p", journal("4.7", ("  - M48-1 | appliquée | x",
                                                                  "  - M51-1 | appliquée | y")))
        self.assertEqual(lancer_signal(self.modele, "--projet", str(projet)), (0, []))

    def test_guide_ou_changelog_illisible(self):
        projet, _ = batir_projet(self.racine, "p", journal("4.6"))
        for nom in ("guide/migration.md", "CHANGELOG.md"):
            with self.subTest(nom=nom):
                chemin = self.modele / nom
                contenu = chemin.read_bytes()
                chemin.unlink()
                code, lignes = lancer_signal(self.modele, "--projet", str(projet))
                chemin.write_bytes(contenu)
                self.assertEqual(code, 0)
                self.assertEqual(len(lignes), 1, lignes)
                self.assertTrue(lignes[0].startswith(
                    "vibe-coding : signal de migration impossible ("), lignes)

    def test_erreur_d_usage(self):
        self.assertEqual(lancer_signal(self.modele, "--inconnu")[0], 2)


class SignalNonLus(Jetable):
    def projets(self, dernier_a=None, avec_b=True, chemin=None, nom="a"):
        """Projet A en retard de 2 commits sur son dernier commit lu ; B au dossier absent."""
        a, premier = batir_projet(self.racine, nom, journal("4.7"))
        commit(a, {"x.md": "1\n"})
        commit(a, {"x.md": "2\n"})
        projets = {"A": {"dossier": str(a), "branche": "main", "dernier_commit": dernier_a or premier,
                         "fichiers": {"journal": ["JOURNAL_METHODE.md"]}}}
        if avec_b:
            projets["B"] = {"dossier": str(self.racine / "absent"), "branche": "main",
                            "dernier_commit": premier, "fichiers": {"journal": ["J.md"]}}
        chemin = chemin or self.racine / "liste.json"
        chemin.write_bytes(json.dumps({"projets": projets}, indent=2).encode("utf-8"))
        return a, premier, chemin

    def attendu_a(self, premier):
        return (f"vibe-coding : projet A, 2 commits non lus depuis {premier[:7]} : "
                "prends en compte projet A.")

    def test_b7_retard_et_projet_illisible(self):
        a, premier, liste = self.projets()
        avant = (empreinte(a), liste.read_bytes())
        code, lignes = lancer_signal(self.modele, "--non-lus", "--liste", str(liste))
        self.assertEqual(code, 0)
        self.assertEqual(len(lignes), 2, lignes)
        self.assertEqual(lignes[0], self.attendu_a(premier))
        self.assertTrue(lignes[1].startswith("vibe-coding : projet B illisible ("), lignes)
        self.assertEqual((empreinte(a), liste.read_bytes()), avant)

    def test_b7_liste_par_defaut_du_depot(self):
        _, premier, _ = self.projets(avec_b=False,
                                     chemin=self.modele / "outils" / "projets-lus.json")
        self.assertEqual(lancer_signal(self.modele, "--non-lus"), (0, [self.attendu_a(premier)]))

    def test_b7_a_jour(self):
        a = self.racine / "a"
        _, _, liste = self.projets(avec_b=False)
        projets = json.loads(liste.read_bytes())
        projets["projets"]["A"]["dernier_commit"] = git(a, "rev-parse", "HEAD")
        liste.write_bytes(json.dumps(projets).encode("utf-8"))
        self.assertEqual(lancer_signal(self.modele, "--non-lus", "--liste", str(liste)), (0, []))

    def test_b7_liste_absente(self):
        self.assertEqual(lancer_signal(self.modele, "--non-lus", "--liste",
                                       str(self.racine / "absente.json")), (0, []))
        self.assertEqual(lancer_signal(self.modele, "--non-lus"), (0, []))

    def test_commit_introuvable_ou_sans_dernier_commit(self):
        for dernier in ("0123456789abcdef0123456789abcdef01234567", ""):
            with self.subTest(dernier=dernier):
                _, premier, liste = self.projets(avec_b=False, nom=f"a{len(dernier)}")
                projets = json.loads(liste.read_bytes())
                projets["projets"]["A"]["dernier_commit"] = dernier
                liste.write_bytes(json.dumps(projets).encode("utf-8"))
                code, lignes = lancer_signal(self.modele, "--non-lus", "--liste", str(liste))
                self.assertEqual(code, 0)
                self.assertEqual(len(lignes), 1, lignes)
                self.assertTrue(lignes[0].startswith("vibe-coding : projet A illisible ("), lignes)


# --- Revue 1 : cassures restées vertes et tolérances ------------------------------------------


class Revue1Fonctions(unittest.TestCase):
    def test_en_retard_410_apres_49_sans_action_due(self):
        changelog = "# Historique\n\n## À paraître\n\n## 4.10\n\n## 4.9\n"
        self.assertEqual(migrations.ligne_migration("## De 4.9 à 4.10\n", changelog,
                                                    journal("4.9", ())),
                         ligne("projet en 4.9, modèle en 4.10"))

    def test_tete_de_puce_tolerante(self):
        for tete in ("- `Migrations appliquées :`", "- **Migrations appliquées** :",
                     "- **Migrations appliquées :**", "- Migrations appliquees :",
                     "* MIGRATIONS APPLIQUÉES :", "- `migrations appliquees` :"):
            with self.subTest(tete=tete):
                texte = f"Modèle vibe-coding 4.6\n\n{tete}\n  - M48-1 | appliquée | x\n"
                self.assertEqual(migrations.notees(texte), {"M48-1": "appliquée"})

    def test_retiree_entre_backticks_ou_sans_accent(self):
        faire = ("`(retirée)` Ancienne.", "(retiree) Ancienne.", "`(Retiree)` Ancienne.",
                 "Faire d.")
        guide = "| Action | À faire | Mesure |\n| --- | --- | --- |\n" + "".join(
            f"| M60-{i} | {f} | aucune |\n" for i, f in enumerate(faire, 1))
        self.assertEqual([a["id"] for a in migrations.actions(guide)], ["M60-4"])

    def test_identifiant_en_tete_du_premier_champ(self):
        cas = {"M48-1 — appliquée": ("M48-1", "appliquée"),
               "M48-1 : appliquee": ("M48-1", "appliquée"),
               "`M48-1` — Ecartee, plus tard": ("M48-1", "écartée"),
               "M48-1 : Reportée à la vague 3": ("M48-1", "reportée à la vague 3"),
               "M48-1 — adaptée | ligne reprise": ("M48-1", "adaptée"),
               "M48-1 | appliquée | x": ("M48-1", "appliquée"),
               "M48-12x appliquée": None, "aucun": None}
        for texte, attendu in cas.items():
            with self.subTest(texte=texte):
                self.assertEqual(migrations.note_de(texte), attendu)
        texte = "- Migrations appliquées :\n  - M48-1 — appliquée\n  - `M51-1` : ecartee\n"
        self.assertEqual(migrations.notees(texte), {"M48-1": "appliquée", "M51-1": "écartée"})


class Revue1Script(Jetable):
    IMPOSSIBLE = "vibe-coding : signal de migration impossible ("

    def test_liste_mal_formee(self):
        for nom, contenu in (("vide", {"projets": []}), ("chaine", {"projets": {"A": "x"}}),
                             ("tableau", [])):
            with self.subTest(nom=nom):
                liste = self.racine / f"{nom}.json"
                liste.write_bytes(json.dumps(contenu).encode("utf-8"))
                code, lignes = lancer_signal(self.modele, "--non-lus", "--liste", str(liste))
                self.assertEqual(code, 0)
                self.assertEqual(len(lignes), 1, lignes)
                self.assertTrue(lignes[0].startswith(
                    "vibe-coding : liste des projets illisible ("), lignes)

    def test_projet_pas_un_depot_ou_objet_illisible(self):
        plat = self.racine / "plat"
        ecrire(plat, {"JOURNAL_METHODE.md": journal("4.6")})
        projet, _ = batir_projet(self.racine, "p", journal("4.6"))
        blob = git(projet, "rev-parse", "main:JOURNAL_METHODE.md")
        objet = projet / ".git" / "objects" / blob[:2] / blob[2:]
        os.chmod(objet, 0o666)
        objet.unlink()
        for dossier in (plat, self.racine / "absent", projet):
            with self.subTest(dossier=dossier.name):
                code, lignes = lancer_signal(self.modele, "--projet", str(dossier),
                                             GIT_CEILING_DIRECTORIES=str(self.racine))
                self.assertEqual(code, 0)
                self.assertEqual(len(lignes), 1, lignes)
                self.assertTrue(lignes[0].startswith(self.IMPOSSIBLE), lignes)

    def test_projet_sans_commit_rien(self):
        projet = self.racine / "neuf"
        ecrire(projet, {"JOURNAL_METHODE.md": journal("4.6")})
        git(projet, "init", "-q", "-b", "main")
        self.assertEqual(lancer_signal(self.modele, "--projet", str(projet)), (0, []))

    def test_bom_ecrit_par_echappement(self):
        source = (ICI / "signal_demarrage.py").read_bytes()
        self.assertFalse("\ufeff".encode("utf-8") in source, "BOM littéral dans le source")
        projet, _ = batir_projet(self.racine, "p", "\ufeff" + journal("4.6"))
        self.assertEqual(lancer_signal(self.modele, "--projet", str(projet)),
                         (0, [SignalProjet.B1]))


if __name__ == "__main__":
    unittest.main()
