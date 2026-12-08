"""Verrou du poste : une suite lourde à la fois, pour tous les dépôts du poste.

Usage :
    <python> .githooks/verrou_poste.py [--depot NOM] [--mode MODE] -- commande [arguments]

Squelette : signatures seules, comportement à écrire (registre/0033, point 1).
"""
import os
import sys
import time
from pathlib import Path

ATTENTE_MAX = 1800            # secondes d'attente au plus, puis « place non obtenue »
INTERVALLE_MESSAGE = 30       # secondes entre deux messages d'attente
INTERVALLE_ESSAI = 0.1        # secondes entre deux essais de prise
CODE_PLACE_NON_OBTENUE = 75   # distinct de 1 (échec) et de 2 (usage)
VARIABLE_DOSSIER = "VIBE_PLACES"


class PlaceNonObtenue(Exception):
    """Attente maximale dépassée sans place libre."""


def dossier_places(environ=None):
    raise NotImplementedError


def lire_places(dossier, sortie=None):
    raise NotImplementedError


def prendre_place(dossier, depot, mode, *, horloge=time.monotonic, dormir=time.sleep,
                  attente_max=ATTENTE_MAX, sortie=None):
    raise NotImplementedError


def main(argv=None, *, environ=None, horloge=time.monotonic, dormir=time.sleep):
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(main())
