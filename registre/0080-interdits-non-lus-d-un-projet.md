# 0080 — La lecture d'un projet ne voit pas tous ses interdits

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `global` | `ouvert` | | | |

Réservée et écrite le 2026-12-28 par la session maître, à la clôture de registre/0073, « Reste ». Non lancée.
Liens : registre/0029, registre/0073.

## Constat

`outils/lecture_projet.py` lit un projet en respectant les interdits de lecture qu'il déclare. Depuis registre/0073, il les
cherche dans `CLAUDE.md` (racine ou `.claude/`), `.claude/rules/` et `.claude/settings.json`. Restent hors de sa vue, relevés
au tour 2 de la revue de registre/0073 :

- un fichier importé par `@` dans un `CLAUDE.md` ;
- `AGENTS.md` ;
- le `CLAUDE.md` ou le `.claude/` d'un sous-dossier.

Un interdit écrit là se perd sans avertissement. Le défaut est antérieur à registre/0073, et la limite est écrite en tête du
script. Risque borné : l'outil n'ouvre que les fichiers de sa liste locale.

À y joindre, trouvé au tour 3 : `"deny": null` dans `settings.json` arrête la lecture par une trace Python, sans message clair.

## À faire

À trancher au questionnaire du chantier.

- **A.** Lire ces sources. Demande de dire d'abord à quel dossier se rapporte un interdit importé ou écrit dans un sous-dossier.
- **B.** Sans les lire : arrêter la lecture, ou avertir, quand le projet en contient une.
- Dans les deux cas : un message clair pour un `settings.json` à la forme inattendue.

## Mesure

Sur les projets de la liste locale : nombre de ces sources présentes, et d'interdits qu'elles portent.
