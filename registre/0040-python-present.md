# 0040 — Python présent seulement s'il répond à `--version`

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `modele` | `en cours` | 272 | | `claude-opus-5-5` |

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
  impossible », « absent en CI : lancement des tests impossible ») ; hors CI, l'avertissement
  habituel. Aucun blocage nouveau : `outil_absent` garde son comportement.

## Tranché

- 2026-12-08, consigne de la session maître : Python n'est présent que si `"$PY" --version` rend
  le code 0 ; sinon le message d'outil absent habituel, sans blocage nouveau. Le test entre dans
  le banc existant, `outils/tester_verifier.sh`. Pas de nouveau tampon de version.
