---
name: ouverture-projet
description: Ouvrir un projet selon le modèle vibe-coding : type de projet, copie du modèle dans un dossier vide ou adoption sans doublon dans un projet déjà cadré, carte des sujets SUJETS.md avec déclencheurs et butoirs. À charger quand l'utilisateur dit « ouverture de projet », « jour 0 », « /ouverture-projet », ou avant le premier fichier de code d'un dossier sans ./verifier.
---
# Ouverture de projet

Version 1.0

Les règles du projet priment sur cette skill. Un questionnaire à la fois, avec une option recommandée et sa raison.

## 0. Le modèle et le type de projet
1. Dépôt du modèle : le dossier de cette skill est une jonction (Windows, `(Get-Item <dossier de la skill>).Target`) ou un lien (`readlink`) vers `<dépôt>/global/skills/ouverture-projet` ; le dépôt est trois niveaux au-dessus, le dossier qui contient `global/` et `modele/`. Pas de lien : demander le chemin du dépôt. Lire les fichiers par `git -C <dépôt> ls-files modele` et `git -C <dépôt> show HEAD:modele/<chemin>`.
2. Demander le type de projet :
   - outil personnel : seul l'auteur s'en sert ;
   - outil utilisé par d'autres : d'autres personnes s'en servent, sans identité visuelle à construire ;
   - app avec identité visuelle : marque, ton et émotion à construire.
3. Le type décide :

| type | sujets proposés « sans objet » | skill cadrage-design |
|---|---|---|
| outil personnel | moments de vie et moments clés, UI et émotion, adoption, diffusion, juridique, hébergement, coûts | non proposée |
| outil utilisé par d'autres | aucun | proposée, version courte |
| app avec identité visuelle | aucun | proposée, toutes les étapes |

Montrer la liste des sujets « sans objet » : l'utilisateur la corrige avant l'écriture.

## 1. L'état du dossier
`git status`, la liste des fichiers, et la présence de `./verifier`.
- Dossier vide : étape 2.
- Dossier non vide (des .md, du code) : étape 3.

## 2. Dossier vide : le jour 0
Le jour 0 du README du dépôt du modèle, étapes 1 et 2 :
1. Vérifier l'environnement : git, connexion au dépôt distant, langage, shell. Dire ce qui manque.
2. `git init` si besoin, puis copier chaque fichier de `git -C <dépôt> ls-files modele`, à son chemin relatif.
3. `git config core.hooksPath .githooks`, puis `git add --chmod=+x .githooks/pre-commit .githooks/pre-merge-commit .githooks/pre-push verifier`. Un `core.hooksPath` déjà réglé ailleurs se signale et ne se change pas.
4. Étape 4.

## 3. Projet déjà cadré : adopter sans dupliquer
1. Lire chaque .md existant. Noter, pour chaque sujet de la carte, le fichier et la section qui le traitent déjà.
2. Préparer, pour chaque fichier du modèle, une action :
   - absent du projet : créé ;
   - `CLAUDE.md` existant : fusionné, jamais écrasé. Ses règles restent en tête, telles quelles ; les règles du modèle qui y manquent s'ajoutent après ; une règle du modèle qui contredit une règle existante ne s'ajoute pas et se signale ;
   - `SPEC.md` absent et besoin déjà décrit ailleurs : créé, chaque section renvoie au fichier et à la section existants (`Voir NOTES.md, « Le besoin »`), sans recopier ;
   - `SPEC.md`, `CONTRAT.md`, `PASSATION.md`, `registre/` existants : gardés tels quels ;
   - `.gitignore`, `.gitattributes` existants : les lignes du modèle qui y manquent s'ajoutent à la fin ;
   - hooks et `verifier` : comme à l'étape 2, sans remplacer un fichier existant.
3. Montrer la liste en trois groupes, « créé », « modifié », « relié » (un fichier qui renvoie à un autre), avec une ligne par fichier. Attendre l'accord de l'utilisateur. Rien ne s'écrit avant.
4. Écrire ce qui est accordé, puis étape 4.

## 4. SUJETS.md
1. Copier `modele/SUJETS.md`. Date du jour sur la ligne « ouverture ». Ajouter les événements déjà atteints, datés par `git log` ou par l'utilisateur, jamais supposés.
2. État de chaque sujet :
   - `sans objet` : ceux accordés à l'étape 0 ;
   - `tranché` : un sujet déjà traité (étape 3.1). Colonne « où » : le fichier et sa section, sans recopier la réponse ;
   - `ouvert` : tous les autres.
3. Type autre que personnel : colonne « où » des sujets parcours, moments de vie et moments clés, UI et émotion : `skill cadrage-design`.
4. Déclencheur et butoir restent des événements de la liste du fichier. Jamais « plus tard », « avec l'UI » ni une date seule.
5. Une réponse donnée pendant l'ouverture va dans la section « Tranché » d'une fiche du registre, au format de `registre/0000-convention.md` ; le sujet passe à `tranché`, la colonne « où » nomme la fiche.
6. Un choix technique (langage, interface, stockage, hébergement) : fiche de nature `arbitrage`, avec la ligne `Réversibilité : facile | coûteuse` et ce qui la rend facile (format exportable, tests de comportement, logique isolée). Un choix coûteux à défaire attend l'accord explicite de l'utilisateur, même déjà écrit dans un fichier existant.

## 5. CLAUDE.md du projet
Ajouter à la section « Avant d'agir », si elles manquent :
- `En début de session, lis la ligne « Prochain sujet dû » de PASSATION.md.`
- `Avant tout écran, lis CHARTE_DESIGN.md s'il existe.`

## 6. Fin
1. Commit des seuls fichiers de l'ouverture, selon les règles Git du projet.
2. Rendre la liste de ce qui a été créé, modifié et relié, et le contenu de SUJETS.md.
3. Proposer, en fin de réponse, le premier sujet dû : `ouvert`, déclencheur atteint, butoir le plus proche. Un seul.
