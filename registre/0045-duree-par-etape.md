# 0045 — Durée par étape de `./verifier`

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `modele` | `clos 2026-12-09` | 288 | 689 | `claude-opus-5-5` |

Écart médian, `python -I modele/outils/cout_chantier.py --ecart registre` (2026-12-09) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0025, clos 2026-12-08 : cout_estime 50, cout_reel 668, ×13,36
  0037, clos 2026-12-08 : cout_estime 802, cout_reel 180, ×0,22
  0038, clos 2026-12-08 : cout_estime 855, cout_reel 464, ×0,54
  0039, clos 2026-12-08 : cout_estime 543, cout_reel 403, ×0,74
médiane : ×0,64
moins de cinq chantiers retenus : 4
chantiers clos écartés :
  0006, clos 2026-11-27 : non recomptée
  0018, clos 2026-12-08 : partielle
```

Quatre chantiers clos chiffrés seulement. Estimation brute 450 (horodatage des étapes dans
`modele/verifier` à lignes constantes, lecture et résumé dans `lancer_tests.py`, tests Python et
banc bash, revue, deux lignes de doc) × 0,64 = 288.

Origine : registre/0041, point 4, échec E-84. Session à part de la session maître, branche
`chantier/0045`. Idées du backlog : ce dépôt n'en tient pas, rien à relever. Un seul mécanisme
(`./verifier` du modèle, son lanceur et leurs bancs) : pas de découpe.

État de référence (branche `chantier/0045` au départ de 7d5084b, sur le poste) :
`python -m unittest outils/test_lancer_tests.py` : 21 tests, OK (3 sautés, POSIX seulement).
Banc `bash outils/tester_verifier.sh` entier, sous le verrou : 58 OK, 0 échec (V5 vert cette
fois).

Après le correctif : `python -m unittest outils/test_lancer_tests_etapes.py
outils/test_lancer_tests.py` : 45 tests, OK (3 sautés). Banc entier sous le verrou : 66 OK
(les 58 de la référence et 8 de E1), 0 échec, en 74 s. `modele/verifier` et
`modele/.githooks/lancer_tests.py` à 500 lignes chacun (`wc -l`), le plafond.

Clôture, `python -I modele/outils/cout_chantier.py --branche chantier/0045`, relevé avant le
commit de clôture :

```
total : 689 (688765 tokens : entrée, création de cache, sortie)
cache : 15097 (15097198 tokens lus en cache, hors total)
contexte le plus long : 229 (228543 tokens), session
rôles :
  session : 230 (229803)
  tests : 161 (161185)
  code : 121 (120567)
  revue : 177 (177210)
reprise : 15 % après la coupure du 2026-12-09T08:42:16Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0045 durée par étape
```

Cause de l'écart : défaut évitable par le processus. ×2,39 sur l'estimation corrigée, ×1,53 sur
l'estimation brute de 450 : l'écart médian (×0,64) vient de quatre chantiers dont deux de texte
seul, et s'applique mal à un chantier de code à trois sous-agents, qui relisent chacun le plan et
les deux fichiers à 500 lignes (121 à 177 chacun). Fiche `defaut` de méthode à ouvrir par la
session maître, qui réserve les numéros (voir « Reste »).

Revue : deux tours. Premier tour NE PASSE PAS, code jugé juste, trois manques de tests (onze
cassures, quatre invisibles : horodatages de la préparation et de la fin, clés assainies au
journal, égalités) ; corrections par la session (petite correction : deux tests, un contrôle du
banc, sommeil de 2 à 3 s), plus deux réserves (fuite de `MESURES`, `trap` dit dans la migration).
Second tour PASSE : six cassures, chacune vue par un test ; sa remarque mineure (`ETAPES=` avant
le `trap`) appliquée.

Hors spec : nouveau fichier `outils/test_lancer_tests_etapes.py` et sa ligne dans
`.github/workflows/controles.yml`, parce que `outils/test_lancer_tests.py` est à 493 lignes ;
une phrase de `guide/outillage.md` (description du journal). Journal : huitième colonne plutôt
qu'un second fichier.

Écart médian recalculé, `--ecart registre` après la clôture : inchangé, ×0,64 sur 0025, 0037,
0038 et 0039. L'outil ne retient que les fiches de nature `chantier`, et celle-ci est un `defaut`.

## Constat

Au projet A, `./verifier --rapide` a dépassé son budget (60 s, puis 30 s, pour 20 s) en disant
« Plus lents : aucun fichier de test mesuré ». Le bilan ne mesure que les fichiers de test : rien
ne disait quelle étape, contrôle ou appel git, prenait le temps, ni si le poste était chargé.

## Critères

- E1 : au-delà du budget du niveau, l'avertissement nomme, en plus des fichiers de test, les trois
  étapes hors tests les plus lentes avec leur durée (« Étapes hors tests les plus lentes : … »).
  Une étape est un titre `== …` de `./verifier`, plus la préparation (appels git, liste des
  fichiers) et la fin (hooks, pyramide) ; l'étape des tests compte sans la durée de ses fichiers
  de test. Le nombre d'avertissements ne change pas : une seule ligne AVERT.
- E2 : chaque passage écrit au journal la durée de ses étapes, dans une huitième colonne
  `etapes` ; les lignes anciennes, à sept colonnes, restent lues.
- E3 : `./verifier --mesures` donne, sous chaque mode, une ligne par étape : nombre de mesures,
  médiane, maximum. Une médiane haute désigne un contrôle lent ; un maximum haut sur une médiane
  basse, un poste chargé.
- E4 : bash 3.2 sans `EPOCHREALTIME` : durées à la seconde (`SECONDS`) ; bash 5 : à la
  microseconde, séparateur décimal point ou virgule.
- `modele/verifier` reste sous 500 lignes.

## Reste

À trier par la session maître :
- Fiche `defaut` de méthode (cause de l'écart ci-dessus) : l'écart médian mêle chantiers de texte
  seul et chantiers de code ; un chantier de code à sous-agents s'estime mal à ×0,64.
- `modele/verifier` et `modele/.githooks/lancer_tests.py` sont à 500 lignes : le prochain ajout à
  l'un ou l'autre le découpe (déjà noté par 0040 pour `verifier`).
- Un `./verifier` d'une version antérieure, sur une autre branche du même dépôt, saute à
  `--mesures` les lignes à huit colonnes : le journal est commun aux branches. Sans effet une
  fois le projet migré.
- Bash 3.2 : durées à la seconde ; l'avertissement peut citer des étapes à « 0 s ». Le vrai
  bash 3.2 n'a joué qu'en CI macOS (indicative).
- Le temps avant le premier horodatage (`git rev-parse`, `uname`, la ligne `MERGE_HEAD`) n'entre
  dans aucune étape : la somme des étapes reste un peu sous la durée totale.

## Tranché

- 2026-12-09, consigne de la session maître : l'avertissement de dépassement nomme les étapes
  hors tests les plus lentes avec leur durée ; `--mesures` donne médiane et maximum par étape ; le
  journal garde son format ou le fait évoluer sans casser la lecture des lignes anciennes ; tests
  dans les bancs existants ; ligne de migration et ligne au CHANGELOG.
- 2026-12-09, la session du chantier, dans la latitude de la consigne : journal à huit colonnes
  (lignes anciennes lues) ; une ligne illisible du fichier d'instants n'ouvre ni ne ferme
  d'étape ; clés assainies aussi à l'écriture du journal ; égalités départagées par l'ordre
  d'apparition ; nouveaux tests Python dans un fichier à part, `test_lancer_tests.py` étant à
  493 lignes.
