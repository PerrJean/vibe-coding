"""Lecture git en lecture seule d'un projet, et ses interdits ; sert à outils/lire_projets.py.

Lecture seule stricte : tout se lit dans les objets git du projet (git show à une révision) ;
aucune commande qui écrit : ni status, ni fetch, ni checkout ; GIT_OPTIONAL_LOCKS=0.

Interdits du projet : CLAUDE.md (racine ou .claude/), les règles .claude/rules/**/*.md et .claude/settings.json, lus à la
révision donnée ; l'un d'eux en lien ou pas en UTF-8 arrête la lecture. Limite, non
lus : fichiers importés par « @ », AGENTS.md, CLAUDE.md et .claude/ d'un sous-dossier. Refus d'un
chemin absolu, d'un « .. », d'un chemin hors du dossier, d'un chemin qu'une règle « Read(...) »
refuse dans .claude/settings.json, d'un chemin cité dans une phrase d'interdiction du CLAUDE.md
ou d'une règle (prudent : refuse plus que nécessaire).
"""
import fnmatch
import json
import os
import re
import subprocess
from pathlib import Path

MARQUES = ("jamais", "interdi", "ne lis", "n'ouvre", "ne cherche", "ne liste", "ne pas lire")
SOURCES = ("claude.md", ".claude", ".claude/claude.md", ".claude/settings.json")  # et .claude/rules/


class Refus(Exception):
    pass


class Erreur(Exception):
    pass


def git_octets(dossier, *args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")
    cmd = ["git", "-C", str(dossier), "-c", "core.fsmonitor=false", "-c", "core.quotepath=off",
           *args]
    r = subprocess.run(cmd, capture_output=True, env=env)
    if r.returncode != 0:
        raise Erreur(f"git {' '.join(args)} : {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout


def git(dossier, *args):
    return git_octets(dossier, *args).decode("utf-8", "replace").replace("\r\n", "\n")


def montrer(dossier, rev, chemin):
    """Contenu d'un fichier à une révision, ou None s'il n'y existe pas."""
    try:
        return git(dossier, "show", "--no-textconv", f"{rev}:{chemin}")
    except Erreur:
        return None


def texte_strict(dossier, rev, chemin):
    """Contenu d'une source d'interdits, sans BOM ; Erreur s'il n'est pas en UTF-8 (ANSI, UTF-16)."""
    octets = git_octets(dossier, "show", "--no-textconv", f"{rev}:{chemin}")
    try:
        if b"\0" in octets:
            raise ValueError
        return octets.decode("utf-8-sig").replace("\r\n", "\n")
    except ValueError:
        raise Erreur(f"{chemin} : pas en UTF-8 ; interdits du projet inconnus")


# --- Interdits du projet -------------------------------------------------------------------


def normaliser(p):
    p = p.replace("\\", "/")
    return p.lower() if os.name == "nt" else p


def absolu(jeton, dossier):
    """Jeton de chemin vers un chemin absolu normalisé, ou None s'il n'en est pas un."""
    j = jeton.strip().replace("\\", "/")
    if j.startswith("~"):
        j = str(Path.home()) + j[1:]
    elif re.match(r"^//[a-zA-Z]/", j):
        j = j[2] + ":" + j[3:]
    elif not (re.match(r"^[a-zA-Z]:/", j) or j.startswith("/")):
        j = str(dossier) + "/" + (j[2:] if j.startswith("./") else j)
    return normaliser(j).rstrip("/")


def ressemble_a_un_chemin(jeton, section_interdite):
    if "://" in jeton or jeton.startswith("-") or not jeton.strip():
        return False
    if "/" in jeton or "\\" in jeton or re.search(r"\.[A-Za-z0-9]{1,5}$", jeton):
        return True
    return section_interdite and re.fullmatch(r"[\w.-]+", jeton) is not None


def sources_interdits(dossier, rev):
    """(textes du CLAUDE.md et des règles, settings.json ou None) à la révision. Erreur pour un lien,
    un sous-module ou un texte illisible, plutôt qu'un interdit perdu en silence."""
    textes, settings = [], None
    for entree in git(dossier, "ls-tree", "-r", "-z", rev).split("\0"):
        infos, _, chemin = entree.partition("\t")
        bas = chemin.lower()  # sous Windows et macOS, « .claude/Rules » est le même dossier
        if not (bas + "/").startswith(".claude/rules/") and bas not in SOURCES:
            continue
        if not infos.startswith("100"):
            raise Erreur(f"{chemin} : lien, pas un fichier ; interdits du projet inconnus")
        if bas.endswith(".md"):
            textes.append(texte_strict(dossier, rev, chemin))
        elif bas == ".claude/settings.json":
            settings = texte_strict(dossier, rev, chemin)
    return textes, settings


def jetons_interdits(claude_md):
    """Chemins cités dans une section ou une phrase d'interdiction du CLAUDE.md ou d'une règle."""
    jetons, interdite = set(), False
    for bloc in re.split(r"\n(?=#)", claude_md):
        lignes = bloc.split("\n")
        if lignes[0].startswith("#"):
            interdite = any(m in lignes[0].lower() for m in MARQUES)
        texte = "\n".join(lignes)
        if interdite:
            jetons |= {j for j in re.findall(r"`([^`\n]+)`", texte)
                       if ressemble_a_un_chemin(j, True)}
            continue
        for phrase in re.split(r"(?<=[.;])\s+|\n\s*\n|\n\s*-\s", texte):
            if any(m in phrase.lower() for m in MARQUES):
                jetons |= {j for j in re.findall(r"`([^`\n]+)`", phrase)
                           if ressemble_a_un_chemin(j, False)}
    return jetons


def motifs_settings(settings_json, dossier):
    """Motifs absolus des règles Read(...) de .claude/settings.json."""
    try:
        refus = json.loads(settings_json).get("permissions", {}).get("deny", [])
    except (ValueError, AttributeError):
        raise Erreur(".claude/settings.json illisible : refus de lire ce projet")
    motifs = []
    for r in refus:
        m = re.fullmatch(r"Read\((.+)\)", str(r).strip())
        if not m:
            continue
        p = m.group(1).replace("\\", "/")
        if p.startswith("/") and not p.startswith("//"):
            motifs += [absolu("." + p, dossier), absolu("./.claude" + p, dossier)]
        elif p.startswith(("./", "~", "//")) or re.match(r"^[a-zA-Z]:/", p):
            motifs.append(absolu(p, dossier))
        else:
            motifs.append(normaliser(str(dossier)) + "/**/" + normaliser(p))
    return motifs


def interdits(dossier, rev):
    textes, settings = sources_interdits(dossier, rev)
    jetons = set().union(*map(jetons_interdits, textes))
    prefixes = [absolu(j, dossier) for j in jetons]
    motifs = motifs_settings(settings, dossier) if settings else []
    return prefixes, motifs


def sources_hors_de_vue(dossier, rev):
    """Sources d'interdits que l'outil ne lit pas, à la révision : textes « empreinte chemin », triés."""
    return []


def controler(dossier, chemin, regles):
    """Lève Refus si le chemin relatif ne peut pas être lu."""
    prefixes, motifs = regles
    p = chemin.replace("\\", "/")
    if not p or p.startswith("/") or re.match(r"^[a-zA-Z]:", p) or p.startswith("~"):
        raise Refus("chemin absolu : seuls les chemins relatifs au projet se lisent")
    if ".." in p.split("/"):
        raise Refus("« .. » : sort du dossier du projet")
    racine = normaliser(str(Path(dossier).resolve()))
    cible = normaliser(str((Path(dossier) / p).resolve()))
    if cible != racine and not cible.startswith(racine + "/"):
        raise Refus("hors du dossier du projet")
    cible = normaliser(str(dossier)) + "/" + normaliser(p).rstrip("/")
    for pre in prefixes:
        if cible == pre or cible.startswith(pre + "/"):
            raise Refus("cité dans une interdiction du CLAUDE.md ou des règles (.claude/rules/) du projet")
    for m in motifs:
        if fnmatch.fnmatchcase(cible, m) or fnmatch.fnmatchcase(cible + "/", m):
            raise Refus("refusé par une règle Read(...) de .claude/settings.json")
