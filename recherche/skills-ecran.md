# Skills d'écran généralistes : recherche et architecture

Rapport du 7 décembre 2026, cité par la fiche [registre/0022](../registre/0022-skill-revue-ecran.md).
Il propose ; il n'écrit aucune skill. Les réponses de l'auteur vont dans la fiche.

Objet : deux skills d'écran réutilisables dans tout projet du modèle. La première accompagne la
**construction** : elle tient un budget d'écran dès le plan et signale l'arbitrage au moment où il se
pose. La seconde fait la **revue** : elle vérifie un écran avant qu'on le montre. Mobile d'abord, avec
de la place pour d'autres profils d'appareil.

Échelle de preuve, reprise du rapport du projet A et complétée :

| Niveau | Sens |
|---|---|
| **Norme** | Critère d'une norme publiée (WCAG 2.2) |
| **Étude** | Test, mesure, expérience ou méta-analyse publiée, avec sa méthode |
| **Observation** | Tests qualitatifs ou retour de service, sans chiffres publiés |
| **Avis** | Recommandation d'un système de design ou d'un auteur, sans étude citée |
| **Hypothèse** | Seuil posé sans source, à vérifier |

Une **décision** n'est pas un niveau de preuve : c'est le statut qu'un projet donne à une règle
(interdit, déconseillé, repère), inscrit dans son registre (§ 8).

Les numéros entre crochets renvoient au § 12. Chaque chiffre a une source datée ou la commande qui le
produit.

---

## 1. Synthèse

1. Aucune collection de skills lue ne tient de budget d'écran ni de règle chiffrée de ligne de
   flottaison. Superpowers n'a pas de skill d'écran [S30]. La plus proche, `mobile-design`
   (rubenglez, MIT), vérifie sur la plus petite largeur servie et exige une source ou l'étiquette
   « jugement » pour chaque règle [S31].
2. Le projet A a écrit les deux skills, un outil de mesure et le calcul d'un plancher, essayés sur un
   écran. Le calcul est déjà général. Ce qui le colle au projet, ce sont les **sélecteurs en dur**
   (classes de la barre, du bouton plein, du verdict) et les **renvois à sa charte** (grille numérotée,
   paragraphes). Il suffit de remplacer les sélecteurs par une couche de projet déclarée (§ 9.2).
3. Il n'existe aucun moyen standard de marquer l'action principale ou la phrase-verdict : ni rôle ARIA,
   ni élément HTML [21], [22]. Un outil générique les trouve par des attributs que le projet pose, et
   ne devine qu'en le disant (§ 6).
4. La moitié « relevé » de l'outil tourne dans n'importe quel navigateur, sans dépendance. Playwright ne
   sert qu'à enchaîner les états et à la vérification automatique. Un projet sans Playwright mesure dans
   le navigateur intégré.
5. Plancher du téléphone : la méthode du projet A (la plus grande taille qui couvre au moins 80 % des
   tailles connues) donne **360 × 800**, en France comme dans le monde, sur les relevés Statcounter de
   novembre 2026 (§ 5.3).
6. La hauteur utile dépend du mode. La PWA installée sur Android garde la barre d'état (24 dp) et la
   barre de navigation (48 dp à trois boutons, 24 dp en gestes) [13], [14]. Aucune source officielle ne
   donne la hauteur des barres de Safari ou de Chrome : dans un navigateur, elle se mesure.
7. Seule la taille de cible a gagné une source plus solide (Étude) [26]. Le seuil de dépassement
   (Hypothèse), le bord coupé de 16 px (Avis) et « une action principale » (Avis) restent au même
   niveau. Pour le nombre d'options, une expérience de terrain (Étude) ne porte que sur des
   recommandations commerciales [24].
8. Mobile et bureau ne font pas des skills différentes (décision de l'auteur, question 9) : la
   méthode et l'outil sont les mêmes ; le plancher, la hauteur utile et quelques règles changent.
   L'appareil est un profil de la couche de projet (§ 5.5).
9. Recommandation : deux skills dans `global/skills/`, un tronc commun (règles, profils, outil), une
   couche de projet dans un fichier que la skill crée au premier écran, et un essai mesuré au projet A
   (fiche 0023 : un seul projet suffit).

---

## 2. Point de départ : les matériaux du projet A

Lus le 7 décembre 2026 par `git show` sur la branche du chantier, sans aucun dossier de données. Ce
sont : un rapport de recherche (une trentaine de skills, GOV.UK, DSFR, Carbon, Material, Apple, un
niveau de preuve par règle), un fichier de règles, les deux skills avec leurs références, trois outils
(relevé et calcul de la ligne, budget en ligne de commande, plancher) et les tailles d'écran du marché.

| Pièce | Général, à reprendre | Propre au projet A, à passer dans sa couche |
|---|---|---|
| Méthode de revue | Lire ; plan validé avant le code ; mesurer jusqu'à zéro échec ; cohérence entre écrans ; relecture à froid par un sous-agent sans le raisonnement de la session, puis tri retenue, reportée ou écartée contre le registre ; montrer chaque question en avant / après | Les noms de fichiers (inventaire des écrans, règles métier, glossaire, journal de méthode), les écrans de référence |
| Construction | Budget au plancher dans le plan ; mesure après chaque élément ajouté ; le message « Ajouter X fait dépasser de N px (P %) », avec les options classées de la moins chère à la plus chère | Les trois lignes ajoutées au gabarit de plan de sa charte |
| Outil, calcul (`analyser`, `constater`, `messageAjout`) | Sans DOM, testé sur des relevés fabriqués | Seuils réglés par des décisions du projet |
| Outil, relevé (`releverEcran`) | Blocs, ligne, élément coupé, cadres, décisions (radios, `radiogroup`), dépliants (`aria-expanded`, `details`) | Sélecteurs en dur de la barre du bas, du bouton plein, du verdict et du conteneur d'écran |
| Plancher | Le calcul 80/20 lit un fichier de données datées | Les barres retirées, propres à la PWA installée sur Android |
| Règles B1 à B8, D1 | Énoncé, source, niveau, vérification | Statuts tranchés par l'auteur du projet ; exemptions nommées par écran |

Ce que l'essai du projet A a appris, sur un écran (fiche de son chantier) : l'outil a laissé passer
deux faux « faux planchers », un bloc collant ignoré et une carte à fond coupée entre deux de ses
enfants, corrigés depuis. Il ne voit pas une action principale faite en carte-lien. Trois états
n'avaient pas de cas fictif. Coût mesuré : 2,6 s pour un écran.

---

## 3. Ce qui existe

### 3.1 Déjà couvert par le rapport du projet A

Le catalogue AAS (3 346 skills), une vingtaine de dépôts clonés et les registres skills.sh et Tessl.
Retenus pour des extraits, tous MIT : `ui-states` (UXKIN) [S9], `better-layout` et `better-writing`
(Jakub Krehel) [S10], `mobile-native` (Emil Kowalski) [S22]. Cités sans extrait : dembrandt [S2],
`ui-design` (Pawel Huryn) [S1], `deterministic-design` (Conner K Ward) [S17], `evaluate` (Intent, CC0)
[S5]. Systèmes : GOV.UK (OGL v3.0), DSFR (Licence Ouverte 2.0), Carbon, Material.

### 3.2 Trouvé en plus le 7 décembre 2026

| Collection | Licence | Mise à jour vue | Skill d'écran | Ce qu'on reprend |
|---|---|---|---|---|
| obra/superpowers [S30] | MIT | commit du 2026-11-03 (v7.0.2) | Non : 15 skills de méthode (plan, TDD, débogage, vérification, écriture de skills) | Les tests de skill, la forme de consigne choisie selon l'échec, la preuve fraîche avant d'affirmer (§ 4) |
| rubenglez/mobile-design [S31] | MIT | 2026-11-10 | Oui, une skill à six modes, dont « Critique » | Un fichier projet (`DESIGN.md`) qui remplace les défauts, sauf un socle jamais levé ; la plus petite largeur servie ; une source par règle ou l'étiquette « jugement » ; des évaluations datées contre une base sans skill |
| google-labs-code/design.md [S32] | Apache-2.0 | 2026-11-18, spécification « alpha » | Non : format de fichier projet (prose et jetons YAML) | Une section inconnue est conservée sans erreur : une section « budget d'écran » y tiendrait |
| openai/skills [S33] | Licence par skill, aucune à la racine | 2026-06-24 | Non | L'idée d'une skill qui écrit la configuration du projet au lieu de la porter |
| montagao/skills, `ui-review` [S34] | Aucune : rien à copier | 2026-09-03 | Oui, revue sur plusieurs tailles | L'idée seule : des hauteurs courtes (390 × 500) pour faire sortir les débordements |
| github/awesome-copilot, `web-design-reviewer` | MIT | 2026-08-07 | Oui, d'après son nom | Non lu |

Non lus, signalés par la recherche seulement : sylphxai `mobile-first-ui-review` (fichier introuvable
dans le dépôt), secondsky `design-review`, les listes « awesome-claude-skills » (sans licence).

### 3.3 Reprendre, adapter ou écrire

Aucune skill trouvée ne fait le budget d'écran, ni la mesure de la ligne, ni le tri des remarques
contre un registre. **Écrire**, à partir des skills du projet A, et reprendre des extraits ciblés :

| Source | Licence | Ce qu'on reprend | Forme |
|---|---|---|---|
| `ui-states` | MIT | La liste des états de données | Extrait traduit, notice MIT gardée |
| `better-layout` | MIT | L'indice de contenu caché, une action principale | Extrait traduit, notice MIT gardée |
| `better-writing` | MIT | États vides et erreurs | Extrait traduit, notice MIT gardée |
| `mobile-native` | MIT | Hauteur utile : `svh`, `dvh`, zones de sécurité | Extrait traduit, notice MIT gardée |
| `mobile-design` (rubenglez) | MIT | Le socle jamais levé, l'étiquette « jugement » | Idée, citée |
| Superpowers | MIT | La méthode de test des skills | Idée, citée |
| GOV.UK, DSFR | OGL v3.0, Licence Ouverte 2.0 | Règles reformulées | Attribution exigée par la licence |
| `evaluate` (Intent) | CC0 | Questions du parcours cognitif | Libre |

Une traduction d'un texte MIT en est une œuvre dérivée : la notice de copyright et le texte de la
licence l'accompagnent, dans un fichier de licences tierces du dossier de la skill, comme au projet A.

---

## 4. Comment structurer une skill réutilisable

| Pratique | Source |
|---|---|
| SKILL.md de moins de 500 lignes ; les références à un seul niveau de profondeur ; une table des matières en tête de toute référence de plus de 100 lignes | Anthropic, bonnes pratiques [S35] |
| Trois niveaux de chargement : métadonnées (environ 100 jetons), instructions (moins de 5 000 jetons), ressources à la demande, rangées dans `scripts/`, `references/`, `assets/` | agentskills.io, spécification [S36] |
| Dire quand lire chaque référence (« lis X si… ») ; garder les pièges dans SKILL.md ; donner un défaut plutôt qu'un menu | agentskills.io, bonnes pratiques [S36] |
| Description : ce que fait la skill et quand la charger, 1 024 caractères au plus ; Claude Code la tronque à 1 536 caractères avec `when_to_use` | [S35], [S37] |
| La description ne résume pas le déroulé : l'agent suivrait le résumé au lieu du corps | Superpowers, `writing-skills` [S30] |
| Aucun mécanisme dédié de configuration par projet. Pistes documentées : `${CLAUDE_PROJECT_DIR}`, l'injection d'une commande avant lecture, le champ `paths` | Claude Code, documentation des skills [S37] |
| Tester la skill avant de l'écrire : au moins trois évaluations, une base sans skill, plusieurs modèles | Anthropic [S35] ; agentskills.io, `evals/evals.json` [S36] |
| Test qui échoue d'abord : les échecs observés sans skill servent de cas ; des sous-agents passent des scénarios sous pression ; la forme de la consigne suit l'échec (interdiction pour une règle enfreinte, recette pour une forme fausse, champ obligatoire pour un oubli) | Superpowers, `testing-skills-with-subagents` [S30] |
| Tester le déclenchement : une vingtaine de requêtes, moitié qui doivent déclencher, moitié de quasi-ratés | agentskills.io, `optimizing-descriptions` [S36] |

Les skills de ce dépôt suivent déjà la forme (frontmatter en français, impératif, sans justification).
Ce qui leur manque : des cas d'évaluation écrits et une base sans skill. Pour les skills d'écran, les
cas existent : les deux faux « faux planchers » et la carte-lien non vue du projet A.

---

## 5. Profils d'appareil

### 5.1 Classes de taille de fenêtre (Android, Material 3) [11]

| Classe | Largeur | Hauteur |
|---|---|---|
| Compacte | moins de 600 dp | moins de 480 dp |
| Moyenne | 600 à 839 dp | 480 à 899 dp |
| Étendue | 840 à 1 199 dp | 900 dp et plus |
| Large | 1 200 à 1 599 dp | sans objet |
| Très large | 1 600 dp et plus | sans objet |

D'après la page, 99,96 % des téléphones en portrait sont de largeur compacte. Elle ne porte pas de date.

### 5.2 Tailles du marché, Statcounter, novembre 2026 [12]

Lues dans l'export CSV le 7 décembre 2026. Ce sont des tailles d'écran en px CSS : ni les barres du
système ni celles du navigateur ne sont retirées.

| Rang | Mobile, France | Mobile, monde | Tablette, monde | Bureau, monde |
|---|---|---|---|---|
| 1 | 414 × 896 : 15,72 % | 414 × 896 : 12,30 % | 1280 × 800 : 8,07 % | 1920 × 1080 : 32,23 % |
| 2 | 384 × 832 : 11,08 % | 360 × 800 : 9,21 % | 800 × 1280 : 7,84 % | 1536 × 864 : 8,91 % |
| 3 | 390 × 844 : 9,51 % | 384 × 832 : 6,59 % | 768 × 1024 : 7,24 % | 1366 × 768 : 7,18 % |
| 4 | 360 × 800 : 6,98 % | 390 × 844 : 4,99 % | 820 × 1180 : 4,69 % | 1280 × 720 : 4,57 % |
| 5 | 360 × 780 : 6,14 % | 393 × 873 : 3,90 % | 810 × 1080 : 4,55 % | 1280 × 1200 : 4,28 % |
| Hors des 10 premières (« Other ») | 22,08 % | 37,05 % | 43,38 % | 19,46 % |

### 5.3 Le plancher

Méthode du projet A : la plus grande taille (en surface) dont la couverture atteint 80 % des tailles
détaillées. La couverture compte les écrans au moins aussi larges **et** aussi hauts. Recalculée le
7 décembre 2026 par un script Python sur les mêmes données :

```
France, 13 lignes : tailles détaillées 71.71 % ; plancher 360 x 800, couvre 87.8 % des tailles détaillées
Monde, 10 premières lignes : tailles détaillées 49.73 % ; plancher 360 x 800, couvre 93.9 % des tailles détaillées
```

Autre méthode, essayée par la recherche : trier par part, cumuler jusqu'à 80 % et prendre la plus
petite largeur et la plus petite hauteur rencontrées. Elle donne 360 × 667 en France, à cause d'un seul
format rare (375 × 667, 2,60 %), et 360 × 780 dans le monde. Elle bouge avec un seul format :
**la méthode du projet A est retenue**.

Tablette et bureau : aucun profil écrit sans un écran pour l'essayer (prompt de l'auteur). Les
données ci-dessus suffiront le jour venu ; ce qui change sur bureau est au § 5.5.

### 5.4 Hauteur utile

| Élément | Valeur | Source |
|---|---|---|
| Barre d'état Android | 24 dp par défaut, plus avec une encoche | AOSP, `dimens.xml` et `SystemBarUtils.java` [13] |
| Navigation Android à trois boutons | 48 dp | AOSP [13] |
| Navigation Android par gestes | 24 dp | AOSP, surcouche « gestural » [13] |
| PWA installée (`standalone`) | Plus de barre d'adresse ; la barre d'état reste ; la barre de navigation d'Android aussi | web.dev [14] |
| `minimal-ui` | Non pris en charge sur iOS et iPadOS | web.dev [14] |
| Barres de Safari (iOS) et de Chrome (Android) | Non trouvé dans une source officielle | [15], [16] |
| `vh` | Calculé sur la plus grande fenêtre, barres repliées : un bouton collé en bas passe sous la barre | Chrome [16] ; CSS Values 4 [17] |
| `svh` | Fenêtre avec les barres dépliées : le pire cas visible ; prise en charge par 96,05 % des navigateurs | CSS Values 4 [17] ; caniuse, novembre 2026 [18] |

Conséquences pour la mesure :
- **PWA installée** : la fenêtre est l'écran moins la barre d'état et la barre de navigation. Au
  plancher, avec la navigation à trois boutons, la plus prudente, 800 − 24 − 48 = 728.
- **Dans un navigateur** : aucune constante. La fenêtre se mesure (`innerHeight` à l'ouverture, ou
  `100svh`) sur un appareil ou dans un émulateur, et la valeur va dans la couche de projet avec sa date.
- La ligne de flottaison est le haut de la barre fixe du bas de l'app si elle existe, lu dans la page.

Un utilisateur mobile sur cinq agrandit la taille du texte, d'après un relevé néerlandais de 2023
[19]. Le budget se mesure à la taille par défaut. La tenue à 200 % reste une règle séparée (WCAG 1.4.4).

### 5.5 Mobile et bureau : ce qui change

Décision de l'auteur, 2026-12-07 (fiche 0022, question 9) : les mêmes deux skills servent tous les
appareils. L'appareil est un **profil**, déclaré dans la couche de projet, pas une skill. Un écran
adaptatif se construit une fois et se mesure à chaque profil servi.

| Ce qui ne change pas | Ce qui change |
|---|---|
| La méthode : plan validé, mesure, relecture à froid, tri contre le registre, avant / après | Le plancher et le calcul de la hauteur utile |
| L'outil : la ligne est `innerHeight` ou le haut d'une barre fixe ; même relevé, même calcul | Quelques règles propres à un profil (colonne « Profils » du § 7) |
| F1, F2, F5, F7, F9, F10, F12 | Des réglages contraires entre profils (sections repliées ou dépliées) |

| Point | Téléphone | Bureau | Source, niveau |
|---|---|---|---|
| Plancher, méthode du § 5.3 | 360 × 800 | 1366 × 768 (10 premières tailles, 70,95 % du marché, couverture 84,8 %, script Python du 2026-12-07) | Statcounter, novembre 2026 [12] |
| Hauteur utile | Écran moins les barres système (PWA) ou fenêtre mesurée (navigateur) | Écran moins la barre des tâches et l'interface du navigateur : aucune source, se mesure | [13], [14] ; non trouvé |
| Ligne de flottaison | Données d'attention transposées du bureau | Données mesurées sur bureau | Étude [1] |
| Sections longues | Repliées | Dépliées ; pas d'onglets horizontaux pour le contenu central | Étude, Baymard [33] |
| Densité | Faible | Plus forte acceptée | Avis [S2] |
| Place de l'action | Ni dans le quart haut, ni collée au bord bas (toucher) | Pas de règle de place trouvée ; F1 suffit | Étude [8], [9] |
| Cibles | 24 px (Norme), 48 px recommandé | 24 px (Norme) | WCAG 2.5.8 ; [26] |
| Survol | Absent : rien ne doit en dépendre | Un contenu qui apparaît au survol se ferme, se survole et reste | Norme, WCAG 1.4.13 [34] |
| Clavier et focus | Clavier externe rare ; la règle vaut quand même | Tout se fait au clavier, focus visible | Norme, WCAG 2.1.1 et 2.4.7 [34] |
| Longueur des lignes | Bornée par la largeur | 80 caractères au plus sur écran large | Norme AAA, WCAG 1.4.8 [34] |
| `vh` et barres du navigateur | Piège (F14) | Sans objet | [16], [17] |
| Retour du téléphone | F13 | Sans objet | Observation [10] |

Conséquences pour les skills :
- `ecrans.json` déclare les profils servis (`"profils": ["telephone"]`) ; la skill lit un fichier de
  référence par profil (`references/telephone.md`, puis `bureau.md` le jour où un écran l'utilise).
- Le plan d'écran a une ligne de budget par profil ; l'outil mesure chacun.
- Le message de construction ajoute une option quand le dépassement ne touche qu'un profil :
  « replier sur ce profil seulement ».
- Une skill à part ne se justifierait que pour une autre nature d'écran (outil de bureau dense :
  tableaux, panneaux multiples, clavier) ou une autre plateforme (app native, sans DOM). Elle
  partagerait le tronc.

---

## 6. Mesurer sans noms de classes

Rien ne désigne une action principale dans ARIA : ni rôle, ni état [21]. Le seul « bouton par défaut »
de HTML est le premier bouton d'envoi d'un formulaire, et il ne vaut que pour l'envoi implicite [22].
`role="status"` veut dire « mis à jour en direct », pas « résumé ». Les systèmes de design passent
surtout par des classes ; Primer pose `data-variant="primary"` [23]. Aucun outil lu ne mesure la ligne
de flottaison, un faux plancher ou la place d'une action. Ni axe-core (MPL-2.0), ni Lighthouse
(Apache-2.0, aucun audit de disposition), ni les outils de comparaison de captures (BackstopJS, Percy,
Chromatic, Applitools) ne le font [20].

| Élément | Le projet déclare | Sinon, l'outil déduit | Risque d'erreur (estimé, non mesuré) |
|---|---|---|---|
| Action principale | `data-ecran-action="principale"`, une par écran ou par couche | Bouton d'envoi du formulaire, puis plus grande surface × contraste dans `main` | Moyen à élevé : plusieurs boutons pleins, action en lien, carte-lien |
| Phrase-verdict | `data-ecran-verdict` | Premier paragraphe après le titre | Élevé |
| Barre fixe du bas | `<nav aria-label>` ou `role="toolbar"` | `position: fixed`, bas à 0, largeur de 90 % au moins | Faible à moyen : bannière, bouton flottant |
| Contenu de l'écran | `<main>` unique | `body` | Faible |
| Dépliants | `details`/`summary`, ou `button[aria-expanded][aria-controls]` | Les mêmes ; un `div` cliquable reste invisible | Faible si natif, élevé sinon |
| À ignorer | `data-ecran-ignore` (bannière, toasts) | Rien | |

Principe : l'outil emploie d'abord la convention déclarée. Ce qu'il devine, il le marque « déduit » dans
sa sortie. Les noms d'attributs ci-dessus sont une proposition (question 3).

Playwright 1.65 (novembre 2026) [20] :
- `ariaSnapshot` avec l'option `boxes` (depuis 1.60) rend les rôles et les positions en un appel ;
- `page.accessibility` a été supprimé en 1.57 ;
- depuis 1.65, le texte d'un `details` fermé ne compte plus dans les instantanés : il faut ouvrir les
  dépliants avant de mesurer ;
- la fenêtre d'un appareil émulé est son viewport, pas son écran (Pixel 7 : 412 × 839 pour un écran de
  412 × 915).

---

## 7. Règles du tronc commun

Statut proposé par défaut dans le tronc ; la colonne « Profils » dit où la règle s'applique (§ 5.5).
Une règle de niveau Avis ou Hypothèse n'y est jamais un
interdit ; le projet peut la durcir par une décision (§ 8).

| ID | Règle | Profils | Niveau, source | Statut par défaut | Vérification |
|---|---|---|---|---|---|
| F1 | À l'ouverture, l'action principale et la phrase-verdict sont au-dessus de la ligne | Tous | Étude, sur bureau [1] ; transposée au mobile | Interdit | Script |
| F2 | Une page qui dépasse montre un élément coupé à la ligne (pas de faux plancher) | Tous | Observation [2], [3] | Interdit | Script |
| F3 | L'élément coupé montre au moins 16 px | Tous | Avis [S10] ; aucune source plus solide trouvée | Repère (règle le seuil de F2) | Script |
| F4 | Un dépassement de 1 à 20 % de la hauteur utile s'arbitre (retirer, fusionner, replier, déplacer, accepter avec indice) | Tous | Hypothèse ; Contentsquare (moins d'un visiteur mobile sur deux défile, indicateur non défini) [4] | Repère, signalé à la construction | Script : px, %, éléments entièrement cachés |
| F5 | Une seule action principale par écran ou par couche | Tous | Avis convergents [5], [6], [7] ; aucune étude contrôlée trouvée | Déconseillé | Script si déclarée ; œil sinon |
| F6 | L'action principale n'est pas dans le quart haut de la hauteur utile ; jamais collée au bord bas ni sous la barre | Téléphone | Étude [8], [9] ; Observation [10] ; une étude de 2026 trouve le toucher plus réussi contre le bord, avec l'index [25] | Déconseillé | Script (place) ; œil (bord bas) |
| F7 | Plus de 3 options pour une décision qu'on tranche vite ou sans préférence claire | Tous | Étude : pas d'effet général [27], conditions de l'effet [28] ; optimum à 2 pour des recommandations commerciales [24] ; le chiffre 3 : Avis | Déconseillé | Script : options par décision ; œil : le contexte |
| F8 | Deux niveaux de dépliants au plus | Tous | Avis [29] ; une étude en conduite simulée trouve une charge visuelle qui croît avec la profondeur, sans seuil [30] | Déconseillé | Script : profondeur des dépliants ouverts |
| F9 | Lister et construire les états : première utilisation, vide, chargement, erreur, hors ligne, beaucoup de données, valeurs très longues | Tous | Avis [S9], [31] | Repère ; un état non construit se signale | Œil (liste) ; script (mesure de chaque état) |
| F10 | Message d'erreur près de sa cause, avec un remède, sans reproche, saisie gardée | Tous | Avis [32] | Déconseillé | Œil |
| F11 | Cibles de 24 × 24 px au moins | Tous ; 48 px : téléphone | Norme (WCAG 2.2, 2.5.8) ; Étude : erreurs stables à partir de 9,6 mm, environ 54 px CSS [26] | Interdit (Norme) ; 48 px recommandé | Script (axe-core `target-size`) |
| F12 | Les écrans sœurs ont un poids comparable | Tous | Avis [S2] | Repère | Script : mots, cibles, hauteur par écran |
| F13 | Une feuille du bas se ferme aussi par le retour du téléphone | Téléphone | Observation [10] | Déconseillé | Œil, sur un téléphone |
| F14 | Jamais de hauteur en `vh` pour remplir l'écran | Téléphone | Chrome [16], CSS Values 4 [17] | Déconseillé | Script : recherche de `vh` dans les styles |

Avant / après, par rapport aux statuts tranchés au projet A :

| Règle | Avant (projet A) | Après (tronc, proposé) | Exemple |
|---|---|---|---|
| F4, 1 à 20 % | Déconseillé, raison écrite pour le garder | Repère : l'outil le signale à la construction, la revue ne le compte pas comme défaut | Une page de 700 px pour 636 px utiles : dépassement de 64 px, 10 %. Avant, la revue demande une raison écrite ; après, la construction pose l'arbitrage et la revue ne bloque pas |
| F5, une action principale | Interdit (deux pilules pleines) | Déconseillé, faute d'étude | Deux boutons pleins côte à côte : avant, échec ; après, signalé, avec une raison écrite pour le garder |

Le projet A garde ses statuts par sa couche de projet : ses décisions priment (§ 8).

---

## 8. Échelle de preuve et surcharge par un projet

1. Le tronc donne pour chaque règle son **niveau** (Norme, Étude, Observation, Avis, Hypothèse) et un
   **statut par défaut** (interdit, déconseillé, repère).
2. Un projet **change un statut** par une fiche de son registre, citée dans sa couche de projet :
   `{ "regle": "F4", "statut": "déconseillé", "decision": "registre/NNNN" }`. Sans fiche citée, le
   statut du tronc vaut.
3. Durcir (Avis vers interdit) est libre. Assouplir une règle de niveau Étude ou Norme demande d'abord
   l'avant / après avec la preuve ; l'utilisateur tranche, et sa décision s'inscrit au registre.
4. Une règle propre au projet (sa grille, ses principes) s'ajoute dans sa couche avec un identifiant à
   lui. Elle ne réutilise jamais un identifiant du tronc.
5. La relecture à froid trie chaque remarque contre le tronc **et** le registre : une remarque qui
   contredit une décision du projet est écartée, avec la fiche citée.

---

## 9. Architecture recommandée

### 9.1 Deux skills, un tronc commun

| Option | Pour | Contre |
|---|---|---|
| **A. Deux skills, tronc dans `construire-ecran/`** (recommandée) | Deux déclenchements nets (« ajoute X à l'écran » contre « revois l'écran ») ; une seule copie des règles, des profils et de l'outil ; `revue-ecran` y renvoie | Une skill dépend du dossier de l'autre |
| B. Une skill `ecran` à deux modes | Un seul dossier | Une description qui couvre deux moments déclenche moins bien [S30], [S36] |
| C. La revue seule d'abord | Moins à écrire | Le budget ne se tient qu'en construisant : l'arbitrage arriverait trop tard |

Contenu de l'option A :

```
global/skills/construire-ecran/
  SKILL.md                      fiche de contexte, déroulé, message de construction
  references/regles.md          F1 à F14 : niveau, source, statut par défaut, vérification
  references/telephone.md       profil : plancher, hauteur utile par mode
  references/etats.md           états de données (extraits MIT)
  references/licences-tierces.md
  gabarit-ecrans.json           la couche de projet, à copier
  outils/releve.mjs             module du navigateur, sans dépendance
  outils/calcul.mjs             analyse, constat, message (Node, sans dépendance)
  outils/budget.mjs             enchaîne les états avec le Playwright du projet, s'il en a un
  outils/plancher.mjs           calcul 80/20
  donnees/ecrans-mobile-fr-2026-11.json, ecrans-mobile-monde-2026-11.json
  evals/                        cas d'essai : faux plancher, bloc collant, carte coupée, action non déclarée
global/skills/revue-ecran/
  SKILL.md                      méthode de revue, renvois au tronc
  references/erreurs-et-etats.md
```

### 9.2 La couche de projet

| Option | Pour | Contre |
|---|---|---|
| **A. `ecrans.json` à la racine du projet** (recommandée), créé par la skill depuis son gabarit au premier écran ; la charte reste en prose | Lu par l'outil sans dépendance ; champs vérifiables | Un fichier de plus |
| B. Une section de `CHARTE_DESIGN.md` (skill cadrage-design) | Un seul document de design | L'outil doit lire du Markdown ; un projet sans charte n'a rien |
| C. `DESIGN.md` au format de google-labs-code [S32] | Format ouvert, outillé | Spécification « alpha » ; YAML à lire, donc une dépendance |

Champs proposés :

| Champ | Exemple | Rôle |
|---|---|---|
| `profils` | `["telephone"]` | Profils servis |
| `mode` | `"pwa-android"` ou `"navigateur"` avec `fenetre` mesurée et datée | Hauteur utile |
| `donnees_tailles` | `"fr-2026-11"` | Plancher |
| `servir` | commande qui sert l'app sur données fictives, et son adresse | Mesure |
| `ecrans` | `[{ "nom", "chemin", "etats": [{ "nom", "clics" }], "longueur_variable": "raison" }]` | Quoi mesurer |
| `reperes` | sélecteurs de l'action, du verdict, de la barre et du contenu, si le projet n'utilise pas les attributs par défaut | Mesure sans classes en dur |
| `surcharges` | `[{ "regle", "statut", "decision" }]` | Décisions du projet (§ 8) |
| `charte`, `registre`, `inventaire` | chemins | Ce que la skill lit d'abord |
| `verification` | commande de vérification du projet | Fin de chaque skill |

La skill ne devine rien : un champ vide se demande à l'utilisateur. Puis la skill le remplit dans le
fichier.

### 9.3 L'outil de mesure

| Option | Pour | Contre |
|---|---|---|
| **A. Dans la skill** (recommandée) ; le relevé tourne dans le navigateur intégré ou dans le Playwright du projet | Aucune installation ; une seule copie à corriger | La vérification automatique d'un projet (CI) ne voit pas `~/.claude` |
| B. Dans `modele/`, copié par ouverture-projet | La CI l'a | Une copie par projet, qui dérive |
| C. A, plus une copie estampillée de version que la skill pose dans le projet qui veut la CI | Les deux usages | Une étape de plus ; la dérive se voit à l'estampille |

Un projet sans Playwright mesure dans le navigateur intégré : il charge `releve.mjs` dans la page, puis
passe le relevé à `calcul.mjs`. Il ne fait cela qu'avec l'accord de l'utilisateur sur le site local.

### 9.4 Place dans le dépôt, licences, essai

- `global/skills/`, code sous MIT (phrase de licence du README déjà juste). Les gabarits et les
  données y vivent, comme `charte.md` dans cadrage-design.
- Proposé au projet par cadrage-design (au premier écran codé) et par SUJETS.md (sujet « UI et
  émotion »). ouverture-projet ne copie rien.
- Essai (fiche 0023 : un essai mesuré dans un projet suffit) : le projet A, sur ses données fictives,
  avec sa couche de projet écrite au gabarit. On mesure ce que la construction aurait signalé, ce que
  la revue trouve de plus que sa méthode et les erreurs de l'outil. On y ajoute les cas d'évaluation
  du dépôt sur une page d'exemple, qui testent l'outil mais ne comptent pas comme un projet.
- Mesure de la fiche 0022 : défauts relevés à la recette d'un écran, avant et après les skills.

---

## 10. Ce qui reste à la couche de projet

- La charte : principes, grille numérotée, interdits propres, écrans de référence.
- Les statuts durcis ou assouplis, chacun avec sa fiche de registre.
- Les écrans, leurs états, leurs cas fictifs, et les exemptions à longueur variable avec leur raison.
- Les attributs posés dans le code des écrans, ou les sélecteurs de remplacement.
- La commande qui sert l'app sur données fictives, et la règle d'interdiction des données réelles.
- Le journal de méthode, s'il existe : allers-retours, défauts trouvés par le script et par la
  relecture.

---

## 11. Limites

- Plusieurs chiffres viennent d'extraits de recherche et non de la page entière. Ils sont marqués
  « non lu » dans les rapports de recherche et exclus d'ici : Baymard sur les pages d'accueil mobiles,
  Kim et Ji 2018, Unbounce.
- Les risques d'erreur du § 6 sont des estimations, pas des mesures.
- Les données d'attention à la ligne viennent du bureau [1] ; aucune étude mobile récente n'a été
  trouvée sur le dépassement court.
- Les données mondiales du § 5.3 ne portent que sur les 10 premières tailles (49,73 % du marché).
- m3.material.io a répondu 404 : les classes de taille viennent de la documentation Android.

---

## 12. Sources

Consultées le 7 décembre 2026, sauf mention.

Rapport du projet A (sources [S1] à [S27], et ses numéros [1] à [37]) : repris pour les skills
anciennes ; les numéros ci-dessous sont propres à ce rapport.

- [1] NN/g, Scrolling and Attention (Fessenden, 2018) : https://www.nngroup.com/articles/scrolling-and-attention/
- [2] NN/g, The Fold Manifesto : https://www.nngroup.com/articles/page-fold-manifesto/
- [3] NN/g, The Illusion of Completeness : https://www.nngroup.com/articles/illusion-of-completeness/
- [4] Contentsquare, Digital Experience Benchmark 2026, Engagement : https://contentsquare.com/guides/digital-experience-benchmark/engagement/
- [5] GOV.UK Design System, Button : https://design-system.service.gov.uk/components/button/
- [6] IBM Carbon, Button usage : https://carbondesignsystem.com/components/button/usage/
- [7] DSFR : https://github.com/GouvernementFR/dsfr
- [8] Hoober (2017), Design for Fingers, Touch, and People, part 3 : https://www.uxmatters.com/mt/archives/2017/07/design-for-fingers-touch-and-people-part-3.php
- [9] Hoober (2013), How Do Users Really Hold Mobile Devices? : https://www.uxmatters.com/mt/archives/2013/02/how-do-users-really-hold-mobile-devices.php
- [10] NN/g, Bottom Sheets (2023) : https://www.nngroup.com/articles/bottom-sheet/
- [11] Android, Use window size classes : https://developer.android.com/develop/ui/compose/layouts/adaptive/use-window-size-classes
- [12] Statcounter, résolutions d'écran, novembre 2026, export CSV : https://gs.statcounter.com/screen-resolution-stats/mobile/france ; https://gs.statcounter.com/screen-resolution-stats/mobile/worldwide
- [13] AOSP, `core/res/res/values/dimens.xml`, surcouche `NavigationBarModeGesturalOverlay`, `SystemBarUtils.java` : https://github.com/aosp-mirror/platform_frameworks_base
- [14] web.dev, App design (PWA) et Add a web app manifest : https://web.dev/learn/pwa/app-design ; https://web.dev/articles/add-manifest
- [15] WebKit, New WebKit features in Safari 15 (2021) : https://webkit.org/blog/11989/new-webkit-features-in-safari-15/
- [16] Chrome, URL bar resizing : https://developer.chrome.com/blog/url-bar-resizing
- [17] CSS Values and Units 4, Editor's Draft du 24 août 2026 : https://drafts.csswg.org/css-values-4/#viewport-variants
- [18] caniuse, viewport unit variants : https://caniuse.com/viewport-unit-variants
- [19] Appt, font size statistics (mise à jour du 27 janvier 2023) : https://appt.org/en/stats/font-size
- [20] Playwright, notes de version et émulation : https://playwright.dev/docs/release-notes ; https://playwright.dev/docs/emulation ; Lighthouse 12.0 : https://github.com/GoogleChrome/lighthouse/releases/tag/v12.0.0 ; axe-core `target-size` : https://dequeuniversity.com/rules/axe/4.11/target-size
- [21] W3C, HTML-AAM : https://w3c.github.io/html-aam/ ; APG, accordéon : https://www.w3.org/WAI/ARIA/apg/patterns/accordion/
- [22] WHATWG HTML, bouton par défaut : https://html.spec.whatwg.org/multipage/form-control-infrastructure.html
- [23] Primer React, `data-variant` : https://github.com/primer/react
- [24] Long et al. (2024), Manufacturing & Service Operations Management, résumé UCLA Anderson Review : https://anderson-review.ucla.edu/as-few-as-three-options-can-be-too-many-for-online-shoppers
- [25] Kasahara, Yamanaka, Miyashita (CHI 2026) : https://arxiv.org/abs/2602.22454
- [26] Parhi, Karlson, Bederson (MobileHCI 2006), Target size study for one-handed thumb use : https://www.microsoft.com/en-us/research/?p=155150
- [27] Scheibehenne, Greifeneder, Todd (2010) : https://abcwest.cogs.indiana.edu/pmwiki/pdf/scheibehenne.options.2010.pdf
- [28] Chernev, Böckenholt, Goodman (2015), résumé Kellogg : https://insight.kellogg.northwestern.edu/article/what-predicts-consumer-choice-overload
- [29] NN/g, Progressive Disclosure (Nielsen, 2006) : https://www.nngroup.com/articles/progressive-disclosure/
- [30] Louveton, McCall, Engel (2024), prépublication : https://arxiv.org/abs/2404.11469
- [31] NN/g, Designing Empty States in Complex Applications (2021) : https://www.nngroup.com/articles/empty-state-interface-design/
- [32] NN/g, Error-Message Guidelines (2023) : https://www.nngroup.com/articles/error-message-guidelines/
- [33] Baymard, Avoid horizontal tabs : https://baymard.com/blog/avoid-horizontal-tabs
- [34] W3C, WCAG 2.2, critères 1.4.8, 1.4.13, 2.1.1, 2.4.7 : https://www.w3.org/TR/WCAG22/

Skills et spécifications :

- [S1] phuryn/product-engineering : https://github.com/phuryn/product-engineering
- [S2] dembrandt/dembrandt-skills : https://github.com/dembrandt/dembrandt-skills
- [S5] ghaida/intent : https://github.com/ghaida/intent
- [S9] uxkin/agent (`ui-states`) : https://github.com/uxkin/agent
- [S10] jakubkrehel/skills (`better-layout`, `better-writing`) : https://github.com/jakubkrehel/skills
- [S17] connerkward/ckw-design-skill : https://github.com/connerkward/ckw-design-skill
- [S22] emilkowalski/skills (`mobile-native`)
- [S30] obra/superpowers : https://github.com/obra/superpowers
- [S31] rubenglez/mobile-design : https://github.com/rubenglez/mobile-design
- [S32] google-labs-code/design.md : https://github.com/google-labs-code/design.md
- [S33] openai/skills : https://github.com/openai/skills
- [S34] montagao/skills : https://github.com/montagao/skills
- [S35] Anthropic, Agent Skills best practices : https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- [S36] agentskills.io, spécification et guides : https://agentskills.io/specification
- [S37] Claude Code, Skills : https://code.claude.com/docs/en/skills
