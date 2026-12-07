# Profil d'appareil : téléphone

Seul profil écrit : un profil s'écrit le jour où un écran du projet l'utilise et peut l'essayer. Déclaré dans
`ecrans.json` : `"profils": { "telephone": { "mode": …, "donnees_tailles": … } }`.

## Le plancher

Le budget se tient au **plus petit écran qu'on veut servir sans défilement**. Ce qui tient au plancher tient
au-dessus ; en dessous, la mise en page tient et la page défile.

Méthode (80/20) : la plus grande taille d'écran, en surface, dont la couverture atteint 80 % des tailles détaillées du
marché. La couverture compte les écrans au moins aussi larges **et** aussi hauts.

```
node <skill>/outils/plancher.mjs --tailles fr-2026-11
node <skill>/outils/plancher.mjs --tailles monde-2026-11
```

Au 7 décembre 2026 (Statcounter, mobile, novembre 2026, export CSV, 20 tailles détaillées) : **360 × 800** en France
(86,8 % des tailles détaillées) et dans le monde (93,1 %). Mettre à jour : télécharger l'export CSV du mois sur la
page Statcounter, l'écrire au même format dans `donnees/ecrans-mobile-<région>-<mois>.json`, citer la nouvelle clé dans
`donnees_tailles`. Le code ne change pas.

## La hauteur utile

| Mode (`mode`) | Fenêtre de mesure | Source |
|---|---|---|
| `pwa-android` : PWA installée | Écran moins la barre d'état (24 px) et la navigation à trois boutons (48 px) : **360 × 728** au plancher | AOSP, `dimens.xml` ; web.dev, PWA |
| `navigateur` : page dans le navigateur du téléphone | Mesurée : `innerWidth` × `innerHeight` à l'ouverture, sur un téléphone ou un émulateur, écrite datée dans `fenetre` | Aucune source officielle pour les barres de Safari et de Chrome |

Puis la **ligne de flottaison** : le haut de la barre fixe du bas de l'app, lu dans la page ; sans barre, le bas de
la fenêtre. Hauteur utile = la ligne.

- Navigation par gestes : 24 px au lieu de 48. Le plancher garde la plus prudente.
- Sur iOS, `minimal-ui` n'existe pas ; une PWA y passe par le mode `navigateur` et sa fenêtre mesurée.
- Le budget se mesure à la taille de texte par défaut. Un utilisateur mobile sur cinq l'agrandit (Appt, 2023) : la
  tenue à 200 % est une règle à part (WCAG 1.4.4).

## Les unités de hauteur (F14)

D'après `mobile-native` (Emil Kowalski, MIT ; licence : `licences-tierces.md`), traduit et adapté :
- `100vh` est la plus **grande** hauteur, barre d'adresse repliée : une page qui l'utilise déborde de la hauteur de
  cette barre, et un bouton collé en bas passe dessous ;
- `svh` est la plus petite, stable : le pire cas visible ;
- `dvh` suit la barre d'adresse et fait bouger la page pendant le défilement ;
- sans `viewport-fit=cover` dans la balise `viewport`, les valeurs `env(safe-area-inset-*)` valent 0.

## Ce qui change sur un autre profil

Pour le jour où un profil bureau s'écrit (recherche du dépôt vibe-coding, § 5.5) : plancher 1366 × 768 par la même
méthode ; hauteur utile mesurée ; sections longues dépliées et pas d'onglets horizontaux pour le contenu central ;
densité plus forte acceptée ; tout au clavier, focus visible ; contenu au survol qui se ferme, se survole et reste
(WCAG 1.4.13) ; lignes de 80 caractères au plus. F6, F13 et F14 n'y valent pas.
