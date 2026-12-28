#!/usr/bin/env python3
"""Inscrit un projet dans la liste locale des projets lus (registre/0057).

DOSSIER est la racine du dossier principal d'un dépôt git qui a au moins un commit. La liste
absente est créée. Rien ne s'écrit dans le projet ; un projet déjà inscrit ne change rien. Les
sortes de fichiers et leurs chemins par défaut viennent de outils/projets-lus.exemple.json ;
--fichier, répétable, remplace le chemin d'une sorte. Un chemin que le projet interdit est écarté ;
une source d'interdits hors de vue est signalée sans bloquer (registre/0080).

Usage : python outils/inscrire_projet.py DOSSIER (--depuis REV | --depuis-date D) [--branche B]
                                         [--fichier SORTE=CHEMIN] [--liste F]
Sortie 0 : inscrit, ou déjà inscrit ; 1 : erreur, rien d'écrit ; 2 : usage.
"""
import argparse
import json
import posixpath
import sys
from pathlib import Path

from lecture_projet import Refus, controler, interdits, sources_hors_de_vue
from lire_projets import (Erreur, charger_liste, chemin_liste_defaut, dossier_du_projet,
                          dossier_normalise, ecrire_liste, git, nommer, resoudre_depuis,
                          resoudre_jusqua)
from signal_demarrage import branche_du_projet

EXEMPLE = Path(__file__).resolve().parent / "projets-lus.exemple.json"


def dossier_principal(donne):
    """La racine du dossier principal d'un dépôt ; Erreur pour le reste, worktree lié compris."""
    dossier = dossier_du_projet({"dossier": donne})
    git_dir, commun = git(dossier, "rev-parse", "--path-format=absolute", "--git-dir",
                          "--git-common-dir").strip().split("\n")
    if Path(git_dir).resolve() != Path(commun).resolve():
        raise Erreur("le dossier est un worktree lié : donne le dossier principal du dépôt")
    return dossier


def lettre_suivante(projets):
    """La lettre après la plus grande de la liste : un trou n'est jamais comblé."""
    prises = [k for k in projets if len(k) == 1 and "A" <= k <= "Z"]
    if not prises:
        return "A"
    if max(prises) == "Z":
        raise Erreur("plus de lettre libre après Z")
    return chr(ord(max(prises)) + 1)


def branche_a_inscrire(dossier, donnee):
    if donnee:
        return donnee
    branche = branche_du_projet(dossier)
    if branche == "HEAD":
        try:
            branche = git(dossier, "symbolic-ref", "--quiet", "--short", "HEAD").strip()
        except Erreur:
            branche = None
    if not branche:
        raise Erreur("aucune branche trouvée (dépôt sans commit, ou tête détachée sans main ni "
                     "master) : donne --branche")
    return branche


def fichiers_demandes(remplacements):
    """{sorte: [chemins]} de l'exemple suivi, les sortes de --fichier remplacées."""
    exemple = json.loads(EXEMPLE.read_text(encoding="utf-8"))
    fichiers = next(iter(exemple["projets"].values()))["fichiers"]
    donnes = {}
    for texte in remplacements or []:
        sorte, _, chemin = texte.partition("=")
        if sorte not in fichiers or not chemin:
            raise Erreur(f"--fichier {texte} : il faut SORTE=CHEMIN, sortes {', '.join(fichiers)}")
        # « ./ » et les barres doublées échapperaient aux interdits : le chemin est mis au net.
        chemin = chemin.replace("\\", "/")
        net = posixpath.normpath(chemin) + ("/" if chemin.endswith("/") else "")
        donnes.setdefault(sorte, []).append(net)
    return {**fichiers, **donnes}


def trier_fichiers(dossier, tete, demandes):
    """(fichiers permis, chemins écartés avec leur raison, chemins permis absents à la tête)."""
    regles = interdits(dossier, tete)
    permis, ecartes, absents = {}, [], []
    for sorte, chemins in demandes.items():
        for chemin in chemins:
            try:
                controler(dossier, chemin, regles)
            except Refus as e:
                ecartes.append(f"{chemin} : {e}")
                continue
            permis.setdefault(sorte, []).append(chemin)
            try:
                git(dossier, "cat-file", "-e", f"{tete}:{chemin.rstrip('/')}")
            except Erreur:
                absents.append(chemin)
    return permis, ecartes, absents


def forme_du_dossier(dossier):
    """« ~/… » dans le dossier personnel, sinon le chemin absolu ; barres obliques."""
    try:
        return (Path("~") / dossier.relative_to(Path.home().resolve())).as_posix()
    except ValueError:
        return dossier.as_posix()


def inscrire(args):
    dossier = dossier_principal(args.dossier)
    chemin = args.liste or chemin_liste_defaut()
    creee = not chemin.exists()
    liste = {"projets": {}} if creee else charger_liste(chemin)
    projets = liste.setdefault("projets", {})
    ici = dossier_normalise({"dossier": str(dossier)})
    deja = next((k for k, v in projets.items() if dossier_normalise(v) == ici), None)
    if deja:
        print(f"Déjà inscrit : projet {deja}. Rien n'est écrit.")
        return
    lettre = lettre_suivante(projets)
    demandes = fichiers_demandes(args.fichier)
    branche = branche_a_inscrire(dossier, args.branche)
    tete, _ = resoudre_jusqua(dossier, branche, None)
    depuis = resoudre_depuis(dossier, tete, tete, {}, args)
    fichiers, ecartes, absents = trier_fichiers(dossier, tete, demandes)
    if not fichiers:
        raise Erreur("\n".join(["tous les chemins sont interdits par le projet :", *ecartes]))
    hors_de_vue = sources_hors_de_vue(dossier, tete)
    projets[lettre] = {"dossier": forme_du_dossier(dossier), "branche": branche,
                       "fichiers": fichiers, "dernier_commit": depuis}
    ecrire_liste(chemin, liste)
    lignes = [f"Liste créée : {chemin}"] if creee else []
    lignes.append(f"Projet {lettre} inscrit : branche {branche}, départ {depuis[:7]}")
    lignes += [f"- {sorte} : {', '.join(chemins)}" for sorte, chemins in fichiers.items()]
    if absents:
        lignes.append(f"Absents à la tête, lus s'ils sont créés : {', '.join(absents)}")
    if ecartes:
        lignes += ["Écartés, interdits par le projet :", *(f"- {e}" for e in ecartes)]
    if hors_de_vue:
        lignes += ["Attention : sources d'interdits hors de vue, à confirmer avant la lecture :",
                   *nommer(hors_de_vue)]
    print("\n".join(lignes))


def principal(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("dossier")
    depuis = p.add_mutually_exclusive_group(required=True)
    depuis.add_argument("--depuis", metavar="REV")
    depuis.add_argument("--depuis-date", metavar="D")
    p.add_argument("--branche")
    p.add_argument("--fichier", action="append", metavar="SORTE=CHEMIN")
    p.add_argument("--liste", type=Path)
    p.set_defaults(jusqua=None)  # lu par resoudre_depuis
    args = p.parse_args(argv)
    try:
        inscrire(args)
    except (Erreur, OSError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):
        flux.reconfigure(encoding="utf-8")
    sys.exit(principal())
