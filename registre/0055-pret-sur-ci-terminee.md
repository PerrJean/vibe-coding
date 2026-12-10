# 0055 — « prêt » seulement sur une CI terminée

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `ouvert` | | | |

Ouverte le 2026-12-10, non lancée. Origine : le rapport d'usage de Claude Code (Insights) sur les
sessions du 2026-12-04 au 2026-12-10 ; ses comptes sont estimés par un modèle.

## Constat

- La section « Session à part (à l'essai) » de la skill chantier demande, à la fin, de dire
  « prêt » avec le numéro de la CI de la branche, pas avec son résultat.
- Le rapport relève des chantiers terminés sur une CI encore « en attente » ou « en file » (il cite
  0037, 0039, 0040 et 0045) et un envoi parti avant une CI verte.
- Côté session maître, la règle dit de ne pas attendre une CI en cours : le « prêt » revient donc
  plus tard, à la main.
- Le même rapport voit des fusions propres une à une, qui se contredisent une fois sur la branche
  principale (projet A : deux branches, attentes de tests opposées, une branche de réparation).

## À faire

- Skill chantier, « Session à part » : après l'envoi, attendre la fin de la CI de la branche
  (`gh run watch <numéro> --exit-status`, en arrière-plan, sortie dans un fichier), puis dire
  « prêt » avec son résultat. Rouge : retour à l'étape 6, sans « prêt ».
- Après une fusion dans la branche principale, la session maître dit aux sessions encore ouvertes
  qui touchent les mêmes fichiers d'intégrer la branche principale avant leur « prêt ». Vérifier
  que la règle du `CLAUDE.md` de ce dépôt (« Exception : une autre branche ouverte touche les mêmes
  fichiers ») existe aussi dans le modèle ; sinon, la question va au questionnaire du chantier.
- Passer par `DISCIPLINE-DES-REGLES.md`.

## Mesure

Sur la vague suivante : le nombre de « prêt » reçus avec une CI non terminée (cible 0) et le nombre
de fusions qui rougissent la branche principale.

## Tranché

- 2026-12-10, l'auteur du dépôt : ouvrir la fiche.
