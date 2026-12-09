# 0052 — Signal au démarrage : actions non appliquées, commits non lus

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-09` | 326 | 694 | `claude-opus-5-5` |

Ouverte le 2026-12-09 par la session maître, non lancée. Origine : une proposition de l'auteur, née dans la session du chantier 0048, en trois fiches, une par mécanisme (celle-ci et les deux autres parmi 0051, 0052 et 0053).

Lancée le 2026-12-09 en session à part d'une session maître, branche `chantier/0052`, partie de
`chantier/0051` (`b0ae375`), dans le worktree de la session. Suit 0053. En parallèle : 0049 ; le
CHANGELOG, `guide/outillage.md` et `guide/tour-de-controle.md` sont partagés.

Estimation brute, point par point : spec et relecture 40 ; tests (module, script, hook) 120 ;
code 120 ; CI 10 ; guide et CHANGELOG 20 ; revue 100 ; fiche et clôture 30. Somme 440, × écart
médian 0,74 (relevé dans registre/0051, même jour) : **326**.

Découpe : déjà faite (0051, 0052, 0053). Idées du backlog : ce dépôt n'en tient pas ; aucune
ligne « remplacer » dans les « Reste » du registre.

Architecte : appelée, cas « aucun fichier de blocs » (`python
global/skills/architecte/outils/carte.py --racine .` : « Aucun fichier de blocs : un bloc par
dossier de premier niveau », 10 blocs sans budget, plafond par fichier : aucun). Non jouée :
l'option recommandée de la question « Architecte » du second appel, retenu par « Tout tel quel »
sans être posé (skill chantier, étape 3) ; le plafond de 500 lignes par fichier du `CLAUDE.md`
du dépôt tient lieu de budget, et un `blocs.json` du dépôt reste hors de ces chantiers (0049
travaille la skill architecte). Ajout estimé, `wc -l` : `global/hooks/maj-main.py` 168 → ~230 ;
`outils/migrations.py` neuf, ~150 ; `outils/signal_demarrage.py` neuf, ~120 ; tests neufs,
~250 chacun ; `.github/workflows/controles.yml` 105 → ~111. Tous sous 500.

État de référence (session à part : garde et tests touchés, la suite complète est la CI) :
`python .githooks/garde_publication.py --disque` sort en 0 ; `python
outils/tester_lire_projets.py` : « 0 échec(s) » ; `maj-main.py` n'a aucun test.

## Constat

| Sens | Quoi | Automatique ? |
|---|---|---|
| dépôt → projet | skills et hooks | oui : reliés à `~/.claude`, mis à jour au démarrage par `global/hooks/maj-main.py` |
| dépôt → projet | fichiers copiés, actions côté projet | non : `guide/migration.md` doit être lu par une session du projet |
| projet → dépôt | constats, mesures | à moitié : la skill de dépôt prendre-en-compte lit et trie, sur demande |

Cas déclencheur : la skill chantier 1.11 (registre/0048) suppose au backlog du projet un type de ligne « refacto » et des lignes « remplacer X par le module partagé ». Cette action côté projet n'est écrite qu'en prose, dans la section `global/` du guide de migration. Le projet A a reçu la skill à la fusion, sans ce type de ligne : l'action lui a été transmise à la main le 2026-12-09.

Écarté pour les trois fiches : la migration appliquée automatiquement (elle modifierait des fichiers adaptés par le projet sans l'accord de l'humain), le tri automatique des retours (il ne passerait pas par le questionnaire de l'auteur), une tâche planifiée (le signal au démarrage ne coûte rien quand il n'y a rien).

## À faire

- `global/hooks/maj-main.py` : dans un projet, une ligne au contexte du type « projet en 4.7, N actions de migration non appliquées (M48-1…) », calculée à partir du tampon « Modèle vibe-coding X.Y » et des identifiants notés au journal (fiche 0051).
- Dans ce dépôt : une ligne par projet de la liste locale, « projet A : N commits non lus depuis <commit> », calculée en lecture seule, par le calcul de `outils/lire_projets.py` sans marquer.
- Le hook ne modifie rien. Après la modification : `py_compile`, puis un essai sur un dépôt jetable (`CLAUDE.md` du dépôt : une erreur y coupe le signal sans prévenir).
- Dépend de 0051 (le format des identifiants).

## Spec

Écrite par la session, relue par un sous-agent neuf avant l'écriture : 12 points, dont 1 bloquant
(délai total du hook), tous repris. Dépend de 0051 (format), mené après lui.

1. **Module `outils/migrations.py`**, fonctions pures sur du texte, aucune écriture, aucune
   lecture de fichier :
   - `version(texte)` : tuple d'entiers de « X.Y[.Z] » (4.10 après 4.9) ;
   - `version_modele(changelog)` : le premier titre `## X.Y` du CHANGELOG (« À paraître » sauté) ;
   - `version_projet(journal)` : le tampon `Modèle vibe-coding X.Y` dans les cinq premières lignes
     du journal (précédé ou non de `# `, suivi ou non d'un texte), ou None ;
   - `actions(guide)` : les lignes de table dont la première cellule est un identifiant
     `M\d+-\d+` (backticks facultatifs), cellules séparées par une barre non précédée de `\`,
     chacune avec la version cible de sa section (`## De X à Y` → Y ; titre contenant « à
     paraître » ou « version suivante » → None, plus récente que toute version), son texte et sa
     mesure ; une action dont « À faire » commence par « (retirée) » est sautée ;
   - `notees(journal)` : {identifiant: statut} des sous-puces de toute puce `Migrations
     appliquées :`, plus la ligne `Migrations comprises à la copie :` (statut « appliquée »).
     Tolérances : backticks, majuscules, statut sans accent (`appliquee`, `ecartee`) ; « aucun »
     et « aucune » ignorés ; statut inconnu gardé tel quel (l'action est notée) ;
   - `dues(actions, version)` : les actions dont la cible est postérieure à la version du projet
     (toutes si la version est None) ;
   - `ligne_migration(guide, changelog, journal)` : la ligne du hook, ou None. Quand il y a quelque
     chose à dire : « vibe-coding : projet en 4.6, modèle en 4.7 ; 2 actions de migration non
     notées (M48-1, M51-1), voir guide/migration.md du dépôt du modèle ». Version absente :
     « version inconnue (pas de tampon dans JOURNAL_METHODE.md) ». Projet à la version du modèle
     et aucune action due non notée : None. Projet derrière le modèle sans action non notée : la
     ligne ne dit que les versions.
2. **Script `outils/signal_demarrage.py`**, appelé par le hook, lecture seule, code 0 sauf erreur
   d'usage :
   - `--projet DOSSIER` : lit `JOURNAL_METHODE.md` par `git show <branche>:JOURNAL_METHODE.md`
     (branche : `origin/HEAD`, sinon `main`, sinon `master`, sinon `HEAD`) dans le dossier, et
     `guide/migration.md` et `CHANGELOG.md` sur le disque du dépôt qui porte le script ; imprime
     la ligne de `ligne_migration`, ou rien. Pas de journal : rien. Erreur de lecture : « vibe-
     coding : signal de migration impossible (<raison>) », code 0 ;
   - `--non-lus` : importe de `lire_projets.py` le chargement de la liste locale par défaut et la
     résolution des commits (sans `--marquer`, sans lire aucun fichier des projets), puis pour
     chaque projet compte `<dernier commit lu>..<tête>` (`git rev-list --count`,
     `GIT_OPTIONAL_LOCKS=0`) : « vibe-coding : projet X, N commits non lus depuis <hash court> :
     prends en compte projet X » si N > 0. Liste absente : rien. Une erreur sur un projet : sa
     ligne « vibe-coding : projet X illisible (<raison>) », les autres projets continuent.
3. **`global/hooks/maj-main.py`** : après l'examen des dépôts (inchangé), le signal, sans rien
   modifier, ses lignes ajoutées au contexte et à l'écran :
   - le dépôt du modèle est le dossier principal qui contient le hook (chemin réel), sans exiger
     de remote `origin` ;
   - session dans le dépôt du modèle : `signal_demarrage.py --non-lus` ; ailleurs, si
     `JOURNAL_METHODE.md` existe à la racine du dossier principal de la session :
     `signal_demarrage.py --projet <dossier principal>` ; sinon rien, sans lancer Python ;
   - lancement : `sys.executable -B` (aucun `__pycache__` écrit), entrée nulle, sans fenêtre,
     sortie dans un fichier temporaire supprimé après lecture, jamais dans un tube ;
   - échéance : le hook note son départ ; le signal ne part que s'il reste au moins 12 s sur les
     30 s déclarées, avec un délai égal à ce qui reste moins 3 s ; sinon, ou au délai dépassé :
     « vibe-coding : signal non calculé (délai) » ;
   - une erreur du signal ne coupe pas le reste : journalisée, dite par une ligne « vibe-coding :
     signal impossible (<erreur>) » ; le hook sort toujours en 0 ;
   - son docstring dit le signal.
4. **Tests d'abord** : `outils/test_migrations.py` (unittest : fonctions et `signal_demarrage.py`)
   et `outils/test_maj_main.py` (unittest : le hook lancé par `subprocess` sur des dépôts jetables
   du dossier temporaire : un dépôt du modèle jetable qui porte une copie du hook et de tous les
   `outils/*.py` hors tests, un `guide/migration.md` et un `CHANGELOG.md` de fixture ; un projet
   jetable ; `HOME` et `USERPROFILE` sur un dossier jetable ; jamais ce dépôt ni `~/.claude`).
   Deux étapes dans `.github/workflows/controles.yml`, comme celle du relevé du coût.
5. **Guide** : `guide/outillage.md`, paragraphe du hook : les deux signaux, sans nommer de fichier
   de `outils/` ; `guide/tour-de-controle.md` : le signal au démarrage. CHANGELOG, « À paraître ».

### Critères

- B1 : projet en 4.6, guide avec une section 4.6 → 4.7 sans identifiant et une section à paraître
  `M48-1`, `M51-1`, journal qui note `M51-1 | appliquée | …` : la ligne dit 4.6, 4.7, une action,
  `M48-1`.
- B2 : projet en 4.7, actions dues toutes notées (dont une par la ligne des migrations comprises) :
  aucune ligne.
- B3 : action d'une section `De 4.7 à 4.8` : non due en 4.8, due en 4.7 ; 4.10 postérieure à 4.9.
- B4 : journal sans tampon : « version inconnue », toutes les actions non notées.
- B5 : dossier sans `JOURNAL_METHODE.md` : aucune ligne, et Python n'est pas lancé pour le signal.
- B6 : variantes lues : « (retirée) » sautée, `\|` dans une cellule, `ecartee`, « aucun ».
- B7 : session dans le dépôt du modèle, liste locale d'un projet jetable en retard de 2 commits :
  « projet A, 2 commits non lus depuis <hash court> » ; à jour : rien ; liste absente : rien ; un
  second projet au dossier absent : sa ligne « illisible », la ligne du premier reste.
- B8 (garde) : le hook ne modifie rien : liste locale, projet et dépôt jetables (fichiers et
  `.git`), par empreinte, identiques avant et après ; aucun `__pycache__` créé.
- B9 (garde) : `outils/signal_demarrage.py` absent ou en erreur : le hook sort en 0, dit
  « signal impossible » ; avec un `origin` jetable (dépôt nu local) en avance d'un commit, le
  dépôt est quand même avancé et sa ligne rendue.
- B10 (garde) : le signal ne part pas s'il reste moins de 12 s (échéance réglable dans le test
  par une variable d'environnement de test).
- B11 : `python -m py_compile global/hooks/maj-main.py`, puis un essai du hook sur un projet
  jetable du scratchpad, sortie collée dans la fiche, chemins remplacés par `<scratchpad>`.
- B12 : garde `--disque` en 0 ; aucune skill modifiée ; chaque fichier sous 500 lignes.

Écart à la skill chantier (étape 4) : la spec est écrite par la session et relue par un
sous-agent neuf, comme un texte seul, pour tenir les trois specs d'un seul questionnaire.

Tests (sous-agent, rôle tests), commit `92755e8` : `outils/test_migrations.py` 33 tests,
`outils/test_maj_main.py` 15 tests ; rejoués par la session avant le code, `PYTHONIOENCODING=utf-8
python -m unittest outils/<fichier>` : « FAILED (failures=26) » et « FAILED (failures=12) »,
aucune erreur d'import (`grep -c "^ERROR:"` : 0 et 0). Passaient déjà, sur des bouchons qui ne
disent rien : les cas « rien à dire » (B2, B5, projet à jour, liste absente) et l'avance rapide
de B9 (le test échouait sur la ligne « signal impossible » absente).

Code (sous-agent, rôle code), commit `87ded15` : `PYTHONIOENCODING=utf-8 python -m unittest
outils/test_migrations.py outils/test_maj_main.py` : « Ran 48 tests », OK ; tests non modifiés.
`wc -l` : `outils/migrations.py` 150, `outils/signal_demarrage.py` 135, `global/hooks/maj-main.py`
254. Décisions du codeur hors spec : « 1 commit non lu » au singulier ; une liste locale
présente mais illisible rend « liste des projets illisible (<raison>) » ; un CHANGELOG sans
version rend « modèle en version inconnue » ; un projet sans tampon garde sa ligne même tout
noté ; la sortie d'erreur du script va dans le même fichier temporaire, sa dernière ligne dans
« signal impossible (code N : …) » ; `signal_demarrage.py` importe aussi `git` de
`lire_projets.py`, et ne reprend pas `resoudre_depuis`, qui imprime sur la sortie standard.

B11, essai du hook sur des dépôts jetables du scratchpad : `python -m py_compile
global/hooks/maj-main.py` code 0 ; copie du hook, de `outils/*.py` hors tests, du guide et du
CHANGELOG de la branche dans un dépôt du modèle jetable, projet jetable en 4.6 qui note
`M51-1 | appliquée`, `HOME` jetable :

```
$ echo '{"cwd": "<scratchpad>/projet"}' | python <scratchpad>/modele/global/hooks/maj-main.py
{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "vibe-coding : projet en 4.6, modèle en 4.7 ; 5 actions de migration non notées (M42-1, M45-1, M46-1, M46-2, M48-1) : voir guide/migration.md du dépôt du modèle."}, "systemMessage": "…même ligne…"}
$ echo '{"cwd": "<scratchpad>/modele"}' | python <scratchpad>/modele/global/hooks/maj-main.py
{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "vibe-coding : projet A, 1 commit non lu depuis 640dc35 : prends en compte projet A."}, "systemMessage": "…même ligne…"}
```

Code 0 les deux fois ; aucun `__pycache__` dans `outils/` du dépôt jetable (`ls | grep -c
pycache` : 0).

CI de la branche, verifier-depot 48314441038, sur `d10336f` : verte ; les deux étapes nouvelles
de `controles.yml` y ont joué (« ✓ Signal de migration et commits non lus », « ✓ Hook maj-main,
signal au démarrage »).

Revue 1 (sous-agent neuf, avec cassures) : NE PASSE PAS. Deux cassures restaient vertes, chacune
un bloquant de test : l'enfant non tué au délai, et les versions comparées en chaîne dans le
calcul du retard (4.10 contre 4.9). Sept remarques : tête de puce « Migrations appliquées »
tolérée entre backticks, en gras, sans accent ; « (retirée) » entre backticks ou sans accent ;
identifiant en tête du premier champ ; liste locale mal formée ; échec de `git show` autre que
« absent » dit ; BOM écrit par échappement ; docstring du hook sans renvoi au registre. Six
cassures sur huit rougissaient (sans `-B`, `dues` en chaîne, exception remontée jusqu'à `main`,
seuil de 12 s ignoré, un projet en erreur qui arrête les autres, statut sans accent).

Corrections (sous-agent, rôle corrections) : tests `2ef864e` (chacun vu rouge sur le code d'avant
ou sur sa cassure), code `77fbf9d` ; en plus, l'examen et le fetch des dépôts isolés du signal
(une erreur de l'un n'empêche plus l'autre, test `Isolement`). `PYTHONIOENCODING=utf-8 python -m
unittest outils/test_migrations.py outils/test_maj_main.py` : « Ran 59 tests », OK. CI
verifier-depot 48317847181, sur `77fbf9d` : verte.

Revue 2 (sous-agent neuf, avec cassures) : PASSE ; trois cassures, toutes rouges (isolement
d'`examen()` retiré, `ls-tree` remplacé par un `show` direct, enfant non tué). Deux remarques
reprises par la session (`6f5a038`) : les BOM des données de test écrits par échappement ;
`MAJ_MAIN_DELAI_TOTAL` des deux tests de délai de 13 à 15 s, pour qu'une machine lente lance
encore le signal. Suites rejouées : OK.

Après : `wc -l` : `global/hooks/maj-main.py` 274, `outils/migrations.py` 172,
`outils/signal_demarrage.py` 165, `outils/test_migrations.py` 493, `outils/test_maj_main.py` 285 ;
`python .githooks/garde_publication.py --disque` sort en 0 ; aucune skill modifiée.

Mesure : partielle (trois chantiers dans une session). Clôture : les cinq sous-agents du
chantier, `python -I modele/outils/cout_chantier.py <les cinq transcriptions>` :

```
fichiers lus : 0 session, 5 sous-agents, 0 ligne illisible
total : 634 (634374 tokens : entrée, création de cache, sortie)
cache : 11345 (11345103 tokens lus en cache, hors total)
rôles :
  tests : 165 (164787)
  code : 113 (112638)
  revue : 209 (209231)
  corrections : 148 (147718)
reprise : 37 % après la coupure du 2026-12-09T13:47:44Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0052
```

plus la moitié de la session entre la clôture de 0051 et celle-ci, partagée avec 0053
(`--depuis 2026-12-09T13:30:03Z --jusqua 2026-12-09T14:05:30Z`, rôle session : 121) : 60.
`cout_reel` 634 + 60 = 694, au-delà du double de l'estimation (×2,13). Cause de l'écart :
défaut évitable par le processus : deux gardes de la spec (l'enfant tué au délai, l'ordre des
versions dans le retard) n'avaient pas de test qui casse, trouvées à la revue ; un tour de revue
et une passe de corrections de plus (148 + 209 de revue pour 100 estimés). Hors écart médian
(mesure partielle).

## Reste

- `outils/test_migrations.py` est à 493 lignes : le prochain ajout le scinde.
- `migrations.statut_de` : un premier champ « M48-1. » rend le statut « . » (l'action compte
  comme notée, sans effet sur la ligne) ; à rendre vide quand le reste n'a pas de lettre.
- Un projet ouvert entre deux versions reçoit la ligne « Migrations comprises à la copie » ; un
  projet ouvert avant 0051 et déjà à jour par message (projet A et `M48-1`) verra l'action
  signalée jusqu'à sa note « avant les identifiants » (guide de migration, étape 7).
- Cause « défaut évitable par le processus » : une fiche `defaut` de méthode est due selon la
  convention ; à ouvrir par la session maître (gardes de la spec sans test qui casse, malgré
  l'étape 5 de la skill chantier).
- Le hook n'agit qu'une fois `chantier/0052` dans main : `global/hooks/` est relié à `~/.claude`
  depuis le dossier principal.

## Tranché

- 2026-12-09, l'auteur du dépôt : les trois fiches ouvertes, « Tout tel quel » ; le projet note les actions appliquées dans son journal de méthode, puce du bloc de vague ; le type de ligne « refacto » transmis tout de suite au projet A par un message.
- 2026-12-09, l'utilisateur, au questionnaire commun des trois chantiers, « Tout tel quel » :
  version du projet lue au tampon du journal ; specs validées telles qu'écrites (note partagée de
  la session) ; options recommandées du second appel, non posé : la ligne « Migrations comprises
  à la copie » (0051), et l'architecte non jouée (plafond de 500 lignes, `blocs.json` du dépôt
  hors de ces chantiers).
