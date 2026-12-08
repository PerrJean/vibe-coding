# 0012 — Application de 0009 : skill chantier

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 120 | | `claude-opus-5-5` |

Groupe : skill `chantier`. Fiche d'application de registre/0009, section 3 (déjà en attente
avant la note du projet A du 2026-12-07). A12, A13 et B8 passent à la fiche 0010.

## Leçons à trier, général ou particulier

| leçon de 0009 | correctif | étape de la skill |
|---|---|---|
| B1, B3, réponse 3a | état de référence à l'étape 1 bis, sauté si l'arbre est vert dans la liste partagée ; une suite complète à l'étape 8 ; le crochet de fusion tient lieu d'étape 9 | 1 bis, 8, 9 |
| B2 | une suite complète à la fois, en arrière-plan | « Garde-fous » |
| A1 | si une session maître coordonne : ne fusionne pas, intègre la branche principale, vérifie, dis « prêt » | 9 |
| A6 | jamais de tube sur la sortie d'un commit ; après une fusion, `git rev-parse -q --verify MERGE_HEAD` vide | 9 |
| Ah | à l'entrée d'un worktree, installer les dépendances déclarées avant l'état de référence | 1 bis |
| B4 | l'agent des tests révise les tests qui figent ce qui change, en le disant | 5 |
| B5 | un nouveau test se rattache aux seuls modules du chantier ; la revue lit ce diff | 5, 7 |
| A10, A14 | une ligne de sécurité dans la grille de revue | 7 |
| B7 | vérification visuelle : serveur déclaré dans `.claude/launch.json`, sinon page publiée | 8 |
| B6 | rien : la revue qui casse le code reste telle quelle | 7 |

Dépend de 0018 pour la liste partagée des états verts (B1) et de la piste Ak (CI seule juge de
la suite complète), qui rendrait l'étape 8 sans objet.

## À tester

- Attendu : au plus deux suites complètes par chantier, référence comprise ; aucune fusion par
  une session à part pendant une vague ; aucun blocage du codeur sur un test à modifier.
- Mesure : relevés à la clôture de chaque chantier (nombre de suites complètes, tours de revue,
  retours « test à modifier »).
- Essai : le projet A et le projet B.

## Reste

- Retouche d'une skill globale : accord de l'auteur du dépôt avant d'écrire.
- Trancher l'ordre avec 0018 et la piste Ak.
- 2026-12-07, fait : skill chantier 1.1, A1, A6, Ah, B4, B5, A10/A14, B7 (serveurs déclarés par le projet, `launch.json` retiré du modèle) ; section « Session à part (à l'essai) » pour Ak (fusion c9c553c). Restent B1 (état de référence partagé) et l'état de référence de l'étape 1 bis, avec 0018.

## Tranché

- 2026-12-07, l'auteur du dépôt, questionnaire des retouches de skills : « Tout sauf l'attente » : B1, B2, B3 attendent l'essai Ak.
- 2026-12-07, l'auteur du dépôt, sur la fiche 0047 du projet A : « Oui, à l'essai » : une session à part ne joue en local que la vérification rapide et les tests de son chantier ; la CI de sa branche fait la suite complète.
