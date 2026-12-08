#!/usr/bin/env python3
"""Test de outils/lire_projets.py sur deux dépôts jetables, en quelques secondes.

A : journal, registre, passation et idées changés après le dernier commit lu.
B : chemins interdits par son CLAUDE.md, par son .claude/settings.json, hors du dossier.
Vérifie aussi qu'aucun fichier des deux dépôts, .git compris, ne change, et que la liste locale
ne change que sur --marquer.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "lire_projets.py"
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


def main():
    with tempfile.TemporaryDirectory(prefix="lire-projets-") as tmp:
        essais(Path(tmp).resolve())
    print(f"{echecs} échec(s)")
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
