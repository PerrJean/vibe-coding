# 0079 — La revue s'estime par tour, pas par chantier

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `global` | `clos 2026-12-28` | 465 | 545 | `claude-opus-5-6`, `claude-sonnet-5-6` |

Méthode : skill complète

Réservée et écrite le 2026-12-26 par la session maître, à la clôture de registre/0072, dont l'écart de coût a pour
cause `défaut évitable par le processus`. Lancée le 2026-12-28 avec sa voisine (0078, 0079), à la demande de l'auteur, en session à part,
skill chantier 1.18, branche unique `chantier/0078-0079`, partie de `30545aa`. Liens : registre/0058, registre/0072, registre/0078.

## Constat

registre/0072, texte seul : 551 milliers de tokens pour 400 estimés (×1,38), dont 187 de revue pour 100. Deux tours
étaient prévus et ont eu lieu. La médiane du rôle « revue » (92) porte sur un chantier entier, sans dire combien de
tours ; la session l'a prise pour deux tours, alors qu'elle en vaut à peu près un, selon la clôture de la fiche.

## À faire

À trancher au questionnaire du chantier.

- **A.** `--ecart` rend le coût de revue par tour : revue de la fiche divisée par le nombre de lignes de son tableau
  des tours. L'estimation multiplie cette médiane par les tours prévus.
- **B.** Sinon, sans script : la skill chantier dit que la médiane « revue » vaut un chantier, tours compris, et
  demande d'écrire le nombre de tours des fiches qui la composent.
- Passer par `DISCIPLINE-DES-REGLES.md` ; ajouter l'échec à `ECHECS.md`.

## Mesure

Avec `M58-1` : écart du rôle « revue » entre estimé et réel. Référence : ×1,87 (registre/0072).

## Lancement

`python -I modele/outils/cout_chantier.py --ecart registre`, skill complète : écart médian ×1,26 ; session 456, spec 170,
tests 262, code 93, revue 600. Bien plus petit que ces chantiers : une vingtaine de lignes de code. Lecture, relecture
de la spec et tours de revue communs avec registre/0078, comptés par moitié.

| Rôle | Estimé | Pourquoi |
|---|---|---|
| session | 165 | moitié d'une lecture commune ; écrit aussi le code, petit, dans un fichier |
| spec | 45 | moitié d'une relecture |
| tests | 150 | deux agents, petits : les tests, puis les cassures et le contrôle de masse |
| code | 0 | par la session (« Modèles », petite correction) |
| revue | 105 | moitié de deux tours ; 107 le tour sur un petit diff (registre/0058), pas la médiane de 177 |
| corrections, essai, autre | 0 | sans objet |

Architecte : `carte.py --racine .` : aucun fichier de blocs, cas 1, appel dû. `ecart_chantier.py` a 148 lignes, ajout
estimé 25 ; `outils/test_ecart_chantier.py` 417, ajout 60 ; plafond 500 (`wc -l`). Une seule place possible, le module
du mode `--ecart` : pas de décision à ouvrir, structure relue avec la spec, comme pour registre/0058. Idées, découpe et
état de référence : registre/0078 ; `test_ecart_chantier.py` et `test_cout_chantier.py`, 40 tests verts.

**Le nombre de tours est-il lisible par un script ?** Script jetable sur les fiches closes : un tableau
`| Tour | Verdict |` dans trois seulement, 0058 (5), 0071 (4) et 0072 (2). Ailleurs, il est dans des phrases, à la forme
changeante. Relevé à la main pour les fiches affichées : 0048, 0056, 0061 et 0062 un, 0054 deux, 0060 et 0068 trois.

| Méthode | Revue par tour, milliers | Médiane |
|---|---|---|
| texte seul | 0048 : 92 ; 0056 : 44 ; 0061 : 70 ; 0054 : 95 ; 0072 : 93,5 | 92 |
| skill complète | 0060 : 143 ; 0068 : 220,7 ; 0058 : 107,4 ; 0071 : 210,8 ; 0062 : sans relevé par rôle | 177 |

Rejoué sur registre/0072 : 2 × 92 = 184 pour 187 réels, au lieu de 100. Les trois tableaux seuls donneraient 93,5 et 159.
Skill complète : deux tours, le plancher actuel, donneraient 354 pour 429, 662, 537 et 843 réels. Le nombre de tours compte
donc autant que leur prix : médiane 3,5, soit 619. Texte seul : médiane 1.

## Discipline (entrer)

1. **Échec** : E-113, vécu (registre/0072, « Clôture »).
2. **Plus léger** : script, le calcul ; règle, la forme du tableau et la multiplication.
3. **Pour qui** : tout chantier estimé. Lieu : outil, skill chantier, convention du registre.
4. **Un seul endroit** : « Estimation » de la skill ; l'étape 10 y gagne la forme du tableau, déjà dû.
5. **Forme** : impératif, « à l'essai ».

## Spec

Spec relue avec celle de registre/0078, qui donne le compte.

Fichiers : `modele/outils/ecart_chantier.py`, `outils/test_ecart_chantier.py`, `global/skills/chantier/SKILL.md` (1.19),
`modele/registre/0000-convention.md`, `guide/outillage.md`, `CHANGELOG.md`, `ECHECS.md` (E-113), six fiches closes,
cette fiche.

1. **Lire les tours.** Hors bloc de code, un tableau dont l'en-tête a `Tour` puis `Verdict` pour deux premières cellules, majuscules ignorées ;
   le nombre de tours est celui de ses lignes de données dont la première cellule est un entier positif, chaque ligne comptée. Plusieurs tableaux : le
   dernier qui a un tour. Aucun : tours inconnus.
2. **Rendre la revue par tour.** Dans `--ecart`, par méthode, sous la ligne `revue`, une ligne
   `  revue par tour : N, tours : T (n fiches sur M)` : N, médiane de la revue divisée par les tours, arrondie comme les
   autres ; T, médiane du nombre de tours, au demi près (`3`, `3,5`) ; sur les fiches affichées qui ont les deux ; M comme pour les rôles. Aucune : pas de ligne. Le reste de la sortie ne change
   pas.
3. **Fiches closes.** Un tableau `| Tour | Verdict |` ajouté à 0048, 0054, 0056, 0060, 0061 et 0068, d'après leur
   texte, sans toucher au reste. 0062 n'a pas de relevé par rôle : rien.
4. **Skill.** « Estimation » : `revue` vaut la médiane par tour multipliée par les tours prévus, partis du nombre médian,
   ajusté et dit, jamais sous le plancher de deux pour du code. `revue` excepté des « médianes contiennent déjà ». Sans
   cette ligne, diviser la revue des fiches closes par leurs tours, lus dans la fiche. Étape 10 : la ligne par tour va
   dans un tableau dont les deux premières colonnes sont `Tour` et `Verdict`.
5. **Convention du registre**, « Mesure » : la même règle en une phrase, et la forme du tableau.
6. **Migration** : `guide/migration.md` appartient au chantier 0073 ; la ligne à y ajouter (recopier
   `ecart_chantier.py`) est donnée à la session maître dans « prêt ».

Cas de la règle réutilisée (`roles_de`, registre/0058) : bloc de code, pour les rôles, non regardé ; pour les tours,
regardé, une fiche pouvant citer un gabarit. Dernier bloc : idem. Fiche partielle ou écartée : hors du calcul, inchangé.

### Critères

- C1 : médiane paire et impaire, arrondi au demi vers le haut ; fiche sans tableau, ou sans rôle `revue`, exclue.
- C2 : nombre de tours médian entier et au demi. Tableau dans un bloc de code, en-tête d'une autre forme, ligne sans numéro : non comptés ; deux tableaux : le
  dernier ; zéro tour : jamais de division.
- C3 : aucune fiche avec les deux : sortie identique à celle d'avant.
- C4 : `--ecart registre` sur ce dépôt rend « 92, tours : 1 » en texte seul (5 fiches sur 5) et « 177, tours : 3,5 » en
  skill complète (4 sur 4).
- C5 : garde `--disque` à 0, versions des skills acceptées, CI `verifier-depot` verte.

Contrôle de masse : dû, analyse de texte ; la classe `Masse` du fichier de tests étendue aux tours.

## Tranché

Questionnaires du 2026-12-28, l'auteur, « Question par question » :

1. « A, calcul par l'outil », avec un tableau des tours ajouté à six fiches closes.
2. Spec, une seule branche et une revue commune avec registre/0078 : « Validées ».

## Construction

- **Tests d'abord**, agent neuf : classe `RevueParTour`, quatre tests, douze échecs (sous-tests compris), tous dus à la
  ligne absente ; C3 vert par nature. Test ancien révisé, par la session : `Masse.fiche_tiree` reçoit la clé `tours`, à 0.
- **Code**, par la session : `tours_de`, `ligne_par_tour`, `pluriel` dans `ecart_chantier.py`, 182 lignes. Vert au premier
  essai. Choix hors plan : cellules lues par `cellules`, donc accents graves ôtés, gras non reconnu ; clôture de code
  indentée comprise, comme `methode_de` ; un en-tête « Tour | Verdict » collé sous un autre tableau repart de zéro ; un
  tableau finit à la première ligne qui ne commence pas par `|`.
- **C4** : `--ecart registre` rend `revue par tour : 92, tours : 1 (5 fiches sur 5)` en texte seul et
  `revue par tour : 177, tours : 3,5 (4 fiches sur 4)` en skill complète.
- **Textes** : skill (« Estimation », étape 10), convention, `guide/outillage.md`, six fiches closes.

Cassures, agent neuf, une à la fois, sur les fonctions neuves de `ecart_chantier.py`. « Masse » : contrôle de masse.

| Famille | Cassure | Test qui rougit |
|---|---|---|
| bornes | `tours_de` : entier positif → `isdigit` | `c2_tableaux`, masse |
| absent | `tours_de` : `compte` part de 0 | masse |
| combiné | `tours_de` : un en-tête collé ne remet pas à zéro | masse |
| hors plan | `tours_de` : `cellules` → découpe brute | masse |
| geste | `tours_de` : tableau indenté ignoré | masse |
| bornes | `ligne_par_tour` : arrondi au pair | `c1`, masse |
| absent | `ligne_par_tour` : revue à 0 exclue | masse |
| combiné | `ligne_par_tour` : médiane de revue sur médiane de tours | `c1`, masse |
| hors plan | `ligne_par_tour` : M pris égal à n | `c1`, `c2`, masse |
| geste | `ligne_par_tour` : « ,5 » perdu | `c2_demi`, masse |
| bornes | `pluriel` : `> 1` → `> 0` | `c2`, `c4`, masse |
| bornes | `lignes_roles` : ligne après le dernier rôle | `c1`, masse |
| absent | `lignes_roles` : appel seulement s'il y a une valeur | équivalente, `ligne_par_tour` rend déjà une liste vide |
| combiné | `lignes_roles` : total sur toutes les fiches | masse |
| geste | `classer_fiche` : tours à 0 | `c1`, `c2`, masse |

`pluriel` : autres familles sans objet. Contrôle de masse, classe `Masse` de `python -m unittest
outils/test_ecart_chantier.py`, graines fixes, contre une version naïve : 8 120 cas (5 000 lectures, 3 000 registres en
mémoire, 120 sur disque), aucun écart. Non lus, hors spec : un tableau sans `|` initial, un bloc de code en `~~~`.

## Revue

Commune avec registre/0078, qui en donne le détail.

| Tour | Verdict | Portée | Défauts | Tests manquants | Même famille ou né d'une correction |
|---|---|---|---|---|---|
| 1 | NE PASSE PAS | complet | 2, de texte | 1 | sans objet |
| 2 | PASSE SOUS RÉSERVE | complet | 2, de fiche | 1 | 2 |

## Clôture

Relevé de l'outil et répartition : registre/0078, « Clôture ».

| Rôle | Estimé | Réel |
|---|---|---|
| session | 165 | 137 |
| spec | 45 | 64 |
| tests | 150 | 195 |
| code | 0 | 0, écrit par la session |
| revue | 105 | 149 |

545 / 465 = ×1,17. Cause de l'écart : aucune des quatre valeurs de la convention ne convient ; le prix des sous-agents est
sous-estimé, pas leur nombre. La revue avait été estimée à 107 le tour, d'après un seul chantier, au lieu de partir de la
médiane de la méthode (177) : 149 réels, entre les deux.

Mesure `M58-1`, rôle « revue », les deux fiches ensemble : 298 pour 210, ×1,42 ; référence ×1,87.

Tests : 21 dans `outils/test_ecart_chantier.py`. Tours de revue : 2. Remontées : 0. Décisions hors spec : les choix de
« Construction », et `Masse.fiche_tiree` révisée. Écart médian inchangé : les deux fiches sont de nature `defaut`, hors de
`--ecart`.

## Reste

- `guide/migration.md`, tenu par le chantier 0073 : une ligne à ajouter, donnée à la session maître. Un projet qui a déjà
  appliqué `M58-1` recopie `outils/ecart_chantier.py` et `outils/cout_chantier.py`, reprend « Mesure » de la convention, et
  ajoute un tableau `| Tour | Verdict |` à ses cinq dernières fiches closes de chaque méthode.
- Idée du relecteur, hors spec : `--ecart` pourrait signaler une fiche dont le tableau des tours n'a aucune ligne comptée.
- `outils/test_ecart_chantier.py` est à 500 lignes, le plafond : le prochain test ouvre un second fichier, à ajouter à
  `.github/workflows/controles.yml`.
- Mesure : `M58-1`, écart du rôle « revue », sur les cinq chantiers suivants.
