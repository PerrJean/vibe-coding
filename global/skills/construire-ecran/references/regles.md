# Règles du tronc commun (F1 à F20)

Source : `recherche/skills-ecran.md` du dépôt vibe-coding (§ 7, 7 décembre 2026) ; numéros entre crochets : ses
sources (§ 12). Statuts par défaut tranchés par l'auteur du dépôt (registre/0022 du dépôt, questions 5 et 6) ; F15 à
F20 : registre/0024 du dépôt, sources [33] à [38].

## Niveaux de preuve

| Niveau | Sens |
|---|---|
| Norme | Critère d'une norme publiée (WCAG 2.2) |
| Étude | Test, mesure, expérience ou méta-analyse publiée, avec sa méthode |
| Observation | Tests qualitatifs ou retour de service, sans chiffres publiés |
| Avis | Recommandation d'un système de design ou d'un auteur, sans étude citée |
| Hypothèse | Seuil posé sans source, à vérifier |

## Statuts

- **Interdit** : se corrige avant de montrer l'écran ; jamais une option d'arbitrage.
- **Déconseillé** : gardé seulement avec sa raison écrite dans l'inventaire des écrans du projet.
- **Repère** : signalé à la construction ; la revue ne le compte pas comme défaut.

Une règle de niveau Avis ou Hypothèse n'est jamais un interdit dans le tronc. Le projet la durcit par une fiche de
son registre, citée dans `ecrans.json` (`surcharges`). Assouplir une règle de niveau Étude ou Norme demande d'abord
l'avant / après avec la preuve ; l'utilisateur tranche, sa décision va au registre.

## Les règles

Vérification « script » : `outils/budget.mjs` ; « œil » : la session, puis la relecture à froid de `revue-ecran`.

| ID | Règle | Profils | Niveau, source | Statut par défaut | Vérification |
|---|---|---|---|---|---|
| F1 | À l'ouverture, l'action principale et la phrase-verdict sont au-dessus de la ligne | Tous | Étude, sur bureau [1] ; transposée au mobile | Interdit | Script |
| F2 | Une page qui dépasse montre un élément coupé à la ligne (pas de faux plancher) | Tous | Observation [2], [3] | Interdit | Script |
| F3 | L'élément coupé montre au moins 16 px | Tous | Avis [S10] ; aucune source plus solide trouvée | Repère (seuil de F2) | Script |
| F4 | Un dépassement de 1 à 20 % de la hauteur utile s'arbitre : retirer, fusionner, replier, déplacer, accepter avec un indice | Tous | Hypothèse ; Contentsquare : moins d'un visiteur mobile sur deux défile, indicateur non défini [4] | Repère, signalé à la construction | Script : px, %, éléments entièrement cachés |
| F5 | Une seule action principale par écran ou par couche | Tous | Avis convergents [5], [6], [7] ; aucune étude contrôlée trouvée | Déconseillé | Script si déclarée ; œil sinon |
| F6 | L'action principale n'est pas dans le quart haut de la hauteur utile ; jamais collée au bord bas ni sous la barre | Téléphone | Étude [8], [9] ; Observation [10] ; une étude de 2026 trouve le toucher plus réussi contre le bord, à l'index [25] | Déconseillé | Script (place) ; œil (bord bas) |
| F7 | Plus de 3 options pour une décision qu'on tranche vite ou sans préférence claire | Tous | Avis pour le chiffre 3 ; Étude : pas d'effet général [27], conditions de l'effet [28], optimum à 2 pour des recommandations commerciales [24] | Déconseillé | Script : options par décision ; œil : le contexte |
| F8 | Deux niveaux de dépliants au plus | Tous | Avis [29] ; une étude en conduite simulée trouve une charge visuelle qui croît avec la profondeur, sans seuil [30] | Déconseillé | Script : profondeur des dépliants ouverts |
| F9 | Lister et construire les états : première utilisation, vide, chargement, erreur, hors ligne, beaucoup de données, valeurs très longues | Tous | Avis [S9], [31] | Repère ; un état non construit se signale | Œil (liste) ; script (mesure de chaque état) |
| F10 | Message d'erreur près de sa cause, avec un remède, sans reproche, saisie gardée | Tous | Avis [32] | Déconseillé | Œil |
| F11 | Cibles de 24 × 24 px au moins | Tous ; 48 px recommandé au téléphone | Norme (WCAG 2.2, 2.5.8) ; Étude : erreurs stables à partir de 9,6 mm, environ 54 px CSS [26] | Interdit (Norme) ; 48 px recommandé | Script du projet (axe-core `target-size`) : `budget.mjs` ne le mesure pas |
| F12 | Les écrans sœurs ont un poids comparable | Tous | Avis [S2] | Repère | Script : mots, cibles, hauteur par écran ; œil : la tâche justifie-t-elle l'écart |
| F13 | Une feuille du bas se ferme aussi par le retour du téléphone | Téléphone | Observation [10] | Déconseillé | Œil, sur un téléphone : Playwright ne simule pas ce retour |
| F14 | Jamais de hauteur en `vh` pour remplir l'écran | Téléphone | Avis, fondé sur la spécification CSS [17] et la documentation de Chrome [16] | Déconseillé | Script : `height`, `min-height`, `max-height` en `vh` dans les styles lisibles |
| F15 | Le texte agrandi à 200 % ne se coupe pas et n'ajoute pas de défilement horizontal | Tous | Norme (WCAG 2.2, 1.4.4, AA) [33] | Interdit | Script : chaque taille de texte doublée, hauteur de ligne en px comprise ; éléments qui débordent ou rognent leur texte, défilement horizontal ajouté |
| F16 | Chaque élément actif montre son focus | Tous | Norme (WCAG 2.2, 2.4.7, AA) [34] | Interdit | Script : focus posé par script, apparence comparée au repos ; sans `:focus-visible` déclenché, « non mesuré », à essayer au clavier |
| F17 | Les états appuyé, désactivé et choisi se distinguent du repos | Tous | Avis [35] | Repère | Script : désactivé et case choisie comparés au même élément remis au repos ; choisi par ARIA comparé à ses voisins ; appuyé : une règle `:active` lisible qui le vise |
| F18 | Pas de surbrillance du navigateur au toucher ; un état appuyé (F17) à la place | Téléphone | Observation : recette du projet A (registre/0024 du dépôt) ; propriété décrite par [36] | Déconseillé | Script : `-webkit-tap-highlight-color` non transparente sur un élément actif |
| F19 | Rien ne s'anime au chargement ; ce qui bouge respecte « moins d'animations » (`prefers-reduced-motion`) | Tous | Norme AAA (WCAG 2.2, 2.3.3) [37] ; Avis pour le chargement [38] | Déconseillé | Script : animations (images clés CSS ou script) déclarées à l'ouverture ; animations sans règle `prefers-reduced-motion` lisible |
| F20 | Une page qui occupe tout l'écran (`viewport-fit=cover`) tient compte des zones sûres | Téléphone | Avis [39] | Déconseillé | Script : `viewport-fit=cover` sans `env(safe-area-inset-*)` dans les styles lisibles |

## Ce que les règles ne disent pas

- Aucune source ne donne de seuil en pourcentage de dépassement : 20 % reste une hypothèse. Chaque mesure note le
  pourcentage et le nombre d'éléments cachés, pour voir si 20 % correspond à « un ou deux éléments ».
- Les données d'attention à la ligne viennent du bureau [1] ; aucune étude mobile récente sur le dépassement court.
- Le budget se mesure à la taille de texte par défaut ; la tenue à 200 % se mesure à part (F15), sur la même page.
  Le doublement touche les tailles de texte, pas les requêtes de média en `em` : un zoom du navigateur peut faire plus.
- F16 et F17 comparent l'élément, ses pseudo-éléments, ses premiers enfants, son voisin suivant et son parent : un
  état montré ailleurs passe pour absent. L'état appuyé ne se déclenche pas par script : seule une règle `:active` se
  lit, et le dessin natif d'un bouton du navigateur n'est pas vu. F16 mesure les 200 premiers éléments actifs. Un
  élément choisi par un attribut ARIA se compare à ses voisins du même genre au repos ; sans voisin, il n'est pas jugé.
- Le focus posé par script déclenche les gestionnaires de l'app (validation à la sortie d'un champ, liste qui
  s'ouvre, élément créé pendant le relevé) : dans le navigateur intégré, recharger la page après le relevé. Après un clic, Chromium ne déclenche pas
  `:focus-visible` par script : dans un état atteint par des clics, le focus est souvent « non mesuré ».
- F19 ne compte pas les transitions, et ne voit pas une réduction des animations faite par script (bibliothèque
  d'animation, `matchMedia`) : la raison du déconseillé gardé le dit.
- L'état « chargement » d'un composant (bouton qui envoie, liste qui se recharge) reste à l'œil : `etats.md`.

## Sources

Consultées le 7 décembre 2026 ; [33] à [39] le 8 décembre 2026.

- [1] NN/g, Scrolling and Attention (2018) : https://www.nngroup.com/articles/scrolling-and-attention/
- [2] NN/g, The Fold Manifesto : https://www.nngroup.com/articles/page-fold-manifesto/
- [3] NN/g, The Illusion of Completeness : https://www.nngroup.com/articles/illusion-of-completeness/
- [4] Contentsquare, Digital Experience Benchmark 2026 : https://contentsquare.com/guides/digital-experience-benchmark/engagement/
- [5] GOV.UK Design System, Button (OGL v3.0) : https://design-system.service.gov.uk/components/button/
- [6] IBM Carbon, Button usage : https://carbondesignsystem.com/components/button/usage/
- [7] DSFR (Licence Ouverte 2.0) : https://github.com/GouvernementFR/dsfr
- [8] Hoober (2017), Design for Fingers, Touch, and People, part 3 : https://www.uxmatters.com/mt/archives/2017/07/design-for-fingers-touch-and-people-part-3.php
- [9] Hoober (2013), How Do Users Really Hold Mobile Devices? : https://www.uxmatters.com/mt/archives/2013/02/how-do-users-really-hold-mobile-devices.php
- [10] NN/g, Bottom Sheets (2023) : https://www.nngroup.com/articles/bottom-sheet/
- [16] Chrome, URL bar resizing : https://developer.chrome.com/blog/url-bar-resizing
- [17] CSS Values and Units 4 : https://drafts.csswg.org/css-values-4/#viewport-variants
- [24] Long et al. (2024), résumé UCLA Anderson Review : https://anderson-review.ucla.edu/as-few-as-three-options-can-be-too-many-for-online-shoppers
- [25] Kasahara, Yamanaka, Miyashita (CHI 2026) : https://arxiv.org/abs/2602.22454
- [26] Parhi, Karlson, Bederson (MobileHCI 2006) : https://www.microsoft.com/en-us/research/?p=155150
- [27] Scheibehenne, Greifeneder, Todd (2010) : https://abcwest.cogs.indiana.edu/pmwiki/pdf/scheibehenne.options.2010.pdf
- [28] Chernev, Böckenholt, Goodman (2015), résumé Kellogg : https://insight.kellogg.northwestern.edu/article/what-predicts-consumer-choice-overload
- [29] NN/g, Progressive Disclosure (2006) : https://www.nngroup.com/articles/progressive-disclosure/
- [30] Louveton, McCall, Engel (2024), prépublication : https://arxiv.org/abs/2404.11469
- [31] NN/g, Designing Empty States in Complex Applications (2021) : https://www.nngroup.com/articles/empty-state-interface-design/
- [32] NN/g, Error-Message Guidelines (2023) : https://www.nngroup.com/articles/error-message-guidelines/
- [33] W3C, Understanding SC 1.4.4 Resize Text : https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html
- [34] W3C, Understanding SC 2.4.7 Focus Visible : https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html
- [35] Material Design 3, States : https://m3.material.io/foundations/interaction/states/overview (page lisible
  seulement avec un navigateur : titre vérifié, contenu non relu le 8 décembre 2026)
- [36] MDN, -webkit-tap-highlight-color (non standard) : https://developer.mozilla.org/en-US/docs/Web/CSS/-webkit-tap-highlight-color
- [37] W3C, Understanding SC 2.3.3 Animation from Interactions : https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html
- [38] NN/g, The Role of Animation and Motion in UX (2020) : https://www.nngroup.com/articles/animation-purpose-ux/
- [39] WebKit, Designing Websites for iPhone X : https://webkit.org/blog/7929/designing-websites-for-iphone-x/
- [S2] dembrandt/dembrandt-skills : https://github.com/dembrandt/dembrandt-skills
- [S9] uxkin/agent (`ui-states`, MIT) : https://github.com/uxkin/agent
- [S10] jakubkrehel/skills (`better-layout`, MIT) : https://github.com/jakubkrehel/skills
