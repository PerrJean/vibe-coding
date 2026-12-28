---
name: architecte
description: Proposer la structure du code avant de l'écrire, et auditer celle qui existe : carte d'une page des blocs du projet, mesurés face à leur budget de taille et de poids servi, deux ou trois options chiffrées par décision et une recommandation ; audit sur une grille de sept critères, une idée par fichier, et arbitrage des refactos en attente. À charger quand l'utilisateur dit « architecte », « carte de structure », « où mettre ce code », « audit d'architecture », à l'ouverture d'un projet, quand la skill chantier ou construire-ecran l'appelle dans ses cas, au deuxième cas réel d'une même logique, quand un bloc atteint son alerte, ou à la passation d'une vague. Ne pas charger pour un texte sans code.
---

# Architecte

Version 1.4

Les règles du projet et les décisions de son registre priment sur cette skill.
`<skill>` : le dossier de ce fichier. `<python>` : l'interpréteur Python que nomme la section Environnement.

## Fiche de contexte

- **Marche bien quand** : les blocs du projet sont déclarés dans `blocs.json`, chacun avec son budget, et chaque
  écran avec son `entree`.
- **Marche mal quand** : imports calculés, alias de bundler ou de `tsconfig`, paquets Python sous `src/`, `@import`
  et `url()` de CSS, expressions régulières littérales en JS, langage autre que JS, TS, HTML et Python : ces
  dépendances manquent à la carte. `import()` compte comme servi d'emblée, ce qui majore le poids servi. Hors
  dépôt git, le disque ne suit pas `.gitignore`. Les fichiers ajoutés par un script d'enregistrement (manifeste,
  icônes, service worker) ne sont jamais comptés. Plusieurs dossiers servis : un seul se déclare. Un regard neuf par
  décision en audit double son coût (E-88).
- **Conflits connus** : un contrôle que le projet a déjà mesure deux fois ; le sien fait foi. Poids d'un écran : la
  carte donne moins que lui, des fichiers qu'ajoute un script d'enregistrement, et plus, des `import()`, s'il les
  exclut.
- **Prérequis** : Python 3, bibliothèque standard seule ; git facultatif, requis pour `--depuis`.
- **Coût** : la carte se calcule en une commande ; sa mémoire croît avec le nombre de lignes du projet. En chantier,
  un sous-agent neuf par décision groupée ; en audit, au plus un.
- **Preuves** : tests du script (`evals/`). Essai au projet A (registre/0050 du dépôt vibe-coding) : la 1.0 donnait
  un écran à 66 % de son budget, 33 379 octets concaténés, quand le contrôle du projet en servait 44 246, 94,3 %
  (E-87) ; un audit avec la skill a coûté 362 milliers de tokens contre 166 sans, et manqué cinq écarts (E-88).
  La 1.1 y donnait 402 à 416 octets par écran, la page seule, ses liens « / » lus depuis la racine du dépôt (E-93).
  La 1.2, `racine_servie` déclarée : 44 312 à 77 161 octets, contre 56 837 à 79 828 au contrôle du projet ; l'écart
  s'explique fichier par fichier (registre/0060) : 12 535 octets de manifeste, d'icônes et de service worker, et
  9 744 d'`import()` en plus sur un écran.

## Quand

| Moment | Ce qu'elle rend |
|---|---|
| Ouverture du projet, sujet « structure » | La carte initiale : blocs, rôle, sens des dépendances, budget et entrée de chacun, dans `blocs.json` |
| Chantier ou écran, dans les cas de la skill `chantier` (étape 1, point « Architecte ») | « Prévoir » : fichiers touchés ou créés, bloc de chaque responsabilité nouvelle, taille et poids prévus |
| Deuxième cas réel d'une même logique | L'interface commune, ou la raison de l'attendre encore |
| Audit, à la demande | « Auditer » : la grille, une idée par fichier |
| Bloc à l'alerte ou plafond dépassé, dans un chantier ou un écran (à l'essai) | « Prévoir » et « Décider », ou « Arbitrer » seul, selon la skill `chantier` (étape 1 ; « Dépassement d'un plafond ») |
| Passation de vague | « Auditer », puis « Arbitrer » les refactos en attente |

## 1. Les conventions du projet

- Relever chaque plafond avec sa source : `CLAUDE.md` du projet et ses fichiers de règles, constantes de sa commande de vérification, couche
  d'écrans de la skill `construire-ecran` (poids par écran), décisions du registre.
- Relever chaque contrôle que le projet a déjà : poids (son script, size-limit), sens des dépendances
  (dependency-cruiser), doublons (jscpd), taille des fonctions (sa vérification, ESLint, lizard).
- Lire `blocs.json` à la racine. Absent : `<python> <skill>/outils/carte.py --racine <projet>` propose un bloc par
  dossier de premier niveau ; l'écrire avec un rôle, des `chemins`, un budget `lignes` ou `octets` par bloc
  (`"compression": "gzip"` pour un poids servi compressé), `depend_de`, et pour un bloc d'écran son `entree`, le
  fichier que le navigateur charge en premier. Plafonds par extension ou par bloc, doublons écartés d'un bloc :
  en-tête de `outils/carte.py`.
- Écrans servis depuis un sous-dossier : déclarer en tête de `blocs.json` `"racine_servie": "<dossier>"`, le dossier
  que le serveur sert en « / ». Sans lui, un lien « / » se lit depuis la racine du dépôt.
- Un budget de bloc reprend le plafond qui s'applique à ce qu'il produit (poids d'un écran, lignes d'un module).

## 2. Mesurer

1. `<python> <skill>/outils/carte.py --racine <projet>` ; `--json` pour la passer à un autre outil ; `--depuis
   <AAAA-MM-JJ>` pour les commits par bloc et les hotspots (commits × lignes actuelles) ; `--paires N` et
   `--doublons-blocs <a,b>` pour régler les doublons.
2. Lancer chaque contrôle du projet relevé en 1 et citer sa sortie : son chiffre fait foi. Un écart avec la carte
   s'écrit, les deux chiffres et leurs commandes.
3. La taille des fonctions vient du seul contrôle du projet ; sans contrôle, écrire « non mesurée ».
4. Chaque fichier « hors carte » reçoit un bloc dans `blocs.json`, dans le commit qui le crée. Dans un dépôt git, la
   carte ne voit que les fichiers ajoutés à l'index.
5. Une ligne « hors du sens déclaré » se corrige, ou change `depend_de` par une décision inscrite au registre.
6. N'installer aucun outil.

## 3. Prévoir, pour un chantier

- Lister chaque fichier créé ou touché, avec son bloc.
- Estimer les lignes et les octets ajoutés à partir d'un fichier existant comparable, mesuré par la carte.
- Pourcentage prévu par bloc : (mesure + ajout) / plafond, pour chaque plafond relevé en 1, avec la mesure de son
  contrôle ; le plus haut compte. Une prévision au seuil ou au-delà, l'ajout étant positif, ouvre une décision, sauf si
  un avis déjà rendu la couvre (skill `chantier`, étape 1).
- Un bloc que l'ajout, positif, mène au seuil ou au-delà (à l'essai) : passer par « Arbitrer » les refactos en attente
  qui touchent ses fichiers ; celles qui sortent « maintenant » entrent parmi les options chiffrées.

## 4. Décider

- Pour chaque décision, deux ou trois options, chacune chiffrée (pourcentage prévu par bloc touché, fichiers
  touchés, effet visible), et une recommandation. Options courantes : fichier à part, module à part, chargement à
  part, réduction, budget relevé.
- Un bloc à l'alerte reçoit au moins une option qui ne relève aucun plafond (à l'essai) : chargement à la demande, mise
  en commun, découpe, fonction réduite. Raccourcir des commentaires ou des noms n'en est pas une.
- Une option qui met du code en commun dans des écrans donne, pour chaque bloc importateur, le poids servi avant et
  après et son pourcentage du budget. Un écran sans `entree` la reçoit dans `blocs.json` avant le chiffrage.
- Une option qui crée une interface commune suit la règle d'abstraction du projet.
- Poser une question à l'utilisateur pour ce qui se voit : une partie d'écran qui devient une page, un temps de
  chargement, une fonction retirée, un budget relevé ; pendant un dépassement, écran hors chantier compris, pour les seuls
  cas de la skill `chantier` (« Dépassement d'un plafond »). Le reste, la recommandation chiffrée le tranche et
  s'inscrit au registre, dans la fiche du chantier.

## 5. Le regard neuf, pour un chantier

1. Un sous-agent neuf reçoit la sortie de la carte, `blocs.json`, les plafonds avec leur source et le plan du
   chantier ; ni le raisonnement ni les conclusions de la session qui code.
2. Il rend, pour chaque décision, ses options chiffrées et sa recommandation.
3. Accord : retenir. Désaccord : les deux recommandations vont à l'utilisateur, sauf pendant un dépassement, écran hors
   chantier compris (skill `chantier`, « Dépassement d'un plafond »).

## 6. Auditer

1. Lancer la carte avec `--depuis` à 90 jours, et chaque contrôle du projet (section 2).
2. Parcourir la grille, dans cet ordre :
   1. budgets, et part de chaque fichier dans le poids servi de chaque écran ;
   2. sens des dépendances ;
   3. doublons de code et de valeurs (constante, libellé, seuil recopiés) ;
   4. dépendances implicites : horloge, hasard, réseau, état global ;
   5. code présent pour les seuls tests (option, branche, export) ;
   6. taille des fonctions ;
   7. hotspots : commits × lignes actuelles, sur 90 jours.
3. Rendre une idée par ligne et par fichier ou motif :

   | Idée | Touche | Critère | Mesure (commande) | Force | Coût (lignes) | Arbitrage |
   |---|---|---|---|---|---|---|

   Force : forte, à creuser ou spéculative ; une idée qu'aucune commande ne mesure est spéculative. Coût : lignes
   touchées, comptées par commande. Arbitrage : section 7.
4. Ne jouer ni « Prévoir » ni un regard neuf par décision. Au plus un sous-agent neuf, pour les seules lignes
   « maintenant », avec la sortie de la carte et leurs commandes ; désaccord : à l'utilisateur. Sans sous-agent :
   l'écrire et le dire.

## 7. Arbitrer, à la passation de vague ou à l'alerte d'un bloc

Chaque ligne de refacto en attente (backlog du projet, sinon lignes « remplacer » du registre) reçoit la première
issue qui tient :

- **maintenant** : le prochain chantier prévu touche son fichier et sa prévision atteint le seuil d'un budget ou du
  plafond ; ou des copies divergent (diff des corps non vide, collé) ; ou le fichier est dans les hotspots sur 90
  jours et au seuil ou au-delà ;
- **jamais** : force spéculative ; ou zéro commit sur 90 jours sur tous ses fichiers ; ou ligne « au passage »
  ouverte depuis plus de 90 jours ;
- **au passage** : sinon ; le prochain chantier qui touche son fichier la prend.

Chaque issue cite son coût et son intérêt, chacun avec sa commande. « jamais » écrit sa raison ; un audit où
« maintenant » tient le rouvre. La notation et le butoir restent à la skill backlog du projet.

## 8. Rendre

Une page, dans la fiche du chantier ou la note de passation : la sortie de la carte et des contrôles du projet, puis
chaque décision (options, recommandation, avis du regard neuf) ou le tableau de l'audit, puis les questions.
