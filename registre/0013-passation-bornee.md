# 0013 — PASSATION.md grossit sans fin

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `global` | `en cours` | 40 | | `claude-opus-5-5` |

Groupe : skill `passation`. Source : note de transmission du projet A (2026-12-07), leçon 5.

## Constat

Au projet A, `PASSATION.md` atteignait 57 496 octets et 26 sections, dont 23 de session, lu en
entier à chaque démarrage. La fusion en union n'y était pour rien (aucune section ressuscitée) :
les sessions ajoutaient sans retirer, et aucune passation de vague n'avait eu lieu depuis six
fusions.

Fait au projet A : une règle dans son `CLAUDE.md`, « Fin de session » ; `./verifier` avertit
au-delà de 15 000 octets et échoue au-delà de 25 000 ; passation consolidée à 7 579 octets.

## Correctif proposé

1. Skill `passation` : une section de session tient en quelques lignes ; la passation de la
   session maître (passation de vague) remplace les sections des sessions dont la branche est
   fusionnée.
2. Skill `chantier`, étape 10 : la section du chantier se retire à sa fusion, son contenu vit
   dans la fiche.
3. `./verifier` du modèle : avertissement puis échec sur la taille de `PASSATION.md`, seuils en
   variables en tête du script.

## Où

`global/skills/passation/SKILL.md`, section 2 ; `global/skills/chantier/SKILL.md`, étape 10 ;
`modele/verifier`.

## À tester

- Attendu : `PASSATION.md` reste sous le seuil d'avertissement d'une vague à l'autre.
- Mesure : `wc -c PASSATION.md` à chaque passation de vague, relevé dans la ligne « Mesures »
  (fiche 0014).
- Essai : le projet A, puis le prochain projet mené par vagues.

## Général ou particulier

Général pour la règle de retrait. Les seuils (15 000 et 25 000 octets) viennent d'un seul projet :
ils restent des valeurs par défaut, réglables.

## Reste

- Retouche de deux skills globales : accord de l'auteur du dépôt avant d'écrire.
- Un projet qui ne committe pas `PASSATION.md` (comme ce dépôt) ne peut jouer le contrôle de
  taille que sur le poste, pas en CI.
- 2026-12-07, fait au modèle, point 3 : `PLAFOND_PASSATION=15000` (avertissement) et
  `LIMITE_PASSATION=25000` (échec) en tête de `./verifier`, taille lue sur le disque.
- 2026-12-07, fait : point 1, skill passation 4.7 (fusion 088fcea) ; point 2, skill chantier 1.1, étape 10 (fusion c9c553c).
- 2026-12-07, fait : le gabarit `modele/PASSATION.md` dit que la session maître seule écrit le fichier
  quand elle coordonne, et porte les lignes « Main rendue » et « Mesures » de la passation de vague.
  Reste la mesure.

## Tranché

- 2026-12-07, l'auteur du dépôt, questionnaire des retouches de skills : « Les quatre » pour la skill passation.
- 2026-12-07, l'auteur du dépôt, sur la fiche 0047 du projet A : « Oui, sa règle » : quand une session maître coordonne, elle seule écrit `PASSATION.md`.
