# 0068 — Vérifieur, CI et sujet dû d'un projet sans `package.json` ni test par module

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `clos 2026-12-18` | 702 | 2271 | `claude-opus-5-5`, `claude-sonnet-5-5` |

Méthode : skill complète

Ouverte le 2026-12-17 depuis registre/0067 (« Tri », « Chantiers », « Tranché ») et E-97, E-98, sur
consigne de la session maître ; menée le même jour en session à part, skill chantier 1.13, branche
`chantier/0068` (worktree du harnais, branche renommée). Outillage seul : aucune règle de méthode ne
change, le compte des cinq chantiers du projet A n'est pas faussé.

## Pourquoi

Le projet C, un outil en `.mjs` sans dépendance, testé par comportement dans des fichiers communs :
- sa CI n'aurait installé aucune version de Node : elle ne le fait que si `package.json` existe ;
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
Structure : critères 6 et 7, relue avec la spec par un sous-agent neuf.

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

Écrite par la session, relue avant l'écriture par un sous-agent neuf (rôle spec, Opus), structure
comprise : 3 points bloquants et 14 à corriger, repris ci-dessous. Structure : découpage proposé gardé ;
brouillon de `modele/verifier` à 493 lignes, 511 sans sortir `fonctions_longues` ; option écartée,
sortir aussi `pyramide` (488) : 5 lignes de plus contre du code hors consigne.

Python 3.8, bibliothèque standard seule ; bash 3.2 ; sorties en UTF-8, fins de ligne `\n` sous Windows
aussi (comparées en octets). Fichier de code : 500 lignes au plus, fonction : 80. Liste des fichiers :
l'index ; contenu : le disque, où tournent les tests ; suivi mais absent : ignoré.

### Point 1 — Node en CI

Fichiers : `modele/.githooks/version_node.py` (créé), `modele/.github/workflows/verifier.yml`,
`outils/test_version_node.py` (créé), `outils/tester_verifier.sh` (K4).

1. `python .githooks/version_node.py`, lancé à la racine, écrit une ligne `version=<texte>` pour
   `$GITHUB_OUTPUT`, et sur la sortie d'erreur d'où elle vient. Fichiers lus : `git ls-files`.
2. Aucun fichier suivi `.js`, `.mjs`, `.cjs`, ni `package.json` à la racine : `version=` vide, même si
   une version est déclarée. Un projet Python seul n'installe rien.
3. Sinon, la première version déclarée à la racine, dans cet ordre : `.nvmrc`, `.node-version`,
   `engines.node` de `package.json`. Commentaires `#`, en fin de ligne compris, et lignes vides
   ignorés ; un « v » initial devant un chiffre retiré ; BOM UTF-8 accepté. Une valeur qui n'est pas
   un texte, ou vide, ne déclare rien : on passe à la suivante. Aucune : `lts/*`.
4. Garde : jamais plus d'une ligne sur la sortie, quel que soit le contenu du projet. Fichier de
   version ou `package.json` illisible, ou version avec un caractère hors de
   `[A-Za-z0-9.*/<>=^~| _-]` : code 1, rien sur la sortie, `::error::` avec le nom du fichier sur la
   sortie d'erreur.
5. `verifier.yml`, les deux jobs : une étape `id: node` lance le script vers `$GITHUB_OUTPUT` après
   setup-python ; setup-node ne joue que si `steps.node.outputs.version != ''`, avec cette version.
   Plus aucun `hashFiles('package.json')` ; les étapes des deux jobs sont identiques jusqu'à
   `./verifier` (banc K4).

### Point 2 — Tests des modules touchés

Fichiers : `modele/.githooks/fonctions_longues.py` (créé, refacto), `modele/.githooks/tests_modules.py`
(créé), `modele/verifier`, `outils/test_tests_modules.py` (créé), `outils/tester_verifier.sh`.

6. Refacto, commit à part : le Python de `fonctions_longues` sort de `modele/verifier` dans son
   fichier, sans changement de comportement. Ensuite, garde : ce fichier absent ou en erreur : ÉCHEC
   qui le nomme.
7. `tests_modules.py` lit sur l'entrée les fichiers touchés, une ligne vide, puis les fichiers de
   test ; il écrit à la fin seulement, un par ligne : chaque test à jouer, une fois ; `!<module>` pour
   un module sans aucun test. Un nom non UTF-8 passe sans erreur (`surrogateescape`).
8. Identité : un test touché se joue ; un fichier touché de `tests/` ou de `.githooks/` qui n'est pas
   un test ne donne rien ; un module avec un ou plusieurs tests à son nom donne ceux-là et eux
   seuls, même si d'autres l'importent, et les imports ne sont pas lus. Même ensemble que l'ancienne
   fonction pour tout nom en lettres, chiffres, `_`, `-` et espace : comparé une fois sur des projets
   tirés au hasard. Pour les autres caractères, l'ancienne se trompait (nom lu comme une expression
   régulière) ; voulu : `src/a.b.mjs` donne `a.b.test.mjs` et non `a_b.test.mjs`, `src/c++.py` donne
   `test_c++.py`, `src/[id].js` donne `[id].test.js`, `src/$lib.js` donne `$lib.test.js`.
   `lister_tests` rend les noms accentués tels quels (`core.quotePath=false`).
9. Module sans test à son nom : les fichiers suivis qui l'importent, puis ceux qui importent
   ceux-là, et ainsi de suite ; arrêt au premier niveau qui contient au moins un fichier de test,
   tous les tests de ce niveau étant rendus. Les fichiers d'aide de `tests/` se traversent. Une
   boucle d'imports finit.
10. JavaScript (`.js .mjs .cjs`) : chemins relatifs de `import … from`, `import "x"`, `import()`,
    `require()`, `export … from` ; sans extension, avec `/index` ; suffixe `?…` ou `#…` retiré. Rien
    d'un commentaire ; une chaîne ou une expression régulière qui contient `//` ou `/*` n'ouvre pas
    de commentaire.
11. Python : `import a.b`, `from a.b import c`, relatifs compris, à toute profondeur, sur plusieurs
    lignes, lus par `ast` depuis les octets (BOM compris). `c` se cherche comme module, sinon `a.b`.
    Le `__init__.py` de chaque paquet parent compte aussi : Python l'exécute.
    Un import absolu se cherche depuis la racine, puis le dossier du fichier, puis tous les fichiers
    suivis dont le chemin finit par ce module, à une frontière de dossier (`src/`, `sys.path`) ;
    jamais ce dernier repli pour un module de la bibliothèque standard (liste de Python 3.10 et
    plus). Un fichier illisible est ignoré, sans rien écrire.
12. `./verifier --rapide` et `--plage` jouent ces tests, une fois chacun, sauf ceux de
    `tests/lents.txt`, annoncés sautés, comme pour un test au nom du module. Plus aucun
    avertissement pour un module ainsi couvert.
13. Aucun test trouvé : une ligne AVERT, « <module> : aucun test à son nom, ni aucun qui l'importe :
    rien ne le teste avant la fusion ».
14. Garde : jamais « aucun test à lancer » quand le choix des tests a échoué. `tests_modules.py`
    absent ou en erreur : ÉCHEC qui le nomme, même sur une branche de chantier (l'outil est cassé,
    pas un test). Python absent : `outil_absent`, une fois. Aucun fichier source touché : Python n'est
    pas lancé pour ce choix.
15. `modele/verifier` : 500 lignes au plus. Choix des tests sur la copie du projet A : 2 s au plus.

### Point 3 — Prochain sujet dû

Fichiers : `modele/outils/prochain_sujet.py` (créé), `modele/verifier`, `outils/test_prochain_sujet.py`
(créé), `outils/tester_verifier.sh`, `global/skills/passation/SKILL.md` (4.12),
`global/skills/ouverture-projet/SKILL.md` (2.1, étape 5.2 seule).

16. `python outils/prochain_sujet.py [SUJETS.md]` écrit la ligne et elle seule, code 0 : `Prochain
    sujet dû : <sujet>, butoir <événement>`, parenthèse finale du sujet retirée.
17. Sujet dû : état `ouvert`, ou `reporté jusqu'à` un événement atteint, dont le déclencheur est
    atteint. Entre plusieurs : le butoir le premier dans « Événements reconnus », puis le premier de
    la carte ; un butoir hors de cette liste vient après les autres.
18. Aucun sujet dû : `Prochain sujet dû : aucun, prochain déclencheur <événement>` : pour chaque sujet
    ouvert ou reporté, le dernier de ses événements non atteints (déclencheur, report), dans
    l'ordre des événements reconnus, un événement hors liste venant après ; puis le
    premier entre les sujets, dans le même ordre. Aucun sujet ouvert ni reporté : `Prochain sujet
    dû : aucun`.
19. Événement atteint : une puce `- <événement> : <AAAA-MM-JJ>…` de « Événements atteints ». Garde :
    jamais atteint sans date (`<AAAA-MM-JJ>` du gabarit). Comparaison sans casse, mise en forme
    Markdown, parenthèse finale, forme des accents ou des espaces, ni différence entre « ' » et « ’ ».
    Colonnes lues par leur nom.
20. Signalé par une ligne sur la sortie d'erreur, code 0 : un déclencheur, un butoir ou un report d'un
    sujet ouvert ou reporté, ni reconnu ni atteint ; une ligne de la carte incomplète ; une puce d'événement sans date valide ; un état inconnu, compté `ouvert`.
    Les états se lisent par leur début (`tranché 2026-12-10`). Fichier absent, carte ou liste des
    événements introuvable : code 2, rien sur la sortie.
21. `--controle PASSATION.md` : fichier ou ligne absents, ou ligne juste (mêmes règles de
    comparaison, parenthèses et point final retirés) : rien, code 0. Fausse : code 1 et une phrase
    avec ce que dit PASSATION.md et ce que donne SUJETS.md. Deux lignes ou plus, hors bloc de code
    (fusion en union) : code 1, une phrase qui le dit.
22. `./verifier` appelle ce contrôle si SUJETS.md et le script existent : toujours en `--fusion` et en
    complet ; en `--rapide` et `--plage`, seulement si SUJETS.md ou PASSATION.md est dans le lot. Il
    lit le disque, comme le contrôle de poids de PASSATION.md. Code
    1 : AVERT avec la phrase. Script en erreur ou Python absent : AVERT « non contrôlé ». Jamais un
    échec ; les signalements du critère 20 n'y sont pas affichés.
23. Rejeu sur les commits du projet C où PASSATION.md ou SUJETS.md change, et sur la tête du projet A :
    sorties relevées, comparées à la ligne écrite.
24. Les deux skills : l'outil s'il existe dans le projet, sa ligne recopiée telle quelle ; sinon la
    règle écrite, inchangée. Contrôle des versions vert.

### Texte

25. CHANGELOG, « À paraître » ; `guide/outillage.md` : les fichiers nouveaux ; `guide/migration.md`,
    « De 4.8 à la version suivante » : une ligne par fichier et trois actions, `M68-1` (CI), `M68-2`
    (vérifieur), `M68-3` (sujet dû), chacune avec sa mesure ; gabarit du journal : les trois à la
    ligne « Migrations comprises à la copie ». `ECHECS.md`, E-97 et E-98 : la réponse. La CI du dépôt
    joue les trois fichiers de tests. M68-1 dit qu'un `engines.node` déjà écrit devient la version
    installée ; M68-2, que le motif des noms de test vit désormais dans `tests_modules.py`.

### Laissé dehors

- Un fichier d'aide modifié dans `tests/` ne joue toujours rien avant la fusion : comportement
  actuel, gardé.
- Un module lancé par une commande, ouvert par une page HTML, ou chargé par un chemin « / », un
  gabarit `${}`, un alias, `new URL(…)` ou un `conftest.py` : pas lu comme un import, l'avertissement
  reste.
- `.ts`, `.jsx`, `.vue` : le filtre des sources de `./verifier` (`py`, `js`, `mjs`) ne change pas.
- Version de Node déclarée par `.tool-versions`, `volta` ou `devEngines` : `lts/*`. Aucun projet suivi
  ne s'en sert.
- Un nom de fichier avec un saut de ligne.
- Une expression régulière en début de ligne, ou après « } », « ) » ou « > », ou un gabarit
  imbriqué, n'est pas reconnue comme telle : un « /* » ou un guillemet en son sein peut masquer
  l'import qui suit. De même une expression régulière de plus de 400 caractères, ou après « < »,
  et une division après un mot-clé pris comme nom (`o.in / 2`).
- `require('..')` vers le `main` d'un `package.json` : seul `index` est essayé.

## Tranché

Questionnaire du 2026-12-17, l'auteur, question par question, chaque recommandation retenue :

1. 2026-12-17, l'auteur (tests d'un module sans test à son nom) : **les plus proches**.
2. 2026-12-17, l'auteur (découpe) : **un seul chantier**, un commit par point.
3. 2026-12-17, l'auteur : spec **validée**, avertissement de `./verifier` sur une ligne « Prochain
   sujet dû » fausse compris.

Décidé par la session, dans la spec : JavaScript et Python tous deux couverts ; l'avertissement ne
sort, en rapide et à l'envoi, que si l'un des deux fichiers est dans le lot : répété à chaque commit
d'une session à part, qui n'a pas le droit d'écrire PASSATION.md, il ne servirait à rien.

## Réalisation

- Tests (Sonnet) : 102 tests Python et 78 contrôles de banc, rouges avant le code par comportement
  absent ; les critères I1, F1 et S1 vont dans `outils/tester_verifier_modules.sh`, le banc existant
  ne tenant plus sous 500 lignes. Code (Sonnet) : aucune remontée au modèle de plan.
- Un test avait mal lu le critère 18 (le sujet au premier butoir, au lieu du premier événement à
  venir) et le code a suivi le test : trouvé par le contrôle au hasard, corrigé par la session, test
  compris, avant la revue. La session a aussi retiré une liste de 297 modules de la bibliothèque
  standard recopiée dans le script (Python la donne depuis la 3.10), et ajouté sept tests : liste
  d'événements sur plusieurs lignes, carte vide, barre échappée, ligne incomplète, `--controle` sans
  fichier, sujets tranchés non signalés, butoir hors liste atteint.

Contrôles au hasard, scripts jetables, résultat attendu calculé sans lire le texte produit :

| Contrôle | Tirages | Écarts |
|---|---|---|
| tests les plus proches, JavaScript et Python, arêtes tirées (critères 8 à 11) | 1 000 projets, 4 756 fichiers touchés | 0 |
| identité avec l'ancienne fonction bash, noms simples (critère 8) | 40 projets, 645 fichiers touchés | 0 |
| ligne « Prochain sujet dû » et son contrôle (critères 16 à 21) | 600 fichiers | 0 |

Durée du choix des tests sur la copie du projet A, 533 fichiers lus, trois modules touchés : 0,44 à
0,48 s (critère 15 : 2 s). `wc -l modele/verifier` : 496.

Rejeu du sujet dû (critère 23), dix commits du projet C : la ligne écrite est juste aux deux premiers,
fausse de `f5215ff` (incrément 1) à `ffce214`, sept commits de suite, et juste au dernier, `72b523d`.
Le contrôle rend 0, 1, puis 0 aux mêmes commits : `./verifier` aurait averti dès l'incrément 1. Projet
A, six derniers commits : ligne juste, trois événements propres au projet signalés hors liste.

## Revue

Tour 1 (sous-agent neuf, Opus), sur la CI verte verifier-depot 50125135336 (`f78f28e`) : NE PASSE
PAS, un bloquant, quatre points à corriger, sept mineurs ; 0 écart du choix des tests sur les projets A et
C, avec un analyseur JavaScript indépendant.
- Bloquant : le texte de migration ne disait pas à un projet qui a adapté son `verifier` de reporter
  le contrôle du sujet dû, ni l'appel de `fonctions_longues`. Corrigé : les sept morceaux nommés, et
  une façon de s'assurer que l'avertissement sort. Rejoué par la session sur une copie du projet C,
  morceau par morceau : `src/boucle.mjs` testé en rapide, ligne fausse signalée, fichier absent nommé ;
  Node y suit `engines.node`, `>=26`, au lieu de `lts/*`.
- Code : import du dossier racine (`require('..')`) ; ligne « Prochain sujet dû » reconnue sous sa mise
  en forme courante (gras, titre, citation, puce), en comparant le texte normalisé ; expressions régulières JavaScript reconnues
  comme des jetons ; carte coupée par une ligne vide ; `package.json` trop profond ; sortie d'erreur en
  UTF-8 ; scripts lancés par `python -I` ; noms accentués dans la pyramide.
- Tests : quinze ajoutés ; 22 cassures jouées par la session, dont toutes celles que le relecteur
  disait non vues et qui comptent : 21 vues, la dernière retire un seul mot d'une liste.
- Contrôles au hasard rejoués après correction, 500 projets de plus avec des expressions régulières
  (2 335 fichiers touchés) : 0 écart.

Tour 2 (autre sous-agent neuf, Opus), sur la CI verte verifier-depot 50131819576 (`e58c75e`) : NE
PASSE PAS, un bloquant, trois points à corriger, six mineurs. Migration rejouée par lui sur le projet
A, dont le `verifier` est très adapté : 0 échec.
- Bloquant, du critère 6 : sous Windows, un projet de 610 fichiers Python dépassait la longueur de la
  ligne de commande ; l'ancien contrôle se taisait, le nouveau échouait. Corrigé à la cause : les noms
  passent par l'entrée standard ; 1 500 fichiers essayés.
- Régressions du tour 1 : un autre tableau de la section « Carte » était lu comme la carte, et une
  division après `++` ou `--` comme une expression régulière. Corrigé à la cause : un tableau se
  reconnaît à son en-tête suivi d'un séparateur, chacun lu par les noms de ses colonnes, hors blocs
  de code ; `++` et `--` ne précèdent plus une expression régulière, `else` et `throw` oui, et sa
  longueur est bornée (temps linéaire).
- Banc S1 rouge sous Windows : le faux script écrivait sans UTF-8 sous `python -I`. Corrigé, et un cas
  ajouté : script qui plante, code 1 sans phrase.
- Mineurs repris : le `__init__.py` des paquets parents compte ; blocs `~~~` ; `__Prochain sujet dû__`.
  Laissé dehors, écrit : `main` de `package.json`, expression régulière après `)`, `}` ou `>`.
- Tests : 132 (`outils/test_fonctions_longues.py` créé) ; 11 cassures des corrections, 11 vues.
  Contrôles au hasard rejoués : 600 projets (2 774 fichiers touchés) et 300 fichiers de sujets, 0 écart ;
  rejeu des deux projets inchangé.
- Essai, projet jetable de 1 500 fichiers Python sous Windows, `CI=true ./verifier --fusion` : 0 échec,
  la fonction de 91 lignes signalée. Banc `tester_verifier_modules.sh` entier sous Windows : 0 échec.

Tour 3 (autre sous-agent neuf, Opus), sur la CI verte verifier-depot 50263120243 (`8d48da7`) : NE
PASSE PAS, deux défauts d'une ligne. Corrections du tour 2 jugées traitées à la cause ; 0 écart du
choix des tests sur les projets A et C avant et après le tour 2 ; 5 cassures sur 7 vues.
- Critère 11 : la remontée des `__init__.py` s'arrêtait au premier dossier sans `__init__.py` ; Python
  exécute pourtant le paquet parent (paquet d'espace de noms intermédiaire). Corrigé : tous les
  dossiers parents. Contrôle au hasard de la session, dossiers avec ou sans `__init__.py` : 300
  projets, 915 `__init__.py` touchés, 0 écart.
- Régression du tour 2 : une ligne vide de tableau (`| | | |`) était lue comme un sujet. Corrigé.
- Mineurs : limites de la reconnaissance des expressions régulières, écrites dans « Laissé dehors ».
- Trois tours atteints (skill chantier, étape 7) : corrections faites par la session, un test chacune,
  134 tests ; la suite est posée à l'auteur.

Tours, tableau ajouté le 2026-12-28 d'après ce texte (registre/0079) :

| Tour | Verdict |
|---|---|
| 1 | NE PASSE PAS |
| 2 | NE PASSE PAS |
| 3 | NE PASSE PAS |

## Clôture

`python -I modele/outils/cout_chantier.py --branche chantier/0068`, relevé avant le commit de
clôture (l'envoi, la CI finale et « prêt » n'y sont pas) :

```
total : 2271 (2270912 tokens : entrée, création de cache, sortie)
cache : 45304 (45304268 tokens lus en cache, hors total)
contexte le plus long : 443 (443343 tokens), session
rôles :
  session : 861 (861226)
  spec : 237 (236811)
  tests : 334 (334067)
  code : 177 (176685)
  revue : 662 (662123)
reprise : 39 % après la coupure du 2026-12-17T18:41:05Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0068, tour 1
modèles :
  claude-haiku-5-5 : 45 (45037), cache 34 (33584)
  claude-opus-5-5 : 1715 (1715123), cache 31269 (31268927)
  claude-sonnet-5-5 : 511 (510752), cache 14002 (14001757)
rôles par modèle :
  session, claude-opus-5-5 : 861 (861226)
  spec, claude-haiku-5-5 : 45 (45037)
  spec, claude-opus-5-5 : 192 (191774)
  tests, claude-sonnet-5-5 : 334 (334067)
  code, claude-sonnet-5-5 : 177 (176685)
  revue, claude-opus-5-5 : 662 (662123)
prix (table du 2026-12-11) :
  claude-haiku-5-5 : 0,01 $
  claude-opus-5-5 : 20,81 $
  claude-sonnet-5-5 : 3,80 $
  total : 24,62 $
prix par rôle :
  session : 12,50 $
  spec : 1,52 $
  tests : 2,70 $
  code : 1,10 $
  revue : 6,80 $
```

2271 / 702 = ×3,24 (`python -c "print(round(2271/702,2))"`). Cause de l'écart : `défaut évitable par le
processus`. Revue 662 pour 120 estimés brut, trois tours : les corrections du tour 1 ont apporté deux
régressions (un second tableau lu comme la carte, une division après `++`), que les contrôles au
hasard de la session ne tiraient pas ; le tour 3 en a trouvé une troisième, de la même famille que le
critère 11. Session 856 pour 140, et tests 334 pour 110 : contrôles au hasard, rejeux et projet
d'essai de 1 500 fichiers, absents de l'estimation (E-102). Coupure par la limite d'usage le
2026-12-17 (E-100, E-101) : 39 % du coût après la reprise. La convention demande une fiche `defaut` :
numéro à réserver par la session maître ; E-102 en couvre une partie.

Remontées au modèle de plan : 1, au retour du code (critère 18, test et code faux ensemble, tranché
par la spec). Petites corrections de revue par la session, sans sous-agent. Questionnaires : deux
(spec ; quatrième tour de revue : « Clôturer »).

Décisions prises hors spec : liste de la bibliothèque standard lue dans Python, plus recopiée ; scripts
lancés par `python -I` ; `__init__.py` des paquets parents comptés ; tableaux de la carte reconnus
par leur en-tête ; `pyramide` lit aussi les noms accentués.
Écart médian recalculé, `python -I modele/outils/cout_chantier.py --ecart registre`, 0068 comprise
(retenus : 0049 ×2,91, 0056 ×5,10, 0060 ×1,20, 0062 ×0,79, 0068 ×3,24) : ×2,91, contre ×1,21 à
l'ouverture.

Bilan : 134 tests Python (`outils/test_version_node.py`, `test_tests_modules.py`,
`test_prochain_sujet.py`, `test_fonctions_longues.py`), 79 contrôles du banc
`outils/tester_verifier_modules.sh`, K4 complété ; trois tours de revue ; CI verifier-depot verte à
chaque tour.

## Reste

- Action `M68-1` : la version de Node installée n'a été vérifiée qu'à la lecture du code de
  actions/setup-node v5 ; la mesure attendue en retour (journal de l'étape « Version de Node » à la
  première CI d'un projet) la confirmera. Au projet C, `engines.node` vaut `>=26` : sa prochaine CI
  installera une version qui le satisfait, au lieu de `lts/*`.
- Actions `M68-2` et `M68-3` à noter par les projets A et C à leur prochain relais ; le projet A garde
  71 modules sans test que rien n'importe (écrans ouverts par une page) : l'avertissement y reste.
- `./verifier --fusion` lance plusieurs processus par fichier suivi (poids, taille, secrets) : 1 510 s
  sous Windows pour un projet jetable de 1 500 fichiers. Défaut ancien, hors de ce chantier : à
  mesurer sur un vrai projet avant d'ouvrir une fiche.
- `modele/verifier` est à 496 lignes, `modele/.githooks/lancer_tests.py` à 500 : le prochain ajout
  sort `pyramide` (option chiffrée au regard neuf : 488).
- Fiche `defaut` de la cause de l'écart : numéro à réserver par la session maître.
- Limites écrites dans « Laissé dehors » : expressions régulières JavaScript après `)`, `}`, `<`,
  `>`, ou longues ; `main` de `package.json` ; `conftest.py`.
