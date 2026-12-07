# 0016 — Les sessions cloud ne peuvent pas jouer ./verifier

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `modele` | `ouvert` | 50 | | `claude-opus-5-5` |

Groupe : vérification et crochets. Source : note de transmission du projet A (2026-12-07),
leçon 6.

## Constat

Au projet A, les machines cloud des sessions à part tournent en root, avec une version de Node
plus ancienne que celle du projet, et sans `node_modules`. Un test de droits sur un fichier
échoue sous root (`chmod` n'arrête pas root) ; le crochet `pre-push` bloque alors l'envoi. Deux
sessions sur trois bloquées ; l'une a dû attendre une phrase de l'auteur pour pousser. Décision
de l'auteur au projet A : « Pousser, la CI tranche » (la CI de la branche rejoue `./verifier`
complet hors root).

## Correctif proposé

Trois pièces, chacune séparable :

1. un script d'installation de l'environnement cloud dans le modèle (version de l'outil déclarée
   par le projet, installation des dépendances) ;
2. un test de droits se saute sous root, en le disant (`id -u` vaut 0) ;
3. le crochet `pre-push` reconnaît une machine cloud et laisse la CI de la branche trancher, en
   le disant ; la fusion dans la branche principale reste soumise à la CI verte.

## Où

`modele/` (script d'installation, emplacement à choisir) ; `modele/.githooks/pre-push` ;
`modele/verifier` (droits sous root).

## À tester

- Attendu : une session cloud pousse sa branche sans intervention de l'auteur.
- Mesure : sur une vague, sessions cloud bloquées à l'envoi.
- Essai : le projet A.

## Général ou particulier

Général pour 2 et 3 dès qu'un projet lance des sessions cloud. Le point 1 dépend de l'outil de
sessions cloud : à écrire contre sa documentation publique, à vérifier avant.

## Reste

- Trouver comment une machine cloud se reconnaît de façon sûre (variable d'environnement
  documentée), avant d'écrire le point 3.
