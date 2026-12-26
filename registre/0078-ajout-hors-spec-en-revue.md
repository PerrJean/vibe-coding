# 0078 — Une correction de revue n'ajoute pas de cas hors spec

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `global` | `ouvert` | | | |

Réservée et écrite le 2026-12-26 par la session maître, à la clôture de registre/0058, dont l'écart de coût a pour
cause `défaut évitable par le processus`. Non lancée. Liens : registre/0058, registre/0066, registre/0077.

## Constat

registre/0058 et 0077 : cinq tours de revue pour deux estimés, 537 milliers de tokens pour 250. Le code était
juste au premier. Les trois refus suivants portent sur une puce de règle.

| Tour | Ce qui s'est passé |
|---|---|
| 1 | Geste joué sur deux états de la principale seulement ; un troisième le rend faux. |
| 2 | La correction ajoute un geste qui modifie l'état avant de le lire : deux cas de panne de plus. |
| 3 et 4 | La session a ajouté au tour 2, sans question, un cas hors spec, la tête détachée : quatre défauts. |
| 5 | PASSE, une fois ce cas restreint sur décision de l'auteur. |

## À faire

À trancher au questionnaire du chantier.

- **A.** Entre deux tours, une correction ne traite que les problèmes de la liste ; un cas de plus est une question
  pour l'auteur ou une ligne du « Reste ».
- **B.** Un geste de règle à plusieurs états reçoit son contrôle de masse avant la première revue, comme un calcul :
  la règle écrite pas à pas dans un script, jouée sur tous ses états. Ici 36, 48 puis 64 cas, moins d'une minute
  chacun, venus après les refus.
- Passer par `DISCIPLINE-DES-REGLES.md` ; ajouter l'échec à `ECHECS.md`.

## Mesure

Avec `M77-1` : problèmes nés d'une correction par tour de revue. Référence : 5 en quatre tours. Attendu : 0.
