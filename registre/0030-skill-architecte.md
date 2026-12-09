# 0030 — Skill architecte : structurer le code avant de l'écrire

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 90 | | `claude-opus-5-5` |

Écart médian : ×10,85, sur le seul chantier clos chiffré du registre (0025 : 543 / 50) ; moins de
cinq, ceux qui existent. `cout_estime` 90 gardé ; estimation corrigée : 90 × 10,85 ≈ 977.

Constat mineur du projet A, transmis le 2026-12-08 : il y a des plafonds (poids compressé par
écran, lignes par fichier), mais personne ne propose à l'avance comment découper. Le découpage se
voit après coup.

## Constat

Chiffres relevés par le projet A.

- Un écran pesait 96 473 octets le 2026-12-05, avec la réserve « la prochaine fonction
  dépassera » ; le contrôle l'a ensuite bloqué à 102 530 octets (plafond : 100 000).
- Embarquer la police de la charte le porterait à environ 145 000 octets : elle n'est pas
  embarquée.
- Une partie d'un écran devient une page à part sur un retour d'usage, pas sur un plan.
- Le plafond de lignes n'est pas en cause : le plus gros fichier de l'app fait 361 lignes.
- Le document de structure du projet fait 1 404 lignes : trop long pour servir de carte.
- Dans `global/skills/`, la seule mention du découpage est réactive (revue-ecran : « sinon
  l'écran se découpe ou se réduit »).

Cause supposée : les plafonds mesurent et bloquent, rien ne prévoit ; chaque chantier ajoute son
code là où c'est le plus simple.

## Proposition

- **Quand** : à l'ouverture d'un projet (carte initiale : blocs, responsabilités, sens des
  dépendances, budget de taille et de poids de chacun) ; au début de chaque chantier qui écrit du
  code, avant le premier fichier (fichiers touchés ou créés, où vit chaque responsabilité
  nouvelle, poids et taille prévus après le chantier, ce qui mérite son fichier, son module ou un
  chargement à part) ; sur alerte, `./verifier` avertissant à 80 % d'un plafond ; au deuxième cas
  réel d'une même logique ; à chaque passation de vague (les cinq éléments les plus proches de
  leur plafond, les doublons, une dépendance à contresens).
- **Ce qu'elle rend** : une carte de structure d'une page, calculée par un script (taille et
  poids de chaque bloc face à son budget, en %) ; pour chaque décision, deux ou trois options
  chiffrées et une recommandation ; des questions à l'humain seulement quand la structure change
  quelque chose de visible pour lui, le reste tranché par la grille et inscrit au registre.
- **Sans être juge et partie** : le regard vient d'un sous-agent neuf, qui reçoit la carte
  mesurée et le plan du chantier, pas les conclusions de la session qui code. Un fichier dédié
  n'est pas une abstraction : séparer une responsabilité est permis dès le premier cas, seule
  l'interface commune attend le deuxième.

## À tester

- Attendu, sur une vague du projet A : aucun plafond atteint par surprise (chaque dépassement
  annoncé par l'avertissement à 80 % au moins un chantier avant) ; aucun découpage fait dans
  l'urgence d'un contrôle rouge.
- Essai : le projet A, sur commande de cette fiche. Après relance de l'installateur, qui relie la
  skill, au début de la vague : `<python> ~/.claude/skills/architecte/outils/carte.py --racine
  <projet A> --plafond-lignes 500`, puis `blocs.json` écrit avec un budget `octets` gzip de
  100 000 par écran ; la carte rejouée au début de chaque chantier et à la passation de vague.
- Mesure attendue : aucun plafond atteint par surprise sur la vague, chaque mesure passée à 100 %
  vue à 80 % ou plus sur une carte d'un chantier antérieur ; nombre de découpages décidés avant
  le code contre faits sous un contrôle rouge.
- Essai comparé au projet A (registre/0050) : **en partie**. Deux audits d'architecture sur la même grille,
  avec la skill 1.0 et sans : 362 milliers de tokens contre 166 ; cinq écarts vus par l'audit libre seul ;
  poids d'un écran à 66 % dans la carte contre 94,3 % au contrôle du projet (E-87, E-88). Corrigé par la
  skill 1.1 (registre/0049) ; à mesurer de nouveau : un audit 1.1 sur la même grille, son coût face à 166,
  ses écarts face aux cinq, et le poids servi d'un écran face au contrôle du projet.

## Lancement (2026-12-08)

Session à part, branche `chantier/0030`, consigne de la session maître. Dans ce chantier : la
skill `global/skills/architecte/` et son script de carte. Hors du chantier (« Reste ») : l'appel
depuis `chantier` et `construire-ecran`, l'avertissement à 80 % dans `modele/verifier`. État de
référence : `python .githooks/garde_publication.py --disque`, code 0 ; le dépôt n'a pas d'autre
vérification rapide.

## Discipline d'entrée

Les cinq réponses de `DISCIPLINE-DES-REGLES.md` pour les règles de la skill `architecte`.

1. **Échec évité** : E-65 (`ECHECS.md`) : écran bloqué à 102 530 octets pour un plafond de
   100 000, découpage fait après coup ; document de structure de 1 404 lignes, trop long pour servir
   de carte ; signal 6 de registre/0029 (plafond atteint sans avertissement). Le regard neuf
   s'appuie en plus sur E-38 (une revue faite après coup a trouvé ce que les revues de chantier
   n'avaient pas vu). Aucun échec vécu pour « `blocs.json` dans le commit qui crée le fichier » :
   hypothèse.
2. **Pourquoi pas plus léger** : la mesure est un script (`outils/carte.py`), pas une consigne ;
   le déclenchement reste écrit tant que l'avertissement à 80 % de `./verifier` (K-12) et l'appel
   depuis `chantier` et `construire-ecran` (K-11) ne le tiennent pas : ces deux pièces le
   remplaceront, voir « Reste ».
3. **Pour qui, dans quel contexte** : avancé, projet à plafonds, sessions parallèles. Lieu : une
   skill, lue à la demande ; aucun mot ajouté à un `CLAUDE.md`.
4. **Un seul endroit** : K-11 et K-17 de l'inventaire (registre/0032) vivent ici et nulle part
   ailleurs. La skill renvoie à la règle d'abstraction du projet (M-16) sans la répéter ; la
   nuance « un fichier dédié n'est pas une abstraction » attend sa fusion dans M-16, par la
   discipline. RE-19 (revue-ecran, découpage réactif) et M-04 (structure écrite avant le premier
   fichier) restent où ils sont : la skill les complète en amont.
5. **Forme** : à l'impératif, sans justification dans la skill.

Statut : **hypothèse**. Elle devient règle de projet après l'essai mesuré au projet A
(registre/0023), règle commune après un second projet. Une skill nouvelle n'est reliée à
`~/.claude` qu'à la relance de l'installateur : la fusion ne la charge pas d'office.

## Spec

Fichiers : `global/skills/architecte/SKILL.md` (`Version 1.0`),
`global/skills/architecte/outils/carte.py` (le script) et `outils/imports.py` (ses analyseurs
d'imports, sortis à la revue), `global/skills/architecte/evals/test_carte*.py` (ses tests,
`unittest`, projets jetables), une étape de `.github/workflows/controles.yml`,
`CHANGELOG.md`, `guide/outillage.md`, cette fiche. Python 3, bibliothèque standard seule, 500
lignes au plus par fichier, 80 par fonction.

Usage : `python carte.py [--racine DIR] [--blocs FICHIER] [--plafond-lignes N] [--seuil P]
[--json]`. Racine par défaut : le dossier courant. Blocs par défaut : `blocs.json` à la racine,
s'il existe. Seuil par défaut : 80. Code 0 quand la carte est rendue, quels que soient les
pourcentages ; 2 pour une erreur d'usage (racine absente, JSON illisible, bloc sans `chemins`).

Fichier des blocs, JSON :
`{"plafond_lignes": 500, "blocs": [{"nom": "accueil", "role": "…", "chemins": ["app/accueil/**"],
"lignes": 1500, "octets": 100000, "compression": "gzip", "depend_de": ["commun"]}]}`. Tout champ
sauf `nom` et `chemins` est facultatif ; `--plafond-lignes` prime sur `plafond_lignes`.

Critères d'acceptation :

1. **Fichiers lus** : ceux de `git ls-files` si la racine est un dépôt git, sinon tous, hors
   dossiers cachés et `node_modules`. Un fichier va au premier bloc dont un motif le couvre
   (`*` sans `/`, `**` pour tout sous-dossier, `?`).
2. **Mesure par bloc** : nombre de fichiers, lignes (somme), octets (somme brute ; avec
   `"compression": "gzip"`, taille gzip de leur contenu concaténé dans l'ordre des chemins), et
   pour chaque budget déclaré (`lignes`, `octets`) le pourcentage entier atteint. Le plus gros
   fichier du bloc, ses lignes, et leur pourcentage de `plafond_lignes` s'il est connu.
3. **État** : `dépassé` à 100 % ou plus d'un budget, `alerte` au seuil ou plus, sinon `ok` ;
   `sans budget` quand le bloc n'en déclare aucun.
4. **Les cinq plus proches** : les cinq mesures (budget d'un bloc, ou fichier face à
   `plafond_lignes`) au plus fort pourcentage, chacune nommée.
5. **Hors carte** : les fichiers qu'aucun bloc ne couvre, leur nombre et les cinq plus gros.
6. **Sans fichier de blocs** : chaque dossier de premier niveau est un bloc, les fichiers de la
   racine forment le bloc `racine`, tous `sans budget` ; la sortie dit de déclarer les blocs.
7. **Dépendances** : imports relatifs JS et TS (`import … from`, `import(…)`, `require(…)`,
   `export … from`), `src` et `href` locaux du HTML, imports Python (`import a.b`, `from a.b
   import`, relatifs compris) résolus en fichiers du projet, puis en blocs. Un bloc qui déclare
   `depend_de` et importe un bloc absent de sa liste : ligne « hors du sens déclaré », avec un
   fichier et sa ligne d'import en exemple.
8. **Doublons** : deux fichiers distincts qui partagent au moins une fenêtre de six lignes non
   vides identiques (espaces de tête et de fin retirés, 120 caractères au moins) ; les cinq paires
   au plus grand nombre de fenêtres communes.
9. **Une page** : la sortie texte tient en 60 lignes au plus pour vingt blocs, tableau des blocs
   trié du plus fort pourcentage au plus faible. `--json` rend les mêmes données en JSON.
10. **Tests** : `python -m unittest discover -s global/skills/architecte/evals` couvre 1 à 9 sur des
    projets jetables (dossier temporaire, dépôt git compris) en moins de dix secondes, et joue en CI
    (`controles.yml`).

## État au 2026-12-08

Fait : `global/skills/architecte/` : `SKILL.md` (`Version 1.0`), `outils/carte.py` (496 lignes) et
`outils/imports.py` (131), 50 tests en trois fichiers `evals/test_carte*.py` ; étape de CI dans
`controles.yml` ; CHANGELOG ; `guide/outillage.md`. Commande des longueurs : `ast.parse` avec
`feature_version=(3, 8)` sur les cinq fichiers, plus longue fonction 21 lignes (`lister_git`).
Tests : `python -m unittest discover -s global/skills/architecte/evals`, 50 tests, `OK
(skipped=3)` sur ce poste (liens symboliques refusés sans privilège) ; en CI Linux, 48 tests au
commit bc98477, `OK (skipped=5)` (les cinq réservés à Windows).

Revue : trois tours, NE PASSE PAS à chacun. Tour 1 : binaires comptés en lignes, discipline
d'entrée absente de la fiche, doublons quadratiques (7,4 s, 868 Mo sur 2 000 fichiers), lecture
hors racine par jonction, analyseurs d'imports sortis pour tenir sous 500 lignes. Tour 2 :
protections sans test, double compte par jonction intérieure. Tour 3 : un `git` posé à la racine
du projet pouvait être lancé (`shutil.which` cherche dans le dossier courant sous Windows) ;
corrigé ensuite par cette session (git pris dans les seules entrées absolues de PATH, hors
racine), avec un test qui rougit si l'on remet `shutil.which`, sans quatrième regard neuf.

Coût mesuré à ce jour 1 340 (milliers de tokens), à compléter à l'essai ; `cout_reel` reste vide
jusqu'à la clôture. Somme des compteurs `subagent_tokens` du harnais, neuf lancements : tests 357 (99 + 120 + 138), code 538 (147 + 186 + 205), revue 445 (152 + 143 + 150).
Commande : `python -c "print(sum([99304,119850,137994,146799,186015,205441,151769,142740,150122]))"`,
1340034. Écart à ce jour 1 340 / 90 = ×14,89 ; l'écart médian ne compte que les chantiers clos :
il reste ×10,85 (0025 seul). Modèle de plan et d'exécution : le courant, aucune
remontée.

Décisions prises hors spec : fichier des blocs `blocs.json` à la racine du projet ; un fichier
binaire (octet nul dans ses 8 premiers Ko) compte 0 ligne ; une fenêtre présente dans plus de 10
fichiers ne compte pas comme doublon ; un fichier n'est lu que si son chemin réel est son chemin
sous la racine (liens et jonctions écartés) ; git en erreur dit dans la sortie ; le JSON porte
`fichiers`, `plafond_lignes`, `seuil`, `source`.

## Reste

- Clôture après l'essai au projet A, mesure relevée (`CLAUDE.md` du dépôt : une modification de
  `global/skills/` n'est terminée qu'après avoir marché dans un projet) ; `cout_reel` alors posé.
- La correction du tour 3 (git cherché hors de la racine et du dossier courant) n'a pas eu de
  regard neuf : à revoir par une revue à froid.
- Appel de la skill depuis `chantier` et `construire-ecran`, avant le premier fichier (K-11) :
  fiche à venir, après le chantier 0024 qui modifie `construire-ecran`.
- Avertissement à 80 % d'un plafond dans `modele/verifier`, qui renvoie à la skill (K-12) : après
  le chantier 0018, qui modifie ce fichier.
- Fusion de la nuance « un fichier dédié n'est pas une abstraction » dans M-16
  (`modele/CLAUDE.md`), par la discipline.
- Essai au projet A, commande dans « À tester » ; la skill reste hypothèse jusque-là.
- Revue du tour 3, points non bloquants : motifs `**/` au milieu, `dossier/`, compression inconnue
  en code 2, `.js` vers `.ts`, `//` en HTML, ordre du gzip, budget booléen sans test qui les
  garde ; imports écrits en commentaire comptés (à dire dans « Marche mal quand ») ; `vus` sans
  effet dans `imports_js`.
- `carte.py` est à 496 lignes pour un plafond de 500 : le prochain ajout sort la mise en page du
  texte dans un module à part.

## Tranché

- 2026-12-08, l'auteur du dépôt : « Skill à part, appelée » : une skill architecte, appelée par
  chantier et construire-ecran avant le premier fichier ; `./verifier` avertit à 80 % d'un
  plafond et renvoie à la skill. Elle passe par la discipline d'entrée (session « tour de
  contrôle ») avant d'être écrite.
