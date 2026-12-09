# 0049 — Architecte : l'existant, l'audit, le poids

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 555 | | `claude-opus-5-5` |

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
