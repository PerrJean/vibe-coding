# Modèle vibe-coding 4.8
"""Fonctions Python au-delà d'un plafond de lignes, pour ./verifier.

    <python> .githooks/fonctions_longues.py PLAFOND [FICHIER...]

Sans FICHIER : les noms, un par ligne, sur l'entrée standard (pas de limite de longueur de la
ligne de commande, Windows compris). Une ligne par fonction : « <chemin>:<ligne> <nom> : <n> lignes. Scinder ou justifier ».
Un fichier que Python ne sait pas lire est ignoré. Code 0.
"""
import ast, sys
plafond = int(sys.argv[1])
chemins = sys.argv[2:] or sys.stdin.buffer.read().decode("utf-8", "surrogateescape").splitlines()
for chemin in chemins:
    try:
        arbre = ast.parse(open(chemin, encoding="utf-8").read())
    except (SyntaxError, ValueError, RecursionError, OSError):
        continue
    for n in ast.walk(arbre):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            taille = n.end_lineno - n.lineno + 1
            if taille > plafond:
                ligne = f"{chemin}:{n.lineno} {n.name} : {taille} lignes. Scinder ou justifier\n"
                sys.stdout.buffer.write(ligne.encode("utf-8", "surrogateescape"))
