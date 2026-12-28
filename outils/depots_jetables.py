"""Dépôts jetables des tests de la lecture et de l'inscription d'un projet (registre/0080, 0057).

Les commits se fabriquent par l'index et les objets git, sans fichier de travail : les liens,
les sous-modules et la casse des noms sont les mêmes sous Windows et sous Linux.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

OUTILS = Path(__file__).resolve().parent


class Lien:
    """Une entrée « lien symbolique » de l'arbre, vers `cible`."""

    def __init__(self, cible):
        self.cible = cible


class SousModule:
    """Une entrée « sous-module » de l'arbre, vers un commit quelconque."""


def git(dossier, *args, entree=None, date=None):
    env = dict(os.environ)
    if date:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
    cmd = ["git", "-C", str(dossier), "-c", "user.name=essai", "-c", "user.email=essai",
           "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args]
    r = subprocess.run(cmd, check=True, capture_output=True, input=entree, env=env)
    return r.stdout.decode("utf-8", "replace").strip()


def nouveau(racine, nom, branche="main"):
    dossier = Path(racine) / nom
    dossier.mkdir(parents=True)
    git(dossier, "init", "-q")
    git(dossier, "symbolic-ref", "HEAD", f"refs/heads/{branche}")
    return dossier


def objet(dossier, contenu):
    octets = contenu if isinstance(contenu, bytes) else contenu.encode("utf-8")
    return git(dossier, "hash-object", "-w", "--stdin", "--no-filters", entree=octets)


def commit(dossier, fichiers, parents=(), branche="main", date=None):
    """Commit de l'arbre du premier parent, modifié par `fichiers` (chemin → texte, octets, Lien,
    SousModule, ou None pour retirer) ; la branche pointe dessus."""
    git(dossier, "read-tree", parents[0] if parents else "--empty")
    lignes = []
    for chemin, contenu in fichiers.items():
        if contenu is None:
            lignes.append(f"0 {'0' * 40}\t{chemin}")
        elif isinstance(contenu, SousModule):
            lignes.append(f"160000 {'1' * 40}\t{chemin}")
        elif isinstance(contenu, Lien):
            lignes.append(f"120000 {objet(dossier, contenu.cible)}\t{chemin}")
        else:
            lignes.append(f"100644 {objet(dossier, contenu)}\t{chemin}")
    if lignes:
        git(dossier, "update-index", "--add", "-z", "--index-info",
            entree="".join(l + "\0" for l in lignes).encode("utf-8"))
    arbre = git(dossier, "write-tree")
    args = [a for p in parents for a in ("-p", p)]
    rev = git(dossier, "commit-tree", arbre, *args, "-m", "essai", date=date)
    git(dossier, "update-ref", f"refs/heads/{branche}", rev)
    return rev


def lancer(script, *args, maison=None, cwd=None):
    """(code, sortie et erreurs) d'un script, lancé avec un dossier personnel jetable."""
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    if maison:
        env["HOME"] = env["USERPROFILE"] = str(maison)
    r = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env=env, cwd=cwd)
    return r.returncode, r.stdout + r.stderr


def ecrire_liste(chemin, projets):
    chemin.write_text(json.dumps({"projets": projets}, indent=2), encoding="utf-8")
    return chemin


def lire_json(chemin):
    return json.loads(chemin.read_text(encoding="utf-8"))


def empreinte(dossier):
    """Chemin relatif → (date, condensé) de chaque fichier, .git compris."""
    return {str(p.relative_to(dossier)): (p.stat().st_mtime_ns,
                                         hashlib.sha256(p.read_bytes()).hexdigest())
            for p in sorted(Path(dossier).rglob("*")) if p.is_file()}
