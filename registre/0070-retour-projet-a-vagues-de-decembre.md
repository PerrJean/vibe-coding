# 0070 — Retour du projet A sur la 4.8 : vagues du 11 au 25 décembre

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `global` | `en cours` | | | `claude-opus-5-6` |

Suite de registre/0059. Lu le 2026-12-25 par la skill de dépôt prendre-en-compte :
`python outils/lire_projets.py --projet A`, main du projet A de `3b99d34` à `bd4447b`, 549 commits,
sans ligne « Attention ». Blocs de vague ajoutés : 4 ; constats : majeur 15, mineur 11 ; mesures pour
le modèle : 2. Lu à la demande de l'auteur alors que la vague tournait encore : une seconde lecture
suivra sa fin.

## Tri

### Bloc du 2026-12-11, vague de classement (4 constats, 1 mesure)

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| Majeur : trois et quatre tours de revue pour des tests de bord manquants, le code juste | 0084 et 0085, ×3,7 | 0054, E-95 | rien de plus : c'est 0054 |
| Commandes données à l'humain avec des emplacements `<…>`, collées telles quelles | 3 fois | aucune | E-108 ; avec le constat du bloc suivant |
| Un outil du projet en tout ou rien | 1 cas | aucune | rien : au projet |
| Session maître à 500 milliers de tokens de contexte en deux jours | 1 cas | règle « au-delà de 80 % de contexte » | rien : la règle existe |
| Mesure, tours de revue par chantier | 1, 2, 1, 3, 4, 3 pour deux estimés | 0054, 0058 | triée plus bas, « Référence de 0054 » |

### Bloc du 2026-12-11, mesure sur données réelles (2 constats)

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| Majeur : une quinzaine d'allers-retours pour une mesure d'une commande (chemin supposé, date déjà refusée, choix dicté sur une liste non vue) | une quinzaine | E-85 (voisin) | E-108 ; règle candidate, à la prochaine révision mensuelle : relire la fiche du geste, donner une commande remplie, d'une ligne |
| Commandes collées sans la variable de l'onglet précédent | 1 cas | aucune | même ligne, E-108 |

### Bloc du 2026-12-17, `CLAUDE.md` sous le budget (3 constats, 1 mesure)

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| Majeur : comprimer perdait des précisions, déplacer dans `.claude/rules/` avec `paths:` a tenu le budget | 1 137 → 400 mots, plus 345 chargés à la demande | 0061, « Sorti » | chantier 0073 |
| Règles absentes d'une session ouverte avant leur création ; motifs à préfixer par `**/` pour un worktree | essais du projet | aucune | chantier 0073 |
| Une règle resserrée perd sa portée par un seul mot | 3 règles affaiblies au premier tour, 0 perdue | aucune | chantier 0073 : relire contre le texte d'origine, par un agent neuf |
| Mesure 4.7, `CLAUDE.md` sous le budget | 400 mots (`wc -w`) | 0039, 0059 | rien : atteint |

### Bloc du 2026-12-17, efficience de la vague, complété jusqu'au 2026-12-22 (17 constats)

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| Majeur : une seule place au verrou du poste | trois vérifications en file, processeur à 23 % | E-100, 0061 | rien au code : le fichier `places` existe déjà ; chantier 0074 : dire quand passer à deux |
| Majeur : chaque fusion fait intégrer main par toutes les branches, donc une vérification et une CI chacune | 25 intégrations en décembre, 129 minutes | 0061, règle à l'essai | **contredit 0061** : chantier 0071 (Tranché) |
| Majeur : trois chantiers sur le même fichier, sans carte au lancement | 1 conflit, 2 changements de point de départ | 0008, 0061 | chantier 0074 : fichiers de chaque chantier et ordre de fusion dans le brief |
| Majeur : premier tour de revue en NE PASSE PAS, surtout pour des tests absents | 8 sur 8 | 0054, 0066 | 0054 complétée |
| Agent des tests qui écrit une version complète pour valider ses tests, puis la jette | 472 pour 170, 815 pour 266 | 0054, option C | 0054 complétée |
| Revue estimée à un tour | écart médian ×1,94 | 0058 | rien de plus : c'est 0058 |
| Majeur : quota de CI vide, et les crochets refusent toute fusion, réparation comprise | 1 803 minutes sur 2 000 le 17 décembre | aucune | chantier 0071 ; E-103 |
| CI annulée à son délai pendant l'installation du navigateur | 2 passages | aucune | chantier 0071 : navigateur en cache, ou délai à part |
| Hypothèse de la session maître transmise comme un fait | 1 cas, deux fois | « Ce que la donnée ne tranche pas est une question » | chantier 0074 : dire « mesuré » ou « supposé » dans un message aux sessions |
| Majeur : une CI par tour de revue | 233 envois pour 75 branches ; 47 tours (249 minutes), 86 commits intermédiaires (433) | 0043 | **revient sur 0043** : chantier 0071 (Tranché) |
| Majeur : coût de la CI d'un dépôt privé, invisible depuis ce dépôt public | 1 887 minutes du 1er au 17 décembre | aucune | chantier 0071 |
| Majeur : architecte non requis au cadrage, bloc déjà au-dessus de l'alerte de 80 % | 81 183 octets pour 100 000 ; chantier fini à 82 996 pour un plafond de 83 000, commentaires raccourcis | 0042, 0049, 0060 (« Reste ») | chantier 0072 ; E-104 |
| Majeur : documents de la session maître gardés sur sa branche jusqu'à la relève | 11 commits, une vingtaine de minutes d'attente pour l'auteur | 0061 | chantier 0074 ; E-107 |
| Majeur : doublure de test infidèle au navigateur | 1 défaut trouvé à la revue ; avec le suivant, 20 % de reprise | aucune | 0054 complétée ; E-105 |
| Majeur : spec muette sur un cas de la règle qu'elle réutilise | 1 défaut trouvé à la revue | aucune | 0054 complétée ; E-105 |
| Attente croisée, fusion annoncée sans être lancée | 1 cas | aucune | chantier 0074 : dire « lancée » ou « pas lancée » |
| Majeur : cas de bord balayés trop tard | cinq tours au lieu de deux, ×2,96 ; 1 440 cas en moins d'une minute, au quatrième tour | 0066, option B | 0066 complétée ; E-106 |

### Lu ailleurs

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| Fiches closes au-delà du double de leur estimé | 0085 ×3,71, 0088 ×4,18, 0092 ×2,06, 0098 ×2,01, 0100 ×3,76, 0103 ×4,38, 0105 ×3,91, 0112 ×3,74, 0116 ×2,96 | 0058, 0054 | 0058 complétée |
| Une mesure de chaîne quotidienne qui ne traverse ni changement de mois ni bascule | 0100 et 0103 du projet, même leçon | 0066 | 0066 complétée |
| `budget.mjs` de construire-ecran compte une action fixée en bas comme passant sous la ligne | 1 cas (registre/0111 du projet) | 0061, « Sorti » (même outil) | « Reste » |
| Idée de l'auteur : une CI seulement avant une installation | à trancher fin janvier, au projet | aucune | chantier 0071, à croiser |

## Référence de 0054

Le projet A a changé sa revue le 2026-12-18 (registre/0106 du projet) : chaque tour se juge par
`./verifier --fusion` sur le poste, plus par une CI. Ses modèles ont aussi changé en cours de route
(`claude-opus-5-6` apparaît à partir de 0110). Les douze chantiers de registre/0063 ne sont donc plus
une référence honnête pour 0054 et 0066.

Les onze chantiers de code clos depuis (0107 à 0112, 0114 à 0116, 0119, 0121 ; section « Revue » ou
« Clôture » de chaque fiche, `git show bd4447b:<fiche>`, médianes par `statistics.median`) :

| | 0107 | 0108 | 0109 | 0110 | 0111 | 0112 | 0114 | 0115 | 0116 | 0119 | 0121 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Tours de revue | 1 | 1 | 3 | 2 | 2 | 3 | 3 | 2 | 5 | 2 | 1 |
| PASSE au premier tour | oui | oui | non | non | non | non | non | non | non | non | non |
| Revue, milliers de tokens | 512 | 297 | 454 | 360 | 372 | 412 | 573 | 231 | 801 | 523 | 159 |

Médiane : 2 tours (3 dans registre/0063) ; 2 sur 11 passent au premier tour (2 sur 12) ; revue :
412 milliers de tokens en médiane, 30 % du total des onze (4 694 sur 15 892). Le premier tour refuse
toujours presque partout : 0054 garde son objet. Écart de coût médian des onze : ×1,35, trois au-delà
de ×1,5.

Réserve : du 2026-12-17 au 2027-01-01, le projet A est en mode poste, sans CI d'envoi (`fin=2027-01-01`
dans son `.githooks/mode-poste.txt`). Ces onze chantiers mesurent donc une revue sans aucune CI ; la règle
« une CI par branche » de registre/0106 du projet n'a pas encore tourné, elle commence en janvier.

## Seconde lecture, fin de vague du 25 décembre

Lu le 2026-12-26 : `python outils/lire_projets.py --projet A`, de `bd4447b` à `4995dac`, 66 commits, sans
ligne « Attention ». Blocs de vague ajoutés : 1 ; constats : majeur 2, mineur 2 ; mesures pour le modèle : 0.
Migrations : 6 dues, 6 non notées, 6 mesures non revenues, comme plus haut.

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| Majeur : la session à part intègre la principale avant « prêt », puis la session maître la réunit encore | une vérification complète de plus pour trois chantiers, une dizaine de minutes d'attente pour une fusion | 0071 (Tranché : une seule intégration) | chantier 0071 : dire qui intègre ; le projet propose la session maître seule, son bloc le demande au modèle |
| Majeur : deux chantiers parallèles ajoutent une ligne au même endroit d'une fonction du moteur | 1 conflit de code, invisible au premier essai de fusion | 0074 | chantier 0074 : au lancement, croiser aussi le moteur et les documents, pas les seuls écrans ; rejouer l'essai de fusion aux derniers commits |
| Même question posée par la session à part et par la session maître | 2 questions en double | aucune | chantier 0074 : une question reste dans la session qui la pose, la session maître y renvoie par un lien |
| Un sous-agent de tests écrit une sortie hors du projet, puis la déplace | 1 fichier | règle des fichiers temporaires de la configuration du poste | chantier 0054 : le brief de l'agent des tests donne le dossier des sorties, en chemin absolu |
| Lu ailleurs : fiche close au-delà du double de son estimé | 0122 ×2,23, revue en trois tours | 0058, 0054 | rien de plus |

Aucune suite à trancher : chacune rejoint un chantier déjà retenu.

### Huit chantiers de plus pour la référence de 0054

Sections « Revue » et « Clôture » de chaque fiche, `git show 4995dac:<fiche>`.

| | 0118 | 0122 | 0123 | 0124 | 0125 | 0126 | 0127 | 0128 |
|---|---|---|---|---|---|---|---|---|
| Tours de revue du code | 2 | 3 | 1 | 1 | 1 | 2 | 1 | 3 |
| PASSE au premier tour | non | non | non | non | non | non | oui | non |
| Revue, milliers de tokens | 179 | 493 | 275 | avec 0125 | 543 | 299 | 390 | 510 |

- Premier tour : 1 sur 8 ; avec les onze d'avant, 3 sur 19. C'est la mesure à suivre.
- Nombre de tours : à ne plus comparer seul. 0123, 0124 et 0125 se sont clos sur un NE PASSE PAS repris,
  sans second tour : le projet applique déjà, sans règle, une forme de l'option A de 0054, et l'étend à des
  défauts de code (0124, 0125), ce que l'option A refuse.
- Neuf refus : deux ne portent que sur des tests manquants, le code étant dit juste (0118, 0123) ; les sept
  autres comptent au moins un défaut. L'option A seule en aurait évité deux ; B et 0066 visent les autres.
- 0128 : le tour 2 trouve un double compte, comme le tour 1 : la famille de 0066.
- Revue : 2 689 milliers de tokens sur 8 281, 32 %.

### Mesures de 0061

- Casses révélées par une fusion voisine : aucune notée ; un conflit réglé avant la fusion, 0 branche de réparation.
- Attente du verrou : une dizaine de minutes pour une fusion (25 pour 0068).
- Interventions pour un envoi relayé, sessions au travail au plus, heures d'arrêt après la limite, réveils :
  non relevées, le bloc du projet n'en dit rien.

## Actions de migration

| Action | Statut lu | Mesure | Suite |
|---|---|---|---|
| M60-1 | non notée | non revenue | rien : le signal au démarrage la rappelle ; l'audit du projet (registre/0117) la réclame aussi |
| M62-1 | non notée | non revenue | rien : le signal la rappelle |
| M68-1 | non notée | non revenue | rien : le signal la rappelle |
| M68-2 | non notée | non revenue | rien : le signal la rappelle |
| M68-3 | non notée | non revenue | rien : le signal la rappelle |
| M61-1 | non notée | non revenue | attendre 0071 : le projet a écrit la règle inverse, retenue (Tranché) |

## Chantiers

Numéros réservés ; 0069 l'est déjà.

- **0071 — CI d'un dépôt privé et vérification sur le poste.** Tours de revue jugés dans le worktree, un
  envoi et une CI par branche, une seule intégration de la principale, au signal ; quota connu à
  l'ouverture d'un projet privé ; mode poste daté quand la CI ne peut plus tourner ; documents seuls et
  arbre identique sautés ; délai du navigateur. Repris de `ci_principale.sh` et `minutes-ci.mjs` du
  projet A. Touche les règles de 0043 et 0061. Plus de deux mécanismes : découpage au questionnaire.
- **0072 — L'architecte au cadrage.** Skills chantier et architecte : l'avis est dû aussi quand un bloc
  touché est déjà au-dessus de l'alerte de 80 % ; un dépassement en cours de chantier revient à la spec,
  jamais à un plafond relevé sans avis. Couvre le reporté de registre/0060. Mesure : sur cinq chantiers
  d'écran, plafonds relevés en cours de route, avis rendus avant le questionnaire.
- **0073 — Règles chargées à la demande.** Sections « Code » et « Tests » de `modele/CLAUDE.md` dans
  `.claude/rules/`, renvoi gardé ; guide de migration : budget pour tout le fichier, déplacer avant de
  comprimer, relecture contre l'original. Reprend trois points de registre/0061, « Sorti ».
- **0074 — Sessions parallèles, suite.** Fichiers et ordre de fusion dans le brief ; documents de la
  session maître fusionnés à chaque lot ; « lancée » ou « pas lancée », « mesuré » ou « supposé » ;
  quand passer à deux places. Après la mesure de 0061.
  Deux pistes ajoutées le 2026-12-26 sur le plafond de trois sessions (registre/0061, à l'essai), qui compte
  aujourd'hui une session de son lancement à son « prêt » : ne plus compter une session qui attend une réponse
  de l'auteur, car elle n'use pas la limite d'usage ; limiter à part les seules vérifications lourdes, par le
  verrou du poste. Avant d'ouvrir une seconde place, mesurer : processeur relevé une fois à 10 % pendant les
  bancs de 0071, sous Windows, où le temps part dans le lancement de petits programmes.
  Piste ajoutée le 2026-12-28, retour du projet D (registre/0081) : un chantier interrompu ne se voit pas depuis la
  branche principale ; un statut « interrompu » sur sa fiche, avec sa branche, porté par la voie normale.

Numéros réservés le 2026-12-26, à la clôture de registre/0071 (son « Reste » dit le contenu) :

- **0075** — Mode poste daté, refus de quota reconnu, compteur de minutes.
- **0076** — CI raccourcie, après janvier.
- **0077** — Fiche `defaut` : une correction de texte ou de message se cherche à tous ses endroits avant le
  tour suivant ; la revue s'estime à plus d'un tour (à croiser avec registre/0058).

Ordre proposé : 0054 avec 0066, puis 0071, 0072, 0058, 0073, 0057, 0074 ; 0069 passe devant si un projet
s'ouvre. Un seul chantier à la fois (E-100). La skill étant reliée à `~/.claude`, chaque fusion attend la
fin de la vague du projet A.

## Reste

- `budget.mjs` de construire-ecran : action fixée en bas comptée à tort, avec le dossier servi non
  vérifié (registre/0061, « Sorti ») : une fiche `defaut` au prochain chantier qui touche la skill.
- Mesures de 0061 au projet A : relevées en partie (« Seconde lecture ») ; le reste à la vague suivante.

## Tranché

- 2026-12-25, l'auteur, au questionnaire de cette fiche : « Question par question ». Premier chantier, une
  fois la vague du projet A finie : « 0054 avec 0066 ». Direction de 0071 : non tranchée, l'auteur demande
  les scénarios avec avantages et inconvénients (« j'ai l'impression que c'est un sujet récurrent de faire
  un choix équilibré entre temps, qualité et cout token »).
- 2026-12-25, l'auteur, après comparaison de quatre voies (règle actuelle, une CI par branche, poste seul,
  selon le dépôt) : « oui, une CI par branche pour 0071 », pour tous les projets. Revue jugée sur le poste,
  une intégration de la principale juste avant l'envoi, une CI avant « prêt » ; une fusion dont l'arbre
  diffère du commit vert se revérifie sur le poste. Le poste seul reste le secours quand le quota est vide.
  Contexte donné par l'auteur : il est seul sur ses projets ; le risque entre branches vient des sessions
  parallèles, une session seule se réduit à une branche, une CI, une fusion.
- 2026-12-26, l'auteur : « ok ajoute ces deux pistes à 0074 » (plafond de sessions, « Chantiers »). Pistes à
  étudier, pas encore des règles : le plafond de trois reste tel quel d'ici là.
