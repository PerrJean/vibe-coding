# 0050 — Retour du projet A sur la 4.6, suite : audits d'architecture et méthode de refacto

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `global` | `en cours` | | | `claude-opus-5-5` |

Suite de registre/0041. Lu le 2026-12-09 par la skill de dépôt prendre-en-compte : main du projet A
de `b912a3b` à `d24ddae`, puis la section du 2026-12-09 de son journal, sur une branche du projet
pas encore fusionnée (`34519a2`), lue par `git diff d24ddae 34519a2 -- JOURNAL_METHODE.md`. Le
commit marqué lu est `d24ddae` : la section reviendra à la lecture suivante, une fois la branche
fusionnée, et sera déjà triée ici.

Le projet A a mené deux audits d'architecture de la même main, avec la même grille de sept
critères : l'un avec la skill architecte 1.0, l'autre sans. Il en a tiré 13 idées de refacto,
une par fichier (colonne « touche »), et une méthode de refacto au fil des chantiers.

## Tri

| Point | Mesure (commande) | Fiche qui le couvre | Suite |
|---|---|---|---|
| Architecte jamais appelée dans un projet ouvert | `grep -c architecte` à 0 dans trois skills | 0041, 0042 (close) | rien : 0042 l'a corrigé (skill chantier 1.8, passation 4.9, verification-prealable 1.2) |
| Commande donnée sans lire l'état du poste | installation refusée en 13,8 s, acceptée relancée en 6,8 s | 0041, E-85 | rien : au projet, par script |
| Revue avant la suite, questionnaires, niveau commit | blocs du 2026-12-08 | 0043, 0044, 0045 (closes) | rien : livrés |
| Poids d'un écran faux dans la carte | `carte.py --blocs` : Budget à 66 % ; le contrôle de poids du projet, qui fait foi : 94,3 % ; 33 379 octets compressés concaténés contre 44 246 servis fichier par fichier, socle non compté | 0030 | 0049 ; E-87 |
| Audit avec architecte moins complet qu'un audit libre | `cout_chantier.py --branche` : 362 milliers de tokens avec la skill, 166 sans ; 5 écarts vus par l'audit libre seul (horloge implicite, valeur recopiée, option pour un seul test, 43 lignes recopiées, icônes à 16 % de chaque écran) ; options chiffrées et un chiffre corrigé par le regard neuf vus par l'audit avec la skill seul | 0030 | 0049, avec la confrontation à l'existant tranchée le 2026-12-09 ; E-88 |
| Plafond de lignes unique, documents en tête des « plus proches » | `STRUCTURE.md` à 1 570 lignes, un JSON à 1 081 % | 0030 | 0049 : un plafond par bloc ou par extension de code |
| Imports de type JSDoc comptés comme dépendances | un seul faux « hors du sens déclaré » | 0030 | 0049 |
| Doublons dominés par les tests et les maquettes | les doublons de l'app ne sortent qu'avec `--racine app` ; 12 définitions identiques | 0030 | 0049 : filtre par bloc, nombre de paires réglable |
| Taille des fonctions non mesurée | la règle des 80 lignes, contrôlée par un script du projet lancé à part | 0030 | 0049 : appeler le contrôle du projet, ou mesurer |
| Imports des cartes d'imports HTML non suivis | le couple écran → bibliothèque absent | 0030 | 0049 |
| Pas de mode audit | l'audit a remplacé « prévision » par « mesure actuelle » | 0030, 0047 | 0049 : un mode audit, grille de critères, sortie en une idée par fichier avec « touche » |
| Arbitrage d'une refacto seule | les 13 idées de refacto classées du 9e au 47e rang sur 49 par la grille du backlog, qui note l'intérêt pour l'utilisateur | aucune | 0049 : architecte, en audit à la passation de vague, dit « maintenant », « au passage » ou « jamais », coût et intérêt chiffrés ; la notation et le butoir restent à la skill backlog du projet ; E-89 |
| Refacto au fil des chantiers | 12 définitions identiques en 2 ou 3 copies | aucune | 0048 : la méthode, le garde-fou « remplacement petit » en cinq conditions vérifiées par commande (seuils 3 fichiers et 30 lignes, relevés à la clôture pour les calibrer), le commit de refacto séparé des retours ; E-89 |
| « Deuxième cas » contre « troisième cas » | le `CLAUDE.md` du modèle dit « deuxième cas réel », une fiche du projet « troisième » | aucune | 0048 : la méthode s'appuie sur la règle du modèle ; l'écart est au projet |
| Mesure 0037, départ et premier chantier | 4 idées faites sans marque ; 6 proposées, 1 intégrée, 5 repoussées, 1 écartée | 0037 | rien : déjà relevé le 2026-12-09 ; ajout : l'idée intégrée a été marquée faite à la clôture, atteint pour ce chantier |
| Mesure, essai d'architecte comparé | voir plus haut | 0030 | inscrite au « À tester » de 0030 par 0049 ; « en partie » |
| Mesure, idées de refacto en une par fichier | 13 lignes, 19 motifs « touche », 0 sans fichier | 0048 | à mesurer au prochain chantier qui touche un de ces fichiers |

Restent au projet : la skill backlog (type de ligne « refacto », butoir), son `REVIEW.md` (le
relecteur vérifie qu'un commit de refacto ne change aucun test attendu), la fusion de sa branche
de journal.

## Chantiers

- **0048 — Refacto au fil des chantiers**, skill chantier : méthode du complément (points 1, 2 et
  5), et les points 1, 4 et 5 de 0047 (spec relue avant l'écriture, trois CI rouges puis arrêt,
  question des idées au-delà des options de l'outil).
- **0049 — Architecte : l'existant, l'audit, le poids**, skill architecte et ses outils, skill
  construire-ecran : d'abord la skill chercher-l-existant, face à des outils de budget de poids,
  de sens des dépendances et de doublons, et à une ou deux skills d'architecture publiées, avec
  l'audit libre du projet A pour étalon ; puis ce que la confrontation laisse à la skill : mesure
  du poids par écran servi, plafonds, mode audit et arbitrage des refactos, poids de chaque option
  de mise en commun ; et les points 2 et 3 de 0047.
- 0047 est remplacée par 0048 et 0049.

Les deux chantiers touchent des fichiers distincts, sauf le CHANGELOG et le guide de migration.

## Tranché

- 2026-12-09, l'auteur du dépôt, au tri du complément : découpage en 0048 et 0049, 0047
  remplacée, tout à l'essai ; la skill backlog et `REVIEW.md` restent au projet ; architecte
  d'abord confrontée à deux ou trois skills et outils de la communauté.
- 2026-12-09, l'auteur du dépôt, au questionnaire de cette fiche : « Tout tel quel » ; 0048 et
  0049 lancées en deux sessions parallèles.
