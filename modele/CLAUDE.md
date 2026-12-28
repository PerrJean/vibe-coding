# Règles du projet

Modèle vibe-coding 4.8

Ces règles s'ajoutent au CLAUDE.md global.

## Avant d'agir
- Lis PASSATION.md et le dernier commit. Rien d'autre sans raison.

## Cadrage
- Propose un sujet de SUJETS.md quand son déclencheur est atteint, en fin de réponse, un seul à la fois. Avant une tâche qui franchit le butoir d'un sujet ouvert, arrête-toi et propose son questionnaire : le premier fichier de code franchit celui de « structure du code et contrats », la première fusion celui de « dépôt distant et CI ». Un report va jusqu'à un événement nommé.
- Quand un choix se tranche, cherche « à revoir » dans les .md : dans le même commit, mets à jour chaque document qui l'attendait et retire la mention.

## Code et tests
- Avant d'écrire ou de relire du code ou un test : lis .claude/rules/code.md et .claude/rules/tests.md, sauf s'ils sont déjà dans ton contexte.
- Avant d'écrire un utilitaire, un script ou une skill : skill chercher-l-existant.

## Preuve
- La vérification de ton niveau : ./verifier --rapide en local, ./verifier --fusion avant une revue, puis une seule CI, sur la branche finie. Dépôt public : la CI juge chaque tour.
- Un contrôle de ./verifier mesure ce que nomme sa décision (même objet, unité, condition) et cite sa fiche.
- Quand tu présentes une spec ou un incrément, avant le code, dis quels critères seul l'humain peut jouer, et le geste attendu.
- Première lecture d'une API ou d'une source : affiche les noms des champs, et les valeurs des seuls champs retenus au sujet « données ». Les traces de l'outil de l'agent sont une copie des données.

## Git
- Fichier entièrement à toi et suivi : git commit -- <chemins>. Script nouveau, ou fichier dont le mode change : vérifie que l'index ne contient rien d'autre, puis git add --chmod=+x <fichier>, git commit sans chemin, puis git ls-files -s <fichier> affiche 100755.
- Fusionne avec git merge --no-ff : une avance rapide ne joue aucun hook.
- Sessions parallèles : lis SESSIONS_PARALLELES.md.
