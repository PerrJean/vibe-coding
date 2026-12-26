# 0049 — Architecte : l'existant, l'audit, le poids

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-09` | 555 | 1613 | `claude-opus-5-5` |

Méthode : skill complète

Ouverte le 2026-12-09 par une session à part, sur consigne de la session maître, au tri de
registre/0050 (« Chantiers »). Reprend les points 2 et 3 de registre/0047, remplacée. Échecs :
E-87, E-88, E-89. Branche `chantier/0049`.

Écart médian, `python -I modele/outils/cout_chantier.py --ecart registre` (2026-12-09) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0025, clos 2026-12-08 : cout_estime 50, cout_reel 668, ×13,36
  0037, clos 2026-12-08 : cout_estime 802, cout_reel 180, ×0,22
  0038, clos 2026-12-08 : cout_estime 855, cout_reel 464, ×0,54
  0039, clos 2026-12-08 : cout_estime 543, cout_reel 403, ×0,74
  0046, clos 2026-12-09 : cout_estime 352, cout_reel 732, ×2,08
médiane : ×0,74
chantiers clos écartés :
  0006, clos 2026-11-27 : non recomptée
  0018, clos 2026-12-08 : partielle
  0042, clos 2026-12-09 : partielle
  0043, clos 2026-12-09 : partielle
  0044, clos 2026-12-09 : partielle
```

Estimation brute, point par point : confrontation à l'existant et son tableau 120 ; tests des
outils 150 ; code des outils 250 ; texte des skills architecte et construire-ecran 80 ; revue
150. Somme 750, × 0,74 = 555 (`python -c "print(round(750*0.74))"`).

Découpe : le chantier touche deux mécanismes (les outils de la carte, le texte de deux skills).
Pas de découpe proposée : la consigne le donne entier.

Idées : ce dépôt ne tient pas de backlog ; rien à relever.

Architecte, `python global/skills/architecte/outils/carte.py --racine . --plafond-lignes 500`
(extrait) :

```
Carte de structure : 157 fichier(s) lus par git ls-files.
10 bloc(s), plafond par fichier : 500 lignes, seuil d'alerte : 80 %.
Aucun fichier de blocs : un bloc par dossier de premier niveau. [...]
  global     sans budget     -       43           4999             306439  global/skills/architecte/outils/carte.py (496 l., 99 %)
```

`wc -l global/skills/architecte/outils/*.py` : `carte.py` 496, `imports.py` 131. Bloc `global`
sans budget : il ne compte que par le plafond de 500 lignes par fichier. Marge de `carte.py` :
4 lignes ; ajout estimé : 150 à 250 lignes. Architecte : appelée, deux cas : la carte n'a aucun
fichier de blocs, et l'ajout estimé dépasse la moitié de la marge d'un fichier touché face au
plafond par fichier. Prévision : voir « Prévoir ».

État de référence (worktree, 2026-12-09) : `python -m unittest discover -s
global/skills/architecte/evals` : `Ran 50 tests in 4.786s`, `OK (skipped=3)` ;
`python .githooks/garde_publication.py --disque` : code 0. Le dépôt n'a pas d'autre
vérification rapide.

## Ce qui existe déjà (skill chercher-l-existant 1.1)

Besoin : mesurer les blocs d'un projet face à leurs budgets (poids servi par écran, lignes, sens
des dépendances, doublons, taille des fonctions) et en tirer des options de structure ; banal
pour chaque mesure prise seule, propre à la méthode pour leur réunion dans une carte et son
arbitrage. Relevé le 2026-12-09 par un sous-agent de recherche ; sources : registre npm
(`registry.npmjs.org`, `api.npmjs.org/downloads`, semaine du 2026-12-01), PyPI et pypistats,
API GitHub (étoiles, dernier commit), OSV (`api.osv.dev`, aucune faille directe pour tous les
paquets interrogés ; transitives et Snyk non vérifiées).

| Fonction | Candidat | Version (date) | Adoption | Licence / dép. directes | Exécution | Ce qui compte ici |
|---|---|---|---|---|---|---|
| Poids | size-limit + @size-limit/file | 14.3.0 (2026-10-22) | 2 527 268 /sem. | MIT / 2 | Node ≥ 22 | Compresse fichier par fichier puis additionne (`packages/file/index.js`) ; brotli par défaut, `gzip: true` ; ne suit pas les imports sans greffon de bundler |
| Poids | bundlewatch | 1.2.0 (2026-11-05) | 153 961 /sem. | MIT / 2 | Node ≥ 22.17 | Limite par fichier, gzip par défaut ; imports non suivis |
| Poids | bundlesize | 0.18.2 (2024-03-15) | 67 912 /sem. | MIT / 10 | Node | Une ligne par fichier ; aucune version depuis 2024-03, peu maintenu (lecture, pas statut) |
| Sens | dependency-cruiser | 18.9.1 (2026-12-08) | 11 022 869 /sem. | MIT / 18 | Node ≥ 22 | Règles `forbidden`/`allowed` ; imports de type et JSDoc filtrables (`detectJSDocImports`) ; import maps : non trouvé ; `-T json` |
| Sens | madge | 8.0.0 (2024-08-05) | 4 334 685 /sem. | MIT / 12 | Node ≥ 18 | Graphe et cycles seulement, pas de règles |
| Sens | import-linter | 2.17 (2026-11-18) | 10 681 874 /sem. | BSD-2 / 3 | Python ≥ 3.11, pip | Contrats `forbidden`, `layers` ; Python seul |
| Doublons | jscpd 5 | 5.4.3 (2026-11-08) | 7 317 326 /sem. npm, 51 030 PyPI | MIT / 0 | Moteur Rust, aussi par pip | `--min-lines`, `--ignore`, 224 formats, JSON ; limite de paires : non trouvé |
| Doublons | pylint R0801 | 4.1.5 (2026-11-29) | non relevé | GPL-2.0+ / 11 | Python ≥ 3.10 | Python seul |
| Fonctions | ESLint `max-lines-per-function`, `max-lines` | 10.16.0 (2026-11-27) | 225 247 038 /sem. | MIT | Node | Lignes par fonction et par fichier |
| Fonctions | lizard | 1.26.1 (2026-11-16) | 795 211 /sem. | MIT (PyPI) / 2 | Python ≥ 3.8, pip | Longueur, NLOC, complexité par fonction, JS, TS, Python ; JSON : non trouvé |
| Méthode | mattpocock/skills, `improve-codebase-architecture` | dépôt public, MIT | non relevé | — | skill d'agent | Audit : hotspots par `git log`, sous-agent neuf, une fiche par candidat (fichiers, problème, solution, bénéfices, force « Strong / Worth exploring / Speculative ») |
| Méthode | anthropics/skills, obra/superpowers | — | — | — | skills d'agent | Aucune skill d'architecture ; `writing-plans` : une responsabilité par fichier |
| Méthode | Hotspots (CodeScene, code-maat) | — | — | code-maat GPL-3.0 | Java | Fréquence de modification (`git log`) croisée avec la taille ou la santé du fichier, pour classer une dette |

Face à l'étalon, l'audit libre du projet A (166 milliers de tokens contre 362 avec la skill,
registre/0050) et ses cinq écarts :

| Écart vu par l'audit libre seul | Outil qui l'aurait vu | Dans la carte 1.0 |
|---|---|---|
| 43 lignes recopiées | jscpd, ou les doublons de la carte filtrés par bloc | noyé sous les tests et les maquettes |
| Icônes à 16 % de chaque écran | aucun : demande le poids servi par écran, socle suivi, part de chaque fichier | poids concaténé, socle non compté (E-87) |
| Horloge implicite, valeur recopiée, option pour un seul test | aucun outil : une grille de lecture | aucune grille |

Lecture : aucun outil ne suit les modules natifs et les import maps pour sommer le poids servi
d'un écran ; size-limit confirme la règle de mesure (compression fichier par fichier). Le sens
des dépendances et les doublons ont des outils reconnus, Node ou pip. Trois écarts sur cinq
relèvent d'une grille de lecture, pas d'un outil. Le surcoût de l'audit avec la skill tient à sa
voie « prévoir, décider, regard neuf par décision », faite pour un chantier.

## Prévoir (skill architecte, section 3)

Fichiers du bloc `global` touchés : `outils/carte.py` (496 lignes), `outils/imports.py` (131),
`evals/test_carte*.py`, `SKILL.md` des skills architecte et construire-ecran. Ajout estimé, à
partir des fonctions comparables de `carte.py` (`ast`, longueurs relevées : `parcourir` 20,
`doublons` 20, `charger_blocs` 21) : poids servi par entrée 70 lignes, plafonds par extension et
par bloc 30, filtres des doublons 20, modifications par `git log` 40 ; `imports.py` : commentaires
et imports de type 30, import maps et scripts de module en ligne 50. Prévu sans découpe :
`carte.py` 496 + 160 = 656 lignes, 131 % du plafond de 500 ; `imports.py` 211, 42 %. Décision
ouverte, voir le questionnaire.

| Option | `carte.py` prévu | Fichiers créés | Effet visible |
|---|---|---|---|
| A. Sortir le rendu texte (`rendu.py`, 79 lignes aujourd'hui) | ≈ 577, 115 % | 1 | aucun |
| B. Sortir le rendu, la lecture des fichiers (`fichiers.py`, 82) et les doublons (`doublons.py`, 31) ; le poids servi dans `poids.py` | ≈ 330, 66 % | 4 | aucun |
| C. Relever le plafond du dépôt | 656, sous un plafond relevé | 0 | contraire au `CLAUDE.md` du dépôt |

Recommandation : B.

## Discipline d'entrée

Les cinq réponses de `DISCIPLINE-DES-REGLES.md` pour les règles nouvelles de la skill
architecte 1.1 (grille d'audit, arbitrage des refactos, contrôle du projet qui fait foi) et le
déclencheur de construire-ecran 1.4.

1. **Échec évité** : E-87 (poids faux), E-88 (audit plus cher et moins complet), E-89 (dette de
   refacto jamais arbitrée), vécus au projet A, registre/0050 ; K-11 (registre/0030, 0032) pour
   construire-ecran.
2. **Pourquoi pas plus léger** : chaque mesure passe par un script (`carte.py`) ou par le
   contrôle du projet ; seuls la grille de lecture (trois écarts sur cinq ne relèvent d'aucun
   outil, voir le tableau de l'existant) et le choix d'une issue restent écrits.
3. **Pour qui, dans quel contexte** : avancé, projet à plafonds, sessions parallèles, passation
   de vague. Lieu : la skill, lue à la demande ; aucun mot ajouté à un `CLAUDE.md`.
4. **Un seul endroit** : les quatre cas d'appel vivent dans la skill chantier (étape 1) ;
   architecte et construire-ecran y renvoient. La notation et le butoir d'une refacto restent à la
   skill backlog du projet ; la méthode de refacto au fil des chantiers, à la skill chantier
   (registre/0048).
5. **Forme** : à l'impératif, sans justification dans la skill.

Statut : **hypothèse**, à l'essai ; mesure au projet A (registre/0030, « À tester »).

## Spec

Fichiers : `global/skills/architecte/outils/carte.py` (arguments, blocs, assemblage, `main`), et,
créés à côté, `fichiers.py` (lecture git et disque, `lire`, le `git log` de `--depuis`),
`doublons.py`, `poids.py` (poids servi), `rendu.py` (sortie texte) ; `outils/imports.py`
modifié ; `global/skills/architecte/evals/test_carte*.py` (`unittest`, projets jetables) ;
`global/skills/architecte/SKILL.md` (`Version 1.1`) ; `global/skills/construire-ecran/SKILL.md`
(`Version 1.4`). Hors spec, une ligne chacun : `CHANGELOG.md` (« À paraître ») ;
`guide/migration.md` (« De 4.7 à la version suivante (à paraître) » : un `blocs.json` à budget
gzip voit sa mesure changer ; déclarer `entree` ; des lignes « hors du sens déclaré » peuvent
apparaître, par les import maps, ou disparaître, par les commentaires) ; registre/0030, « À tester » : essai comparé
du projet A, « en partie ». Python 3, bibliothèque standard seule, 500 lignes au plus par
fichier, 80 par fonction.

Usage : `python carte.py [--racine DIR] [--blocs FICHIER] [--plafond-lignes N] [--seuil P]
[--paires N] [--doublons-blocs A,B] [--depuis AAAA-MM-JJ] [--json]`. Options de 0030 inchangées.
Toute erreur d'usage ci-dessous : code 2, message sur stderr. Champs ajoutés au fichier des blocs :
`{"plafond_lignes": {".js": 400, ".css": null}, "blocs": [{"nom": "accueil", "chemins":
["app/accueil/**"], "octets": 60000, "compression": "gzip", "entree": "app/accueil/index.html",
"plafond_lignes": 300, "doublons": false}]}`.

Les critères 1 à 10 de registre/0030 restent, sauf 2 (compression), remplacé par 12 ; 9 et 10
sont complétés par 21 et 22.

Critères d'acceptation, outils :

11. **Découpe** : les six modules ci-dessus ; aucun n'importe `carte.py`, `rendu.py` n'importe
    aucun module local. À la livraison, chaque fichier tient en 400 lignes au plus (80 % du
    plafond, `wc -l`), chaque fonction en 80 (relevé par `ast`). Les 50 tests existants passent
    sans retouche, sauf ceux qui figent la compression concaténée (aujourd'hui
    `test_compression_gzip` seul), révisés selon 12. Les en-têtes de `carte.py` et `imports.py`
    décrivent chaque option, champ et règle ajoutés.
12. **Compression par fichier** : avec `"compression": "gzip"`, octets d'un ensemble de fichiers
    = somme, fichier par fichier, de `len(gzip.compress(contenu, compresslevel=9, mtime=0))` ;
    un fichier vide compte 0 ; un binaire se compresse comme les autres. Test : égalité exacte.
13. **Entrée, validation** : `entree` est une chaîne, chemin relatif en « / », d'un fichier lu par
    la carte et rangé dans ce bloc (critère 1 de 0030). Absent de la liste, rangé dans un autre
    bloc, type faux : code 2.
14. **Poids servi** : l'ensemble servi part de l'entrée et ajoute de proche en proche chaque
    cible d'import (critères 7 de 0030, 16 et 17) d'un fichier déjà dedans, quel que soit son bloc,
    hors carte compris ; chaque fichier compte une fois, cycles compris. Un HTML atteint par un
    import n'est ni compté ni suivi (un `<a href>` vers une autre page). `import(…)` compte comme
    un import statique. Taille selon 12 si le bloc est `gzip`, sinon brute. Le socle : les
    fichiers de l'ensemble hors du bloc. Le budget `octets` du bloc se confronte au poids servi
    (état, %, plus proches) ; le budget `lignes` reste sur les fichiers du bloc. Test : entrée
    HTML, chaîne de trois imports dont deux dans un autre bloc, un cycle, un lien vers une autre
    page ; somme exacte.
15. **Sortie du poids servi** : section « Poids servi, par entrée : », une ligne par bloc à
    entrée : octets servis (« gz » si compressés), nombre de fichiers, part du socle, les trois
    fichiers les plus lourds (octets décroissants, puis chemin) avec leur part. Pourcentages
    entiers arrondis vers le bas, comme le reste de la carte ; poids servi nul : 0 %. Au tableau
    des blocs, la colonne octets d'un bloc à entrée montre le poids servi, suivi de « servi ».
    JSON, pour ces blocs seuls : `entree`, `servi` (`octets`, `fichiers`, `socle_pct`, `lourds` :
    `chemin`, `octets`, `pct`) ; `octets` du bloc reste la somme de ses propres fichiers.
16. **Import maps** : dans un HTML, `<script type="importmap">` se lit en JSON, clé `imports`
    seule (`scopes` ignoré) ; JSON illisible : ignoré, code 0. Clé exacte, ou préfixe finissant
    par « / » dont la cible finit par « / » (sinon l'entrée est ignorée) ; l'exacte avant le
    préfixe, le plus long préfixe d'abord. Cible « ./ » ou « ../ » : relative au dossier du HTML ;
    « / » : à la racine ; à schéma, « // » ou autre forme : ignorée. Les cartes de tous les HTML
    du projet se réunissent, par ordre de chemin ; pour une clé, la première l'emporte. Elles
    résolvent les spécificateurs nus (ni « ./ », ni « ../ », ni « / ») des JS, puis la cible
    passe par les suffixes d'un import relatif ; un spécificateur nu sans clé reste ignoré. Un
    `<script type="module">` sans `src` s'analyse comme du JS, relatif au dossier du HTML, aux
    numéros de ligne du HTML ; un script classique en ligne ne s'analyse pas. Ce qui est entre
    `<!--` et `-->` ne compte pas : liens, cartes, scripts.
17. **Commentaires et types** : en JS, rien d'un `//` à la fin de sa ligne ni d'un `/* … */`
    (JSDoc compris : `{import('./x.js').T}`, `@import`) n'est un import ; `'`, `"` et `` ` ``
    délimitent des chaînes où `//` et `/*` n'ouvrent rien (`"https://x"`). Un commentaire retiré
    garde ses sauts de ligne : numéros inchangés. `import type … from` et `export type … from`
    sont ignorés ; `import { type A } from` compte. Limite écrite dans l'en-tête : une expression
    régulière littérale n'est pas reconnue.
18. **Plafonds** : `plafond_lignes` de tête : entier positif, null, ou objet extension (« . »
    suivi d'au moins un caractère, comparée en minuscules au dernier suffixe) → entier positif ou
    null. De bloc : entier positif ou null. Plafond d'un fichier : celui de son bloc si le champ
    est présent (null : non confronté), sinon `--plafond-lignes`, sinon celui de tête (objet :
    la valeur de son extension ; absente ou null : non confronté). Hors carte : option, puis tête.
    Un binaire n'est jamais confronté. Booléen, chaîne, décimal, 0, négatif, objet de bloc, clé
    sans « . » : code 2. « Plus gros fichier » d'un bloc : le plus fort pourcentage de son propre
    plafond (puis lignes, puis chemin) ; aucun confronté : le plus de lignes, sans %. Un plafond
    entier unique rend le même résultat qu'en 1.0. Plus proches : chaque fichier face au sien.
    JSON `plafond_lignes` : l'option si donnée, sinon la tête telle que déclarée. En-tête du texte,
    pour un objet : « plafond par fichier : .css aucun, .js 400 » (clés triées).
19. **Doublons** : `--paires N`, entier ≥ 0, défaut 5 ; 0 : rien n'est calculé, une ligne
    « Doublons : non calculés (--paires 0). ». `--doublons-blocs a,b` : ne garde que les fichiers
    de ces blocs (les deux fichiers d'une paire dedans, même bloc ou non) ; liste vide, nom
    inconnu : code 2. `"doublons": false` (booléen seul, sinon code 2) retire les fichiers du bloc,
    sauf si `--doublons-blocs` le nomme : l'option l'emporte. Hors carte : gardés sans
    `--doublons-blocs`, écartés avec. Fenêtres et limite des 10 fichiers se calculent sur les
    fichiers gardés. Test : vingt copies dans un bloc `doublons: false` ; la paire de l'app sort.
20. **`--depuis AAAA-MM-JJ`** : date invalide : code 2. Source git : un seul appel `git log`
    (test : appels comptés par substitution de `subprocess.run`), commits depuis ce jour à minuit,
    heure locale, compris, sans fusions, chemins relatifs à la racine même sous-dossier du dépôt,
    accents lus tels quels. Par bloc, colonne « commits » : commits distincts qui touchent un de
    ses fichiers actuels. Section « Hotspots » : les cinq fichiers au plus fort commits × lignes
    actuelles, chacun avec commits, lignes, produit ; produit nul exclu, égalité : chemin. Un
    fichier supprimé est ignoré ; renommé, il compte depuis son renommage (limite de l'en-tête).
    Source disque ou git en erreur : une ligne « --depuis : aucun dépôt git lu, modifications non
    comptées. », code 0. Sans l'option : aucun `git log` (même test). JSON, avec l'option seule :
    `commits` par bloc, `depuis` (`date`, `git`, `hotspots` : `chemin`, `commits`, `lignes`,
    `produit`).
21. **Une page** : vingt blocs, sans entrée, sans `--depuis`, `--paires` par défaut : 60 lignes
    au plus (critère 9 de 0030). Ajouts au plus : poids servi, 2 lignes plus une par bloc à
    entrée ; `--depuis`, 7 (2 sans git) ; `--paires N`, N − 5 si N > 5 ; toute autre option, 0.
    Test : vingt blocs, trois entrées, `--depuis`, `--paires 8` : 75 lignes au plus. Sans option
    nouvelle, le JSON garde les clés de premier niveau de 1.0.
22. **Tests** : `python -m unittest discover -s global/skills/architecte/evals` couvre 11 à 21,
    au moins un test par critère, passe en moins de quinze secondes (sortie collée) et joue en CI.

Critères d'acceptation, texte (lecture du fichier) :

23. **Architecte, déclenchement** : la description (1 024 caractères au plus) et « Quand » ne
    contiennent ni « 80 % » ni « début d'un chantier ». Lignes de « Quand » : ouverture du
    projet ; chantier ou écran, dans les cas de la skill `chantier` (étape 1, point
    « Architecte »), cités par renvoi ; deuxième cas réel ; audit, à la demande ; passation de
    vague : audit, puis arbitrage. Ni architecte ni construire-ecran ne recopient les quatre cas :
    `grep -c "moitié de la marge"` vaut 0 sur leurs deux `SKILL.md`.
24. **Conventions et Mesurer** : un bloc d'écran déclare `entree`. Un contrôle que le projet a
    déjà (poids, dependency-cruiser, jscpd, taille des fonctions par sa vérification, ESLint ou
    lizard) fait foi : le lancer, citer sa sortie ; un écart avec la carte s'écrit, les deux
    chiffres et leurs commandes. La carte ne mesure jamais la taille des fonctions ; sans contrôle
    du projet, elle est « non mesurée ». La skill n'installe aucun outil.
25. **Auditer** : section nouvelle, sept critères dans cet ordre : budgets et part de chaque
    fichier dans le poids servi ; sens des dépendances ; doublons de code et de valeurs ;
    dépendances implicites (horloge, hasard, réseau, état global) ; code présent pour les seuls
    tests ; taille des fonctions ; hotspots (`--depuis`, 90 jours). Sortie : une idée par ligne et
    par fichier ou motif, colonnes dans l'ordre idée, touche, critère, mesure (commande), force
    (forte, à creuser, spéculative), coût en lignes (compté par commande), arbitrage. Une idée sans
    commande qui la mesure est « spéculative ». Un audit ne joue ni « Prévoir » ni un regard neuf
    par décision : au plus un sous-agent neuf, pour les seules lignes « maintenant », avec la
    sortie de la carte et leurs commandes ; désaccord : à l'utilisateur. Aucun : écrit et dit.
26. **Arbitrage, à la passation de vague** : chaque ligne de refacto en attente (backlog du
    projet, sinon lignes « remplacer » du registre) reçoit une issue, la première qui tient :
    « maintenant » : le prochain chantier prévu touche son fichier et sa prévision atteint le seuil
    d'un budget ou du plafond ; ou des copies divergent (diff des corps non vide, collé) ; ou le
    fichier est dans les hotspots sur 90 jours et au seuil ou au-delà. « jamais » : force
    « spéculative » ; ou zéro commit sur 90 jours sur tous ses fichiers ; ou ligne « au passage »
    ouverte depuis plus de 90 jours. « au passage » : sinon ; le prochain chantier qui touche son
    fichier la prend. Chaque issue cite coût et intérêt, chacun par sa commande. « jamais » écrit
    sa raison ; un audit où « maintenant » tient le rouvre. Notation et butoir : skill backlog.
27. **Décider** : une option qui met du code en commun dans des écrans donne, pour chaque bloc
    importateur, le poids servi avant et après et son pourcentage du budget ; un écran sans
    `entree` la reçoit dans `blocs.json` avant le chiffrage.
28. **Construire-ecran 1.4** : à la section 2, avant la validation du plan : lancer la carte
    (commande de « Mesurer » d'architecte), puis appliquer les cas de la skill `chantier`
    (étape 1, point « Architecte »), cités par renvoi (K-11). Dans un chantier dont la fiche a
    déjà sa ligne « architecte : » pour cet écran : ne pas relancer.
29. **Fiche de contexte et forme** : `Version 1.1` et `Version 1.4`. Preuves : E-87 (33 379
    octets concaténés contre 44 246 servis), E-88 (362 milliers de tokens avec la skill, 166
    sans). Marche mal quand : alias de bundler ou de `tsconfig`, `@import` et `url()` de CSS,
    expressions régulières littérales ; `import()` compté servi d'emblée ; regard neuf par
    décision en audit (E-88). Coût : un sous-agent par décision groupée en chantier, au plus un
    par audit. Impératif, sans justification ; `SKILL.md` d'architecte : 140 lignes au plus.

## État au 2026-12-09

Fait : skill architecte 1.1 (`SKILL.md`, 131 lignes) ; `outils/` découpé en six modules,
`wc -l` : `carte.py` 400, `imports.py` 255, `fichiers.py` 150, `rendu.py` 135, `poids.py` 61,
`doublons.py` 53 ; plus longue fonction, par `ast` (`feature_version=(3, 8)`) :
`construire_carte`, 34 lignes. Skill construire-ecran 1.4. CHANGELOG, `guide/migration.md`,
registre/0030 (« À tester »).

Tests : `python -m unittest discover -s global/skills/architecte/evals` : `Ran 120 tests in
6.870s`, `OK (skipped=3)` (liens symboliques refusés sans privilège sur ce poste) ; 50 anciens,
dont `test_compression_gzip` révisé pour la compression fichier par fichier, et 70 nouveaux
(64 écrits avant le code, 6 après la revue). `python outils/controler_versions_skills.py
--base main` : architecte 1.0 → 1.1, construire-ecran 1.3 → 1.4, accepté.
`python .githooks/garde_publication.py --disque` : code 0.

Revue, deux tours, sur CI verte (verifier-depot 48307807460, puis 48309410731) :

- tour 1, NE PASSE PAS : une import map JSON trop profonde levait `RecursionError` (code 1)
  au lieu d'être ignorée ; même défaut, antérieur, sur `blocs.json` ; deux protections git de
  `--depuis` (git par `trouver_git`, variables `GIT_` retirées) sans test qui rougit. Corrigé,
  un test chacun ; chaque cassure des protections git fait rougir son test (copie jetable) ;
- tour 2, PASSE, sept remarques non bloquantes ; reprises : import de type compté après un
  `export { … }` sans `from` (critère 17), date en chiffres non ASCII acceptée par `--depuis`,
  « fichiers les plus modifiés » remplacé par « hotspots (commits × lignes actuelles) », deux
  tests de garde (départage des lourds par chemin, échappement dans une chaîne JS). Ces reprises
  n'ont pas eu de troisième regard neuf.

Décisions prises hors spec : « plus gros fichier » départagé par pourcentage, lignes, octets,
puis chemin (les octets gardent le résultat de 1.0) ; `taille_servie` dans `poids.py`, qui
importe `fichiers.py` ; `--depuis` sans dépôt git lu : ni champ ni colonne `commits` ; une
entrée de carte d'import à cible invalide ne réserve pas sa clé ; `git log` avec `--no-renames`
et `--relative` ; un champ `entree` ou `doublons` à null vaut absent. Le premier lancement du
codeur s'est arrêté sur la limite d'API, sans rien écrire ; relancé par message.

Modèle de plan et d'exécution : le courant, aucune remontée.

Clôture, `python -I modele/outils/cout_chantier.py --branche chantier/0049`, relevé avant le
commit de clôture (l'intégration de main, l'envoi et « prêt » n'y sont pas) :

```
total : 1613 (1612541 tokens : entrée, création de cache, sortie)
cache : 38229 (38229384 tokens lus en cache, hors total)
contexte le plus long : 277 (277077 tokens), session
rôles :
  session : 425 (424740)
  spec : 154 (154492)
  tests : 226 (225933)
  code : 329 (329110)
  revue : 344 (343997)
  autre : 134 (134269)
reprise : 15 % après la coupure du 2026-12-09T13:09:07Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0049, tour 1
```

« autre » : la recherche de l'existant (sous-agent « recherche »). Au-dessus de l'estimation
(1613 / 555 = ×2,91, `python -c "print(round(1613/555,2))"`). Cause de l'écart : aucune des
quatre valeurs de la convention ne convient : l'estimation brute omettait la session (425) et
la spec (154), et sous-comptait la revue (344 pour 150, deux tours) et le code (329 pour 250,
six modules et un lancement perdu sur la limite d'API).

Écart médian recalculé, `python -I modele/outils/cout_chantier.py --ecart registre`, 0049
comprise (retenus : 0038 ×0,54, 0039 ×0,74, 0046 ×2,08, 0048 ×1,21, 0049 ×2,91) : ×1,21,
contre ×0,74 à l'ouverture.

## Reste

- Mesure au projet A (registre/0030, « À tester ») : un audit 1.1 sur la même grille, son coût
  face à 166 milliers de tokens et ses écarts face aux cinq ; le poids servi d'un écran, `entree`
  déclarée, face au contrôle du projet (94,3 %). La skill reste hypothèse jusque-là.
- `carte.py` est à 400 lignes, la limite de la spec (80 % du plafond) : le prochain ajout sort
  une autre partie (par exemple la validation des blocs) dans un module à part.
- Revue du tour 2, non repris : clés d'extension en double ne différant que par la casse (la
  dernière l'emporte sans le dire) ; aucun test ne voit `--paires 0` calculer quand même les
  fenêtres ; motif de type seul et `.HTML` en majuscules, hors spec.
- Les reprises du tour 2 n'ont pas eu de regard neuf : à revoir par une revue à froid.
- `guide/outillage.md` décrit la skill architecte 1.0 en une ligne : hors périmètre de ce
  chantier, à relire à la prochaine fiche qui touche le guide.
- Le CHANGELOG et le guide de migration sont partagés avec les chantiers de la vague : à
  résoudre à la fusion.

## Tranché

- 2026-12-09, l'auteur du dépôt (registre/0050) : la skill architecte est d'abord confrontée à
  deux ou trois skills et outils de la communauté, avant toute ligne de code ; l'audit libre du
  projet A sert d'étalon ; tout est à l'essai ; la notation et le butoir d'une refacto restent à
  la skill backlog du projet.
- 2026-12-09, l'auteur du dépôt, au questionnaire de cette fiche (« question par question ») :
  - partage : « Garder, déléguer si présent » : la carte reste en Python stdlib, corrigée ; elle
    adopte la mesure de size-limit (compression fichier par fichier) et le format d'audit publié ;
    un contrôle que le projet a déjà (poids, dependency-cruiser, jscpd, taille des fonctions) fait
    foi ;
  - poids d'un écran : « Entrée et socle suivis » ;
  - grille d'audit : « Grille dérivée » ;
  - fréquence de modification : « Calculée par la carte » (`--depuis`) ;
  - taille des fonctions : « Le contrôle du projet » ;
  - découpe de `carte.py` : « Je ne connais pas ces fichiers ». Rien de visible pour l'auteur :
    tranché par la recommandation chiffrée (skill architecte, « Décider »), option B, quatre
    modules.
- 2026-12-09, l'auteur du dépôt, à la validation de la spec : « Tout tel quel » : spec validée,
  fenêtre de 90 jours, au plus un regard neuf par audit, pour les seules lignes « maintenant ».
