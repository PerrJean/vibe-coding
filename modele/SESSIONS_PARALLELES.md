# Sessions parallèles

Modèle vibe-coding 4.8

À lire quand plusieurs sessions travaillent sur le projet : une session maître et des sessions à part.

- Session maître : fusionne une branche dans la branche principale dès qu'elle est prête et son diff relu, sans attendre les autres chantiers. Après chaque fusion, envoie la branche principale selon la règle d'envoi du projet ; toute autre branche ouverte, mêmes fichiers ou non, l'intègre et rejoue sa vérification avant de dire « prêt », ou le redit. Deux branches sur les mêmes fichiers : fusionne d'abord celle dont l'autre dépend.
- Pas de branche de vague : chaque branche, celle de la session maître comprise, va dans la branche principale par la voie normale (envoyée, CI verte, git merge --no-ff). Une branche encore en cours intègre la branche principale avant de dire « prêt ».
- Avant de lancer une session à part, et tant qu'une est ouverte : skill chantier, « Côté session maître ».
- Dernière CI de la branche principale rouge : ne fusionne qu'une branche reparation/<nom> qui la répare. Le hook pre-merge-commit le vérifie.
