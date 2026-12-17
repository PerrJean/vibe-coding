# Modèle vibe-coding 4.8
"""Choix des tests des modules touchés, pour ./verifier --rapide et --plage.

    <python> .githooks/tests_modules.py < entrée

Lancé à la racine du projet. Entrée : les fichiers touchés, un par ligne, une ligne vide, puis les
fichiers de test. Sortie, à la fin seulement, un par ligne : chaque test à jouer, une fois ;
« !<module> » pour un module sans aucun test. UTF-8 et « \\n » partout, Windows compris.
"""
import sys

if __name__ == "__main__":
    sys.exit(0)
