# 0058 — Estimation par rôle, revue à deux tours, écart médian par méthode

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-26` | 1100 | 1390 | `claude-opus-5-6`, `claude-sonnet-5-6` |

Ouverte le 2026-12-10 par la session maître, non lancée. Origine : un retour du projet A (son
registre, fiche de tri du 2026-12-10), collé par l'auteur.

## Constat

- Au projet A, six chantiers clos le même jour, menés par la skill chantier complète, ont coûté
  ×2,65 à ×5,38 leur estimation : 1 599 estimés, 5 928 réels (chiffres du projet).
- Chaque sous-agent lit 170 à 300 milliers de tokens du projet avant tout travail ; l'estimation
  brute ne le compte pas.
- La revue s'estime à un tour ; il y en a eu trois dans quatre chantiers sur six.
- L'écart médian mêle des chantiers sans sous-agent (×0,75) et avec (×2,65 à ×5,38) : il est
  passé de ×0,75 à ×3,62 en un jour.
- Dans ce dépôt : 0055, texte seul, ×3,15 (relecture de la spec non comptée) ; 0056, ×5,1 ;
  l'écart médian est passé de ×1,21 à ×2,08 (`python -I modele/outils/cout_chantier.py --ecart
  registre`, registre/0056).
- La troisième cause, les cassures que seule la revue trouve, est registre/0054.

## À faire

- Skill chantier, étape 1 : une estimation brute par rôle (spec, tests, code, revue,
  corrections) ; chaque sous-agent à son coût fixe mesuré (coût par rôle de
  `outils/cout_chantier.py` sur les chantiers clos) plus son travail ; la revue à deux tours par
  défaut.
- Écart médian calculé sur les seuls chantiers de même méthode (skill complète, texte seul,
  session seule) : la méthode notée dans la fiche, et `cout_chantier.py --ecart` qui les sépare.
- Complété par registre/0059 : l'estimation brute s'écrit dans la fiche, l'écart médian ne sert
  qu'au tri (au projet A, des `cout_estime` déjà corrigés et d'autres bruts faussaient la
  médiane) ; la spec a sa ligne parmi les rôles (un chantier l'avait omise).
- Complété le 2026-12-18 (E-102) : l'essai et les contrôles (essai sur une copie jetable, contrôles au
  hasard, rejeux, projet d'essai) forment un rôle de l'estimation brute ; un projet d'essai se
  dimensionne sur les projets réels.
- Passer par `DISCIPLINE-DES-REGLES.md`.
- Ordre : ne pas lancer le même jour que 0054, ni le même jour que le premier chantier sous le
  modèle d'exécution Sonnet, pour que chaque mesure dise ce qui agit.

- Complété par registre/0070 : neuf fiches closes du projet A au-delà du double de leur estimé ; sur ses
  onze derniers chantiers de code, écart médian ×1,35, trois au-delà de ×1,5, la revue à 30 % du total.

## Mesure

`cout_reel / cout_estime` sous 1,5 sur les cinq chantiers suivants, au projet A et dans ce dépôt.

- Complété par registre/0071 : ×2,88 (1 972 pour 684) ; revue 843 pour 110 estimés, en quatre tours ; tests et
  cassures 464 pour 100. Premier chantier de code mené avec les cassures de la skill 1.15 : leur coût entre
  dans l'estimation par rôle.

## Lancement

Lancée le 2026-12-26 avec registre/0077, en un chantier, en session unique qui fusionne elle-même, skill
chantier 1.16, branche `chantier/0077` (worktree du harnais, branche renommée), partie de `95144ce`. Modèle
de plan : `claude-opus-5-6`.

Deux écarts acceptés par l'auteur au lancement, et leur effet sur la mesure :
- **le même jour que 0054 et 0071**, contre « Ordre » ci-dessus : les cinq prochains chantiers mesureront
  ensemble 0054, 0066, 0071, 0077 et 0058. Un `cout_reel / cout_estime` plus bas ne dira pas seul lequel agit :
  lire à part l'estimation par rôle (0058), les tours et familles répétées (0054, 0066, 0077) ;
- **plafond de trois sessions du poste atteint**, le projet A au travail : durées de poste et attente du verrou
  non comparables ; les bancs complets se jouent en CI.

Méthode : skill complète

Écart médian avant ce chantier, `python -I modele/outils/cout_chantier.py --ecart registre` :

```
  0062, clos 2026-12-17 : cout_estime 1685, cout_reel 1328, ×0,79
  0061, clos 2026-12-18 : cout_estime 570, cout_reel 418, ×0,73
  0068, clos 2026-12-18 : cout_estime 702, cout_reel 2271, ×3,24
  0054, clos 2026-12-26 : cout_estime 500, cout_reel 652, ×1,30
  0071, clos 2026-12-26 : cout_estime 684, cout_reel 1972, ×2,88
médiane : ×1,30
```

Coût par rôle des fiches closes de ce dépôt (leurs blocs « rôles : »), en milliers de tokens. Skill
complète : 0049, 0060, 0068, 0071. Texte seul : 0048, 0054, 0056, 0061.

| Rôle | Skill complète, médiane | Texte seul, médiane |
|---|---|---|
| session | 453 | 215 |
| spec | 170 | 80 |
| tests, cassures comprises | 280 | — |
| code | 177 (3 fiches) | — |
| revue | 546 | 81 |

Par sous-agent, 109 lancés par les chantiers de ce dépôt (lecture des transcriptions, script jetable),
médiane : spec 116, tests 185, code 112, revue 109 par tour.

Estimation brute par rôle, la première faite ainsi : 1 100, sans multiplier par l'écart médian.

| Rôle | Estimé | Pourquoi |
|---|---|---|
| session | 450 | médiane ; trois mécanismes, beaucoup de texte |
| spec | 120 | une relecture |
| tests | 180 | deux agents, petits : un module de 95 lignes, puis ses cassures |
| code | 60 | un module, une centaine de lignes |
| revue | 250 | deux tours, dont un ciblé |
| corrections | 40 | un retour |
| essai | 0 | l'outil se joue sur le registre de ce dépôt, par la session |

Idées : pas de backlog ; aucune ligne « remplacer » ne touche les fichiers du chantier (`grep -n remplacer
registre/*.md`). Architecte : `carte.py --racine .` : aucun fichier de blocs, cas 1, appel dû.
`ecart_chantier.py` a 95 lignes, ajout estimé 90, plafond 500 ; `cout_chantier.py` 472, ajout 2 ;
`outils/test_cout_chantier.py` 499, donc les tests neufs vont dans `outils/test_ecart_chantier.py`. Une seule
place possible, le module du mode `--ecart` : pas de décision à ouvrir ; structure relue avec la spec.

État de référence, sur `95144ce` : garde `--disque` code 0 ; `controler_versions_skills.py` accepté ;
`test_cout_chantier.py` 23 tests verts ; CI de la principale 51988143111.

Existant : 0049 à 0062 ont cherché les outils de mesure de coût ; ici, un ajout à un outil du dépôt.

## Discipline (entrer)

| | Corriger à tous les endroits | Geste conseillé essayé | Fusion publique en CI | Estimation par rôle | Écart par méthode |
|---|---|---|---|---|---|
| 1. Échec | E-110 (0071, tour 3) | E-110 (0071, tour 2) | E-109 | E-102 ; 0071 ×2,88 | six chantiers du projet A, ×0,75 à ×3,62 en un jour |
| 2. Plus léger | aucun script ne sait que deux phrases disent la même chose | jugement : règle | règle ; le crochet du modèle n'a rien à changer, l'arbre redevient celui du commit vert | les chiffres : script ; la taille du chantier : jugement | script |
| 3. Pour qui | tout chantier | tout chantier dont un message ou une règle conseille un geste | dépôt public avec CI | tout chantier | tout chantier |
| 4. Un seul endroit | « Cassures et verdict » ; « Texte seul » y renvoie | idem | « Envoi et CI » ; les autres textes en une phrase | étape 1 ; la convention renvoie à l'outil | convention, « Mesure » |
| 5. Forme | impératif | impératif | impératif | impératif | impératif |

Toutes « à l'essai », sur décision de l'auteur, comme celles qu'elles complètent.

## Spec

Écrite avec l'option recommandée de chaque question ; une autre réponse change le point qu'elle nomme.
Spec relue par un agent neuf (rôle spec) : 15 points, dont 5 bloquants, 15 repris.

1. **Corriger à tous les endroits** (0077, A). Skill chantier, « Après NE PASSE PAS » : quand le défaut est
   dans un texte (message, conseil, règle, doc), relever par une commande tous les endroits qui disent la même
   chose, cherchés par le geste et ses mots, non par la phrase exacte ; coller la commande et sa sortie dans la
   fiche ; corriger chacun, ou n'en garder qu'un et y renvoyer. Avant le tour suivant. « Texte seul », étape 7,
   y renvoie.
2. **Geste conseillé** (0077, B). Même section : une commande ou un geste qu'un message, une règle ou une doc
   conseille s'essaie dans un dépôt jetable avant d'être écrit, dans le cas simple et dans celui où une autre
   session a agi entre-temps (fichier neuf ou modifié à l'index, principale avancée). Non jouable : l'écrire
   dans la fiche et le dire au relecteur. « Texte seul », étape 7, garde son déroulé et y renvoie.
3. **Fusion publique en CI** (0077, C). Dépôt public avec CI, principale avancée depuis l'intégration : la
   branche l'intègre (`git merge --no-ff`), est renvoyée, et la fusion attend sa CI verte ; son arbre est alors
   celui du commit vert, rien ne se rejoue à la fusion. Qui fusionne choisit la branche et n'en fusionne
   aucune autre pendant sa CI ; la principale avance quand même : recommencer. Intégration sans conflit : pas de nouveau tour de revue ; conflit : un tour ciblé, comme
   aujourd'hui. Fait par la session de la branche ; archivée, par qui fusionne, dans le worktree de la branche.
   C'est une quatrième cause de renvoi ; sans conflit, la fiche reste close, la cause seule y est notée.
   Dépôt privé ou sans CI : inchangé. Dans un projet au crochet du modèle, l'intégration hors de la principale
   joue `./verifier --fusion` sur le poste (`pre-merge-commit`) : le crochet ne change pas ici, voir « Reste ».
   Endroits : skill (étape 9 ; « Dépôt public », dont « Restent dus » ; « Envoi unique », « une seule fois » ;
   « Renvoi » ; « Fusion dans la principale » ; « Session à part », dont « ne demander à aucune branche »), `modele/SESSIONS_PARALLELES.md`, `CLAUDE.md` de ce dépôt (« Git », « Preuve »),
   `guide/plus-loin.md` (« Elle ne fait pas réintégrer », « Elle ne fusionne pas »), `guide/outillage.md`, `guide/migration.md`. Les puces communes de
   `SESSIONS_PARALLELES.md` et du `CLAUDE.md` restent mot pour mot les mêmes.
4. **Méthode notée.** Une ligne `Méthode : <valeur>` sous le tableau, posée au lancement : `skill complète`
   (étapes 5 à 7 jouées), `texte seul`, `session seule` (aucun sous-agent). Elle se corrige si la méthode change
   en route. Lue sur la dernière ligne qui commence par `Méthode :`, hors bloc de code ; valeur sans accent grave,
   point final ni parenthèse qui suit, majuscules ignorées. Pas de colonne : `./verifier` et `lire_projets.py` lisent les six champs.
5. **`--ecart` par méthode** (`ecart_chantier.py`). Les fiches retenues se groupent par méthode, dans l'ordre
   ci-dessus, puis `non notée` (ligne absente ou valeur inconnue) ; un groupe vide ne s'affiche pas. Par
   groupe : une ligne `méthode <valeur> :`, les cinq dernières fiches (date puis numéro) au format actuel, la
   ligne `médiane :`, l'avertissement « moins de cinq », puis le coût par rôle. Les fiches écartées restent en
   une seule liste, à la fin. Aucune médiane tous groupes mêlés. Aucune fiche retenue : la ligne actuelle.
6. **Coût par rôle dans `--ecart`.** Pour les mêmes cinq fiches, lire dans chacune le bloc collé de l'outil :
   après une ligne `rôles :` seule, les lignes `  <rôle> : N (M)` d'un rôle connu, jusqu'à la première qui n'en
   est pas une. Plusieurs blocs : le dernier. Rendre `rôles, médiane des fiches qui le portent :` puis une ligne
   par rôle, dans l'ordre de l'outil (`ROLES` passé en argument à `mode_ecart`, sans import inverse) : médiane arrondie, en milliers, et `(n fiches sur N)`, N comptant les
   fiches qui ont un bloc. Aucune : `rôles : aucun relevé`. Les blocs `rôles par modèle :` et `prix par
   rôle :` ne se lisent pas.
7. **Rôle `essai`** (E-102) dans `cout_chantier.py` : radical « essai » ajouté à la table, premier mot connu
   de la description, comme les autres radicaux. Un sous-agent « chantier 12 : essai des tests » passe donc de
   `tests` à `essai` ; « tests : essai » reste à `tests`. Une sortie sans ce mot ne change pas.
8. **Estimer** (skill, étape 1). Écrire la méthode, coller la sortie de `--ecart`, puis une estimation brute
   par rôle : session, spec, tests (cassures comprises), code, revue, corrections, essai, autre
   (recherche, mesure). Un projet d'essai se dimensionne sur les projets réels (E-102). Chaque rôle part de sa
   médiane pour la méthode, ajustée à la taille du chantier, la raison en quelques mots ; un rôle sans objet
   vaut 0, dit. Pas de médiane : le rôle d'une fiche close comparable,
   sinon un ordre de grandeur, dit comme tel. Revue : deux tours au moins pour un
   chantier de code. Lot : chaque point ajoute son travail, le coût fixe d'un sous-agent ne compte qu'une fois.
   `cout_estime` déjà posé : le garder, écrire la nouvelle somme sous le tableau, c'est elle
   que juge la cause de l'écart. Sinon
   `cout_estime` est la somme, sans multiplication : les médianes par rôle contiennent déjà les tours réels.
   L'écart médian de la méthode devient un contrôle : au-delà de ×1,5, dire quel rôle dépasse et corriger sa
   ligne. Étape 3, idée intégrée : elle s'ajoute aux rôles qu'elle touche. Étape 10 : comparer rôle par rôle,
   et nommer `essai` parmi les rôles d'une description ; de même dans la convention.
   « Texte seul » : même estimation, avec ses médianes. Convention : `cout_estime`, « Mesure » réécrits.
9. **Fiches closes de ce dépôt.** La ligne `Méthode :` s'ajoute aux 14 fiches que l'écart retient, sans toucher au
   reste. Skill complète : 0025, 0038, 0046, 0049, 0060, 0062, 0068, 0071 ; texte seul : 0037, 0039, 0048, 0054,
   0056, 0061. 0062 n'a pas de bloc `rôles :` : ses rôles ne comptent pas, accepté. Un projet qui adopte marque
   ses cinq dernières par méthode ; un groupe `non notée` y reste, c'est normal.
10. **Autour** : skill chantier 1.17 ; `guide/outillage.md`, en-tête et aide de `cout_chantier.py` ; CHANGELOG ; `ECHECS.md`, E-110 neuf, E-102 et E-109 complétés ; actions
    `M58-1` (outil, convention) et `M77-1` (puces), `M71-1` alignée ; gabarit du journal ; test joué en CI.

Liste d'équivalence (points 3, 5 et 8 remplacent un contrôle) :

| Garantie d'avant | Après | Écart à accepter |
|---|---|---|
| Fusion quand la principale a avancé : vérifiée sur le poste | vérifiée par la CI de la branche, dépôt public seul | une CI et son attente en plus par fusion de ce cas ; au crochet du modèle, une suite sur le poste à l'intégration, comme avant à la fusion |
| Rien de non jugé n'entre dans la principale | inchangé : l'arbre fusionné est celui du commit vert | aucun |
| `cout_estime` corrigé par les dépassements passés | médianes par rôle, qui contiennent ces dépassements | un rôle oublié n'est plus rattrapé par un facteur : tous sont nommés |
| Une médiane sur cinq chantiers | une par méthode | « moins de cinq » plus souvent |
| `cout_estime` ancien, brut ou corrigé selon la fiche | gardé tel quel | la médiane d'écart les mêle encore, le temps de cinq chantiers ; les médianes par rôle, seules à servir au calcul, n'en dépendent pas |

### Critères

- C1. Trois fiches de méthodes différentes : trois groupes, chacun sa médiane, dans l'ordre du point 4.
- C2. Six fiches d'une méthode et une d'une autre : les cinq dernières de la première, la seconde présente.
- C3. Ligne absente, valeur inconnue, « Méthode » citée au milieu d'une phrase, ligne dans un bloc de code :
  groupe `non notée`. Deux lignes : la dernière ; accents graves, point, parenthèse, majuscule : lues.
- C4. Coût par rôle : médiane paire et impaire, rôle porté par une partie des fiches, bloc absent, deux blocs,
  blocs « par modèle » et « prix » ignorés, fiche hors des cinq dernières ignorée.
- C5. Fiches partielles, non recomptées, sans coût : écartées comme avant, une seule liste.
- C6. « essai : … » et « chantier 12 : essai des tests » : rôle `essai` ; « tests : essai » : `tests` ; les tests de `test_cout_chantier*.py` restent verts, sauf la
  liste des rôles si elle doit changer, dit test par test.
- C7. `--ecart registre` sur ce dépôt après le point 9 : aucun groupe `non notée`.
- C8. Aucun texte en vigueur (`global/`, `modele/`, `guide/` hors sections de versions publiées, `CLAUDE.md`,
  `README.md` ; ni CHANGELOG ni registre) ne multiplie l'estimation par l'écart médian ni ne juge sur le poste une fusion
  d'un dépôt public à principale avancée : commandes et sorties dans la fiche.
- C11. La skill porte les points 1 et 2 à un seul endroit, « Texte seul » y renvoie (`grep -n`) ; le geste du
  point 3 (intégrer, renvoyer, fusionner, principale avancée deux fois) joué dans un dépôt jetable, sortie collée.
- C9. Puces communes identiques (`diff`) ; `modele/CLAUDE.md` et `global/CLAUDE.md` à 400 mots au plus.
- C10. Garde `--disque` 0, versions des skills, `test_migrations.py`, CI `verifier-depot` verte.

Contrôle de masse : dû, analyse de texte ; registres tirés à graine fixe, contre une version naïve de la
lecture et des médianes.
Cas des règles réutilisées : raisons d'écart et tri de `ecart_chantier.py` (C5) ; premier radical connu d'une
description (C6) ; trois causes de renvoi et tour ciblé après conflit (point 3).

## Tranché

- 2026-12-26, l'auteur, après le quatrième tour : « Restreindre, vérifier » ; un refus de plus retire la tête
  détachée, sans nouveau tour. Fusion pendant deux chantiers du projet A : « Oui, fusionner ».
- 2026-12-26, l'auteur, après le troisième NE PASSE PAS : « Corriger, un tour de plus ».
- 2026-12-26, l'auteur, dans la discussion : « lance 0072 dès que 0077 est fusionné ».
- 2026-12-26, l'auteur, au questionnaire du chantier, « Question par question », chaque fois l'option
  recommandée : découpage, « Un seul chantier » ; estimation, « Somme par rôle », sans multiplier par l'écart ;
  chiffres, « Calculés par l'outil » ; défaut dans un texte, « Chercher partout » ; geste conseillé, « Avant de
  l'écrire » ; fiches closes, « Oui, les 14 » ; spec « Validée ».
- 2026-12-26, l'auteur, au lancement : le même jour que 0054 et 0071, et malgré le plafond de trois sessions.
- 2026-12-26, l'auteur, au questionnaire de la session maître : prochain chantier de méthode, « 0077 avec
  0058 ». Pas le même jour que 0054 et 0071 (« Ordre »).
- 2026-12-10, l'auteur du dépôt : ouvrir la fiche (correctif demandé par le retour du projet A).

## Construction

- **Tests d'abord**, agent neuf : `outils/test_ecart_chantier.py`, 7 tests, 20 échecs (sous-tests compris), tous
  dus au comportement absent ; C5, d'avant ce chantier, déjà vert. Aucun test ancien révisé.
- **Code**, agent neuf : `methode_de`, `roles_de`, `lignes_roles`, `lignes_groupe` ; rôle `essai`. Vert au premier
  essai. Choix hors plan : une ligne ``` indentée ouvre un bloc ; la parenthèse finale s'ôte depuis la première
  « ( » ; un rôle répété garde sa dernière valeur ; un bloc jamais refermé cache la suite.
- **Textes**, par la session. Tests branchés dans `controles.yml`.

**Geste conseillé essayé** (point 3), dépôt jetable avec dépôt distant et worktree de branche :

| Cas | Résultat |
|---|---|
| principale non avancée | `git merge-base --is-ancestor` : code 0, fusion directe |
| une voisine fusionnée | code 1 ; intégration, renvoi, puis code 0 |
| une seconde voisine pendant la CI | code 1 de nouveau ; intégration refaite, puis code 0 |
| fusion après intégration | `git rev-parse HEAD^{tree}` égal à celui de la branche |
| fichier d'une autre session à l'index | `git merge --no-ff` refuse, code 2, rien d'ouvert, fichier intact ; après `git restore --staged`, code 0 |
| principale avancée sur la distante seule | mal jugé ici : `git fetch` seul ne suffit pas, la branche locale restant en retard (« Revue », tour 1) |

**Tous les endroits** (point 1, appliqué à la règle du point 3) : `git grep -nEi "fusion[^|.]{0,120}(sur le
)?poste|poste[^|.]{0,80}fusion|avant son commit" -- global modele guide CLAUDE.md README.md .claude`, 21 lignes.
Changées : skill, `CLAUDE.md` (deux), `SESSIONS_PARALLELES.md`, `plus-loin.md` (deux), `outillage.md`,
`migration.md`. Gardées : ce qui décrit le crochet, inchangé, et les sections de versions publiées.

**C8** : `git grep -nE "écart médian|multipli" -- global modele guide CLAUDE.md README.md` : plus aucune
multiplication ; restent la définition, le contrôle, et `migration.md` d'une version publiée.
**C9** : les quatre puces communes identiques (`diff`) ; `wc -w` : `modele/CLAUDE.md` 381, `global/CLAUDE.md` 400.

Cassures, agent neuf, une à la fois, sur `ecart_chantier.py` et le radical « essai » de `cout_chantier.py` à
`c293afd`. « Neuf » : non vue d'abord, test ajouté, qui rougit.

| Famille, fonction | Cassure | Test qui rougit |
|---|---|---|
| F2 `methode_de` | valeur exacte → préfixe | neuf, `methode_valeur_bloc_parentheses` |
| F3 `methode_de` | dernière ligne → première | `c3_ligne_lue` |
| F4 `methode_de` | clôture indentée ignorée ; bloc non fermé ne cache plus ; parenthèse depuis la dernière « ( » | neuf, le même |
| F2 `roles_de` | rôle inconnu accepté ; bloc vide écrase | `c4` |
| F3, F4 `roles_de` | en-tête collé non reconnu ; rôle répété, première valeur | neuf, `roles_blocs_colles_repetes_annotes_et_zero` |
| F5 `roles_de` | fin de ligne non vérifiée ; bloc jamais clos | neuf, le même ; `c4` |
| F1, F3 `lignes_roles` | arrondi au pair ; rôles triés | `c4` |
| F2 `lignes_roles` | valeur 0 omise | neuf, `roles_blocs_colles…` |
| F1 `format_ratio` | demi non ajouté | neuf, `ratio_au_demi_centieme` |
| F1, F3 `lignes_groupe`, `mediane` | médiane paire ; `<5` → `<=5` ; avertissement après les rôles | `c4`, `c2` |
| F1, F3 `lignes_ecart` | six dernières ; groupes réordonnés | `c2`, `c1` |
| F2 `lignes_ecart` | « : aucun » perdu | neuf, `aucune_ecartee_et_fichiers_hors_fiches` |
| F1, F3 `mode_ecart` | tri par numéro ; sans tri | `c2` |
| F2 `mode_ecart` | convention lue ; `match` → `search` | neuf, `aucune_ecartee…` |
| F3 « essai » | prioritaire dans la phrase | `c6` |
| F4 « essai » | radical « essa » ; cherché dans le mot | `c6`, complété |

Équivalentes, donc non vues : tri par date seule (`lister` trie déjà les noms, tri stable) ; fins de ligne
Windows gardées (absorbées par `strip`). Sans objet : F1 pour `methode_de` et `roles_de`, ni borne ni égalité ;
F2 pour `lignes_groupe`, les fiches sans coût étant écartées avant ; F4 pour `lignes_groupe`, `lignes_ecart` et
`mode_ecart`, aucun choix hors plan ; F5 pour les fonctions de rendu, aucune entrée collée.

Contrôle de masse, classe `Masse` de `python -m unittest outils/test_ecart_chantier.py`, graines fixes, contre
une version naïve : 8 120 cas (5 000 fiches, 3 000 registres en mémoire, 120 sur disque), aucun écart, environ 1 s.

## Revue

- Tour 1, complet, agent neuf, sur `e631a73`, CI verifier-depot 51992503521 verte (les cinq jobs, bancs et bash
  3.2 compris) : NE PASSE PAS, « le code est juste ». Un défaut de règle, trois remarques mineures, trois tests
  manquants ; dix cassures, dont trois non vues.

| Problème | Garde en défaut, autres endroits | Correction |
|---|---|---|
| Fusion : après `git fetch`, `--is-ancestor` lu sur la principale locale en retard répond « pas avancé » | aucune étape n'alignait la principale locale | l'aligner par `git merge --ff-only origin/<principale>` ; tout code non nul arrête ; jamais de `git pull` après un envoi refusé |
| `M58-1` oublie la puce « À la clôture » de la convention | `migration.md`, ligne de l'outil | ajoutée |
| `CLAUDE.md`, « Preuve » : la fusion manuelle semble valoir toujours | même puce | « Dans ce seul cas » |
| « relever sa ligne » ambigu | skill, « Contrôle » | « augmenter » |
| Trois cassures non vues : point avant la parenthèse, en-tête de bloc indenté, fiche hors UTF-8 | `methode_de`, `roles_de`, `classer_fiche` | trois tests ; les trois cassures rejouées rougissent |

Tous les endroits : `git grep -nE "is-ancestor|git fetch|git pull|ff-only|origin/<principale>|principale. locale" --
global modele guide CLAUDE.md README.md .claude` : dans les règles, seules les deux puces de la skill donnent ce geste ;
`global/hooks/maj-main.py` le fait aussi, avec ses propres gardes. « Envoi
unique » garde sa définition : la session d'une branche ne peut pas aligner la principale, elle lit la distante.

Geste corrigé, joué dans un dépôt jetable ; remplacé au tour 2 :

| Principale locale | `git merge --ff-only` | Ensuite |
|---|---|---|
| égale à la distante | 0 | `--is-ancestor` 0, fusion et envoi passent |
| en retard | 0, avancée | 1 ; intégration, puis 0, envoi accepté |
| en avance | 0 | 1, juste |
| divergée | 128 | arrêt |
| en retard, fichier étranger à l'index | 0 | 1 ; fichier gardé |
| en retard, fichier modifié en cause | 1 | `--is-ancestor` dirait 0, à tort : d'où l'arrêt ; fichier gardé |

- Tour 2, ciblé, agent neuf, sur `1ab3ae3`, CI verifier-depot 51993624371 verte : NE PASSE PAS, « le code est
  juste ». Deux défauts, nés de la correction du tour 1 ; deux remarques mineures ; aucun test manquant.
  - Dépôt sans distante : l'alignement échoue et la règle arrêtait toute fusion.
  - « Code 0 : la principale est à jour » faux quand `git fetch` échoue ou quand une autre branche est sortie.
  - Garde en défaut : un geste qui modifie la principale pour pouvoir la comparer. Corrigé en le retirant : la
    branche doit contenir les deux références, locale et distante, lues sans rien changer. L'alignement ne reste
    que pour un dépôt privé en retard. Tête détachée sur la principale admise, vue en relisant : la garde de
    worktree de l'application y oblige (`PASSATION.md`).
  - `except OSError` de `classer_fiche` retiré, cassure non vue : d'avant ce chantier, gardé au « Reste ».

Contrôle de masse du geste, qui aurait dû venir au tour 1 : la règle écrite pas à pas dans un script jetable et
jouée sur 36 dépôts, neuf états de la principale (égale, en retard, en avance, divergée, sans distante, `fetch`
impossible, autre branche sortie, tête détachée sur elle, détachée ailleurs), public ou privé, avec ou sans
fichier étranger à l'index. 24 fusions : arbre égal à l'arbre jugé, envoi accepté, fichier gardé, chaque fois.
12 arrêts, tous attendus.
D'où une phrase de plus au point 2, hors spec : un geste qui lit un état se joue sur chaque valeur de cet état.

- Tour 3, ciblé, agent neuf, sur `e4fa1c9`, CI verifier-depot 51994867632 verte : NE PASSE PAS, le troisième ;
  aucun code en cause. Arrêt, et question à l'auteur.
  - Bloquant, né de la correction du tour 2 : en tête détachée, une fusion avance HEAD, pas la principale locale
    que lisent les points 1, 2 et 4 ; la deuxième fusion s'arrête, ou le point 4 boucle.
  - Bloquant, d'avant ce chantier : « dernière CI verte » accepte une branche qui a un commit de plus que celui
    jugé.
  - Mineurs : refus de l'alignement pour un fichier modifié pris pour une divergence ; cause de renvoi du point 4
    absente de la liste.
  - Piste essayée hors du dépôt, règle écrite pas à pas dans un script, deux fusions de suite : lire HEAD, ce que
    la fusion fait avancer, au lieu de `<principale>`, et exiger la CI verte du commit de tête. 48 cas, 0 faute,
    16 arrêts, tous dus à un fichier modifié par une autre session, gardé chaque fois.
  - Corrigé tel qu'essayé : HEAD au lieu de `<principale>` ; CI verte du commit de tête ; refus pour un fichier
    modifié, arrêt, distinct de la divergence ; divergence nommée parmi les causes de renvoi ; envoi et lot en tête
    détachée ; « deux fois de suite » ajouté au geste conseillé. Autres endroits (`git grep -nE
    "is-ancestor|HEAD:|dernière CI est verte|tête détachée" -- global modele guide CLAUDE.md`) : aucun autre à changer.

- Tour 4, ciblé, agent neuf, sur `1d2a75f`, CI verifier-depot 51997002905 verte : NE PASSE PAS ; aucun code en
  cause. Arrêt, et question à l'auteur.
  - Deux bloquants, en tête détachée et dépôt privé : une tête détachée sur une autre branche passe le contrôle
    (né de la correction du tour 3) ; un conflit dans un lot pas encore envoyé boucle (même famille).
  - Mineurs : tête détachée en retard, ou sans distante ; étape 9, worktree retiré avant l'envoi ; refus pour un
    fichier non suivi non nommé.
  - Cause commune : la tête détachée, ajoutée par la session au tour 2, hors spec. Piste essayée : la restreindre
    au dépôt public, HEAD au hash exact de `origin/<principale>`, envoi aussitôt après chaque fusion. 64 cas, deux
    fusions de suite, conflits et tête ailleurs compris : 0 faute, 35 arrêts, dont 16 parce qu'un dépôt privé ne
    fusionne plus en tête détachée.
  - Corrigé tel qu'essayé ; étape 9 et fichier non suivi repris. Tête détachée hors de ce cas : arrêt.

- Tour 5, ciblé, agent neuf, sur `388767e`, CI verifier-depot 51998613779 verte : PASSE ; 22 scénarios de plus.
  Trois remarques mineures ; deux reprises sans nouveau tour : forme de l'envoi en tête détachée à l'étape 9
  (jouée par le relecteur), passage écrit de la branche sortie à la tête détachée (jouée par lui aussi). La
  troisième, `git branch -d` refusé depuis une principale locale en retard, au « Reste ».

| Tour | Verdict | Portée | Défauts | Tests manquants | Même famille ou né d'une correction |
|---|---|---|---|---|---|
| 1 | NE PASSE PAS | complet | 1, de règle | 3 | sans objet |
| 2 | NE PASSE PAS | ciblé | 2 | 0 | 2 |
| 3 | NE PASSE PAS | ciblé | 2 | 0 | 1 |
| 4 | NE PASSE PAS | ciblé | 2 | 0 | 2 |
| 5 | PASSE | ciblé | 0 | 0 | 0 |

## Clôture

`python -I modele/outils/cout_chantier.py --branche chantier/0077`, relevé avant le commit de clôture ; le coût de
registre/0077 y est compris :

```
sessions de la branche chantier/0077 : 1
  52cb0d20-a6fe-4b6b-b4a0-873e1a6a7945 : 2026-12-26T18:14:39Z → 2026-12-26T19:46:07Z, branches claude/chantier-0077-afb2e8, chantier/0077 ; coût 1390 (1390150)
fichiers lus : 1 session, 9 sous-agents, 0 ligne illisible
période : du 2026-12-26T18:14:41Z au 2026-12-26T19:46:07Z
total : 1390 (1390150 tokens : entrée, création de cache, sortie)
cache : 24103 (24102552 tokens lus en cache, hors total)
contexte le plus long : 396 (396252 tokens), session
rôles :
  session : 430 (429692)
  spec : 156 (156415)
  tests : 189 (189411)
  code : 77 (77332)
  revue : 537 (537300)
reprise : 38 % après la coupure du 2026-12-26T18:57:13Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0077 avec 0058, tour 1
modèles :
  claude-opus-5-6 : 1123 (1123407), cache 22367 (22366758)
  claude-sonnet-5-6 : 267 (266743), cache 1736 (1735794)
rôles par modèle :
  session, claude-opus-5-6 : 430 (429692)
  spec, claude-opus-5-6 : 156 (156415)
  tests, claude-sonnet-5-6 : 189 (189411)
  code, claude-sonnet-5-6 : 77 (77332)
  revue, claude-opus-5-6 : 537 (537300)
prix (table du 2026-12-26) :
  claude-opus-5-6 : 13,46 $
  claude-sonnet-5-6 : 1,13 $
  total : 14,59 $
prix par rôle :
  session : 8,33 $
  spec : 1,05 $
  tests : 0,85 $
  code : 0,29 $
  revue : 4,09 $
```

| Rôle | Estimé | Réel |
|---|---|---|
| session | 450 | 430 |
| spec | 120 | 156 |
| tests | 180 | 189 |
| code | 60 | 77 |
| revue | 250 | 537 |
| corrections | 40 | 0, faites par la session |
| essai | 0 | 0, joués par la session |
| total | 1 100 | 1 390 |

Réel sur estimé : ×1,26, sous le seuil de 1,5. Cause de l'écart : défaut évitable par le processus. Hors revue,
853 pour 850 estimés ; la revue, cinq tours pour deux, fait tout l'écart. Les tours 2 à 4 portent sur une seule
puce de règle : au tour 1 le geste n'était pas joué sur tous les états, et au tour 2 la session y a ajouté un cas
hors spec, la tête détachée, qui a causé les deux refus suivants. Fiche `defaut` due : registre/0078.

Tests : 17 dans `outils/test_ecart_chantier.py`, 57 dans `test_cout_chantier*.py`, 41 dans `test_migrations.py`.
CI de la branche avant la clôture : cinq, toutes vertes. Intégration de la principale : aucune, elle n'a pas
avancé. Remontées : 0. Hors spec : la phrase « chaque valeur de cet état, puis deux fois de suite », et la tête
détachée, restreinte sur décision de l'auteur. Critères : C1 à C6 par les tests ; C7 par la sortie ci-dessous ;
C8, C9 et C11 dans « Construction » et « Revue » ; C10 par la garde et la CI.

Écart médian recalculé, celui-ci compris, `python -I modele/outils/cout_chantier.py --ecart registre` :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
méthode skill complète :
  0060, clos 2026-12-17 : cout_estime 978, cout_reel 1169, ×1,20
  0062, clos 2026-12-17 : cout_estime 1685, cout_reel 1328, ×0,79
  0068, clos 2026-12-18 : cout_estime 702, cout_reel 2271, ×3,24
  0058, clos 2026-12-26 : cout_estime 1100, cout_reel 1390, ×1,26
  0071, clos 2026-12-26 : cout_estime 684, cout_reel 1972, ×2,88
médiane : ×1,26
rôles, médiane des fiches qui le portent :
  session : 456 (4 fiches sur 4)
  spec : 170 (4 fiches sur 4)
  tests : 262 (4 fiches sur 4)
  code : 93 (3 fiches sur 4)
  revue : 600 (4 fiches sur 4)
méthode texte seul :
  0039, clos 2026-12-08 : cout_estime 543, cout_reel 403, ×0,74
  0048, clos 2026-12-09 : cout_estime 250, cout_reel 303, ×1,21
  0056, clos 2026-12-10 : cout_estime 60, cout_reel 306, ×5,10
  0061, clos 2026-12-18 : cout_estime 570, cout_reel 418, ×0,73
  0054, clos 2026-12-26 : cout_estime 500, cout_reel 652, ×1,30
médiane : ×1,21
rôles, médiane des fiches qui le portent :
  session : 231 (5 fiches sur 5)
  spec : 80 (4 fiches sur 5)
  revue : 92 (5 fiches sur 5)
```

## Reste

- **Mesure** : cinq chantiers suivants, ici et au projet A (`M58-1`, `M77-1`), avec la réserve de « Lancement ».
- Au crochet du modèle, l'intégration de la principale dans une branche joue `./verifier --fusion` sur le poste,
  même en dépôt public, où la CI la rejuge : à alléger si un projet public issu du modèle le paie.
- `git branch -d` refusé depuis une principale locale en retard, après une fusion en tête détachée, si la branche
  n'a pas de suivi distant : rien n'est perdu ; aligner la principale d'abord.
- D'avant ce chantier : `classer_fiche` rend une fiche illisible (`OSError`) sans la nommer, et sans test.
- Inventaire de registre/0032 : CV-07, CH-06 et CH-36 changés, trois règles neuves ; à la prochaine révision.
