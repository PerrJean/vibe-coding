# 0014 — Les mesures promises ne sont pas relevées

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `global` | `en cours` | 20 | | `claude-opus-5-5` |

Groupe : skill `passation`. Source : note de transmission du projet A (2026-12-07), leçon 10.

## Constat

Au projet A, « moins de cinq messages par session à part » (A17 de registre/0009) n'a jamais été
compté. Le gain de la vérification partagée n'a été mesuré qu'une fois (1 s et 4 s contre
333,5 s, journal de méthode du projet A). Chaque fiche promet une mesure ; rien ne la réclame.

## Correctif proposé

La passation de vague porte une ligne « Mesures » : pour chaque mesure promise par une fiche
ouverte ou en cours, la valeur relevée avec sa commande, ou la raison pour laquelle elle ne l'est
pas.

## Où

`global/skills/passation/SKILL.md`, section 2 (format de la section de la session maître).

## À tester

- Attendu : chaque mesure promise a une valeur ou une raison à chaque passation de vague.
- Mesure : à la passation de vague suivante, nombre de mesures promises dans les fiches ouvertes
  contre nombre de lignes « Mesures » remplies.
- Essai : le projet A.

## Général ou particulier

Général : toute fiche du registre porte une mesure. La passation de vague n'existe que dans un
projet mené par une session maître ; dans les autres, la ligne n'apparaît pas.

## Reste

- Retouche d'une skill globale : accord de l'auteur du dépôt avant d'écrire.
- Dépend de la définition de la passation de vague (fiche 0021).
- 2026-12-07, fait : ligne « Mesures » de la passation de vague, skill passation 4.7 (fusion 088fcea). Reste la mesure à la prochaine passation de vague.

## Tranché

- 2026-12-07, l'auteur du dépôt, questionnaire des retouches de skills : « Les quatre » pour la skill passation.
