---
name: architecte
description: Proposer la structure du code avant de l'écrire : carte d'une page des blocs du projet, mesurés face à leur budget de taille et de poids, deux ou trois options chiffrées par décision et une recommandation, relues par un sous-agent neuf. À charger quand l'utilisateur dit « architecte », « carte de structure », « où mettre ce code », à l'ouverture d'un projet, au début d'un chantier qui écrit du code, quand une mesure atteint 80 % de son plafond, au deuxième cas réel d'une même logique, ou à la passation d'une vague. Ne pas charger pour un texte sans code.
---

# Architecte

Version 1.0

Les règles du projet et les décisions de son registre priment sur cette skill.
`<skill>` : le dossier de ce fichier. `<python>` : l'interpréteur Python que nomme la section Environnement.
Échec évité : un écran a atteint son plafond de poids par surprise et s'est découpé après coup, sous un contrôle
rouge (registre/0030 du dépôt vibe-coding, E-65 de son registre des échecs).

## Fiche de contexte

- **Marche bien quand** : les blocs du projet sont déclarés dans `blocs.json`, chacun avec son budget.
- **Marche mal quand** : imports dynamiques, alias de chemins ou langage autre que JS, TS, HTML et Python : les
  dépendances non résolues manquent à la carte.
- **Prérequis** : Python 3, bibliothèque standard seule ; git facultatif.
- **Coût** : la carte se calcule en une commande ; le regard neuf, un sous-agent par décision groupée.
- **Preuves** : tests du script (`evals/`). Pas encore essayée dans un projet : essai au projet A sur commande de la
  fiche 0030.

## Quand

| Moment | Ce qu'elle rend |
|---|---|
| Ouverture du projet, sujet « structure » | La carte initiale : blocs, rôle, sens des dépendances, budget de chacun, dans `blocs.json` |
| Début d'un chantier qui écrit du code, avant le premier fichier | Fichiers touchés ou créés, bloc de chaque responsabilité nouvelle, taille et poids prévus après le chantier |
| Une mesure à 80 % de son budget | Les options de découpage, avant le chantier qui la ferait dépasser |
| Deuxième cas réel d'une même logique | L'interface commune, ou la raison de l'attendre encore |
| Passation de vague | Les cinq mesures les plus proches de leur budget, les doublons, les dépendances hors du sens déclaré |

## 1. Les conventions du projet

- Relever chaque plafond avec sa source : `CLAUDE.md` du projet, constantes de sa commande de vérification, couche
  d'écrans de la skill `construire-ecran` (poids par écran), décisions du registre.
- Lire `blocs.json` à la racine. Absent : `<python> <skill>/outils/carte.py --racine <projet>` propose un bloc par
  dossier de premier niveau ; l'écrire avec un rôle, des `chemins`, un budget `lignes` ou `octets` par bloc
  (`"compression": "gzip"` pour un poids servi compressé) et `depend_de`. Format : en-tête de `outils/carte.py`.
- Un budget de bloc reprend le plafond qui s'applique à ce qu'il produit (poids d'un écran, lignes d'un module).

## 2. Mesurer

1. `<python> <skill>/outils/carte.py --racine <projet>` ; `--json` pour la passer à un autre outil.
2. Chaque fichier « hors carte » reçoit un bloc dans `blocs.json`, dans le commit qui l'a créé.
3. Une ligne « hors du sens déclaré » se corrige, ou change `depend_de` par une décision inscrite au registre.

## 3. Prévoir, pour un chantier

- Lister chaque fichier créé ou touché, avec son bloc.
- Estimer les lignes et les octets ajoutés à partir d'un fichier existant comparable, mesuré par la carte.
- Pourcentage prévu par bloc : (mesure + ajout) / budget. Une prévision au seuil ou au-delà ouvre une décision.

## 4. Décider

- Pour chaque décision, deux ou trois options, chacune chiffrée (pourcentage prévu par bloc touché, fichiers
  touchés, effet visible), et une recommandation. Options courantes : fichier à part, module à part, chargement à
  part, réduction, budget relevé.
- Séparer une responsabilité dans son fichier se fait dès le premier cas ; seule l'interface commune attend le
  deuxième cas réel, selon la règle d'abstraction du projet.
- Poser une question à l'utilisateur seulement pour ce qui se voit : une partie d'écran qui devient une page, un
  temps de chargement, une fonction retirée, un budget relevé. Le reste se tranche par la grille ci-dessus et
  s'inscrit au registre, dans la fiche du chantier.

## 5. Le regard neuf

1. Un sous-agent neuf reçoit la sortie de la carte, `blocs.json`, les plafonds avec leur source et le plan du
   chantier ; ni le raisonnement ni les conclusions de la session qui code.
2. Il rend, pour chaque décision, ses options chiffrées et sa recommandation.
3. Accord : retenir. Désaccord : les deux recommandations vont à l'utilisateur si le choix se voit, sinon la grille
   tranche et la fiche garde les deux.

## 6. Rendre

Une page, dans la fiche du chantier ou la note de passation : la sortie de la carte, puis chaque décision (options,
recommandation, avis du regard neuf), puis les questions. `blocs.json` change dans le même commit que le code qui
le rend nécessaire.
