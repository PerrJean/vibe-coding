# Règles du dépôt

Ce dépôt est public. Tout ce qui y entre devient public, et reste dans l'historique même après suppression.

## Avant d'agir
- Lis PASSATION.md s'il existe (note locale, jamais committée) et le dernier commit. Rien d'autre sans raison.
- Une décision déjà prise est dans PASSATION.md, le CHANGELOG ou un commit. Cherche-la avant de me poser la question.
- Une tâche par demande. Si la tâche touche plus de deux fichiers, dis-le.

## Rien de personnel
- Aucun nom de personne ni d'organisation privée (seule exception : l'auteur, dans LICENSE), chemin personnel, adresse e-mail, nom de projet, de client ou d'outil interne, secret. Les noms d'outils et de sources publiques restent permis. Écris `<projet>`, `$env:USERPROFILE`, `~`.
- La garde de publication (.githooks/pre-commit, pre-merge-commit pour une fusion, commit-msg pour le message et les identités) le contrôle à chaque commit, pre-push sur chaque commit envoyé. Auteur et validateur : adresse masquée GitHub. Ne la contourne jamais : ni --no-verify, ni core.hooksPath changé, ni liste retirée de vibe.listes.
- Un refus de la garde se corrige dans le fichier, ou se signale. Une liste privée ne se lit pas et ne s'affiche jamais.

## Git
- Toute session qui écrit travaille dans son propre worktree.
- Commit après chaque étape qui marche, avec tes seuls fichiers. Un commit par point demandé.
- Fichier entièrement à toi et déjà suivi : git commit -- <chemins>. Nouveau script, ou fichier dont le mode change : vérifie que l'index ne contient rien d'autre, git add --chmod=+x <fichier>, puis git commit sans chemin, puis git ls-files -s <fichier> doit afficher 100755.
- Ne défais jamais un réglage git fait par une autre session : signale-le.
- Fusionne avec git merge --no-ff : une avance rapide ne joue aucun hook.
- Une CI par branche : chaque tour de revue se juge sur le poste, dans le worktree, sans envoi. Dépôt public : chaque tour se juge sur la CI verte du commit envoyé. Finie, la branche intègre la principale une seule fois, part une seule fois, attend sa CI verte, puis « prêt ». Pas de réintégration après la fusion d'une autre branche, avant son propre tour d'être fusionnée.
- Session maître : fusionne une branche dans la branche principale dès qu'elle est prête et son diff relu, sans attendre les autres chantiers. Deux branches sur les mêmes fichiers : fusionne d'abord celle dont l'autre dépend. La principale a avancé depuis, dépôt public : la branche l'intègre et attend une nouvelle CI verte, sans autre fusion entre-temps. Dépôt privé ou sans CI : le résultat de la fusion se vérifie sur le poste avant son commit ; conflit ou rouge, git merge --abort, après git restore --staged de tout fichier étranger à la fusion que montre git status (l'abandon l'effacerait), et la branche intègre, corrige et renvoie.
- Pas de branche de vague : chaque branche, celle de la session maître comprise, va dans la branche principale par la voie normale (envoyée, CI verte, git merge --no-ff). La principale part selon la règle d'envoi du projet : après chaque fusion en dépôt public, une fois par lot de fusions en dépôt privé.
- Avant de lancer une session à part, et tant qu'une est ouverte : skill chantier, « Côté session maître ». Envoi, renvoi, fusion : même skill, « Envoi et CI ».

## Envoi
- Push libre quand : le pre-push passe (garde sur la plage), les tests passent, et le diff relu ne contient aucune donnée personnelle, même absente des listes.
- Sur main : seulement par git merge --no-ff d'une branche dont la CI est verte. La CI qui compte : le workflow verifier-depot ; verifier-macos est indicatif, un rouge s'y corrige dans une branche à part.
- Après la fusion dans main et une CI verte : git worktree remove, git branch -d, et suppression de la branche distante, sans demander.
- Demande toujours avant : push --force ou réécriture d'historique, suppression d'une branche distante non fusionnée dans main, modification de .githooks/ ou des listes de vibe.listes, LICENSE*, et tout doute sur une donnée personnelle.

## Contenu
- Une règle de modele/, de global/ ou de ce fichier n'entre, ne monte et ne sort que selon DISCIPLINE-DES-REGLES.md.
- Textes (README, guide/, CHANGELOG, recherche/) sous CC BY 4.0 ; code (modele/, global/, outils/) sous MIT. Un nouveau dossier de code s'ajoute à la phrase de licence du README.
- La doc à réutiliser vit dans README.md et guide/ ; l'outillage dans modele/ et global/, décrit par guide/outillage.md. Une nouvelle page de doc va dans guide/, et s'ajoute au tableau « Par où commencer » du README.
- Chaque page de guide/ commence par sa ligne « Pour qui, avant quoi ». La doc (README, guide/) ne renvoie jamais à registre/ ni à outils/ ; le CHANGELOG le peut.
- LICENSE-TEXTES est le texte officiel : ne le modifie jamais.
- Le pourquoi vit dans les textes. modele/ et global/ sont lus par l'agent : impératif, sans justification.
- Tout changement visible s'inscrit au CHANGELOG. Nouvelle version : relance python outils/estampiller_modele.py.
- global/skills/ et global/hooks/ sont reliés à ~/.claude sur ce poste : une modification y est active aussitôt, dans toutes les sessions.
- Une skill de global/skills/ se modifie dans le dépôt, sur une branche et dans un worktree, jamais à travers ~/.claude : la jonction mène au dossier principal et contourne le worktree.
- Une skill de global/skills/ ne cite aucun fichier en dur : elle découvre les conventions du projet courant. Elle n'écrit aucune commande ni aucun chemin propre à un système : elle lit la section Environnement du CLAUDE.md global.

## Code
- Fichier de code : 500 lignes maximum. Fonction : au-delà de 80 lignes, scinde ou justifie.
- Un script de modele/ ou de global/ se teste dans un dépôt ou un dossier jetable du scratchpad, jamais sur ce dépôt ni sur ~/.claude.
- Après une modification de global/hooks/ : py_compile, puis un essai sur un fichier jetable. Une erreur y coupe la garde de diff en silence.
- Une modification de global/skills/ n'est terminée qu'après avoir marché dans un projet, sa mesure relevée.

## Preuve
- Avant de déclarer une tâche finie : python .githooks/garde_publication.py --disque. Colle sa sortie.
- Un tour de revue se juge sur la CI verifier-depot (dépôt public) ; sur le poste, les seuls essais ciblés, --critere pour un banc. main a avancé avant une fusion : la branche l'intègre et repasse en CI. Vérification complète sur le poste, seulement quand la CI ne peut pas tourner : la garde ci-dessus, python outils/controler_versions_skills.py, python -m unittest des outils/test_*.py ; modele/ ou .githooks/ touchés : aussi les quatre bancs outils/tester_verifier*.sh et outils/tester_crochets*.sh ; construire-ecran ou architecte touchés : aussi leurs evals/ ; global/ touché : aussi outils/tester_installateur.sh ; lire_projets.py ou lecture_projet.py touchés : aussi outils/tester_lire_projets.py. Un banc à la fois : ils prennent le verrou du poste. Restent à la CI : bash 3.2, Linux, et les bancs dont les chemins ne sont pas touchés. Dans ce seul cas, aucun crochet d'ici ne comparant les arbres : fusion par git merge --no-ff --no-commit, vérification, git commit --no-edit.
- Tout chiffre cité sort d'une commande. Jamais de compte de mémoire.

## Fin de session
- Au-delà de 80 % de contexte : commit, mets à jour PASSATION.md, arrête.
