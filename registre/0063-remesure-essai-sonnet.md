# 0063 — Remesure de l'essai Sonnet, sur douze chantiers

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `modele` | `clos 2026-12-17` | | | `claude-opus-5-5` |

Suite de registre/0062 (« Reste » : remesure au huitième chantier Sonnet). Demandée par l'auteur le
2026-12-17 (« Oui, remesure »), avant tout changement de méthode. Mêmes colonnes, même règle de
conclusion (0062, Tranché 3). Mesure seule : aucune règle ne change.

Le seuil était dépassé : le projet A compte douze chantiers clos avec Sonnet (champ `modele` de ses
fiches), les quatre de 0062 (0074, 0077, 0082, 0084) et huit nouveaux (0083, 0085, 0086, 0087, 0089,
0090, 0091, 0092). 0062, chantier de ce dépôt, est relevé à part : un autre projet.

## Méthode

- Coût : `python -I modele/outils/cout_chantier.py --branche <branche>`, puis la même avec
  `--prix-comme claude-opus-5-5`, le 2026-12-17 ; branche : celle que nomme chaque fiche du projet A.
- Lignes : `git diff --numstat <fusion>^1 <fusion>` au projet A, `.md` exclus ; fusions 0083 `3b1bb5f`
  et `e587e58`, 0085 `0dee8b4`, 0086 `3d4c6d0`, 0087 `1a6e06d`, 0089 `98dab3b`, 0090 `d9ee382`, 0091
  `2df7837`, 0092 `eb12e68`. Contrôle : la même commande rend 1 053 pour 0082, comme 0062.
- Qualité : section de clôture de chaque fiche, lue par la session (`git show main:<fiche>`).
- Médianes (`statistics.median`) et tests exacts de Fisher unilatéraux (`math.comb`) : script
  `python` sur les colonnes ci-dessous. Contrôle : il rend les 0,64 et 0,28 de 0062.

## Coût

Prix en dollars au tarif de l'API, pour comparer ; exécution = rôles tests, code et corrections.

| Fiche | Tokens (k) | Prix | Exécution $ | Part | Session $ | Revue $ | Au tarif d'Opus | Économie | Code + tests (l.) | $ / 100 l. |
|---|---|---|---|---|---|---|---|---|---|---|
| 0083 | 2108 | 31,39 | 6,02 | 19 % | 19,04 | 3,78 | 37,41 | 6,02 | 2469 | 1,27 |
| 0085 | 1606 | 20,74 | 2,84 | 14 % | 10,41 | 7,50 | 23,58 | 2,84 | 1588 | 1,31 |
| 0086 | 1289 | 18,31 | 1,79 | 10 % | 9,84 | 6,69 | 20,10 | 1,79 | 1009 | 1,81 |
| 0087 | 1330 | 18,36 | 2,53 | 14 % | 10,73 | 5,09 | 20,88 | 2,52 | 1461 | 1,26 |
| 0089 | 979 | 11,11 | 0,34 | 3 % | 8,46 | 2,31 | 11,45 | 0,34 | 241 | 4,61 |
| 0090 | 1277 | 12,98 | 2,06 | 16 % | 7,63 | 3,30 | 15,05 | 2,07 | 1347 | 0,96 |
| 0091 | 669 | 7,48 | 0,74 | 10 % | 5,70 | 1,05 | 8,22 | 0,74 | 258 | 2,90 |
| 0092 | 1050 | 10,67 | 1,44 | 13 % | 6,58 | 2,64 | 12,12 | 1,45 | 638 | 1,67 |

Dans 0089 et 0091, Sonnet n'a écrit que les tests ; le code, de quelques lignes, est de la session.

| Médiane | Opus seul (7) | Sonnet, 0062 (4) | Sonnet, tous (12) |
|---|---|---|---|
| Prix d'un chantier | 19,81 $ | 17,51 $ | 17,27 $ |
| Lignes de code et de tests | 1411 | 1117,5 | 1117,5 |
| Prix pour 100 lignes | 1,53 $ | 1,34 $ | 1,34 $ |
| Session | 8,40 $ | 12,43 $ | 10,12 $ |
| Revue | 3,62 $ | 3,73 $ | 3,54 $ |
| Part de l'exécution | 32 % | 8 % | 12 % |

Économie directe : 3 à 16 % du prix au tarif d'Opus, médiane 11 % ; au total 26,97 $ sur 232,02 $.
Prix total rapporté aux lignes totales : 1,43 $ pour 100 lignes avec Opus seul, 1,46 $ avec Sonnet :
l'avantage des médianes ne se retrouve pas dans les totaux.

## Qualité

| Fiche | Revue au 1er tour | Tours | Remontées | CI rouges | Grave au 1er tour | Cassures avant la revue |
|---|---|---|---|---|---|---|
| 0083 | PASSE | 1 | 0 | 1 (test trop rapide) | non | non dit |
| 0085 | NE PASSE PAS | 4 | 0 | non dit | oui (résultat selon l'ordre des entrées) | oui, 41 |
| 0086 | NE PASSE PAS | 3 | 0 | non dit | non | non dit |
| 0087 | NE PASSE PAS | 3 | 0 | non dit | oui (identifiant en clair dans une commande de la doc) | par l'agent des tests, hors du code réel |
| 0089 | NE PASSE PAS | 3 | 0 | non dit | non | oui, 14 |
| 0090 | NE PASSE PAS | 3 | 0 | non dit | non | oui, 62 |
| 0091 | PASSE | 1 | 0 | non dit | non | non dit |
| 0092 | NE PASSE PAS | 3 | 0 | non dit | non | oui, 63 |

0083 et 0075 : la revue de code seule, la relecture à froid de l'écran comptée à part.

| | Opus seul (7) | Sonnet (12) | Fisher |
|---|---|---|---|
| Revue passée au premier tour | 1 | 2 | 0,77 |
| Tours de revue, médiane | 3 | 3 | |
| Problème grave au premier tour | 1 | 4 | 0,37 |
| Remontées | 0, deux non dites | 0 | |

Le problème de 0087 est dans un texte, écrit par la session : sans lui, 3 sur 12 (Fisher 0,53).

## Ce que 0062 n'avait pas vu

Les deux groupes ne diffèrent pas que par le modèle. Depuis sa fiche 0072 (2026-12-10), le projet A
fait casser le code par la session avant la revue : huit des douze chantiers Sonnet le disent (0074,
0077, 0082, 0084, 0085, 0089, 0090, 0092), aucun des sept chantiers Opus seul. Donc :
- une qualité égale peut cacher un Sonnet plus faible, rattrapé par cette passe ;
- une part du surcoût de la session vient de cette passe, pas de Sonnet ;
- davantage de chantiers n'y changera rien : il faudrait alterner les deux modèles à méthode égale.

Et pour registre/0054, qui propose cette même passe, confiée à l'agent des tests : sur ces huit
chantiers, aucun n'a passé la revue au premier tour, et la médiane reste à 3 tours. Les fiches
disent pourquoi : la passe visait les branches du code, et les relecteurs trouvaient ailleurs, aux
bornes, aux champs absents ou nuls (0084, 0085), dans le geste réel de l'utilisateur (0090), dans les
familles de cas combinés (0092, qui propose une version naïve de la spec comparée au code sur des
milliers de petits cas).

## Conclusion

- Moins cher : oui, d'environ 11 %, à coup sûr pour la seule part exécutée.
- Qualité : même nombre de tours, même part de revues passées, aucune remontée ; plus de problèmes
  graves au premier tour, dans le bruit (0,37), tous arrêtés par la revue.
- Recommandation : **garder** Sonnet en exécution et clore l'essai. La qualité égale n'est pas
  prouvée, mais rien ne montre de perte, et compter plus de chantiers ne trancherait pas. Le modèle de
  revue reste Opus : c'est lui qui arrête les problèmes graves.
- Le levier est ailleurs : la session et la revue pèsent plus que l'exécution, avec les deux modèles.

## Reste

- registre/0054 : à réécrire avant tout lancement, sur les leçons ci-dessus.
- registre/0061, à écrire : le projet A a ramené son `CLAUDE.md` de 1 137 à 400 mots en déplaçant des
  règles dans `.claude/rules/`, des fichiers que Claude Code charge selon le fichier touché. Une voie de
  plus que « un contrôle l'applique » (registre/0059, Tranché).

## Tranché

- 2026-12-17, l'auteur : « Oui, on garde » : Sonnet reste le modèle d'exécution (tests, code), Opus
  garde la spec et la revue ; l'essai est clos. Deux projets l'ont mesuré, comme le demande
  `DISCIPLINE-DES-REGLES.md` pour une règle commune : le projet A (douze chantiers) et ce dépôt (un
  seul, 0062, revue passée au premier tour). La section « Modèles » de la skill chantier (1.13) perd
  sa mention « à l'essai », sans autre changement.
