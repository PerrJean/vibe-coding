# Règles du projet

Modèle vibe-coding 4.8

Ces règles s'ajoutent au CLAUDE.md global.

## Avant d'agir
- Lis PASSATION.md et le dernier commit. Rien d'autre sans raison.

## Cadrage
- Propose un sujet de SUJETS.md quand son déclencheur est atteint, en fin de réponse, un seul à la fois. Avant une tâche qui franchit le butoir d'un sujet ouvert, arrête-toi et propose son questionnaire : le premier fichier de code franchit celui de « structure du code et contrats ». Un report va jusqu'à un événement nommé.
- Quand un choix se tranche, cherche « à revoir » dans les .md : dans le même commit, mets à jour chaque document qui l'attendait et retire la mention.

## Code
- Fichier de code : 500 lignes au plus, tous langages. Fonction : au-delà de 80 lignes, scinde ou justifie.
- Sépare récupération des données, calculs et affichage.
- Connexions, clients et horloge en paramètre. Valeurs métier dans une table de référence.
- Pas d'abstraction avant le deuxième cas réel. Pas d'option non demandée.
- Noms : le vocabulaire du sujet « vocabulaire ». Mot absent : demande.
- Avant d'écrire un utilitaire, un script ou une skill : skill chercher-l-existant.

## Tests
- Dans tests/, jamais dans src/. Données anonymisées, réelles ou fictives selon le sujet « données ». Date fixée, ordre explicite. Un test attend une condition, jamais une durée.
- Règle métier non tranchée par la donnée : test ignoré marqué ARBITRAGE.
- Test à données locales ou à secret : nommé dans tests/locaux.txt, que la CI saute. Jamais supprimé.

## Preuve
- La vérification de ton niveau : ./verifier --rapide en local, ./verifier --fusion avant une revue, puis une seule CI, sur la branche finie. Dépôt public : la CI juge chaque tour.
- Un contrôle de ./verifier mesure ce que nomme sa décision (même objet, unité, condition) et cite sa fiche.

## Git
- Fichier entièrement à toi et suivi : git commit -- <chemins>. Script nouveau, ou fichier dont le mode change : vérifie que l'index ne contient rien d'autre, puis git add --chmod=+x <fichier>, git commit sans chemin, puis git ls-files -s <fichier> affiche 100755.
- Fusionne avec git merge --no-ff : une avance rapide ne joue aucun hook.
- Sessions parallèles : lis SESSIONS_PARALLELES.md.
