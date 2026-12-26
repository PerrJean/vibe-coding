# 0079 — La revue s'estime par tour, pas par chantier

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `global` | `ouvert` | | | |

Réservée et écrite le 2026-12-26 par la session maître, à la clôture de registre/0072, dont l'écart de coût a pour
cause `défaut évitable par le processus`. Non lancée. Liens : registre/0058, registre/0072, registre/0078.

## Constat

registre/0072, texte seul : 551 milliers de tokens pour 400 estimés (×1,38), dont 187 de revue pour 100. Deux tours
étaient prévus et ont eu lieu. La médiane du rôle « revue » (92) porte sur un chantier entier, sans dire combien de
tours ; la session l'a prise pour deux tours, alors qu'elle en vaut à peu près un, selon la clôture de la fiche.

## À faire

À trancher au questionnaire du chantier.

- **A.** `--ecart` rend le coût de revue par tour : revue de la fiche divisée par le nombre de lignes de son tableau
  des tours. L'estimation multiplie cette médiane par les tours prévus.
- **B.** Sinon, sans script : la skill chantier dit que la médiane « revue » vaut un chantier, tours compris, et
  demande d'écrire le nombre de tours des fiches qui la composent.
- Passer par `DISCIPLINE-DES-REGLES.md` ; ajouter l'échec à `ECHECS.md`.

## Mesure

Avec `M58-1` : écart du rôle « revue » entre estimé et réel. Référence : ×1,87 (registre/0072).
