---
name: cadrage-design
description: Cadrer le design d'une application avant le premier écran : mission, personas, parcours, moments clés (pics et creux), mots, principes classés par priorité, mesures vérifiées par un script, grille de décision. Dosé selon le type de projet. À charger quand l'utilisateur dit « cadrage design », « /cadrage-design », ou quand SUJETS.md rend dû le sujet parcours, moments ou UI et émotion.
---
# Cadrage design

Version 1.2

Les règles du projet priment sur cette skill.

## 0. Avant de commencer
1. Lire `SUJETS.md` (type de projet, événements atteints), `SPEC.md`, les sections « Tranché » du registre, et `CHARTE_DESIGN.md` s'il existe : reprendre à la première étape incomplète.
2. Ni `SUJETS.md` ni `SPEC.md` : proposer d'abord la skill ouverture-projet. Refusée : demander le besoin, en une question ouverte, puis le type de projet.
3. Pas de `CHARTE_DESIGN.md` : le créer depuis `charte.md`, dans le dossier de cette skill. Nom du projet : celui de SUJETS.md, du CLAUDE.md ou du README, sinon le demander.
4. Dosage selon le type de projet. Type absent de SUJETS.md : le demander.

| type | étapes |
|---|---|
| outil personnel | non proposée ; sur demande, comme un outil utilisé par d'autres |
| outil utilisé par d'autres | 1 mission, 2 un seul persona, 4 moments, 6 trois principes |
| app avec identité visuelle | toutes, de 1 à 10 |

Une étape hors dosage s'écrit « sans objet » dans sa section de la charte, dès la création. Deux exceptions, quel que soit le dosage : la section 8, « Mesures », se remplit au premier écran codé (voir « Mesures ») ; la liste des hypothèses, à la fin de la section 10, reçoit tout choix qui repose sur une supposition sur l'utilisateur.

## Règles de forme
- Un questionnaire à la fois, à choix, avec une option recommandée et sa raison. Attendre la réponse.
- À la fin de chaque étape, écrire les réponses dans `CHARTE_DESIGN.md`, puis committer si le dossier est un dépôt git.
- Chaque choix tombe dans un tiroir : convention (ce que font les applications du même genre), tranché par la charte (citer sa source : P2, M3), ou goût. Seul le deuxième se justifie. L'effort délibéré va aux moments de l'étape 4 ; ailleurs, suivre la convention.
- Conséquences en termes concrets (objets, montants, durées, écrans), sans jugement.
- Une intuition de l'utilisateur se confronte à des faits, jamais à un goût.

## Les étapes
1. **Mission.** Une phrase : ce que l'application change pour ses utilisateurs, et l'émotion à renverser. Proposer deux ou trois formulations.
2. **Personas.** Deux ou trois au plus : ce qu'ils veulent, ce qu'ils craignent, ce que l'application doit leur donner.
3. **Contextes et parcours.** Pour chaque contexte d'usage : le point d'entrée (ce qui fait ouvrir l'application), l'état d'esprit, le besoin, l'écran concerné, et « c'est réussi quand ».
4. **Moments.** Distincts des parcours : les pics et les creux. Au moins la première ouverture, le premier échec, le retour après une absence et la fin (tâche finie, abonnement arrêté, données exportées), puis les moments propres au métier. Pour chacun, numéroté M1, M2… : pic ou creux, l'émotion visée, ce que l'application fait. Puis les victoires à célébrer et la règle d'écriture des conséquences, avec un exemple oui et un exemple non.
5. **Mots.** Trois ou quatre mots que l'application doit inspirer, et ceux qu'elle doit éviter (cartes de réaction, Benedek et Miner, 2002).
6. **Principes.** Les dériver des étapes faites. Fusionner ceux qui ont la même source. Puis les classer par priorité, P1 le plus fort : en conflit, le rang tranche. Pour chacun : sa source (mission, persona, M3, mot) et comment le vérifier. Le questionnaire montre la liste fusionnée et classée ; l'utilisateur la corrige. Six à huit pour une app avec identité visuelle, trois pour un outil utilisé par d'autres.
7. **Références réelles.** De vraies captures de produits du même genre : pour une app mobile, les fiches App Store (`itunes.apple.com/lookup` ou `/search`) ou Google Play ; pour un site, les pages des sites du même genre. Avec un clic pour agrandir. Retenir celles qui montrent un écran réel ; dire quand il est posé dans un cadre marketing. Jamais une imitation à la place d'une capture.
8. **Choix mesurés.** Couleurs en OKLCH, déclarées dans un fichier de jetons. Contraste WCAG 2.2 (4,5 pour 1 pour le texte) et APCA (Lc 75 pour le texte, 60 pour les titres), seuils encore tenus en simulation des daltonismes (Machado, 2009), formes courbes pour ce qui doit attirer et anguleuses pour ce qui doit alerter (Bar et Neta, 2006), cibles tactiles de 48 px au moins.
9. **Maquettes** au format de l'appareil visé, avec de vraies polices et de vrais pictogrammes. Les options côte à côte quand il y a un choix.
10. **Grille de décision.** N'y consigner que les choix tranchés par la charte : le choix, sa source (P, M, persona), ses conséquences. Puis les hypothèses à tester avec un vrai utilisateur, chacune avec ce qui la confirmerait.

## Mesures
Quel que soit le dosage, contrastes, cibles et couleurs hors jetons se vérifient par un script du projet, jamais par un calcul recopié dans la réponse. Avant le premier écran codé, rien à mesurer : la section 8 de la charte l'écrit. Au premier écran codé, sans script : l'écrire comme un test du projet, qui lit le fichier de jetons (créé alors s'il manque) et que lance la commande de vérification du projet (`./verifier` du modèle, sinon la commande de tests de son langage). Coller sa sortie. Le nom de la commande va dans la section 8. Au premier écran codé, proposer aussi la skill construire-ecran : elle crée la couche de projet `ecrans.json` et tient le budget d'écran au plancher.

## Fin
1. `SUJETS.md`, s'il existe : les sujets traités (parcours, moments de vie et moments clés, UI et émotion) passent à `tranché`, colonne « où » : `CHARTE_DESIGN.md`, et la fiche du registre qui date la validation si le projet a un registre. L'accessibilité reste `ouvert` : l'étape 8 n'en couvre que les contrastes, les daltonismes et les cibles. Étape 3 faite : ajouter `parcours écrit : <date>` aux événements atteints.
2. CLAUDE.md du projet : y ajouter la ligne `Avant tout écran, lis CHARTE_DESIGN.md s'il existe.` si elle manque ; fichier absent, le créer avec cette ligne.
3. Rendre les étapes faites, celles « sans objet », et les hypothèses à tester.
