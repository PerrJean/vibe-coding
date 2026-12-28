# 0073 — Règles chargées à la demande : « Code » et « Tests » hors de `modele/CLAUDE.md`

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `en cours` | 880 | | `claude-opus-5-6` |

Méthode : skill complète

Numéro réservé par registre/0070 (« Chantiers »). Lancé le 2026-12-28 à la demande de l'auteur, en même temps que 0078 et
0079, en session à part, skill chantier 1.18, branche `chantier/0073`, partie de `30545aa`. Liens : registre/0059
(« Tranché » : budget pour tout le fichier), registre/0061 (« Sorti »), registre/0070 (bloc du 2026-12-17), E-111.

## Constat

- `modele/CLAUDE.md` est lu en entier à chaque session : 381 mots pour 400 (`wc -w`). « Code » en fait 81, « Tests » 60.
- Au projet A, comprimer le fichier perdait des précisions ; déplacer des règles dans `.claude/rules/` l'a ramené de 1 137 à
  400 mots, plus 345 chargés à la demande. Trois règles affaiblies au premier tour, chacune par un seul mot.
- Deux constats du projet A à vérifier : une règle n'est pas vue par une session ouverte avant sa création ; les motifs
  demandent le préfixe `**/` dans un worktree.

## Essai du 2026-12-28 : quand une règle à `paths:` se charge

### Écrit dans la doc

[code.claude.com/docs/en/memory.md](https://code.claude.com/docs/en/memory.md), « Path-specific rules », et le CHANGELOG de
Claude Code, lus le 2026-12-28 :

- chargée quand l'agent utilise Read, Write ou Edit sur un fichier visé, ou l'affiche seul par `cat` ou `head` ; pas quand une
  commande shell le modifie (`sed -i`) ;
- Write et Edit ne la chargent que depuis la version 2.1.288 ; avant, Read seul ;
- motifs relatifs au dossier qui contient `.claude` ; rechargée à la demande après un compactage ;
- worktree frère : ouvrir la session dans ce worktree.

La doc ne dit rien d'une règle créée pendant la session, ni du moment du chargement par rapport à l'écriture.

### Mesuré

Claude Code 2.1.358, Windows, mode `-p`, configuration vide. Le modèle est remplacé par un faux serveur local : il joue des
appels d'outils écrits d'avance, et relève dans chaque requête reçue les mots témoins placés dans les règles. On lit donc ce
qui entre dans le contexte, pas ce qu'un modèle en dit. Règles d'essai : `**/*.py`, `tests/**`, `**/tests/**`.

| Cas | Résultat |
|---|---|
| Read d'un fichier visé | chargée, avec le résultat de la lecture |
| Write qui crée un fichier visé, rien lu avant | chargée **après** l'écriture : le premier fichier s'écrit sans la règle |
| `echo >`, `sed -i`, Grep, Glob, `cat` de deux fichiers | non chargée |
| `cat` d'un seul fichier visé | chargée |
| Sous-agent `general-purpose` qui crée un fichier | comme la session : après l'écriture ; il reçoit `CLAUDE.md` au départ |
| Session ouverte dans le worktree | chargée, avec ou sans `**/` |
| Même session, worktree dont la branche n'a pas les règles | non chargée |
| Session au dossier principal, fichiers d'un worktree placé dans le projet | chargée, avec ou sans `**/`, même si la branche du worktree n'a pas les règles |
| Session au dossier principal, fichiers d'un worktree placé hors du projet | **non chargée**, avec ou sans `**/` |
| Session dans un worktree, fichiers du dossier principal | non chargée |
| Règle créée pendant la session, par le shell ou un autre processus | chargée au fichier visé suivant |
| Règle créée par le Write de la session | non rechargée ; son texte est déjà dans le contexte |
| Règle modifiée après son chargement, par un autre processus | texte neuf dans le contexte au tour suivant |
| Après un compactage | présente à la requête suivante |
| Règle lue par Read, puis création d'un fichier visé | présente **avant** l'écriture, une seule fois |
| Tampon « Modèle vibe-coding » en commentaire dans l'en-tête, motif à accolades | chargée normalement |
| Tampon posé avant l'en-tête, comme le ferait `estampiller_modele.py` aujourd'hui | en-tête ignoré : **chargée à chaque session**, sans avertissement |

### Conséquences

1. Une règle peut manquer au moment utile, dans deux cas : premier fichier de code créé sans en avoir lu un, et worktree hors
   du projet. Une ligne de `CLAUDE.md` qui fait lire les fichiers de règles couvre les deux.
2. Les deux constats du projet A ne se reproduisent pas ici. Le préfixe `**/` ne coûte rien : gardé.
3. L'outil d'estampille rendrait la règle permanente, en silence : à corriger avec le déplacement.

### Supposé, non mesuré

- Même comportement en session interactive et dans l'application, sous macOS et Linux.
- Le modèle obéit à la ligne qui fait lire les règles : à relever dans un projet.
- Les constats du projet A viennent d'une version plus ancienne de Claude Code.
- PowerShell se comporte comme le shell bash.

Un premier essai dans le scratchpad n'a rien chargé du tout : Claude Code y ignore exprès `CLAUDE.md` et `.claude/rules/`
(`--debug-file` : « not loading […] in a session's scratchpad »). Le dépôt jetable a donc été créé dans le dossier temporaire du
système.

## Ce qui lit ou copie le modèle

| Pièce | Avec `modele/.claude/rules/` | Suite |
|---|---|---|
| `outils/estampiller_modele.py` | pose le tampon avant l'en-tête et le rend muet | à corriger |
| `outils/lecture_projet.py` | ne lit les interdits d'un projet que dans `CLAUDE.md` : un interdit déplacé dans une règle ne protégerait plus le fichier | à corriger |
| `outils/tester_installateur.sh` | cherche le tampon dans les cinq premières lignes, `#` admis | rien |
| `global/installer.*` | ne copient pas `modele/` | rien |
| Skill ouverture-projet, dossier vide | copie `git ls-files modele`, dossiers cachés compris | rien |
| Skill ouverture-projet, projet déjà cadré | ne dit rien de `.claude/rules/` | à compléter |
| Skill verification-prealable | compare les fichiers tamponnés ; `.claude/rules/` absent de la liste des dérives | à compléter |
| `modele/verifier`, `modele/.githooks/` | ne lisent ni `CLAUDE.md` ni les règles | rien |
| `outils/migrations.py`, `signal_demarrage.py` | lisent le journal et le guide | rien |
| `DISCIPLINE-DES-REGLES.md` | compte les mots de `CLAUDE.md` seul : les règles déplacées sortiraient du compte | à compléter |

## Lancement

`python -I modele/outils/cout_chantier.py --ecart registre`, méthode skill complète :

```
  0060, clos 2026-12-17 : cout_estime 978, cout_reel 1169, ×1,20
  0062, clos 2026-12-17 : cout_estime 1685, cout_reel 1328, ×0,79
  0068, clos 2026-12-18 : cout_estime 702, cout_reel 2271, ×3,24
  0058, clos 2026-12-26 : cout_estime 1100, cout_reel 1390, ×1,26
  0071, clos 2026-12-26 : cout_estime 684, cout_reel 1972, ×2,88
médiane : ×1,26
  session : 456 (4 fiches sur 4)
  spec : 170 (4 fiches sur 4)
  tests : 262 (4 fiches sur 4)
  code : 93 (3 fiches sur 4)
  revue : 600 (4 fiches sur 4)
```

| Rôle | Estimé | Pourquoi |
|---|---|---|
| session | 380 | sous la médiane : deux petites corrections de code, écrites par la session, essai compris |
| spec | 90 | une relecture ; la session écrit la spec |
| tests | 90 | un agent, les cassures de deux fonctions |
| code | 0 | quelques lignes par script : la session |
| revue | 250 | deux tours, diff court |
| corrections, essai | 0 | par la session |
| autre | 70 | recherche dans la doc, 67 relevés |

Découpe : un mécanisme, le chargement des règles ; les deux scripts en découlent. Idées : pas de backlog ; aucune ligne
« remplacer » ne touche ces fichiers. État de référence : CI `verifier-depot` 52005379875 sur `30545aa`, verte.
Architecte : appelée, aucun fichier de blocs ; avis plus bas. Existant : `.claude/rules/` est le mécanisme de l'outil, rien à
écrire.

## Avis d'architecte

`carte.py --racine .` : aucun budget déclaré ; plafond par fichier de `CLAUDE.md`, 500 lignes. `wc -l` : `estampiller_modele.py`
62, `lecture_projet.py` 141 ; ajout estimé, 10 lignes chacun, soit 13 et 30 % du plafond. Aucune dépendance neuve, aucun
fichier neuf hors tests. Pas de prévision au seuil : ni option à chiffrer, ni question.

## Discipline (entrer)

1. **Échec** : E-111, vécu au projet A : `CLAUDE.md` à près de trois fois son budget, et trois règles affaiblies par la
   compression.
2. **Plus léger** : le chargement par `paths:` est le réglage qui applique seul. Il ne suffit pas (essai) : une ligne écrite
   reste due.
3. **Pour qui** : tout projet du modèle. Lieu : fichiers lus à la demande, un renvoi au socle.
4. **Un seul endroit** : les règles se déplacent, aucune copie ne reste dans `CLAUDE.md`.
5. **Forme** : impératif. Entre « à l'essai » : un seul projet l'a mesuré.

## Spec

1. **`modele/.claude/rules/code.md`**, `paths:` : `**/*.{…}`, les extensions de `EXT_CODE` dans `modele/verifier`. Contenu : les
   règles de « Code », mot pour mot, sauf la ligne « Avant d'écrire un utilitaire, un script ou une skill : skill
   chercher-l-existant. », qui reste au socle : elle sert avant qu'un fichier existe, et vaut pour une skill, qu'aucun motif
   de code ne vise.
2. **`modele/.claude/rules/tests.md`**, `paths:` : `**/tests/**`. Contenu : les trois règles de « Tests », mot pour mot.
3. **`modele/CLAUDE.md`** : « Code » et « Tests » remplacées par une section « Code et tests » de deux lignes : le renvoi
   « Avant d'écrire du code ou un test, sous-agent compris : lis .claude/rules/code.md et .claude/rules/tests.md. », et la
   ligne chercher-l-existant.
4. **`outils/estampiller_modele.py`** : un `.md` qui commence par un en-tête `---` reçoit le tampon en commentaire `#` à la
   ligne 2, dans l'en-tête ; déjà posé, il est mis à jour à sa place, toujours en commentaire. Les autres fichiers :
   inchangés.
5. **`outils/lecture_projet.py`** : les interdits se lisent aussi dans chaque `.md` sous `.claude/rules/`, sous-dossiers
   compris, à la même révision, avec la même analyse. Le message de refus nomme les deux sources.
6. **Skill ouverture-projet**, projet déjà cadré : `.claude/rules/` existant, gardé ; une règle du modèle déjà dans le
   `CLAUDE.md` du projet ne s'y ajoute pas une seconde fois. **Skill verification-prealable** : `.claude/rules/` entre dans la
   liste des dérives.
7. **`guide/migration.md`**, section à paraître : une ligne de tableau et l'action `M73-1`. Budget de 400 mots pour tout le
   fichier, règles du projet comprises ; déplacer avant de comprimer ; faire relire le résultat contre le texte d'origine par
   un agent neuf, règle par règle ; vérifier que git suit `.claude/rules/` ; Claude Code 2.1.288 au moins.
8. **`DISCIPLINE-DES-REGLES.md`** : la révision mensuelle compte aussi les mots des règles à la demande, à part.
   `guide/outillage.md` : la ligne `CLAUDE.md` du tableau, et une ligne `.claude/rules/`. `CHANGELOG.md`, `ECHECS.md` (E-111).

### Critères

- C1 : chaque règle de « Code » et de « Tests » d'avant se retrouve mot pour mot dans un seul fichier de `modele/`.
- C2 : `wc -w modele/CLAUDE.md` rend moins de 381.
- C3 : l'estampilleur, sur un `.md` à en-tête : tampon ligne 2, en commentaire ; relancé : aucun changement ; version
  suivante : ligne mise à jour, toujours en commentaire ; en-tête et `paths:` intacts.
- C4 : l'estampilleur, sur un `.md` à titre, un `.md` sans titre, un script avec et sans shebang : comme avant.
- C5 : un chemin interdit dans `.claude/rules/x.md`, ou dans un sous-dossier, est refusé à la lecture ; aucun dossier de
  règles : comme avant ; règle lue à la révision demandée, pas sur le disque.
- C6 : les vrais fichiers de `modele/`, dans un dépôt jetable : règle « Code » chargée à la création d'un `.py`, règle
  « Tests » à celle d'un fichier de `tests/`, aucune des deux au démarrage.
- C7 : versions des skills acceptées, garde `--disque` à 0, bancs de la CI verts.

## Tranché

- 2026-12-11, l'auteur (registre/0059) : budget de 400 mots « Pour tout » le fichier.
