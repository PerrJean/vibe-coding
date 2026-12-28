#!/usr/bin/env python3
"""Signal au démarrage d'une session, en lecture seule (registre/0052).

--projet DOSSIER : lit JOURNAL_METHODE.md au commit de la branche principale du projet, le guide
de migration et le CHANGELOG sur le disque de ce dépôt ; imprime la ligne de migration, ou rien.
--non-lus : pour chaque projet de la liste locale, les commits après le dernier commit lu ; ne
lit aucun fichier des projets, ne marque rien.
Dans les deux modes, en dernier : la ligne des règles communes absentes du CLAUDE.md du poste
(global/regles_poste.py, registre/0083), ou rien.
Sort en 0, sauf erreur d'usage (2).

Usage : python outils/signal_demarrage.py --projet DOSSIER
        python outils/signal_demarrage.py --non-lus [--liste F]
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

import migrations
from lire_projets import Erreur, charger_liste, chemin_liste_defaut, dossier_du_projet, git

DEPOT = Path(__file__).resolve().parent.parent
ENV = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")


def executer(dossier, *args):
    """(code, sortie, raison) de git ; code None si git ne se lance pas."""
    try:
        r = subprocess.run(["git", "-C", str(dossier), *args], capture_output=True, env=ENV,
                           stdin=subprocess.DEVNULL)
    except OSError as e:
        return None, "", court(e)
    erreurs = [l.strip() for l in r.stderr.decode("utf-8", "replace").splitlines() if l.strip()]
    raison = erreurs[-1] if erreurs else f"git {args[0]} : code {r.returncode}"
    return r.returncode, r.stdout.decode("utf-8", "replace"), raison


def git_projet(dossier, *args):
    """Rend la sortie de git, ou None en cas d'échec."""
    code, sortie, _ = executer(dossier, *args)
    return sortie if code == 0 else None


def branche_du_projet(dossier):
    """La branche d'origin/HEAD, sinon main, sinon master, sinon HEAD ; None sans commit."""
    noms = ["main", "master"]
    tete = git_projet(dossier, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if tete and tete.strip().startswith("origin/"):
        noms.insert(0, tete.strip()[len("origin/"):])
    for nom in noms:
        if git_projet(dossier, "rev-parse", "--verify", "--quiet", f"refs/heads/{nom}") is not None:
            return nom
    return "HEAD" if git_projet(dossier, "rev-parse", "--verify", "--quiet", "HEAD") else None


def lire_modele(nom):
    try:
        return (DEPOT / nom).read_bytes().decode("utf-8-sig")
    except (OSError, UnicodeDecodeError) as e:
        raise Erreur(f"{nom} illisible : {getattr(e, 'strerror', None) or type(e).__name__}")


def git_ou_erreur(dossier, *args):
    """La sortie de git ; lève Erreur, avec la raison de git, en cas d'échec."""
    code, sortie, raison = executer(dossier, *args)
    if code != 0:
        raise Erreur(raison)
    return sortie


def lire_journal(dossier):
    """JOURNAL_METHODE.md au commit de la branche principale, ou None s'il n'y est pas.

    Lève Erreur si le dossier n'est pas un dépôt ou si le commit est illisible.
    """
    git_ou_erreur(dossier, "rev-parse", "--git-dir")
    branche = branche_du_projet(dossier)
    if branche is None:
        return None
    if not git_ou_erreur(dossier, "ls-tree", "--full-tree", branche, "--",
                         "JOURNAL_METHODE.md").strip():
        return None
    journal = git_ou_erreur(dossier, "show", "--no-textconv", f"{branche}:JOURNAL_METHODE.md")
    return journal[1:] if journal.startswith("\ufeff") else journal


def signal_projet(dossier):
    """La ligne de migration du projet, ou None."""
    try:
        journal = lire_journal(dossier)
        if journal is None:
            return None
        guide, changelog = lire_modele("guide/migration.md"), lire_modele("CHANGELOG.md")
        return migrations.ligne_migration(guide, changelog, journal)
    except Exception as e:  # le signal dit l'erreur, il ne la lève pas
        return f"vibe-coding : signal de migration impossible ({court(e)})."


def court(erreur):
    texte = " ".join(str(erreur).split()) or type(erreur).__name__
    return texte if len(texte) <= 200 else texte[:197] + "..."


def non_lus(lettre, projet):
    """La ligne des commits non lus d'un projet, ou None ; lève Erreur s'il est illisible."""
    dossier = dossier_du_projet(projet)
    dernier = projet.get("dernier_commit")
    if not dernier:
        raise Erreur("pas de dernier commit lu")
    branche = projet.get("branche", "main")
    tete = git(dossier, "rev-parse", "--verify", f"{branche}^{{commit}}").strip()
    try:
        depuis = git(dossier, "rev-parse", "--verify", "--quiet", f"{dernier}^{{commit}}").strip()
    except Erreur:
        raise Erreur(f"dernier commit lu introuvable : {dernier[:7]}")
    n = int(git(dossier, "rev-list", "--count", f"{depuis}..{tete}").strip())
    if n <= 0:
        return None
    mot = "commit non lu" if n == 1 else "commits non lus"
    return f"vibe-coding : projet {lettre}, {n} {mot} depuis {depuis[:7]} : prends en compte " \
        f"projet {lettre}."


def signal_non_lus(liste_donnee):
    """Les lignes des projets en retard ou illisibles, dans l'ordre des lettres."""
    try:
        chemin = Path(liste_donnee) if liste_donnee else chemin_liste_defaut()
        if not chemin.is_file():
            return []
        liste = charger_liste(chemin)
    except (Erreur, OSError, ValueError) as e:
        return [f"vibe-coding : liste des projets illisible ({court(e)})."]
    except (AttributeError, TypeError) as e:
        return [f"vibe-coding : liste des projets illisible (forme inattendue : {court(e)})."]
    lignes = []
    for lettre in sorted(liste.get("projets", {})):
        try:
            ligne = non_lus(lettre, liste["projets"][lettre])
        except (Erreur, OSError, ValueError, KeyError, TypeError) as e:
            ligne = f"vibe-coding : projet {lettre} illisible ({court(e)})."
        if ligne:
            lignes.append(ligne)
    return lignes


def signal_regles():
    """La ligne des règles communes du poste, ou None."""
    try:
        sys.path.append(str(DEPOT / "global"))
        import regles_poste  # ici : un script cassé ne coupe pas les autres lignes
        return regles_poste.ligne_signal()
    except Exception as e:
        return f"vibe-coding : règles communes du poste non lues ({court(e)})."


def principal(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--projet", help="dossier principal du projet")
    mode.add_argument("--non-lus", action="store_true", help="commits non lus des projets suivis")
    p.add_argument("--liste", help="liste locale des projets (défaut : celle de lire_projets)")
    args = p.parse_args(argv)
    if args.projet:
        ligne = signal_projet(args.projet)
        lignes = [ligne] if ligne else []
    else:
        lignes = signal_non_lus(args.liste)
    regles = signal_regles()
    if regles:
        lignes.append(regles)
    for ligne in lignes:
        print(ligne)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(principal())
