---
name: ouverture-projet
description: Ouvrir un projet selon le modèle vibe-coding : type de projet, copie du modèle dans un dossier vide ou adoption sans doublon dans un projet déjà cadré, carte des sujets SUJETS.md avec déclencheurs et butoirs. À charger quand l'utilisateur dit « ouverture de projet », « jour 0 », « /ouverture-projet », ou avant le premier fichier de code d'un dossier sans ./verifier.
---
# Ouverture de projet

Version 2.5

Les règles du projet priment sur cette skill. Un questionnaire à la fois, avec une option recommandée et sa raison ; une question ouverte (chemin, nom, besoin) n'en a pas.

## 0. Le modèle, le nom et le type
1. Dépôt du modèle : le dossier de cette skill est une jonction (Windows, `(Get-Item <dossier de la skill>).Target`) ou un lien (`readlink`) vers `<dépôt>/global/skills/ouverture-projet` ; le dépôt est trois niveaux au-dessus, le dossier qui contient `global/` et `modele/`. Pas de lien : demander le chemin du dépôt. Lire les fichiers par `git -C <dépôt> ls-files modele` et `git -C <dépôt> show HEAD:modele/<chemin>`.
2. Nom du projet : celui d'un fichier existant (titre du CLAUDE.md, du README), sinon le demander. Il remplace `<projet>` dans les fichiers copiés.
3. Type de projet :
   - outil personnel : seul l'auteur s'en sert ;
   - outil utilisé par d'autres : d'autres personnes s'en servent, sans identité visuelle à construire ;
   - app avec identité visuelle : marque, ton et émotion à construire.
4. Le type décide :

| type | sujets proposés « sans objet » | skill cadrage-design |
|---|---|---|
| outil personnel | moments de vie et moments clés, UI et émotion, identité visuelle, adoption, diffusion, juridique, hébergement, coûts | non proposée |
| outil utilisé par d'autres | identité visuelle | proposée, version courte |
| app avec identité visuelle | aucun | proposée, toutes les étapes |

Montrer la liste des sujets « sans objet » : l'utilisateur la corrige avant l'écriture. Le type et cette liste s'écrivent dans SUJETS.md (étape 4), sans fiche du registre.

## 1. L'état du dossier
`git status`, la liste des fichiers, et la présence de `./verifier`.
- Dossier vide : étape 2.
- Dossier non vide (des .md, du code) : étape 3.

## 2. Dossier vide : le jour 0
Le jour 0 du README du dépôt du modèle, étapes 1 et 2 :
1. Vérifier l'environnement : git, bash et python (les hooks du modèle les appellent), un lanceur de tests que `./verifier` appelle (pytest par python, ou node), connexion au dépôt distant s'il est connu. Dire ce qui manque, ne rien installer.
2. `git init` si besoin, puis copier chaque fichier de `git -C <dépôt> ls-files modele`, à son chemin relatif.
3. Liste des termes interdits : `LISTE_INTERDITS`, en tête de `./verifier`, désigne une liste hors du dépôt. Absente, le premier commit est refusé. Demander : la créer (un terme par ligne : employeur, clients, projets internes), ou vider la variable pour désactiver le contrôle. Désactivé : l'écrire dans la section « Réglages touchés » de PASSATION.md.
4. `git config core.hooksPath .githooks`. Un `core.hooksPath` déjà réglé ailleurs se signale et ne se change pas.
5. Test du squelette, si `tests/` n'a aucun test : un test trivial qui passe, dans un format que `lister_tests` et `lancer_tests` de `./verifier` listent et lancent : `tests/test_squelette.py` (pytest) ou `tests/squelette.test.mjs` (node), selon le lanceur présent. Un autre langage choisi : adapter ces deux fonctions dans la copie du projet. Son en-tête dit que le premier vrai test le remplace. Ce test ne date pas l'événement « premier fichier de code » et ne tranche pas le sujet « langage ». Aucun lanceur : le dire, ne rien installer, et l'écrire dans « À savoir » de PASSATION.md.
6. Étape 4.

## 3. Projet déjà cadré : adopter sans dupliquer
1. Lire chaque .md existant. Noter, pour chaque sujet de la carte, le fichier et la section qui le traitent déjà, en tout ou en partie.
2. Préparer, pour chaque fichier du modèle, une action :
   - absent du projet : créé ;
   - `CLAUDE.md` existant : fusionné, jamais écrasé. Ses règles restent en tête, telles quelles ; les règles du modèle qui y manquent s'ajoutent après ; une règle du modèle qui contredit une règle existante ne s'ajoute pas et se signale ;
   - `.claude/rules/` : un fichier de règles absent est créé, sans les règles que le `CLAUDE.md` du projet porte déjà ; existant, il est gardé, les règles du modèle qui y manquent s'ajoutent après ; une contradiction se signale et ne s'ajoute pas ;
   - `SPEC.md` absent et besoin déjà décrit ailleurs : créé, chaque section renvoie au fichier et à la section existants (`Voir NOTES.md, « Le besoin »`), sans recopier ;
   - `SPEC.md`, `CONTRAT.md`, `PASSATION.md`, `registre/` existants : gardés tels quels ;
   - `JOURNAL_METHODE.md` existant : gardé ; le paragraphe du gabarit sur le bloc de vague s'ajoute sous son titre s'il manque ;
   - `SUJETS.md` existant : gardé avec ses états ; chaque sujet de la carte du modèle qui y manque, comparé sans sa parenthèse, s'ajoute à sa place dans la carte, `ouvert` ; chaque événement reconnu qui manque s'ajoute à sa place dans la liste ;
   - `.gitignore`, `.gitattributes` existants : les lignes du modèle qui y manquent s'ajoutent à la fin ;
   - environnement, hooks, `verifier`, liste des termes interdits, test du squelette : comme à l'étape 2, sans remplacer un fichier existant.
3. Un choix technique déjà écrit (langage, interface, stockage, hébergement) : une fiche d'arbitrage (étape 4.6), avec sa réversibilité.
4. Montrer la liste de tout ce qui sera écrit, fiches et lignes de CLAUDE.md comprises, une ligne par fichier, en trois groupes : « créé » (fichier nouveau), « modifié » (fichier existant changé), « relié » (fichier nouveau qui renvoie à des fichiers existants). Y nommer chaque choix technique coûteux à défaire : l'accord sur la liste le couvre seulement s'il y est nommé. Attendre l'accord. Rien ne s'écrit avant.
5. Écrire ce qui est accordé, puis étape 4.

## 4. SUJETS.md et registre
1. Copier `modele/SUJETS.md`, avec chaque sujet de sa carte (existant : étape 3.2). Remplir la ligne « Type de projet ». Date du jour sur la ligne « ouverture ». Ajouter les événements déjà atteints, datés par `git log` ou par l'utilisateur, jamais supposés.
2. État de chaque sujet :
   - `sans objet` : ceux accordés à l'étape 0 ;
   - `tranché` : un sujet entièrement traité ailleurs. Colonne « où » : le fichier et sa section, sans recopier la réponse ;
   - `ouvert` : tous les autres. Un sujet traité en partie reste `ouvert`, colonne « où » : le fichier qui en traite une partie ;
   - « structure du code et contrats » : jamais `sans objet`. `tranché` seulement si la structure est écrite, si CONTRAT.md décrit le code à venir et si l'utilisateur a essayé le contrat d'entrée sur une vraie source, date et source notées. Un CONTRAT.md de premier jet ou marqué « à revoir » le laisse `ouvert`, colonne « où » : CONTRAT.md ;
   - « besoin » (à l'essai) : `ouvert` tant que l'utilisateur n'a pas choisi le premier incrément qui rend l'outil utilisable, même besoin déjà écrit ailleurs ;
   - « dépôt distant et CI » (à l'essai) : `tranché` à la première CI verte, colonne « où » : le workflow de CI ; verte à l'étape 6, passer alors le sujet à `tranché` et recalculer la ligne de l'étape 5.2, puis committer les deux fichiers. Sinon `ouvert`, même création remise à plus tard. `sans objet` seulement si l'utilisateur dit que le projet n'aura pas de dépôt distant.
3. Type autre que personnel : colonne « où » des sujets parcours, moments de vie et moments clés, UI et émotion : `skill cadrage-design`. App avec identité visuelle : de même pour le sujet identité visuelle. Tout type : sujet « tests », `skill chercher-l-existant` (lanceur et outils de contrôle existants avant tout contrôle écrit pour le projet) ; sujet « structure du code et contrats », `skill architecte` si elle est reliée parmi les skills de l'agent, à côté du fichier qui en traite déjà une partie. Quand l'un d'eux est dû, la proposition est la skill nommée.
4. Déclencheur et butoir restent des événements de la liste du fichier. Jamais « plus tard », « avec l'UI » ni une date seule.
5. Une réponse donnée pendant l'ouverture va dans la section « Tranché » d'une fiche du registre, au format de `registre/0000-convention.md` : étape `cadrage`, déclarée dans `0000-convention.md` à la place des lignes `<etape-…>` du gabarit (« ouverture du projet et choix tranchés avant le premier fichier de code ») ; statut `clos <date>` ; coûts vides. Le sujet passe à `tranché`, la colonne « où » nomme la fiche.
6. Un choix technique : fiche de nature `arbitrage`, avec la ligne `Réversibilité : facile | coûteuse` et ce qui la rend facile (format exportable, tests de comportement, logique isolée). La colonne « où » nomme la fiche, qui renvoie au fichier existant. Un choix coûteux à défaire attend l'accord explicite de l'utilisateur, même déjà écrit ailleurs.

## 5. CLAUDE.md et PASSATION.md
1. Ajouter à la section « Avant d'agir » du CLAUDE.md, si elles manquent :
   - `En début de session, lis la ligne « Prochain sujet dû » de PASSATION.md.`
   - `Avant tout écran, lis CHARTE_DESIGN.md s'il existe.`
2. En tête de PASSATION.md, après le titre et la ligne « Modèle vibe-coding », la ligne `Prochain sujet dû : <sujet>, butoir <événement>`. Le projet a un script qui la calcule (au modèle : `outils/prochain_sujet.py`) : le lancer et recopier sa ligne telle quelle. Sinon, le sujet dû : état `ouvert`, ou `reporté jusqu'à` un événement atteint, dont le déclencheur est atteint ; entre plusieurs, celui dont le butoir vient le premier dans la liste des événements reconnus, puis le premier de la carte.

## 6. Fin
1. Deux commits. D'abord les scripts seuls : vérifier que l'index est vide, `git add --chmod=+x .githooks/pre-commit .githooks/pre-merge-commit .githooks/pre-push verifier`, `git commit` sans chemin, puis `git ls-files -s` doit afficher 100755 pour chacun. Ensuite les autres fichiers de l'ouverture : `git add` de chacun, nommé, puis `git commit` sans chemin. Un hook qui refuse se corrige ou se signale, jamais `--no-verify`.
2. La CI : dépôt distant connu, proposer l'envoi ; accordé, pousser, puis lire la CI de cet envoi (`gh run list --limit 1`, puis `gh run watch <numéro> --exit-status`, ou sa page). Verte et son journal montre au moins « 1 fichier(s) de test » : le squelette marche de bout en bout. Rouge, ou aucun test lancé : elle se répare avant tout autre fichier. Pas de dépôt distant : le dire, sa création se demande ; sinon, l'écrire dans « À savoir » de PASSATION.md : la CI n'a pas encore joué. Dépôt distant privé (avec gh : `gh repo view --json visibility`), à l'essai : ses CI consomment un quota mensuel de minutes, commun à tous les dépôts privés du compte. Demander ce quota et quels autres dépôts privés le partagent, sans lire la facturation ; l'écrire dans une fiche de cadrage, au format de l'étape 4.5, et nommer la fiche au sujet « coûts » de `SUJETS.md`.
3. Proposer d'inscrire le projet dans la liste des projets lus par le dépôt du modèle : locale et ignorée par git. Accord donné : `<python> <dépôt>/outils/inscrire_projet.py <dossier principal du projet> --depuis HEAD`, qui crée la liste si elle manque et choisit la lettre ; `--fichier <sorte>=<chemin>` pour un journal, un registre, une passation ou des idées rangés ailleurs qu'au modèle. La liste ne s'écrit jamais à la main ; montrer la sortie. Rien ne s'y écrit sans accord, rien d'autre ne s'écrit dans le dépôt du modèle.
4. Rendre la liste de ce qui a été créé, modifié et relié, et le contenu de SUJETS.md.
5. Proposer, en fin de réponse, le sujet dû de l'étape 5.2. Un seul.
