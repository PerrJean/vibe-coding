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

## Écrit (2026-12-07)

- `global/skills/construire-ecran/` : SKILL.md, tronc commun (`references/` : règles F1 à F14, profil téléphone,
  états, couche de projet, licences tierces), gabarit `gabarit-ecrans.json`, outil (`outils/` : relevé dans la page
  sans dépendance, calcul, couche, plancher, budget), données datées (`donnees/`), essais (`evals/` : 31 tests, dont
  une page d'exemple).
- `global/skills/revue-ecran/` : SKILL.md et `references/erreurs-et-etats.md`, renvois au tronc.
- `cadrage-design` 1.1 propose `construire-ecran` au premier écran codé.
- Plancher recalculé sur l'export CSV complet de Statcounter (20 tailles) : 360 × 800 en France (86,8 %) et dans
  le monde (93,1 %).

## Essai au projet A (2026-12-07)

Sur copies exportées par `git archive` (app et jeu fictif), dans le scratchpad ; rien écrit dans le projet A.
Détail : note `skills-ecran-essai.md` du dossier de notes des sessions.

- Mêmes chiffres que l'outil propre du projet A sur ses 5 écrans (ligne, fin du contenu, interdits).
- Construction rejouée sur 28 versions de deux écrans : l'action principale sous la ligne (37 et 103 px) aurait été
  signalée dès la première version mesurable, trois jours avant sa correction au projet A.
- Revue sur la tête de main du projet A : 2 interdits que sa méthode ne mesure pas (action sous la ligne, faux
  plancher, tous deux gelés en exception sur sa branche non fusionnée), 3 écrans sans phrase-verdict déclarée, 3 états
  de données sans cas fictif.
- 5 erreurs de l'outil trouvées, corrigées et testées ; la déduction du verdict, fausse 2 fois sur 2, est retirée.
- Non essayés : la relecture à froid et l'avant / après de `revue-ecran` (méthode reprise du projet A).
- La mesure de la fiche (défauts à la recette, avant et après les skills) attend une recette du projet A.

## Évaluation par la méthode skill-creator (2026-12-07)

Demandée par l'auteur du dépôt. Tout dans le scratchpad (rien dans `~/.claude`) ; deux projets fictifs, un passage
par configuration.

| Cas | Avec la skill | Sans skill |
|---|---|---|
| Ajouter une carte de 5 opérations à un écran | 5/5 | 4/5 : bouton protégé aussi, mais ni plancher ni hauteur utile |
| Revoir un écran sans le modifier | 5/5 | 1/5 : ni ligne de flottaison, ni `100vh`, ni 4 options |
| Temps moyen, jetons moyens | 469 s, 122 724 | 301 s, 85 294 |

- Déclenchement : 20 requêtes (10 pour les skills, 10 quasi-ratés vers d'autres skills ou aucune), jugées deux fois
  par sous-agent sur les seules descriptions : 20/20 aux deux passes. Le script d'optimisation de skill-creator
  demande le CLI `claude`, absent du poste : la description n'a pas été optimisée par lui.
- Retours des exécutions, corrigés et testés (31 tests) : un label coupé passait pour sa case à cocher ; le contenu
  rogné par un débordement caché n'était pas vu ; un état de données ne se déclarait que par des clics (il se sert
  maintenant à sa propre adresse) ; le message disait « fait dépasser » pour un ajout sans effet ; une revue sans
  droit de modifier devait créer `ecrans.json` dans le projet (`--couche` documenté).
- Tessl (documentation publique, docs.tessl.io) : `tessl review run` note la skill sur 100 (validation, description,
  contenu, juges LLM) et `tessl eval run` joue des scénarios avec et sans skill, sur leurs serveurs ; CLI à installer
  (`winget install tessl.tessl`), connexion, envoi de la skill (privée au workspace par défaut). En plus de
  skill-creator : une note de rédaction, des répétitions (variance), plusieurs modèles, une revue de sécurité, un
  seuil pour la CI. Non lancé : installation et envoi attendent l'accord de l'auteur.

## Reste

- Le branchement du projet A sur les skills générales, dans le projet A (prompt 3), avec sa couche `ecrans.json`.
- La mesure de « À tester » à la prochaine recette d'un écran du projet A ; puis clore.
- Le profil bureau, le jour où un écran l'utilise.
- Remarques du projet A au branchement (0026), à trancher quand 0022 reprend :
  1. une action qui conclut une liste d'un écran à longueur variable tombe sous F1 dès que la
     liste s'allonge : la règle doit dire avec quelle longueur de liste on mesure ;
  2. une seule commande `servir` : un état servi par un autre jeu de données fictives ne se
     mesure pas ;
  3. une surcharge exige une fiche du registre, et la grille de charte du projet n'en a pas ;
  4. deux mesures quand le projet a son propre outil : dire laquelle fait foi.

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
- 2026-12-07, l'auteur du dépôt, à l'entretien du registre : pas de Tessl.
