---
name: construire-ecran
description: Construire ou modifier un écran d'application (web ou PWA) en tenant un budget d'écran dès le plan : mesurer au plancher, après chaque élément ajouté, ce qui passe sous la ligne de flottaison, et poser l'arbitrage à l'utilisateur au moment où il se pose. Crée la couche de projet ecrans.json au premier écran. À charger quand l'utilisateur demande un écran nouveau, un état nouveau ou un élément de plus sur un écran (« ajoute X à l'écran », « plan d'écran », « construis l'écran »). Ne pas charger pour revoir un écran déjà construit (skill revue-ecran), pour un texte sans effet sur la mise en page, ni pour une app native sans DOM.
---

# Construire un écran

Version 1.5

Les règles du projet et les décisions de son registre priment sur cette skill.
`<skill>` : le dossier de ce fichier. Tout se construit et se mesure sur des données fictives.

## Fiche de contexte

Remplie par l'essai du 2026-12-07 (registre/0022 du dépôt vibe-coding).

- **Marche bien quand** : l'app sert ses écrans sur données fictives, action et verdict déclarés. Rejeu de 28
  versions de deux écrans d'une PWA : l'action sous la ligne (37 et 103 px) signalée dès la première version
  mesurable, trois jours avant sa correction ; mêmes chiffres que l'outil propre du projet.
- **Marche mal quand** : l'écran n'est pas servi par l'app (10 versions sur 28) ; verdict non déclaré (3 écrans sur
  5) ; sélecteur d'état qui ne trouve rien (« non mesuré »).
- **Conflits connus** : un projet qui a son propre outil mesure deux fois. Sous Git Bash, écrire
  `PLAYWRIGHT_BROWSERS_PATH` en `C:/…`.
- **Prérequis** : Node 24 ; Playwright et ses navigateurs dans le projet, sinon le navigateur intégré ; l'app servie
  sur données fictives ; `ecrans.json` complet.
- **Coût** : 1,5 s par mesure ; jusqu'à 42 s la première, à froid. Avec la skill, +56 % de temps.
- **Preuves** : 40 tests (`evals/`), dont 7 pour F15 à F20 et 2 pour l'appel par un lien, que n'a encore essayées aucun projet (registre/0024) ;
  5 erreurs de l'outil trouvées par l'essai, corrigées. Cas « ajouter une carte »
  joué avec et sans la skill : 5/5 contre 4/5 (sans elle, ni plancher ni hauteur utile).

## 1. La couche de projet

1. Lire `ecrans.json` à la racine du projet. Absent : le créer depuis `<skill>/gabarit-ecrans.json`.
2. `node <skill>/outils/budget.mjs --plancher` : la sortie liste les champs manquants. Les demander à
   l'utilisateur, en un questionnaire à choix, une option recommandée ; les écrire dans le fichier. Ne rien deviner.
   Champs et attributs : `references/couche-projet.md`.
3. Lire ce que la couche désigne : `charte`, `inventaire` (section de l'écran), `registre` (sections « Tranché »).
   Une décision du registre prime sur une règle du tronc.
4. Lire `references/regles.md` (F1 à F20, niveau de preuve, statut) et le fichier de chaque profil servi
   (`references/telephone.md`). Lire `references/etats.md` avant de lister les états.

## 2. Plan d'écran avec son budget

Au gabarit de plan du projet s'il en a un, sinon 5 à 10 lignes : tâche de l'écran, phrase-verdict, action
principale, blocs dans l'ordre. Plus, pour chaque profil servi :

```
Budget <profil> : hauteur utile <N> px (budget.mjs --ecran <nom>), fin du contenu prévue <M> px
Sous la ligne, prévu : <rien | tel bloc, coupé à la ligne>
États (F9, references/etats.md) : ceux qui existent ici, et comment chacun apparaît sur le fictif
```

Déclarer l'action, le verdict et la barre (attributs `data-ecran-*` ou `reperes`), l'écran et ses états
(`ecrans`) ; `longueur_variable` et sa raison si la longueur dépend des données.

Écran existant : garder la mesure de départ,
`node <skill>/outils/budget.mjs --ecran <nom> --sortie <scratchpad>/avant.json`.
Avant la validation du plan, lancer la carte de la skill `architecte` (commande de sa section « Mesurer ») et
appliquer les cas d'appel de la skill `chantier` (étape 1, point « Architecte ») ; dans un chantier dont la fiche a
déjà sa ligne « architecte : » pour cet écran, ne pas la relancer. Hors chantier (à l'essai), l'avis va avec le plan.
Dire au plan, pour chaque élément, « chargé à l'ouverture » ou « à la demande » (skill `chantier`, étape 4).

Attendre la validation du plan par l'utilisateur avant de coder.

## 3. Construire, un élément à la fois

Après **chaque** élément ajouté ou agrandi :

```
node <skill>/outils/budget.mjs --ecran <nom> --avant <scratchpad>/avant.json --sortie <scratchpad>/apres.json --ajout "<ce qui est ajouté>"
```

Ce qui est ajouté, la session le nomme (`--ajout`). S'il y a dépassement, le dire à l'utilisateur **tout de suite**,
avec le message de l'outil, complété de la recommandation :

> Ajouter X fait dépasser l'écran de N px (P %). Y passe sous la ligne. Options, de la moins chère à la plus chère :
> retirer, fusionner, replier, déplacer vers un autre moment, accepter le défilement avec un indice visible.
> Recommandation : …

- Les chiffres viennent de l'outil. La recommandation cite sa raison (règle, principe de la charte) ; l'utilisateur
  tranche ; chaque option se montre en avant / après.
- Un **interdit** (F1, F2) ne se propose jamais comme option : il se corrige.
- Un **déconseillé** gardé : sa raison s'écrit dans l'inventaire, à la section de l'écran.
- Un **repère** (F4, F12) se signale ; il ne bloque rien.
- `apres.json` remplace ensuite `avant.json`.

Avis ou Hypothèse : jamais un interdit, sauf surcharge citée.

L'écran construit, hors chantier (à l'essai) : remesurer son poids et suivre « Dépassement d'un plafond » de la skill
`chantier`, le plan d'écran tenant lieu de spec.

## 4. Sans Playwright dans le projet

Dans le navigateur intégré, avec l'accord de l'utilisateur sur le site local : ouvrir l'app servie sur données
fictives, fenêtre réglée à celle de `--plancher` ; exécuter dans la page `<skill>/outils/releve.js` puis
`releverEcran(<reperes>)` ; écrire le résultat dans `<scratchpad>/releve.json` ;
`node <skill>/outils/budget.mjs --releve <scratchpad>/releve.json --ecran <nom> [--etat <nom>] [--avant …]`.
Recharger ensuite la page : les contrôles F15 à F20 y ont posé le focus et changé des états un instant.

## 5. Ce que l'outil mesure, ce qui reste à l'œil

| Script (`budget.mjs`) | Œil |
|---|---|
| Hauteur utile, dépassement en px et %, éléments cachés, élément coupé (F2 à F4) | Le choix du verdict et de l'action |
| Place de l'action et du verdict (F1, F6) ; nombre d'actions principales déclarées (F5) | « Collée au bord bas » (F6) ; une action non déclarée |
| Options par décision (F7) ; profondeur des dépliants ouverts (F8) | Si la décision se tranche vite ou sans préférence claire |
| Poids par écran (F12) ; hauteurs en `vh` (F14) | L'écart de poids ; erreurs (F10) ; retour du téléphone (F13) |
| Texte à 200 % (F15) ; focus visible (F16) ; désactivé, choisi, règle `:active` (F17) | Un focus « non mesuré » : au clavier ; l'état chargement d'un composant (`references/etats.md`) |
| Surbrillance au toucher (F18) ; animations et « moins d'animations » (F19) ; zones sûres (F20) | L'état appuyé d'un bouton au dessin natif |

F11 (cibles) : script du projet (axe-core `target-size`). Un « déduit, à confirmer » se confirme à l'œil ou se déclare.

## 6. Avant de passer la main

- La commande `verification` de `ecrans.json`, sortie collée ; puis la skill `revue-ecran`.
- Essais de l'outil : `node --test "<skill>/evals/*.test.mjs"` (Playwright pris dans `ECRAN_PLAYWRIGHT`).
