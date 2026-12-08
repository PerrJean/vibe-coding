# 0009 — Sessions parallèles et vérification : leçons de deux projets

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `modele` | `clos 2026-12-07` | 80 | | `claude-opus-5-5` |

Cette fiche rassemble la matière ; elle ne modifie ni `modele/` ni `global/`. Les correctifs
s'appliquent dans quatre fiches, une par famille, qui renvoient à celle-ci (voir « Tranché »). Le
coût estimé ne couvre que cette fiche.

Sources, toutes anonymisées :

- **Projet A** : app web (Node), menée du 2026-12-02 au 2026-12-04 par une session
  maître et jusqu'à huit sessions à part en même temps. Sa fiche « sessions parallèles » tient
  vingt points (notés A1 à A20 ci-dessous) ; ses leçons du 2026-12-04 sur la vérification sont
  notées Aa à Aj.
- **Projet B** : projet web, suite de 5 500 tests. Retours d'un lot de page mené par la skill
  `chantier` (notés B1 à B8).
- Poste commun aux deux : portable de moins de 8 Go de mémoire, 0,3 Go libres au moment du
  constat.

## Synthèse

Le 2026-12-04, l'auteur du dépôt a constaté beaucoup de temps perdu à vérifier : des suites
complètes rejouées deux ou trois fois sur le même état, des vérifications parallèles qui saturent
le poste, une CI laissée rouge par une passation. Les leçons se rangent en quatre familles.

1. **Règles mal dimensionnées.** Justes pour une session seule, elles se multiplient par le nombre
   de sessions et par le nombre de moments où elles jouent. La skill `chantier` joue la
   vérification complète aux étapes 1 bis, 8 et 9 ; le crochet de fusion la rejoue (ou presque,
   `--fusion`), le crochet d'envoi encore : jusqu'à cinq passages pour un chantier. Avec trois
   sessions, ces passages se chevauchent et chacun ralentit les autres. Leçons Aa, Ad, B1 à B3,
   A15, A17, A4, A5 ; piste Ak, laisser la suite complète à la seule CI.
2. **Outils manquants.** Un verrou qui n'admet qu'une vérification complète à la fois ; un état
   vert partagé entre worktrees ; un mode « seulement des `.md` » ; une garde de diff qui sait
   juger une fusion. Leçons Aa, Ab, Ad, A7, B5.
3. **Infrastructure.** La CI du gabarit n'installe pas ce que le projet déclare ; les polices
   diffèrent entre poste et CI ; un worktree neuf n'a pas ses dépendances ; la mémoire du poste
   borne le nombre de sessions ; la vérification visuelle n'a pas de serveur. Leçons Ae, Af, Ah,
   Ai, Aj, B7, A8.
4. **Erreurs d'exécution.** Un garde-fou diffusé sans essai ; une CI rouge que la passation ne
   signalait pas ; un refus de crochet caché par un tube ; un accord demandé à chaque fusion.
   Leçons Ac, Ag, A6, A20. Elles ne demandent pas d'outil, mais une règle courte et un contrôle.

Le gain attendu le plus gros est dans les deux premières familles. Au projet B, plus d'une heure
sur environ 3 h 30 est partie à rejouer la même suite ; au projet A, une fusion a pris 2 007 s au
lieu d'environ 390 s sous la charge des autres vérifications.

## 1. Vérification : une par état, une à la fois

### Aa — Une même branche vérifiée trois fois sur le même arbre

- **Constat.** Projet A, 2026-12-04 : une branche est vérifiée en session, par le crochet de
  fusion, puis par le crochet d'envoi, sur le même arbre. L'empreinte de l'état vert (arbre exact
  plus version de `./verifier`, point A15) est rangée dans le dossier `.git` du worktree : la
  session maître, dans un autre worktree, ne la voit pas. 24 fusions du 2026-12-02 au 04, chacune
  vérifiée au complet (de 388 à 441 s selon trois passations du 2026-12-04).
- **Correctif.** Une liste d'états verts dans le dossier commun du dépôt
  (`git rev-parse --git-common-dir`), une ligne `<arbre> <version de ./verifier> <mode>` par
  vérification à zéro échec sur un arbre propre. Un crochet qui trouve l'arbre de son commit
  dans la liste, au même mode ou plus complet, ne rejoue rien. Correctif en cours au projet A.
- **Où.** `modele/verifier` (écrire et lire la liste), `modele/.githooks/pre-merge-commit` et
  `pre-push` (consulter avant de jouer).
- **Mesure.** Une fusion d'une branche déjà vérifiée, puis son envoi, prennent chacun moins d'une
  minute (au projet A, l'envoi d'un état déjà vérifié a pris 1,2 s sur une copie du dépôt).

### Ab — Des vérifications complètes en parallèle saturent le poste

- **Constat.** Projet A, 2026-12-04 : une fusion a pris 2 007 s au lieu d'environ 390 s, avec
  8 faux échecs (volumétrie chronométrée, délais de Playwright). Le même jour, sous trois
  vérifications en parallèle, trois routes ont dépassé 1 000 ms (3 échecs, verts au passage
  suivant). Projet B : deux suites complètes en même temps, 18,6 minutes au lieu de 7.
- **Correctif.** Un verrou dans `./verifier` : une seule vérification complète (ou `--fusion`) à
  la fois sur le poste, les autres attendent leur tour et le disent. Le verrou vit dans le dossier
  commun du dépôt, se libère à la sortie (même en échec) et porte le PID et l'heure, pour qu'un
  verrou orphelin se reconnaisse. Les modes rapides n'attendent pas. Correctif en cours au
  projet A.
- **Où.** `modele/verifier`.
- **Mesure.** Aucun faux échec de chronométrage sur une vague ; la durée d'une vérification
  complète reste dans ±20 % de sa durée seule.

### Ac — Un garde-fou qui observe les processus bloque tout le monde

- **Constat.** Projet A, 2026-12-04 : la consigne « compte les `./verifier` en cours » se fondait
  sur la ligne de commande et comptait aussi les boucles d'attente. Toutes les sessions se sont
  attendues pendant environ une heure.
- **Correctif.** Deux règles. Un garde-fou s'essaie (deux sessions, un cas qui doit passer, un qui
  doit attendre) avant d'être diffusé aux sessions. Un verrou (Ab) vaut mieux que l'observation
  des processus.
- **Où.** Règles des sessions parallèles (voir la section 4) ; `modele/CLAUDE.md`, « Preuve », si
  la règle d'essai vaut pour tout garde-fou.
- **Mesure.** Aucune attente croisée de plus de dix minutes sur une vague.

### Ad — Quand seuls des `.md` changent

- **Constat.** Projet A, 2026-12-04 : une fiche, une passation ou un journal modifiés seuls
  déclenchent la vérification complète, Playwright compris (environ 400 s).
- **Correctif.** `./verifier` repère un diff qui ne touche que des `.md` et ne joue alors que les
  contrôles statiques et les tests qui lisent des `.md` comme données, listés dans un fichier
  (par exemple `tests/lisent-md.txt`). Correctif en cours au projet A.
- **Où.** `modele/verifier`.
- **Mesure.** Une fusion de documentation seule prend moins d'une minute.

### B1 — L'étape 9 de la skill `chantier` fait double emploi

- **Constat.** Projet B : lot de page de quatre points, environ 3 h 30, dont plus d'une heure à
  rejouer la même suite de 5 500 tests (7 à 19 minutes par passage selon la charge). L'étape 9
  (« Avant la fusion, jouer la vérification complète dans le worktree ») rejoue l'étape 8 quand
  le projet a un crochet de fusion qui lance la vérification complète ; le crochet d'envoi la
  rejoue une troisième fois.
- **Correctif.** Le crochet de fusion tient lieu d'étape 9 quand le projet en a un ; sinon on la
  joue. L'état de référence de l'étape 1 bis suffit pour savoir à qui appartient un rouge. Avec
  l'état vert partagé (Aa), l'étape 1 bis elle-même se saute quand l'arbre de départ y figure.
- **Où.** `global/skills/chantier/SKILL.md`, étapes 1 bis et 9.
- **Mesure.** Au plus deux suites complètes par chantier, référence comprise ; une seule quand la
  branche principale est déjà verte dans la liste.

### B2 — Jamais deux suites complètes en même temps

- **Constat.** Projet B : 18,6 minutes au lieu de 7 pour deux suites lancées ensemble.
- **Correctif.** Une suite complète à la fois, en arrière-plan, pendant que la session fait autre
  chose. Le verrou (Ab) l'impose ; la skill le dit pour les projets qui n'en ont pas.
- **Où.** `global/skills/chantier/SKILL.md`, « Garde-fous ».
- **Mesure.** Comme Ab.

### B3 — Une seule suite complète pendant le chantier

- **Constat.** Projet B : plus d'une heure du lot à rejouer la même suite, alors que le codeur
  pouvait se contenter des tests ciblés.
- **Correctif.** Une seule suite complète pendant le chantier, à l'étape 8 ; ensuite, seulement
  les crochets. Le codeur et la revue jouent les tests ciblés des modules touchés.
- **Où.** `global/skills/chantier/SKILL.md`, étapes 6 à 8.
- **Mesure.** Nombre de suites complètes par chantier, relevé à la clôture : une, plus les
  crochets.

### A15 — Une vérification complète par état (fait au projet A)

- **Constat.** Projet A : l'envoi refaisait à l'identique la vérification de la fusion.
- **Correctif fait au projet A.** `./verifier` complet note l'arbre et sa propre version quand il
  finit à zéro échec sur un arbre propre ; `pre-push` ne rejoue rien si chaque commit envoyé a cet
  arbre. Aa généralise ce correctif à tous les worktrees.
- **Où.** Comme Aa.
- **Mesure.** Comme Aa.

### Ak — La CI seule juge de la suite complète (piste)

- **Constat.** Projet A, 2026-12-04 : la CI joue la suite complète en 3 à 4 minutes, le poste en
  5 à 6, et chaque suite sur le poste prend la mémoire et les cœurs des autres sessions (Ab).
  Relevé de la session maître du projet A.
- **Correctif.** Une branche n'est fusionnée dans main que si sa CI est verte. Les crochets locaux
  restent légers : contrôles statiques et tests ciblés. La suite complète ne joue plus sur le
  poste, sauf les tests que la CI saute (données locales, `tests/locaux.txt`), à jouer à part.
  Retenue, cette piste rend en partie sans objet Aa, Ab et l'étape 8 de B3.
- **Où.** `modele/verifier` et `modele/.githooks/` (modes des crochets de fusion et d'envoi) ;
  `modele/CLAUDE.md`, section « Envoi » à créer ; `global/skills/chantier/SKILL.md`, étapes 8 et 9. À essayer
  d'abord au projet A.
- **Mesure.** Au projet A, sur une vague : aucune suite complète sur le poste, et pas plus de
  rouges en CI après fusion qu'avant l'essai.

## 2. Infrastructure : CI, poste, worktrees

### Ae — Le gabarit de CI n'installe pas les dépendances

- **Constat.** Projet A, 2026-12-04 : `modele/.github/workflows/verifier.yml` laisse « À adapter :
  … npm ci » en commentaire. Les outils de Node (TypeScript, axe-core, Playwright) manquaient en
  CI sans bruit, `./verifier` n'y faisait qu'avertir, puis la CI est passée au rouge au premier
  test qui en dépendait.
- **Correctif.** Le gabarit installe ce que le projet déclare : `package-lock.json` donne
  `npm ci`, `uv.lock` donne `uv sync`, `requirements.txt` donne `pip install -r`. Un fichier de
  dépendances présent sans installation possible fait échouer la CI avec un message clair. En CI,
  un outil manquant que `./verifier` saute sur le poste devient un échec, pas un avertissement.
- **Où.** `modele/.github/workflows/verifier.yml` ; `modele/verifier` (variable `CI`).
- **Mesure.** Sur un projet neuf, la première CI installe Node ou Python sans retouche ; un outil
  absent en CI y fait échouer la vérification.

### Af — Les exceptions d'un contrôle visuel ne se jugent que sur le poste

- **Constat.** Projet A, 2026-12-04 : un contrôle visuel mesuré en pixels garde des exceptions
  gelées. Sur le poste, un défaut mesurait 52 % pour un seuil de 50 % ; sous Linux, en CI, les
  polices diffèrent et le défaut ne se voit plus.
- **Correctif.** Un contrôle mesuré en pixels déclare où il fait foi (le poste) ; en CI, il
  avertit au lieu d'échouer, et ses exceptions gelées ne se jugent que sur le poste. Variante :
  installer en CI les polices du poste.
- **Où.** `modele/verifier` (commentaire et variable `CI`) ; guide, partie G.
- **Mesure.** Aucune CI rouge ni verte à tort sur un contrôle de pixels.

### Ah — Un worktree neuf n'a pas ses dépendances

- **Constat.** Projet A, 2026-12-04 : chaque worktree neuf démarre sans `node_modules` ; une
  session l'a installé par `npm ci --ignore-scripts` avant sa vérification complète.
- **Correctif.** À l'entrée d'un worktree, installer les dépendances déclarées
  (`npm ci --ignore-scripts`, `uv sync`) avant l'état de référence.
- **Où.** `global/skills/chantier/SKILL.md`, étape 1 bis (elle dit aujourd'hui de demander à
  l'utilisateur pour les fichiers ignorés : les dépendances déclarées n'en font pas partie).
- **Mesure.** Aucun état de référence rouge pour un module absent.

### Ai — Le nombre de sessions se règle sur la mémoire

- **Constat.** Projet A, 2026-12-04 : jusqu'à huit sessions à part en même temps sur un poste de
  moins de 8 Go (0,3 Go libres au moment du constat).
- **Correctif.** La session maître fixe le nombre de sessions qui codent en même temps selon la
  mémoire libre, relevée au lancement de la vague ; les sessions qui ne font que lire ou écrire du
  texte ne comptent pas. La règle chiffrée reste à mesurer : mémoire d'une session qui code et
  d'une vérification complète, relevées sur une vague.
- **Où.** Règles des sessions parallèles (section 4) ; `verification-prealable` (Aj).
- **Mesure.** La mémoire libre ne passe pas sous un seuil à fixer pendant une vague.

### Aj — `verification-prealable` contrôle la charge du poste

- **Constat.** Projet A, 2026-12-04 : la skill relève la mémoire libre (contrôle 8) sans la
  juger ; elle ne voit ni une vérification complète déjà en cours, ni des dépendances absentes.
- **Correctif.** Trois contrôles : mémoire libre sous un seuil, bloquant pour une vague ; verrou de
  vérification (Ab) tenu, à signaler avec son heure ; dépendances déclarées absentes
  (`node_modules`, `.venv`) dans le worktree, bloquant si la passe vérifie.
- **Où.** `global/skills/verification-prealable/SKILL.md`, section 1.
- **Mesure.** Une vague lancée après la skill n'échoue sur aucun de ces trois points.

### B7 — La vérification visuelle n'a pas de serveur

- **Constat.** Projet B : le volet du navigateur de l'app n'ouvre pas une page posée dans le
  scratchpad.
- **Correctif.** Le projet déclare un serveur local dans `.claude/launch.json` ; à défaut, la fiche
  dit que la vérification visuelle se fait sur la page publiée.
- **Où.** `global/skills/chantier/SKILL.md`, étape 8 ; gabarit `modele/.claude/launch.json` si
  A8 est retenu.
- **Mesure.** Chaque chantier d'écran ferme sa vérification visuelle, ou dit où elle a eu lieu.

### A8 — Configuration de lancement périmée

- **Constat.** Projet A, 2026-12-03 : `.claude/launch.json` pointait vers un dossier retiré ; ni le
  serveur des maquettes ni l'app sur données fictives n'y étaient.
- **Correctif.** Le modèle fournit un `launch.json` avec ces deux entrées ; la passation vérifie
  qu'elles démarrent quand le fichier a changé.
- **Où.** `modele/.claude/launch.json` (nouveau) ; `global/skills/passation/SKILL.md`.
- **Mesure.** Aucune entrée de lancement morte à la passation.

## 3. Skill `chantier`

### A1 — Fusion par une seule session

- **Constat.** Projet A, 2026-12-02 : la skill fait fusionner chaque chantier ; avec plusieurs
  chantiers en parallèle, deux fusions peuvent se croiser. Le projet a écrit la règle contraire
  dans son `CLAUDE.md` (les règles du projet priment).
- **Correctif.** « Si une session maître coordonne : ne fusionne pas ; intègre la branche
  principale, vérifie, dis prêt. »
- **Où.** `global/skills/chantier/SKILL.md`, étape 9.
- **Mesure.** Aucune fusion par une session à part pendant une vague.

### B4 — L'agent des tests révise les tests qui figent ce qu'il change

- **Constat.** Projet B : des tests existants figeaient ce que le chantier change (une signature,
  l'empreinte d'une autre page). Le codeur, qui n'a pas le droit de toucher aux tests, était
  bloqué.
- **Correctif.** À l'étape 5, l'agent des tests cherche les tests existants qui figent ce qui
  change et les révise lui-même, en le disant.
- **Où.** `global/skills/chantier/SKILL.md`, étape 5.
- **Mesure.** Aucun retour du codeur « test à modifier » à l'étape 6.

### B5 — Rattacher un nouveau test aux seuls modules du chantier

- **Constat.** Projet B : le crochet à deux vitesses lit un fichier de correspondance entre tests
  et modules. Le codeur y a rattaché un nouveau test à 125 lignes au lieu de 6 modules : ce test
  joue désormais à presque chaque commit.
- **Correctif.** Un nouveau test se rattache aux seuls modules du chantier ; la revue vérifie le
  diff du fichier de correspondance.
- **Où.** `global/skills/chantier/SKILL.md`, étapes 5 et 7 ; `modele/verifier` si le modèle adopte
  un fichier de correspondance.
- **Mesure.** Le diff du fichier de correspondance d'un chantier ne dépasse pas le nombre de ses
  modules.

### B6 — La revue qui casse le code : à garder

- **Constat.** Projet B : la revue de l'étape 7, qui casse le code de deux ou trois façons, a
  trouvé le seul bloquant du lot, un test manquant.
- **Correctif.** Aucun : à garder telle quelle.
- **Mesure.** Sans objet.

### B8 — Estimation d'un lot de plusieurs points

- **Constat.** Projet B : lot de page estimé 400 k (forfait par type de lot du projet),
  clos à 722 k, soit ×1,8. Agent des tests 354 k, code 266 k, revue 103 k. Projet A : les
  deux chantiers lancés sans contrat écrit d'avance ont fini à ×3,1 et ×2,6 (4 696 k et 3 936 k
  pour 1 500 k) ; les cinq lancés avec contrat et plan d'écran, entre ×0,4 et ×1,5.
- **Correctif.** Un forfait par lot ne vaut que pour un point ; un lot de n points s'estime point
  par point. La clôture relève le coût par rôle (tests, code, revue) et l'écart, que la fiche
  suivante reprend (point A13).
- **Où.** `global/skills/chantier/SKILL.md`, étapes 1 et 10.
- **Mesure.** `cout_reel / cout_estime` sous 1,5 sur les cinq chantiers suivants.

### A10 et A14 — Sécurité dès le premier échange qui écrit

- **Constat.** Projet A, 2026-12-04 : une revue de sécurité faite après les cinq écrans a trouvé
  deux défauts graves (POST d'une autre origine accepté, `__proto__` comme nom de catégorie) dans
  un code déjà passé par plusieurs revues de chantier.
- **Correctif.** Une ligne de la grille de revue de l'étape 7 : « origine et type des requêtes,
  noms servant de clés, en-têtes, ce que garde le client ». Une revue de sécurité du serveur au
  premier échange qui écrit.
- **Où.** `global/skills/chantier/SKILL.md`, étape 7 ; `modele/SUJETS.md`.
- **Mesure.** La revue de sécurité suivante ne trouve rien de grave.

### A12 — Prêt à coder

- **Constat.** Projet A : la revue d'un écran a ajouté au contrat, d'où de nouveaux tests et un
  nouveau passage du codeur ; trois contrats ont été réalignés deux fois sur une spec qui bougeait
  encore.
- **Correctif.** Un chantier ne passe au code que si son contrat, son plan d'écran et l'identité
  visuelle sont validés ; un contrat aval ne s'écrit que sur une spec amont validée. Prolonge
  registre/0007 et 0008.
- **Où.** `global/skills/chantier/SKILL.md`, étape d'entrée ; `modele/CLAUDE.md`, « Avant d'agir ».
- **Mesure.** Comme B8.

### A13 — Estimation corrigée par l'écart

- **Constat.** Projet A : les estimations ne tenaient pas compte des dépassements passés.
- **Correctif.** Chaque fiche estime avec l'écart médian des cinq derniers chantiers clos ; la
  clôture le recalcule.
- **Où.** `global/skills/chantier/SKILL.md`, étapes 1 et 10 ; `modele/registre/0000-convention.md`,
  « Mesure ».
- **Mesure.** L'écart médian est écrit et lu à chaque estimation.

## 4. Sessions parallèles : coordination

Le modèle n'a pas encore de règles pour une session maître. Le projet A les a écrites dans son
`CLAUDE.md`, section « Sessions parallèles » : seule la session maître fusionne ; une session à
part intègre la branche principale, rejoue la vérification et dit « prêt » ; une pièce commune ne
se touche qu'avec son accord ; elle réserve les numéros du registre.

### A4 — Numéros du registre en parallèle

- **Constat.** Projet A, 2026-12-03 : trois sessions allaient prendre le même numéro de fiche.
- **Correctif.** La session maître réserve les numéros dans la consigne de chaque session.
- **Où.** Règles des sessions parallèles ; `modele/registre/0000-convention.md`, « Un point = un
  fichier ».
- **Mesure.** Aucun numéro en double sur une vague.

### A5 et A16 — Journal et passation en conflit à chaque fusion (fait au projet A)

- **Constat.** Projet A, 2026-12-03 et 04 : presque chaque fusion s'arrêtait sur le journal et la
  passation, où chaque session ajoute une entrée à la fin.
- **Correctif fait au projet A.** Ces deux fichiers en `merge=union` dans `.gitattributes`, et un
  contrôle de `./verifier` qui échoue sur un titre ou une rubrique en double.
- **Où.** `modele/.gitattributes` ; `modele/verifier`.
- **Mesure.** Aucune fusion ne s'arrête sur ces fichiers.

### A6 — Un refus de crochet caché par un tube

- **Constat.** Projet A, 2026-12-03 : `git commit … | tail -1 && …` a caché le refus du crochet et
  laissé une fusion à moitié faite.
- **Correctif.** Ne jamais tronquer la sortie d'un commit par un tube ; après un commit de fusion,
  vérifier qu'aucune fusion n'est en suspens (`git rev-parse -q --verify MERGE_HEAD`).
- **Où.** `modele/CLAUDE.md`, « Git » ; `global/skills/chantier/SKILL.md`, étape 9.
- **Mesure.** Aucune fusion en suspens trouvée par une session suivante.

### A7 — La garde de taille de diff refuse une fusion légitime

- **Constat.** Projet A, 2026-12-03 : le contrôle « gros diff » refuse une fusion qui apporte un
  gros fichier de tests ; la session maître passe outre avec `GROS_DIFF_OK=1`, en le disant.
- **Correctif.** Le contrôle reconnaît un commit de fusion et juge les commits d'origine, déjà
  passés par lui.
- **Où.** `modele/verifier` (`PLAFOND_DIFF`).
- **Mesure.** Aucun `GROS_DIFF_OK=1` sur une fusion.

### A9 — Une décision touche des écrans déjà faits

- **Constat.** Projet A, 2026-12-03 : le logo a fait changer la couleur de deux écrans déjà
  codés.
- **Correctif.** L'identité (logo, couleurs) se traite avant le premier écran codé.
- **Où.** `modele/SUJETS.md` ; skill `cadrage-design`.
- **Mesure.** Aucun écran repris pour une décision d'identité.

### A11 et A19 — Préparer les absences

- **Constat.** Projet A, 2026-12-04 : la nuit, l'app a refusé de démarrer une session depuis un
  tour né d'une note ; le travail prévu a attendu.
- **Correctif fait au projet A.** Avant une absence, l'utilisateur valide une file de tâches ; la
  session maître lance d'avance les sessions de la file. Pendant l'absence : rien d'irréversible,
  l'option la plus réversible pour un choix visible, notée « à confirmer ».
- **Où.** Règles des sessions parallèles ; `global/skills/verification-prealable/SKILL.md`.
- **Mesure.** Au retour, aucune tâche prévue n'attend une session.

### A17 — Des sessions à part plus silencieuses (fait au projet A)

- **Constat.** Projet A : chaque étape d'une session à part réveillait la session maître, qui
  relit tout son contexte à chaque réveil ; c'est sa plus grosse dépense invisible.
- **Correctif fait au projet A.** Une session à part ne s'adresse à la session maître que pour
  « prêt », une question, un blocage ou une pièce commune. Une session maître par vague, courte.
- **Où.** Règles des sessions parallèles.
- **Mesure.** Moins de cinq messages par session à part.

### A18 — Une boîte à décisions unique (fait au projet A)

- **Constat.** Projet A : des sessions sont restées bloquées sur une question pendant que
  l'utilisateur était dans une autre ; les choix pris en son absence étaient dispersés dans quatre
  fiches.
- **Correctif fait au projet A.** Une section « À décider » en tête de `PASSATION.md`, tenue par la
  seule session maître, posée en un questionnaire à la fin de la vague.
- **Où.** `global/skills/passation/SKILL.md` ; règles des sessions parallèles.
- **Mesure.** Toutes les questions d'une vague tranchées en une séance.

### Ag — La passation de la session maître relève la CI en cours

- **Constat.** Projet A, 2026-12-04 : une session maître a écrit sa passation avant le résultat de
  la CI, qui était rouge, sans le signaler ; la vague suivante l'a découvert en route, puis a
  commencé par la réparer.
- **Correctif (amendé le 2026-12-04, voir « Tranché »).** La session maître n'attend pas la CI pour
  finir. Sa passation écrit « main rendue » : main poussée, et le numéro de la CI en cours. La
  session maître suivante lit d'abord ce résultat et répare un rouge avant toute fusion. La CI
  prend 3 à 4 minutes que la relève n'a pas à attendre, et son résultat reste visible de tous.
- **Où.** `global/skills/passation/SKILL.md` (« main rendue » et numéro de la CI) ; règles des
  sessions parallèles (lire le résultat avant toute fusion). Fiche d'application
  « coordination ».
- **Mesure.** Aucune fusion d'une vague sur une main dont la CI est rouge.

### Ah, suite — Le brief d'une session à part prévoit les pièces communes

- **Constat.** Projet A, 2026-12-04 : des sessions à part revenaient demander l'accord pour une
  pièce commune que leur tâche touchait de toute évidence.
- **Correctif.** Le brief d'une session à part nomme les pièces communes qu'elle touchera
  probablement, avec l'accord déjà donné.
- **Où.** Règles des sessions parallèles.
- **Mesure.** Comme A17.

## 5. Déjà couvert, ou hors de cette fiche

- **A2 et A3** (contrats écrits d'avance, mesure fidèle à sa décision) : registre/0008, « À
  tester ».
- **A20** (erreurs déjà corrigées au projet A : accord demandé à chaque fusion, fusion à moitié
  faite, lancement périmé) : couvertes par A1, A6 et A8 ci-dessus.
- **Veille des outils** (projet A, backlog du 2026-12-04) : un script compare chaque semaine le
  journal des versions de l'outil de code à la dernière version vue ; s'il y a du neuf, une passe
  courte trie les nouveautés au regard du modèle et propose des lignes au backlog. Rien ne change
  seul. Hors de cette fiche : un point à part, s'il est retenu.

## Questions pour l'auteur du dépôt

Une question par choix ouvert ; l'option recommandée vient en premier.

1. **Découpage de l'application.** (a) Une fiche par famille : vérification (section 1), CI et
   poste (2), skill `chantier` (3), coordination (4) ; recommandé. (b) Une fiche par leçon.
   (c) Une seule fiche pour tout.
2. **Passage par « À tester ».** (a) Section 1 directement au modèle une fois le correctif du
   projet A essayé (verrou, état vert partagé, mode `.md`), le reste par la partie G du guide ;
   recommandé, parce que le coût est mesuré dans les deux projets. (b) Tout par « À tester »,
   comme 0008. (c) Tout au modèle.
3. **Vérifications complètes de la skill `chantier`.** (a) Référence à l'étape 1 bis (sautée si
   l'arbre est vert dans la liste partagée), une suite à l'étape 8, le crochet de fusion tient
   lieu d'étape 9 ; recommandé. (b) Garder l'étape 9, sautée seulement si l'état vert partagé
   couvre l'arbre. (c) Inchangé.
4. **Gabarit de CI.** (a) Installer ce que le projet déclare, échouer sinon ; recommandé.
   (b) Échouer tant que la ligne « À adapter » reste en place.
5. **Contrôle visuel en pixels en CI.** (a) Avertir en CI, juger sur le poste ; recommandé.
   (b) Installer en CI les polices du poste.
6. **Nombre de sessions qui codent.** (a) La session maître le fixe sur la mémoire libre, et la
   règle chiffrée vient d'une mesure sur la prochaine vague ; recommandé. (b) Un plafond fixe
   dès maintenant (par exemple trois).
7. **Règles des sessions parallèles.** (a) Une section du guide (partie G) et deux lignes de la
   skill `chantier` (A1, B2) ; recommandé. (b) Une section de `modele/CLAUDE.md`. (c) Une skill
   à part pour la session maître.
8. **Veille des outils.** (a) Une fiche à part, plus tard ; recommandé. (b) L'ajouter ici.

## Tranché

- 2026-12-04, l'auteur du dépôt : « 1a ». Une fiche d'application par famille : vérification
  (section 1), CI et poste (2), skill `chantier` (3), coordination des sessions (4).
- 2026-12-04, l'auteur du dépôt : question 2, « je dirais C, c'est à l'étape d'ajout dans le
  modèle qu'il faut challenger si la règle est particulière ou générale ». Pas de passage par
  « À tester » : chaque fiche d'application juge, leçon par leçon, si la règle vaut pour tout
  projet ou pour un seul, et n'applique au modèle que les règles générales.
- 2026-12-04, l'auteur du dépôt : « 3a ». Skill `chantier` : état de référence à l'étape 1 bis,
  sauté si l'arbre est vert dans la liste partagée ; une suite complète à l'étape 8 ; le crochet
  de fusion tient lieu d'étape 9, jouée seulement si le projet n'en a pas.
- 2026-12-04, l'auteur du dépôt : « 4a ». Le gabarit de CI installe ce que le projet déclare et
  échoue sinon ; en CI, un outil manquant est un échec. L'installation a lieu sur la machine de
  la CI, jamais sur le poste.
- 2026-12-04, l'auteur du dépôt : « 5a ». Un contrôle visuel mesuré en pixels avertit en CI et
  fait foi sur le poste.
- 2026-12-04, l'auteur du dépôt : « 6a ». La session maître fixe le nombre de sessions qui codent
  sur la mémoire libre au lancement de la vague ; la règle chiffrée vient d'une mesure faite sur
  la prochaine vague.
- 2026-12-04, l'auteur du dépôt : « 7a ». Règles des sessions parallèles dans le guide, plus deux
  lignes de la skill `chantier` (A1, B2). Avec la réponse 2, le guide les porte comme règles,
  pas comme pratiques à tester.
- 2026-12-04, l'auteur du dépôt : « 8a ». La veille des outils fera l'objet d'une fiche à part,
  plus tard.
- 2026-12-04, l'auteur du dépôt, transmis par la session maître du projet A : « Faisons déjà la
  passation sans interdit d'un CI comme règle ». Ag est amendé : la session maître n'attend pas
  la CI ; sa passation note main poussée et le numéro de la CI en cours, et la suivante répare un
  rouge avant toute fusion. Ak entre comme piste de la famille « vérification », à essayer au
  projet A.

## Reste

- Ouvrir les quatre fiches d'application, une par famille, chacune avec son tri « général ou
  particulier » leçon par leçon. La section 1 attend que le verrou, l'état vert partagé et le
  mode `.md` aient tourné au projet A, et l'essai de la piste Ak.
- Une skill modifiée n'est terminée qu'après avoir marché dans un projet, sa mesure relevée
  (registre/0023) : les fiches qui touchent `global/skills/` restent `en cours` jusque-là.
- Clore cette fiche quand les quatre fiches d'application sont ouvertes.
- 2026-12-07, entretien du registre : close. Les quatre fiches d'application sont ouvertes (0012, 0018, 0019, 0021) ;
  la suite de chaque leçon vit dans sa fiche. Coût réel non relevé : fiche de leçons, sans compteur.
