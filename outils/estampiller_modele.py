"""Pose « Modèle vibe-coding <version> » en tête de chaque fichier suivi de modele/.

    python outils/estampiller_modele.py

La version est le premier titre « ## X.Y » de CHANGELOG.md. À relancer à chaque
nouvelle version : une ligne déjà posée est mise à jour, jamais dupliquée.
Place de la ligne : sous le titre d'un .md (après une ligne vide), en commentaire
« # » dans l'en-tête d'un .md qui commence par « --- » (règle de .claude/rules/ : une ligne avant
l'en-tête le rendrait muet), en commentaire « # » ailleurs, sous le shebang s'il y en a un. Un
.json, qui n'admet aucun commentaire, n'est pas estampillé. Les fichiers d'un projet qui portent
cette ligne sont ceux que la skill verification-prealable compare au modèle.
"""
import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
LIGNE = re.compile(r"^(# )?Modèle vibe-coding \S+$", re.IGNORECASE)


def version():
    texte = (RACINE / "CHANGELOG.md").read_text(encoding="utf-8")
    trouve = re.search(r"^## (\d+(?:\.\d+)*)", texte, re.MULTILINE)
    if not trouve:
        raise SystemExit("REFUS : aucun titre « ## X.Y » dans CHANGELOG.md")
    return trouve.group(1)


def avec_en_tete(lignes):
    """Les lignes d'un .md à en-tête YAML, sans BOM ni tampon ; None s'il n'en a pas."""
    tete = [ligne.lstrip("\ufeff") for ligne in lignes[:5]]
    if any(LIGNE.match(ligne) for ligne in tete):
        tete = [ligne for ligne in tete if not LIGNE.match(ligne)]
        while tete and not tete[0].strip():
            del tete[0]
    sans = tete + lignes[5:]
    return sans if sans and sans[0] == "---" and "---" in sans[1:] else None


def estampiller(lignes, est_md, tampon):
    """Rend les lignes avec le tampon à sa place, posé ou mis à jour."""
    sans = avec_en_tete(lignes) if est_md else None
    if sans:
        return ["---", f"# {tampon}"] + sans[1:]
    for i, ligne in enumerate(lignes[:5]):
        if LIGNE.match(ligne):
            lignes[i] = tampon if est_md else f"# {tampon}"
            return lignes
    if est_md:
        if lignes and lignes[0].startswith("# "):
            return lignes[:1] + ["", tampon] + lignes[1:]
        return [tampon, ""] + lignes
    debut = 1 if lignes and lignes[0].startswith("#!") else 0
    return lignes[:debut] + [f"# {tampon}"] + lignes[debut:]


def main():
    tampon = f"Modèle vibe-coding {version()}"
    suivis = subprocess.run(["git", "-C", str(RACINE), "ls-files", "-z", "modele/"],
                            capture_output=True, check=True).stdout.decode("utf-8")
    changes = 0
    for chemin in (c for c in suivis.split("\0") if c and not c.endswith(".json")):
        fichier = RACINE / chemin
        texte = fichier.read_text(encoding="utf-8")
        avant = texte.split("\n")
        apres = estampiller(list(avant), chemin.endswith(".md"), tampon)
        if apres != avant:
            fichier.write_text("\n".join(apres), encoding="utf-8", newline="\n")
            print(f"estampillé : {chemin}")
            changes += 1
    print(f"{tampon} : {changes} fichier(s) modifié(s)")
    print(f"Après la fusion dans la principale : git tag v{version()} <commit de fusion>, puis l'envoyer")
    return 0


if __name__ == "__main__":
    sys.exit(main())
