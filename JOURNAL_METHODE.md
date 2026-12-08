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
