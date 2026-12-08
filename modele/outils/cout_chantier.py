#!/usr/bin/env python3
# Modèle vibe-coding 4.4
"""Relève le coût d'un chantier dans les transcriptions de Claude Code."""
import argparse
import sys


def main():
    parseur = argparse.ArgumentParser(description=__doc__)
    parseur.add_argument("transcriptions", nargs="*")
    parseur.add_argument("--depuis")
    parseur.add_argument("--jusqua")
    parseur.add_argument("--reprise-depuis")
    parseur.add_argument("--branche")
    parseur.add_argument("--racine")
    parseur.add_argument("--ecart")
    parseur.parse_args()
    sys.exit(0)


if __name__ == "__main__":
    main()
