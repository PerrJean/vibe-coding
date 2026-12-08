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
