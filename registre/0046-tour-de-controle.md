# 0046 — Tour de contrôle : le dépôt va chercher les retours des projets

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `guide` | `clos 2026-12-09` | 352 | 732 | `claude-opus-5-5` |

Méthode : skill complète

Demande de l'auteur, relayée par la session maître le 2026-12-09. Aujourd'hui, l'auteur recopie
lui-même les retours des projets ici, et les relais de migration là-bas. Il veut que ce dépôt
aille chercher les retours sur un simple « prends en compte projet A », et que tout outil soit
précédé d'une recherche de l'existant. Prolonge registre/0029 (points 4, 5, 7 et 8), sans le
répéter. Session à part, branche `chantier/0046`.

Écart médian, `python -I modele/outils/cout_chantier.py --ecart registre` (2026-12-09) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0025, clos 2026-12-08 : cout_estime 50, cout_reel 668, ×13,36
  0037, clos 2026-12-08 : cout_estime 802, cout_reel 180, ×0,22
  0038, clos 2026-12-08 : cout_estime 855, cout_reel 464, ×0,54
  0039, clos 2026-12-08 : cout_estime 543, cout_reel 403, ×0,74
médiane : ×0,64
moins de cinq chantiers retenus : 4
chantiers clos écartés :
  0006, clos 2026-11-27 : non recomptée
  0018, clos 2026-12-08 : partielle
```

Estimation brute, point par point : page de guide et README 110 ; `chercher-l-existant` et ligne
du modèle 40 ; gabarit du journal et migration 40 ; `lire_projets.py` et son test 150 ; skill du
dépôt 80 ; revue 130. Somme 550, × 0,64 = 352 (quatre chantiers clos seulement).

Découpe : le chantier touche trois mécanismes (texte du guide et du modèle, script de lecture,
skills). Gardé entier (voir Tranché).

Idées : ce dépôt ne tient pas de backlog ; rien à relever.

État de référence (worktree, 2026-12-09) : `python outils/tester_lire_projets.py` : 0 échec(s),
2,2 s. Pas de `./verifier` dans ce dépôt ; la garde se joue à la fin.

## Ce qui existe déjà

- **Où écrire un constat** : tranché (0029, Tranché) : dans le bloc de vague du
  `JOURNAL_METHODE.md` de chaque projet, lu ici en lecture seule ; ni boîte commune, ni écriture
  d'un projet dans ce dépôt. Le gabarit du modèle porte le bloc depuis la 4.5 (registre/0031).
- **Lire** : `outils/lire_projets.py` rend ce qui a changé depuis le dernier commit lu, compte les
  blocs et les constats par niveau, et `--marquer` écrit le commit lu dans la liste locale.
- **Trier** : registre/0041, une table « Point du retour | Mesure | Où | Suite », un seul
  questionnaire, les échecs vécus nouveaux dans `ECHECS.md`.
- **Chercher l'existant** : la skill `chercher-l-existant` 1.0 ne se déclenche que « avant de
  coder un composant » ; la ligne M-18 de `modele/CLAUDE.md`, « Avant d'écrire un utilitaire,
  cherche une bibliothèque », ne la nomme pas.

Ce qui manque : la page qui dit le rôle de ce dépôt ; un lieu pour la **mesure** qu'un projet
renvoie sur un correctif (le point 5 du retour de 0041, « Mesures pour 0037 », est arrivé par
message collé) ; une lecture qui marque exactement ce qu'elle a lu ; la procédure « prends en
compte » ; un déclencheur de l'existant avant un outil, un script ou une skill.

## Spec (validée le 2026-12-09)

### 1. Page de guide `guide/tour-de-controle.md`

Ligne « Pour qui : qui mène plusieurs projets avec le modèle et veut que la méthode s'améliore
de l'un à l'autre. Avant : l'outillage installé et un premier projet ouvert. » Ajoutée au tableau
« Par où commencer » du README (ligne « Qui mène plusieurs projets »). Contenu, une page :

- **Ce que possède ce dépôt** : la méthode (règles, skills, gabarits), l'outillage (scripts,
  crochets, CI du modèle), les versions (CHANGELOG, migration), la lecture des projets (liste
  locale au poste, lecture seule).
- **Ce que possède un projet** : son produit (code, spec, données, registre) et ses constats
  (son journal de méthode). Il ne garde pas de règle de méthode à lui.
- **Le contrat d'échange**, six temps : constat (le projet l'écrit dans son bloc de vague),
  fiche (ce dépôt le trie : correctif, renvoi, ou refus motivé), version (le correctif paraît,
  le CHANGELOG cite le constat), relais (la migration et le `git pull` des skills), mesure (le
  projet mesure l'effet attendu à sa vague suivante), retour (la mesure revient par la même
  voie, puce « Mesures pour le modèle »).
- **Repris et reste** : est repris tout ce qui précède le dernier commit lu, chaque constat ayant
  sa ligne dans une fiche de tri ; reste ce que la lecture suivante rend.
- **Prendre en compte un projet** : la phrase à dire, ce que fait la session, ce qu'elle ne fait
  jamais (écrire dans le projet, lire ce que son `CLAUDE.md` interdit).
- Pas d'indicateur d'efficience, pas de revue planifiée (écartés par l'auteur). La page ne
  renvoie ni à `registre/` ni à `outils/` (règle du dépôt).

### 2. L'existant d'abord

- `chercher-l-existant` 1.1 : la description se déclenche aussi « avant d'écrire un outil, un
  script, un crochet ou une skill, dans ce dépôt ou dans un projet ». Étape 2 : en premier, ce
  que ce dépôt et le projet ont déjà (skills, outils, gabarits) ; pour une pratique (crochet, CI,
  revue, skill), la documentation officielle de l'outil et les pratiques reconnues de la
  communauté, dont les skills publiées. Étape 4 : le tableau va dans la fiche du chantier.
- `modele/CLAUDE.md`, M-18 complétée à sa place, sans règle de plus : « Avant d'écrire un
  utilitaire, un script ou une skill : skill chercher-l-existant. » Discipline : échec E-63 (un
  vérifieur maison aux auto-tests lents, registre/0031 point 6) ; plus léger écarté, aucun script
  ne sait si l'on a cherché ; débutant et avancé, socle du projet ; un seul endroit, M-18 ;
  impératif. Budget : 365 mots avant, mesuré après.
- La skill chantier (étape 4) serait le meilleur lieu d'appel : hors périmètre (0042 à 0044 en
  cours), noté au Reste.

### 3. Rangement des retours dans chaque projet

Pas de fichier nouveau : le bloc de vague reste le lieu. Le gabarit `modele/JOURNAL_METHODE.md`
gagne :
- une phrase : le dépôt du modèle lit ce journal ; un retour écrit seulement dans un message ne
  lui parvient pas ;
- une sixième puce, `Mesures pour le modèle :`, une sous-puce par mesure, quatre champs séparés
  par `|` : la version et le correctif mesuré, la mesure et sa commande, l'effet attendu, atteint
  ou non. « aucun » quand elle est vide.
Une ligne de migration dans `guide/migration.md` (section « De 4.7 à la version suivante (à
paraître) »), et le bloc de `guide/outillage.md` mis à jour.

### 4. « Prends en compte projet A »

Skill propre à ce dépôt, `.claude/skills/prendre-en-compte/SKILL.md` (aucune skill commune : un
seul dépôt la sert). Déclenchée par « prends en compte projet A » ou « lis le projet A ». Étapes :
1. Trouver la lettre dans la liste locale ; absente, le dire et proposer de l'inscrire.
2. Lire : `python outils/lire_projets.py --projet A`, sans marquer ; noter le commit lu. Code 2
   (chemin refusé) : s'arrêter. Pas de dernier commit lu : demander la date de départ.
3. Trier, comme registre/0041 : une fiche `retour-projet-<lettre>-<version>`, une ligne par
   constat et par mesure (fiche existante complétée, chantier à réserver, mesure inscrite dans sa
   fiche, ou rien et pourquoi) ; chaque échec vécu nouveau dans `ECHECS.md`.
4. Un seul questionnaire : l'enjeu d'abord, « tout tel quel » en premier.
5. Après le commit de la fiche : marquer exactement le commit lu,
   `python outils/lire_projets.py --projet A --jusqua <commit> --marquer`.

`outils/lire_projets.py` gagne :
- `--jusqua REV` : lire jusqu'à ce commit au lieu de la tête de la branche ; il doit être un
  ancêtre de la branche lue (sinon erreur, code 1). Sert à marquer ce qui a été lu, pas ce qui
  est arrivé depuis.
- le compte des mesures : la ligne de résumé dit « Blocs de vague ajoutés : n ; constats : … ;
  mesures pour le modèle : m ».

## Critères d'acceptation

1. `guide/tour-de-controle.md` existe, commence par sa ligne « Pour qui », est au tableau « Par
   où commencer » du README, nomme les six temps du contrat, ne cite ni `registre/` ni `outils/`.
2. `chercher-l-existant` en 1.1, cité au CHANGELOG « À paraître » ; `controler_versions_skills.py`
   accepte.
3. `modele/CLAUDE.md` ne compte pas plus de mots que 365 + 6 (`wc -w`), sous 400.
4. Gabarit : la sixième puce et la phrase ; un journal fait du gabarit plus une vague compte
   1 bloc, 1 constat et 1 mesure dans la sortie de `lire_projets.py` (test).
5. `--jusqua` : avec deux commits ajoutés au journal d'un dépôt jetable, `--jusqua <le premier>
   --marquer` écrit le premier comme dernier commit lu, et la lecture suivante rend le second
   (test). `--jusqua` sur un commit hors de la branche : code 1 (test). Le dépôt lu reste intact.
6. La skill du dépôt existe, déclenchée par « prends en compte projet A », et suit les cinq
   étapes ; essai : sur un dépôt jetable du scratchpad inscrit comme projet Z dans une liste
   jetable, la lecture, le tri et le marquage tournent sans écrire dans le projet.
7. CHANGELOG « À paraître » et `guide/migration.md` disent ce qui change ; garde
   `--disque` : sortie 0.

## Tranché

- 2026-12-09, l'auteur du dépôt, au questionnaire unique :
  - Spec et critères : « Tout tel quel ».
  - Rangement des retours : « Bloc de vague » : pas de fichier nouveau ; sixième puce
    « Mesures pour le modèle » ; repris et reste se suivent dans ce dépôt (dernier commit lu,
    fiche de tri).
  - L'existant d'abord : « Skill + ligne M-18 » : `chercher-l-existant` 1.1 et la ligne M-18 de
    `modele/CLAUDE.md` complétée.
  - Découpe : « Garder entier » : un commit par point demandé.

## Clôture

Coût, `python -I modele/outils/cout_chantier.py --branche chantier/0046` (2026-12-09) :

```
sessions de la branche chantier/0046 : 1
fichiers lus : 1 session, 5 sous-agents, 0 ligne illisible
période : du 2026-12-09T08:31:59Z au 2026-12-09T09:04:58Z
total : 732 (731836 tokens : entrée, création de cache, sortie)
cache : 24582 (24581629 tokens lus en cache, hors total)
contexte le plus long : 269 (268785 tokens), session
rôles :
  session : 295 (294663)
  tests : 60 (60480)
  code : 63 (62774)
  revue : 314 (313919)
reprise : 38 % après la coupure du 2026-12-09T08:51:29Z, premier rendu NE PASSE PAS d'une revue
```

Le relevé s'arrête au dernier message de la session lu à 09:04:58 : les corrections du tour 3
et cette clôture n'y sont pas, quelques dizaines de milliers de tokens de session au plus.

Écart : ×2,08. Cause de l'écart : défaut évitable par le processus. Trois tours de revue
(314, 43 % du total) : le tour 1 a trouvé des interdits du projet lus au seul commit lu sous
`--jusqua`, que la spec ne nommait pas comme garde, donc sans test ; la correction du tour 1 a
créé le bloquant du tour 2 (dernier commit lu hors branche refusé). La spec aurait dû nommer
chaque garde de la lecture seule touchée par l'option nouvelle (règle de la skill chantier 1.9,
fusionnée pendant ce chantier). Main a aussi avancé deux fois (0042 à 0044, puis 0045) :
deux intégrations, deux conflits résolus dans `CHANGELOG.md` et `guide/migration.md`.
Le tour 2 est parti avant la CI verte de sa tête (règle de la skill chantier 1.9, lue après
coup) ; le tour 3 après la CI verte 48266227981.

Écart médian recalculé, celui-ci compris (`--ecart registre`, cinq chantiers retenus : 0025,
0037, 0038, 0039, 0046) : ×0,74.

Bilan : 43 contrôles du banc, 0 échec (`python outils/tester_lire_projets.py`) ; trois tours
de revue (NE PASSE PAS, NE PASSE PAS, PASSE) ; décisions hors spec : refus de `--jusqua`
antérieur au départ, union des interdits de la tête et du commit lu, sous-puces de premier
niveau seules comptées.


- Spec écrite par la session elle-même, pas par un sous-agent : elle avait déjà lu tout
  l'existant ; validée telle quelle par l'auteur.
- Tests (sous-agent) : 8 cas rouges pour le comportement absent, aucun test existant modifié.
  Code (sous-agent) : banc à 0 échec, `lire_projets.py` de 450 à 481 lignes.
- Essai du critère 6, 2026-12-09, dépôt jetable du scratchpad inscrit comme projet Z dans une
  liste jetable (`--liste`), le gabarit du modèle comme journal, une vague avec un constat et une
  mesure : la lecture rend « Blocs de vague ajoutés : 1 ; constats : majeur 1 ; mesures pour le
  modèle : 1 », code 0 ; un commit arrive pendant le tri ; `--jusqua <commit lu> --marquer`
  écrit le commit lu (sha complet), pas le nouveau ; la relecture ne rend que le nouveau ;
  empreinte du projet identique avant et après. Le tri et le questionnaire (étapes 3 et 4) ne
  s'essaient qu'avec un vrai retour : premier usage au prochain retour du projet A.
- Revue, tour 1 : NE PASSE PAS, quatre bloquants. (1) L'étape 5 de la skill échouait sans
  dernier commit lu : elle reprend l'option de départ de l'étape 2. (2) Sous `--jusqua`, les
  interdits du projet se lisaient au commit lu : un interdit ajouté depuis était contourné ;
  ils se lisent maintenant à la tête et au commit lu, test ajouté. (3) main non intégrée :
  intégrée avant le tour 2. (4) Essai du critère 6 non consigné : consigné ci-dessus. Mineurs
  corrigés : `--jusqua` antérieur au commit de départ refusé (code 1, rien de marqué) au lieu
  de reculer le marquage ; « un seul --projet » testé ; seules les sous-puces de premier niveau
  comptent, « aucun » n'en est pas une, « modele » sans accent reconnu ; gabarits dans l'étape 2
  de chercher-l-existant ; CI dans l'outillage du guide ; migration plus précise ; ligne
  « Attention » traitée par la skill. Corrections faites par la session (petites, deux
  fichiers de code), chaque test nouveau vu rouge sur une cassure puis vert.

## Reste

- L'appel de chercher-l-existant depuis l'étape 4 (spec) de la skill chantier : meilleur lieu,
  hors périmètre de ce chantier (0042 à 0044 en cours sur cette skill). À proposer à la
  prochaine fiche qui touche la skill chantier.
- Mesure de chercher-l-existant 1.1 dans un projet (règle du dépôt : une modification de
  `global/skills/` n'est terminée qu'après avoir marché dans un projet) : au prochain outil,
  script ou skill écrit au projet A, relever si la skill s'est chargée et son tableau dans la
  fiche.
- Premier vrai « prends en compte projet A » : relever le temps et le coût du tri, et si
  l'auteur a encore recopié quelque chose à la main (mesure de E-86).
- `--depuis-date` antérieure au premier commit d'un projet rend « aucun commit avant le … »
  (déjà là avant ce chantier) : le premier commit d'un projet ne se lit pas ; la skill
  d'ouverture inscrit le projet avec le dernier commit de l'ouverture, ce qui l'évite.
