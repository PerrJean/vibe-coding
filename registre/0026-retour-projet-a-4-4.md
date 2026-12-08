# 0026 — Retour du projet A sur la 4.4 et les skills d'écran : tri

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `guide` | `en cours` | 20 | | `claude-opus-5-5` |

Reçu le 2026-12-07 du projet A, après sa migration de 4.3 à 4.4 et le branchement de
`construire-ecran` (sa fiche 0048). Cette fiche range chaque point : renvoi vers une fiche
existante, ou nouvelle fiche proposée. Rien n'est appliqué avant l'accord de l'auteur, point par
point.

## Ce que le projet A a mesuré

- Migration 4.3 → 4.4 : 4 commits, `./verifier` complet à 0 échec en 391 s, CI verte.
- `construire-ecran` : F2, F3, F4, F7, F8 et F13 manquaient au projet ; un faux plancher réel
  trouvé dès le branchement (écran Simuler, liste ouverte), corrigé sur captures avant / après.
  Mesure pour 0022.
- Prototype séparé arrêté : il divergeait de l'app (5 écarts, chaque changement écrit deux fois).
  Un écran se fait par plan d'écran, puis dans l'app sur données fictives.

## Tri

| point du retour | où | proposition |
|---|---|---|
| Écart 1 : les branches de l'app sont `claude/…`, `reparation/` et `chantier/*` ne correspondent jamais | 0018 (a) | Tranché le 2026-12-07 : « contient ». Appliqué dans 0018 (a) |
| Écart 2 : `tests/pixels.txt` n'adoucit que des tests unitaires ; les parcours Playwright passent par `process.env.CI` | 0019 | Nommer aussi les parcours dans `tests/pixels.txt`, ou documenter `CI` comme seconde voie |
| Écart 3 : doublons d'une fusion en union, le projet nomme ses fichiers et contrôle « Prochain sujet dû » | 0017 | Comparer les deux contrôles à la mesure de 0017 |
| Écart 4 : bash 3.2 sans objet au projet A | aucune | rien |
| Difficulté 1 : numéros de fiche pris en parallèle | 0021 | Déjà fait : la session maître réserve les numéros (convention du modèle, 61d0fea) |
| Difficulté 2 : le faux Python du Microsoft Store répond à `command -v`, les contrôles Python se taisent | nouvelle | Défaut du modèle : `./verifier` teste que `$PY --version` répond, pas seulement `command -v` |
| Difficulté 3 : un refus de hook masqué par un tube ; une commande bloquée sur une entrée | 0012, nouvelle | La skill chantier interdit déjà le tube sur un commit ; l'étendre à l'envoi et à la fusion dans `modele/CLAUDE.md` |
| Difficulté 4 : pas de cache des états verts ni de verrou communs aux worktrees | 0018 Aa, Ab | Attend le résultat de Ak au projet A |
| Difficulté 5 : aucun projet où l'agent ne lit jamais le réel | nouvelle | Un sujet de `SUJETS.md` : données réelles jamais lues par l'agent, tests sur données fictives seulement |
| Difficulté 6 : une session née d'une note ne peut pas en lancer une autre | aucune | Limite de l'app : une ligne au guide, partie D |
| Difficulté 7 : `guide/migration.md` ne dit ni le `git pull` du dépôt ni la relance de l'installateur | nouvelle | Le `git pull` est fait par `maj-main` ; la relance de l'installateur relie chaque skill nouvelle (un lien par skill) : l'ajouter à la marche à suivre |
| Difficulté 8 : `installer.ps1` bloqué par la stratégie d'exécution de Windows | nouvelle | La commande `powershell -NoProfile -ExecutionPolicy Bypass -File …` dans `guide/outillage.md` |
| construire-ecran 1 : une action qui conclut une liste d'un écran à longueur variable tombe sous F1 | 0022 | Au « Reste » de 0022 |
| construire-ecran 2 : une seule commande `servir`, un état servi par un autre jeu fictif ne se mesure pas | 0022 | Au « Reste » de 0022 |
| construire-ecran 3 : une surcharge exige une fiche, la grille de charte du projet n'en a pas | 0022 | Au « Reste » de 0022 |
| construire-ecran 4 : deux mesures quand le projet a son propre outil | 0022 | Au « Reste » de 0022 : dire laquelle fait foi |

## Reste

- Difficulté 2, après la fusion de 0018 : `./verifier` du modèle tient Python pour présent
  seulement si `$PY --version` répond, pas sur le seul `command -v`. Échec : au projet A, l'alias
  du Microsoft Store répondait à `command -v`, et les contrôles Python se taisaient. Ligne de
  migration et CHANGELOG avec le correctif.
- Difficulté 3, candidat pour la tour de contrôle des règles : dans `modele/CLAUDE.md`, jamais de
  tube sur la sortie d'un commit, d'une fusion ou d'un envoi, et aucune commande qui attend une
  entrée au clavier. Échec : au projet A, un refus de crochet masqué par un tube, et une commande
  restée bloquée sur une entrée. La skill chantier 1.2 porte déjà l'interdit du tube ; une session
  hors de cette skill ne le voit pas.
- Difficulté 5, candidat pour la tour de contrôle des règles : un sujet de `modele/SUJETS.md`,
  « données réelles jamais lues par l'agent, tests sur données fictives seulement ». Échec : le
  projet A n'a trouvé aucun projet de référence où l'agent ne lit jamais le réel, et a dû poser
  cette frontière seul.
- Difficulté 4 : attend l'essai Ak (0028), puis 0018 Aa et Ab.
- 2026-12-08, fait : écart 2, guide partie C (la variable `CI` pour un test lancé par un autre
  outil que `./verifier`) ; difficulté 6, guide partie D ; difficulté 7, `guide/migration.md`
  (marche à suivre, section 4.3 → 4.4) et `guide/outillage.md` (mise à jour) ; difficulté 8,
  `guide/outillage.md` (installation) ; écart 3 au Reste de 0017, écart 2 à celui de 0019,
  construire-ecran 1 à 4 à celui de 0022.

## Tranché

- 2026-12-07, l'auteur du dépôt : le retour s'inscrit dans une fiche de tri, rien n'est appliqué
  avant son accord point par point.
- 2026-12-07, l'auteur du dépôt, écart 1 : « contient ». Une branche de réparation est une
  branche dont le nom contient `reparation`, une branche de chantier une branche dont le nom
  contient `chantier`, avec ou sans préfixe `claude/`. Appliqué dans 0018 (a).
- 2026-12-08, l'auteur du dépôt, au questionnaire des points restants : « Tout recommandé ».
  - Écart 2 : le guide, partie C, nomme la variable `CI` comme seconde voie, pour un test lancé
    par un autre outil que `./verifier` ; `tests/pixels.txt` reste la voie des tests qu'il lance.
  - Écart 3 : au Reste de 0017, comparé au contrôle du modèle à la mesure de 0017. Écart 4 :
    rien. Difficulté 1 : déjà faite. Difficulté 4 : attend l'essai Ak (0028).
  - Difficulté 2 : acceptée, appliquée au modèle après la fusion de 0018.
  - Difficultés 3 et 5 : acceptées comme candidats, tranchés par la tour de contrôle des règles.
  - Difficultés 6, 7 et 8 : une ligne au guide chacune.
  - construire-ecran 1 à 4 : au Reste de 0022, tranchés quand 0022 reprend.
