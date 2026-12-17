# 0060 — Architecte : racine servie déclarée

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 978 | | `claude-opus-5-5`, `claude-sonnet-5-5` |

Ouverte le 2026-12-17 depuis registre/0059 (bloc « Migration vers 4.8 », « Chantiers ») et E-93,
sur consigne de la session maître ; menée le même jour en session à part, skill chantier 1.13,
branche `chantier/0060` (worktree du harnais, branche renommée). Suite de registre/0049.

## Pourquoi

Un écran servi depuis un sous-dossier écrit ses liens depuis la racine du serveur
(`/design/jetons.css`). La carte de la skill architecte les lit depuis la racine du dépôt : aucun
ne se résout, et le poids servi se réduit à la page. Au projet A, chaque écran ressort entre 402 et
416 octets, sous 1 % de son budget : un écran peut dépasser 80 % sans que la carte le voie.

Lancer la carte sur le dossier servi (`--racine <dossier servi>`) corrige les liens, mais perd les
blocs déclarés et le reste du projet.

## But

- `blocs.json` déclare la racine servie ; chaque chemin « / » d'une page se lit depuis elle ;
- sans elle, le comportement reste identique ;
- la carte dit ce qu'elle ne compte pas : les fichiers ajoutés par un script d'enregistrement
  (manifeste, icônes, service worker). Le contrôle de poids du projet fait foi.

Hors périmètre, reporté au « Reste » : l'alerte et l'arbitrage des refactos quand un écran franchit
son seuil (changement de méthode).

## Lancement

Écart médian, `python -I modele/outils/cout_chantier.py --ecart registre` (2026-12-17) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0046, clos 2026-12-09 : cout_estime 352, cout_reel 732, ×2,08
  0048, clos 2026-12-09 : cout_estime 250, cout_reel 303, ×1,21
  0049, clos 2026-12-09 : cout_estime 555, cout_reel 1613, ×2,91
  0056, clos 2026-12-10 : cout_estime 60, cout_reel 306, ×5,10
  0062, clos 2026-12-17 : cout_estime 1685, cout_reel 1328, ×0,79
médiane : ×2,08
chantiers clos écartés :
  0006, clos 2026-11-27 : non recomptée
  0018, clos 2026-12-08 : partielle
  0042, clos 2026-12-09 : partielle
  0043, clos 2026-12-09 : partielle
  0044, clos 2026-12-09 : partielle
  0051, clos 2026-12-09 : partielle
  0052, clos 2026-12-09 : partielle
  0053, clos 2026-12-09 : partielle
  0055, clos 2026-12-10 : partielle
```

Estimation brute, par rôle : session (lecture, fiche, questionnaire, mesure, clôture) 120 ; regard
neuf et spec 70 ; scission de `carte.py` 40 ; tests 60 ; code 60 ; revue 80 ; corrections 20 ;
texte 20. Somme 470, × 2,08 = 978 (`python -c "print(round(470*2.08))"`).

Découpe : un mécanisme, les outils de la carte et leur texte. Pas de découpe.

Idées : ce dépôt ne tient pas de backlog. Lignes « remplacer » du registre pour ces fichiers
(`Select-String -Path registre/0*.md -Pattern 'remplacer'`, filtré sur
`carte|imports\.py|poids\.py|architecte`) : une ligne, registre/0056:19, sans rapport avec une copie.

Existant : registre/0049 (« Ce qui existe déjà ») vaut encore : aucun outil ne suit les modules
natifs et les cartes d'import pour sommer le poids servi d'un écran. Pas de nouvelle recherche : le
chantier ajoute un champ à un outil existant.

Architecte, `python -I global/skills/architecte/outils/carte.py --racine . --plafond-lignes 500
--paires 0` (extrait) :

```
Carte de structure : 190 fichier(s) lus par git ls-files.
10 bloc(s), plafond par fichier : 500 lignes, seuil d'alerte : 80 %.
Aucun fichier de blocs : un bloc par dossier de premier niveau. [...]
  global     sans budget     -       53           6691             392426  global/skills/architecte/evals/test_carte.py (465 l., 93 %)
```

`wc -l global/skills/architecte/outils/*.py` : `carte.py` 400, `imports.py` 255, `fichiers.py` 150,
`rendu.py` 135, `poids.py` 61, `doublons.py` 53. La limite de `carte.py` est 400 lignes (critère 11
de registre/0049, tenu par `test_carte_decoupe.py`) : marge 0 ; ajout estimé de 15 à 30 lignes dans
`carte.py`, 10 à 20 dans `imports.py`, 2 à 5 dans `rendu.py`. Architecte : appelée, deux cas : la
carte n'a aucun fichier de blocs, et l'ajout dépasse la moitié de la marge d'un fichier touché.

État de référence, sur `5960195` : `python -m unittest discover -s global/skills/architecte/evals` :
`Ran 120 tests in 7.405s`, `OK (skipped=3)` ; `python .githooks/garde_publication.py --disque` :
code 0. Le dépôt n'a pas d'autre vérification rapide.
