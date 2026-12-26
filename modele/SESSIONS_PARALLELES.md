# Sessions parallèles

Modèle vibe-coding 4.8

À lire quand plusieurs sessions travaillent sur le projet : une session maître et des sessions à part.

- Une CI par branche : chaque tour de revue se juge sur le poste, dans le worktree, sans envoi. Dépôt public : chaque tour se juge sur la CI verte du commit envoyé. Finie, la branche intègre la principale une seule fois, part une seule fois, attend sa CI verte, puis « prêt ». Pas de réintégration après la fusion d'une autre branche, avant son propre tour d'être fusionnée.
- Session maître : fusionne une branche dans la branche principale dès qu'elle est prête et son diff relu, sans attendre les autres chantiers. Deux branches sur les mêmes fichiers : fusionne d'abord celle dont l'autre dépend. La principale a avancé depuis, dépôt public : la branche l'intègre et attend une nouvelle CI verte, sans autre fusion entre-temps. Dépôt privé ou sans CI : le résultat de la fusion se vérifie sur le poste avant son commit ; conflit ou rouge, git merge --abort, après git restore --staged de tout fichier étranger à la fusion que montre git status (l'abandon l'effacerait), et la branche intègre, corrige et renvoie.
- Pas de branche de vague : chaque branche, celle de la session maître comprise, va dans la branche principale par la voie normale (envoyée, CI verte, git merge --no-ff). La principale part selon la règle d'envoi du projet : après chaque fusion en dépôt public, une fois par lot de fusions en dépôt privé.
- Avant de lancer une session à part, et tant qu'une est ouverte : skill chantier, « Côté session maître ». Envoi, renvoi, fusion : même skill, « Envoi et CI ».
- Dernière CI de la branche principale rouge : ne fusionne qu'une branche reparation/<nom> qui la répare. Le hook pre-merge-commit le vérifie.
