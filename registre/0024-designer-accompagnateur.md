# 0024 — L'IA en designer accompagnateur, et des exigences d'interface contrôlées dès le départ

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 300 | | `claude-opus-5-5` |

Inscrit le 2026-12-05, sans être lancé, à la demande de l'auteur du dépôt. Reporté le 2026-12-07
sous le numéro 0024, le 0010 ayant été pris entre-temps ; renvois mis à jour à cette date.
Recadrée le même jour (voir « Recadrage » et « Tranché ») : premier temps estimé à 150 brut,
écart médian non calculable (aucun chantier clos chiffré au registre).

Estimation du premier temps, reprise le 2026-12-08 : un seul chantier clos chiffré au registre,
registre/0025, 543 / 50 = ×10,85 (moins de cinq : on prend ce qui existe). 150 brut × 10,85 = 1 628
milliers de tokens de sous-agents, unité de 0025. Commande : `grep -h -A2 '^| nature' registre/0*.md`, lignes de nature
`chantier`.

## Demande

Leçons du projet A (une application sur téléphone), relevées par son utilisateur à la première
recette sur son téléphone :

- l'écran défilait à vide sous la barre d'adresse, et un rectangle gris du navigateur
  apparaissait au toucher des boutons : la charte avait bien les règles, mais aucun contrôle ne
  les faisait respecter, et les captures prises sans affichage ne les montraient pas ;
- la règle « pas plus d'une hauteur d'écran » était mesurée sur un écran trop haut, barre fixe
  comprise, en simple note : les écrans défilaient sans que la vérification échoue ;
- l'interface était correcte mais sans profondeur ni finesse : tout ce qui se mesure était
  tenu, rien ne guidait le reste.

L'utilisateur, qui n'est pas designer : « J'ai besoin que l'IA joue ce rôle d'accompagnateur »,
« guidé par l'intention, avec au maximum une approche objective ; le goût se décide à la
fin », et pour un goût de départ (pas d'animation 3D), « avoir les éléments » pour revenir
dessus si le besoin des utilisateurs le justifie.

## Déjà couvert depuis l'inscription

- `cadrage-design` 1.2 classe chaque choix en convention, tranché par la charte ou goût,
  confronte une intuition à des faits, et propose `construire-ecran` au premier écran codé.
- `construire-ecran` et `revue-ecran` (fiche 0022) : hauteur utile au plancher d'un téléphone
  (360 × 800), barres déduites, contrôlée par script (F1, F2, F4) ; jamais de hauteur en `vh`
  (F14) ; états de données (F9) ; revue de chaque état avant de montrer. La tenue à 200 % et
  les zones de sécurité y sont nommées, sans contrôle.

## À faire

1. **`global/skills/cadrage-design`, rôle de designer accompagnateur** (à partir de la
   version 1.2) : l'IA propose, critique sans qu'on le lui demande et recommande ; elle ne
   demande jamais de références. Ordre, pour chaque dimension visuelle (profondeur, mouvement,
   typographie, densité) : intention (personas, contextes d'usage, moments), arguments
   objectifs (conventions, recherche sur l'usage, coûts), recommandation, maquettes des seules
   options encore en lice essayées sur l'appareil, goût en dernier. Le goût de départ de
   l'utilisateur s'écrit comme tel, avec ce qui le ferait changer.
2. **Les exigences d'interface encore sans contrôle bloquant**, chacune avec le sien : tous les
   états de chaque composant (repos, appuyé, focus, désactivé, choisi, chargement) ; ni
   rectangle gris au toucher ; pas d'animation au chargement d'une page, « moins
   d'animations » respecté ; zones de sécurité ; texte à 200 %. Le défilement et les hauteurs
   en `vh` sont tenus par `construire-ecran`. Question pour l'auteur au lancement : tronc de
   `construire-ecran` ou `modele/`.
3. **Règle du gabarit de charte** : une règle sans contrôle nommé (script, parcours, ou
   relecture à l'œil à une étape précise) n'existe pas ; une liste des contrôles promis, tenue
   à jour.
4. **Fiche de chantier** : une case « essai sur l'appareil de l'utilisateur » avant de clore un
   chantier qui a un écran.
5. **Une grille « finesse » dans `revue-ecran`** : hiérarchie, profondeur, rythme des
   espacements, détail des interactions.
6. **Des jetons de départ** : échelle d'ombres, échelle typographique, espacements, durées
   d'animation.

Une modification de `global/skills/` n'est terminée qu'après avoir marché dans un projet, sa
mesure relevée (CLAUDE.md, « Code » ; fiche 0023).

## Recadrage (2026-12-07)

Évaluation des points d'« À faire » contre `construire-ecran` (règles F1 à F14) et `revue-ecran` 1.0.

**Premier temps : les skills d'écran.** Chaque exigence entre au tronc commun de `construire-ecran`
(`references/regles.md`, nouvelles règles après F14), avec son niveau de preuve, son statut par
défaut et un contrôle par script (`outils/budget.mjs` et le relevé, ou Playwright quand il est
dans le projet) :

| exigence | niveau | statut par défaut | vérification |
|---|---|---|---|
| texte à 200 % sans coupure ni défilement horizontal | Norme (WCAG 1.4.4) | Interdit | script : remesure à texte doublé |
| focus visible sur chaque élément actif | Norme (WCAG 2.4.7) | Interdit | script : focus posé, style comparé au repos |
| états appuyé, désactivé, choisi distincts du repos | Avis | Repère | script : style de chaque état comparé au repos |
| état « chargement » d'un composant | Avis | Repère | œil, sur les données fictives |
| ni rectangle gris au toucher, un état appuyé à la place | Observation (recette du projet A) | Déconseillé, profil téléphone | script : styles lisibles |
| pas d'animation au chargement ; « moins d'animations » respecté | Norme AAA (2.3.3) et Avis | Déconseillé | script : styles lisibles |
| zones de sécurité quand la page occupe tout l'écran | Avis | Déconseillé, profil téléphone | script : `viewport-fit=cover` sans `env(safe-area-inset-*)` |

Dans `revue-ecran` : un essai sur l'appareil de l'utilisateur avant de clore un écran (point 4),
noté dans l'inventaire ; un axe « finesse » (hiérarchie, profondeur, rythme des espacements,
détail des interactions) dans la relecture à froid, en repères seulement (point 5).

**Second temps, gelé jusqu'à la recette du projet A** : le rôle de designer accompagnateur dans
`cadrage-design` (point 1), la règle du gabarit de charte (point 3), les jetons de départ
(point 6).

La recette du projet A mesure à la fois 0022 et ce premier temps.

## Premier temps : entrée des contrôles (2026-12-08)

Session à part, branche `chantier/0024`. Chaque contrôle passe la discipline d'entrée
(`DISCIPLINE-DES-REGLES.md`) ; l'inventaire (registre/0032) a été lu, lignes CE- et RE-, pour
compléter une règle proche avant d'en écrire une.

| Contrôle | Échec évité | Plus léger ? | Pour qui | Un seul endroit | Entre comme |
|---|---|---|---|---|---|
| F15 texte à 200 % | externe : WCAG 1.4.4 (AA) | script : `releve.js` double chaque taille de texte, `calcul.mjs` constate | tous, téléphone surtout | règle neuve au tronc ; remplace la phrase « la tenue à 200 % est une règle à part » de `regles.md` | hypothèse (échec externe) |
| F16 focus visible | externe : WCAG 2.4.7 (AA) | script : focus posé, apparence comparée au repos | tous | règle neuve ; aucune ligne CE- ni RE- ne la couvrait | hypothèse |
| F17 appuyé, désactivé, choisi | aucun vécu ; Avis (Material 3) | script : état remis au repos un instant ; règle `:active` lue | tous | règle neuve ; F9 (CE-50) ne vise que les états de données | hypothèse |
| Chargement d'un composant | aucun vécu ; Avis | ni script ni simplification : un état transitoire ne se fige pas sans le projet | tous | complète CE-29 (`etats.md`) et la ligne « Chargement » de `erreurs-et-etats.md`, sans règle neuve | hypothèse |
| F18 surbrillance au toucher | vécu, E-67 | script : `-webkit-tap-highlight-color` lue sur chaque élément actif | téléphone | règle neuve | hypothèse jusqu'à la recette du projet A (un seul projet, 0023) |
| F19 animations | externe : WCAG 2.3.3 (AAA) ; Avis NN/g | script : animations en cours, mouvement sans `prefers-reduced-motion` | tous | règle neuve | hypothèse |
| F20 zones sûres | aucun vécu ; Avis (WebKit) | script : `viewport-fit=cover` sans `env(safe-area-inset-*)` | téléphone | règle neuve ; complète la remarque de `telephone.md` | hypothèse |
| Essai sur l'appareil (revue-ecran) | vécu, E-67 : les captures sans affichage ne montraient ni le gris ni le défilement | ni script ni simplification : l'outil ne voit ni la barre d'adresse mobile ni le vrai toucher | tous | complète RE-29 (§ 7, inventaire) ; RE-39 y renvoie au lieu de répéter | hypothèse |
| Axe finesse (revue-ecran) | vécu, E-68 | une mesure du rythme des espacements attend les jetons de départ (point 6, second temps) | tous | complète RE-20 (§ 5, relecture à froid), en repères | hypothèse |

Forme : chaque règle dit ce qu'il faut voir (« chaque élément actif montre son focus »), sauf
F18 et F19, qui nomment ce qu'il ne faut pas voir et ce qui le remplace.

### Écrit

- `construire-ecran` 1.2 : `outils/releve.js` (relevé des six contrôles après la mesure du budget,
  puis la page rendue : styles en ligne, focus, états), `outils/calcul.mjs` (règles F15 à F20,
  constats), `references/regles.md` (six lignes, sources [33] à [39], limites), `references/etats.md`
  (chargement d'un composant), `SKILL.md` (tableau script / œil, fiche de contexte, rechargement de
  la page après un relevé dans le navigateur intégré).
- `revue-ecran` 1.2 : `SKILL.md` (§ 5 finesse, § 7 essai sur l'appareil),
  `references/erreurs-et-etats.md` (renvoi de F13 à l'essai sur l'appareil).
- Essais : `evals/page-controles.html`, un défaut voulu par contrôle et ses pendants corrects
  (`?correct` pour F19 et F20) ; 7 tests de plus (38 au total). Les tests qui demandent un
  navigateur ne tournent pas sur le poste : le job `ecrans`, ajouté à
  `.github/workflows/verifier-depot.yml`, les joue ; aucune CI ne les jouait.
- `ECHECS.md` : E-67, E-68.

### État de référence et vérification

- Avant : `node --test "global/skills/construire-ecran/evals/*.test.mjs"`, 31 tests, 25 passent,
  6 sautés (Playwright absent du poste), 0 échec.
- Après, sur le poste : même commande, 38 tests, 28 passent, 10 sautés, 0 échec.
- Après, en CI (job `ecrans`, Playwright) : run 48037342997, 35 tests, 2 échecs (défilement
  horizontal jamais vu, `style=""` laissé) ; run 48039378224, 38 tests, 2 échecs (règle
  prefers-reduced-motion lue dans un script de la page d'essai, `style=""` encore laissé) ;
  run 48039932487, 38 tests, 38 passent ; run 48040268803, 38 tests, 38 passent, tous les jobs verts.

### Revue

Deux tours, sous-agents neufs.
- Tour 1, NE PASSE PAS : 3 bloquants (`style=""` laissé, défilement horizontal comparé à
  `innerWidth`, F20 aveugle aux règles imbriquées) et 8 points de faux positifs ou de limites.
  Deux cassures de `calcul.mjs` invisibles aux tests (F20 sans `cover`, F15 à `defilement >= 0`).
- Tour 2, NE PASSE PAS : un bloquant introduit par le correctif (transitions des pseudo-éléments),
  déjà levé par le commit suivant (feuille construite), et 8 mineurs.
- Tout est corrigé, sauf ce qui est noté dans `regles.md`, « Ce que les règles ne disent pas » :
  focus par script qui déclenche les gestionnaires de l'app, élément créé pendant le relevé,
  `:focus-visible` non déclenché après un clic, transitions non comptées par F19, réduction des
  animations faite par script. Les deux cassures sont maintenant vues (rejouées sur une copie :
  1 échec chacune).
- Constat de Chromium, réglé dans `rendreStyle` : un style en ligne changé par le CSSOM revient à
  vide (`style=""`) à la lecture suivante, même après `removeAttribute`.

### Décisions prises hors du recadrage

- F19 porte le niveau Norme (2.3.3, AAA) au statut déconseillé : un projet qui l'assouplit le voit
  signalé. Le chargement sans animation n'a qu'un Avis. F19 compte les animations, pas les
  transitions (trop de faux positifs : `transition: all`, classes utilitaires).
- F17 « appuyé » ne voit pas le dessin natif d'un bouton du navigateur : repère, le message le dit.
  « Choisi » par un attribut ARIA se compare aux voisins du même genre, pas à l'attribut basculé.
- F16 sans `:focus-visible` déclenché par le script : « non mesuré », jamais un interdit.
- F15 reste interdit, comme le recadrage l'a tranché ; la revue y voit un risque de blocage (un
  bouton à hauteur fixe en px déborde à texte doublé). L'essai au projet A le mesure : nombre de
  constats F15 et faux positifs.
- La spec, les tests et le code de ce premier temps ont été faits par la session, sans sous-agent ;
  la revue par deux sous-agents neufs.

### Coût

Sous-agents, relevé au harnais (`subagent_tokens`) : sources 59 877, revue 1 174 215, revue 2
102 517 ; `python -c "print(sum([59877,174215,102517]))"`, 336 609, soit 337 milliers pour une
estimation corrigée de 1 628. La session a écrit tests et code elle-même : ce coût-là n'est pas
dans le compte, qui n'est donc pas comparable à celui de 0025. La fiche reste `en cours` (second
temps et essai) : pas de clôture, pas d'écart recalculé.

## Essai au projet A : commande

Au projet A, sur ses données fictives, après la mise à jour de la branche principale de ce dépôt
(les skills reliées suivent) :

1. `node <skill>/outils/budget.mjs` sans `--ecran` : chaque écran et chaque état déclarés.
2. Pour chaque constat F15 à F20 : confirmé ou faux positif, vu sur le téléphone de l'utilisateur ;
   les focus « non mesurés » essayés au clavier.
3. À la recette suivante, l'essai sur l'appareil de `revue-ecran` (§ 7) noté dans l'inventaire, et
   la relecture à froid avec l'axe finesse.

Mesure attendue, relevée par le projet A à la passation de sa recette :
- constats par règle (F15 à F20), dont faux positifs ; temps de la mesure de tous les écrans, à
  comparer aux 11,8 s de registre/0022 ;
- à la recette : aucun rectangle gris au toucher ni défilement à vide (E-67) ; défauts relevés
  avant et après, comme pour 0022 ; remarques de finesse retenues, reportées, écartées.

Le résultat revient ici ; F18 et l'essai sur l'appareil montent alors de l'hypothèse à la règle
d'un projet (0023), et les autres contrôles restent des hypothèses jusqu'à un deuxième projet.

## Reste

- L'essai au projet A ci-dessus, puis sa mesure.
- Le second temps, gelé jusqu'à la recette du projet A : points 1, 3 et 6.
- Clore la fiche après le second temps.

## Tranché

- 2026-12-07, l'auteur du dépôt : « évaluer s'il faut ajouter des règles à partir de 0024 aux
  skills construits », puis, sur l'évaluation ci-dessus : « Je suis pour ajouter ces éléments en
  contrôle ». Contrôle par script partout où il est possible ; l'œil seulement pour l'état
  « chargement » et la grille finesse.
- 2026-12-07 : la question du lancement (tronc de `construire-ecran` ou `modele/`) est tranchée
  par ce recadrage : le tronc de `construire-ecran`.
