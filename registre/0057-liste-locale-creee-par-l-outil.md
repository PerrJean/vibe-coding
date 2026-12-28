# 0057 — La liste locale des projets créée par l'outil

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `outils` | `clos 2026-12-28` | | | `claude-opus-5-6`, `claude-sonnet-5-6`, `claude-haiku-5-5` |

Méthode : skill complète

Mesure : non recomptée (menée avec registre/0080, qui porte le coût des deux)

Ouverte le 2026-12-10 par la session maître, menée avec registre/0080, qui porte l'estimation, la revue et le coût des deux. Origine : le « Reste » de registre/0056,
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
- 2026-12-28, l'auteur du dépôt, au questionnaire de registre/0080 : la liste, « Une commande, même endroit » : l'outil écrit ce seul
  fichier dans le dossier principal, comme `--marquer` le fait déjà ; livraison, « Les deux ensemble ».
- 2026-12-28, l'auteur du dépôt : la spec ci-dessous, « Valider ».

## Spec

**`python outils/inscrire_projet.py <dossier> (--depuis REV | --depuis-date D) [--branche B]
[--fichier sorte=chemin] [--liste F]`**, script neuf :

1. Le dossier est la racine du dossier principal d'un dépôt git avec au moins un commit ; un worktree lié, un sous-dossier ou un dossier
   absent : code 1.
2. Déjà inscrit (même dossier, `~` et casse du système compris) : le dire avec sa lettre, code 0, rien d'écrit.
3. Lettre : celle qui suit la plus grande de la liste, `A` si elle est vide ; un trou n'est jamais comblé, une lettre retirée ayant pu
   servir dans le registre (limite : la plus grande, retirée, serait redonnée). Après `Z` : code 1.
4. Branche : `--branche`, sinon celle que trouve déjà `signal_demarrage.branche_du_projet` ; si elle rend `HEAD`, le nom de la branche
   sortie ; aucune branche trouvée, par exemple tête détachée sans `main` ni `master` : code 1, demander
   `--branche`.
5. Fichiers : les quatre sortes de `outils/projets-lus.exemple.json`, présentes ou non, un fichier créé plus tard étant alors lu ;
   `--fichier`, répétable, remplace le chemin d'une sorte. Un chemin que le projet interdit est écarté. La sortie nomme les absents et
   les écartés ; tous écartés : code 1. Une source d'interdits hors de vue (registre/0080) est signalée, sans bloquer.
6. `dernier_commit` : le départ demandé, résolu par la fonction de `lire_projets.py`, écrit en entier, jamais vide : sans lui, le signal
   au démarrage dirait le projet illisible.
7. Dossier écrit sous la forme `~/…` s'il est dans le dossier personnel, sinon absolu, avec des barres obliques.
8. Liste absente : créée, avec ce seul projet, sans l'exemple ; la sortie le dit. Illisible ou mal formée : code 1, inchangée. Liste
   située dans le dossier d'un projet : code 1, comme `--marquer`, par la même fonction d'écriture.
9. La sortie donne la lettre, la branche, les fichiers, le départ. Rien ne s'écrit dans le projet, `.git` compris ; les autres projets
   de la liste gardent tous leurs champs.

**`lire_projets.py`** : une liste à la forme inattendue (racine, `projets`, un projet, `fichiers` ou `sources_vues` du mauvais type) donne
une `Erreur` claire, aucune trace Python. Liste absente, le message donne cette commande au lieu de la copie de l'exemple. `--depuis-date` antérieure au
premier commit : lecture depuis le premier commit de la branche (premiers parents), avec une ligne « Attention » qui le nomme et dit que
son propre contenu n'est pas relu.

**Textes** : skill ouverture-projet, étape 6.3, la commande avec `--depuis` au lieu de l'entrée écrite à la main, l'accord de
l'utilisateur restant dû ; skill prendre-en-compte, étape 1, de même ; `guide/outillage.md` ; `guide/tour-de-controle.md`, qui dit
encore d'inscrire à la main (le guide dit quoi demander, sans citer le script : il ne renvoie jamais à `outils/`) ; CHANGELOG.

### Critères

- I1 : liste absente, puis un second projet : liste créée, lettres A et B, lue ensuite par `lire_projets.py`.
- I2 : liste A, C : la suivante est D ; les champs des autres projets sont inchangés ; `Z` prise : code 1.
- I3 : même dossier deux fois : une seule entrée.
- I4 : worktree lié, sous-dossier, dossier absent, dépôt sans commit, tous les chemins interdits, ni `--depuis` ni
  `--depuis-date` (code 2, usage), départ inconnu, `--fichier` de sorte inconnue, liste mal formée (`[]`, `projets` à `[]` ou `null`,
  projet à `null`), liste dans le projet : code 1, message clair, liste inchangée ou toujours absente.
- I5 : branche `main`, `master`, autre nom, tête détachée avec `main` (trouvée) et sans (code 1).
- I9 : fichier absent inscrit et nommé ; fichier interdit écarté et nommé ; `--fichier journal=docs/journal.md` lu ensuite.
- I6 : projet intact, `.git` compris.
- I7 : lancé d'un worktree d'un dépôt jetable du modèle, sans `--liste` : la liste s'écrit dans son dossier principal.
- I8 : `--depuis-date` avant le premier commit : code 0, « Attention », commits suivants lus ; date ordinaire : inchangé.

Contrôle de masse : sans objet, ni calcul, ni analyse de texte, ni règle de dates.
Fichiers : `outils/inscrire_projet.py` et `outils/test_inscrire_projet.py`, neufs ; `outils/lire_projets.py`, compté dans registre/0080.

Cassures, essais, choix hors plan et revue : registre/0080.

## Reste

- L'oubli de la proposition d'inscription, cause du projet C, n'est pas empêché : la commande la rend plus courte, rien ne la rappelle.
