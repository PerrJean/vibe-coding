# 0033 — Niveaux de vérification : un budget par niveau, une suite lourde à la fois

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `en cours` | 1792 | | `claude-opus-5-5` |

Ouverte le 2026-12-08, numéro réservé par la session maître. But tranché par l'auteur le même
jour : un système de vérification robuste et bien proportionné, pour le modèle et pour ce dépôt.
La fiche regroupe la partie (b) de registre/0018, les points 2, 3, 4 et 7 de registre/0031,
l'extension d'Ak à l'envoi de la principale (registre/0028) et les bancs de ce dépôt.

Spec seulement à l'ouverture : le code attend la fusion de 0018 (a), qui modifie les mêmes
fichiers (`modele/verifier`, `modele/.githooks/`, `outils/`, `.github/workflows/controles.yml`).

Estimation, point par point, en milliers de tokens (brut, puis × écart médian) :

| point | brut | corrigé |
|---|---|---|
| 1. verrou par poste | 40 | 434 |
| 2. délais étiquetés, rejeu unique | 20 | 217 |
| 3. budgets de durée, journal des mesures | 30 | 326 |
| 4. auto-tests sans `./verifier` réel | 20 | 217 |
| 5. niveaux : envoi, fusion, CI de nuit | 25 | 272 |
| 6. bancs de ce dépôt | 15 | 163 |
| 7. règles et doc | 15 | 163 |
| total | 165 | 1792 |

Écart médian ×10,86 : un seul chantier clos chiffré au registre, registre/0025 (543 / 50).
Moins de cinq : le ratio de ce seul chantier sert d'écart. Calcul : `python -c` sur ces
nombres, sortie 10.86 et 1792.

État de référence, worktree de cette session sur 519f70b, poste Windows (Git Bash) : garde de
publication `--disque`, code 0. Aucune suite lancée (poste partagé, spec seulement).

Estimation relue le 2026-12-08 à l'ouverture du code : toujours un seul chantier clos chiffré
(registre/0025), l'écart ×10,86 et les 1792 restent.

État de référence du code, branche `chantier/0033` sur 5baa673, poste Windows, session à part :
garde de publication `--disque`, code 0. Aucun test de `outils/` lancé : CI de la branche seule
juge (registre/0027).

## Constat

Échecs vécus au registre des échecs : E-24 (même arbre vérifié trois fois), E-25 (fusion en
2 007 s au lieu d'environ 390 s, poste saturé), E-26 (consigne par observation des processus),
E-54 (`./verifier` complet 907 s contre 15 s en rapide, joué à chaque envoi), E-61 (six suites
en parallèle, 15 tests arrêtés par leur délai dans un autre projet), E-62 (pause demandée trois
fois sans effet), E-63 (auto-tests du vérifieur : 482 s pour un délai de 480 s ; 1 à 11 s en
CI), E-66 (vérification corrigée incident par incident).

Mesures de la CI de ce dépôt, `gh run view 48034660593` (main, 519f70b) : `verifier-depot` en
15 s, `outils/tester_verifier.sh` en 1 s sous Linux et 4 s sous bash 3.2. Les bancs de crochets
de 0018 (a), `outils/tester_crochets.sh` et `outils/tester_crochets_plage.sh`, ne sont pas
encore dans `main` ; leur durée en CI se relève à la première CI de 0018.

Règles proches, à compléter plutôt qu'à doubler (inventaire registre/0032) : G-10 et M-23
(vérification avant « fini »), CH-39 (session à part : vérification rapide seule), G-20 et M-37
(une suite lourde à la fois, à la main), M-14 et M-20 (horloge en paramètre, date fixée), M-33
et M-34 (CI verte, crochet de la principale rouge), candidates K-14, K-15, K-16, K-19, K-22.

## Spec

Quatre niveaux de vérification, chacun avec son budget de durée écrit en tête de `./verifier`
(Q1) et mesuré à chaque passage. Un dépassement avertit, il ne bloque jamais : le test ou l'étape
qui dépasse change de niveau.

| niveau | quand | ce qui tourne | budget |
|---|---|---|---|
| commit | `pre-commit`, `./verifier --rapide` | fichiers indexés, tests des modules touchés | 20 s |
| envoi | `pre-push`, `./verifier --plage`, principale comprise | fichiers de la plage, tests des modules touchés | 60 s |
| CI | chaque envoi, sur la machine de CI | tous les tests sauf `tests/lents.txt` : seule juge | 10 min |
| lents | CI de nuit et à la demande | `./verifier` complet, `tests/lents.txt` compris | 30 min |

Budget par fichier de test : 10 s. Délai d'un fichier : 5 × son budget, 50 s.

### 1. Verrou par poste (0018 (b), points 1, 2, 6 ; 0031, point 7)

1. `modele/.githooks/verrou_poste.py`, Python sans dépendance, prend une place par un verrou
   du système sur un fichier : `fcntl.flock` sous Linux et macOS, `msvcrt.locking` sous
   Windows. Le système relâche la place à la mort du processus. Ni `mkdir`, ni numéro de
   processus, ni `flock` en ligne de commande (absent de Git Bash et de macOS).
2. Les places vivent dans un dossier du compte, commun à tous les dépôts et à toutes les copies
   d'essai du poste ; une variable d'environnement le remplace, pour les tests.
3. Une place (Q2). Le nombre de places est un réglage du poste, pas d'un dépôt : il se lit dans
   un fichier `places` du dossier des places, un entier seul ; absent, 1 ; illisible, 1 et un
   avertissement. Il s'écrit à la main sur un poste qui en a besoin, après une mesure. Aucun
   nombre calculé d'après la mémoire ou les processeurs : un seul poste a connu un échec de
   mémoire (E-25), aucun n'a encore eu besoin d'une autre valeur que 1. Prennent une place :
   `./verifier` complet et `--fusion`, les bancs de `outils/` lancés en entier. N'en prennent pas : `--rapide`
   et `--plage`, et `./verifier` en CI (variable `CI` posée).
4. Sans place libre, la commande attend : un message dit qui tient chaque place (dépôt, mode,
   heure de départ) et se répète toutes les 30 s. Au-delà de 30 minutes d'attente (Q2), elle rend
   un code distinct d'un échec, avec le message « place non obtenue ».
5. Une session qui attend n'a rien à mettre en pause : la candidate K-22 devient sans objet.

### 2. Délais (0018 (b), point 3)

1. `./verifier` lance chaque fichier de test avec un délai : le budget par fichier du niveau,
   multiplié par un facteur réglé en tête : 5 (Q1).
2. Un fichier arrêté par son délai est étiqueté « délai », compté à part des échecs. Il est
   rejoué une fois, après les autres ; le rejeu est affiché et compté. Rejeu vert : le niveau
   passe, l'avertissement reste. Rejeu de nouveau en délai : échec « délai ».
3. Un échec ordinaire n'est jamais rejoué.

### 3. Budgets et mesures (0018 (b), point 4 ; 0031, points 2 et 3)

1. `./verifier` mesure sa durée totale et celle de chaque fichier de test ; l'unité est le
   fichier, celle de `tests/lents.txt`.
2. Un fichier de test au-delà du budget par fichier de son niveau : avertissement qui le nomme
   et propose `tests/lents.txt`. Un niveau au-delà de son budget : avertissement qui nomme les
   trois fichiers les plus lents.
3. Chaque passage ajoute une ligne au journal des mesures, dans le dossier commun git du dépôt
   (non suivi) : date, mode, branche, durée, attente de place, fichiers en délai, rejeux.
   `./verifier --mesures` le résume par mode (nombre, médiane, maximum) : la ligne « Mesures »
   de la passation en sort.
4. En fin de passage, en mode complet et en CI : le nombre de fichiers de test par niveau
   (commit, CI, lents), relevé de la pyramide. Pas de règle de proportion : une mesure.

### 4. Auto-tests sans `./verifier` réel (0018 (b), point 5 ; 0031, point 6)

1. Le verrou, les délais, les budgets et le journal se testent dans
   `outils/test_verrou_poste.py` (unittest), avec de fausses étapes de quelques dixièmes de
   seconde, une horloge injectée et un dossier de places jetable.
2. Aucun test de ce dépôt ni du modèle ne lance `./verifier` complet d'un projet réel. Les
   tests de `./verifier` restent dans `outils/tester_verifier.sh`, sur un projet jetable.

### 5. Niveaux des crochets et de la CI (0031, points 2 et 4 ; extension d'Ak, 0028)

1. Envoi de la principale (Q3) : `pre-push` joue `./verifier --plage`, comme pour toute autre
   branche, base le sha distant de la principale ; la CI de la principale joue la suite. La
   vérification complète ne tourne plus sur le poste à l'envoi. La mesure de l'essai du projet A
   (registre/0028) confirme ou infirme le point avant la clôture de cette fiche.
2. Fusion sur la principale (Q4), `pre-merge-commit`, et `pre-commit` quand il conclut une
   fusion en conflit : contrôles de fichiers de la plage fusionnée, sans tests ; puis la
   dernière CI (`WORKFLOW_CI`) du commit fusionné, lue par `gh` : verte, accepté ; rouge,
   refusé ; en cours ou absente, refusé avec « attendre la CI de la branche ». `gh` absent,
   réseau ou CI illisible : `./verifier --fusion` en local, sous le verrou, et un avertissement.
   La garde de la principale rouge (M-34, 0018 (a)) reste en premier.
3. Gabarit `modele/.github/workflows/verifier.yml` : à chaque envoi, `./verifier --fusion`
   (tous les tests sauf `tests/lents.txt`), délai du job réglé sur le budget du niveau CI ; un
   second job, chaque nuit et à la main (`workflow_dispatch`), joue `./verifier` complet, lents
   compris.
4. La principale reste protégée par la CI, pas par le poste : M-34 et le crochet de 0018 (a)
   restent. La protection de branche de GitHub (« required status checks ») est écartée : elle
   refuse l'envoi direct d'un commit de fusion local, qui n'a pas encore de CI.

### 6. Ce dépôt (bancs d'intégration)

1. `outils/tester_crochets.sh`, `outils/tester_crochets_plage.sh`, `outils/tester_verifier.sh`
   et `outils/tester_installateur.sh` tournent en entier dans `verifier-depot`, seule juge.
2. Chacun accepte un critère, `--critere C5`, et ne joue alors que la mise en place commune et
   ce critère : le passage local ciblé, sans place du verrou.
3. Lancé en entier sur le poste, un banc prend une place du verrou, par `verrou_poste.py`.

### 7. Règles et doc (discipline des règles)

1. Sortent, remplacées par le verrou : G-20 et M-37 (« une suite lourde à la fois »), la phrase
   correspondante des garde-fous de la skill chantier, et la candidate K-22.
2. G-10 et M-23 disent « la vérification de ton niveau » ; CH-39 renvoie aux niveaux. Le
   conflit noté par registre/0032 se ferme sans règle de plus.
3. Entre, au `modele/CLAUDE.md`, « Tests » : « Un test attend une condition, jamais une
   durée. » Échec : E-61, E-63. Elle complète M-20 ; une phrase plus longue du socle sort si le
   budget de 400 mots l'exige.
4. Ports et dossiers temporaires par session (0031, point 7) : hypothèse, sans échec vécu ;
   elle va dans `guide/`, pas dans un `CLAUDE.md`.
5. `guide/outillage.md` décrit les niveaux et leurs budgets ; `guide/migration.md` dit comment
   un projet passe aux niveaux ; CHANGELOG ; `python outils/estampiller_modele.py`.

## Critères d'acceptation

Testés dans `outils/test_verrou_poste.py` (V), `outils/tester_verifier.sh` (T) et les bancs
de crochets (K), sur un projet jetable. Joués en CI par `verifier-depot`.

- V1. Deux processus demandent la seule place : le second attend, puis l'obtient quand le
  premier rend la sienne ; son message nomme le premier.
- V2. Le premier tué (`kill -9`, `TerminateProcess`) : le second obtient la place en moins
  d'une seconde, sans nettoyage.
- V3. Avec N = 2 : deux tiennent une place, le troisième attend.
- V11. Fichier `places` absent : une place. À 2 : deux processus lancés depuis deux dépôts
  jetables différents tiennent chacun une place, le troisième attend. Contenu illisible : une
  place et un avertissement qui nomme le fichier.
- V4. Attente maximale dépassée (horloge injectée) : code « place non obtenue », distinct du
  code d'échec.
- V5. `--rapide`, `--plage` et la variable `CI` ne prennent aucune place (T).
- V6. Une fausse étape qui dépasse son délai : étiquetée « délai », rejouée une fois, comptée ;
  rejeu vert, code 0 et un avertissement ; rejeu en délai, échec « délai ».
- V7. Un échec ordinaire n'est pas rejoué.
- V8. Un fichier au-delà du budget par fichier (horloge injectée) : avertissement qui le nomme
  et propose `tests/lents.txt`, code 0.
- V9. Le journal gagne une ligne par passage ; `--mesures` rend nombre, médiane et maximum.
- V10. `outils/test_verrou_poste.py` entier sous 10 s sur le poste, sous 5 s en CI (durée de
  l'étape de CI).
- T1. Aucun test de `outils/` ne lance `./verifier` complet d'un projet réel : recherche dans
  les sources, et durée de `tester_verifier.sh` en CI sous 30 s.
- K1. Envoi de la principale avec un test rouge hors de la plage : accepté, aucun test hors de
  la plage lancé ; secret dans la plage : refusé (banc de crochets).
- K2. Fusion sur la principale, faux `gh` : commit fusionné à CI verte, acceptée sans test
  lancé ; rouge, refusée ; en cours, refusée avec « attendre » ; `gh` absent, `--fusion` local
  joué, sous le verrou. Après conflit (`pre-commit`) : mêmes effets.
- K3. `outils/tester_crochets.sh --critere C5` ne joue que C5 ; sous 60 s sur le poste.
- K4. Gabarit de CI : `verifier.yml` porte le job de nuit des tests lents (lecture du fichier
  par le banc) ; un test nommé dans `tests/lents.txt` ne tourne pas au niveau CI.
- R1. `wc -w modele/CLAUDE.md global/CLAUDE.md` ne monte pas (sortie collée avant et après).

## À tester

- Attendu : aucune vérification tombée en faux échec par délai quand deux sessions vérifient ;
  aucune pause demandée entre sessions ; chaque niveau sous son budget.
- Mesure : à la passation de vague, `./verifier --mesures` (attentes de place, délais, rejeux,
  durée médiane et maximale par mode). Avant : envoi de la principale du projet A en 907 s
  (complet), commit en 109 s (registre/0028).
- Essai : le projet A à sa migration, puis un second projet.

## Sources

Consultées le 2026-12-08 pour 0018 (b) : BashFAQ 045 (Wooledge) ; `lock-and-run.sh` de GCC ;
documentation de `filelock` et de `fasteners` ; manuel de GNU make, « POSIX Jobserver » ;
Jenkins « Throttle Concurrent Builds » ; arXiv 2402.05223 ; étude des tests système de SAP HANA
(TUM) ; GitLab, « Unhealthy tests » ; Google Testing Blog, mai 2016 ; VS Code, « Dealing with
Test Flakiness ».

## Retour du projet A (2026-12-08)

- Essai d'Ak : quatre envois de la principale de 10 à 11 s ; aucune CI de la principale rouge.
- E-71 : les auto-tests du vérifieur du projet passent dans `tests/lents.txt`, sautés par
  `--fusion`, joués par la CI ; fusion de la principale dans une branche en 92 s, de la branche
  dans la principale en 85 s. E-74 : tests lancés pendant un crochet. Les deux relèvent de
  cette fiche : fusion jugée par la CI (point 5.2), verrou (point 1), budgets (point 3).
- Question du projet : `tests/lents.txt` reste-t-il ? Réponse : oui. Il devient le mécanisme du
  modèle pour les tests au-delà du budget par fichier : sautés au niveau CI, joués par le job de
  nuit (points 3.2 et 5.3). Les auto-tests du projet le quittent quand ils passent sous le budget
  de 10 s par fichier, réécrits avec de fausses étapes (point 4) ; leur présence dans le fichier
  se mesure à la migration, elle ne se décide pas d'avance.

## Avancement

Partie indépendante de 0018 (a), faite le 2026-12-08 : point 1 et critères V1 à V4, V10, V11.
- `modele/.githooks/verrou_poste.py` ; tests `outils/test_verrou_poste.py` (V1 à V4, V11) et
  `outils/test_verrou_poste_contrat.py` (contrat), joués par le job `verrou` de
  `verifier-depot.yml` (Linux) ; macOS le sera par `controles.yml` après 0018 (a).
- V10 : 20 tests en 3,6 s sur le poste (`Ran 20 tests in 3.585s`), étape de CI en 2,2 s
  (run 48049991935, relevé de la revue).
- Revue : deux tours ; tour 1 NE PASSE PAS (tampon de version absent, CI rouge ; deux cassures
  invisibles : BOM, `attente_max`), tour 2 PASSE.
- Coût à ce jour, sous-agents au harnais : tests 163 648, code 161 020, revue 157 653.

Décisions prises hors spec par la session du chantier, à confirmer par l'auteur :
- Dossier des places par défaut `~/.config/vibe-coding/places` (hors d'AppData), variable
  `VIBE_PLACES` ; code « place non obtenue » 75 (`EX_TEMPFAIL`), aussi pour un dossier
  inutilisable.
- La place suit la commande : sous POSIX, le lanceur cède son processus à la commande
  (`exec`, descripteur hérité) ; la place reste tenue tant qu'un descendant qui l'a héritée vit.
  Sous Windows, le lanceur entre dans un job « kill on close » avant de lancer la commande : tué,
  il emporte la commande et ses descendants. Sans cela, tuer le lanceur libérait la place
  pendant que la suite tournait encore.
- Dépôt nommé dans le message d'attente : le dépôt principal d'un worktree
  (`--git-common-dir`), pas le nom du worktree.

Après la fusion de 0018 (a) (656a8d4), le 2026-12-08 : points 1.3, 2, 3, 5, 6 et 7.
- Phase A, `modele/.githooks/lancer_tests.py` (délais, rejeu, budgets, journal, `--mesures`) et
  `./verifier` (budgets en tête, `--un-test`, relance sous le verrou) : V6 à V9 dans
  `outils/test_lancer_tests.py` (la spec disait `test_verrou_poste.py` : trois fichiers au lieu
  d'un, pour la limite de 500 lignes) ; V5 et K4 dans `outils/tester_verifier.sh`.
- Phase B, crochets et gabarit `verifier.yml` : K1, K2 dans `outils/tester_crochets.sh` ; C4 et
  C27 révisés, ils figeaient la vérification complète à l'envoi de la principale. Le point 5.1
  règle le point 6 reçu de 0018.
- Phase C, bancs : `--critere`, verrou en entier ; tests Python dans `controles.yml` (Linux et
  macOS) ; crochets sous bash 3.2 dans le job `bash32` (règle le point 5 reçu de 0018).
- Phase D, règles et doc. R1 (`wc -w modele/CLAUDE.md global/CLAUDE.md`) : avant 813 et 713,
  après 808 et 695.
- Mesures en CI, run 48061212454 (20c3c01) vert : `tester_verifier.sh` en 6 à 8 s (T1, sous
  30 s) ; K3 (`tester_crochets.sh --critere C5`) en 15 s ; étape des tests Python, `Ran 39
  tests in 4.877s`. Run 48064855926 (8ad9112), après les corrections de la revue finale :
  `Ran 42 tests in 5.429s`, tests POSIX compris ; `tester_verifier.sh` en 7 s, K3 en 13 s. T1, recherche : aucun
  `outils/test*.py` ne lance `./verifier`.
- Revue finale, tour 1 : NE PASSE PAS (tests de `tests/lents.txt` lancés en `--rapide` et
  `--plage` ; fusion en conflit hors principale sans place ; test orphelin sans place sous
  POSIX) : corrigés, avec leurs tests (L1, V5 en fusion en conflit, `ArretDuLanceur`) ; tour 2
  PASSE. Le banc de V5 en conflit a demandé trois envois : crochets du projet jetable, puis
  identité de git absente en CI.
- Coût à ce jour, sous-agents au harnais (`subagent_tokens`, phases du verrou comprises) : tests
  507 136, code 700 332 (corrections de la revue finale comprises), revue 377 344, bancs et doc
  352 186 ; total 1 936 998, au-delà de l'estimation corrigée (1792 milliers) avant même la
  session du chantier. `cout_reel` se relève à la clôture par `outils/cout_chantier.py`.
- Cause de l'écart : défaut évitable par le processus, chantier de cinq mécanismes d'un bloc
  (verrou, délais, budgets et journal, niveaux des crochets, bancs) ; cas d'essai de
  registre/0036 (découpe d'un chantier).
- Écart : un agent seul a écrit tests puis code pour les corrections du tour 1 de la revue
  finale, au lieu de deux.

Écarts à la spec, pour l'auteur :
- K3 : `tester_crochets.sh --critere C5` en 118 s sur le poste (plafond 60 s), 15 s en CI. Piste
  non suivie : les commits préparatoires de `conflit()` sans crochets, contraire à l'en-tête du
  banc (« Commits et envois passent par git »).
- `tester_installateur.sh` n'a pas d'identifiants de critère : il refuse tout `--critere`.
- V10 non tenu en CI : l'étape commune aux trois fichiers de tests Python (verrou, contrat,
  `lancer_tests.py`) dure 5,4 s pour 5 s ; sur le poste, 6,1 s pour 10 s. Piste : séparer
  l'étape du verrou.
- `pre-merge-commit` lit les branches fusionnées dans `GIT_REFLOG_ACTION`, que git ne remplace
  pas s'il est déjà posé (`git pull`, script) : la fusion retombe alors sur `--fusion` en local.
- Le budget de 400 mots par CLAUDE.md était déjà dépassé avant ce chantier (808 et 695).
- M-34 lit la dernière CI de `verifier.yml` sur la principale, job de nuit compris : un test
  lent rouge la nuit bloque les fusions jusqu'à une réparation.
- Après un conflit sur la principale, `pre-commit` contrôle la plage de la branche fusionnée,
  pas l'index résolu ; la résolution est contrôlée au `pre-push` (fusion contre son premier
  parent).
- `~/.claude/CLAUDE.md` du poste garde G-20 et l'ancien G-10 tant que le projet A n'a pas
  migré : à retirer à la main après la migration.

## Reste

- L'essai au projet A à sa migration : la mesure confirme ou infirme le point 5.1 (envoi de la
  principale par `--plage`) avant la clôture ; puis un second projet.
- `verifier-macos` (indicatif) ne tourne pas sur les branches : `flock`, `killpg` et les bancs
  sous le vrai macOS se jouent après fusion.
- Reçus de la troisième revue de 0018 à sa fusion (656a8d4), le 2026-12-08, réglés par les
  phases C et B (voir « Avancement ») :
  - les bancs `tester_crochets.sh`, `tester_crochets_plage.sh`, `tester_verifier.sh` n'ont jamais
    été joués sous bash 3.2 avant fusion ; seul `verifier-macos` le fait, après coup ;
  - `git push origin b:main` déclenche la vérification complète, qui contrôle le disque (la
    branche sortie) et non le commit poussé. Le point 5.1 (la principale passe par `--plage` sur
    le sha envoyé) le règle.

## Tranché

- 2026-12-08, l'auteur du dépôt : un système de vérification robuste et proportionné, pour le
  modèle et pour ce dépôt ; regrouper 0018 (b), les points 2, 3, 4 et 7 de 0031 et l'extension
  d'Ak dans cette fiche ; les bancs de ce dépôt tournent en CI, avec en local un passage ciblé
  sur un critère.
- 2026-12-08, l'auteur du dépôt, questionnaire de la spec :
  - Q1, budgets : « Proposés » : commit 20 s ; envoi 60 s ; CI 10 min ; lents 30 min ;
    fichier de test 10 s ; délai d'un fichier, 5 × son budget.
  - Q2, verrou : « 1 place, 30 min » d'attente au plus avant « place non obtenue ».
  - Q3, envoi de la principale : « Plage, CI seule juge », écrit maintenant ; la mesure du
    projet A le confirme avant la clôture.
  - Q4, fusion sur la principale : « CI verte de la tête » fusionnée ; `gh` absent ou réseau,
    `--fusion` en local sous le verrou.
- 2026-12-08, l'auteur du dépôt : spec « Validée ». La question annonçait 19 critères ; le
  compte (`grep -c -E '^- [VTKR][0-9]+\.'`) en donne 16 : V1 à V10, T1, K1 à K4, R1.
- 2026-12-08, l'auteur du dépôt, sur la capacité des postes : « Oui, inscris-le ». Le nombre de
  places, commun au poste, ne se règle plus en tête de `./verifier` de chaque projet (deux
  projets pourraient en déclarer deux différents pour les mêmes places) : il se lit dans le
  dossier des places, 1 par défaut, modifiable à la main. Point 1.3 et critère V11.
- 2026-12-08, l'auteur du dépôt, à la passation de vague : décisions prises hors spec « Valider
  tout » (dossier `~/.config/vibe-coding/places`, `VIBE_PLACES`, code 75 ; la place suit la
  commande ; tests lents jamais lancés en `--rapide` ni en `--plage` ; `--rapide` sous le verrou
  pendant une fusion en conflit). Écarts K3 (118 s sur le poste pour 60 s, 15 s en CI) et V10
  (5,4 s en CI pour 5 s) : « Accepter, noter », revus à l'essai au projet A.
