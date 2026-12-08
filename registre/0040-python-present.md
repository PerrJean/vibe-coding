# 0040 — Python présent seulement s'il répond à `--version`

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `modele` | `clos 2026-12-08` | 272 | 201 | `claude-opus-5-5` |

Écart médian, `python -I modele/outils/cout_chantier.py --ecart registre` (2026-12-08) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0025, clos 2026-12-08 : cout_estime 50, cout_reel 668, ×13,36
  0037, clos 2026-12-08 : cout_estime 802, cout_reel 180, ×0,22
médiane : ×6,79
moins de cinq chantiers retenus : 2
chantiers clos écartés :
  0006, clos 2026-11-27 : non recomptée
  0018, clos 2026-12-08 : partielle
```

Deux chantiers clos chiffrés seulement. Estimation brute 40 (deux lignes de code, un cas de banc,
deux lignes de doc, une revue) × 6,79 = 272.

Origine : registre/0026, « Reste », difficulté 2. Session à part de la session maître, branche
`chantier/0040`. Idées du backlog : ce dépôt n'en tient pas, rien à relever. Un seul mécanisme
(`./verifier` du modèle et son banc) : pas de découpe.

État de référence (session à part, branche `chantier/0040` au départ de 0e5f248) :
`python .githooks/garde_publication.py --disque` sort en 0. Banc `outils/tester_verifier.sh`
avec P1, sur l'ancien `verifier` (arbre de dbfb01e extrait dans le scratchpad), `--critere P1` :
3 échecs (« contrôle des fonctions Python dit absent », « lancement des tests dit absent », « pas
de « tests en échec » »). Sur le poste, `--critere V5` rougit déjà sur l'ancien `verifier` :
« V5 --rapide hors CI, fusion en conflit : en attente d'une place » ; vert en CI sur main
(verifier-depot 48087263590).

Après le correctif : `--critere P1`, 0 échec ; banc entier sous le verrou, 57 OK et 1 échec, le
même V5, en 12 min 19 s (attente du verrou comprise).

Clôture, `python -I modele/outils/cout_chantier.py --branche chantier/0040`, relevé avant le
commit de clôture :

```
total : 201 (201203 tokens : entrée, création de cache, sortie)
cache : 6437 (6436545 tokens lus en cache, hors total)
contexte le plus long : 160 (160204 tokens), session
rôles :
  session : 128 (128031)
  revue : 73 (73172)
reprise : 0 %, aucune revue NE PASSE PAS
```

Sous l'estimation (×0,74). Test et code écrits par la session, sans sous-agent : correctif de
deux lignes (skill chantier, « petite correction »). Revue : un tour, PASSE avec réserves ;
quatre cassures tentées, trois vues rouges par P1 ; la quatrième, `2>&1` retiré, ne change que
la sortie (le message de l'alias fuit), sans correction demandée. Hors spec, sur la réserve 1 de
la revue : la phrase « hors CI » du critère restreinte à `--rapide`.

Écart médian recalculé, `--ecart registre` après la clôture : inchangé, médiane ×6,79 sur 0025
et 0037. L'outil ne retient que les fiches de nature `chantier`, et celle-ci est un `defaut`.

## Constat

Au projet A, sous Windows, l'alias `python` du Microsoft Store répondait à `command -v` sans être
Python. `modele/verifier` tient Python pour présent sur ce seul `command -v "$PY"`, à deux
endroits : le contrôle de longueur des fonctions Python, qui se taisait alors (sa sortie vide ne
lève rien), et le lancement des tests, qui finissait en « tests en échec » au lieu de dire
l'outil absent.

## Critère

- P1 : un `python` (et `python3`) placé en tête du PATH, qui répond à `command -v` et échoue à
  `--version`, est tenu pour absent. En CI, `./verifier --fusion` rend le message habituel
  d'outil absent pour les deux contrôles (« absent en CI : contrôle des fonctions Python
  impossible », « absent en CI : lancement des tests impossible ») ; hors CI, en `--rapide`,
  l'avertissement habituel. Aucun blocage nouveau : `outil_absent` garde son comportement. Hors
  CI, `--fusion` et le mode complet passent d'abord par `exec "$PY"` du verrou du poste, qui
  échoue avant tout contrôle, avec ou sans le correctif (voir « Reste »).

## Reste

Remarques de la revue, hors périmètre, à trier par la session maître :
- Hors CI, `./verifier` complet et `--fusion` (`exec "$PY" .githooks/verrou_poste.py`, l. 116)
  et `--mesures` (l. 97) échouent d'entrée avec un faux Python, sans le message d'outil absent.
  Bruyant, pas silencieux ; déjà le cas avec un Python absent.
- Le bilan (l. 495, `bilan=$("$PY" "$LANCEUR" bilan …)`) échoue en silence avec un faux Python :
  ni ligne de journal, ni budget du niveau, ni pyramide.
- Termes interdits (l. 294 à 298), sur le poste : un faux Python rend « terme interdit ou liste
  absente », message trompeur, qui bloque `--rapide`.
- Le commentaire de la l. 60 nomme `python3` comme raccourci du Store ; `python` peut l'être aussi.
- `modele/verifier` est à 500 lignes, le plafond : le prochain ajout le découpe.
- Sur ce poste Windows, V5 (« --rapide hors CI, fusion en conflit ») rougit au banc, avant comme
  après ce chantier ; vert en CI.

## Tranché

- 2026-12-08, consigne de la session maître : Python n'est présent que si `"$PY" --version` rend
  le code 0 ; sinon le message d'outil absent habituel, sans blocage nouveau. Le test entre dans
  le banc existant, `outils/tester_verifier.sh`. Pas de nouveau tampon de version.
