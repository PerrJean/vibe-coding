# 0022 — Skill revue-ecran : entrée au modèle

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `gelé` | 40 | | `claude-opus-5-5` |

Point déjà en attente, d'après la note de transmission du projet A (2026-12-07).

## Constat

Le projet A a écrit une skill `revue-ecran`, propre au projet pour l'instant. Sa carte des sujets
attend la première recette d'interface de l'auteur.

## Correctif proposé

Si la skill tient à cette recette, elle entre dans `global/skills/`, sans fichier en dur, en
découvrant les conventions du projet courant.

## À tester

- Attendu : la recette suivante d'un écran trouve moins de défauts visibles après la skill.
- Mesure : défauts relevés à la recette, avant et après la skill, au projet A.
- Essai : le projet A, puis un projet à interface.

## Reste

- Gelé jusqu'au résultat de la première recette au projet A. Le contenu de la skill n'a pas été
  lu : rien d'autre que la note n'a été lu du projet A.
