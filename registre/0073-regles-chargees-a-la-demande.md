# 0073 — Règles chargées à la demande : « Code » et « Tests » hors de `modele/CLAUDE.md`

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `clos 2026-12-28` | 880 | 1273 | `claude-opus-5-6`, `claude-sonnet-5-6`, `claude-haiku-5-5` |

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
| Compactage, règle chargée seule par un Read ou un Write | de nouveau dans le contexte à la requête suivante |
| Compactage, règle lue par un Read de son fichier | **perdue** : il reste une note disant que le fichier a été lu |
| Règle lue par Read, puis création d'un fichier visé | présente **avant** l'écriture, une seule fois |
| Tampon « Modèle vibe-coding » en commentaire dans l'en-tête, motif à accolades | chargée normalement |
| Tampon posé avant l'en-tête, comme le ferait `estampiller_modele.py` aujourd'hui | en-tête ignoré : **chargée à chaque session**, sans avertissement |

### Conséquences

1. Une règle peut manquer au moment utile : premier fichier de code créé sans en avoir lu un ; fichiers écrits par le
   shell ; session et fichiers dans deux worktrees différents ; branche sans les règles. Une ligne de `CLAUDE.md` qui fait
   lire les deux fichiers vise tous ces cas. Elle dit « sauf s'ils sont déjà dans ton contexte », pour qu'une session
   compactée les relise.
2. Les deux constats du projet A ne se reproduisent pas ici. Le préfixe `**/` ne coûte rien : gardé.
3. L'outil d'estampille rendrait la règle permanente, en silence : à corriger avec le déplacement.

### Supposé, non mesuré

- Même comportement en session interactive et dans l'application, sous macOS et Linux.
- Le modèle suit la ligne qui fait lire les règles : à relever dans un projet.
- Les constats du projet A viennent d'une version plus ancienne de Claude Code.
- PowerShell se comporte comme le shell bash.

Pour rejouer : un serveur HTTP local qui rend des réponses `tool_use` écrites d'avance, `ANTHROPIC_BASE_URL` vers lui, une clé
factice, `CLAUDE_CONFIG_DIR` vide, `claude -p --input-format stream-json --output-format stream-json --verbose` lancé dans le
dépôt jetable. Script non gardé dans le dépôt : il ne sert qu'à cet essai.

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
| Skill architecte, « Les conventions du projet » | cherche les plafonds dans le `CLAUDE.md` du projet ; ceux de 500 et 80 lignes partent dans `code.md` | à compléter |
| Skill chantier, « Mise en commun » | renvoie au `CLAUDE.md` du projet pour la règle du deuxième cas réel, déplacée | « Reste » : fichier réservé à 0078 |
| `guide/outillage.md`, « Avec un autre agent » | ne fait reprendre que les `CLAUDE.md` | à compléter |
| `.github/workflows/controles.yml` | nomme chaque fichier de test : un test neuf non inscrit ne tourne jamais | à compléter |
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
| autre | 70 | recherche dans la doc, déjà faite : 67 milliers de tokens au harnais |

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

Relue par un agent neuf (rôle spec) : 17 points, dont 5 bloquants, 17 repris.

1. **`modele/.claude/rules/code.md`** : en-tête, titre `# Code`, puis les règles de « Code », mot pour mot. La ligne « Avant
   d'écrire un utilitaire, un script ou une skill : skill chercher-l-existant. » reste au socle : elle sert avant qu'un
   fichier existe, et vaut pour une skill, qu'aucun motif de code ne vise. En-tête : `paths:` en liste, un motif entre
   guillemets, `- "**/*.{py,js,…}"`, les extensions de `EXT_CODE` dans `modele/verifier`. Un script sans extension n'est
   visé par aucun motif : le renvoi le couvre.
2. **`modele/.claude/rules/tests.md`** : même forme, `- "**/tests/**"`, titre `# Tests`, les trois règles mot pour mot.
3. **`modele/CLAUDE.md`** : une section « Code et tests » de deux lignes remplace les deux : « Avant d'écrire ou de relire du
   code ou un test : lis .claude/rules/code.md et .claude/rules/tests.md, sauf s'ils sont déjà dans ton contexte. », et la ligne
   chercher-l-existant.
4. **`outils/estampiller_modele.py`** : un `.md` a un en-tête si sa première ligne est `---`, BOM ignoré, et si une autre
   ligne `---` le ferme. Alors le tampon va à la ligne 2, en commentaire `#` ; tout autre tampon des cinq premières lignes
   sort. Tampon posé avant l'en-tête par l'ancien outil : retiré, et l'en-tête redevient la première ligne. En-tête jamais
   fermé : un `.md` ordinaire. Les autres fichiers : inchangés.
5. **`outils/lecture_projet.py`** : les interdits se lisent aussi dans chaque `.md` sous `.claude/rules/`, sous-dossiers
   compris, à la même révision, fichier par fichier, avec la même analyse. Liste par `git ls-tree -r -z`, casse du chemin
   ignorée ; dossier absent : liste vide. Pour toute source d'interdits, `CLAUDE.md` et `settings.json` compris (étendu au
   tour 1), `.claude/CLAUDE.md` aussi (tour 2) : lecture en échec, lien, ou texte pas en UTF-8 : `Erreur`, jamais « aucun interdit ». Message de refus :
   « cité dans une interdiction du CLAUDE.md ou des règles (.claude/rules/) du projet ». En-têtes de `lecture_projet.py` et
   de `lire_projets.py` mis à jour.
6. **Skills.** ouverture-projet 2.3, projet déjà cadré : fichier de règles absent, créé sans les règles que le `CLAUDE.md` du
   projet porte déjà ; existant, gardé, les règles manquantes ajoutées après ; une contradiction se signale et ne s'ajoute
   pas. verification-prealable 1.3 : `.claude/rules/` dans la liste des dérives. architecte 1.4 : les plafonds se cherchent
   aussi dans les fichiers de règles.
7. **`guide/migration.md`**, section à paraître : une ligne de tableau et l'action `M73-1`. Budget de 400 mots pour tout le
   fichier, règles du projet comprises. Dans l'ordre : sortir ce qu'un contrôle applique déjà, déplacer ce qui ne sert que
   sur certains fichiers, comprimer en dernier. Puis chercher les renvois `CLAUDE.md, «` vers une section déplacée, faire
   relire le résultat contre le texte d'origine par un agent neuf, règle par règle, vérifier que git suit `.claude/rules/`,
   et Claude Code 2.1.288 au moins. Mesure en retour : mots avant et après, mots à la demande, règles affaiblies ou perdues
   trouvées par la relecture ; sur cinq chantiers de code, règles lues ou non avant le premier fichier écrit.
8. **Textes.** `DISCIPLINE-DES-REGLES.md` : la révision mensuelle compte aussi les mots des règles à la demande, à part et
   sans plafond pour l'instant. `guide/outillage.md` : tableau, et « Avec un autre agent ». `CHANGELOG.md`, `ECHECS.md`
   (E-111).
9. **Tests.** `outils/test_estampiller_modele.py`, neuf, inscrit dans `.github/workflows/controles.yml` ; interdits dans
   `outils/tester_lire_projets.py`, déjà joué par la CI.

### Critères

- C1 : chaque règle de « Code » et de « Tests » d'avant se retrouve mot pour mot, dans un seul fichier de `modele/`.
- C2 : `wc -w modele/CLAUDE.md` rend 280 au plus ; mots de chaque fichier de règles relevés à part.
- C3 : estampilleur, `.md` à en-tête : tampon ligne 2 en commentaire, `paths:` intact ; relancé, aucun changement ; version
  suivante, ligne mise à jour ; tampon avant l'en-tête, tampon dans le corps, BOM : une seule ligne, à la bonne place.
- C4 : `.md` à titre, sans titre, à `---` jamais fermé, script avec et sans shebang : comme avant.
- C5 : un chemin interdit dans `.claude/rules/x.md`, dans un sous-dossier ou dans un fichier au nom accentué est refusé ;
  aucun dossier de règles : comme avant ; règle lue à la révision demandée ; une section interdite d'un fichier ne déborde
  pas sur le suivant ; lien symbolique et échec de lecture : `Erreur`.
- C6 : joué par la session, sortie collée ici, avec les vrais fichiers de `modele/` dans un dépôt jetable : « Code » chargée
  à la création d'un `.py`, « Tests » à celle d'un fichier de `tests/`, aucune des deux au démarrage.
- C7 : versions des skills acceptées, garde `--disque` à 0, CI `verifier-depot` verte.
- C8 : un test compare les extensions de `code.md` à `EXT_CODE`.

Limite : le gain vaut pour une session qui n'écrit pas de code ; les autres lisent les deux fichiers.

## Tranché

- 2026-12-11, l'auteur (registre/0059) : budget de 400 mots « Pour tout » le fichier.
- 2026-12-28, l'auteur, au questionnaire de cette fiche, « Question par question » : trou du premier fichier, « Une ligne qui
  fait lire » ; ligne chercher-l-existant, « La garder au socle » ; spec, « Validée ».
- 2026-12-28, l'auteur, après le tour 1 de la revue : renvoi étendu à la relecture, « Écrire ou relire ».

## Tests et cassures

Tests d'abord, sur le code d'avant : `test_estampiller_modele.py`, 8 rouges sur 16 (6 par comportement absent, 2 par les
fichiers de règles pas encore écrits) ; `tester_lire_projets.py`, 5 échecs. Verts après le code.
Écarts à la skill : la session a écrit la spec, ces tests et le code, quelques lignes par script.

C6, vrais fichiers de `modele/`, dépôt jetable, même faux serveur :

```
sans lecture : 0 CLAUDE.md ; Write src/neuf.py -> code.md ; Write tests/neuf.txt -> tests.md
règles lues d'abord : Read code.md, Read tests.md, puis Write src/n2.py et tests/test_n2.py : aucune seconde copie
```

Agent neuf (rôle tests) : 20 cassures, 7 déjà vues, 13 vues par les tests ajoutés. E : `estampiller_modele.py` ; L :
`lecture_projet.py`. Familles : 1 bornes, 2 absent, 3 combinés, 4 hors des gardes, 5 geste réel.

| Famille | Cassure | Test qui rougit |
|---|---|---|
| avec_en_tete 1 | E, cinq lignes ramenées à quatre | `test_tampon_a_la_cinquieme_ligne` |
| avec_en_tete 2 | E, `sans and sans[0]` → `sans[0]` | `test_md_reduit_au_tampon` |
| avec_en_tete 3 | E, BOM retiré des seules lignes `---` | `test_bom_et_tampon_avant_l_en_tete` |
| avec_en_tete 4 | E, lignes vides retirées même sans tampon | `test_md_ligne_vide_avant_les_tirets` |
| estampiller 1 | E, cinq lignes ramenées à quatre | `test_md_tampon_a_la_cinquieme_ligne` |
| estampiller 2 | E, test de la ligne vide retiré | `test_md_commence_par_une_ligne_vide` |
| estampiller 3 | E, branche à en-tête seulement sans tampon posé | `test_relance_sans_changement` |
| estampiller 4 | E, commentaire `#` retiré d'un script | `test_script_mis_a_jour` |
| estampiller 5 | E, garde `est_md` retirée | `test_script_qui_commence_par_des_tirets` |
| regles 1 | L, première entrée sautée | « prive/a.md refusé » |
| regles 2 | L, `ls-tree` en échec → liste vide | « listage des règles en échec » |
| regles 3 | L, seul le mode 120000 refusé | « sous-module nommé en .md » |
| regles 3 | L, `raise` → `continue` | « règle en lien symbolique » |
| regles 4 | L, `.lower()` retiré | « règle en .MD lue » |
| regles 5 | L, `git show` en échec → texte vide | « contenu d'une règle illisible » |
| interdits 1 | L, dernière règle sautée | « sous.md refusé » |
| interdits 2 | L, `or ""` retiré | « M : sortie 0 » |
| interdits 3 | L, `\|=` → `=` | « prive/a.md refusé » |
| interdits 3 | L, jetons de `CLAUDE.md` jetés | « interdit du CLAUDE.md gardé » |
| interdits 4 | L, révision → `HEAD` | « règles lues à la révision demandée » |

Deux défauts trouvés, un interdit perdu en silence chaque fois, corrigés à la garde :
- lien symbolique sur un dossier de règles : tout ce qui n'est pas un fichier sous `.claude/rules` est refusé, `.claude` lié
  compris ;
- BOM avant un titre interdit : retiré dans l'analyse, donc aussi pour `CLAUDE.md`, où le défaut est antérieur.

Rejeu après correction, huit cassures de `lecture_projet.py`, celles des nouvelles gardes comprises : huit rouges, code intact
vert.

Contrôle de masse, 5 000 petits `.md` à graine fixe : aucune ligne perdue, aucun écart sur un fichier à en-tête valide.
Contre-exemples hors promesse, laissés : plusieurs tampons en entrée (comme avant) ; `.md` sans en-tête à BOM (comme avant) ; `.md` qui
commence par une ligne vide puis deux filets `---`, dont le second passage fait un en-tête (27 cas, aucun fichier de ce genre
dans `modele/`).

Gestes conseillés par le guide, joués dans un dépôt jetable : ligne vide avant l'en-tête, règle chargée au démarrage ;
`git ls-files .claude/rules`, liste la règle, puis rien quand `.gitignore` écarte `.claude/` ; `git grep -nF 'CLAUDE.md, «'`,
trouve le renvoi. Dans ce dépôt, cette commande ratait
deux renvois d'`ECHECS.md` : corrigée au tour 1.

Mots (`wc -w`) : `modele/CLAUDE.md` 276 (381 avant), `code.md` 79 et `tests.md` 71, en-têtes compris.

## Revue

- Tour 1, agent neuf, complet, sur `e181ddc`, CI 52262971602 verte : NE PASSE PAS, deux bloquants, huit mineurs, dont trois
  tests manquants.
  - Bloquant : un interdit écrit en ANSI ou en UTF-16, formats par défaut de PowerShell 5.1, se perdait en silence. Garde
    corrigée pour toutes les sources, et non pour les seules règles. Autres chemins vers la même perte, couverts :
    `CLAUDE.md` ou `settings.json` en lien, casse du dossier, UTF-16 sans accent.
  - Bloquant : `M73-1` faisait écraser les règles « Code » et « Tests » adaptées par un projet. Cas ajouté.
  - Mineurs repris : commande de recherche des renvois, interdit porté par le seul `paths:`, renvoi étendu à la relecture
    (l'auteur), mots des fichiers de règles, `guide/tour-de-controle.md`, en-tête de l'estampilleur, tests.
  - Non repris : le test du filtre textconv. `git show <rév>:<chemin>` n'en applique un que sur demande : la cassure ne
    change rien.

Endroits qui disent la même chose, relevés avant le tour 2 : `git grep -nE "avant d'écrire( du code)?"`,
`git grep -nE "réglages interdisent|interdi.{0,40}CLAUDE"`, `git grep -nE 'CLAUDE\.md`?,? ?«|« (Code|Tests) »'` : corrigés dans
`CHANGELOG.md`, `ECHECS.md` (E-61, E-63), `guide/migration.md`, `guide/outillage.md`, `guide/tour-de-controle.md`,
`modele/CLAUDE.md`. `guide/plus-loin.md` et la section 4.7 du guide parlent d'autre chose.

Rejeu sur la garde corrigée : première entrée sautée, mode réduit à 100644, lien ignoré, casse gardée, BOM gardé, octet nul
admis, décodage souple, `CLAUDE.md` puis `settings.json` hors des sources, révision `HEAD` : dix cassures, dix rouges.

- Tour 2, agent neuf, complet, sur `6346105`, CI 52264580188 verte : NE PASSE PAS, un bloquant, quatre mineurs, dont des
  tests manquants.
  - Bloquant, antérieur au chantier : un interdit écrit dans `.claude/CLAUDE.md`, un fichier importé par `@`, `AGENTS.md` ou un
    sous-dossier se perd. `.claude/CLAUDE.md`, équivalent officiel de celui de la racine, est lu désormais. Le reste est une
    limite écrite en tête de `lecture_projet.py`, et un point du « Reste » : savoir à quel dossier se rapporte un interdit
    importé ou imbriqué demande sa propre spec. Risque borné : l'outil n'ouvre que les fichiers de sa liste locale.
  - Mineurs repris : tests de `settings.json` (encodage, casse) et d'un lien voisin des règles ; `M73-1`, motif à ajuster et
    ligne chercher-l-existant gardée au socle.

| Tour | Verdict | Étendue | Défauts | Tests manquants | Même famille, ou nés d'une correction |
|---|---|---|---|---|---|
| 1 | NE PASSE PAS | complet | 7 | 3 | — |
| 2 | NE PASSE PAS | complet | 3 | 5 | 4 |
| 3 | PASSE | complet | 1 | 2 | 2 |

Intégration de `main` (`597f309`, chantiers 0078 et 0079) après le tour 2, la seule : conflits dans `CHANGELOG.md` et `ECHECS.md`,
lignes des deux côtés gardées. Ajout demandé par la session maître, hors spec : action `M79-1` et la ligne
`outils/ecart_chantier.py` du guide de migration (registre/0079, « Reste »). Un identifiant neuf, car une action déjà notée au
journal d'un projet ne lui est plus signalée.

- Tour 3, agent neuf, complet, sur `bc60ae7`, CI 52266456846 verte : PASSE, trois mineurs, repris sans nouveau tour : en-tête de
  `lire_projets.py` et CHANGELOG, qui taisaient `.claude/CLAUDE.md` ; un test d'en-tête long ; un test de `settings.json` mal formé.
  Les deux cassures du relecteur rejouées : rouges, code intact vert.

## Clôture

`python -I modele/outils/cout_chantier.py --branche chantier/0073`, relevé avant le commit de clôture (l'envoi, la dernière CI et
« prêt » n'y sont pas) :

```
total : 1273 (1273492 tokens : entrée, création de cache, sortie)
cache : 19364 (19364054 tokens lus en cache, hors total)
contexte le plus long : 355 (355166 tokens), session
rôles :
  session : 396 (396418)
  spec : 191 (191075)
  tests : 104 (104496)
  revue : 484 (483544)
  autre : 98 (97959)
reprise : 34 % après la coupure du 2026-12-28T09:15:11Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0073, tour 1
modèles :
  claude-haiku-5-5 : 98 (97959), cache 466 (466495)
  claude-opus-5-6 : 1071 (1071037), cache 17977 (17977069)
  claude-sonnet-5-6 : 104 (104496), cache 920 (920490)
prix (table du 2026-12-26) :
  total : 12,52 $
```

| Rôle | Estimé | Réel |
|---|---|---|
| session | 380 | 396 |
| spec | 90 | 191 |
| tests | 90 | 104 |
| revue | 250 | 484 |
| autre | 70 | 98 |

1273 / 880 = ×1,45.
Cause de l'écart : `défaut évitable par le processus` : revue estimée à 125 par tour et deux tours, contre 161 et trois. C'est le
défaut de registre/0079, clos pendant ce chantier ; pas de fiche de plus. La relecture de la spec a coûté le double de l'estimé et a
trouvé cinq bloquants avant le code.

Écart médian recalculé, `--ecart registre`, celui-ci compris : ×1,45, contre ×1,26 au lancement :

```
méthode skill complète :
  0062, clos 2026-12-17 : cout_estime 1685, cout_reel 1328, ×0,79
  0068, clos 2026-12-18 : cout_estime 702, cout_reel 2271, ×3,24
  0058, clos 2026-12-26 : cout_estime 1100, cout_reel 1390, ×1,26
  0071, clos 2026-12-26 : cout_estime 684, cout_reel 1972, ×2,88
  0073, clos 2026-12-28 : cout_estime 880, cout_reel 1273, ×1,45
médiane : ×1,45
rôles, médiane des fiches qui le portent :
  session : 456 (4 fiches sur 4)
  spec : 187 (4 fiches sur 4)
  tests : 262 (4 fiches sur 4)
  code : 127 (2 fiches sur 4)
  revue : 600 (4 fiches sur 4)
  revue par tour : 186, tours : 3,5 (4 fiches sur 4)
  autre : 98 (1 fiche sur 4)
```

Remontées au modèle de plan : aucune. Décisions hors spec : garde des interdits étendue à toutes les sources (tour 1), à
`.claude/CLAUDE.md` (tour 2) ; `M79-1`, demandée par la session maître.

## Reste

- Mesure : `M73-1`, au projet A d'abord : les règles sont-elles lues avant le premier fichier de code ? Tout reste à l'essai.
- `M73-1` au projet D (registre/0081) : `CLAUDE.md` de 768 à 399 mots ; une règle perdue et une affaiblie, trouvées par la
  relecture règle par règle et rétablies. Chargement des règles à `paths:` pas encore vu dans ce projet.
- Les trois skills modifiées n'ont pas encore servi dans un projet avec ces règles.
- Skill chantier, « Mise en commun » : « règle du `CLAUDE.md` du projet » vise une règle qui vit désormais dans
  `.claude/rules/code.md`. Un mot à changer au prochain chantier qui touche la skill.
- `outils/lecture_projet.py`, limite écrite en tête : un interdit importé par `@`, dans `AGENTS.md` ou dans un sous-dossier n'est
  pas lu. Fiche `defaut` à réserver par la session maître. À y joindre : `"deny": null` dans `settings.json` arrête la lecture par
  une trace Python.
- `CLAUDE.md` de ce dépôt : 1 227 mots (`wc -w`), hors du périmètre ; la même méthode s'y appliquerait.
- `estampiller_modele.py` : `main()` n'a pas de test ; joué à la main au tour 3.
