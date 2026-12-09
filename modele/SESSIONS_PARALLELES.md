# Sessions parallèles

Modèle vibe-coding 4.7

À lire quand plusieurs sessions travaillent sur le projet : une session maître et des sessions à part.

- Session maître : fusionne une branche dans la branche principale dès qu'elle est prête et son diff relu, sans attendre les autres chantiers. Exception : une autre branche ouverte touche les mêmes fichiers ; fusionne d'abord celle dont l'autre dépend, puis l'autre intègre la branche principale et redit « prêt ».
- Pas de branche de vague : chaque branche va dans la branche principale par la voie normale (CI verte, git merge --no-ff). Une branche encore en cours intègre la branche principale avant de dire « prêt ».
- Dernière CI de la branche principale rouge : ne fusionne qu'une branche reparation/<nom> qui la répare. Le hook pre-merge-commit le vérifie.
