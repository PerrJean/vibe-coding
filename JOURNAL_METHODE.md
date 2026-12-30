# Journal de méthode

Ce que ce dépôt apprend des projets qu'il outille : ce qu'il a lu de leurs journaux, les leçons,
les fiches ouvertes, les correctifs livrés et leur mesure. Une section par vague de ce dépôt, la
plus récente en bas : le récit, puis le bloc de vague. Les projets sont désignés par une lettre
(projet A, B…) ; aucun nom, aucun chemin, aucune donnée de personne n'y entre.

Le bloc de vague de ce dépôt reprend celui des projets (constats, fiches closes, vérification,
allers-retours, signaux) et y ajoute quatre lignes : ce qui a été lu, les leçons, les fiches
ouvertes, les correctifs livrés avec leur mesure. Chaque chiffre sort d'une commande, citée.

## Vagues

### 2026-12-08 — Lecture des journaux des projets : l'outil, puis la première lecture du projet A (session à part)

- Méthode : la lecture des journaux des projets était tranchée (registre/0029, pas de boîte de
  réception commune) mais sans outil. `outils/lire_projets.py` rend, pour chaque projet de la
  liste locale, ce qui a changé depuis le dernier commit lu, dans les seuls fichiers déclarés,
  en ne lisant que les objets git du projet. Il a d'abord été essayé sur deux dépôts jetables,
  puis sur le projet A.
- Lecture du projet A, du 2026-12-07 au 2026-12-08 : les constats de cette période étaient déjà
  arrivés par le retour du 2026-12-08 (registre/0027 à 0031). Ce qui reste : les coûts des fiches
  sont rares, aucun bloc de vague n'existe encore, et un défaut déjà connu revient (les sessions
  cloud ne peuvent pas jouer `./verifier`, registre/0016).
- Erreurs relevées : la première question sur ce journal a été mal posée, l'auteur l'a lue comme
  une question sur le journal du projet A ; reposée avec le fait vérifié (aucun journal ici).
  Sous Windows, les fichiers d'un projet en fins de ligne CRLF doublaient les lignes de la sortie,
  vu par le test et corrigé dans l'outil.

#### Bloc de vague
- Lu : projet A, du 2026-12-07 au 2026-12-08, 59 commits ; journal 152 lignes ajoutées, registre
  6 fiches changées, passation 1 « À savoir », idées 10 lignes (`python outils/lire_projets.py
  --depuis-date "2026-12-07 00:00"`).
- Constats :
  - mineur | mesure des coûts | des 3 fiches nouvelles closes du projet A, une seule porte
    estimé et réel (×1,63) ; 2 fiches closes reçoivent `n.m.` (même commande) | coût relevé
    après coup, ou pas | le bloc de vague demande les coûts des fiches closes | aucun
- Leçons : sans bloc de vague, la lecture ne compte rien (0 bloc, 0 constat compté) : les
  constats restent dans le récit et se relisent à la main. Le premier bloc du projet A viendra
  à sa prochaine vague.
- Fiches ouvertes : 0016 (sessions cloud sans `./verifier`, revu dans le projet A), 0029.
- Correctifs livrés : l'outil de lecture (0029, point 7). Mesure : lecture du projet A en 1,4 s ;
  aucune écriture dans son `.git` (946 fichiers, date de modification la plus récente identique
  avant et après) ; test sur deux dépôts jetables, 0 échec en 3,7 s.
- Fiches closes : aucune.
- Vérification : test de l'outil 3,7 s ; CI de la branche citée dans le message « prêt ».
- Allers-retours avec l'auteur : lieu du journal de ce dépôt ×2.
- Signaux atteints : aucun.

### 2026-12-08 — Vague de la session maître : vérification, coût des chantiers, retours du projet A

- Méthode : une session maître a coordonné des sessions à part (0033, 0034, 0035, 0030,
  0031, 0024) et mené elle-même 0018 (a) par sous-agents ; chaque branche fusionnée par
  `git merge --no-ff` après relecture du diff et CI verte. Les retours du projet A sont arrivés
  par messages collés par l'auteur, pas par `outils/lire_projets.py`.
- Retours du projet A : budget d'écran muet par lien (construire-ecran 1.3), installation qui
  rejouait la suite complète (0035), coût des chantiers sous-évalué de moitié ou plus quand seuls
  les sous-agents comptaient (0034), tests lents et verrou disputé (0033).
- Erreurs relevées : 0018 (a) a remplacé un contrôle complet sans dire ce qu'il garantissait,
  quatre revues NE PASSE PAS (E-78) ; 0033 a mené cinq mécanismes d'un bloc, en 22 commits ;
  le dépôt compte 7 CI rouges sur la journée ; une fiche close avant son essai (0030), rouverte.

#### Bloc de vague
- Lu : projet A, par ses retours collés (constats 1 à 8 du 2026-12-08) ; `outils/lire_projets.py`
  non lancé, à la demande de l'auteur.
- Constats :
  - majeur | vérification | 0018 (a) : coût 1661 pour 90 estimés, ×18,46, sous-agents seuls
    (`registre/0018`, somme des compteurs du harnais) | contrôle remplacé sans liste
    d'équivalence, trois mécanismes d'un bloc | skill chantier 1.4, à l'essai (0036) | aucun
  - majeur | vérification | 0033 : 22 commits sur sa branche (`git rev-list --count
    --no-merges main..origin/chantier/0033`, avant fusion), 1 936 998 tokens en sous-agents |
    cinq mécanismes d'un bloc, défauts propres à la CI vus seulement en CI | cas d'essai de
    0036 | garde-fou : un tour de revue de plus, puis fiche à part (non déclenché)
  - mineur | mesure des coûts | 0025 recomptée de 543 à 668 en comptant sa session | la
    convention ne disait pas quels compteurs | `outils/cout_chantier.py` (0034) | aucun
- Fiches closes : 0018 (a), estimé 90, réel 1661 partiel (session maître non comptée, hors écart
  médian) ; 0025, estimé 50, réel 668 (recompte de 0034), ×13,36.
- Vérification et CI : 18 fusions dans main ce jour (`git log --merges --first-parent
  --since=2026-12-08T00:00 main`) ; `verifier-depot` 55 passages dont 7 rouges,
  `verifier-macos` 10 dont 0 rouge (`gh run list --created 2026-12-08`).
- Allers-retours : partie (b) de 0018 inscrite puis sortie vers 0033 ; fiche 0030 close puis
  rouverte jusqu'à son essai.
- Leçons : un contrôle allégé se spécifie par ce qu'il garantissait ; un chantier de plus de
  deux mécanismes se découpe avant le code ; un coût de chantier compte la session qui le mène.
- Fiches ouvertes : 0036 (en cours jusqu'à son essai).
- Correctifs livrés : `./verifier --plage` et crochets légers (0018 a) ; niveaux de
  vérification et verrou du poste (0033) ; relevé du coût (0034) ; skill chantier 1.4 et 1.5 ;
  skill architecte (0030) ; construire-ecran 1.3. Mesure : à l'essai au projet A, après sa
  migration.

### 2026-12-10 — Vague de la session maître : retours d'usage (Insights, /doctor), 0055 et 0056

- Méthode : l'auteur a collé le rapport d'usage Insights (sessions du 2026-12-04 au 2026-12-10) et
  un rapport /doctor ; la session maître les a confrontés au dépôt, a ouvert 0054 à 0056, mené
  0055 elle-même (texte seul) et lancé 0056 en session à part ; chaque branche fusionnée par
  `git merge --no-ff` après CI verte. 0056 a été la première session à dire « prêt » sur une CI
  terminée, la règle de 0055 fusionnée pendant qu'elle tournait.
- Retours : cassures trouvées seulement par la revue (0054) ; « prêt » sur une CI en cours (0055) ;
  un crochet de l'application contourné par PowerShell, sur demande (0056) ; extensions
  inutilisées et sous-agents tous sur Opus (/doctor : superpowers coupée par l'auteur, modèle
  d'exécution Sonnet déclaré) ; coût des chantiers par sous-agent sous-estimé (projet A, 0058).

#### Bloc de vague
- Lu : rapport Insights et rapport /doctor, collés par l'auteur ; un retour du projet A collé
  (0058) ; `outils/lire_projets.py` non lancé.
- Constats :
  - majeur | revue | cassures vues seulement par le relecteur, friction la plus fréquente du
    rapport (comptes estimés par un modèle) | l'agent des tests ne casse pas le code | 0054,
    ouverte | aucun
  - majeur | sessions parallèles | « prêt » sur une CI en cours | la skill demandait le numéro de
    la CI, pas son résultat | skill chantier 1.12 (0055) | aucun
  - majeur | crochets | refus de la garde de worktree contourné par PowerShell (E-92) | la règle
    ne visait que `--no-verify` | G-15 (0056) | aucun
  - majeur | estimation | 0055 ×3,15, 0056 ×5,1 ; projet A ×2,65 à ×5,38 sur six chantiers |
    coût fixe des sous-agents et tours de revue non comptés | 0058, ouverte | aucun
- Fiches closes : 0055, estimé 60, réel 189 partiel (session maître, hors écart médian) ; 0056,
  estimé 60, réel 306, ×5,1 (registre/0055, registre/0056).
- Vérification et CI : 3 fusions dans main ce jour (`git log --merges --first-parent
  --since=2026-12-10T00:00 main`) ; `verifier-depot` 9 passages, 9 verts (`gh run list
  --workflow verifier-depot.yml --created 2026-12-10`), avant cette passation.
- Allers-retours : spec de 0055 reprise sur 8 points avant validation ; 0056 tranchée question
  par question.
- Leçons : un « prêt » vaut ce que vaut sa CI ; un refus de crochet ne se contourne pas, même sur
  demande ; une estimation qui ne compte pas les sous-agents ni les tours de revue sous-estime
  d'un facteur trois.
- Fiches ouvertes : 0054 (après quelques chantiers sous Sonnet), 0057, 0058.
- Correctifs livrés : skill chantier 1.12 (0055) ; G-15 dans `global/CLAUDE.md` (0056), reportée
  dans la configuration du poste. Mesure : à la vague suivante (« prêt » sur CI non terminée,
  contournements après refus).

### 2026-12-18 au 2026-12-20 — Vague de la nouvelle session maître : 0061, ce qui coûte en sessions parallèles

- Méthode : reprise par une nouvelle discussion maître pendant que 0068 finissait ; 0068 fusionnée par
  l'ancienne (ec089a4), puis le lot de méthode tranché : 0061 réduite à ce qui coûte, écrite ici,
  menée en session à part, fusionnée au « go » de l'auteur, après une attente de la vague du projet A.
- Retours : 0068 annoncée finie alors que les corrections de sa revue 2 n'étaient pas committées ;
  l'auteur a choisi de ne pas fusionner une skill reliée à `~/.claude` pendant une vague d'un autre
  projet ; 0066 écrite au questionnaire de cette passation.

#### Bloc de vague
- Lu : PASSATION.md, registre/0059 (« Chantiers »), ECHECS.md (E-94, E-100, E-101), registre/0060 et
  0068 (« Clôture ») ; `outils/lire_projets.py` non lancé (projet A en vague).
- Constats :
  - mineur | sessions parallèles | une session annoncée finie avait encore 10 fichiers non committés
    et un banc en cours | l'annonce venait d'ailleurs que de son « prêt » | aucune : un « prêt » sur CI
    terminée (0055) l'aurait dit | aucun
  - mineur | crochets | la garde de worktree refuse git et l'écriture sur le dossier principal depuis
    un worktree | voulu | fusion sur main détachée dans le worktree, envoi `HEAD:main` | aucun
  - majeur | sessions parallèles | au « prêt » de 0061, le projet A avait 3 sessions au travail ou en
    attente (liste des sessions) : le plafond de 0061 était déjà atteint | E-100 | 0061 | aucun
  - mineur | worktree | dossier d'un worktree retenu par sa session encore ouverte (Permission denied)
    | processus vivant | archivage, puis suppression | aucun
- Fiches closes : 0061, estimé 570, réel 418, ×0,73 ; 0068, estimé 702, réel 2271, ×3,24 ; écart
  médian ×1,20 (`python -I modele/outils/cout_chantier.py --ecart registre`).
- Vérification et CI : 4 fusions dans main depuis le 2026-12-18 (`git log --merges --first-parent
  --since=2026-12-18T00:00 origin/main`) ; `verifier-depot` 13 passages, 13 verts (`gh run list
  --workflow verifier-depot.yml --created '>=2026-12-18'`), avant cette passation.
- Allers-retours : lot tranché en une réponse ; questionnaire de 0061 répondu question par question,
  options recommandées ; fusion repoussée une fois ; passation question par question.
- Leçons : une skill reliée au poste change tous les projets à la fusion ; la fusion attend la fin de
  leur vague. Le plafond de sessions se lit sur tout le poste, pas sur le seul projet.
- Fiches ouvertes : 0054 et 0066 (un chantier, après le cinquième chantier du projet A sous son
  nouveau `CLAUDE.md`), 0057, 0058.
- Correctifs livrés : skill chantier 1.14, quatre règles à l'essai (0061) ; G-17 complétée, reportée
  dans la configuration du poste. Mesure : à la vague suivante (envois relayés, casses après fusion,
  sessions au travail au plus, heures d'arrêt après la limite).

### 2026-12-25 — Retour du projet A, vagues du 11 au 25 décembre (session unique)

- Méthode : lecture par la skill prendre-en-compte pendant que la vague du projet A tournait encore, à la
  demande de l'auteur ; tri en une fiche (registre/0070), sans toucher aux skills.
- Retours : l'auteur a demandé les avantages et inconvénients de chaque voie avant de trancher 0071, et si
  les branches ont un enjeu quand on est seul : oui, par les sessions parallèles.

#### Bloc de vague
- Lu : projet A de `3b99d34` à `bd4447b`, 549 commits, 4 blocs de vague, 26 constats, 2 mesures
  (`python outils/lire_projets.py --projet A`).
- Constats :
  - majeur | sessions parallèles | deux règles du modèle (0043, 0061) contredites par le projet A, faute de
    minutes de CI | ce dépôt est public, il n'en voit pas le coût | 0071 | aucun
  - mineur | questionnaire | la question sur 0071 présentait « une CI par branche » comme déjà appliquée par
    le projet A, alors qu'il tourne sans CI d'envoi depuis le 17 décembre ; corrigé avant la réponse
    | règle écrite prise pour une règle jouée | vérifier l'usage réel avant de poser la question | aucun
  - mineur | questionnaire | trois options sans tableau temps, qualité, minutes, tokens : l'auteur n'a pas pu
    trancher | arbitrage récurrent, jamais présenté sous la même forme | proposé à l'auteur : ces colonnes
    dans tout questionnaire de méthode, sans réponse encore | aucun
- Fiches closes : aucune.
- Vérification et CI : garde `--disque` code 0 ; CI de la branche en cours à l'écriture.
- Allers-retours : un questionnaire de trois questions, deux échanges de plus pour 0071.
- Leçons : la référence de 0054 a changé avant son lancement (revue sans CI, modèles nouveaux) : une mesure
  attendue longtemps se compare à une référence relevée juste avant.
- Fiches ouvertes : 0070 ; numéros réservés 0071 à 0074 ; 0054, 0058 et 0066 complétées.
- Correctifs livrés : aucun.

### 2026-12-26 — Projet A, fin de la vague du 25 décembre (session maître)

- Méthode : seconde lecture au signal de la session maître du projet A ; tri ajouté à registre/0070.

#### Bloc de vague
- Lu : projet A de `bd4447b` à `4995dac`, 66 commits, 1 bloc de vague, 4 constats, 0 mesure
  (`python outils/lire_projets.py --projet A`).
- Constats : aucun nouveau pour ce dépôt.
- Fiches closes : aucune.
- Vérification et CI : garde `--disque` code 0 ; CI de la branche non relevée à l'écriture.
- Allers-retours : aucun, chaque suite rejoint un chantier retenu.
- Leçons : le nombre de tours de revue baisse aussi quand un chantier se clôt sur un refus repris sans
  relecture ; seul le taux de PASSE au premier tour reste comparable (3 sur 19).
- Fiches ouvertes : 0054 complétée ; 0054 et 0066 partent en un chantier.
- Correctifs livrés : aucun.

### 2026-12-26 — Revue et CI : 0054 avec 0066, puis 0071 (session maître)

- Méthode : deux chantiers à la suite, chacun en session à part, relus et fusionnés ici.
- Retours : l'auteur a demandé pourquoi le poste serait « surchargé » alors qu'une seule tâche tournait, puis
  pourquoi un chantier modeste durait autant. Les deux questions ont montré la vraie cause.

#### Bloc de vague
- Lu : rien de nouveau ; projet A non lu depuis `4995dac`.
- Constats :
  - majeur | durée | 0071 : code écrit en 34 minutes, puis plus de trois heures de bancs ; `tester_crochets.sh`,
    1 414 s sous Windows, 55 s en CI, même commit (registre/0071) | bancs entiers joués sur le poste, alors que
    la CI d'un dépôt public est gratuite | dépôt public : un tour se juge sur la CI | skill chantier 1.16, E-109
  - majeur | revue | 0071 : quatre tours, dont deux sur un même conseil répété ; ×2,88 (registre/0071)
    | correction faite à un endroit sur deux | 0077, avec 0058 | aucun
  - mineur | session maître | l'explication « poste surchargé » d'une session à part relayée telle quelle à
    l'auteur ; processeur à 10 %, et un banc n'avait pas abouti, faute du verrou | rapport pris pour un fait
    | lire les sorties avant de relayer une cause ; à verser à 0074 (« mesuré » ou « supposé ») | aucun
  - mineur | session maître | dossier de travail d'une session à part retiré : l'application venait de lui
    réattribuer celui d'une session archivée ; recréé, rien perdu | liste des worktrees lue avant l'archivage,
    pas après | la relire, branche comprise, juste avant tout retrait ; à verser à 0074 | aucun
- Fiches closes : 0054 et 0066 (652 pour 500, ×1,30), 0071 (1 972 pour 684, ×2,88).
- Vérification et CI : verifier-depot verte sur 9ae3e76 (51984319479) et e8cac7d (51984766613).
- Allers-retours : un questionnaire par chantier, l'exception publique, le quatrième tour de 0071, l'accord de
  fusion pendant une vague du projet A, deux questions en fin de vague.
- Leçons : un temps d'exécution se mesure des deux côtés, poste et CI, avant de choisir où se juge un tour.
- Fiches ouvertes : 0077 ; numéros réservés 0072 à 0076.
- Correctifs livrés : skill chantier 1.15 puis 1.16, ouverture-projet 2.2, crochet de fusion du modèle. Mesure :
  `M54-1` dès maintenant, `M71-1` et `M71-2` à partir de janvier, au projet A.

### 2026-12-26 — 0077 avec 0058 : corriger à tous les endroits, estimer par rôle (session unique, puis maître)

- Menée le même jour que 0054 et 0071, sur décision de l'auteur : une estimation par rôle lue dans les fiches
  closes, un défaut de texte cherché partout, une fusion publique jugée en CI. Session devenue maître en route.
- Le code est passé au premier tour ; une seule puce de règle, la fusion, en a pris cinq.

#### Bloc de vague
- Lu : rien de nouveau ; projet A non lu depuis `4995dac`.
- Constats :
  - majeur | revue | 0058 : cinq tours pour deux estimés, 537 pour 250 (registre/0058) | geste joué sur trop peu
    d'états, puis un cas ajouté hors spec entre deux tours | 0078 | aucun
  - mineur | estimation | 0058 : hors revue, 853 pour 850 estimés par rôle (registre/0058, « Clôture ») | médianes
    par rôle | garder, mesurer sur cinq chantiers | `--ecart` par méthode
- Fiches closes : 0058 et 0077 (1 390 pour 1 100, ×1,26).
- Vérification et CI : verifier-depot verte sur 388767e (51998613779).
- Allers-retours : deux questionnaires de cadrage, deux questions après un refus de revue, l'accord de fusion.
- Leçons : un geste de règle se joue sur tous ses états avant la première revue ; entre deux tours, rien de plus que
  la liste des problèmes.
- Fiches ouvertes : 0078 ; numéros réservés 0072 à 0076.
- Correctifs livrés : skill chantier 1.17, `--ecart` par méthode. Mesure : `M58-1`, `M77-1`, au projet A.

### 2026-12-26 — 0072 : l'architecte au cadrage (session à part, nouvelle session maître)

- L'auteur ouvre une nouvelle discussion maître et lance 0072 ; la session du chantier 0077 lui passe le rôle.
- Chantier de texte seul, quatre skills : l'avis d'architecte est dû dès 80 % du plafond le plus serré, avant le code.

#### Bloc de vague
- Lu : rien de nouveau ; projet A non lu depuis `4995dac`.
- Constats :
  - majeur | architecture | cinq chantiers d'écran du projet A : aucun avis, un plafond relevé, carte à 0 % là où le
    contrôle du projet dépassait 80 % (registre/0072) | cas d'appel fondés sur un seuil déjà franchi | avis dès
    l'alerte, mesuré par le contrôle du projet | skills chantier 1.18, architecte 1.3
  - mineur | questionnaire | une question de 0072 citait un rythme de croissance faux ; dit à l'auteur, projection
    refaite (registre/0072, « Tranché ») | chiffre non vérifié avant la question | à verser à 0074 (« mesuré » ou
    « supposé ») | aucun
  - mineur | estimation | 0072 : revue 187 pour 100 (registre/0072, « Clôture ») | médiane d'un chantier prise pour
    deux tours | 0079 | aucun
- Fiches closes : 0072 (551 pour 400, ×1,38).
- Vérification et CI : verifier-depot verte sur dc9a5b1 (52002604404).
- Allers-retours : un questionnaire de cadrage, l'accord de fusion pendant un chantier du projet A.
- Leçons : l'auteur préfère prévenir à corriger ; un seuil se regarde avec l'ajout prévu, pas avec l'état présent.
- Fiches ouvertes : 0079 ; numéros réservés 0073 à 0076.
- Correctifs livrés : skills chantier 1.18, architecte 1.3, construire-ecran 1.5, passation 4.13. Mesure : `M72-1`,
  au projet A.

### 2026-12-28 — 0073, 0078 et 0079 : règles à la demande, revue tenue et mieux estimée (deux sessions à part)

- L'auteur demande les trois en même temps : 0078 et 0079, sur la même skill, dans une seule session ; 0073 à côté.
- Fichiers réservés à chaque session et numéros d'échec donnés dans les briefs ; 0078 et 0079 fusionnés d'abord, 0073 a
  intégré la principale une seule fois.

#### Bloc de vague
- Lu : rien de nouveau ; projet A non lu depuis `4995dac`.
- Constats :
  - majeur | règles | une règle à `paths:` arrive après l'écriture d'un fichier neuf (registre/0073, « Mesuré ») |
    fonctionnement de l'outil | une ligne du socle fait lire les règles avant | modèle, `M73-1`
  - majeur | outillage | l'estampille aurait rendu ces règles permanentes, en silence (registre/0073) | tampon posé avant
    l'en-tête | essayer avant de déplacer | `estampiller_modele.py`
  - mineur | lecture des projets | des interdits hors de vue de l'outil (registre/0073, « Reste ») | sources non lues |
    0080 | aucun
  - mineur | revue | 0073 : trois tours pour deux estimés, 484 pour 250 (registre/0073, « Clôture ») | estimée avant 0079 |
    revue par tour | skill chantier 1.19
- Fiches closes : 0078 (332 pour 280, ×1,19), 0079 (545 pour 465, ×1,17), 0073 (1 273 pour 880, ×1,45).
- Vérification et CI : verifier-depot verte sur 8723988 (52263667649) et sur f6da2f7 (52267598823).
- Allers-retours : les questionnaires des deux sessions, une question après un tour de revue de 0073, deux accords de fusion.
- Leçons : deux chantiers côte à côte tiennent quand les fichiers sont partagés d'avance ; les seuls conflits ont porté sur
  `CHANGELOG.md` et `ECHECS.md`, où chacun ajoute au même endroit.
- Fiches ouvertes : 0080 ; numéros réservés 0074 à 0076.
- Correctifs livrés : skills chantier 1.19, ouverture-projet 2.3, verification-prealable 1.3, architecte 1.4, `--ecart` par
  tour, règles à la demande au modèle. Mesure : `M73-1`, `M77-1`, `M58-1`, `M79-1`, au projet A.

### 2026-12-28 — 0069, 0074, 0080 à 0085 et 0057 : projet D lu, sessions parallèles, lecture des projets

- Le projet D, qui n'a pas copié le modèle, est inscrit et lu (0081) ; il donne 0082, 0083 et 0084. Suivent 0074, 0085 né de
  sa mesure, puis 0080 avec 0057 et 0069, à la demande de l'auteur.
- 0082 et 0084, textes courts, menés par la session maître ; les cinq autres en session à part, deux à la fois au plus.
- L'auteur fait mesurer le verrou du poste au lieu d'en débattre : une, deux, puis trois places (registre/0074).

#### Bloc de vague
- Lu : projet D, de `efcdf92` à `e2d9c8a` (registre/0081) ; projet A non lu depuis `4995dac`.
- Constats :
  - majeur | migration | projet sans copie du modèle : 11 actions écartées sur 20, classées à la main (registre/0081) |
    guide écrit pour des fichiers copiés | dire le service rendu et le cas sans objet | guide de migration, 0082
  - majeur | règles communes | un second poste sans l'interdit de contourner un crochet (registre/0083) | fichier copié, pas
    relié | nommer ce qui manque | `global/regles_poste.py`
  - majeur | lecture des projets | des refus `Read(...)` lus mais sans effet, trouvés en relisant la spec, aucun fichier lu à
    tort (registre/0080) | formes non essayées | contrôle de masse | `outils/lecture_projet.py`
  - mineur | fusions | 28 fusions sur 142 en conflit, 22 sur le CHANGELOG (registre/0085) | chacun ajoute au même endroit |
    union sur ce seul fichier, les tables en sortant fausses | `.gitattributes`
  - mineur | revue | 0082 : le second refus est né d'une remarque mineure reprise au tour 1 (registre/0082) | texte ajouté
    sans relire la règle voisine | reprendre une remarque mineure seulement si elle ne crée pas de cas | aucun
  - mineur | revue | 0080 : trois refus sur trois tours, 1 796 pour 1 200 (registre/0080) | suivi de liens écrit cas par cas |
    un seul suivi de chemin au tour 2, limite acceptée au tour 3 | aucun
  - mineur | session maître | croisement de 0082 et 0074 annoncé à l'auteur sur le CHANGELOG seul, puis corrigé : le guide de
    migration aussi | annoncé avant la spec | lister les fichiers après la spec | skill chantier 1.21, consigne
- Fiches closes : 0084 (205 pour 250, ×0,82), 0083 (1 003 pour 1 080, ×0,93), 0082 (571 pour 400, ×1,43), 0074 (583 pour 595,
  ×0,98), 0085 (389 pour 400, ×0,97), 0080 avec 0057 (1 796 pour 1 200, ×1,50), 0069 (345 pour 400, ×0,86) ; 0081, tri.
- Vérification et CI : verifier-depot verte à chaque fusion, la dernière sur 098567d (52358960657).
- Allers-retours : un questionnaire par chantier, posé dans sa session ; aucune question posée deux fois.
- Leçons : une session finie passe devant une session en revue, même prévue après elle ; un dossier de travail laissé par une
  session archivée a servi aux deux suivantes, ne pas le retirer.
- Fiches ouvertes : aucune de cette vague ; numéros réservés 0075 et 0076.
- Correctifs livrés : skills chantier 1.21, passation 4.15, ouverture-projet 2.5, prendre-en-compte 1.2. Mesures : `M74-1` et
  `M69-1`, aux projets ; 0082, à la prochaine migration sans copie.

### 2026-12-30 — Première révision mensuelle (0086) et retours du projet A (0087) (session maître)

- Méthode : question de l'auteur, « les mesures de suivi et de pilotage sont-elles trop lourdes au vu du gain ? » ; relevés ici, révision en
  session à part, tri du projet A ici pendant ce temps.
- Retours : l'auteur explique les coûts du projet A par des specs validées sans prendre le temps de les relire ; il refuse 0088. Il refuse
  aussi un plafond pour ce dépôt : c'est le gain espéré sur le temps long qui décide (registre/0086, Tranché).

#### Bloc de vague
- Lu : projet A de `4995dac` à `afc7e1c`, 158 commits, 2 blocs de vague, 8 constats, 1 mesure (registre/0087).
- Constats :
  - majeur | méthode | 14 mesures promises sur 15 non revenues du projet A ; ce dépôt prend 24 % des tokens du poste du 8 au 29 décembre
    (registre/0086) | mesures demandées sans décision au bout | deux mesures gardées ; gain espéré chiffré avant tout chantier de méthode |
    `DISCIPLINE-DES-REGLES.md`, guide de migration, E-130
  - majeur | skill chantier | 8 321 mots lus à chaque chantier (registre/0086) | règles ajoutées sans sortie | un cœur et deux annexes |
    skill chantier 2.0
  - mineur | session maître | question posée sur « six problèmes majeurs », cinq en réalité, corrigé après la réponse | compte fait de mémoire |
    la règle existe : tout chiffre sort d'une commande | aucun
  - mineur | session maître | contenu de 0076 dit « non défini », alors que registre/0071 le décrit, corrigé ensuite | répondu avant d'avoir
    cherché | la règle existe : chercher dans le registre avant de répondre | aucun
- Fiches closes : 0086 (692 pour 530, ×1,31) ; 0087, tri.
- Vérification et CI : verifier-depot verte sur f32f8bb (52714731492), 51dbb56 (52715123048) et 35ec7f7 (52716266088).
- Allers-retours : un questionnaire dans 0086, une question pour 0087, une pour la fusion de 0086 pendant un chantier du projet A.
- Leçons : le suivi seul (fiches, journal, passation) coûte peu, 7 à 14 % des tokens ; ce sont les chantiers de méthode qui pèsent.
- Fiches ouvertes : aucune ; 0088 refusé ; numéros réservés 0075 et 0076.
- Correctifs livrés : skill chantier 2.0, à essayer au prochain chantier du projet A. Mesures : `M71-1` et `M73-1`, seules gardées.

### 2026-12-30 — Première lecture du projet E (0088) (session unique)

- Méthode : inscription du projet E à la liste locale, lecture, tri en une fiche, un questionnaire.
- Retours : l'auteur choisit une lettre non prise, puis demande à quel projet répond une lettre du registre et où le retrouver.

#### Bloc de vague
- Lu : projet E de `593d330` à `bf436e3`, 23 commits, 3 blocs de vague, 5 constats, 0 mesure (registre/0088).
- Constats :
  - mineur | inscription d'un projet | `--depuis-date` du jour même part de la tête, 23 commits sautés sans `00:00` (registre/0088) |
    git complète une date sans heure par l'heure courante | une date sans heure vaut minuit | E-133, chantier 0089
  - mineur | inscription d'un projet | une lettre déjà prise au registre allait être redonnée, lettre imposée à l'appel (registre/0088) |
    une clé de la liste n'est pas une lettre seule | arrêter l'inscription dans ce cas | E-133, chantier 0089
  - mineur | liste des projets lus | deux projets de lettres A à E sur cinq sont dans la liste de ce poste, les autres retrouvés par les
    commits et les chiffres cités au registre | la liste est locale à chaque poste | aucun remède décidé | aucun
- Fiches closes : 0088, tri.
- Vérification et CI : verifier-depot verte sur 8431d59 (52775750230) et ec63810 (52776255790).
- Allers-retours : un questionnaire de deux questions, une question sur la lettre, une confirmation avant lecture.
- Leçons : la première migration sans copie coûte 246 milliers de tokens contre 814 au projet D, à périmètre plus petit (registre/0088).
- Fiches ouvertes : 0089, réservé ; numéros réservés 0075 et 0076.
- Correctifs livrés : aucun. Mesure revenue : celle de 0082.

### 2026-12-30 — Première lecture du journal du projet B (0090) (session unique)

- Méthode : le projet B a migré de 4.1 à 4.8 et créé son journal ; lu le jour même, dans la session qui avait lu le projet E.
- Retours : l'auteur demande qu'aucun nom de personne ni d'organisation ne soit repris, et choisit la lecture du journal seul.

#### Bloc de vague
- Lu : projet B de `0f143ad` à `756a5b4`, 3 commits, 1 bloc de vague, 9 constats, 0 mesure (registre/0090).
- Constats :
  - mineur | versions | 21 fichiers de `modele/` diffèrent de la 4.8 publiée sous le même tampon (registre/0090) | aucune étiquette à la
    publication | une étiquette par version | `v4.8`, guide de migration, rappel du script, E-134
- Fiches closes : 0090, tri.
- Vérification et CI : verifier-depot verte sur 4dc53fe (52796257071), dernière terminée.
- Allers-retours : un questionnaire de quatre questions.
- Leçons : deux constats sur neuf dataient du 2026-12-04 et étaient déjà corrigés dans la skill chantier (registre/0012) ; la migration
  sans copie coûte 469 milliers de tokens au projet B, recomptage de cinq chantiers compris.
- Fiches ouvertes : 0089, réservé ; numéros réservés 0075 et 0076.
- Correctifs livrés : étiquette de version.
