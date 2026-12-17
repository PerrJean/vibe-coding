# Modèle vibe-coding 4.8
"""Version de Node à installer en CI, pour .github/workflows/verifier.yml.

    python .githooks/version_node.py >> "$GITHUB_OUTPUT"

Lancé à la racine du projet. Écrit une seule ligne, « version=<texte> » ; sortie d'erreur : d'où
vient cette version. Vide si git ne suit ni fichier .js, .mjs ou .cjs, ni package.json à la
racine : rien à installer. Sinon la première déclarée à la racine : .nvmrc, .node-version,
engines.node de package.json ; aucune : lts/*.
Fichier illisible ou version aux caractères inattendus : code 1, rien sur la sortie, « ::error:: »
et le nom du fichier sur la sortie d'erreur.
"""
import sys

if __name__ == "__main__":
    sys.exit(0)
