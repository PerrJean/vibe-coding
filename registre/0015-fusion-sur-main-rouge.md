# 0015 — Pas de fusion sur une branche principale rouge

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `modele` | `en cours` | 40 | | `claude-opus-5-5` |

Groupe : vérification et crochets. Source : note de transmission du projet A (2026-12-07),
leçon 3. Prolonge Ag de registre/0009.

## Constat

Au projet A, la CI de la branche principale est restée rouge sur quatre envois de suite, sur le
même test, et deux fusions ont suivi. Ces fusions venaient de sessions hors vague, sans session
maître ni passation de vague : la règle « un rouge se répare avant toute fusion » (Ag) ne tenait
que par la session maître.

## Correctif proposé

Le crochet `pre-merge-commit` lit l'état de la CI du dernier envoi de la branche principale
(`gh run list --branch <principale> --limit 1`) et refuse la fusion sur un rouge, sauf pour une
branche de réparation (préfixe déclaré en tête du crochet). Sans `gh` ou sans réseau : il avertit
et laisse passer.

## Où

`modele/.githooks/pre-merge-commit` ; `modele/CLAUDE.md`, « Envoi » (une ligne).

## À tester

- Attendu : aucune fusion sur une branche principale dont la dernière CI est rouge, hors branche
  de réparation.
- Mesure : sur une vague, les fusions dont la CI précédente de la branche principale était rouge
  (`gh run list`).
- Essai : le projet A.

## Général ou particulier

Général pour tout projet dont la CI tourne sur GitHub. Dépend de `gh` : un projet sans `gh` ou
sur une autre forge garde la règle écrite seule.

## Reste

- Nom des branches de réparation : `reparation/` par défaut, en variable en tête du crochet, à
  confirmer.
- 2026-12-07, fait au modèle : `pre-merge-commit` lit la dernière CI terminée de `main`
  (`gh run list --workflow verifier.yml --status completed`), refuse sur `failure`, `timed_out`
  ou `startup_failure` hors branche de réparation, avertit sans `gh` ou sans réseau. Reste la
  ligne de `modele/CLAUDE.md`, hors de cette session.

## Tranché

- 2026-12-07, l'auteur du dépôt : « reparation/ » comme préfixe par défaut des branches de
  réparation, et « Ligne dans Git » : la règle s'écrit dans la section « Git » de
  `modele/CLAUDE.md`. Fait le même jour.
