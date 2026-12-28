#!/usr/bin/env python3
"""Inscrit un projet dans la liste locale des projets lus (registre/0057).

Usage : python outils/inscrire_projet.py DOSSIER (--depuis REV | --depuis-date D) [--branche B]
                                         [--fichier SORTE=CHEMIN] [--liste F]
Sortie 0 : inscrit, ou déjà inscrit ; 1 : erreur, rien d'écrit ; 2 : usage.
"""
import argparse
import sys
from pathlib import Path


def principal(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("dossier")
    depuis = p.add_mutually_exclusive_group(required=True)
    depuis.add_argument("--depuis", metavar="REV")
    depuis.add_argument("--depuis-date", metavar="D")
    p.add_argument("--branche")
    p.add_argument("--fichier", action="append", metavar="SORTE=CHEMIN")
    p.add_argument("--liste", type=Path)
    p.parse_args(argv)
    return 0


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):
        flux.reconfigure(encoding="utf-8")
    sys.exit(principal())
