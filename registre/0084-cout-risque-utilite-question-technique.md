# 0084 — Coût, risque et utilité dans une question technique

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 250 | | |

Méthode : texte seul

Ouvert le 2026-12-28, réservé par registre/0081 (tri, « Chantiers »). Échecs : E-115, et E-83 avant lui. Règles : CH-13
(étape 3 de la skill chantier) et PA-17 (questionnaire de vague de la skill passation), inventaire de registre/0032.
Mené par la session maître, sur la branche `chantier/0084`, pendant que 0083 se mène dans une session à part.

## Constat

- Au projet D, une question sur la CI par branche, posée par la skill chantier avec sa recommandation, a reçu pour réponse
  « pas compris la question et les enjeux coût risque utilité ». Reposée avec les trois pour chaque option, elle a été
  tranchée aussitôt (registre/0081).
- registre/0044 a déjà fait ouvrir le questionnaire sur l'enjeu, après E-83. L'enjeu dit ce que change le questionnaire
  entier ; il ne dit pas ce que chaque option coûte ni ce qu'elle risque.
- Une proposition attend sans réponse dans la passation : des colonnes temps, qualité, minutes et tokens dans tout
  questionnaire de méthode. Elle vise le même besoin.

## Discipline (entrer)

1. **Échec** : E-115, vécu, seconde occurrence de la famille E-83. La consigne entre « à l'essai ».
2. **Plus léger** : aucun script ne rédige une question. Une phrase, à côté de celle qui règle déjà le détail des questions.
3. **Pour qui** : un auteur qui n'est pas du métier et tranche des choix techniques. Lieu : les deux skills.
4. **Un seul endroit** : la même phrase dans CH-13 et PA-17, comme registre/0044 ; `global/CLAUDE.md` est à 400 mots pour 400
   (`wc -w global/CLAUDE.md`), et une règle commune y ferait sortir une autre.
5. **Forme** : impératif.

## Estimation

`python modele/outils/cout_chantier.py --ecart registre`, méthode « texte seul » : écart médian ×1,30 ; médianes : session
231, spec 95, revue par tour 92, 1 tour.

- session : 120, une phrase dans deux skills, la fiche, le CHANGELOG ;
- spec : 60, relecture d'une spec courte ;
- tests, code : 0, sans objet ;
- revue : 70, un tour, diff court ;
- corrections, essai, autre : 0.

Somme : 250.

Étapes 5 et 6 sautées (texte seul) ; à leur place, la garde et le contrôle des versions des skills. Ce dépôt n'a pas de
backlog ; aucune ligne « remplacer » ne vise les deux skills.

## Spec

Spec relue par un sous-agent neuf : 10 points, dont 2 bloquants, tous repris.

1. **Skill chantier, étape 3**, juste après « Le détail de chaque question se réduit à ce qui distingue ses options, sans
   retirer de question. », ajouter :
   « Question technique (à l'essai), que l'utilisateur ne peut trancher sans connaître un outil, une architecture, git, la
   CI, les données ou la sécurité : son énoncé dit en une phrase, sans terme de métier non expliqué, ce qu'elle décide. La
   description de chaque option dit, en quelques mots chacun, son utilité, son coût (temps de l'utilisateur, minutes de CI,
   tokens) et son risque ; ce qui est identique pour toutes se dit une seule fois, dans l'énoncé. Un chiffre sort d'une
   commande ; sans mesure, comparer en mots (« plus long », « rien de plus »). »
2. **Skill passation, passation de vague, temps 1**, au même endroit : le même passage.
3. **Colonnes temps, qualité, minutes, tokens** : pas de tableau en plus. Le temps, les minutes et les tokens entrent dans
   le coût, la qualité dans l'utilité ou le risque. Spec validée : la proposition se retire de la passation.
4. **Versions** : chantier 1.20, passation 4.14 ; une entrée dans « À paraître » du CHANGELOG ; réponse retenue de E-115 :
   « registre/0084, skills chantier 1.20 et passation 4.14, à l'essai : utilité, coût et risque par option ».

Hors périmètre : les autres skills qui questionnent (ouverture-projet, cadrage-design, construire-ecran, architecte) ; dans
les deux skills touchées, « Tout tel quel ? » et les questions d'idées gardent leur forme.

### Critères

- C1 : le passage est le même, mot pour mot, dans les deux skills, à la suite de la phrase sur le détail des questions.
- C2 : le diff des deux skills n'ajoute que ce passage et la ligne de version ; aucune phrase existante n'est modifiée.
- C3 : `python outils/controler_versions_skills.py` accepte ; `python .githooks/garde_publication.py --disque` sort en 0.

## Mesure

Aux deux prochains chantiers de projet qui posent une question technique : nombre de questions techniques posées, nombre
qui portent les trois éléments, nombre reposées ou non comprises (« Allers-retours avec l'auteur » du bloc de vague, à
défaut la fiche du chantier). Attendu : toutes les portent, aucune reposée.

## Tranché

- 2026-12-28, l'auteur du dépôt : « Tu peux lancer les deux » (0083 et 0084) ; le passage « Valider » ; les colonnes temps,
  qualité, minutes et tokens, « Oui, pas de tableau ».
