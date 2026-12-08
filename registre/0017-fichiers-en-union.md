# 0017 — Fichiers à ajouts en fin de liste : fusion en union

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `modele` | `en cours` | 30 | | `claude-opus-5-5` |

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

- Fichiers à ajouts que le modèle fournit : `PASSATION.md` seul (une section par session, skill
  `passation`). `SUJETS.md` reçoit des événements en fin de liste, mais sa carte se modifie en
  place : pas d'union, une ligne de la carte recopiée échapperait au contrôle des titres.
- 2026-12-07, fait au modèle : `PASSATION.md merge=union` dans `.gitattributes`, avec un
  exemple commenté ; `./verifier` échoue sur un titre en double sous le même parent, hors
  blocs de code, dans tout fichier en union.
- Écart 3 du retour du projet A (0026) : le projet nomme ses fichiers en union et contrôle aussi
  la ligne « Prochain sujet dû ». À la mesure, comparer son contrôle à celui du modèle (titres en
  double dans tout fichier que `.gitattributes` met en union) : un doublon que l'un attrape et
  l'autre non décide lequel garder.

## Tranché

- 2026-12-07, l'auteur du dépôt : « Une section par session ». Le gabarit `modele/PASSATION.md`
  suit la skill `passation` : une section datée par session, retirée à la fusion de sa branche,
  et « À décider » en tête. L'union et le contrôle des titres en double s'y appliquent.
