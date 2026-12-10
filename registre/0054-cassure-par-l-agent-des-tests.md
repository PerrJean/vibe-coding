# 0054 — La cassure faite par l'agent des tests, avant la revue

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `ouvert` | | | |

Ouverte le 2026-12-10, non lancée. Origine : le rapport d'usage de Claude Code (Insights) sur les
sessions du 2026-12-04 au 2026-12-10, dans ce dépôt et au projet A ; ses comptes sont estimés par un
modèle, aucun ne sort d'une commande. Lien : E-82, registre/0043.

## Constat

- Les cassures que les tests ne voient pas sont trouvées par le relecteur, à l'étape 7. Chacune
  coûte un tour : corrections, CI, nouvelle revue.
- Le rapport classe ce cas comme la friction la plus fréquente (46 relevés estimés, « buggy_code »),
  devant tout le reste.
- Exemples cités par le rapport : un convertisseur du projet A arrêté après trois tours, au plafond
  de revue, avec des trous encore ouverts ; un chantier à environ 1 012k pour 188 estimés.
- 0043 a déjà mis un test par garde de la spec et la revue sur CI verte. Le relecteur reste le
  premier à casser le code.

## À faire

- Skill chantier, étape 5 : l'agent des tests, une fois le code vert, casse chaque règle et chaque
  garde de la spec, une à la fois (condition inversée, garde retirée, retour anticipé, valeur vide),
  joue les tests, et rend un tableau « règle → cassure → test qui rougit ». Une cassure qui survit
  reçoit un test ; puis le code est rétabli.
- Le tableau va dans la fiche du chantier et dans le prompt du relecteur. Le relecteur garde ses
  deux ou trois cassures, en contre-épreuve.
- Liste de cas à couvrir dans la consigne : entrée vide, zéro, JSON mal formé, dates hors bornes,
  chiffres non ASCII, injection dans une commande ou un workflow, encodage.
- Passer par `DISCIPLINE-DES-REGLES.md` : la règle entre « à l'essai ».
- Interaction avec l'essai d'un modèle d'exécution moins cher (section « Modèles » de la skill) :
  ne pas lancer les deux le même jour, pour que la mesure dise lequel agit.

## Mesure

Sur les cinq chantiers de code suivants : la part qui passe la revue au premier tour, le nombre de
tours et l'écart `cout_reel / cout_estime`, comparés aux cinq chantiers de code clos avant.

## Tranché

- 2026-12-10, l'auteur du dépôt : ouvrir la fiche.
