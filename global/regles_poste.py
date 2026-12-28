#!/usr/bin/env python3
"""Dit quelles règles de global/CLAUDE.md manquent au CLAUDE.md d'un poste (registre/0083).

Squelette : le comportement vient après ses tests.
"""
import sys


class Erreur(Exception):
    """Une lecture ou un tri impossible, avec sa raison."""


def lire_regles(texte, exclues=()):
    """[(section, texte normalisé)] des règles d'un CLAUDE.md, dans l'ordre."""
    return []


def empreinte(regle):
    """SHA-256 hexadécimal du texte normalisé d'une règle."""
    return ""


def ligne_signal(poste=None):
    """La ligne du signal au démarrage, ou None ; lève Erreur."""
    return None


def principal(argv=None):
    return 0


if __name__ == "__main__":
    sys.exit(principal())
