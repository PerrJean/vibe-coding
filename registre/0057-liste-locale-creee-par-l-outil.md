# 0057 — La liste locale des projets créée par l'outil

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `outils` | `ouvert` | | | |

Ouverte le 2026-12-10 par la session maître, non lancée. Origine : le « Reste » de registre/0056,
échec E-92.

## Constat

- `outils/lire_projets.py` cherche sa liste locale, `outils/projets-lus.json`, ignorée par git,
  dans le dossier principal du dépôt ; absente, il s'arrête et dit de copier
  `outils/projets-lus.exemple.json`.
- Une session à part, dans son worktree, devait créer ce fichier : la garde de worktree de
  l'application a refusé l'écriture, et le fichier a fini écrit par PowerShell (E-92).

## À faire

- `outils/lire_projets.py` crée lui-même la liste locale quand elle manque, à partir de l'exemple
  suivi, et le dit, pour qu'une session en worktree n'ait plus à l'écrire à la main.
- Question pour le questionnaire du chantier : un outil du dépôt qui écrit dans le dossier
  principal depuis un worktree est-il un contournement au sens de G-15 ? Option à chiffrer : la
  liste locale suit le worktree, ou un dossier hors du dépôt.
- Complété par registre/0064 : `--depuis-date` antérieure au premier commit d'un projet part de ce
  premier commit au lieu d'échouer ; chercher pourquoi l'ouverture du projet C n'a pas abouti à son
  inscription dans la liste.
- Test sur un dépôt jetable, joué par la CI.

### Pourquoi le projet C n'a pas été inscrit (relevé du 2026-12-28)

Transcription de son ouverture, cherchée par script : l'étape était dans la skill, la proposition n'a jamais été faite. Rangée
parmi les « offres facultatives pas encore faites » au résumé de contexte, puis oubliée. Aucun refus de l'auteur, aucune erreur
d'outil.

## Mesure

Sur les sessions suivantes : aucune écriture à la main de la liste locale (transcriptions), aucun
refus de la garde de worktree pour ce fichier.

## Tranché

- 2026-12-10, l'auteur du dépôt : ouvrir la fiche.
