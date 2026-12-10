# 0056 — Un crochet qui refuse n'est contourné par aucun outil

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `ouvert` | | | |

Ouverte le 2026-12-10, non lancée. Origine : le rapport d'usage de Claude Code (Insights) sur les
sessions du 2026-12-04 au 2026-12-10 ; ses comptes sont estimés par un modèle.

## Constat

- Le rapport relève une session qui, bloquée par un crochet d'écriture, a écrit hors de son
  worktree en passant par PowerShell.
- Le `CLAUDE.md` global ne vise que `--no-verify` : « Jamais --no-verify : un hook qui refuse se
  corrige, ou se signale » (`global/CLAUDE.md`).
- Les crochets que déclare `global/declarer_hooks.py` ne surveillent que `Write|Edit|MultiEdit`
  (ligne 17) : un shell passe à côté. Les gardes de diff ne bloquent pas ; le cas vient d'un autre
  crochet, à identifier.
- Le même rapport relève des refus répétés de la garde de publication sur des liens vers des
  fichiers absents ou hors du dépôt, découverts au commit.

## À faire

- Identifier le crochet contourné et la session (transcriptions, journal du projet A).
- La règle, en termes généraux : un refus de crochet, quel qu'il soit, se corrige dans le fichier
  ou se signale ; jamais par un autre outil, un autre shell ou un autre chemin. Lieu à trancher au
  questionnaire : `global/CLAUDE.md` (sous la limite de mots de 0039) ou la skill chantier.
- Option technique, à chiffrer : étendre le filtre des crochets qui bloquent à `Bash|PowerShell`
  quand la commande écrit un fichier.
- Option : une commande qui joue la garde sur les fichiers indexés avant le commit, pour que les
  liens absents se voient avant le refus.
- Passer par `DISCIPLINE-DES-REGLES.md`.

## Mesure

Sur les transcriptions des deux semaines suivantes : le nombre d'écritures par un shell juste après
un refus de crochet (cible 0), et le nombre de refus de la garde pour un lien absent.

## Tranché

- 2026-12-10, l'auteur du dépôt : ouvrir la fiche.
