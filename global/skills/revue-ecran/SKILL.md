---
name: revue-ecran
description: Revoir un écran d'application déjà construit avant de le montrer : mesure de chaque état au plancher (ligne de flottaison, faux plancher, action principale), états de données, messages d'erreur, cohérence entre écrans, relecture à froid par un sous-agent triée contre le registre, puis présentation en avant / après. À charger quand l'utilisateur dit « revue d'écran », « revois l'écran X », « refais l'écran X », ou avant de montrer un écran modifié. Ne pas charger pendant la construction d'un écran, élément par élément (skill construire-ecran), ni pour un texte sans écran.
---

# Revue d'écran

Version 1.2

Les règles du projet et les décisions de son registre priment sur cette skill.
But : peu d'allers-retours, parce que tout ce qui se voit seul est vu avant de montrer.
Le tronc commun (règles, profils, outil de mesure, couche de projet) vit dans la skill `construire-ecran` :
`<tronc>` désigne son dossier. Tout se mesure et se montre sur des données fictives.

## Fiche de contexte

Remplie par l'essai du 2026-12-07 (registre/0022 du dépôt vibe-coding).

- **Marche bien quand** : écrans et états déclarés, registre à jour. Sur une PWA de 5 écrans, en plus de la méthode
  du projet (densité, `vh`, captures) : la ligne mesurée dans 8 états, 2 interdits que cette méthode ne mesurait pas,
  3 écrans sans verdict déclaré.
- **Marche mal quand** : un état de données sans cas fictif ; ce qui reste à l'œil (F10, F13).
- **Conflits connus** : règle Avis ou Hypothèse contre une décision du registre : le registre prime ; règle Étude ou
  Norme : avant / après avec la preuve, l'utilisateur tranche.
- **Prérequis** : la skill `construire-ecran` ; `ecrans.json` ; Playwright ou le navigateur intégré ; un registre.
- **Coût** : la mesure, 11,8 s pour 5 écrans et 3 états. Cas joué : 490 s avec la skill, 315 s sans.
- **Preuves** : cas joué avec et sans la skill : 5/5 contre 1/5 (sans elle, ni ligne de flottaison, ni `vh`, ni
  options). Relecture à froid non essayée.

## 1. Lire, rien d'autre

- `ecrans.json` à la racine du projet ; absent ou incomplet : étape 1 de `construire-ecran`. Revue sans droit de
  modifier : la couche reste hors du projet, passée par `budget.mjs --couche <fichier>`.
- Ce que la couche désigne : `charte`, `inventaire` (section de l'écran), `registre` (« Tranché » : une décision prime
  sur une remarque).
- `<tronc>/references/regles.md`, le fichier de chaque profil servi, puis `references/erreurs-et-etats.md`.
- L'écran de référence du projet s'il y en a un.

## 2. Plan d'écran, validé avant tout code

Si la revue mène à refaire l'écran : plan au gabarit du projet (ou de `construire-ecran`, étape 2). Questions
seulement si elles bloquent, en avant / après. Attendre la validation, puis construire avec `construire-ecran`.

## 3. Mesurer chaque état, jusqu'à zéro interdit

1. `node <tronc>/outils/budget.mjs --ecran <nom>` : l'ouverture et chaque état déclaré, à chaque profil.
2. Chaque état de données (`references/erreurs-et-etats.md`, § 2) se fait apparaître sur le fictif et se déclare dans
   `ecrans` ; un état qu'on ne sait pas faire apparaître s'écrit « non mesuré ».
3. Les vérifications propres au projet : sa commande `verification`, ses scripts d'audit, de contraste et de cibles.
4. Tout **interdit** se corrige avant de montrer (ou se signale à corriger, si la revue ne doit rien changer) ; un **déconseillé** gardé reçoit sa raison écrite dans l'inventaire ;
   un **repère** se note sans bloquer. Chaque « déduit, à confirmer » de la sortie : confirmé à l'œil, ou déclaré.
5. Si un composant partagé a changé : mesurer **tous** les écrans (`budget.mjs` sans `--ecran`).

## 4. Cohérence entre écrans

- Même cas, plusieurs écrans : même exemple chiffré sur chacun, phrases et chiffres comparés mot à mot.
- La grille de la charte contre l'écran : une fonction, une forme ; aucune couleur hors des jetons.
- Une convention changée sur un écran se reporte sur tous ceux qui l'utilisent, dans le même commit.
- Poids des écrans sœurs (F12) : un écart fort se justifie par la tâche, sinon l'écran se découpe ou se réduit.
- Messages d'erreur (F10) et feuille du bas (F13) : `references/erreurs-et-etats.md`, § 3 et 4, à l'œil.

## 5. Relecture à froid, puis tri

1. Captures de chaque état, à la fenêtre du plancher (`budget.mjs --plancher`), en clair et en sombre s'il y a lieu.
2. Un sous-agent reçoit les captures, la grille de la charte, la section de l'inventaire et le glossaire du projet,
   **sans le raisonnement de la session**, et rend au plus 25 remarques classées. Elle couvre aussi la finesse :
   hiérarchie, profondeur, rythme des espacements, détail des interactions ; ces remarques sont des repères.
3. Trier chaque remarque contre `regles.md` et le registre :
   - **retenue** : à corriger ;
   - **reportée** : avec l'écran ou l'événement qui la fera ;
   - **écartée** : avec la règle, la fiche du registre ou le plan validé qu'elle contredit.
   Une remarque qui fait d'une règle Avis ou Hypothèse un interdit est écartée sans fiche du projet qui le décide.
4. Le tri va au dossier de notes des sessions ; son résumé, au journal de méthode s'il existe.

## 6. Montrer à l'utilisateur, en avant / après

- Une capture de l'écran et le lien exact de chaque état (adresse servie, geste à faire).
- **Chaque question ou décision en avant / après** : la forme d'aujourd'hui, celle proposée, un exemple chiffré pas à
  pas, la capture de l'état concerné. Une recommandation, et les choix possibles.
- « C'est mieux qu'avant ? » : l'ancienne version (tirée de git, servie à côté, effacée ensuite), mesurée par le même
  outil ; donner les chiffres.
- Une phrase ambiguë (bug ou proposition ?) : la reproduire d'abord, sinon dire comment elle a été lue.

## 7. Après la validation

- L'inventaire : la section de l'écran telle qu'elle est, les écarts corrigés retirés, les nouveaux relevés, et l'essai
  sur l'appareil de l'utilisateur avant de clore l'écran : date, appareil, ce qui a été vu au toucher, au défilement
  sous la barre d'adresse, au texte agrandi et au retour du téléphone (F13) ; un écran sans cet essai reste ouvert.
- Une décision de l'utilisateur : sa fiche du registre ; un statut changé, dans `surcharges` de `ecrans.json`, avec
  la fiche ; le document qu'elle touche, dans le même commit.
- Le journal de méthode, s'il existe.
- La commande `verification`, sortie collée, puis commit des seuls fichiers de la session.
