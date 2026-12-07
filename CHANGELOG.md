# Historique

## À paraître

- Guide, partie D : une section « Sessions parallèles » porte les règles d'une vague, tirées d'un projet d'application mené avec jusqu'à huit sessions à part (registre/0020, 0021). La session maître demande à l'humain l'accord de lancer la liste nommée des sessions, fixe le nombre de sessions qui codent d'après la mémoire libre, réserve les numéros du registre, prépare les absences, tient seule « À décider » et fusionne seule. Elle fusionne une branche dès qu'elle est prête, sauf si une autre branche ouverte touche les mêmes fichiers, après avoir relu son diff, et reporte elle-même au journal des changements les lignes que les sessions mettent dans leur rapport. Sa passation de vague dit « main rendue » avec le numéro de la CI en cours, et la suivante répare un rouge avant toute fusion. Une session à part ne s'adresse à la session maître que pour « prêt », une question, un blocage ou une pièce commune. Son brief nomme les pièces communes avec l'accord déjà donné, les sessions sœurs dont elle dépend et la question à leur poser en premier. Elle ne fusionne pas. Lexique : pièce commune, session à part, session maître, vague.
- Modèle : SUJETS.md gagne le sujet « identité visuelle » (logo, couleurs, typographie), de « SPEC validée » au « premier écran codé » (registre/0021, A9). Constat : un logo arrivé après coup a fait changer la couleur de deux écrans déjà codés.
- Règle des deux projets abandonnée (registre/0023) : une skill globale est terminée, et une pratique de la partie G passe dans les règles, quand un essai dans un projet a donné sa mesure. Le CLAUDE.md du dépôt, le README et les parties C et G du guide le disent.
- Modèle : `./verifier` tourne sous le bash 3.2 de macOS. `mapfile` y manquait : la liste des tests restait vide et la vérification finissait à 0 échec sans rien lancer. Les tableaux vides sous `set -u` et l'alternance `\|` propre à GNU grep sont corrigés aussi. `outils/tester_verifier.sh` lance `./verifier` dans un projet jetable, et le workflow du dépôt le joue avec `/bin/bash` sous macOS.
- Skill passation, version 4.4 : une dernière étape « Archivage » vérifie que le worktree est propre et fusionné, que l'envoi est fait selon la section « Envoi » du CLAUDE.md du projet (sans elle, tout envoi demande une validation) et que la passation est transmise. Les trois remplies, elle propose une fois d'archiver la discussion ; sinon, elle dit ce qui manque. La discussion maître le fait pour chaque sous-discussion. `global/CLAUDE.md` demande de lancer passation en fin de discussion.
- CLAUDE.md du dépôt : la section « Push » devient « Envoi », le nom que lit la skill passation. Une branche fusionnée dans main avec une CI verte est retirée sans demander : worktree, branche locale, branche distante. Seule la suppression d'une branche distante non fusionnée demande encore une validation.
- Le dépôt a son registre : `registre/0000-convention.md` renvoie à la convention du modèle et déclare les étapes du dépôt.
- Skill ouverture-projet, à l'essai : elle demande d'abord le type de projet (outil personnel, outil utilisé par d'autres, app avec identité visuelle), qui décide des sujets sans objet et de la proposition de cadrage-design. Dans un dossier vide, elle déroule le jour 0 du README ; dans un projet déjà cadré, elle adopte le modèle sans rien recopier, montre ce qui sera créé, modifié ou relié et attend l'accord. Le CLAUDE.md du projet reçoit deux renvois : la ligne « Prochain sujet dû » de PASSATION.md, la charte de design avant tout écran.
- Modèle : `SUJETS.md`, la carte des sujets d'un projet, chacun avec un déclencheur (pas avant) et un butoir (pas après), deux événements observables, et son état. La pile technique y fait quatre sujets : langage, interface, stockage, hébergement. Un choix technique tranché devient un arbitrage du registre qui dit s'il est facile ou coûteux à défaire.
- `global/CLAUDE.md`, section « Cadrage » : proposer ouverture-projet avant le premier fichier de code d'un dossier sans `./verifier`. Le CLAUDE.md du modèle reçoit le reste, qui ne sert que dans un projet cadré : proposer un sujet à son déclencheur et s'arrêter avant son butoir ; classer chaque choix de design en convention, tranché par la charte ou goût, et vérifier par une commande ce qui se mesure. Le fichier global, chargé dans toutes les sessions, ne garde que ce qui sert partout.
- Skill passation, version 4.5 : quand le projet a un `SUJETS.md`, une ligne « Prochain sujet dû » sous le titre de PASSATION.md.
- Skill cadrage-design, à l'essai, avec son gabarit de charte : mission, personas, parcours, moments (pics et creux), mots, principes fusionnés puis classés par priorité, références réelles, choix mesurés par un script du projet, maquettes, grille réduite aux choix tranchés par la charte et aux hypothèses à tester. Dosée selon le type de projet.
- Modèle, garde-fou « prêt à coder » : `SUJETS.md` gagne le sujet « structure du code et contrats » (blocs de l'app, chemin d'une donnée, échanges entre écrans et serveur, contrat d'entrée essayé sur une vraie source), de « SPEC validée » au « premier fichier de code ». Avant le premier fichier de code, le CLAUDE.md du modèle demande à l'agent de vérifier de lui-même que la structure est écrite, que CONTRAT.md décrit le code à venir et non un premier jet, et que l'utilisateur a essayé le contrat d'entrée sur une vraie source. Quand un choix se tranche, l'agent met à jour dans le même commit tout document qui disait « à revoir quand … ». Constat sur un projet réel : l'agent allait coder sans structure écrite, avec un contrat de premier jet que personne n'avait rouvert à la clôture des choix techniques, et c'est l'utilisateur qui l'a arrêté. Skill ouverture-projet, version 1.1 : un `SUJETS.md` déjà présent reçoit les sujets du modèle qui lui manquent, et le nouveau sujet n'est `tranché` qu'avec ses trois preuves.
- Partie G du guide : deux pratiques à l'essai, ouvrir un projet par la carte des sujets, et cadrer le design par les moments et les principes. Le jour 0 du README renvoie à la skill ouverture-projet. Lexique : butoir, déclencheur, moment clé.
- Partie G du guide, deux pratiques à tester tirées d'un projet d'application. Lancer des chantiers d'écrans en parallèle : le contrat de chaque écran écrit avant, un fichier par moment du parcours dans chaque couche commune dès le deuxième écran, et des fichiers nommés dans chaque fiche de chantier, sans fichier commun à deux chantiers ouverts. Un contrôle de `./verifier` mesure ce que nomme sa décision, et la cite.

- CI du dépôt : la fusion ne dépend plus que de machines Linux, toujours libres. `verifier-depot` joue les contrôles sous Ubuntu, puis `./verifier` du modèle sous bash 3.2, le bash de macOS, dans un conteneur Linux. `verifier-macos` les rejoue sous macOS quand un envoi touche un dossier de scripts, chaque lundi sur main et à la main ; il est indicatif et ne bloque pas la fusion. Les deux partagent `controles.yml`. Constat : en un après-midi, GitHub a annulé trois fois le job macOS faute de machine libre, sans qu'aucun test ait joué, et chaque fusion attendait sa relance.

## 4.3, 9 novembre 2026

- Garde de publication du dépôt : un mode `--plage <début>..<fin>` contrôle chaque commit d'une plage (son arbre entier, son message, les adresses de son auteur et de son validateur) et nomme les commits en faute. Le nouveau hook pre-push le joue sur chaque référence envoyée : une branche nouvelle est contrôlée sur tout son historique, une suppression de branche passe. `git push --no-verify` saute ce hook : seul un contrôle côté serveur couvre ce cas.
- CLAUDE.md du dépôt : le push n'attend plus de validation quand le pre-push et les tests passent et que le diff relu ne contient aucune donnée personnelle. main ne reçoit qu'une fusion d'une branche dont la CI est verte. La validation reste demandée pour un push forcé, une suppression de branche distante, une modification de la garde ou de ses listes, les licences, et tout doute sur une donnée personnelle.
- Installation vérifiée sous Linux (WSL2) : liens à la place des jonctions, hooks déclarés avec python3, bit exécutable conservé au clone. `outils/tester_installateur.sh` rejoue ces contrôles dans un HOME jetable, sous macOS et Linux.
- Skill verification-prealable : le dépôt du modèle est trois niveaux au-dessus du lien de la skill, pas deux. Avec deux, le contrôle de dérive cherchait `modele/` dans `global/`.
- Modèle : `.github/workflows/verifier.yml` lance `./verifier` à chaque push, sur Ubuntu. En CI, `./verifier` saute les tests nommés dans `tests/locaux.txt` (données locales, secret) et le contrôle des termes interdits si leur liste est absente, et l'annonce ; sur le poste, tout est lancé. Le CLAUDE.md du modèle le dit à l'agent.
- Dépôt : un workflow lance la garde de publication et le test de l'installateur, sur Ubuntu et macOS. Sans liste privée en CI, la garde y reçoit une liste au terme introuvable : les termes privés restent contrôlés par le hook, sur le poste.

## 4.2, 9 novembre 2026

- Partie G du guide, « À tester » : une pratique y entre avec ce qu'on en attend, sa mesure et le projet où elle sera essayée, et passe dans les règles quand elle a marché dans deux projets. Le README l'annonce ; les règles 1, 3, 5 et 7, le jour 0 et les parties A, C et F y renvoient.
- À tester : partir de l'existant (la question de plus à l'interview, le gabarit officiel, ne pas coder ce qui ne différencie pas, où chercher d'abord une bibliothèque et sur quelles preuves la choisir), les décisions irréversibles du jour 0 et la revue de sécurité à chaque seuil d'exposition, le niveau de contrôle (builder, éditeur, agent) avec l'export du code vérifié avant de commencer.
- À tester aussi : la séparation du plan et de l'exécution, à l'essai dans la skill chantier, et l'effort par étape, prévu après cet essai.
- Skill chantier, à l'essai : un modèle de plan (spec, revue) et un modèle d'exécution (tests, code), déclarés dans le CLAUDE.md global ; l'exécutant remonte au modèle de plan après deux échecs, un écart ou une question non tranchée ; la fiche close note les modèles et le nombre de remontées. Le CLAUDE.md global du dépôt gagne la section Modèles à remplir.
- Skill chercher-l-existant : avant de coder un composant, chercher ce qui existe et vérifier chaque candidat avec ses sources, sans rien installer.
- Skill passation : signaler les écarts du dépôt de configuration personnelle déclaré dans le CLAUDE.md global.
- Partie F : les outils durables s'installent hors d'AppData, où une application empaquetée peut rediriger les écritures.
- Lexique : builder, décision irréversible, gabarit, seuil d'exposition.

## 4.1, 5 novembre 2026

- Première publication en dépôt public. Le guide, le modèle de projet, les skills et les hooks communs vivent désormais au même endroit et évoluent dans les mêmes commits.
- Rendue généraliste : plus de nom de projet, d'outil interne ni de chemin personnel. Le guide vaut pour tout agent de code.
- Ajouts issus de la pratique : la partie sur le travail en parallèle (index, configuration et hooks partagés entre sessions, une session ne défait pas le réglage d'une autre, hooks committés pour les worktrees), les fichiers générés livrés distingués des jetables, la règle de création et de revue des skills, un sixième champ « statut » au registre.
- Partie C : un contrôle se range selon sa durée (commit, fusion, envoi), sinon il finit désactivé.
- Le bit exécutable : `git commit -- <chemins>` reste la règle pour un fichier déjà suivi ; un nouveau script passe par `git add --chmod=+x` et un commit sans chemin. Le pre-commit du modèle refuse un hook qui n'est pas en 100755 dans l'index ; le jour 0 du README donne la commande qui les y met.

## 4, 5 novembre 2026

- Structure en trois parties selon le lecteur : un socle de 14 règles, une partie pour aller plus loin, et un modèle pour l'agent. La v3 était organisée par thème, en 29 commandements.
- Le pourquoi reste côté humain ; les règles côté agent sont à l'impératif et sans justification. Les contrôles sont fournis plutôt que décrits.
- Les chiffres passés en annexe.
- Nouvelles règles du socle : décider personnel ou à reprendre (3), un prompt une tâche et la passation (8), décisions consultées avant toute question (9), pas de fichiers produits dans git (10), un chiffre se calcule (13).
- Règles nuancées après relecture par un développeur : les valeurs hors du code mais pas d'abstraction avant le deuxième cas (7), un circuit du premier jour concret et non une architecture (5), des plafonds de taille qui valent pour tous les langages et sont des détecteurs de principes non respectés.

## 3, 2 octobre 2026

- Confrontation à un kit interne de contribution encadré par une équipe tech : ajout du squelette du premier jour, des tests déterministes, du test des tests, des droits minimum, du budget d'exécution et d'une commande de vérification unique.

## 2, 22 septembre 2026

- Confrontation à la documentation officielle de Claude Code, au format AGENTS.md, à la pratique spec-driven et à deux sources empiriques de 2026.

## 1, septembre 2026

- Première version, tirée des mesures d'un projet d'audit de contenu : 69 modules, 69 555 lignes, 233 points de décision, 30 millions de tokens sur 4 semaines.
