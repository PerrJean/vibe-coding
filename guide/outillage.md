# L'outillage : installer et tenir le modèle et les règles communes

*Pour qui : qui fait coder ses projets par Claude Code et veut les règles du [README](../README.md) déjà branchées, plutôt que de les recopier. Avant : le README, jusqu'au jour 0.*

Les règles du guide valent pour tout agent. Cette page décrit ce qui les applique pour Claude Code : deux dossiers du dépôt, ce qu'ils contiennent, comment les installer, les mettre à jour et les retirer. Avec un autre agent, la dernière section dit ce qui se reprend.

## Ce que contient l'outillage

Deux dossiers, deux rôles. [modele/](../modele/) se copie dans chaque projet, à son ouverture : le projet en garde une copie qu'il adapte. [global/](../global/) s'installe une fois sur le poste et vaut pour tous les projets : il reste relié au dépôt.

### modele/, copié dans chaque projet

| Fichier | Rôle |
| --- | --- |
| `CLAUDE.md` | Les règles courtes que l'agent lit à chaque session : avant d'agir, git, preuve, fin de session |
| `verifier` | La commande de vérification unique, la même pour toi, l'agent, les hooks et la CI. Trois niveaux : `--rapide` au commit, `--fusion` à la fusion, complet à l'envoi |
| `.githooks/` | `pre-commit`, `pre-merge-commit` et `pre-push`, qui lancent `./verifier` ; `termes_interdits.py`, qui refuse un mot d'une liste privée tenue hors du dépôt |
| `.github/workflows/verifier.yml` | La CI : la même vérification, relancée sur GitHub à chaque envoi |
| `.gitignore`, `.gitattributes` | Secrets et sorties hors de git ; fins de ligne fixées |
| `SPEC.md`, `CONTRAT.md` | Les gabarits de la spec et du contrat (règles 1 et 2) |
| `SUJETS.md` | La carte des sujets : chacun avec son déclencheur, son butoir et son état |
| `PASSATION.md` | La note de passation entre sessions (règle 8) |
| `registre/0000-convention.md` | La convention du registre du projet : un point par fichier, six champs |

Chaque fichier porte en tête la ligne « Modèle vibe-coding X.Y » : c'est elle qui dit, plus tard, quelle migration appliquer.

### global/, installé une fois sur le poste

| Élément | Rôle |
| --- | --- |
| `CLAUDE.md` | Les règles communes à tous les projets, avec une section Environnement à remplir. Copié dans `~/.claude/` |
| `skills/` | Les enchaînements que l'agent charge quand la tâche le demande. Reliées à `~/.claude/skills/` |
| `hooks/` | `garde-diff-avant.py` et `garde-diff-apres.py` : alertent quand l'agent réécrit un fichier entier ou en change les fins de ligne, au lieu de le modifier. `maj-main.py` : au démarrage d'une session, met à jour la branche principale locale, ou dit qu'elle est en retard (voir « Mise à jour »). Reliés à `~/.claude/hooks/` |
| `installer.ps1`, `installer.sh` | L'installation, sous Windows et sous macOS, Linux ou WSL |
| `declarer_hooks.py` | Déclare les trois hooks dans `~/.claude/settings.json`, appelé par l'installateur |

Les skills :

| Skill | Ce qu'elle fait |
| --- | --- |
| [ouverture-projet](../global/skills/ouverture-projet/SKILL.md) | Ouvre un projet : copie du modèle, ou adoption sans doublon dans un projet déjà commencé, puis la carte des sujets |
| [chercher-l-existant](../global/skills/chercher-l-existant/SKILL.md) | Avant de coder un composant, cherche ce qui existe déjà et vérifie les candidats |
| [cadrage-design](../global/skills/cadrage-design/SKILL.md) | Cadre le design d'une application avant le premier écran |
| [construire-ecran](../global/skills/construire-ecran/SKILL.md) | Construit un écran en tenant un budget d'écran dès le plan |
| [revue-ecran](../global/skills/revue-ecran/SKILL.md) | Revoit un écran déjà construit avant de le montrer |
| [chantier](../global/skills/chantier/SKILL.md) | Déroule un chantier du registre, de sa fiche à sa clôture |
| [verification-prealable](../global/skills/verification-prealable/SKILL.md) | Contrôle l'environnement avant une passe longue ou sans surveillance |
| [audit-qualite](../global/skills/audit-qualite/SKILL.md) | Audite en lecture seule la qualité d'un dépôt, en dix mesures chiffrées |
| [passation](../global/skills/passation/SKILL.md) | Clôt une session : commit de ses seuls fichiers, puis la note de passation |

Chaque skill porte sous son titre une ligne « Version X.Y ». Elle monte d'un pas à chaque modification d'un fichier de son dossier : la mineure, de X.Y à X.(Y+1), pour un ajout, une précision ou une correction ; la majeure, de X.Y à (X+1).0, quand une session ou un projet doit faire autrement, par exemple une étape retirée ou renumérotée, ou un fichier produit dont le format change. Le [CHANGELOG](../CHANGELOG.md), section « À paraître », cite la skill avec son nouveau numéro. Un contrôle du dépôt le vérifie avant chaque envoi et dans la CI : une skill modifiée sans pas de version, ou sans sa ligne au CHANGELOG, est refusée. Un poste n'a qu'une version de chaque skill, celle de la branche principale du dépôt (voir « Mise à jour ») : le numéro dit laquelle tourne.

## Prérequis

- **Claude Code**, en ligne de commande ou dans une application.
- **git**, et un dépôt distant dont la connexion est testée.
- **bash** : `./verifier` et les hooks du modèle sont des scripts bash. Sous Windows, Git Bash, installé avec git, suffit.
- **Python 3** : les hooks de `global/` et le contrôle des termes interdits l'appellent. La commande est `python` sous Windows, `python3` ailleurs.
- **gh**, facultatif : le hook de fusion du modèle s'en sert pour lire l'état de la CI sur GitHub. Sans lui, il avertit et laisse passer.

## Installation

1. **Cloner le dépôt** dans un dossier qui ne bougera plus, par exemple `~/vibe-coding`. Les skills et les hooks restent reliés à ce dossier : le déplacer casse les liens, et il faut relancer l'installateur.
2. **Simuler** depuis le dossier du dépôt, pour voir ce qui serait fait sans rien écrire :
   - Windows : `.\global\installer.ps1 -Simulation`
   - macOS, Linux, WSL : `./global/installer.sh --simulation`
3. **Installer** : la même commande, sans l'option.

L'installateur relie chaque skill (une jonction sous Windows, qui ne demande pas de droits d'administration, un lien symbolique ailleurs), relie le dossier des hooks, copie `CLAUDE.md` et déclare les hooks dans `settings.json`. Il ne détruit rien :

- tout ce qu'il remplace est d'abord copié dans `~/.claude/sauvegardes/`, et `settings.json` à côté de lui, sous `settings.json.avant-vibe-coding` ;
- un `CLAUDE.md` existant n'est pas écrasé : le modèle est posé à côté, sous `CLAUDE.vibe-coding.md`, pour une fusion à la main. L'option `-Remplacer` (`--remplacer` sous bash) le remplace, après sauvegarde ;
- un dossier `~/.claude/hooks/` qui contient d'autres hooks que ceux du dépôt n'est pas touché : l'installateur refuse et nomme les fichiers à déplacer ;
- les autres skills du poste restent en place.

## Remplir la section Environnement

`~/.claude/CLAUDE.md` commence par une section Environnement. L'agent ne devine rien de ce qu'elle doit dire : il lit ce qui y est écrit. Les skills communes n'y codent aucune commande ni aucun chemin propre à un système, elles le lisent là. Une valeur absente, l'agent la demande puis propose de l'ajouter.

À remplir une fois, puis à garder à jour : le système, le shell que l'agent utilise, le dossier des projets, les langages et les outils installés, le dépôt distant et la date de son dernier test de connexion, les droits d'administration, la langue des échanges, le dossier des rapports, le dossier des outils durables, la commande qui donne la mémoire libre, et l'endroit où cette configuration est sauvegardée.

Le dossier des outils durables compte sous Windows : une application installée depuis un magasin d'applications peut rediriger les écritures dans AppData vers son cache, et un outil installé là disparaît. On le met dans le dossier personnel, hors d'AppData.

La section Modèles, juste après, est facultative : elle sert à la skill chantier pour faire planifier par un modèle et exécuter par un autre.

## Ouvrir un projet avec le modèle

Dans le dossier du projet, demander à l'agent l'ouverture du projet : la skill ouverture-projet copie le modèle dans un dossier vide, ou l'adopte sans doublon dans un projet déjà commencé, puis pose la carte des sujets. À la main, c'est l'étape 2 du jour 0 du [README](../README.md#le-jour-0-en-une-heure).

Avant le premier commit : `LISTE_INTERDITS`, en tête de `./verifier`, désigne une liste de termes tenue hors du dépôt (par défaut `~/.config/termes-interdits.txt`), un terme par ligne : employeur, clients, projets internes. Liste absente, le premier commit est refusé. On la crée, ou on vide la variable pour désactiver le contrôle.

## Mise à jour

- **Skills et hooks** : ils sont reliés au dossier du dépôt, pas copiés : sa branche principale à jour, la nouvelle version vaut aussitôt dans tous les projets. Le hook `maj-main.py` s'en charge au démarrage de chaque session (voir plus bas) ; sans lui, `git pull` dans le dossier du dépôt.
- **Le hook `maj-main.py`**, au démarrage ou à la reprise d'une session, regarde deux dépôts : celui qui porte les skills reliées, et celui du projet de la session. Pour chacun, il relit la branche principale sur `origin`, en six secondes au plus, sans rien bloquer hors ligne. Il ne touche que le dossier principal du dépôt, jamais un worktree. Si ce dossier est en retard, sur la branche principale, sans modification ni opération en cours, et sans commit local non envoyé, il l'avance (`git merge --ff-only`) et le dit. Sinon, il dit à la session « en retard de N commits » et pourquoi il n'a rien fait. Constat qui l'a fait naître : une branche principale locale en retard de 20 commits, où une session a lu un dernier commit périmé, et toutes les sessions du poste ont tourné avec d'anciennes skills. Pour qu'un dépôt ne soit jamais avancé, par exemple parce qu'un serveur de développement tourne dans son dossier principal : `git config vibe.majauto false` dans ce dépôt ; il reçoit alors la seule alerte.
- **`~/.claude/CLAUDE.md`** : copié, il ne suit pas. Les lignes nouvelles de `global/CLAUDE.md`, que nomme le [CHANGELOG](../CHANGELOG.md), s'y reportent à la main.
- **Le modèle dans un projet** : la copie du projet ne suit pas non plus. La [migration](migration.md) dit, version par version, ce qui change et comment l'adopter sans écraser les adaptations du projet.

## Retrait

1. Dans `~/.claude/skills/`, retirer le lien de chaque skill du dépôt, et le lien `~/.claude/hooks`. Retirer le lien seul : sous Windows, `cmd /c rmdir "<chemin>"` ; sous bash, `rm <chemin>` sans `/` final. Une suppression récursive viderait le dossier du dépôt qu'il vise.
2. Dans `~/.claude/settings.json`, retirer les deux déclarations `garde-diff` et celle de `maj-main`, ou remettre `settings.json.avant-vibe-coding` si rien d'autre n'a changé depuis.
3. Remettre l'ancien `CLAUDE.md` depuis `~/.claude/sauvegardes/`, ou garder celui-ci.
4. Dans un projet ouvert avec le modèle, `git config --unset core.hooksPath` coupe ses hooks. Ses fichiers lui appartiennent : il les garde ou les retire comme les siens.

## Avec un autre agent

Le contenu se reprend, pas les formats :

- **Les règles** de `modele/CLAUDE.md` et `global/CLAUDE.md` vont dans le fichier de règles que lit l'agent, AGENTS.md pour plusieurs d'entre eux.
- **Les skills** sont du texte : chacune devient une règle chargée à la demande, une commande ou un prompt enregistré, selon ce que l'agent propose.
- **Les hooks de `global/`** dépendent des événements de Claude Code (avant et après une modification de fichier, début de session). Ailleurs, on garde l'idée, alerter quand un fichier est réécrit en entier et mettre la branche principale à jour avant de travailler, avec les hooks que l'agent offre, ou une règle : `git fetch` et comparaison avant de lire le dernier commit.
- **Le reste du modèle** ne dépend d'aucun agent : `./verifier`, les hooks git, la CI, les gabarits et le registre marchent tels quels.
