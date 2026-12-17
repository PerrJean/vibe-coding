# Modèle vibe-coding 4.8
"""Fonctions Python au-delà d'un plafond de lignes, pour ./verifier.

    <python> .githooks/fonctions_longues.py PLAFOND FICHIER...

Une ligne par fonction : « <chemin>:<ligne> <nom> : <n> lignes. Scinder ou justifier ».
Un fichier que Python ne sait pas lire est ignoré. Code 0.
"""
import ast, sys
plafond = int(sys.argv[1])
for chemin in sys.argv[2:]:
    try:
        arbre = ast.parse(open(chemin, encoding="utf-8").read())
    except (SyntaxError, ValueError, RecursionError, OSError):
        continue
    for n in ast.walk(arbre):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            taille = n.end_lineno - n.lineno + 1
            if taille > plafond:
                print(f"{chemin}:{n.lineno} {n.name} : {taille} lignes. Scinder ou justifier")
