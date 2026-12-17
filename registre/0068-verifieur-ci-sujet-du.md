# 0068 — Vérifieur, CI et sujet dû d'un projet sans `package.json` ni test par module

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `en cours` | 702 | | `claude-opus-5-5`, `claude-sonnet-5-5` |

Ouverte le 2026-12-17 depuis registre/0067 (« Tri », « Chantiers », « Tranché ») et E-97, E-98, sur
consigne de la session maître ; menée le même jour en session à part, skill chantier 1.13, branche
`chantier/0068` (worktree du harnais, branche renommée). Outillage seul : aucune règle de méthode ne
change, le compte des cinq chantiers du projet A n'est pas faussé.

## Pourquoi

Le projet C, un outil en `.mjs` sans dépendance, testé par comportement dans des fichiers communs :
- sa CI n'aurait pas eu Node, installé seulement si `package.json` existe ;
- jusqu'à 14 avertissements « aucun test à son nom » par passage, et les tests de ces modules ne
  se jouaient ni au commit ni à l'envoi ;
- la ligne « Prochain sujet dû » est restée fausse de l'incrément 1 à la fin : la skill décrit le
  calcul, l'agent l'a fait de mémoire.

## But

- Node est en CI dès que le projet a du JavaScript, à la version qu'il déclare s'il en déclare une ;
- un module sans test à son nom est testé, au commit et à l'envoi, par les tests qui l'importent ;
- la ligne « Prochain sujet dû » sort d'un script ;
- rien ne change pour un module qui a un test à son nom, ni pour un projet Python seul.

## Lancement

Écart médian, `python modele/outils/cout_chantier.py --ecart registre` (2026-12-17) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0048, clos 2026-12-09 : cout_estime 250, cout_reel 303, ×1,21
  0049, clos 2026-12-09 : cout_estime 555, cout_reel 1613, ×2,91
  0056, clos 2026-12-10 : cout_estime 60, cout_reel 306, ×5,10
  0060, clos 2026-12-17 : cout_estime 978, cout_reel 1169, ×1,20
  0062, clos 2026-12-17 : cout_estime 1685, cout_reel 1328, ×0,79
médiane : ×1,21
```

Estimation brute, par rôle : session 140 ; regard neuf et spec 60 ; tests 110 ; code 90 ; revue
120 ; corrections 30 ; texte 30. Somme 580, × 1,21 = 702.

Découpe : trois mécanismes (CI, vérifieur, script et skills). Recommandé : garder entier, un commit
par point ; chacun est petit, et une seule revue suffit. Posé au questionnaire.

Idées : pas de backlog dans ce dépôt. Lignes « remplacer » du registre pour ces fichiers
(`grep -n remplacer registre/0*.md`, filtré sur `verifier|lancer_tests|verifier.yml|SUJETS`) : une,
registre/0032:606, sans rapport avec une copie.

Architecte : appelée, deux cas : aucun fichier de blocs ; `modele/verifier` est à 500 lignes pour un
plafond de 500 (`wc -l`), marge 0. `modele/.githooks/lancer_tests.py`, à 500 aussi, n'est pas touché.
Plan des structures au point 2 ci-dessous, relu avec la spec par un sous-agent neuf.

État de référence, sur `137bdd3` : `bash outils/tester_verifier.sh bash` : 66 OK, 0 échec, 2 min 12 s
sur le poste ; `python -m unittest outils/test_lancer_tests.py outils/test_lancer_tests_etapes.py` :
`Ran 45 tests`, `OK (skipped=3)` ; `python .githooks/garde_publication.py --disque` : code 0.

## Ce qui existe déjà

| Besoin | Candidat | Constat | Suite |
|---|---|---|---|
| Lire la version de Node déclarée | `node-version-file` de actions/setup-node v5 ([`src/main.ts`, `src/util.ts`](https://github.com/actions/setup-node/tree/v5/src)) | un seul fichier à la fois ; fichier absent : échec ; `package.json` sans version : avertissement, aucune installation, le Node de la machine ; `devEngines` jamais lu | ne suffit pas : un script choisit la version, setup-node l'installe |
| Savoir si le projet a du JavaScript | `hashFiles` | plusieurs motifs, vide si rien ; ne lit pas un contenu | ne suffit pas pour la version |
| Tests qui importent un module, JavaScript | `jest --findRelatedTests`, `vitest related` | liés à leur lanceur ; le modèle lance `node --test`, qui n'a pas d'équivalent | non retenu |
| Tests qui importent un module, Python | pytest-testmon, pytest-picked | testmon : une base locale, remplie par une exécution complète ; picked : les tests modifiés seuls ; une dépendance de plus | non retenu |
| Lire les imports | `imports.py` de la skill architecte | vit hors du projet, la CI ne l'a pas ; Python cherché depuis la racine et le dossier du fichier seulement | motifs JavaScript repris ; Python lu par `ast` |
| Sujet dû | aucun : format propre au modèle | | script écrit ici |

Deux copies des motifs JavaScript (skill architecte et modèle) : elles ne se partagent pas, l'une
se copie dans les projets, l'autre reste sur le poste.

## Mesure : quels tests jouer pour un module sans test à son nom

Relevé le 2026-12-17 sur une copie de ce qui est suivi par git (`git archive`), projet A à `d92177d`,
projet C à `72b523d`, par un script jetable ; chaque fichier de test lancé seul par `node --test`.

| Option | C : modules couverts | C : tests, durée au plus | A : modules couverts | A : tests au plus | A : durée au plus |
|---|---|---|---|---|---|
| imports directs | 5 sur 14 | 1 ; 0,1 s | 12 sur 93 | 11 | 7,8 s |
| **les plus proches** : remonter les imports, s'arrêter au premier niveau qui a des tests | 10 sur 14 | 3 ; 0,4 s | 22 sur 93 | 17 | 10,1 s |
| toute la chaîne | 10 sur 14 | 3 ; 0,4 s | 22 sur 93 | 69 | 48,5 s |

- Les imports directs laissent sans test la moitié des modules du projet C : ses tests passent par
  un fichier d'aide de `tests/`, ou par un module voisin.
- Toute la chaîne dépasse seule le budget du commit (20 s) au projet A.
- Les plus proches couvrent autant que la chaîne. Au projet A, 145 modules sur 238 ont un test à leur
  nom : rien ne change pour eux. Passages `--rapide` du projet A, `vibe-mesures.tsv` : 613, médiane 4 s.

Retenu : **les plus proches**. Les modules encore sans test (lancés par une commande ou ouverts par
un navigateur) gardent l'avertissement, qui dit désormais ce qui est vrai.

## Spec

Python 3.8, bibliothèque standard seule ; bash 3.2 ; sorties en UTF-8, fins de ligne `\n` sous
Windows aussi. Fichier de code : 500 lignes au plus, fonction : 80.

### Point 1 — Node en CI

Fichiers : `modele/.github/version_node.py` (créé), `modele/.github/workflows/verifier.yml`,
`outils/test_version_node.py` (créé).

1. `python .github/version_node.py`, lancé à la racine, écrit une ligne `version=<texte>` pour
   `$GITHUB_OUTPUT`, et sur la sortie d'erreur d'où elle vient. Fichiers lus : `git ls-files`.
2. Aucun fichier suivi `.js`, `.mjs`, `.cjs`, ni `package.json` à la racine : `version=` vide, même si
   une version est déclarée. Un projet Python seul n'installe rien.
3. Sinon, la première version déclarée à la racine, dans cet ordre : `.nvmrc`, `.node-version`,
   `.tool-versions` (ligne `nodejs` ou `node`), puis dans `package.json` : `volta.node`,
   `devEngines.runtime` (objet ou liste, `name` à `node`), `engines.node`. Commentaires `#` et lignes
   vides ignorés ; un « v » initial devant un chiffre retiré. Aucune : `lts/*`.
4. Garde : jamais plus d'une ligne sur la sortie, quel que soit le contenu du projet. `package.json`
   illisible, ou version avec un caractère hors de `[A-Za-z0-9.*/<>=^~| _-]` : code 1, rien sur la
   sortie, `::error::` sur la sortie d'erreur avec le nom du fichier.
5. `verifier.yml`, les deux jobs : une étape `id: node` lance le script vers `$GITHUB_OUTPUT` après
   setup-python ; setup-node ne joue que si `steps.node.outputs.version != ''`, avec cette version.
   Plus aucun `hashFiles('package.json')`. Les deux jobs ont les mêmes étapes d'installation.

### Point 2 — Tests des modules touchés

Fichiers : `modele/.githooks/fonctions_longues.py` (créé, refacto), `modele/.githooks/tests_modules.py`
(créé), `modele/verifier`, `outils/test_tests_modules.py` (créé), `outils/tester_verifier.sh`.

6. Refacto, commit à part : le Python de `fonctions_longues` sort de `modele/verifier` dans son
   fichier, sans changement de comportement.
7. `tests_modules.py` lit sur l'entrée les fichiers touchés, une ligne vide, puis les fichiers de
   test ; il écrit, un par ligne : chaque test à jouer ; `!<module>` pour un module sans aucun test.
8. Identité : un test touché se joue ; un fichier touché de `tests/` ou de `.githooks/` qui n'est pas
   un test ne donne rien ; un module avec un ou plusieurs tests à son nom donne ceux-là et eux
   seuls, même si d'autres l'importent. Même sortie que l'ancienne fonction dans tous ces cas,
   comparée sur des projets tirés au hasard ; les imports ne sont alors pas lus.
9. Module sans test à son nom : les fichiers suivis qui l'importent, puis ceux qui importent
   ceux-là, et ainsi de suite ; arrêt au premier niveau qui contient au moins un fichier de test,
   tous les tests de ce niveau étant rendus. Les fichiers d'aide de `tests/` se traversent. Une
   boucle d'imports finit.
10. JavaScript (`.js .mjs .cjs .jsx .ts .tsx`) : chemins relatifs de `import … from`, `import "x"`,
    `import()`, `require()`, `export … from` ; sans extension, avec `/index`, et « .js » pour un
    « .ts ». Rien d'un commentaire.
11. Python : `import a.b`, `from a.b import c`, relatifs compris, à toute profondeur, sur plusieurs
    lignes, lus par `ast`. Un import absolu se cherche depuis la racine, puis le dossier du fichier,
    puis tout fichier suivi dont le chemin finit par ce module (`src/`, `sys.path`) ; un fichier
    illisible est ignoré.
12. `./verifier --rapide` et `--plage` jouent ces tests, une fois chacun, sauf ceux de
    `tests/lents.txt`, annoncés sautés. Plus aucun avertissement pour un module ainsi couvert.
13. Aucun test trouvé : une ligne AVERT, « <module> : aucun test à son nom, ni aucun qui l'importe :
    rien ne le teste avant la fusion ».
14. Garde : jamais « aucun test à lancer » quand le choix des tests a échoué. `tests_modules.py`
    absent ou en erreur : ÉCHEC qui nomme le fichier ; Python absent : `outil_absent`, comme avant.
    Aucun fichier source touché : Python n'est pas lancé pour ce choix.
15. `modele/verifier` : 500 lignes au plus. Durée du choix sur la copie du projet A, relevée.

### Point 3 — Prochain sujet dû

Fichiers : `modele/outils/prochain_sujet.py` (créé), `modele/verifier`, `outils/test_prochain_sujet.py`
(créé), `outils/tester_verifier.sh`, `global/skills/passation/SKILL.md` (4.12),
`global/skills/ouverture-projet/SKILL.md` (2.1, étape 5.2 seule).

16. `python outils/prochain_sujet.py [SUJETS.md]` écrit la ligne et elle seule, code 0 : `Prochain
    sujet dû : <sujet>, butoir <événement>`, parenthèse finale du sujet retirée.
17. Sujet dû : état `ouvert`, ou `reporté jusqu'à` un événement atteint, dont le déclencheur est
    atteint. Entre plusieurs : le butoir le premier dans « Événements reconnus », puis le premier de
    la carte ; un butoir hors de cette liste vient après les autres.
18. Aucun sujet dû : `Prochain sujet dû : aucun, prochain déclencheur <événement>`, le premier
    événement non atteint, dans le même ordre, qu'attend un sujet ouvert ou reporté (l'événement du
    report s'il n'est pas atteint, sinon le déclencheur). Aucun sujet ouvert ni reporté :
    `Prochain sujet dû : aucun`.
19. Événement atteint : une puce `- <événement> : <AAAA-MM-JJ>…` de « Événements atteints ». Garde :
    jamais atteint sans date (`<AAAA-MM-JJ>` du gabarit). Comparaison sans casse, mise en forme
    Markdown, parenthèse finale, ni différence entre « ' » et « ’ ». Colonnes lues par leur nom.
20. Un déclencheur, un butoir ou un report hors des listes du fichier (reconnus, atteints, événements
    propres en gras), un état inconnu : une ligne sur la sortie d'erreur, code 0. Fichier absent,
    carte ou liste des événements introuvable : code 2, rien sur la sortie.
21. `--controle PASSATION.md` : fichier ou ligne absents, ou ligne juste (mêmes règles de
    comparaison, parenthèses et point final retirés) : rien, code 0. Fausse : code 1 et une phrase
    avec ce que dit PASSATION.md et ce que donne SUJETS.md.
22. `./verifier` appelle ce contrôle si SUJETS.md et le script existent : toujours en `--fusion` et en
    complet ; en `--rapide` et `--plage`, seulement si SUJETS.md ou PASSATION.md est dans le lot. Une
    ligne fausse : AVERT, jamais un échec. Script en erreur : AVERT qui le dit.
23. Rejeu sur les commits du projet C où PASSATION.md ou SUJETS.md change, et sur la tête du projet A :
    sorties relevées, comparées à la ligne écrite.
24. Les deux skills : l'outil s'il existe dans le projet, sa ligne recopiée telle quelle ; sinon la
    règle écrite, inchangée. Contrôle des versions vert.

### Texte

25. CHANGELOG, « À paraître » ; `guide/outillage.md` : les fichiers nouveaux ; `guide/migration.md`,
    « De 4.8 à la version suivante » : une ligne par fichier et trois actions, `M68-1` (CI), `M68-2`
    (vérifieur), `M68-3` (sujet dû), chacune avec sa mesure ; gabarit du journal : les trois à la
    ligne « Migrations comprises à la copie ». `ECHECS.md`, E-97 et E-98 : la réponse. La CI du dépôt
    joue les trois fichiers de tests.

### Laissé dehors

- Un fichier d'aide modifié dans `tests/` ne joue toujours rien avant la fusion : comportement
  actuel, gardé.
- Un module lancé par une commande, ouvert par une page HTML ou chargé par un chemin « / » : pas un
  import, l'avertissement reste.

## Tranché

Décidé par la session, sur la mesure, à confirmer au questionnaire :
- les tests les plus proches, JavaScript et Python tous deux couverts ;
- `./verifier` avertit d'une ligne « Prochain sujet dû » fausse, seulement quand l'un des deux
  fichiers est dans le lot en rapide et à l'envoi : un avertissement répété à chaque commit d'une
  session à part, qui n'a pas le droit d'écrire PASSATION.md, ne servirait à rien.
