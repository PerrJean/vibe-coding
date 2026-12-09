# 0041 — Retour du projet A sur la 4.6 : tri

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `global` | `en cours` | | | `claude-opus-5-5` |

Reçu le 2026-12-09 du projet A, en modèle 4.6. Sept points, chacun avec son constat et sa mesure.
Cette fiche range chaque point : chantier réservé, renvoi, ou rien. Les chantiers suivent la skill
chantier ; ceux de texte seul se mènent dans la session maître (skill chantier 1.7).

## Tri

| Point du retour | Mesure | Où | Suite |
|---|---|---|---|
| 1. La skill architecte n'est appelée par aucune étape d'un projet déjà ouvert | `grep -c architecte` : 0 dans les skills chantier, passation et verification-prealable ; un chantier de code mené sans carte ni budget, sur un écran à 94 % de son plafond de poids ; le sujet « structure » tranché, donc la ligne de migration 4.5 sans effet | 0042 | Chantier : un déclencheur simple et mécanique (voir Tranché), à l'étape 1 de la skill chantier ; la question des idées montre la mesure du bloc touché ; la passation de vague relance la mesure d'architecte ; verification-prealable signale un projet de code sans `blocs.json` ; ligne de migration. C'est le K-11 de 0030 |
| 2. Revue confiée sur une suite rouge, gardes de la spec sans test | chantier à ×1,83, revue en trois tours, reprise 32 % ; un test rouge trouvé par le relecteur, deux gardes sans test qui casse | 0043 | Chantier : la revue ne part qu'après la CI de la branche verte ; un test par garde nommée dans la spec |
| 3. Questionnaires de validation trop longs, sans enjeu dit | 17 notes à valider : réponse de l'auteur « c'est trop, quel enjeu ? » ; l'enjeu dit, tout validé d'un coup | 0044 | Chantier : l'enjeu d'abord, le détail de ce qui décide seulement, « tout tel quel » en premier (skills chantier, étape 3, et passation, questionnaire de vague) |
| 4. Niveau commit au-delà de son budget sans dire où part le temps | 60 s puis 30 s pour 20 s, « aucun fichier de test mesuré », puis 7 à 9 s | 0045 | Chantier : l'avertissement et `--mesures` donnent la durée par étape hors tests (modèle, `./verifier`) |
| 5. Mesures pour 0037 | départ : 4 idées faites sans marque ; premier chantier : 6 idées voisines proposées, 1 intégrée, 5 repoussées ; 1 écartée, du lot lui-même | 0037 | Relevé inscrit dans la fiche 0037 |
| 6. Commande donnée à l'humain sans lire l'état du poste | installation refusée (un programme en usage), acceptée relancée avec la bonne variante | aucune | Au projet, par script : son installation lit elle-même l'état dont dépend la variante ; aucune règle commune (une seule occurrence, budget du `CLAUDE.md` global à 396 mots sur 400) |
| 7. Architecte « pas encore essayée dans un projet » | — | 0030 | Essai au projet A au retour de la 4.7 : son `blocs.json`, la carte, puis l'écran à 94 % comme premier cas de décision |

Numéros réservés par la session maître : 0042 à 0045.

## Tranché

- 2026-12-09, l'auteur du dépôt, au tri :
  - Points 1, 2, 3 et 4 en chantiers. Sur le point 1 : « il faut une règle simple pour
    l'appeler » systématiquement quand il le faut, et pas sinon. Lu par la session maître : un
    déclencheur mécanique, lu dans la sortie de `outils/carte.py` (aucun `blocs.json`, un fichier
    touché hors carte, ou un bloc touché à 80 % ou plus de son plafond), sinon une ligne
    « architecte : non requis » dans la fiche. À confirmer à la spec de 0042.
  - Point 2 : « CI de la branche » verte avant la revue, pas la suite complète locale.
  - Point 6 : « Au projet, par script ».
  - La 4.7 publiée tout de suite ; les chantiers de ce retour vont dans la version suivante.
