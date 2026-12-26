# 0038 — Contrôles du dépôt proportionnés au changement

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `outils` | `clos 2026-12-08` | 855 | 464 | `claude-opus-5-5` |

Méthode : skill complète

Écart médian, `python -I modele/outils/cout_chantier.py --ecart registre` (2026-12-08) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0025, clos 2026-12-08 : cout_estime 50, cout_reel 668, ×13,36
  0037, clos 2026-12-08 : cout_estime 802, cout_reel 180, ×0,22
médiane : ×6,79
moins de cinq chantiers retenus : 2
chantiers clos écartés :
  0006, clos 2026-11-27 : non recomptée
  0018, clos 2026-12-08 : partielle
```

Deux chantiers clos chiffrés seulement. Estimation : (a), du code (un script, ses tests, deux
workflows), brute 120 × 6,79 = 815 ; (b), texte seul, brute 40 sans multiplier (tranché de
l'étape 3) ; en tout 855.

Découpe : deux mécanismes (la CI, la skill chantier), pas plus de deux : le chantier reste entier.

État de référence (session à part, branche `chantier/0038` au départ de 0e5f248) :
`python .githooks/garde_publication.py --disque` sort en 0 sans message ;
`python outils/controler_versions_skills.py` : « aucune skill modifiée, accepté ».

Idées du backlog : ce dépôt n'en tient pas, rien à relever.

Clôture, `python -I modele/outils/cout_chantier.py --branche chantier/0038`, relevé avant le
commit de clôture :

```
total : 464 (464312 tokens : entrée, création de cache, sortie)
cache : 11179 (11178521 tokens lus en cache, hors total)
contexte le plus long : 184 (183997 tokens), session
rôles :
  session : 172 (171861)
  tests : 100 (100118)
  code : 83 (82711)
  revue : 110 (109622)
reprise : 10 % après la coupure du 2026-12-08T15:28:10Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0038, CI par chemins et skill
```

Sous l'estimation (×0,54) : l'écart médian ×6,79 ne reposait que sur deux chantiers. Déroulé :
aucune remontée de modèle (un seul modèle). Tests : 26 écrits rouges (script absent), 28 au
vert après la revue. Revue : deux tours ; le premier NE PASSE PAS, quatre cassures non vues par
les tests (étiquette, exception, base à la main, avertissement) et deux tournures de la skill,
corrigées par la session (petite correction, un fichier de tests) ; le second PASSE, les quatre
cassures rougissent. Hors spec, décisions du codeur : une erreur d'arguments joue tout en code 0 ;
une valeur vide de `--base` ou `--avant` vaut absente ; une valeur qui commence par `-` est
introuvable ; un événement inconnu joue tout, avec un avertissement ; si le job `chemins` lui-même
échoue, les jobs filtrés sont sautés et la CI finit rouge (pas de faux vert, mais la garde ne joue
pas dans ce cas).

Écart médian recalculé, `--ecart registre` sur la branche avant l'intégration de main : 0025
×13,36, 0037 ×0,22, 0038 ×0,54, médiane ×0,54, trois chantiers retenus.

Vérification (critère 7) :
- Envoi 15ec47d, `push`, passage 48092987556 : la branche change `.github/`, tout joue, vert ;
  `ecrans` seul a duré 4 min 08 (15:23:53 → 15:28:01).
- Lancement à la main sur la branche, `base` 15ec47d (diff : `outils/test_chemins_ci.py`,
  `global/skills/chantier/SKILL.md`), passage 48094266391 : vert en 32 s (15:29:56 → 15:30:28) ;
  `bash32` et `ecrans` sautés, les quatre bancs de `linux` sautés, la garde, l'installateur et
  les tests Python joués (`gh api …/actions/jobs/<id> --jq '.steps[]'`).
- Le script sur des commits réels, dans un clone jetable : envoi sur main 526a2c3..88f0519
  (`ECHECS.md`, fiche 0038) → `bancs=false`, `ecrans=false` ; 88f0519..0e5f248 (version 4.6,
  19 fichiers de `modele/`) → `bancs=true`, `ecrans=false`.

Ouvert le 2026-12-08 à la demande de l'auteur : « les tests ne sont toujours pas proportionnés
sur ce projet ». Échec E-80. Deux mécanismes, une partie chacun : la CI du dépôt (a), la skill
chantier (b). Le chantier se propose en deux fiches à son étape 3 s'il le faut (registre/0036).

## Constat

Mesures du 2026-12-08, sur ce dépôt :

| Niveau | Mesure | Commande |
|---|---|---|
| Commit, garde de publication | 0,45 s (`--disque`), 0,6 s (plage de 3 commits) | `date +%s%N` autour de la garde |
| Premier envoi d'une branche neuve | 6,9 s : la garde relit tout l'historique, 311 commits | idem, plage `0000…..HEAD` |
| CI `verifier-depot` | 63 passages dans la journée, 49,1 min en tout, 7 rouges | `gh run list --workflow verifier-depot --created 2026-12-08` |
| CI d'un commit de registre seul (0037, fiche et une ligne d'`ECHECS.md`) | les 4 jobs lancés ; sur main, `ecrans` en 3 min 38, la CI en 3 min 42 | `gh run view 48083618356 --json jobs` |
| Fusion | deux CI à la suite, branche puis main, même quand main n'a pas bougé | `gh run list --branch …` |
| Chantier 0037, texte seul (skill, guide, CHANGELOG) | 180 milliers de tokens, dont 81 pour la revue ; estimé à 802 sur l'écart d'un seul chantier de code | `outils/cout_chantier.py`, fiche 0037 |

Les crochets locaux sont proportionnés. La CI ne l'est pas : `verifier-depot` lance tous ses
jobs à chaque envoi (`on: push`, sans filtre), alors que seul `verifier-macos` filtre ses chemins.
La skill chantier n'a pas de voie pour un changement de texte seul. La session maître a ouvert une
session à part pour 0037, alors qu'une branche et un commit suffisaient, comme pour la 4.5.

## (a) CI par chemins

Le workflow joue à chaque envoi et finit vert : la session maître lit « CI verte » pour chaque
branche, et un workflow sauté se lirait « absent ». Le filtre porte donc sur les jobs, pas sur le
déclencheur. Un job sauté compte comme réussi.

Liste d'équivalence (registre/0036), à compléter et faire valider à la spec :

| Contrôle | Garanti avant | Garanti après | Écart à accepter |
|---|---|---|---|
| Garde de publication (CI) | à chaque envoi | à chaque envoi | aucun |
| Versions des skills | à chaque envoi | à chaque envoi | aucun |
| Installateur, HOME jetable | à chaque envoi | si `global/**` ou son banc change | une dérive extérieure (image du runner) vue plus tard |
| Lecture des projets, coût des chantiers, carte d'architecte, verrou et `lancer_tests.py` | à chaque envoi | si leur script, leurs tests ou `modele/**` change | idem |
| `./verifier` et crochets du modèle, bash du système et bash 3.2 | à chaque envoi | si `modele/**`, `outils/tester_*.sh` ou `.githooks/**` change | idem |
| Essais de construire-ecran, Playwright | à chaque envoi | si `global/skills/construire-ecran/**` ou `revue-ecran/**` change | Playwright n'est pas épinglé (`playwright@1`) : une nouvelle version cassante vue plus tard |
| Tout | — | tout joue si `.github/**` change, et chaque nuit ou à la main | — |

Attendu : un commit de texte seul joue la garde et les versions, en moins de 30 s de CI.

## (b) Voie légère du chantier

Pistes à trancher à l'étape 3 :
- Un changement de texte seul (doc, registre, skill sans script) se mène dans la session maître :
  une branche, un commit, la CI, la fusion, sans session à part ni skill chantier.
- Sinon, dans la skill chantier, un chantier de texte seul saute les étapes 5 et 6 (déjà fait par
  0037, à écrire) et son estimation ne part pas de l'écart des chantiers de code.
- La revue d'un texte de règle (skill, `CLAUDE.md`) : par un sous-agent neuf, ou par la session.

Le double passage de CI à la fusion se règle par (a) : une fois le texte filtré, la seconde CI
coûte quelques secondes. Rien d'autre à changer de ce côté.

## Spec (pour le chantier)

### (a) Liste d'équivalence validée

Durées du passage 48087263590 (`gh run view --json jobs`) : garde, installateur et tests Python
une dizaine de secondes en tout ; bancs bash du système 60 s, sous bash 3.2 37 s ; Playwright de
25 s à 3 min. L'installateur lit le CHANGELOG (version des fichiers de `modele/`) : il reste
inconditionnel. Seuls les bancs et Playwright se filtrent.

| Contrôle | Garanti avant | Garanti après | Écart accepté |
|---|---|---|---|
| Garde de publication (CI) | à chaque envoi | à chaque envoi | aucun |
| Versions des skills et leurs tests | à chaque envoi | à chaque envoi | aucun |
| Installateur, HOME jetable | à chaque envoi | à chaque envoi | aucun |
| Tests Python : lecture des projets, carte d'architecte, coût des chantiers, verrou, `lancer_tests.py` | à chaque envoi | à chaque envoi | aucun |
| `./verifier` et crochets du modèle, bash du système et bash 3.2 | à chaque envoi | si `modele/**`, `outils/tester_verifier.sh`, `outils/tester_crochets.sh`, `outils/tester_crochets_plage.sh`, `outils/crochets_commun.sh` ou `.githooks/**` change | une dérive extérieure (image du runner, conteneur `bash:3.2`) vue la nuit suivante |
| Essais de construire-ecran, Playwright | à chaque envoi | si `global/skills/construire-ecran/**` change | Playwright n'est pas épinglé (`playwright@1`) : une version cassante vue la nuit suivante |
| Tout | — | si `.github/**` ou `outils/chemins_ci.py` change, chaque nuit, à la main sans base, et quand la base est introuvable | — |

Base comparée : sur une branche, tout son diff depuis la branche principale (`git merge-base
origin/main HEAD`), pas le seul dernier envoi : un banc rouge reste rouge tant que la branche
touche ses chemins. Sur main, l'avant et l'après de l'envoi. `revue-ecran` n'a pas d'essai : elle
ne déclenche rien.

### (a) Critères

1. `outils/chemins_ci.py` rend, sur la sortie standard, `bancs=true|false` et `ecrans=true|false`,
   une ligne chacun, pour `$GITHUB_OUTPUT` ; sur l'erreur standard, la base, le nombre de fichiers
   et la raison. Code 0.
2. Fichiers → groupes, selon la liste ci-dessus ; tout autre chemin (registre, guide, README,
   CHANGELOG, autres skills, `revue-ecran`) ne déclenche rien.
3. Base : `schedule`, `workflow_dispatch` sans base, envoi d'une étiquette → tout ; envoi sur main →
   `avant..HEAD`, tout si `avant` est nul ou inconnu ; envoi sur une autre branche → `merge-base
   origin/main HEAD`, tout s'il n'y en a pas ; `pull_request` → `merge-base <base> HEAD` ;
   `workflow_dispatch` avec une base → cette base, tout si elle est inconnue.
4. Un renommage compte ses deux chemins (`--no-renames`) : sortir un fichier de `modele/` joue les
   bancs.
5. Toute erreur (git absent, sortie illisible) rend tout, avec un avertissement : le filtre échoue
   ouvert.
6. Workflow : un job `chemins` calcule les groupes ; `bash32` et `ecrans` jouent si leur sortie
   n'est pas `false` (une sortie vide joue) ; `linux` passe `bancs` à `controles.yml`, dont
   l'entrée vaut vrai par défaut (`verifier-macos` inchangé) ; la garde, l'installateur et les
   tests Python n'ont pas de condition. `verifier-depot` joue à chaque envoi, chaque nuit et à la
   main, avec une entrée `base` facultative. Les tests du filtre jouent dans le job `versions`.
7. Envoi réel : la branche change `.github/**`, donc ses envois jouent tout. Le saut se vérifie
   par un lancement à la main sur la branche avec `base` au commit du workflow : un diff de texte
   seul saute `bash32`, `ecrans` et les bancs de `linux`, et le workflow finit vert. Le cas
   « `modele/` joue les bancs » se vérifie par le script sur des commits réels de l'historique.

### (b) Voie légère, skill chantier 1.7

- Un chantier de texte seul (doc, registre, skill sans script ni test touché) : pas de session à
  part ; il saute les étapes 5 et 6 ; son estimation est l'estimation brute, sans multiplier,
  dite telle ; sa revue est un sous-agent neuf dont la base est le diff et la spec, sans autre
  lecture et sans cassure tentée.
- CHANGELOG, « À paraître » : chantier 1.7, et la CI par chemins.
- Critères : `outils/controler_versions_skills.py` accepte la montée à 1.7 ; la skill dit les
  quatre points ci-dessus en une section, à l'impératif.

## Reste

- Un envoi réel de texte seul qui saute les bancs ne se voit qu'après la fusion : la branche
  change `.github/`, donc chacun de ses envois joue tout. Premier envoi de texte sur main après
  la fusion : relever ses jobs (`gh run view <id> --json jobs`).
- La mesure de « À tester » : les dix envois qui suivent la fusion, et le coût du prochain
  chantier de texte seul mené par la voie légère.

## À tester

- Mesure : durée de la CI d'un envoi de texte seul et nombre de jobs joués (`gh run view
  --json jobs`), avant (3 min 42, 4 jobs) et après ; minutes de CI par jour (`gh run list`) ; coût
  du prochain chantier de texte seul (`outils/cout_chantier.py`), avant 180.
- Essai : les dix envois qui suivent la fusion de (a).

## Tranché

- 2026-12-08, l'auteur du dépôt : « Oui, ouvre 0038 ».
- 2026-12-08, l'auteur du dépôt, au questionnaire de l'étape 3 :
  - liste d'équivalence : « Filtrer bancs et écrans » ; garde, versions, installateur et tests
    Python jouent à chaque envoi ;
  - voie légère : « Dans la skill, allégé » ; sans session à part, étapes 5 et 6 sautées ;
  - estimation d'un texte seul : « Brute, sans multiplier » ;
  - revue d'un texte de règle : « Sous-agent neuf, diff seul ».
- 2026-12-08, la session du chantier : base de branche au diff depuis main ; entrée `base` du
  lancement à la main, pour vérifier le saut sur la branche (critère 7).
