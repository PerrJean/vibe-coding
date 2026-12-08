# 0034 — Mesure du coût des chantiers

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `en cours` | 1628 | | `claude-opus-5-5` |

Écart médian : ×10,86, sur le seul chantier clos chiffré du registre (0025 : 543 / 50) ; moins de
cinq, ceux qui existent. Estimation brute 150 (outil et tests 90, convention, skill, guide et
CHANGELOG 40, recompte 20). `cout_estime` posé à 1 628 avec ×10,85, ratio mal arrondi à
l'ouverture ; avec ×10,86 : 1 629.

But, validé par l'auteur le 2026-12-08 : une méthode commune de mesure du coût des chantiers, où
chaque mesure sert à améliorer le processus ou à mieux arbitrer, sinon on ne la prend pas.

## Constat

- Retour du projet A du 2026-12-08, constat 8 : son chantier 0049 coûte 339 (milliers de tokens)
  en sous-agents seuls, 1 721 tout compté, session du chantier comprise. L'écart médian, calculé
  sur les sous-agents seuls, sous-estimait d'un facteur cinq.
- La convention commune dit « relevé dans les compteurs de l'outil » sans dire lesquels, et « un
  chantier mené en session principale n'a aucun coût mesurable » : la session qui orchestre n'est
  jamais comptée.
- Dans ce dépôt, 0025 (543) et 0030 (1 340 à ce jour) sont la somme des compteurs
  `subagent_tokens` du harnais : sous-agents seuls, session du chantier exclue.

## À faire

Méthode validée par l'auteur le 2026-12-08 (consigne de la session maître) :

1. Coût total (`cout_reel`, en milliers de tokens) : `input_tokens` + `cache_creation_input_tokens`
   + `output_tokens`, chaque réponse comptée une fois (par `message.id`), sur la transcription de
   la session du chantier et celles de tous ses sous-agents, de l'ouverture de la fiche à la
   clôture. Sert à arbitrer (écart médian, estimations).
2. Lectures de cache relevées à part, jamais sommées au total : signal de contexte trop long.
3. Coût par rôle (spec, tests, code, revue, corrections), rendu mesurable.
4. Part de reprise : coût dépensé après la première revue NE PASSE PAS, rapporté au total.
5. Champ « cause de l'écart » à la clôture : défaut évitable par le processus, incompréhension,
   périmètre ajouté, poste ou outil. Les deux premières appellent un correctif de méthode.
6. Durée et allers-retours avec l'auteur : déjà dans le bloc de vague ; y renvoyer.

Règles : un chantier par session à part (compte exact) ; un chantier mené dans une session maître
est marqué « partiel » et sort de l'écart médian ; un seul outil de relevé ; recompter les cinq
derniers chantiers clos tant que leurs transcriptions sont sur le poste, ceux qu'on ne peut
recompter sortent du calcul avec une mention. Écarté (aucune décision n'en dépend) : prix en
euros, détail par outil, coût par ligne de code.

## Lancement (2026-12-08)

Session à part, branche `chantier/0034`, consigne de la session maître. État de référence :
`python .githooks/garde_publication.py --disque`, code 0 ; le dépôt n'a pas d'autre vérification
rapide. Coordination : la session du chantier 0033 modifie les garde-fous de la skill chantier,
`guide/outillage.md`, `guide/migration.md` et le CHANGELOG ; ce chantier ne touche dans la skill
qu'aux étapes 1 et 10 et à la ligne de version.

## Discipline d'entrée

Les cinq réponses de `DISCIPLINE-DES-REGLES.md` pour les lignes de la convention et de la skill
chantier qui changent.

1. **Échec évité** : E-76 (`ECHECS.md`) : au projet A, 339 en sous-agents seuls, 1 721 tout
   compté ; l'écart médian de ce dépôt (0025) porte le même biais.
2. **Pourquoi pas plus léger** : la mesure est un script, `modele/outils/cout_chantier.py` ; la
   règle écrite se réduit à « relevé par l'outil », plus les deux marques que le script ne peut
   pas deviner (mesure partielle, cause de l'écart).
3. **Pour qui, dans quel contexte** : tout projet qui tient un registre, sessions parallèles
   surtout. Lieu : la convention du registre et la skill chantier, lues à la demande ; aucun mot
   ajouté à un `CLAUDE.md`.
4. **Un seul endroit** : CV-04 et CV-07 (convention) et CH-06, CH-36 (skill chantier, étapes 1 et
   10) de l'inventaire (registre/0032) sont complétées ; CV-05 (« un chantier mené en session
   principale n'a aucun coût mesurable ») est remplacée par la marque « partiel ». CH-50 (garde-fous
   de la skill : coût d'un sous-agent relevé au harnais) contredit la méthode : hors du périmètre
   de ce chantier (section tenue par 0033), voir « Reste ».
5. **Forme** : à l'impératif, sans justification dans la convention ni dans la skill.

Statut : **hypothèse** jusqu'à l'essai de l'outil sur un chantier réel.

## Spec

Fichiers : `modele/outils/cout_chantier.py` (l'outil, un seul fichier : il se lance en `python
-I`), `outils/test_cout_chantier.py` (ses tests, `unittest`, transcriptions fabriquées dans un
dossier temporaire, jamais une vraie transcription), une étape de `.github/workflows/controles.yml`,
`modele/registre/0000-convention.md`, `global/skills/chantier/SKILL.md` (étapes 1 et 10, ligne de
version), `guide/outillage.md`, `guide/migration.md`, `CHANGELOG.md`, `ECHECS.md` (E-76),
`registre/0025-versionnage-skills.md` et `registre/0006-textes-cadrage.md` (recompte), cette fiche.
Python 3.8 ou plus, bibliothèque standard seule, 500 lignes au plus, 80 par fonction. Première
ligne `#!/usr/bin/env python3`, le tampon du modèle juste dessous (`python
outils/estampiller_modele.py`), bit exécutable (`git ls-files -s` rend `100755`).

Transcriptions lues (Claude Code) : des fichiers `.jsonl`, un objet JSON par ligne, avec `type`,
`timestamp` (ISO UTC, suffixe `Z`), `gitBranch`, `uuid` et `message`. Une réponse du modèle : des
lignes `"type": "assistant"` dont `message` porte `id` et `usage` (`input_tokens`,
`cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`) ; une même réponse
s'écrit sur plusieurs lignes au même `message.id`, une par bloc de contenu. Une session :
`<dossier du projet>/<id>.jsonl`. Ses sous-agents : `<dossier du projet>/<id>/subagents/agent-*.jsonl`,
chacun avec à côté son `agent-*.meta.json`, dont `description` est le libellé donné au lancement
(« Tests du contrôle des versions », « Revue neuve du chantier 0030 »). Les dossiers de projets
sont sous `~/.claude/projects/`.

Usage :

- `python -I cout_chantier.py [--depuis D] [--jusqua D] [--reprise-depuis INSTANT]
  TRANSCRIPTION...` : chaque argument est un `.jsonl`. Un fichier de session entraîne d'office
  les `.jsonl` de son dossier `<id>/subagents/`, leurs `meta.json` lus à côté. Un fichier rangé
  dans un dossier `subagents` est un sous-agent.
- `python -I cout_chantier.py --branche B [--racine DIR] [--depuis D] [--jusqua D]
  [--reprise-depuis INSTANT]`, à la place des chemins : les sessions trouvées sous `--racine`
  (par défaut `~/.claude/projects`), voir critère 6.
- `python -I cout_chantier.py --ecart REGISTRE` : mode à part, voir critère 7.

Bornes `--depuis` et `--jusqua` : une date `AAAA-MM-JJ` (jour entier en UTC : `--depuis` dès
00:00:00, `--jusqua` jusqu'à 23:59:59 inclus) ou un instant ISO 8601 (suffixe `Z` ou décalage).
Sans borne : les transcriptions entières (un chantier par session à part, de son ouverture au
« prêt »). Codes : 0 relevé rendu ; 2 erreur d'usage, avec un message : fichier ou dossier absent,
aucune transcription trouvée, borne illisible, bornes inversées, chemins et `--branche` donnés
ensemble, `--ecart` joint à une autre option. Une ligne JSON illisible dans une transcription est
sautée et comptée, jamais une erreur.

Critères d'acceptation :

1. **Total** : la somme, sur les réponses, de `input_tokens` + `cache_creation_input_tokens` +
   `output_tokens`. Une réponse est un `message.id`, comptée une fois sur l'ensemble des fichiers
   lus, doublons d'un fichier à l'autre compris ; chacun de ses compteurs vaut le plus grand de
   ses lignes. Une ligne `assistant` avec `usage` et sans `message.id` compte pour elle seule, par
   son `uuid`. Un fichier donné deux fois, ou donné et entraîné par sa session, n'est lu qu'une
   fois. Affiché en milliers arrondis à l'unité (au plus proche, la moitié vers le haut : 1 500
   tokens donnent 2), suivi du nombre exact de tokens entre parenthèses. Ce nombre de milliers
   est la valeur de `cout_reel`.
2. **Cache** : la somme des `cache_read_input_tokens`, sur sa ligne, en milliers et en nombre
   exact, jamais ajoutée au total. **Contexte le plus long** : le maximum, sur une réponse, de
   `input_tokens` + `cache_creation_input_tokens` + `cache_read_input_tokens`, en milliers, avec
   le fichier où il a eu lieu (`session`, ou la description du sous-agent).
3. **Rôles** : la session (fichier de premier niveau) a le rôle `session`. Un sous-agent prend
   le sien dans sa `description` : le mot-clé qui y apparaît le premier, sans tenir compte de la
   casse ni des accents, en début de mot (radicaux) : `revue` ou `relecture` donnent `revue` ;
   `correct` ou `corrig`, `corrections` ; `spec`, `spec` ; `test`, `tests` ; `cod`, `code` ;
   sinon `autre` (« Corriger selon la revue » donne `corrections`, « Coder selon la spec »
   `code`, « Correctif selon la revue » `corrections`). Sans `meta.json` ou sans `description` : `autre`, nommé par son nom de
   fichier. Puis chaque réponse d'un sous-agent `tests` ou `code` strictement postérieure à la
   coupure de reprise (critère 4) passe en `corrections`, réponse par réponse : un sous-agent
   relancé par message après la coupure écrit ses tours suivants dans le même fichier. Une réponse vue dans deux fichiers va
   au premier lu : les sessions dans l'ordre des arguments, chacune suivie de ses sous-agents
   triés par nom de fichier. Sortie : un rôle par ligne, dans l'ordre `session`, `spec`, `tests`,
   `code`, `revue`, `corrections`, `autre`, les rôles nuls omis, chacun en milliers et en nombre
   exact ; la somme des nombres exacts des rôles égale le total exact.
4. **Reprise** : l'instant d'une réponse est le `timestamp` de sa première ligne. Un sous-agent a
   des **rendus** : chaque appel d'outil `SubagentHandback` (son texte dans `input.message`) ; un
   fichier qui n'en a aucun rend, à chaque tour, le dernier bloc `text` avant la ligne `user`
   suivante qui porte du texte (pas un `tool_result`), ou avant la fin du fichier. Un rendu est
   NE PASSE PAS si sa première ligne qui contient `PASSE` contient `NE PASSE PAS` en capitales. Coupure :
   l'instant du premier rendu NE PASSE PAS d'un sous-agent `revue`, tous fichiers confondus. Part de reprise : le coût des réponses strictement
   postérieures à la coupure, tous fichiers, rapporté au total, en pourcentage entier (au plus
   proche, la moitié vers le haut). La sortie nomme le sous-agent et l'instant de la coupure.
   `--reprise-depuis INSTANT` force la coupure, et la sortie le dit. Aucune revue NE PASSE PAS et
   pas d'option : la ligne `reprise : 0 %, aucune revue NE PASSE PAS`.
5. **Bornes** : une ligne dont le `timestamp` est hors bornes, ou absent quand une borne est
   donnée, ne compte nulle part (total, cache, contexte, rôles, reprise). Bornes inversées :
   code 2.
6. **Branche** : `--branche B` lit les `.jsonl` de premier niveau de chaque dossier immédiat de
   `--racine`, et retient chaque session dont au moins une ligne porte `gitBranch` égal à B,
   comptée en entier (aux bornes près) avec ses sous-agents. La sortie liste les sessions
   retenues, une par ligne : identifiant, premier et dernier instant, branches vues, coût de la
   session avec ses sous-agents en milliers (un intrus se voit). Aucune
   session trouvée : code 2, le message nomme la branche et la racine.
7. **Écart** : `--ecart REGISTRE` lit les fiches `NNNN-*.md` du dossier, `0000-convention.md`
   exclue. Il retient celles dont la première ligne de données du premier tableau porte (cellules
   sans espaces ni accents graves autour) nature `chantier`, statut `clos AAAA-MM-JJ`,
   `cout_estime` et `cout_reel` entiers positifs, et dont aucune ligne ne commence par `Mesure :
   partielle` ou `Mesure : non recomptée`. Il les trie par date de clôture puis par numéro, et prend
   les cinq dernières. Sortie : chaque fiche retenue (numéro, `cout_estime`, `cout_reel`, ratio
   réel sur estimé à deux décimales, virgule décimale, préfixe `×`, par exemple `×10,85`), la
   médiane sous la même forme (nombre pair : moyenne des deux du milieu), puis les chantiers clos
   écartés, chacun avec sa raison, la première qui s'applique : `non recomptée`, `partielle`,
   `sans cout_reel`, `sans cout_estime` (absent ou nul). Moins de cinq retenues : la sortie le dit avec leur nombre ; aucune : elle le
   dit, code 0. Dossier absent : code 2.
8. **Sortie** : en français, dans cet ordre : fichiers lus (nombre de sessions, de sous-agents,
   de lignes illisibles), période couverte (premier et dernier instant comptés), total, cache et
   contexte le plus long, rôles, reprise. Tient en 40 lignes au plus pour une session et vingt
   sous-agents, la liste des sessions de `--branche` en plus. Les descriptions s'affichent telles
   quelles. La sortie est écrite en UTF-8 quel que soit le terminal : l'outil règle lui-même son
   flux de sortie, `-I` ignorant `PYTHONIOENCODING`.
9. **Tests** : `python -m unittest outils/test_cout_chantier.py` couvre 1 à 8 en lançant l'outil
   par `sys.executable -I` en sous-processus, sur des transcriptions et un registre fabriqués dans
   un dossier temporaire ; aucun test ne lit `~/.claude` (toujours des chemins ou `--racine`
   donnés). Un test vérifie la syntaxe 3.8 (`ast.parse(source, feature_version=(3, 8))`). La suite
   prend moins de dix secondes et joue en CI, étape de `controles.yml` (Linux et macOS).
10. **Convention** : dans `modele/registre/0000-convention.md`, le champ `cout_reel` dit « relevé
    à la clôture par `outils/cout_chantier.py`, jamais déclaré par l'agent », avec la règle en une
    phrase (entrée, création de cache et sortie, chaque réponse une fois, session du chantier et
    ses sous-agents ; lectures de cache à part). La puce qui suit le tableau des champs ne dit plus
    que le coût d'un sous-agent se relève par la session qui l'a lancé, ni qu'un chantier mené en
    session principale n'a aucun coût mesurable. Elle dit à la place : un chantier par session à
    part ; mené dans une session maître, il est mesuré entre bornes et marqué sous le tableau par
    la ligne `Mesure : partielle (session maître)`, et sort de l'écart médian ; un chantier clos
    qu'on ne peut recompter porte `Mesure : non recomptée (<raison>)`. À la clôture, sous le
    tableau : la sortie de l'outil (total, cache, rôles, reprise), et la ligne `Cause de l'écart :
    <valeur>` quand `cout_reel` dépasse l'estimation corrigée (celle écrite sous le tableau, sinon
    `cout_estime`), valeur prise parmi `défaut évitable par le processus`, `incompréhension`, `périmètre ajouté`,
    `poste ou outil` ; les deux premières ouvrent une fiche `defaut` de méthode. Durée et
    allers-retours : renvoi au bloc de vague du journal de méthode. Section « Mesure » : l'écart
    médian se calcule par `--ecart` ; le coût par rôle est celui de l'outil.
11. **Skill** : `global/skills/chantier/SKILL.md`, étape 1 : l'écart médian sort du mode écart de
    l'outil de relevé que nomme la convention du registre. Étape 10 : `cout_reel` et le coût par
    rôle sortent de cet outil, sa sortie collée sous le tableau ; la cause de l'écart s'écrit
    selon la convention ; chaque sous-agent est lancé avec une description qui nomme son rôle
    (spec, tests, code, revue, corrections). La skill nomme l'outil comme elle nomme déjà
    `./verifier --rapide` : « `outils/cout_chantier.py` au modèle », sans commande d'un système.
    Ligne `Version` montée d'un pas mineur depuis la version de `main` au moment d'intégrer (1.3 si
    rien n'a bougé) ; `outils/controler_versions_skills.py` passe sur la branche.
12. **Recompte** : `registre/0025-versionnage-skills.md` recompté par `--branche chantier/0025` ;
    `cout_reel` reçoit la nouvelle valeur, la sortie de l'outil va sous la clôture, l'ancienne
    valeur (543, compteurs `subagent_tokens`, sous-agents seuls) reste dans le texte. Les autres
    chantiers clos du registre sans transcription sur le poste (0006) portent `Mesure : non
    recomptée (<raison>)`. `--ecart registre` joué sur la branche retient 0025 et écarte 0006, sa
    sortie collée dans cette fiche.
13. **Doc** : `CHANGELOG.md` (À paraître) décrit l'outil, la convention changée et `chantier
    1.3` ; `guide/outillage.md` dit l'outil, où il est et comment le lancer ; `guide/migration.md`
    dit de copier l'outil dans `outils/` du projet, de reporter les lignes de la convention, et de
    recompter les chantiers clos ou de les marquer `non recomptée` ; `ECHECS.md` reçoit E-76.

Hors spec : `modele/verifier` dit encore « le relever dans les compteurs de l'outil » pour un
chantier clos sans coût, et `outils/tester_verifier.sh` attend ce message ; le garde-fou CH-50 de
la skill chantier dit encore « relevé au harnais ». Fichiers et section tenus par le chantier
0033 : à reprendre après sa fusion (« Reste »).

## Revue

Tour 1 (2026-12-08) : NE PASSE PAS. Part de reprise à 0 % sur les chantiers réels (le verdict
d'un sous-agent arrive par `SubagentHandback`, et un sous-agent relancé par message écrit ses
tours suivants dans le même fichier) ; reclassement en `corrections` par fichier ; sous-agents
lus sans garde de racine sous `--branche` ; test UTF-8 sans effet hors Windows ; radical
`correct` ; raison `sans cout_estime` hors spec ; CHANGELOG en avance sur le recompte. Critères
3, 4 et 7 précisés en conséquence par la session du chantier, sans changer la méthode validée.

Tour 2 (2026-12-08) : PASSE, avec quatre points non bloquants, corrigés ensuite par la session du
chantier sans troisième regard neuf : le verdict se lit sur la première ligne qui contient
`PASSE` (un titre en tête de rapport le cachait : sur 0030, coupure au second tour au lieu du
premier) ; la phrase « verdict en première ligne » ajoutée à l'étape 10 de la skill est retirée,
le script tenant le cas ; ratio de l'ouverture rectifié (×10,86) ; garde de racine des dossiers
de projet couverte par un test. Chaque test ajouté rougit sur le code d'avant (vérifié).

## Recompte (2026-12-08)

Chantiers clos du registre : 0006, 0018 et 0025 (les autres fiches closes sont des `defaut`).
0018, clos par la session maître pendant ce chantier, se disait déjà « coût réel partiel, hors
écart médian » : il reçoit la ligne `Mesure : partielle (session maître)` que l'outil lit. 0025
recompté par `--branche chantier/0025` : 668 au lieu de 543 (sous-agents seuls), sortie dans sa
fiche. 0006 n'a plus de transcription sur le poste (les plus anciennes datent du 2026-12-07) :
`Mesure : non recomptée`. Commande : `python -I modele/outils/cout_chantier.py --ecart registre`,
sortie :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0025, clos 2026-12-08 : cout_estime 50, cout_reel 668, ×13,36
médiane : ×13,36
moins de cinq chantiers retenus : 1
chantiers clos écartés :
  0006, clos 2026-11-27 : non recomptée
  0018, clos 2026-12-08 : partielle
```

Lu en passant, pour les fiches en cours (rien n'y est écrit) : `--branche chantier/0030` rend 1 581
tout compté, contre 1 340 en sous-agents seuls, et une reprise de 64 %.

## État au 2026-12-08

Fait : `modele/outils/cout_chantier.py` (500 lignes, 47 fonctions, la plus longue 21 lignes,
`traiter_ligne`, mesuré par `ast`), 100755, tampon 4.4 ; `outils/test_cout_chantier.py` (499
lignes), `python -m unittest outils/test_cout_chantier.py` : `Ran 23 tests`, `OK` ; étape de CI
dans `controles.yml` ; convention commune ; skill chantier 1.3 (étapes 1 et 10) ; guide
(`outillage.md`, `migration.md`) ; CHANGELOG ; E-76 ; recompte de 0025 et 0006. Revue : deux
tours, NE PASSE PAS puis PASSE.

Coût à ce jour, relevé par l'outil lui-même : `python -I modele/outils/cout_chantier.py --branche
chantier/0034`, liste des sessions omise :

```
fichiers lus : 1 session, 6 sous-agents, 0 ligne illisible
période : du 2026-12-08T11:03:05Z au 2026-12-08T12:12:54Z
total : 1611 (1611096 tokens : entrée, création de cache, sortie)
cache : 41607 (41606932 tokens lus en cache, hors total)
contexte le plus long : 262 (261594 tokens), session
rôles :
  session : 272 (272464)
  spec : 111 (111157)
  tests : 386 (385844)
  code : 233 (232602)
  revue : 297 (296735)
  corrections : 312 (312294)
reprise : 33 % après la coupure du 2026-12-08T11:49:57Z, premier rendu NE PASSE PAS d'une revue : revue : outil de relevé 0034
```

`cout_reel` reste vide jusqu'à la clôture, après l'essai sur un chantier réel. Modèle de plan et
d'exécution : le courant, aucune remontée.

Décisions prises hors spec : `--racine` sans `--branche` refusé (code 2) ; `--reprise-depuis`
n'accepte qu'un instant ; un instant sans fuseau compte comme absent ; un fichier qui a un
`SubagentHandback` ne rend que par lui ; les fiches retenues par `--ecart` s'affichent dans
l'ordre chronologique.

## Reste

- Essai de l'outil sur un chantier réel, mené en session à part, relevé à sa clôture ; cette
  fiche se clôt ensuite, `cout_reel` posé par l'outil sur sa propre branche.
- Après la fusion de 0033 : le message de `modele/verifier` (« le relever dans les compteurs de
  l'outil ») et sa ligne dans `outils/tester_verifier.sh` ; le garde-fou CH-50 de la skill
  chantier (« coût d'un sous-agent relevé au harnais »), qui contredit la méthode.
- `./verifier` pourrait refuser une fiche close qui dépasse l'estimation corrigée sans ligne
  `Cause de l'écart` : script plutôt que règle écrite, après 0033.
- L'outil et ses tests sont à la limite de 500 lignes : le prochain ajout simplifie d'abord, ou
  coupe le fichier de tests en deux (l'outil reste un fichier, lancé en `python -I`).
- Le projet A recompte ses chantiers à sa migration (`guide/migration.md`).
- Correction du tour 2 (verdict, garde de racine des projets) sans troisième regard neuf.

## Tranché

- 2026-12-08, l'auteur du dépôt : spec validée telle qu'au commit 18fc699.
- 2026-12-08, l'auteur du dépôt : la ligne « Cause de l'écart » ne s'écrit que si `cout_reel`
  dépasse l'estimation corrigée.
- 2026-12-08, l'auteur du dépôt : le message de `modele/verifier`, son test et le garde-fou CH-50
  de la skill chantier vont au « Reste », repris après la fusion de 0033.
