#!/usr/bin/env python3
"""Signal au démarrage d'une session, en lecture seule (registre/0052).

Bouchon du rôle tests : lit ses arguments, n'imprime rien, sort en 0.

Usage : python outils/signal_demarrage.py --projet DOSSIER
        python outils/signal_demarrage.py --non-lus [--liste F]
"""
import argparse
import sys


def principal(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--projet", help="dossier principal du projet")
    mode.add_argument("--non-lus", action="store_true", help="commits non lus des projets suivis")
    p.add_argument("--liste", help="liste locale des projets (défaut : celle de lire_projets)")
    p.parse_args(argv)
    return 0


if __name__ == "__main__":
    sys.exit(principal())
