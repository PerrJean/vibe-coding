# 0004 — Règles de cadrage dans global/CLAUDE.md, prochain sujet dû dans la passation

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 40 | | `claude-opus-5-5` |

## Demande

Une section courte de `global/CLAUDE.md` fait vivre la carte des sujets et tient les choix de
design :

- avant le premier fichier de code d'un dossier sans `./verifier`, proposer la skill
  ouverture-projet ;
- un sujet de SUJETS.md se propose quand son déclencheur est atteint, en fin de réponse, un seul à
  la fois ; avant une tâche qui franchit le butoir d'un sujet ouvert, s'arrêter et proposer son
  questionnaire ; un report se fait jusqu'à un événement nommé ;
- chaque choix de design se classe : convention, tranché par la charte, ou goût ; seul le deuxième
  se justifie, en citant sa source ; ce qui se mesure se vérifie par une commande.

La skill passation écrit dans PASSATION.md la ligne « Prochain sujet dû : <sujet>, butoir
<événement> » quand le projet a un SUJETS.md.

## Tranché

- 2026-11-27, l'auteur du dépôt : le CLAUDE.md global, chargé dans toutes les sessions, ne garde
  que la proposition d'ouverture-projet ; les règles des sujets et des choix de design vont dans le
  CLAUDE.md du modèle, où elles ne sont chargées que dans un projet cadré.

## Fait

- `global/CLAUDE.md` : section « Cadrage », après « Avant d'agir », réduite à la proposition de la skill
  ouverture-projet. Les règles des sujets et des choix de design sont dans `modele/CLAUDE.md`, section
  « Cadrage » : un projet ouvert avec le modèle les reçoit par copie ou par fusion.
- Skill passation, version 4.5 : une seule ligne « Prochain sujet dû », sous le titre de
  PASSATION.md, remplacée à chaque passation. Entre plusieurs sujets dus, le butoir qui vient le
  premier dans la liste des événements reconnus de SUJETS.md.

## Reste

- Faire marcher la skill passation modifiée dans un projet, mesure relevée (registre/0023), avant de la dire terminée.
- 2026-12-07, entretien du registre : la ligne de la section « Cadrage » est dans le CLAUDE.md global du poste. Reste la mesure.
