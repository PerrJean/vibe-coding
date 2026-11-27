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

## Fait

- `global/CLAUDE.md` : section « Cadrage », après « Avant d'agir ».
- Skill passation, version 4.5 : une seule ligne « Prochain sujet dû », sous le titre de
  PASSATION.md, remplacée à chaque passation. Entre plusieurs sujets dus, le butoir qui vient le
  premier dans la liste des événements reconnus de SUJETS.md.

## Reste

- Faire marcher la skill passation modifiée dans deux projets avant de la dire terminée.
- Fusionner à la main la section « Cadrage » dans le CLAUDE.md global du poste, qui est une copie.
