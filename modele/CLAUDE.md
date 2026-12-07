# Règles du projet

Modèle vibe-coding 4.4

## Avant d'agir
- Lis PASSATION.md et le dernier commit. Rien d'autre sans raison.
- Avant de me poser une question, cherche la réponse dans registre/ (sections « Tranché »).
- Une tâche par demande. Si la tâche touche plus de deux fichiers, dis-le.
- Avant le premier fichier de code, vérifie toi-même trois points et propose ce qui manque, sans attendre que je te le rappelle : la structure est écrite (blocs de l'app, chemin d'une donnée, échanges entre écrans et serveur) ; CONTRAT.md décrit le code à venir, pas un premier jet ; j'ai essayé le contrat d'entrée sur une vraie source, et CONTRAT.md note la date et la source.

## Cadrage
- Un sujet de SUJETS.md se propose quand son déclencheur est atteint, en fin de réponse, un seul à la fois. Avant une tâche qui franchit le butoir d'un sujet ouvert, arrête-toi et propose son questionnaire. Un report se fait jusqu'à un événement nommé.
- Quand un choix se tranche, cherche « à revoir » dans les .md du projet. Dans le même commit, mets à jour tout document qui attendait ce choix et retire sa mention « à revoir ».
- Classe chaque choix de design : convention, tranché par la charte, ou goût. Seul le deuxième se justifie, en citant sa source (P2, M3). Ne parle d'un choix que s'il contredit un principe ou si rien ne le tranche. Ce qui se mesure (contraste, taille des cibles, couleurs hors jetons) se vérifie par une commande.

## Code
- Fichier de code : 500 lignes maximum, tous langages. Au-delà, scinde selon les responsabilités.
- Fonction : au-delà de 80 lignes, scinde ou justifie.
- Sépare récupération des données, calculs et affichage.
- Passe connexions, clients et horloge en paramètre.
- Pas de valeur métier en dur : table de référence.
- Pas d'abstraction avant le deuxième cas réel. Pas d'option non demandée.
- Noms : vocabulaire du glossaire. Mot absent : demande.
- Avant d'écrire un utilitaire, cherche une bibliothèque.

## Tests
- Tests dans tests/, jamais dans src/.
- Sur données réelles anonymisées. Date fixée. Ordre explicite.
- Règle métier non tranchée par la donnée : test ignoré marqué ARBITRAGE.
- Test qui demande des données locales ou un secret : nomme-le dans tests/locaux.txt. La CI le saute. Ne le supprime jamais.

## Preuve
- Lance ./verifier avant de déclarer une tâche finie. Colle sa sortie.
- Tout chiffre cité sort d'une commande. Jamais de compte de mémoire.
- Un contrôle de ./verifier mesure ce que nomme sa décision : même objet, même unité, même condition. Il cite la fiche de sa décision.

## Git
- Toute session qui écrit travaille dans son propre worktree.
- Commit après chaque étape qui marche, avec tes seuls fichiers.
- Fichier entièrement à toi et déjà suivi : git commit -- <chemins>. Nouveau script, ou fichier dont le mode change : vérifie que l'index ne contient rien d'autre, git add --chmod=+x <fichier>, puis git commit sans chemin, puis git ls-files -s <fichier> doit afficher 100755.
- Les fichiers interdits sont dans .gitignore et refusés par le hook. Ne jamais utiliser --no-verify.
- Ne défais jamais un réglage git fait par une autre session : signale-le.
- Fusionne avec git merge --no-ff : une avance rapide ne joue aucun hook.
- Session maître : fusionne une branche dans la branche principale dès qu'elle est prête et son diff relu, sans attendre les autres chantiers. Exception : une autre branche ouverte touche les mêmes fichiers ; fusionne d'abord celle dont l'autre dépend, puis l'autre intègre la branche principale et redit « prêt ».
- Pas de branche de vague : chaque branche va dans la branche principale par la voie normale (CI verte, git merge --no-ff). Une branche encore en cours intègre la branche principale avant de dire « prêt ».
- Dernière CI de la branche principale rouge : ne fusionne qu'une branche reparation/<nom> qui la répare. Le hook pre-merge-commit le vérifie.

## Commandes longues
- Une commande qui peut dépasser le délai de l'outil (envoi ou commit dont le hook vérifie, suite complète) se lance en arrière-plan, sa sortie dans un fichier. Un délai d'outil dépassé ne dit rien du résultat : avant de relancer, vérifie que la commande ne tourne plus et relis l'état visé (la branche distante pour un envoi).
- N'arrête que les processus que tu as lancés et dont tu as noté le numéro. Jamais d'arrêt par motif de ligne de commande : d'autres sessions tournent sur le poste.
- Une suite lourde à la fois sur le poste (vérification complète, banc de test, copies d'essai) : en lancer plusieurs en parallèle se demande avant, à l'utilisateur, avec leur nombre.

## Fin de session
- Au-delà de 80 % de contexte : commit, mets à jour PASSATION.md, arrête.
