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

1. **Skill chantier, étape 3**, juste après « Le détail de chaque question se réduit à ce qui distingue ses options, sans
   retirer de question. », ajouter :
   « Question technique (à l'essai), dont le choix demande de connaître un outil, une architecture, la CI ou la sécurité :
   dire d'abord en une phrase, sans terme de métier non expliqué, ce qu'elle décide ; puis, dans chaque option, son
   utilité, son coût (temps de l'utilisateur, minutes de CI, tokens : ceux qui diffèrent d'une option à l'autre) et son
   risque, en quelques mots chacun. »
2. **Skill passation, passation de vague, temps 1**, au même endroit : la même phrase.
3. **Colonnes temps, qualité, minutes, tokens** : pas de tableau en plus. Le temps, les minutes et les tokens entrent dans
   le coût, la qualité dans l'utilité ou le risque ; un chiffre ne s'écrit que s'il sort d'une commande.
4. **Versions** : chantier 1.20, passation 4.14 ; une entrée dans « À paraître » du CHANGELOG ; la réponse retenue de
   E-115 passe de « chantier 0084 » à « registre/0084 ».

Hors périmètre : les autres skills qui questionnent (ouverture-projet, cadrage-design, construire-ecran, architecte).

### Critères

- C1 : la phrase est la même, mot pour mot, dans les deux skills, à la suite de celle sur le détail des questions.
- C2 : une question non technique reste aussi courte qu'avant ; rien ne contredit « se réduit à ce qui distingue ses options ».
- C3 : `python outils/controler_versions_skills.py` accepte ; `python .githooks/garde_publication.py --disque` sort en 0.

## Mesure

Aux deux prochains chantiers de projet qui posent une question technique : nombre de questions reposées ou non comprises,
lu dans « Allers-retours avec l'auteur » du bloc de vague. Attendu : aucune.
