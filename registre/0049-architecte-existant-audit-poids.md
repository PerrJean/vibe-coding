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

## Tranché

- 2026-12-09, l'auteur du dépôt (registre/0050) : la skill architecte est d'abord confrontée à
  deux ou trois skills et outils de la communauté, avant toute ligne de code ; l'audit libre du
  projet A sert d'étalon ; tout est à l'essai ; la notation et le butoir d'une refacto restent à
  la skill backlog du projet.
