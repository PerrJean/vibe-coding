# 0000 — Convention

Modèle vibe-coding 4.8

Commune à tous les projets qui suivent le modèle. **En vigueur depuis le
2026-11-05** : les fiches antérieures gardent leur forme, leurs coûts et leur
numéro ; rien n'est renormalisé ni renuméroté.

## Un point = un fichier

`registre/NNNN-titre-court.md`, numéro à quatre chiffres, le plus grand
existant plus un, **un numéro par fichier** pour tout nouveau point. Un
sous-chantier reste une section de sa fiche. Une annexe vit hors de
`registre/`. Aucun index tenu à la main : la liste se calcule (`ls registre/`,
`grep`).

Des sessions parallèles : la session maître réserve les numéros, et la
consigne de chaque session nomme ceux qu'elle prend, ceux du registre des
échecs compris (à l'essai).

La fiche commence par :

```
# NNNN — Titre

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `<étape>` | `ouvert` | 120 | | `claude-opus-5-5` |
```

## Les six champs

| champ | valeurs |
|---|---|
| **nature** | `chantier` · `defaut` · `arbitrage` — trois, pas d'autre |
| **etape** | une valeur de la liste que ce projet déclare, ci-dessous |
| **statut** | `ouvert` · `en cours` · `interrompu` · `gelé` · `clos AAAA-MM-JJ` · `écarté AAAA-MM-JJ` · `remplacé par NNNN`, toujours écrit, jamais déduit |
| **cout_estime** | un nombre seul, en milliers de tokens, posé avant de commencer |
| **cout_reel** | un nombre seul, en milliers de tokens, relevé à la clôture par `outils/cout_chantier.py`, jamais déclaré par l'agent : entrée, création de cache et sortie, chaque réponse comptée une fois, sur la session du chantier et tous ses sous-agents ; les lectures de cache à part |
| **modele** | l'identifiant exact (`claude-opus-5-5`) ; plusieurs séparés par une virgule |

- Une cellule de coût ne porte **qu'un nombre** ; le détail par sous-chantier
  va sous le tableau.
- `cout_reel` reste vide tant que le point n'est pas clos. Un chantier se
  mène dans sa propre session à part. Mené dans une session maître, il se
  mesure entre bornes (`--depuis`, `--jusqua`), porte sous le tableau la ligne
  `Mesure : partielle (session maître)` et sort de l'écart médian. Un
  chantier clos qu'on ne peut recompter porte `Mesure : non recomptée
  (<raison>)`.
- Sous le tableau, dès le lancement, la ligne `Méthode : <valeur>` : `skill
  complète`, `texte seul` ou `session seule` (aucun sous-agent). La dernière
  ligne de ce nom fait foi.
- À la clôture, sous le tableau : la sortie de l'outil (total, cache, coût
  par rôle, part de reprise). Si `cout_reel` dépasse l'estimation
  (la dernière somme écrite sous le tableau, sinon `cout_estime`), la ligne `Cause de
  l'écart : <valeur>`, une valeur parmi `défaut évitable par le processus`,
  `incompréhension`, `périmètre ajouté`, `poste ou outil` ; les deux
  premières ouvrent une fiche `defaut` de méthode. Durée et allers-retours
  avec l'auteur : au bloc de vague du journal de méthode.
- `interrompu` (à l'essai) : un travail commencé, arrêté avant la fin, qu'aucune
  session ne reprend aussitôt ; `gelé` : une décision de ne pas avancer. Sous
  le tableau d'un point interrompu, la ligne `Branche : <branche>, <hash court
  du dernier commit de travail>, AAAA-MM-JJ, <raison>`. Le travail reprend sur
  cette branche.
- `remplacé par NNNN` marque une règle ou un arbitrage obsolète : on ne
  l'applique plus, on lit le point qui le remplace. Le point remplacé garde
  son fichier.

## Le tranché

Chaque fiche qui a reçu des réponses porte une section `## Tranché` : une
ligne par réponse, datée, avec qui a tranché. L'agent la consulte avant toute
question, et une question qui y figure n'est plus jamais présentée comme
ouverte.

## Étapes de ce projet

La convention commune n'en définit aucune : chaque projet déclare ici les
siennes, et `etape` ne prend que ces valeurs.

- `<etape-1>` : <ce qu'elle couvre>
- `<etape-2>` : <ce qu'elle couvre>

## Mesure

**Écart médian** : la médiane de `cout_reel / cout_estime` sur les cinq
derniers chantiers clos **de même méthode**, hors mesures partielles et non
recomptées, rendue par `outils/cout_chantier.py --ecart registre`, avec la
médiane de chaque rôle lue dans les relevés collés aux mêmes fiches. Une fiche
sans ligne `Méthode :` va au groupe `non notée`. La sortie donne aussi la revue
par tour et le nombre de tours, lus dans le tableau de la fiche dont les deux
premières colonnes sont `Tour`, un numéro seul, et `Verdict`, une ligne par tour.

**Estimation** : une ligne par rôle (session, spec, tests, code, revue,
corrections, essai, autre), partie de la médiane du rôle et ajustée à la taille
du chantier ; la revue vaut sa médiane par tour multipliée par les tours
prévus ; `cout_estime` est leur somme, jamais multipliée par l'écart
médian, qui sert de contrôle. La fiche colle la sortie de la commande. Un lot
de n points s'estime point par point. La clôture relève le coût par rôle et la
part de reprise par l'outil, les compare à l'estimation et recalcule l'écart.

**Recalibrage tous les 30 points clos**, avec cinq chiffres et un arrêt
possible :

1. ratio coût réel sur coût estimé (seuil 2) ;
2. part de défauts parmi les points clos (seuil 30 %) ;
3. taille du plus gros fichier (seuil : toute croissance continue) ;
4. durée de l'exécution la plus lente ;
5. lignes supprimées par ligne ajoutée.

Budget de l'outil qui sert à faire l'outil : **plafond 15 %**.
