# Mettre un projet à la version suivante du modèle

*Pour qui : qui a ouvert un projet avec une version précédente du modèle et veut la suivante. Avant : [l'outillage](outillage.md), installé.*

Le modèle se copie dans un projet à son ouverture, puis rien ne le met à jour : le projet adapte ses fichiers, et une copie brute de la nouvelle version effacerait ces adaptations. Cette page dit, version par version, ce qui change dans les fichiers copiés et comment l'adopter. À partir de la section « De 4.7 à … », chaque section finit par la table de ses actions : un identifiant stable par action à faire dans le projet, fichier copié ou non, et la mesure attendue en retour. Le projet note chaque identifiant dans son journal de méthode ; au démarrage de chacune de ses sessions, le hook `maj-main.py` lui dit sa version, celle du modèle et les actions qu'il n'a pas notées.

Les skills et les hooks de [global/](../global/) n'ont rien à migrer dans les projets. Ils vivent dans le dépôt, reliés à `~/.claude` : un `git pull` du dépôt met à jour ceux qui existent déjà dans tous les projets à la fois, et le hook `maj-main.py` le fait au démarrage de chaque session une fois déclaré. Une skill nouvelle ou un hook nouveau, eux, ne valent qu'après avoir relancé l'installateur : il relie chaque skill une par une, et déclare les hooks dans `settings.json`. Seul `global/CLAUDE.md` est copié à l'installation, pas relié : ses lignes nouvelles, que nomme le CHANGELOG, se reportent à la main dans `~/.claude/CLAUDE.md`.

## La marche à suivre

1. Le poste d'abord : `git pull` dans le dossier du dépôt vibe-coding (fait par `maj-main.py` s'il est déclaré), puis relancer l'installateur si la version apporte une skill ou un hook nouveaux (voir [l'outillage](outillage.md#installation)).
2. Une session, dans son propre worktree, sur une branche `migration-<version>`.
3. Trouver la version du projet : le tampon « Modèle vibe-coding X.Y » de son `JOURNAL_METHODE.md`, sinon la ligne la plus ancienne en tête de ses fichiers. Appliquer ensuite chaque section de cette page au-delà de cette version, dans l'ordre.
4. Pour chaque fichier de la section, comparer la copie du projet au modèle : `git diff --no-index <fichier du projet> <dépôt>/modele/<fichier>`. Un fichier que le projet n'a pas modifié se remplace. Un fichier adapté ne reçoit que les ajouts listés, à la main.
5. Avant d'écrire : la liste de ce qui change, fichier par fichier, montrée à l'humain, qui donne son accord.
6. Dans chaque fichier repris, le tampon passe à la nouvelle version. Celui du `JOURNAL_METHODE.md` passe à chaque migration vers une version publiée, même si le journal ne change pas d'autre façon : il dit la version du projet. Une migration vers la section à paraître ne touche pas au tampon : les identifiants notés suffisent.
7. Chaque action de la table des sections appliquées, qu'elle soit appliquée, adaptée ou écartée, se note par son identifiant à la puce « Migrations appliquées » du bloc de vague : la migration ouvre sa propre section de vague, `### <AAAA-MM-JJ> — Migration vers <version>`, avec son bloc, « aucun » dans les autres puces. Une action déjà faite avant les identifiants, transmise par message par exemple, se note une fois `appliquée`, « avant les identifiants ». Une action notée est réglée ; une action d'une section postérieure à la version du projet, absente du journal, reste due.
8. `./verifier`, puis le commit, puis la fusion par la voie normale. Si `./verifier` échoue sur un contrôle nouveau, on corrige les données du projet, pas le contrôle.

La skill [verification-prealable](../global/skills/verification-prealable/SKILL.md) compare les fichiers tamponnés d'un projet au modèle : un écart signalé après la migration est une adaptation du projet, ou un ajout oublié.

## De 4.8 à la version suivante (à paraître)

| Fichier | Ce qui change | Comment l'adopter |
| --- | --- | --- |
| `outils/cout_chantier.py` | Le relevé sépare les modèles : après la part de reprise, les tokens par modèle et par rôle et modèle, puis leur prix en dollars par modèle et par rôle, lectures de cache comprises, lu dans une table à côté du script ; `--prix-comme <modèle>` met chaque réponse au prix d'un seul modèle. Les lignes d'avant, `cout_reel` compris, ne changent pas. Le mode `--ecart` passe dans `outils/ecart_chantier.py`, le prix dans `outils/prix_chantier.py` et sa table `outils/prix_chantier.json` : `cout_chantier.py` ne se lance plus sans eux. Table absente ou illisible : le relevé donne tout le reste, sans prix. | Copier les quatre fichiers ensemble dans `outils/`. Ses tests restent dans le dépôt du modèle : `./verifier` avertit une fois « aucun test à son nom » pour chacun des trois `.py`, sans bloquer. Les prix de la table sont ceux du jour de son relevé : un prix qui change se corrige dans la table. |

Dans ce dépôt, la convention des identifiants est celle de la section « De 4.7 à 4.8 ».

Actions à noter au journal :

| Action | À faire dans le projet | Mesure attendue en retour |
| --- | --- | --- |
| `M62-1` | Copier `outils/cout_chantier.py`, `outils/ecart_chantier.py`, `outils/prix_chantier.py` et `outils/prix_chantier.json` ensemble, ligne `outils/cout_chantier.py` du tableau. | À la clôture du chantier suivant : les blocs `modèles :`, `rôles par modèle :` et de prix collés sous le tableau de la fiche. |

Une mesure autre que « aucune » revient au bloc de vague, puce « Mesures pour le modèle », l'identifiant de l'action en tête de son premier champ.

## De 4.7 à 4.8

| Fichier | Ce qui change | Comment l'adopter |
| --- | --- | --- |
| `verifier` et `.githooks/lancer_tests.py` | Chaque étape est horodatée ; au-delà du budget, l'avertissement nomme les trois étapes hors tests les plus lentes avec leur durée, et `./verifier --mesures` donne la médiane et le maximum de chaque étape. Le journal `vibe-mesures.tsv` gagne une colonne `etapes` ; ses lignes anciennes restent lues, rien à convertir. | `.githooks/lancer_tests.py` : le remplacer. `verifier` non adapté : le remplacer. Adapté : reporter la fonction `horodater` et son premier appel après le `mktemp` (un second crée `ETAPES`, que le `trap` supprime aussi), l'appel `horodater "$*"` dans `etape()`, `horodater "Fin : hooks actifs, pyramide"` avant le contrôle des hooks, `horodater fin` et `--etapes "$ETAPES"` à l'appel du bilan. Une étape propre au projet, déclarée par `etape`, est mesurée sans rien de plus. |
| `CLAUDE.md` | La ligne « Avant d'écrire un utilitaire, cherche une bibliothèque. » nomme la skill chercher-l-existant et couvre aussi les scripts et les skills. | Remplacer la ligne par « Avant d'écrire un utilitaire, un script ou une skill : skill chercher-l-existant. » |
| `JOURNAL_METHODE.md` | Le bloc de vague gagne une sixième puce, `Mesures pour le modèle :`, une sous-puce par mesure qu'une version du modèle attend du projet : version et correctif, mesure et commande, effet attendu, atteint ou non. Une phrase dit que le dépôt du modèle lit le journal, et qu'un retour écrit seulement dans un message ne lui parvient pas. | Garder le récit et les blocs déjà écrits. Dans l'introduction, ajouter la phrase à la fin du premier paragraphe, passer « cinq puces » à « six puces » et ajouter le point 6 du gabarit ; la sixième puce entre à la prochaine section de vague. Les mesures déjà envoyées par message s'y recopient une fois. |
| `JOURNAL_METHODE.md` | Le bloc de vague gagne une septième puce, `Migrations appliquées :`, une sous-puce par action notée : l'identifiant, `appliquée`, `adaptée` ou `écartée`, ce qui a été fait ou la raison. La puce 6 nomme l'identifiant de l'action dont vient une mesure. Le tampon du journal dit la version du projet. | Passer « six puces » à « sept puces » et ajouter le point 7 du gabarit, ainsi que sa phrase sur le tampon ; la septième puce entre dès la section de vague de cette migration. Ne pas reporter la ligne « Migrations comprises à la copie » : elle ne vaut que pour un journal copié neuf. |
| `blocs.json` | Skill architecte 1.1 : un budget `octets` avec `"compression": "gzip"` se mesure fichier par fichier, comme le sert le serveur, et non plus sur les fichiers concaténés : sa mesure monte. Un bloc d'écran peut déclarer `entree` : son budget se confronte alors au poids servi, socle compris. Des lignes « hors du sens déclaré » peuvent apparaître, par les import maps, ou disparaître, par les imports en commentaire. | Relancer la carte et comparer chaque bloc `gzip` au contrôle de poids du projet. Pour chaque écran, ajouter `"entree": "<son fichier HTML>"` à son bloc. Relire les lignes « hors du sens déclaré ». Facultatif : `plafond_lignes` par extension (`{".js": 500, ".md": null}`) ou par bloc, `"doublons": false` sur les blocs de tests et de maquettes. |

Côté `global/`, par le `git pull` du dépôt : la skill chercher-l-existant 1.1 se charge aussi avant d'écrire un outil, un script, un crochet ou une skill ; la skill chantier 1.8 lance la carte de la skill [architecte](../global/skills/architecte/SKILL.md) au début de chaque chantier qui écrit du code, et l'appelle dans quatre cas, dont l'absence de `blocs.json`. Un projet de code ouvert avant la 4.5, ou dont le sujet « structure » était déjà tranché, n'en a pas : l'écrire avant le prochain chantier de code, par la skill architecte (« Les conventions du projet »), évite qu'il le soit en plein chantier. La skill verification-prealable 1.2 signale ce manque. La skill chantier 1.11 inscrit au backlog une ligne `remplacer <X> par <module partagé>` pour chaque copie qu'un chantier n'a pas remplacée, colonne « touche » sur le fichier de la copie : un projet qui tient un backlog donne à ces lignes un type (par exemple « refacto ») s'il n'en a pas, pour que sa grille ne les classe pas comme des idées pour l'utilisateur.

Dans ce dépôt : un identifiant vaut `M<numéro de la fiche d'origine, sans les zéros de tête>-<rang>`, ne change jamais et ne se réemploie pas ; une action retirée garde sa ligne, « (retirée) » en tête de sa colonne « À faire » ; aucune cellule ne contient de barre verticale ; une action qui change un fichier de `modele/` s'ajoute aussi à la ligne « Migrations comprises à la copie » du gabarit du journal, vidée à chaque version publiée.

Actions à noter au journal :

| Action | À faire dans le projet | Mesure attendue en retour |
| --- | --- | --- |
| `M42-1` | Projet de code sans `blocs.json` : l'écrire par la skill architecte (« Les conventions du projet ») avant le prochain chantier de code. | Au chantier de code suivant, la ligne « architecte : non requis » ou son cas, relevée dans la fiche du chantier. |
| `M45-1` | Reprendre `verifier` et `.githooks/lancer_tests.py`, ligne `verifier` du tableau. | `./verifier --mesures` après une vague : médiane et maximum des trois étapes les plus lentes. |
| `M46-1` | Remplacer la ligne « chercher-l-existant » du `CLAUDE.md`, ligne `CLAUDE.md` du tableau. | Au prochain outil, script ou skill écrit au projet : la skill chargée ou non, et son tableau dans la fiche. |
| `M46-2` | Ajouter la sixième puce du bloc de vague, première ligne `JOURNAL_METHODE.md` du tableau. | aucune |
| `M48-1` | Projet qui tient un backlog : y donner un type aux lignes `remplacer <X> par <module partagé>` (par exemple « refacto ») s'il n'en a pas. | Au premier chantier qui touche le fichier d'une ligne de refacto : remplacements faits et refusés, avec leurs conditions. |
| `M49-1` | Projet qui a un `blocs.json` : ajouter `"entree": "<fichier HTML de l'écran>"` au bloc de chaque écran, ligne `blocs.json` du tableau, puis relancer la carte. | Pour chaque écran : son poids servi par la carte, face au contrôle de poids du projet, et l'écart. |
| `M51-1` | Ajouter la septième puce du bloc de vague et la phrase du tampon, seconde ligne `JOURNAL_METHODE.md` du tableau, puis y noter les actions de cette section. | aucune |

Une mesure autre que « aucune » revient au bloc de vague, puce « Mesures pour le modèle », l'identifiant de l'action en tête de son premier champ.


## De 4.6 à 4.7

| Fichier | Ce qui change | Comment l'adopter |
| --- | --- | --- |
| `CLAUDE.md` | Sous le budget de 400 mots. Les règles que porte le `CLAUDE.md` global en sortent : une tâche par demande, décision déjà prise, worktree, commit de ses seuls fichiers, réglage d'une autre session, `--no-verify`, tout chiffre, commandes longues, 80 % de contexte. « Avant d'agir » ne garde que la lecture de `PASSATION.md` ; la ligne « avant le premier fichier de code » se fond dans « Cadrage », qui renvoie au butoir du sujet « structure du code et contrats ». Le classement des choix de design et « ce qui se mesure se vérifie par une commande » sortent : les skills cadrage-design et construire-ecran les portent. « Noms » renvoie au sujet « vocabulaire », « Tests » aux données que tranche le sujet « données ». « Git » reçoit la procédure du bit exécutable ; ses trois règles de session maître partent dans `SESSIONS_PARALLELES.md`. « Fin de session » sort. | Fichier non modifié : le remplacer. Adapté : retirer une règle commune seulement si le `CLAUDE.md` global du poste la porte ; garder les règles propres au projet ; ajouter la ligne « Sessions parallèles : lis SESSIONS_PARALLELES.md. » |
| `SESSIONS_PARALLELES.md` | Nouveau, lu à la demande : fusion d'une branche dès qu'elle est prête, pas de branche de vague, fusion sur une principale rouge réservée à une branche de réparation. Texte inchangé. | Copier le fichier. |
| `verifier` | Python n'est tenu pour présent que si `"$PY" --version` répond en code 0. Un exécutable qui répond à `command -v` sans être Python, comme l'alias du Microsoft Store sous Windows, est dit absent au contrôle des fonctions Python et au lancement des tests : avertissement sur le poste, échec en CI. | Fichier non adapté : le remplacer. Adapté : reporter le test dans ses deux contrôles de présence de Python, `command -v "$PY" >/dev/null` devenant `"$PY" --version >/dev/null 2>&1`. |

Côté `global/`, à reporter à la main dans `~/.claude/CLAUDE.md` si on veut l'alléger aussi : la section « Modèles » devient une ligne d'Environnement ; Environnement gagne « une valeur absente se demande, puis se propose ici » ; sortent la ligne « avant le premier fichier de code d'un dossier sans ./verifier » (la description de la skill ouverture-projet la porte), la procédure du bit exécutable (passée au modèle) et la section « Skills » (ses deux règles d'écriture passent au `CLAUDE.md` du dépôt vibe-coding, « propose une skill après trois fois » sort). Les autres règles restent, en plus court.

## De 4.5 à 4.6

| Fichier | Ce qui change | Comment l'adopter |
| --- | --- | --- |
| Le backlog du projet, s'il en tient un | La skill chantier 1.6 croise les idées ouvertes avec les fichiers du chantier, par la colonne « touche » de chaque idée. | Ajouter à chaque idée la colonne « touche » : un chemin ou un motif de fichiers, rempli au tri. La skill n'agit que si le `CLAUDE.md` du projet ou sa convention nomme le backlog. Rien pour un projet sans backlog. |

Côté `global/` : la skill chantier 1.6 arrive par le `git pull` du dépôt.

## De 4.4 à 4.5

| Fichier | Ce qui change | Comment l'adopter |
| --- | --- | --- |
| `CLAUDE.md` | Une ligne dans « Preuve » : un contrôle de `./verifier` mesure ce que nomme sa décision et cite sa fiche. | Ajouter la ligne. |
| `CLAUDE.md` | Une section « Commandes longues », avant « Fin de session » : une commande plus longue que le délai de l'outil se lance en arrière-plan, sa sortie dans un fichier, et un délai dépassé se vérifie avant toute relance ; un processus ne s'arrête que par son numéro, jamais par motif. | Ajouter la section telle quelle. Si le `PASSATION.md` ou le journal du projet porte déjà cette leçon, la retirer d'« À savoir » : la règle la remplace. La ligne « une suite lourde à la fois sur le poste », si le projet l'a déjà, sort : le verrou du poste la remplace. |
| `CLAUDE.md` | « Preuve » : avant de déclarer une tâche finie, la vérification de son niveau, `./verifier --rapide` en local, la suite complète étant la CI de la branche. « Tests » : un test attend une condition, jamais une durée. | Remplacer la ligne « Lance ./verifier avant de déclarer une tâche finie » ; ajouter la phrase à la ligne « Date fixée. Ordre explicite. » |
| `PASSATION.md` | L'en-tête dit que la session maître seule écrit le fichier quand elle coordonne ; deux lignes de la passation de vague, « Main rendue » et « Mesures ». | Reprendre l'en-tête et les deux lignes dans le gabarit, sans toucher aux sections en cours. |
| `verifier` | Un mode `--plage BASE TIP` : les fichiers et chaque commit de la plage, lus dans git (secrets, fichiers interdits, poids, termes, fusions comprises), puis les tests des modules touchés. Les niveaux de vérification : un budget de durée par niveau et par fichier de test, un délai par fichier et un rejeu, `tests/lents.txt`, le journal des mesures et `--mesures`, le verrou du poste pour le mode complet et `--fusion`. | Remplacer le fichier par celui du modèle, puis y reporter les réglages du projet (tête du fichier, `lister_tests`, `lancer_tests`). |
| `.githooks/pre-push` | Vers toute branche, principale comprise : `./verifier --plage`, la CI jugeant la suite complète. Envoi déjà à jour : rien. Lancé à la main : complet. | Remplacer le fichier ; `git add --chmod=+x .githooks/pre-push`. Si le projet essayait Ak (envoi de la principale en rapide), l'écart noté dans sa fiche d'essai se retire : le modèle envoie désormais la principale par `--plage`. |
| `.githooks/ci_principale.sh` | Nouveau : la branche principale, la CI qui compte et le mot des branches de réparation, lus par les trois crochets. | Copier le fichier et régler ses trois variables (`PRINCIPALE`, `WORKFLOW_CI`, `MOT_REPARATION`) ; il est lu, pas lancé : pas de bit exécutable. |
| `.githooks/pre-merge-commit`, `.githooks/pre-commit` | Une fusion dans la principale, sans conflit ou conclue après conflit, est refusée quand sa dernière CI terminée est rouge, sauf depuis une branche de réparation. Elle contrôle ensuite les fichiers de la plage fusionnée, sans tests, et se juge par la dernière CI du commit fusionné, lue par `gh` : verte, acceptée ; rouge, en cours ou absente, refusée. Sans `gh` : `./verifier --fusion` sur le poste, sous le verrou. `pre-commit` : les tests ne bloquent pas sur une branche dont le nom contient « chantier ». | Remplacer les deux fichiers ; `git add --chmod=+x` sur chacun. |
| `.githooks/lancer_tests.py`, `.githooks/verrou_poste.py` | Nouveaux : le lancement des tests (délai, rejeu, budgets, journal des mesures) et le verrou du poste, appelés par `./verifier`. | Copier les deux fichiers ; ils sont lancés par Python, pas par git : pas de bit exécutable. |
| `.github/workflows/verifier.yml` | Deux jobs : à chaque envoi, `./verifier --fusion` en 10 minutes au plus ; chaque nuit et à la main, `./verifier` complet, tests lents compris, en 30 minutes au plus. | Reprendre les deux jobs, en gardant l'installation des dépendances du projet. |
| `.githooks/termes_interdits.py` | Lit aussi une plage de commits, fusions comprises. | Remplacer le fichier. |
| `JOURNAL_METHODE.md` | Nouveau : le journal de méthode, chaque section de vague finie par son bloc de vague. | Absent : copier le gabarit, sous le nom du projet. Présent : garder le récit, ajouter sous son titre le paragraphe du gabarit sur le bloc de vague, et le bloc à la prochaine section de vague. |
| `.gitattributes` | `JOURNAL_METHODE.md merge=union`. | Ajouter la ligne si le projet ne l'a pas déjà. |
| `outils/cout_chantier.py` | Nouveau : le relevé du coût d'un chantier, session et sous-agents, et l'écart médian (`--ecart registre`). | Copier le fichier dans `outils/` du projet. Ses tests restent dans le dépôt du modèle : au commit de la copie, `./verifier` avertit une fois « aucun test à son nom », sans bloquer. |
| `registre/0000-convention.md` | `cout_reel` relevé par `outils/cout_chantier.py` ; un chantier par session à part ; les marques `Mesure : partielle (session maître)` et `Mesure : non recomptée (<raison>)` ; à la clôture, la sortie de l'outil et, en cas de dépassement, `Cause de l'écart`. La phrase « un chantier mené en session principale n'a aucun coût mesurable » sort. | Reporter les lignes du champ `cout_reel`, des deux puces sous le tableau des champs et de la section « Mesure ». Puis recompter les cinq derniers chantiers clos : `--branche chantier/<id>` pour chacun dont les transcriptions sont encore sur le poste (nouveau `cout_reel`, l'ancien gardé dans le texte) ; les autres reçoivent `Mesure : non recomptée (<raison>)`. |
| `SUJETS.md` | L'événement « premières sessions parallèles », et le sujet « méthode revue avant le parallèle » (vérification, crochets, CI), ses écarts en constats au journal de méthode. | Ajouter l'événement à sa place dans la liste, et le sujet `ouvert` ; `tranché` si le projet a déjà revu sa méthode en passant au parallèle, la colonne « où » nommant la fiche ou la section du journal. |

Passer aux niveaux de vérification (décrits dans [l'outillage](outillage.md#les-niveaux-de-vérification)), dans l'ordre :

1. Copier les nouveaux fichiers de `.githooks/`, remplacer les crochets et `./verifier` comme le dit le tableau, puis reporter dans `./verifier` les réglages du projet. Les budgets (`BUDGET_*`, `FACTEUR_DELAI`) restent ceux du modèle tant qu'aucune mesure ne dit autre chose.
2. Reprendre `verifier.yml` avec son job de nuit, puis lancer ce job une fois à la main (`workflow_dispatch`) et le lire jusqu'au vert.
3. Mesurer : `./verifier` complet sur le poste, puis `./verifier --mesures`. Chaque fichier de test au-delà de 10 s, nommé par un avertissement, s'inscrit dans `tests/lents.txt` ; il en sort quand il repasse sous son budget. Ce qu'un projet tenait déjà dans `tests/lents.txt` se garde, puis se relit à la même mesure.
4. Le nombre de places du verrou est un réglage du poste, pas du projet : rien à écrire par défaut, une place. Un fichier `places` ne s'écrit dans `~/.config/vibe-coding/places` qu'après une mesure qui montre qu'une seconde suite tient sur le poste sans délais ni rejeux.
5. Retirer du `CLAUDE.md` du projet, et des prompts de sous-agents qu'il garde, toute consigne « une suite lourde à la fois » ou « mettre en pause l'autre session » : le verrou fait attendre la seconde suite.

Côté `global/CLAUDE.md`, à reporter à la main dans `~/.claude/CLAUDE.md` : la ligne de « Preuve » dit « la vérification de ton niveau », la suite complète étant la CI ; la ligne « Une suite lourde à la fois sur le poste » de « Commandes longues » sort.

Liste de contrôle de la méthode du premier jour, à revoir une fois pendant cette migration ; ce qui manque s'ajoute sur la branche de migration :

- un test au moins passe, et la dernière CI de la branche principale est verte ; sinon, le test du squelette de la skill ouverture-projet, puis la CI lue jusqu'au vert ;
- dans `SUJETS.md`, la colonne « où » du sujet « tests » nomme la skill chercher-l-existant tant qu'il est ouvert : lanceur et outils de contrôle existants avant tout contrôle écrit pour le projet ;
- celle du sujet « structure du code et contrats », ouvert, nomme la skill architecte, si le dépôt la porte et que l'installateur relancé l'a reliée ;
- le journal de méthode a son bloc de vague, et le projet est inscrit dans la liste locale des projets lus par le dépôt du modèle, sur le poste de lecture.

Côté `global/` : la skill passation 4.8, la skill chantier 1.5 et la skill ouverture-projet 2.0 arrivent par le `git pull` du dépôt. `global/CLAUDE.md` gagne la même section « Commandes longues », avant « Secrets et données » : elle se reporte à la main dans `~/.claude/CLAUDE.md` (l'installateur pose le modèle à côté, sous `CLAUDE.vibe-coding.md`, si le fichier existe déjà).

## De 4.3 à 4.4

| Fichier | Ce qui change | Comment l'adopter |
| --- | --- | --- |
| `SUJETS.md` | Nouveau : la carte des sujets, chacun avec son déclencheur, son butoir et son état. Elle compte le sujet « identité visuelle ». | Sur un projet déjà commencé, la skill [ouverture-projet](../global/skills/ouverture-projet/SKILL.md) l'adopte sans doublon : elle marque `tranché` ce que le projet a déjà décidé. Ne pas copier le gabarit brut. |
| `CLAUDE.md` | Une ligne « avant le premier fichier de code », une section « Cadrage » de trois lignes, trois lignes dans « Git » : fusionner une branche prête sans attendre les autres chantiers, pas de branche de vague, pas de fusion sur une branche principale rouge sauf depuis `reparation/<nom>`. | Ajouter les lignes, sans toucher aux règles propres au projet. La section « Cadrage » ne sert qu'avec un `SUJETS.md`. |
| `verifier` | Nouveaux contrôles : un outil absent échoue en CI et avertit sur le poste ; les tests de `tests/pixels.txt` avertissent en CI ; un titre en double dans un fichier fusionné en union échoue ; une fiche `chantier` close sans `cout_reel` échoue ; `PASSATION.md` avertit au-delà de 15 000 octets et échoue au-delà de 25 000. Il tourne aussi sous le bash 3.2 de macOS. | Remplacer s'il n'a pas été modifié, en gardant les seuils que le projet a changés. Le premier passage peut échouer sur l'existant : fiches closes sans coût, passation trop longue. Relever le coût réel, consolider la passation. |
| `.githooks/pre-merge-commit` | Refuse une fusion dans la branche principale quand sa dernière CI terminée est rouge, sauf depuis une branche `reparation/…`. Sans `gh` ou sans réseau, il avertit. | Remplacer, puis `git ls-files -s .githooks/pre-merge-commit` doit afficher 100755. Adapter `PRINCIPALE` si la branche principale ne s'appelle pas `main`. |
| `.gitattributes` | `PASSATION.md merge=union`. | Ajouter la ligne, et celles des autres fichiers où chaque session ajoute en fin de liste (journal, idées). |
| `.github/workflows/verifier.yml` | Les dépendances s'installent depuis le verrou du projet : `package-lock.json` (`npm ci`), `uv.lock` (`uv sync --locked`) ou `requirements.txt`. Un manifeste sans verrou fait échouer la CI. | Remplacer l'étape d'installation, sauf si celle du projet fait déjà la même chose. Committer le verrou s'il manque. |
| `PASSATION.md` | Une section datée par session, retirée quand sa branche est fusionnée, et « À décider » en tête. | Réécrire la passation dans ce format : ne garder que ce qui reste à faire, le reste vit dans le registre et les commits. |
| `.claude/launch.json` | Nouveau : les serveurs que l'agent lance pour voir l'app, dont un servi sur données fictives. | Retiré du modèle après la 4.4 : ne pas le reprendre ; déclarer ses propres serveurs si l'agent doit voir l'app. |

Côté `global/`, rien à faire dans les projets : la skill passation (versions 4.4 et 4.5), ouverture-projet et cadrage-design 1.1 arrivent par le `git pull` du dépôt. Les nouvelles skills [construire-ecran](../global/skills/construire-ecran/SKILL.md) et [revue-ecran](../global/skills/revue-ecran/SKILL.md) demandent en plus de relancer l'installateur, qui crée leur lien. La skill construire-ecran crée elle-même le fichier `ecrans.json` d'un projet, au premier écran qu'elle construit.
