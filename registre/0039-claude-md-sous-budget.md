# 0039 — Les deux `CLAUDE.md` sous le budget de 400 mots

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `clos 2026-12-08` | 543 | 403 | `claude-opus-5-5` |

Méthode : texte seul

Ouvert le 2026-12-08 par la session maître : appliquer le dédoublonnage décidé dans registre/0032
(« Tranché », point « CLAUDE.md » : un seul endroit, 400 mots au plus chacun, le pack « sessions
parallèles » dans un fichier lu à la demande, le socle débutant chargé). `DISCIPLINE-DES-REGLES.md`
fixe le budget ; au-delà, une règle sort avant toute entrée. Échecs : E-11 (fichier de règles de
26 000 tokens), X-01 (suivi des instructions qui baisse avec leur nombre).

Écart médian, `python -I modele/outils/cout_chantier.py --ecart registre` (2026-12-08) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0025, clos 2026-12-08 : cout_estime 50, cout_reel 668, ×13,36
  0037, clos 2026-12-08 : cout_estime 802, cout_reel 180, ×0,22
médiane : ×6,79
moins de cinq chantiers retenus : 2
```

Estimation brute 80 (deux `CLAUDE.md`, un fichier lu à la demande, migration, CHANGELOG, une
revue) × 6,79 = 543.

## Avant

`wc -w global/CLAUDE.md modele/CLAUDE.md`, sur `0e5f248` :

```
 695 global/CLAUDE.md
 808 modele/CLAUDE.md
1503 total
```

`wc -w` compte aussi chaque tiret de puce et chaque deux-points précédé d'une espace : les douze
lignes à remplir de la section Environnement pèsent à elles seules 129 mots, même vidées de leurs
exemples.

## Spec

Une ligne par règle de l'inventaire (registre/0032). G-20 et M-37 sont déjà sorties (registre/0033).
Appui : l'échec de `ECHECS.md`, ou « hypothèse » quand l'inventaire n'en retrouve aucun ; « garde-fou »
pour une règle de l'irréversible ou du public, qui ne sort pas.

### `global/CLAUDE.md`

| Id | Devient | Destination | Appui |
|---|---|---|---|
| en-tête | raccourci : « Le CLAUDE.md du projet prime. » | global | G-17 et D-14 (0032, conflits) |
| G-01 | gardée ; la phrase « valeur absente » de G-25 la rejoint | global, Environnement | E-17 |
| Environnement, valeurs | exemples retirés (`<…>`), sauf `<oui \| non>` et la date du test de connexion ; les deux lignes de la section « Modèles » deviennent une ligne d'Environnement, la phrase « laissée vide » sort (la skill chantier la porte) | global, Environnement | données, pas règles |
| G-02 | gardée | global | hypothèse |
| G-03 | gardée | global | hypothèse |
| G-04 | gardée, raccourcie | global | CHANGELOG 4.2, partie F |
| G-05 | gardée (M-03 sort) | global | E-03 |
| G-06 | gardée, raccourcie | global | hypothèse |
| G-07 | gardée, fusionnée avec M-02 | global | E-04 |
| G-08 | gardée | global | E-02 |
| G-09 | retirée : la description de la skill ouverture-projet, toujours chargée, porte le même déclencheur | description de la skill | hypothèse (0004) |
| G-10 | gardée ; M-23 n'en garde que la commande du modèle | global | 0032, conflit 2 |
| G-11 | gardée, « jamais de compte de mémoire » retiré (même sens) ; M-24 sort | global | E-06 |
| G-12 | gardée, fusionnée avec G-16 en une puce ; M-26 sort | global | E-13 |
| G-13 | gardée ; M-27 sort | global | E-01 |
| G-14 | déplacée : la procédure du bit exécutable ne sert que là où un contrôle refuse le bit manquant (crochets du modèle, ce dépôt) | modele, Git (le `CLAUDE.md` du dépôt la porte déjà, D-09) | README, jour 0 |
| G-15 | gardée ; la moitié de M-29 sort | global | garde-fou |
| G-16 | gardée, fusionnée avec G-12 ; M-30 sort | global | E-13 |
| G-17 | gardée | global | garde-fou |
| G-18 | gardée, raccourcie ; M-35 sort | global | E-60 |
| G-19 | gardée ; M-36 sort | global | E-60 |
| G-21 | gardée | global | garde-fou, X-03 |
| G-22 | gardée | global | garde-fou |
| G-23 | retirée, reste `hypothèse` à l'inventaire : gardée, même fondue avec G-24 et G-25 en une puce, elle met le fichier à 414 mots | inventaire | hypothèse |
| G-24, G-25 | déplacées : elles règlent l'écriture des skills de `global/skills/`, qui se fait dans ce dépôt ; la phrase « valeur absente » de G-25 va à G-01 | `CLAUDE.md` du dépôt, « Contenu » | hypothèse |
| G-26 | gardée ; M-38 sort | global | E-03 |
| G-27 | gardée, raccourcie : « En fin de discussion, lance la skill passation. » (la skill dit si l'on peut archiver) | global | hypothèse (0002) |

### `modele/CLAUDE.md`

| Id | Devient | Destination | Appui |
|---|---|---|---|
| en-tête | une ligne : ces règles s'ajoutent au `CLAUDE.md` global | modele | 0032, « un seul endroit » |
| M-01 | gardée | modele | E-11 |
| M-02 | fusionnée dans G-07 | global | E-04 |
| M-03 | retirée, doublon de G-05 et G-06 | global | E-03 |
| M-04 | fusionnée dans M-06 : le sujet « structure du code et contrats » de `SUJETS.md` a pour butoir le premier fichier de code et nomme les mêmes trois points ; M-06 le cite | modele, Cadrage | E-20, E-37 |
| M-05, M-06, M-07 | gardées, une puce | modele | hypothèse ; E-20 pour M-06 |
| M-08 | gardée, raccourcie | modele | E-20 |
| M-09 | retirée : doublon de la skill cadrage-design, ligne 28 | skill cadrage-design | hypothèse (0005) |
| M-10 | retirée : les outils de cadrage-design et de construire-ecran mesurent contraste, cibles et jetons | scripts existants | hypothèse |
| M-11, M-12 | gardées, une puce | modele | E-08, E-09 |
| M-13 | gardée | modele | E-09 |
| M-14, M-15 | gardées, une puce | modele | hypothèse |
| M-16 | gardée | modele | hypothèse |
| M-17 | reformulée : le vocabulaire du sujet « vocabulaire » de `SUJETS.md`, pas d'un glossaire que le modèle ne fournit pas | modele | 0032, conflit 4 |
| M-18 | gardée | modele | hypothèse |
| M-19 | gardée | modele | annexe (tests intégrés) |
| M-20 | reformulée : données anonymisées, réelles ou fictives selon le sujet « données » (candidate 5, ci-dessous) | modele | 0032, conflit « données réelles » |
| « une condition, jamais une durée » | gardée | modele | E-61, E-63 |
| M-21 | gardée | modele | E-02 |
| M-22 | gardée, raccourcie | modele | hypothèse |
| M-23 | fusionnée : G-10 porte la règle, le modèle nomme `./verifier --rapide` et la CI de la branche | modele, Preuve | 0032, conflit 2 |
| M-24 | retirée, doublon de G-11 | global | E-06 |
| M-25 | gardée | modele | E-23 |
| M-26, M-27, M-30 | retirées, doublons de G-12, G-13, G-16 | global | E-13, E-01 |
| M-28 | retirée ; G-14 arrive à sa place | modele | README, jour 0 |
| M-29 | retirée : les fichiers interdits sont refusés par le crochet (script) ; `--no-verify` reste dans G-15 | script, global | garde-fou tenu par G-15 |
| M-31 | gardée | modele | hypothèse ; lot 2 de 0032 (`merge.ff false`) la remplacera |
| M-32, M-33 | déplacées, texte inchangé | `modele/SESSIONS_PARALLELES.md`, lu à la demande | E-34 ; 0021 |
| M-34 | déplacée, texte inchangé (le crochet la tient) | `modele/SESSIONS_PARALLELES.md` | E-52 |
| M-35, M-36 | retirées, doublons de G-18, G-19 | global | E-60 |
| M-38 | retirée, doublon de G-26 : la skill passation écrit `PASSATION.md` | global | E-03 |
| renvoi | nouvelle ligne : « Sessions parallèles : lis SESSIONS_PARALLELES.md. » | modele, Git | 0032, Tranché |

### Candidates de registre/0026 (« Reste »)

| Candidate | Devient | Appui |
|---|---|---|
| Difficulté 3 : aucun tube sur la sortie d'un commit, d'une fusion ou d'un envoi ; aucune commande qui attend le clavier | n'entre pas dans un `CLAUDE.md` : un seul projet (E-41), la skill chantier porte déjà l'interdit du tube, et un script est plus léger (lot 1 de 0032, hook d'outil qui refuse un tube après `git commit`, `merge` ou `push`). Au « Reste » | E-41 ; discipline, « pourquoi pas plus léger » |
| Difficulté 5 : données réelles jamais lues par l'agent | pas de ligne de plus : M-20 renvoie au sujet « données » de `SUJETS.md`, qui tranche « réelles anonymisées » ou « fictives ». La question à ajouter au sujet « données » va au « Reste » (`SUJETS.md`, skill ouverture-projet, hors périmètre) | 0026, difficulté 5 ; 0032, conflit « données réelles » |

### Fichiers

`global/CLAUDE.md`, `modele/CLAUDE.md`, `modele/SESSIONS_PARALLELES.md` (nouveau, estampillé),
`guide/outillage.md` (une ligne au tableau de `modele/`), le `CLAUDE.md` du dépôt (G-24 et G-25),
`guide/migration.md` (section « De 4.6 à la version suivante (à paraître) »), `CHANGELOG.md`
(section « À paraître »), cette fiche, et une ligne au « Reste » de registre/0032.
`modele/SESSIONS_PARALLELES.md`, `guide/outillage.md` et le `CLAUDE.md` du dépôt sont hors de la
liste de la consigne : soumis à l'accord de l'utilisateur. Brouillons mesurés par `wc -w` dans le dossier temporaire de
la session : global 387, modele 333.

### Critères

1. `wc -w` : chacun des deux sous 400, sortie collée ici.
2. Chaque Id des tableaux ci-dessus se retrouve à sa destination, ou sa sortie est justifiée ici.
3. Aucun garde-fou ne sort (`--no-verify`, envoi, secrets, données de personnes).
4. Aucune règle propre au projet dans `global/`, aucune règle commune répétée dans `modele/`.
5. `python .githooks/garde_publication.py --disque` sort en 0.

## Après

`wc -w global/CLAUDE.md modele/CLAUDE.md`, sur la branche `chantier/0039` :

```
 396 global/CLAUDE.md
 365 modele/CLAUDE.md
 761 total
```

Hors budget : `modele/SESSIONS_PARALLELES.md` 136 mots, lu à la demande. Le `CLAUDE.md` du dépôt
passe de 862 à 901 mots avec G-24 et G-25 (`wc -w`), sans budget fixé ; dans ce dépôt, ces deux
règles étaient déjà chargées par le `CLAUDE.md` global. Mots toujours chargés dans un projet du
modèle, les deux fichiers : 1 503 avant, 761 après. Marge : 4 mots pour `global/CLAUDE.md`, 35
pour `modele/CLAUDE.md` ; une règle qui entre en fait sortir une autre.

L'inventaire de 0032 n'est pas réécrit ligne à ligne : il reste le relevé de `95a32fa`, et son
« Reste » renvoie à cette fiche, qui donne la destination de chaque règle G et M.

Revue (sous-agent neuf, diff contre la spec) : premier tour NE PASSE PAS, trois écarts
bloquants corrigés : G-14 avait perdu le cas « fichier dont le mode change » et la vérification
de l'index ; `guide/outillage.md` citait encore la section « Modèles » ; `guide/migration.md`
renvoyait à `registre/`. Remarques reprises : « quand le projet en a une » (G-10), « qui n'en ont
pas besoin » (G-22), « jamais dans src/ » (M-19), « Fichier de code » (M-11), la forme de la ligne
des modèles, et le CHANGELOG sur les exemples repris. Non reprises : « Tranché » de M-02, « de
ligne de commande » de G-19 (même sens, budget). Second tour, sous-agent neuf : PASSE.

Clôture, `python -I modele/outils/cout_chantier.py --branche chantier/0039`, relevé avant le
commit de clôture :

```
total : 403 (402944 tokens : entrée, création de cache, sortie)
cache : 9213 (9212729 tokens lus en cache, hors total)
contexte le plus long : 233 (232995 tokens), session
rôles :
  session : 250 (250236)
  revue : 153 (152708)
reprise : 18 % après la coupure du 2026-12-08T15:25:59Z, premier rendu NE PASSE PAS d'une revue : revue du diff 0039 contre la spec
```

Sous l'estimation (×0,74). Deux tours de revue.

## Reste

- Difficulté 3 de 0026 : à ajouter au lot 1 de 0032 (hooks d'outil) : refuser un tube après
  `git commit`, `git merge` ou `git push`, et une commande qui attend le clavier si un motif sûr
  existe. Fiche à ouvrir, numéro à réserver.
- Difficulté 5 de 0026 : le sujet « données » de `modele/SUJETS.md` et le questionnaire de la
  skill ouverture-projet demandent si l'agent lit les données réelles ; la réponse décide des
  données de test (M-20 y renvoie déjà). Fiche à ouvrir.
- Skill chantier (hors périmètre, chantier 0038 en cours) : son étape 9 et ses lignes « côté
  session maître » répètent M-32 et M-33 ; elles peuvent renvoyer au `SESSIONS_PARALLELES.md` du
  projet quand il existe.
- Lot 2 de 0032 (`git config merge.ff false`) : M-31 sortira de `modele/CLAUDE.md` ce jour-là.
- `guide/plus-loin.md`, ligne 34 (hors périmètre) : « L'agent la propose en fin de tâche » ne
  repose plus sur une règle depuis la sortie de G-23 ; à reformuler en conseil.
- `~/.claude/CLAUDE.md` du poste : non modifié par ce chantier ; ce qui peut y changer est dit à
  la session maître et dans `guide/migration.md`.

## Tranché

2026-12-08, l'utilisateur, au questionnaire de la spec : les quatre réponses recommandées.

- Spec validée telle qu'écrite ci-dessus.
- Pack « sessions parallèles » : nouveau fichier `modele/SESSIONS_PARALLELES.md`, renvoyé par une
  ligne de `modele/CLAUDE.md`, et une ligne au tableau de `modele/` dans `guide/outillage.md`.
- G-24 et G-25 vont au `CLAUDE.md` du dépôt, section « Contenu » ; G-23 sort, `hypothèse` à
  l'inventaire.
- Candidates de 0026 : la difficulté 3 n'entre pas dans un `CLAUDE.md`, elle va au lot 1 de 0032
  (hook d'outil) ; la difficulté 5 passe par M-20 reformulée, la question du sujet « données » au
  « Reste ».
