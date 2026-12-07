# 0017 — Fichiers à ajouts en fin de liste : fusion en union

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `modele` | `ouvert` | 30 | | `claude-opus-5-5` |

Groupe : vérification et crochets. Source : note de transmission du projet A (2026-12-07),
leçon 9. Reprend A5 et A16 de registre/0009, que la fiche 0021 laisse donc de côté.

## Constat

Au projet A, le journal et la passation faisaient conflit à presque chaque fusion (A5, A16) ; ils
sont passés en `merge=union` avec un contrôle des doublons. Ensuite, la section « À trier » du
fichier d'idées a fait conflit deux fois sur trois fusions : ajouts en fin de liste des deux
côtés.

## Correctif proposé

1. `modele/.gitattributes` : les fichiers où chaque session ajoute en fin de liste (passation,
   journal, idées) en `merge=union`, liste commentée et à compléter par le projet.
2. `./verifier` : échec sur un titre ou une rubrique en double dans ces fichiers, pour attraper ce
   que l'union recopie deux fois.

## Où

`modele/.gitattributes` ; `modele/verifier`.

## À tester

- Attendu : aucune fusion ne s'arrête sur ces fichiers.
- Mesure : conflits sur ces fichiers, sur les fusions d'une vague (`git log --merges` et notes de
  la session maître).
- Essai : le projet A.

## Général ou particulier

Général pour le mécanisme. La liste des fichiers dépend du projet : le modèle n'en déclare que
ceux qu'il fournit lui-même.

## Reste

- Vérifier quels fichiers à ajouts le modèle fournit déjà.
