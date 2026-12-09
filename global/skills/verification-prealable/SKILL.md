---
name: verification-prealable
description: Contrôler l'environnement avant une passe longue ou sans surveillance, dans n'importe quel projet, pour qu'elle n'échoue pas sur sa dernière étape (push refusé, verrou git, autre session, tests déjà rouges, outil absent). Rend un tableau. À charger quand l'utilisateur dit « vérification préalable », « vérifie avant de lancer », ou avant une vague, une nuit, une fenêtre où il ne surveille pas.
---
# Vérification préalable

Version 1.2

Lecture seule, sauf les tests du contrôle 6 : ni `fetch`, ni `stash`, ni `commit`, ni verrou retiré.
Un point bloquant arrête la skill : dire à l'utilisateur quoi faire, ne pas réparer.

## 0. Lire le projet courant
- Son `CLAUDE.md`, puis `PASSATION.md` s'il existe : la commande de tests, le vérificateur et sa durée, le shell où les lancer, la branche et le remote, les outils de la passe.
- La section Environnement du `CLAUDE.md` global : outils absents connus, pièges du shell.
- Une commande que ces fichiers ne nomment pas s'inscrit « non trouvée » dans le tableau, jamais devinée.

## 1. Les contrôles
1. Dépôt distant : `git ls-remote origin` avec `GIT_TERMINAL_PROMPT=0` et `GCM_INTERACTIVE=never`. Échec ou demande d'identifiants : bloquant.
2. Écart : sans branche distante suivie (`git rev-parse @{u}` échoue), l'inscrire. Sinon `git rev-list --count @{u}..HEAD` (commits non envoyés), puis `git merge-base --is-ancestor <hash distant de ls-remote> HEAD` : code 0, rien à récupérer ; code 1, les branches ont divergé ; erreur, hash inconnu en local, le distant a avancé. Les deux derniers cas sont bloquants si la passe finit par un push.
3. Verrou : le chemin `git rev-parse --git-path index.lock` existe. Bloquant ; l'utilisateur vérifie qu'aucun git ne tourne avant de le retirer.
4. Autre session : `git status --porcelain`, avec la date de modification des fichiers. Toute entrée vient d'une autre session ou d'un travail non committé. Bloquant seulement si ces fichiers croisent ceux que la passe va écrire.
5. Dépendances : chaque manifeste suivi (`git ls-files`) dont le verrou est suivi à côté, et dont le dossier des dépendances manque dans l'arbre de travail : `package.json` avec `package-lock.json`, `pnpm-lock.yaml` ou `yarn.lock`, sans `node_modules` ; `pyproject.toml` avec `uv.lock`, sans `.venv` ; tout autre couple que le `CLAUDE.md` du projet déclare. Inscrire le dossier et le manifeste. Bloquant si la passe lance les tests ou le vérificateur ; l'installation revient à l'utilisateur, par la commande du projet.
6. Référence : relever `git status --porcelain` ; lancer les tests et le vérificateur trouvés à l'étape 0, sortie écrite dans un fichier du scratchpad ; lire la fin et le code retour, jamais `Out-Null` ni filtre qui cache l'échec ; en arrière-plan si c'est long. Relever `git status --porcelain` à nouveau : tout écart va dans le tableau. Noter chaque échec : c'est la référence à laquelle la passe se compare. Rouge n'est pas bloquant ; une commande qui ne se lance pas l'est.
7. Outils : chacun cherché dans le PATH par la commande du shell déclaré (`Get-Command`, `command -v`) ; un écart avec la liste du `CLAUDE.md` global se signale, avec la correction à y faire.
8. Git Bash, sous Windows seulement : si un hook non `.sample` existe (`git config core.hooksPath`, sinon `.git/hooks`), `bash -c "echo ok"`. « cygheap base mismatch » : bloquant, le signaler.
9. Machine : mémoire libre, par la commande « Mémoire libre » de la section Environnement du `CLAUDE.md` global ; absente, « non trouvée ». Convertir en Go. Nombre de sessions qui codent prévues : celui de la consigne de la passe ou de `PASSATION.md`, sinon « non connu » ; une session qui ne fait que lire ou écrire du texte ne compte pas. Inscrire la mémoire libre divisée par ce nombre, en Go par session. Bloquant si ce quotient est sous le seuil par session que déclare le `CLAUDE.md` ou `PASSATION.md` du projet ; sans seuil déclaré, « seuil non fixé », non bloquant. Si la passe tourne sans l'utilisateur : rappeler de vérifier la limite d'usage restante et de demander le maintien en éveil au lancement.
10. Contexte : au-delà de 50 % pour cette session, recommander de lancer la passe dans une session neuve. Non bloquant.
11. Dérive du modèle, jamais bloquant, rien n'est modifié ni dans le projet ni dans le dépôt du modèle :
    - Dépôt du modèle : le dossier de cette skill est une jonction (Windows, `(Get-Item <dossier de la skill>).Target`) ou un lien (`readlink`) vers `<dépôt>/global/skills/verification-prealable` ; le dépôt est trois niveaux au-dessus, le dossier qui contient `global/` et `modele/`. Pas de lien : contrôle sauté, « installateur du modèle non lancé ».
    - Fraîcheur : `git -C <dépôt> rev-parse HEAD` comparé au hash de `git -C <dépôt> ls-remote origin HEAD` (mêmes variables qu'au contrôle 1). Différents : la comparaison porte sur le HEAD local, l'inscrire avec son hash court ; la mise à jour (`git pull` dans le dépôt) revient à l'utilisateur.
    - Fichiers issus du modèle : ceux du projet (`git ls-files`) dont une des cinq premières lignes est `Modèle vibe-coding <version>`, en commentaire `#` ou non. Aucun : « aucun fichier issu du modèle », et s'arrêter là.
    - Pour chacun, le fichier de même chemin dans `git -C <dépôt> show HEAD:modele/<chemin>`, sans fichier de travail. Comparer les deux sans leur ligne de version (copies dans le scratchpad, `git diff --no-index --numstat`). État : identique, écart (+a −b lignes), ou absent du modèle.
    - Version du modèle : le premier titre `## X.Y` de `git -C <dépôt> show HEAD:CHANGELOG.md`, à côté de la version portée par chaque fichier.
    - Les gabarits remplis par le projet (`SPEC.md`, `CONTRAT.md`, `PASSATION.md`, les étapes du registre, les seuils de `verifier`) s'écartent par nature : écart attendu, à signaler sans le juger. Un écart sur un hook ou une règle (`.githooks/`, `CLAUDE.md`, `.gitignore`) se signale comme dérive.
    - Les fichiers de `modele/` absents du projet : leur nombre et leurs noms, sur une ligne.
12. Carte (à l'essai), jamais bloquant : le projet suit des fichiers de code (`git ls-files`) et n'a pas de `blocs.json` à la racine. L'inscrire, avec le renvoi à la skill architecte, section « Les conventions du projet » : la skill chantier l'appellera au premier chantier qui écrit du code.

## 2. Le tableau
| Contrôle | Résultat | Bloquant |
Première ligne : `| Heure du passage | AAAA-MM-JJ HH:MM | — |`, relevée au début de la skill (`Get-Date -Format 'yyyy-MM-dd HH:mm'`, ou `date '+%Y-%m-%d %H:%M'`).
Résultat = le chiffre ou le message, avec la commande qui l'a produit.
Sous le tableau, pour la dérive : une ligne par fichier issu du modèle (chemin, version portée, version du modèle, état).
Sous le tableau : la référence des tests (vert, ou la liste des échecs), puis l'action exacte à faire par l'utilisateur pour chaque point bloquant. Ne rien lancer d'autre.
