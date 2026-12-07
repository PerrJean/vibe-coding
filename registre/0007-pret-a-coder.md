# 0007 — Garde-fou « prêt à coder » : structure et contrats avant le premier code

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `modele` | `en cours` | 40 | | `claude-opus-5-5` |

## Constat

2026-12-01, sur un projet ouvert avec le modèle : l'agent allait écrire le premier fichier de code
alors que la structure de l'app n'était écrite nulle part et que CONTRAT.md décrivait encore un
premier jet. C'est l'utilisateur qui l'a arrêté. Il y avait deux causes :

- la carte des sujets n'avait aucune ligne pour la structure et les contrats ;
- un document marqué « à revoir quand les choix techniques seront tranchés » n'a pas été rouvert
  quand ces choix ont été tranchés.

## Demande

1. `modele/SUJETS.md` : le sujet « structure du code et contrats » (blocs de l'app, chemin d'une
   donnée, échanges entre écrans et serveur, contrat d'entrée essayé sur une vraie source), de
   « SPEC validée » au « premier fichier de code ».
2. `modele/CLAUDE.md`, « Avant d'agir » : avant le premier fichier de code, l'agent vérifie de
   lui-même la structure écrite, un CONTRAT.md qui décrit le code à venir et un contrat d'entrée
   essayé par l'utilisateur sur une vraie source ; il propose ce qui manque sans attendre qu'on le
   lui rappelle.
3. `modele/CLAUDE.md` : quand un choix se tranche, l'agent rouvre dans le même commit tout document
   qui disait « à revoir quand … ».
4. Skill ouverture-projet : le nouveau sujet figure dans la carte copiée.

## Fait

- `modele/SUJETS.md` : le sujet, placé après « langage » dans la carte.
- `modele/CLAUDE.md` : la vérification des trois points dans « Avant d'agir ». Dans « Cadrage » :
  chercher « à revoir » dans les .md à chaque choix tranché, et mettre à jour ces documents dans le
  même commit.
- Skill ouverture-projet, version 1.1 : un `SUJETS.md` existant reçoit les sujets du modèle qui
  lui manquent. « structure du code et contrats » n'est jamais `sans objet`. Il n'est `tranché`
  qu'avec ses trois preuves ; avec un CONTRAT.md de premier jet ou « à revoir », il reste `ouvert`.

## Reste

- Faire marcher la skill modifiée dans un projet, mesure relevée (registre/0023), avant de la dire terminée.
- Dans un projet déjà ouvert, ajouter le sujet à son `SUJETS.md` et les deux lignes à son
  `CLAUDE.md` : ces fichiers sont des copies, le modèle ne les met pas à jour.
