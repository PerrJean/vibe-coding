# Ce que la revue vérifie en plus de la mesure

Niveaux de preuve et sources : `regles.md` du tronc (skill `construire-ecran`). « Script » : une commande le mesure ;
« œil » : la session puis la relecture à froid. Passages traduits : licences dans
`construire-ecran/references/licences-tierces.md`.

## 1. Ligne de flottaison, chaque état

`budget.mjs` mesure F1 à F8, F12 et F14 à l'ouverture et dans chaque état déclaré. La revue ajoute ce que la
construction ne voit pas : les états de données (§ 2), les états d'erreur (§ 3), et l'œil sur chaque « déduit ».

## 2. États de données (F9)

Chaque écran est vu dans ces états, sur les données fictives, ou leur absence est écrite (« l'écran ne lit rien »,
« pas de liste », « non mesuré ») :

| État | Ce qu'on regarde | Niveau |
|---|---|---|
| Première utilisation | L'écran dit à quoi il sert et donne l'étape suivante en un bouton | Avis [S9], [31] |
| Vide | Un titre qui dit pourquoi c'est vide, une phrase, une action au plus ; « rien encore » et « aucun résultat pour ce filtre » diffèrent | Avis [31] |
| Chargement | Un indicateur, la mise en page stable, jamais « aucun résultat » ; un composant qui attend le montre sur place | Avis [S9] |
| Erreur | Voir § 3 | Avis [32] |
| Hors ligne | La connexion manquante est dite ; ce qui est chargé reste visible | Avis [S9] |
| Beaucoup de données | La liste reste lisible ; un « Voir plus (n) » au-delà du seuil du projet | Avis [S9] |
| Valeurs très longues | Un nom long se coupe avec un accès au texte entier ; un montant ne se coupe jamais | Avis [S9] |

Un état non construit se signale (repère) ; le projet peut en faire un déconseillé ou un interdit par une fiche.

## 3. Messages d'erreur (F10)

| Point | Statut par défaut | Niveau |
|---|---|---|
| Jamais la couleur seule : un mot, un signe | Interdit | Norme (WCAG 1.4.1) |
| Sans reproche : ni « invalide », ni « oups », ni point d'exclamation | Déconseillé | Avis [32] |
| La saisie est conservée après l'erreur | Déconseillé | Avis [32] |
| Près de la cause : sous le champ ou l'action qui a échoué | Déconseillé | Avis [32] |
| Avec un remède : ce qu'il faut faire, pas seulement ce qui ne va pas | Déconseillé | Avis [32] |

D'après `better-writing` (Jakub Krehel, MIT, https://github.com/jakubkrehel/skills), « Errors say how to fix, next to
where it broke », traduit et adapté : une erreur est une consigne, placée à côté de ce qui a échoué ; elle dit comment
réparer, sans reproche, de façon positive (« utilisez au moins 8 caractères » plutôt que « pas moins de 8 »). Une
exigence connue s'affiche avant la saisie, pas seulement dans l'erreur. Une même erreur qui revient : changer
l'interaction pour qu'elle ne puisse plus arriver.

## 4. Feuille du bas (F13, téléphone)

| Point | Statut par défaut | Niveau | Vérification |
|---|---|---|---|
| Le retour du téléphone (bouton ou geste) ferme la feuille, sans quitter l'écran | Déconseillé | Observation [10] | Œil, à l'essai sur l'appareil (SKILL.md, § 7) : Playwright ne simule pas ce retour (Échap n'en est qu'un équivalent de bureau) |
| Un bouton de fermeture visible | Déconseillé | Observation [10] | Œil |
| Jamais de feuilles empilées, jamais une feuille pour seulement consulter | Déconseillé | Observation [10] | Œil |

Sources : [10] NN/g, Bottom Sheets (2023) ; [31] NN/g, Designing Empty States (2021) ; [32] NN/g, Error-Message
Guidelines (2023) ; [S9] uxkin/agent, `ui-states` (MIT). Adresses dans `regles.md` du tronc.
