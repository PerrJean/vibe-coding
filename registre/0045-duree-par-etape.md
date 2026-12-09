# 0045 — Durée par étape de `./verifier`

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `modele` | `en cours` | 288 | | `claude-opus-5-5` |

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

## Tranché

- 2026-12-09, consigne de la session maître : l'avertissement de dépassement nomme les étapes
  hors tests les plus lentes avec leur durée ; `--mesures` donne médiane et maximum par étape ; le
  journal garde son format ou le fait évoluer sans casser la lecture des lignes anciennes ; tests
  dans les bancs existants ; ligne de migration et ligne au CHANGELOG.
