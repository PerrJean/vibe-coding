# 0024 — L'IA en designer accompagnateur, et des exigences d'interface contrôlées dès le départ

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `ouvert` | 300 | | `claude-opus-5-5` |

Inscrit le 2026-12-05, sans être lancé, à la demande de l'auteur du dépôt. Reporté le 2026-12-07
sous le numéro 0024, le 0010 ayant été pris entre-temps ; renvois mis à jour à cette date.
Recadrée le même jour (voir « Recadrage » et « Tranché ») : premier temps estimé à 150 brut,
écart médian non calculable (aucun chantier clos chiffré au registre).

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

## Tranché

- 2026-12-07, l'auteur du dépôt : « évaluer s'il faut ajouter des règles à partir de 0024 aux
  skills construits », puis, sur l'évaluation ci-dessus : « Je suis pour ajouter ces éléments en
  contrôle ». Contrôle par script partout où il est possible ; l'œil seulement pour l'état
  « chargement » et la grille finesse.
- 2026-12-07 : la question du lancement (tronc de `construire-ecran` ou `modele/`) est tranchée
  par ce recadrage : le tronc de `construire-ecran`.
