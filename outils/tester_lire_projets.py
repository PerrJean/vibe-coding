#!/usr/bin/env python3
"""Test de outils/lire_projets.py sur des dépôts jetables, en quelques secondes.

A : journal, registre, passation et idées changés après le dernier commit lu.
B : chemins interdits par son CLAUDE.md, par son .claude/settings.json, hors du dossier.
Vérifie aussi qu'aucun fichier des deux dépôts, .git compris, ne change, et que la liste locale
ne change que sur --marquer.
M, N : mesures pour le modèle comptées dans le bloc de vague. J : --jusqua REV.
K : interdits de la tête et du commit lu sous --jusqua ; dernier commit lu hors branche.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "lire_projets.py"
sys.path.insert(0, str(SCRIPT.parent))
from lecture_projet import Erreur, Refus, controler, interdits, sources_interdits  # noqa: E402
echecs = 0


def verifier(condition, message):
    global echecs
    print(f"  {'OK   ' if condition else 'ÉCHEC'}  {message}")
    echecs += 0 if condition else 1


def git(dossier, *args):
    cmd = ["git", "-C", str(dossier), "-c", "user.name=essai", "-c", "user.email=essai",
           "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args]
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


def ecrire(dossier, fichiers, message):
    for nom, texte in fichiers.items():
        chemin = dossier / nom
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(texte, encoding="utf-8")
    git(dossier, "add", "-A")
    git(dossier, "commit", "-qm", message)
    return git(dossier, "rev-parse", "HEAD")


def fiche(statut, estime, reel=""):
    return (f"# 0001 — Essai\n\n| nature | etape | statut | cout_estime | cout_reel | modele |\n"
            f"|---|---|---|---|---|---|\n| `chantier` | `code` | `{statut}` | {estime} | {reel} | |\n")


def projet_a(racine):
    d = racine / "a"
    d.mkdir()
    git(d, "init", "-q", "-b", "main")
    debut = ecrire(d, {
        "CLAUDE.md": "# Règles\n\n- Tests dans tests/.\n",
        "JOURNAL_METHODE.md": "# Journal\n\n## Vagues\n\n### Vague 1\nancienne ligne\n",
        "registre/0001-essai.md": fiche("ouvert", 100),
        "PASSATION.md": "# Passation\n\n## Session 1\n- À savoir : ancien piège\n",
        "IDEES.md": "# Idées\n\n- ancienne idée\n"}, "début")
    ecrire(d, {"registre/0001-essai.md": fiche("clos 2026-12-08", 100, 150),
               "registre/0002-autre.md": fiche("ouvert", 60).replace("0001", "0002")}, "clôture")
    ecrire(d, {
        "JOURNAL_METHODE.md": "# Journal\n\n## Vagues\n\n### Vague 1\nancienne ligne\n\n"
        "### Vague 2\nnouveau récit\n\n#### Bloc de vague\n- Constats :\n"
        "  - majeur | verrou | main bloquée | cause | correctif | attente\n"
        "  - mineur | boucle | trois envois | cause | correctif | attente\n"
        "- Fiches closes : 0001 estimé 100, réel 150 (×1,50)\n",
        "PASSATION.md": "# Passation\n\n## Session 1\n- À savoir : ancien piège\n\n"
        "## Session 2\n- Fait : rien\n- À savoir : nouveau piège\n  sur deux lignes\n",
        "IDEES.md": "# Idées\n\n- ancienne idée\n- nouvelle idée\n"}, "vague 2")
    return d, debut


def projet_b(racine):
    d = racine / "b"
    d.mkdir()
    git(d, "init", "-q", "-b", "main")
    (racine / "voisin.md").write_text("hors du projet\n", encoding="utf-8")
    debut = ecrire(d, {"JOURNAL_METHODE.md": "# Journal\n"}, "début")
    ecrire(d, {
        "CLAUDE.md": "# Règles\n\n## Données réelles : jamais lues\n\n`prive/` et `secret.md`.\n\n"
        "## Git\n\nNe lis jamais `archives/vieux.md`. Tests dans `tests/`.\n",
        ".claude/settings.json": json.dumps({"permissions": {"deny": ["Read(./coffre/**)"]}}),
        "prive/notes.md": "contenu privé\n", "coffre/a.md": "contenu du coffre\n",
        "secret.md": "contenu secret\n", "archives/vieux.md": "contenu archivé\n",
        "tests/t.md": "un test\n", "JOURNAL_METHODE.md": "# Journal\n\nligne permise\n"}, "suite")
    return d, debut


def empreinte(dossier):
    """Chemin relatif → (taille, date, condensé) de chaque fichier, .git compris."""
    return {str(p.relative_to(dossier)): (p.stat().st_size, p.stat().st_mtime_ns,
                                         hashlib.sha256(p.read_bytes()).hexdigest())
            for p in sorted(dossier.rglob("*")) if p.is_file()}


def lancer(liste, *args):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(SCRIPT), "--liste", str(liste), *args],
                       capture_output=True, text=True, encoding="utf-8", env=env)
    return r.returncode, r.stdout + r.stderr


def essais(racine):
    a, debut_a = projet_a(racine)
    b, debut_b = projet_b(racine)
    fichiers_b = ["JOURNAL_METHODE.md", "prive/notes.md", "secret.md", "coffre/a.md",
                  "archives/vieux.md", "../voisin.md", str(racine / "voisin.md")]
    liste = racine / "projets-lus.json"
    liste.write_text(json.dumps({"projets": {
        "A": {"dossier": str(a), "branche": "main", "dernier_commit": debut_a, "fichiers": {
            "journal": ["JOURNAL_METHODE.md"], "registre": ["registre/"],
            "passation": ["PASSATION.md"], "idees": ["IDEES.md"]}},
        "B": {"dossier": str(b), "dernier_commit": debut_b, "fichiers": {"journal": fichiers_b}},
    }}, indent=2), encoding="utf-8")
    avant = (empreinte(a), empreinte(b), liste.read_bytes())

    code, sortie = lancer(liste, "--projet", "A")
    print("Projet A : ce qui a changé depuis le dernier commit lu")
    verifier(code == 0, f"sortie 0 (reçu {code})")
    verifier("2 commits" in sortie, "git log : 2 commits")
    verifier("nouveau récit" in sortie and "ancienne ligne" not in sortie,
             "journal : les lignes ajoutées seules")
    verifier("statut `ouvert` → `clos 2026-12-08`, estimé 100, réel — → 150 (×1,50)" in sortie,
             "registre : clôture, coûts et écart")
    verifier("0002 — Essai : nouvelle, statut `ouvert`" in sortie, "registre : fiche nouvelle")
    verifier("nouveau piège\n  sur deux lignes" in sortie and "ancien piège" not in sortie,
             "passation : le seul « À savoir » nouveau, entier")
    verifier("nouvelle idée" in sortie and "ancienne idée" not in sortie, "idées : l'ajout seul")
    verifier("Blocs de vague ajoutés : 1 ; constats : majeur 1, mineur 1" in sortie,
             "bloc de vague : constats comptés par niveau")

    code, sortie = lancer(liste, "--projet", "B")
    print("Projet B : chemins refusés")
    verifier(code == 2, f"sortie 2 (reçu {code})")
    verifier("ligne permise" in sortie, "le fichier permis est lu")
    for nom, raison in (("prive/notes.md", "CLAUDE.md"), ("secret.md", "CLAUDE.md"),
                        ("archives/vieux.md", "CLAUDE.md"), ("coffre/a.md", "settings.json"),
                        ("../voisin.md", "« .. »"), (str(racine / "voisin.md"), "absolu")):
        ligne = next((l for l in sortie.split("\n") if l.startswith(f"- {nom} :")), "")
        verifier(raison in ligne, f"{nom.replace(str(racine), '<tmp>')} refusé ({raison})")
    verifier("contenu" not in sortie and "hors du projet" not in sortie,
             "aucun contenu refusé dans la sortie")

    print("Lecture seule et liste locale")
    verifier(empreinte(a) == avant[0] and empreinte(b) == avant[1],
             "aucun fichier des deux dépôts n'a changé, .git compris")
    verifier(liste.read_bytes() == avant[2], "liste inchangée sans --marquer")
    code, _ = lancer(liste, "--projet", "B", "--marquer")
    verifier(code == 1 and liste.read_bytes() == avant[2], "refus : rien n'est marqué")
    code, _ = lancer(liste, "--projet", "A", "--marquer")
    fin = git(a, "rev-parse", "HEAD")
    lu = json.loads(liste.read_text(encoding="utf-8"))["projets"]["A"]["dernier_commit"]
    verifier(code == 0 and lu == fin, "--marquer écrit le commit lu dans la liste")
    code, sortie = lancer(liste, "--projet", "A")
    verifier("0 commits" in sortie, "relecture après --marquer : rien de nouveau")
    verifier(empreinte(a) == avant[0], "dépôt A toujours intact après --marquer")


def bloc(constats, mesures):
    return ("\n#### Bloc de vague\n" + constats + "- Fiches closes : aucun\n"
            "- Vérification : rapide 12 s\n- Allers-retours avec l'auteur : aucun\n"
            "- Signaux atteints : aucun\n" + mesures)


def essais_mesures(racine):
    """M : un bloc avec une mesure ; N : un bloc dont les mesures sont « aucun »."""
    d = racine / "m"
    d.mkdir()
    git(d, "init", "-q", "-b", "main")
    debut = ecrire(d, {"JOURNAL_METHODE.md": "# Journal\n"}, "début")
    journal = "# Journal\n" + bloc(
        "- Constats :\n  - mineur | envoi | fait 3 envois (git log) | cause | correctif, modèle"
        " | rien\n",
        "- Mesures pour le modèle :\n  - 4.8, idées croisées | 1 idée intégrée sur 6 (registre)"
        " | moins d'idées faites sans marque | atteint\n    - détail de la mesure, pas une mesure\n"
        "  - Aucun.\n\t- 4.8, seconde mesure | m | e | non\n\t\t- détail\n\t- 4.8, troisième | m | e | non\n  - Aucune.\n")
    v1 = ecrire(d, {"JOURNAL_METHODE.md": journal}, "vague 1")
    git(d, "branch", "mesure", v1)
    ecrire(d, {"JOURNAL_METHODE.md": journal + bloc(
        "- Constats : aucun\n", "- Mesures pour le modèle : aucun\n")}, "vague 2")
    liste = racine / "mesures.json"
    fichiers = {"journal": ["JOURNAL_METHODE.md"]}
    liste.write_text(json.dumps({"projets": {
        "M": {"dossier": str(d), "branche": "mesure", "dernier_commit": debut,
              "fichiers": fichiers},
        "N": {"dossier": str(d), "branche": "main", "dernier_commit": v1, "fichiers": fichiers},
    }}, indent=2), encoding="utf-8")

    print("Mesures pour le modèle")
    code, sortie = lancer(liste, "--projet", "M")
    verifier(code == 0, f"M : sortie 0 (reçu {code})")
    verifier("Blocs de vague ajoutés : 1 ; constats : mineur 1 ; mesures pour le modèle : 3"
             in sortie, "M : une mesure comptée, pas comme constat")
    code, sortie = lancer(liste, "--projet", "N")
    verifier(code == 0, f"N : sortie 0 (reçu {code})")
    verifier("Blocs de vague ajoutés : 1 ; constats : aucun ; mesures pour le modèle : 0"
             in sortie, "N : « Mesures pour le modèle : aucun » compte 0 mesure")


def essais_jusqua(racine):
    """J : C1 puis C2 sur main, et un commit d'une autre branche, non ancêtre de main."""
    d = racine / "j"
    d.mkdir()
    git(d, "init", "-q", "-b", "main")
    debut = ecrire(d, {"JOURNAL_METHODE.md": "# Journal\n"}, "début")
    c1 = ecrire(d, {"JOURNAL_METHODE.md": "# Journal\nligne de C1\n"}, "C1")
    c2 = ecrire(d, {"JOURNAL_METHODE.md": "# Journal\nligne de C1\nligne de C2\n"}, "C2")
    autre = git(d, "commit-tree", f"{debut}^{{tree}}", "-p", debut, "-m", "autre branche")
    git(d, "branch", "autre", autre)
    liste = racine / "jusqua.json"
    liste.write_text(json.dumps({"projets": {
        "J": {"dossier": str(d), "branche": "main", "dernier_commit": debut,
              "fichiers": {"journal": ["JOURNAL_METHODE.md"]}},
    }}, indent=2), encoding="utf-8")
    avant = (empreinte(d), liste.read_bytes())

    print("--jusqua")
    code, sortie = lancer(liste, "--projet", "J", "--jusqua", autre, "--marquer")
    verifier(code == 1, f"commit non ancêtre de la branche lue : sortie 1 (reçu {code})")
    verifier(liste.read_bytes() == avant[1], "commit non ancêtre : liste inchangée")
    code, sortie = lancer(liste, "--projet", "J", "--jusqua", c1, "--marquer")
    verifier(code == 0, f"--jusqua C1 --marquer : sortie 0 (reçu {code})")
    verifier(f"# Projet J : {debut[:7]}..{c1[:7]}" in sortie, "en-tête : le commit demandé")
    verifier("ligne de C1" in sortie and "ligne de C2" not in sortie,
             "lecture arrêtée à C1 : la ligne de C2 est absente")
    lu = json.loads(liste.read_text(encoding="utf-8"))["projets"]["J"]["dernier_commit"]
    verifier(lu == c1, "--marquer écrit C1, sha complet, comme dernier commit lu")
    code, sortie = lancer(liste, "--projet", "J")
    verifier(code == 0 and "ligne de C2" in sortie and "ligne de C1" not in sortie,
             "relecture sans option : la ligne de C2 seule")
    verifier(f"..{c2[:7]}" in sortie, "relecture sans option : jusqu'à la tête de la branche")
    code, _ = lancer(liste, "--projet", "J", "--jusqua", debut, "--marquer")
    verifier(code == 1, f"--jusqua avant le dernier commit lu : sortie 1 (reçu {code})")
    lu = json.loads(liste.read_text(encoding="utf-8"))["projets"]["J"]["dernier_commit"]
    verifier(lu == c1, "--jusqua avant le dernier commit lu : rien n'est marqué")
    code, _ = lancer(liste, "--jusqua", c1)
    verifier(code == 1, f"--jusqua sans --projet : sortie 1 (reçu {code})")
    verifier(empreinte(d) == avant[0], "dépôt J intact, .git compris")


def essais_interdits_regles(racine):
    """R : interdits écrits dans .claude/rules/ (registre/0073, C5) ; lien symbolique refusé."""
    d = racine / "r"
    d.mkdir()
    git(d, "init", "-q", "-b", "main")
    debut = ecrire(d, {"JOURNAL_METHODE.md": "# Journal\n"}, "début")
    lus = ["prive/a.md", "sous.md", "accent.md", "ouvert/b.md", "retire.md"]
    ecrire(d, {".claude/rules/a.md": "# Jamais lus\n\n`prive/`\n",
               ".claude/rules/b.md": "Le dossier `ouvert/` se lit.\n",
               ".claude/rules/sous/dossier.md": "- Ne lis jamais `sous.md`.\n",
               ".claude/rules/données.md": "- Ne lis jamais `accent.md`.\n",
               ".claude/rules/note.txt": "- Ne lis jamais `ouvert/b.md`.\n",
               **{nom: f"contenu de {nom}\n" for nom in lus}}, "règles")
    # Sur le disque seulement, jamais committé : ne compte pas.
    (d / ".claude/rules/disque.md").write_text("- Ne lis jamais `retire.md`.\n", encoding="utf-8")
    liste = racine / "regles.json"
    liste.write_text(json.dumps({"projets": {"R": {
        "dossier": str(d), "branche": "main", "dernier_commit": debut,
        "fichiers": {"journal": ["JOURNAL_METHODE.md", *lus]}}}}, indent=2), encoding="utf-8")
    print("Interdits écrits dans .claude/rules/")
    code, sortie = lancer(liste, "--projet", "R")
    verifier(code == 2, f"sortie 2 (reçu {code})")
    for nom in lus[:3]:
        ligne = next((l for l in sortie.split("\n") if l.startswith(f"- {nom} :")), "")
        verifier(".claude/rules/" in ligne and f"contenu de {nom}" not in sortie, f"{nom} refusé")
    for nom in lus[3:]:
        verifier(f"contenu de {nom}" in sortie, f"{nom} lu")

    # Lien symbolique posé dans l'index, sans droit particulier sous Windows.
    cible = racine / "cible.txt"
    cible.write_text("../../ailleurs.md", encoding="utf-8")
    objet = git(d, "hash-object", "-w", str(cible))
    git(d, "update-index", "--add", "--cacheinfo", f"120000,{objet},.claude/rules/lien.md")
    git(d, "commit", "-qm", "lien")
    code, sortie = lancer(liste, "--projet", "R")
    verifier(code != 0 and "lien.md" in sortie and "contenu de" not in sortie,
             "règle en lien symbolique : rien n'est lu, le lien est nommé")


def essais_interdits_limites(racine):
    """R2 : révision demandée, cumul avec CLAUDE.md, .MD, BOM, échecs de git, liens et sous-modules."""
    d = racine / "r2"
    d.mkdir()
    git(d, "init", "-q", "-b", "main")
    c1 = ecrire(d, {"CLAUDE.md": "# Règles\n\n- Ne lis jamais `du-claude.md`.\n",
                    ".claude/rules/MAJ.MD": "- Ne lis jamais `majuscule.md`.\n"}, "C1")
    c2 = ecrire(d, {".claude/rules/tard.md": "- Ne lis jamais `tard.md`.\n"}, "C2")
    print("Interdits des règles : cas limites")

    def interdit(nom, rev):
        try:
            controler(d, nom, interdits(d, rev))
        except Refus:
            return True
        return False

    def en_erreur(rev):
        try:
            interdits(d, rev)
        except Erreur:
            return True
        return False

    verifier(interdit("du-claude.md", c2), "interdit du CLAUDE.md gardé à côté des règles")
    verifier(interdit("majuscule.md", c2), "règle en .MD lue")
    verifier(interdit("tard.md", c2) and not interdit("tard.md", c1),
             "règles lues à la révision demandée, pas à la tête")
    verifier(en_erreur("0" * 40), "révision introuvable : Erreur")
    try:
        sources_interdits(d, "0" * 40)
        leve = False
    except Erreur:
        leve = True
    verifier(leve, "listage des règles en échec : Erreur, pas une liste vide")

    def avec_entree(mode, objet, chemin, message):
        git(d, "reset", "-q", "--hard", c2)
        git(d, "update-index", "--add", "--cacheinfo", f"{mode},{objet},{chemin}")
        git(d, "commit", "-qm", message)
        return git(d, "rev-parse", "HEAD")

    rev = avec_entree("160000", c1, ".claude/rules/module.md", "sous-module")
    verifier(en_erreur(rev), "sous-module nommé en .md : Erreur")
    cible = racine / "cible-dossier.txt"
    cible.write_text("../../ailleurs", encoding="utf-8")
    lien = git(d, "hash-object", "-w", str(cible))
    rev = avec_entree("120000", lien, ".claude/rules/partage", "dossier lié")
    verifier(en_erreur(rev), "sous-dossier de règles en lien symbolique : Erreur")

    for chemin in ("CLAUDE.md", ".claude/CLAUDE.md", ".claude/settings.json"):
        rev = avec_entree("120000", lien, chemin, "source liée")
        verifier(en_erreur(rev), f"{chemin} en lien symbolique : Erreur")
    phrase, ascii_seul = "- Ne lis jamais `données/`.\n", "- Ne lis jamais `prive/`.\n"
    for texte, codage in ((phrase, "cp1252"), (phrase, "utf-16"), (ascii_seul, "utf-16-le")):
        cible.write_bytes(texte.encode(codage))
        objet = git(d, "hash-object", "-w", "--no-filters", str(cible))
        for chemin in (".claude/rules/ansi.md", "CLAUDE.md"):
            rev = avec_entree("100644", objet, chemin, codage)
            verifier(en_erreur(rev), f"{chemin} en {codage} : Erreur")
    refus = json.dumps({"permissions": {"deny": ["Read(./données/**)"]}}, ensure_ascii=False)
    cible.write_bytes(refus.encode("cp1252"))
    objet = git(d, "hash-object", "-w", "--no-filters", str(cible))
    verifier(en_erreur(avec_entree("100644", objet, ".claude/settings.json", "ansi")),
             ".claude/settings.json en cp1252 : Erreur")
    cible.write_text('{"permissions": {"deny": [', encoding="utf-8")
    objet = git(d, "hash-object", "-w", str(cible))
    verifier(en_erreur(avec_entree("100644", objet, ".claude/settings.json", "mal formé")),
             ".claude/settings.json mal formé : Erreur")
    cible.write_bytes(phrase.encode("utf-8"))
    objet = git(d, "hash-object", "-w", "--no-filters", str(cible))
    for mode, chemin in (("100755", ".claude/rules/x.md"), ("100644", ".claude/Rules/casse.md"),
                         ("100644", ".claude/CLAUDE.md")):
        rev = avec_entree(mode, objet, chemin, "règle")
        verifier(interdit("données/a.md", rev), f"{chemin} ({mode}) lue")
    cible.write_text(json.dumps({"permissions": {"deny": ["Read(./coffre/**)"]}}), encoding="utf-8")
    rev = avec_entree("100644", git(d, "hash-object", "-w", str(cible)), ".claude/Settings.json", "casse")
    verifier(interdit("coffre/a.md", rev), ".claude/Settings.json : ses refus sont lus")
    for chemin in (".claude/skills", ".claude/rapports"):
        rev = avec_entree("120000", lien, chemin, "lien hors des règles")
        verifier(not en_erreur(rev), f"{chemin} en lien, hors des règles : lu sans erreur")
    for chemin in (".claude/rules", ".claude"):
        git(d, "reset", "-q", "--hard", c2)
        git(d, "rm", "-rq", "--cached", chemin)
        git(d, "update-index", "--add", "--cacheinfo", f"120000,{lien},{chemin}")
        git(d, "commit", "-qm", "règles liées")
        verifier(en_erreur(git(d, "rev-parse", "HEAD")), f"{chemin} en lien symbolique : Erreur")
    git(d, "clean", "-qfdx")

    git(d, "reset", "-q", "--hard", c2)
    rev = ecrire(d, {".claude/rules/bom.md": "\ufeff# Jamais lus\n\n`sous-bom/`\n"}, "BOM")
    verifier(interdit("sous-bom/a.md", rev), "règle avec BOM : sa section interdite est lue")
    maitre = ecrire(d, {"CLAUDE.md": "\ufeff# Jamais lus\n\n`socle-bom/`\n"}, "BOM du CLAUDE.md")
    verifier(interdit("socle-bom/a.md", maitre), "CLAUDE.md avec BOM : sa section interdite est lue")

    objet = git(d, "rev-parse", f"{rev}:.claude/rules/tard.md")
    perdu = d / ".git" / "objects" / objet[:2] / objet[2:]
    perdu.chmod(0o666)
    perdu.unlink()
    verifier(en_erreur(rev), "contenu d'une règle illisible : Erreur, pas un fichier vide")


def essais_interdits_tete(racine):
    """K : notes.md lisible en C1, interdit par le CLAUDE.md de C2 ; lecture --jusqua C1."""
    d = racine / "k"
    d.mkdir()
    git(d, "init", "-q", "-b", "main")
    debut = ecrire(d, {"JOURNAL_METHODE.md": "# Journal\n"}, "début")
    ecrire(d, {"CLAUDE.md": "# Règles\n\n- Ne lis jamais `vieux.md`.\n",
                    "vieux.md": "secret C0\n"}, "C0")
    c1 = ecrire(d, {"notes.md": "secret C1\n", "vieux.md": "secret C1 bis\n"}, "C1")
    ecrire(d, {"CLAUDE.md": "# Règles\n\n- Ne lis jamais `notes.md`.\n"}, "C2")
    hors = git(d, "commit-tree", f"{debut}^{{tree}}", "-p", debut, "-m", "réécrit")
    liste = racine / "interdits.json"
    liste.write_text(json.dumps({"projets": {
        "K": {"dossier": str(d), "branche": "main", "dernier_commit": debut,
              "fichiers": {"journal": ["JOURNAL_METHODE.md", "notes.md", "vieux.md"]}},
    }}, indent=2), encoding="utf-8")
    print("--jusqua et interdits de la tête")
    code, sortie = lancer(liste, "--projet", "K", "--jusqua", c1)
    verifier(code == 2, f"interdit ajouté après le commit lu : sortie 2 (reçu {code})")
    verifier("secret C1" not in sortie, "interdit de la tête appliqué à la lecture --jusqua")
    verifier("secret C1 bis" not in sortie,
             "interdit du commit lu, retiré à la tête, appliqué aussi")
    donnees = json.loads(liste.read_text(encoding="utf-8"))
    donnees["projets"]["K"]["dernier_commit"] = hors
    donnees["projets"]["K"]["fichiers"] = {"journal": ["JOURNAL_METHODE.md"]}
    liste.write_text(json.dumps(donnees, indent=2), encoding="utf-8")
    code, sortie = lancer(liste, "--projet", "K", "--jusqua", c1, "--marquer")
    lu = json.loads(liste.read_text(encoding="utf-8"))["projets"]["K"]["dernier_commit"]
    verifier(code == 0 and "base commune" in sortie and lu == c1,
             f"dernier commit lu hors branche : base commune, --jusqua marqué (reçu {code})")


def main():
    with tempfile.TemporaryDirectory(prefix="lire-projets-") as tmp:
        essais(Path(tmp).resolve())
        essais_mesures(Path(tmp).resolve())
        essais_jusqua(Path(tmp).resolve())
        essais_interdits_tete(Path(tmp).resolve())
        essais_interdits_regles(Path(tmp).resolve())
        essais_interdits_limites(Path(tmp).resolve())
    print(f"{echecs} échec(s)")
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
