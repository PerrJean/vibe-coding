# L'outillage : installer et tenir le modèle et les règles communes

*Pour qui : qui fait coder ses projets par Claude Code et veut les règles du [README](../README.md) déjà branchées, plutôt que de les recopier. Avant : le README, jusqu'au jour 0.*

Les règles du guide valent pour tout agent. Cette page décrit ce qui les applique pour Claude Code : deux dossiers du dépôt, ce qu'ils contiennent, comment les installer, les mettre à jour et les retirer. Avec un autre agent, la dernière section dit ce qui se reprend.

## Ce que contient l'outillage

Deux dossiers, deux rôles. [modele/](../modele/) se copie dans chaque projet, à son ouverture : le projet en garde une copie qu'il adapte. [global/](../global/) s'installe une fois sur le poste et vaut pour tous les projets : il reste relié au dépôt.

### modele/, copié dans chaque projet

| Fichier | Rôle |
| --- | --- |
| `CLAUDE.md` | Les règles propres au projet, que l'agent lit à chaque session en plus du `CLAUDE.md` global : cadrage, preuve, git, et le renvoi vers les règles de code et de tests |
| `.claude/rules/` | Les règles de code (`code.md`) et de tests (`tests.md`), que l'agent ne lit que lorsqu'il en a besoin : `CLAUDE.md` les lui fait lire avant d'écrire ou de relire du code, et Claude Code les charge seul quand il touche un fichier que vise leur en-tête `paths:` |
| `verifier` | La commande de vérification unique, la même pour toi, l'agent, les hooks et la CI. Un mode par niveau, chacun avec son budget de durée (voir « Les niveaux de vérification ») : `--rapide` au commit, `--plage` à l'envoi (les fichiers et les commits envoyés, lus dans git), `--fusion` en CI, complet la nuit ; `--mesures` résume le journal des mesures |
| `.githooks/` | `pre-commit`, `pre-merge-commit` et `pre-push`, qui lancent `./verifier` ; `ci_principale.sh`, leurs réglages communs (branche principale, CI qui compte, mot des branches de réparation) : une fusion sur la principale est refusée quand sa dernière CI est rouge, sauf réparation, et testée sur le poste quand la principale a avancé depuis la CI de la branche ; `termes_interdits.py`, qui refuse un mot d'une liste privée tenue hors du dépôt ; `lancer_tests.py`, qui lance chaque fichier de test avec son délai, mesure les durées et tient le journal ; `tests_modules.py`, qui choisit les tests d'un module touché : celui à son nom, sinon les plus proches qui l'importent ; `fonctions_longues.py`, le contrôle des fonctions Python trop longues ; `version_node.py`, la version de Node que la CI installe si le projet a du JavaScript ; `verrou_poste.py`, le verrou du poste |
| `.github/workflows/verifier.yml` | La CI : `./verifier --fusion` sur GitHub à chaque envoi, une fois par branche finie dans un dépôt privé ; un job de nuit, lançable à la main, joue `./verifier` complet, tests lents compris |
| `.gitignore`, `.gitattributes` | Secrets et sorties hors de git ; fins de ligne fixées |
| `SPEC.md`, `CONTRAT.md` | Les gabarits de la spec et du contrat (règles 1 et 2) |
| `SUJETS.md` | La carte des sujets : chacun avec son déclencheur, son butoir et son état |
| `PASSATION.md` | La note de passation entre sessions (règle 8) |
| `JOURNAL_METHODE.md` | Le journal de méthode : le récit de chaque vague, fini par son bloc de vague (voir plus bas) |
| `SESSIONS_PARALLELES.md` | Les règles de la session maître et des sessions à part, que l'agent ne lit que lorsque plusieurs sessions travaillent sur le projet |
| `registre/0000-convention.md` | La convention du registre du projet : un point par fichier, six champs |
| `outils/cout_chantier.py` | Le relevé du coût d'un chantier, lu dans les transcriptions de Claude Code : `python -I outils/cout_chantier.py --branche chantier/<id>` rend `cout_reel` (entrée, création de cache et sortie, chaque réponse une fois, session et sous-agents), les lectures de cache à part, le coût par rôle et la part de reprise, puis les mêmes tokens par modèle et par rôle et modèle, et leur prix en dollars, lectures de cache comprises, par la table `outils/prix_chantier.json` ; `--prix-comme claude-opus-5-5` met chaque réponse au prix de ce modèle, pour comparer deux façons de mener un chantier ; `--ecart registre` rend, pour chaque méthode notée dans les fiches (`Méthode : skill complète`, `texte seul` ou `session seule`), l'écart médian des cinq derniers chantiers clos, le coût médian de chaque rôle, celui d'un tour de revue et le nombre de tours habituel, d'où part l'estimation suivante. Les quatre fichiers, `cout_chantier.py`, `ecart_chantier.py`, `prix_chantier.py` et la table, vivent ensemble |
| `outils/prochain_sujet.py` | La ligne « Prochain sujet dû » de `PASSATION.md`, calculée depuis `SUJETS.md` ; `./verifier` avertit quand celle du fichier est fausse |

Chaque fichier porte en tête la ligne « Modèle vibe-coding X.Y » : c'est elle qui dit, plus tard, quelle migration appliquer.

### global/, installé une fois sur le poste

| Élément | Rôle |
| --- | --- |
| `CLAUDE.md` | Les règles communes à tous les projets, avec une section Environnement à remplir. Copié dans `~/.claude/` |
| `skills/` | Les enchaînements que l'agent charge quand la tâche le demande. Reliées à `~/.claude/skills/` |
| `hooks/` | `garde-diff-avant.py` et `garde-diff-apres.py` : alertent quand l'agent réécrit un fichier entier ou en change les fins de ligne, au lieu de le modifier. `maj-main.py` : au démarrage d'une session, met à jour la branche principale locale, ou dit qu'elle est en retard (voir « Mise à jour »). Reliés à `~/.claude/hooks/` |
| `installer.ps1`, `installer.sh` | L'installation, sous Windows et sous macOS, Linux ou WSL |
| `regles_poste.py` | Liste les règles communes absentes du `CLAUDE.md` du poste et garde leur tri, appelé par l'installateur et le signal au démarrage |
| `declarer_hooks.py` | Déclare les trois hooks dans `~/.claude/settings.json`, appelé par l'installateur |

Les skills :

| Skill | Ce qu'elle fait |
| --- | --- |
| [ouverture-projet](../global/skills/ouverture-projet/SKILL.md) | Ouvre un projet : copie du modèle, ou adoption sans doublon dans un projet déjà commencé, puis la carte des sujets |
| [chercher-l-existant](../global/skills/chercher-l-existant/SKILL.md) | Avant de coder un composant, cherche ce qui existe déjà et vérifie les candidats |
| [architecte](../global/skills/architecte/SKILL.md) | Propose la structure du code avant de l'écrire : une carte d'une page, où chaque bloc du projet est mesuré face à son budget de taille et de poids, puis des options chiffrées et une recommandation, relues par un sous-agent neuf |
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
- **gh**, facultatif : les hooks de fusion du modèle s'en servent pour lire l'état de la CI sur GitHub. Sans lui, ils avertissent, et toute fusion sur la principale se juge par `./verifier --fusion` sur le poste.

## Installation

1. **Cloner le dépôt** dans un dossier qui ne bougera plus, par exemple `~/vibe-coding`. Les skills et les hooks restent reliés à ce dossier : le déplacer casse les liens, et il faut relancer l'installateur.
2. **Simuler** depuis le dossier du dépôt, pour voir ce qui serait fait sans rien écrire :
   - Windows : `powershell -NoProfile -ExecutionPolicy Bypass -File .\global\installer.ps1 -Simulation`. Windows bloque par défaut les scripts `.ps1` ; cette commande lève le blocage pour ce seul lancement, sans changer le réglage de la machine.
   - macOS, Linux, WSL : `./global/installer.sh --simulation`
3. **Installer** : la même commande, sans l'option.

L'installateur relie chaque skill (une jonction sous Windows, qui ne demande pas de droits d'administration, un lien symbolique ailleurs), relie le dossier des hooks, copie `CLAUDE.md` et déclare les hooks dans `settings.json`. Il ne détruit rien :

- tout ce qu'il remplace est d'abord copié dans `~/.claude/sauvegardes/`, et `settings.json` à côté de lui, sous `settings.json.avant-vibe-coding` ;
- un `CLAUDE.md` existant n'est pas écrasé : le modèle est posé à côté, sous `CLAUDE.vibe-coding.md`, pour une fusion à la main, et l'installateur liste les règles communes qui manquent au fichier du poste (voir « Mise à jour »). L'option `-Remplacer` (`--remplacer` sous bash) le remplace, après sauvegarde ;
- un dossier `~/.claude/hooks/` qui contient d'autres hooks que ceux du dépôt n'est pas touché : l'installateur refuse et nomme les fichiers à déplacer ;
- les autres skills du poste restent en place.

## Remplir la section Environnement

`~/.claude/CLAUDE.md` commence par une section Environnement. L'agent ne devine rien de ce qu'elle doit dire : il lit ce qui y est écrit. Les skills communes n'y codent aucune commande ni aucun chemin propre à un système, elles le lisent là. Une valeur absente, l'agent la demande puis propose de l'ajouter.

À remplir une fois, puis à garder à jour : le système, le shell que l'agent utilise (PowerShell 7, Git Bash, bash de WSL2, zsh), le dossier des projets, les langages et les outils installés, le dépôt distant et la date de son dernier test de connexion, les droits d'administration, la langue des échanges, le dossier des rapports, le dossier des outils durables, la commande qui donne la mémoire libre (`free -m`, `vm_stat`, ou `(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory` sous Windows), l'endroit où cette configuration est sauvegardée, et, pour la skill chantier, les modèles de plan et d'exécution (vides : le modèle courant).

Le dossier des outils durables compte sous Windows : une application installée depuis un magasin d'applications peut rediriger les écritures dans AppData vers son cache, et un outil installé là disparaît. On le met dans le dossier personnel, hors d'AppData.

La ligne des modèles, à la fin de la section, est facultative : elle sert à la skill chantier pour faire planifier par un modèle et exécuter par un autre.

## Ouvrir un projet avec le modèle

Dans le dossier du projet, demander à l'agent l'ouverture du projet : la skill ouverture-projet copie le modèle dans un dossier vide, ou l'adopte sans doublon dans un projet déjà commencé, puis pose la carte des sujets. À la main, c'est l'étape 2 du jour 0 du [README](../README.md#le-jour-0-en-une-heure).

L'ouverture finit sur un squelette qui marche de bout en bout, avant toute fonction : `./verifier`, un test trivial qui passe, et la CI qui les joue au premier envoi, lue jusqu'au vert. La vérification et la CI existent ainsi avant le premier incident, au lieu de naître de chacun et de s'alourdir à chaque correctif. Le test est écrit avec le lanceur présent sur le poste (pytest, ou node) : `./verifier` refuse le commit d'un test qu'il ne peut pas lancer. Le premier vrai test le remplace. Elle propose enfin d'inscrire le projet dans la liste locale des projets que lit le dépôt du modèle (section suivante) : un réglage du poste, ignoré par git.

Avant le premier commit : `LISTE_INTERDITS`, en tête de `./verifier`, désigne une liste de termes tenue hors du dépôt (par défaut `~/.config/termes-interdits.txt`), un terme par ligne : employeur, clients, projets internes. Liste absente, le premier commit est refusé. On la crée, ou on vide la variable pour désactiver le contrôle.

## Les niveaux de vérification

`./verifier` joue à quatre niveaux. Chacun a son budget de durée, écrit en tête du fichier et mesuré à chaque passage :

| Niveau | Quand | Ce qui tourne | Budget |
| --- | --- | --- | --- |
| commit | `pre-commit`, `./verifier --rapide` | les fichiers indexés, les tests des modules touchés | 20 s |
| envoi | `pre-push`, `./verifier --plage BASE TIP`, branche principale comprise | les fichiers et les commits de la plage, les tests des modules touchés | 60 s |
| CI | chaque envoi, sur la machine de CI : `./verifier --fusion` | tout le dépôt, tous les tests sauf ceux de `tests/lents.txt` | 10 min |
| lents | le job de nuit de la CI, ou à la main : `./verifier` | tout, `tests/lents.txt` compris | 30 min |

Le poste ne joue pas la suite à l'envoi, même vers la principale. Il la joue avant chaque tour de revue, dans la copie de travail de la branche, par `./verifier --fusion` : une revue ne part jamais sur une suite rouge, et n'attend ni envoi ni CI. Exception, un dépôt public : sa CI est gratuite et souvent plus rapide que le poste, chaque tour s'y juge sur la CI du commit envoyé. Dans ce dépôt, le banc des crochets prend 1 414 s sous Windows et 55 s en CI. La branche finie d'un dépôt privé part une seule fois, et sa CI la juge sur une machine neuve. Dans un dépôt privé, chaque CI consomme un quota mensuel de minutes, commun à tous les dépôts privés du compte ([facturation de GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions)) : un projet d'essai a presque vidé le sien en dix-sept jours, avec une CI par tour de revue.

Une fusion sur la principale contrôle les fichiers de la plage fusionnée, sans tests, puis lit par `gh` la dernière CI du commit fusionné : verte, la fusion passe sans test si son résultat est exactement le contenu que cette CI a jugé ; si la principale a avancé depuis, le résultat est différent, et `./verifier --fusion` le juge sur le poste avant le commit (dépôt public : la branche intègre d'abord la principale et repasse en CI, le résultat est alors identique) ; rouge, elle est refusée ; en cours ou absente, refusée avec « attendre la CI de la branche ». Sans `gh`, sans réseau ou sans CI lisible, `./verifier --fusion` décide sur le poste, sous le verrou, avec un avertissement. Avant de juger sur le poste, la fusion est refusée si un fichier suivi du disque diffère de ce qui sera committé : le vérifieur lit le disque. Une fusion sans conflit vers une autre branche joue `./verifier --fusion`, sous le verrou du poste.

**Budgets.** Un dépassement avertit, il ne bloque jamais. Un niveau au-delà de son budget nomme ses trois fichiers de test les plus lents. Chaque fichier de test a aussi le sien, 10 s : au-delà, l'avertissement le nomme et propose de l'inscrire dans `tests/lents.txt`, un chemin par ligne. Un test inscrit là ne tourne plus qu'au niveau lents, la nuit ; il en sort quand il repasse sous son budget.

**Délais et rejeu.** Chaque fichier de test tourne seul, avec un délai : son budget multiplié par `FACTEUR_DELAI`, 5, soit 50 s ; 30 minutes pour un test de `tests/lents.txt`. Un fichier arrêté par son délai est marqué « délai », compté à part des échecs, puis rejoué une fois, après les autres. Rejeu vert : le niveau passe, avec un avertissement. Rejeu de nouveau en délai : échec « délai ». Un échec ordinaire n'est jamais rejoué.

**Le verrou du poste.** Une suite lourde à la fois sur le poste, tous dépôts confondus. `./verifier` complet et `./verifier --fusion` prennent une place par `.githooks/verrou_poste.py` ; `--rapide`, `--plage` et la CI (variable `CI` posée) n'en prennent pas. Les places vivent dans un dossier du compte, `~/.config/vibe-coding/places`, commun à tous les dépôts et à leurs copies ; la variable `VIBE_PLACES` le remplace, pour les tests. Le nombre de places est un réglage du poste, pas d'un projet : un entier seul dans le fichier `places` de ce dossier. Absent : une place. Illisible : une place, et un avertissement qui nomme le fichier. À l'essai : passer à deux places se décide poste par poste, après une mesure sur ce poste, rien d'autre n'y travaillant : deux copies d'un projet, `./verifier --fusion` dans l'une puis dans l'autre, puis dans les deux à la fois, avec `VIBE_PLACES` vers un dossier jetable dont le fichier `places` vaut 2. Garder deux places si les deux ensemble finissent plus tôt que l'une après l'autre, sans échec, délai dépassé ni rejeu. Un exemple, sur un poste à 12 cœurs logiques et 31 Go de mémoire : 860 s l'une après l'autre, 477 s ensemble. Le résultat ne vaut que pour le poste mesuré. Le système rend la place à la mort du processus qui la tient : rien à nettoyer après un arrêt brutal. Sans place libre, la commande attend et dit, toutes les 30 s, qui tient chaque place : dépôt, mode, heure de départ. Au-delà de 30 minutes, elle s'arrête avec le code 75, « place non obtenue », distinct d'un échec : rien n'a été vérifié, on relance quand le poste est libre. Une session qui attend sa place n'a rien à mettre en pause.

**Le journal des mesures.** Chaque passage ajoute une ligne à `vibe-mesures.tsv`, dans le dossier commun git du dépôt (`git rev-parse --git-common-dir`), hors des fichiers suivis : date, mode, branche, durée, attente de place, fichiers en délai, rejeux, durée de chaque étape. `./verifier --mesures` le résume par mode : nombre de passages, médiane et maximum de la durée, puis les mêmes chiffres par étape. Une étape à la médiane haute est un contrôle lent ; un maximum haut sur une médiane basse, un poste chargé. Au-delà du budget, l'avertissement nomme les fichiers de test et les étapes hors tests les plus lents. La ligne « Mesures » de la passation de vague en sort. En mode complet et en CI, la sortie donne aussi le nombre de fichiers de test par niveau (commit, CI, lents) : une mesure de la pyramide des tests, sans règle de proportion.

## Le journal de méthode et son bloc de vague

Le modèle pose un `JOURNAL_METHODE.md` à la racine de chaque projet ; un projet ouvert avant le reçoit par la migration. Le projet y garde, vague après vague, le récit de sa méthode : ce qui a été fait, les retours, les erreurs et leur correction. La skill passation y ajoute un paragraphe à chaque fin de vague ; sans session maître, la session unique qui a livré un travail y écrit elle-même sa section, courte, à l'essai. Le dépôt du modèle lit ces journaux, en lecture seule, pour en tirer ses correctifs : un défaut de méthode vu dans un projet ne s'y corrige pas, il s'y écrit en constat, et le correctif revient au projet par la [migration](migration.md). Aucun projet n'écrit dans les fichiers suivis du dépôt du modèle ; la liste des projets lus, elle, est locale au poste.

Cette liste ne s'écrit pas à la main. Dites « inscris ce projet dans la liste » dans une session du dépôt du modèle, avec son dossier et la date depuis laquelle le lire : l'agent lance la commande prévue, qui crée la liste si elle manque et choisit la lettre, la branche et les fichiers à lire, sauf ceux que le projet interdit. Un journal rangé ailleurs qu'au modèle se précise.

La lecture respecte les interdits que le projet écrit dans son `CLAUDE.md`, ses `.claude/rules/` et son `.claude/settings.json`. Il peut en écrire ailleurs : `AGENTS.md`, `CLAUDE.local.md`, `.claude/settings.local.json`, le `CLAUDE.md` ou le `.claude/` d'un sous-dossier, un fichier importé par `@`. L'outil ne lit pas ces fichiers-là : s'il en trouve un, il ne lit rien du projet et le nomme. Regardez-le ; s'il porte un interdit, recopiez-le dans le `CLAUDE.md` du projet, sous la forme « Ne lis jamais `chemin/depuis/la/racine` », sans joker, un dossier fini par `/` ; puis dites à l'agent que vous l'avez vu. Il le confirme, et vous montre les interdits que l'outil reconnaît. Un fichier confirmé qui change arrête de nouveau la lecture. Une exception : un dossier partagé par lien symbolique qui contient d'autres liens ; un changement au bout de ceux-là ne se voit pas, revoyez-les vous-même.

Un récit se compare mal d'un projet à l'autre. Chaque section de vague finit donc par le même bloc, un niveau de titre sous celui de la section, sept lignes toujours présentes, « aucun » quand l'une est vide :

```markdown
#### Bloc de vague
- Constats :
  - majeur | envoi | main bloquée 40 min (git log --format=%ci) | auto-tests lents à l'envoi | n'envoyer que la vérification rapide, dans le modèle | envoi à la main, poste calme
- Fiches closes : 0047 estimé 120, réel 150 (×1,25)
- Vérification : rapide 12 s, fusion 95 s, complète 473 s ; CI 6 min (n° 123)
- Allers-retours avec l'auteur : nom des écrans ×3
- Signaux atteints : même envoi relancé trois fois
- Mesures pour le modèle :
  - 4.6, idées croisées avec le chantier | 1 idée intégrée sur 6 proposées (registre du projet) | moins d'idées faites sans marque | atteint
- Migrations appliquées :
  - M48-1 | appliquée | type « refacto » ajouté à la grille du backlog (commit 1a2b3c4)
```

- **Un constat** tient sur une sous-ligne de six champs séparés par `|` : le niveau, la famille, le fait et sa mesure avec la commande qui la donne, la cause supposée, le correctif proposé et où il irait, ce que le projet a fait en attendant. `majeur` quand il bloque : envoi ou fusion refusés pour une raison de méthode, verrou, règles qui se contredisent, session arrêtée faute de règle. `mineur` sinon : boucle d'itération trop longue même si elle aboutit, décision prise après coup qui pouvait l'être avant.
- **Les fiches closes** pendant la vague, avec leur coût estimé, leur coût réel relevé par `outils/cout_chantier.py`, et l'écart.
- **Les durées** de vérification et de CI sortent d'une commande ou de la CI, avec son numéro.
- **Les allers-retours** comptent, par sujet, les fois où il a fallu revenir vers l'auteur sur un même point.
- **Les signaux** d'une boucle trop longue, encore à l'essai : la même commande ou le même test relancé une troisième fois pour le même sujet, un troisième aller-retour sur un même point, un coût réel au-delà du double de l'estimé, une étape au-delà du double de sa durée attendue, une question dont la réponse était dans un fichier du projet, un plafond atteint sans avertissement.
- **Les mesures pour le modèle** : ce qu'une version du modèle a demandé de mesurer dans le projet, pour savoir si un correctif a marché. Quatre champs : la version et le correctif, la mesure avec sa commande, l'effet attendu, atteint ou non. C'est par elles que l'effet d'un correctif revient au dépôt du modèle ; une mesure envoyée seulement par message ne lui parvient pas. Une mesure qui vient d'une action de migration nomme son identifiant en tête du premier champ.
- **Les migrations appliquées** : une sous-ligne par action de la [migration](migration.md) que le projet a traitée, trois champs : son identifiant (`M48-1`), `appliquée`, `adaptée` ou `écartée`, et ce qui a été fait ou la raison. Le tampon du journal dit la version du modèle qu'a le projet ; ces notes disent ce qu'il a fait des actions parues depuis.

Le bloc ne porte aucune donnée réelle de personne : ce que le dépôt du modèle en retient est anonymisé, les projets y sont désignés par une lettre.

## Mise à jour

- **Skills et hooks** : ils sont reliés au dossier du dépôt, pas copiés : sa branche principale à jour, la nouvelle version vaut aussitôt dans tous les projets. Le hook `maj-main.py` s'en charge au démarrage de chaque session (voir plus bas) ; sans lui, `git pull` dans le dossier du dépôt. Une skill nouvelle n'a pas encore de lien, et un hook nouveau pas de déclaration : relancer l'installateur quand le CHANGELOG en annonce un.
- **Le hook `maj-main.py`**, au démarrage ou à la reprise d'une session, regarde deux dépôts : celui qui porte les skills reliées, et celui du projet de la session. Pour chacun, il relit la branche principale sur `origin`, en six secondes au plus, sans rien bloquer hors ligne. Il ne touche que le dossier principal du dépôt, jamais un worktree. Si ce dossier est en retard, sur la branche principale, sans modification ni opération en cours, et sans commit local non envoyé, il l'avance (`git merge --ff-only`) et le dit. Sinon, il dit à la session « en retard de N commits » et pourquoi il n'a rien fait. Constat qui l'a fait naître : une branche principale locale en retard de 20 commits, où une session a lu un dernier commit périmé, et toutes les sessions du poste ont tourné avec d'anciennes skills. Pour qu'un dépôt ne soit jamais avancé, par exemple parce qu'un serveur de développement tourne dans son dossier principal : `git config vibe.majauto false` dans ce dépôt ; il reçoit alors la seule alerte.
- **Le signal au démarrage**, du même hook, en lecture seule. Dans un projet qui a un `JOURNAL_METHODE.md` : une ligne si le projet est derrière le modèle ou n'a pas noté une action de [migration](migration.md) qui le concerne, par exemple « projet en 4.6, modèle en 4.7 ; 1 action de migration non notée (M48-1) » ; la version du projet est le tampon de son journal, les actions notées sont celles de sa puce « Migrations appliquées ». Dans le dépôt du modèle : une ligne par projet de la liste locale qui a des commits non lus, « projet A, 8 commits non lus depuis <commit> : prends en compte projet A », sans rien marquer. Rien à dire : rien d'écrit. Le signal ne part que s'il reste douze secondes au hook ; une erreur ou un délai dépassé se disent par une ligne, sans empêcher la mise à jour de la branche principale.
- **`~/.claude/CLAUDE.md`** : copié, il ne suit pas. Les lignes nouvelles de `global/CLAUDE.md`, que nomme le [CHANGELOG](../CHANGELOG.md), s'y reportent à la main. Le poste dit lesquelles manquent : l'installateur les liste, et le signal au démarrage les nomme en une ligne, dans le dépôt du modèle et dans un projet qui a un `JOURNAL_METHODE.md`. Aucun des deux ne modifie le fichier. Pour trier, dans le dossier du dépôt :
  1. `python global/regles_poste.py` donne chaque règle absente en entier, avec un identifiant. Une règle présente mot pour mot est reconnue seule, où qu'elle soit dans le fichier ; la section Environnement ne compte pas.
  2. Une règle qui manque vraiment se recopie dans `~/.claude/CLAUDE.md` depuis `global/CLAUDE.md` : la puce entière, `- ` compris, au bord gauche. Collée sans sa puce, elle se lirait comme la suite de la règle du dessus. Une règle déjà là sous d'autres mots se note par `python global/regles_poste.py --reportee <identifiants>` ; une règle dont on ne veut pas sur ce poste, par `--ecartee <identifiants>`. L'autre option change l'état.
  3. Le tri est gardé dans `~/.claude/regles-communes.json`, propre au poste. Une règle dont le texte change dans le dépôt revient, à trier de nouveau. Limite : une règle notée « reportée », puis effacée du `CLAUDE.md`, ne revient pas.
- **Le modèle dans un projet** : la copie du projet ne suit pas non plus. La [migration](migration.md) dit, version par version, ce qui change et comment l'adopter sans écraser les adaptations du projet.

## Retrait

1. Dans `~/.claude/skills/`, retirer le lien de chaque skill du dépôt, et le lien `~/.claude/hooks`. Retirer le lien seul : sous Windows, `cmd /c rmdir "<chemin>"` ; sous bash, `rm <chemin>` sans `/` final. Une suppression récursive viderait le dossier du dépôt qu'il vise.
2. Dans `~/.claude/settings.json`, retirer les deux déclarations `garde-diff` et celle de `maj-main`, ou remettre `settings.json.avant-vibe-coding` si rien d'autre n'a changé depuis.
3. Remettre l'ancien `CLAUDE.md` depuis `~/.claude/sauvegardes/`, ou garder celui-ci.
4. Dans un projet ouvert avec le modèle, `git config --unset core.hooksPath` coupe ses hooks. Ses fichiers lui appartiennent : il les garde ou les retire comme les siens.

## Avec un autre agent

Le contenu se reprend, pas les formats :

- **Les règles** de `modele/CLAUDE.md` et `global/CLAUDE.md` vont dans le fichier de règles que lit l'agent, AGENTS.md pour plusieurs d'entre eux. Celles de `modele/.claude/rules/` aussi, sans leur en-tête, ou dans les règles à la demande de l'agent s'il en a.
- **Les skills** sont du texte : chacune devient une règle chargée à la demande, une commande ou un prompt enregistré, selon ce que l'agent propose.
- **Les hooks de `global/`** dépendent des événements de Claude Code (avant et après une modification de fichier, début de session). Ailleurs, on garde l'idée, alerter quand un fichier est réécrit en entier et mettre la branche principale à jour avant de travailler, avec les hooks que l'agent offre, ou une règle : `git fetch` et comparaison avant de lire le dernier commit.
- **Le reste du modèle** ne dépend d'aucun agent : `./verifier`, les hooks git, la CI, les gabarits et le registre marchent tels quels.
