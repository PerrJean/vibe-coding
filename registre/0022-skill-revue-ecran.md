# 0022 — Skills d'écran généralistes : construction et revue

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 40 | | `claude-opus-5-5` |

Point déjà en attente, d'après la note de transmission du projet A (2026-12-07).

## Constat

Le projet A a écrit deux skills d'écran, l'une de construction et l'autre de revue, ainsi qu'un outil
de mesure de la ligne de flottaison, essayés sur un écran. Son auteur les juge trop collées au projet
pour servir ailleurs. Une skill réutilisable se conçoit dans ce dépôt ; le projet A sert de banc
d'essai.

## Recherche

`recherche/skills-ecran.md` (2026-12-07) : skills candidates et licences, structure d'une skill
réutilisable, profils d'appareil, mesure sans noms de classes, règles du tronc commun avec leur niveau
de preuve, architecture recommandée et ce qui reste à la couche de projet. Matériaux du projet A lus
par `git show` sur la branche de son chantier, sans aucun dossier de données.

## Questions pour l'auteur du dépôt

Une question par choix ; l'option recommandée vient en premier. Détail : rapport, § indiqué.

1. Une ou deux skills (§ 9.1) : deux skills avec le tronc dans `construire-ecran/` ; une skill à deux
   modes ; la revue seule d'abord.
2. La couche de projet (§ 9.2) : `ecrans.json` créé par la skill ; une section de la charte de design ;
   un `DESIGN.md` au format google-labs-code.
3. L'outil de mesure (§ 9.3) : dans la skill, relevé sans dépendance ; dans `modele/` ; dans la skill
   avec une copie estampillée pour la CI.
4. Le plancher (§ 5.3) : méthode du projet A, 360 × 800, données par pays dans la skill ; cumul par
   rang, 360 × 667.
5. Statut par défaut du dépassement de 1 à 20 % (§ 7, F4) : repère signalé à la construction ;
   déconseillé comme au projet A.
6. Une seule action principale (§ 7, F5) : déconseillé dans le tronc ; interdit.
7. Surcharge par un projet (§ 8) : statut changé par une fiche de son registre, citée dans sa couche ;
   ou la décision comme sixième niveau de preuve.
8. Extraits tiers (§ 3.3) : quatre extraits MIT traduits, avec leur notice ; des idées citées
   seulement, sans extrait.
9. Mobile et bureau (§ 5.5), posée après les huit premières : les mêmes skills avec des profils
   d'appareil ; les mêmes, plus une skill à part pour les outils de bureau denses ; des skills
   séparées pour le mobile et le bureau.

## À tester

- Attendu : la recette suivante d'un écran trouve moins de défauts visibles après les skills.
- Mesure : défauts relevés à la recette, avant et après les skills, au projet A ; ce que la
  construction aurait signalé ; erreurs de l'outil.
- Essai : le projet A, sur ses données fictives, avec sa couche de projet au gabarit.

## Reste

- L'écriture des skills selon « Tranché » et l'essai au projet A (une autre session).
- Puis le branchement du projet A sur les skills générales, dans le projet A.

## Tranché

- 2026-12-07, l'auteur du dépôt : « Lance une autre discussion pour créer un nouveau skill revue
  écran ». Les skills entrent sans attendre la recette du projet A. Un essai mesuré dans un projet
  suffit (0023).
- 2026-12-07, l'auteur du dépôt, au lancement de la discussion : « Prompt 1 ici ». La discussion
  recherche et propose ; elle n'écrit aucune skill.
- 2026-12-07, l'auteur du dépôt, au questionnaire ci-dessus : l'option recommandée à chacune des
  huit questions.
  1. Deux skills, `construire-ecran` et `revue-ecran`, le tronc commun dans `construire-ecran/`.
  2. La couche de projet est `ecrans.json`, à la racine du projet, créé par la skill depuis son
     gabarit au premier écran.
  3. L'outil vit dans la skill ; son relevé tourne sans dépendance, Playwright seulement s'il est
     dans le projet.
  4. Plancher par la méthode du projet A : 360 × 800 en France et dans le monde, données datées
     par pays dans la skill.
  5. Dépassement de 1 à 20 % : repère dans le tronc, signalé à la construction.
  6. Une seule action principale : déconseillé dans le tronc.
  7. Un projet change un statut par une fiche de son registre, citée dans `ecrans.json` ; assouplir
     une règle de niveau Étude ou Norme passe d'abord par l'avant / après.
  8. Quatre extraits MIT traduits, notice gardée dans `licences-tierces.md` de la skill ;
     Superpowers et `mobile-design` : idées citées.
- 2026-12-07, l'auteur du dépôt, à la question 9 : l'option recommandée. Les deux mêmes skills
  servent tous les appareils ; l'appareil est un profil déclaré dans `ecrans.json`, avec un
  fichier de référence par profil, une colonne « Profils » dans les règles et un budget par
  profil dans le plan d'écran. Le profil bureau s'écrit le jour où un écran l'utilise.
