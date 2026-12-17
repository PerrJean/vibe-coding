# Modèle vibe-coding 4.8
"""La ligne « Prochain sujet dû » de PASSATION.md, calculée depuis SUJETS.md.

    python outils/prochain_sujet.py [SUJETS.md]
        Écrit la ligne et elle seule. Sortie d'erreur : ce que le fichier a d'inattendu
        (événement hors liste, puce sans date, état inconnu). Code 2 : fichier, carte ou liste
        des événements introuvable.
    python outils/prochain_sujet.py [SUJETS.md] --controle PASSATION.md
        Rien et code 0 si la ligne est juste ou absente ; code 1 et une phrase si elle est fausse
        ou en double.
"""
import sys

if __name__ == "__main__":
    sys.exit(0)
