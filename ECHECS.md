# Registre des échecs

*Pour qui : qui propose, revoit ou retire une règle selon la [discipline des règles](DISCIPLINE-DES-REGLES.md). Avant : la fiche du registre qui décrit l'incident.*

Une ligne par échec, vécu ou externe. Le registre des décisions (`registre/`) dit ce qui a été
décidé ; celui-ci dit ce qui a raté, et quelle réponse a été retenue. Une règle sans ligne ici
est une hypothèse. Une ligne dont la règle liée commence par « cause : » est un échec provoqué
par une règle ou un contrôle : elle déclenche la sortie pour nuisance.

Rempli le 2026-12-08 depuis les fiches 0001 à 0031 et l'annexe du guide (registre/0032). Les Id
de règle renvoient à l'inventaire de registre/0032. Les projets sont anonymisés : premier projet
(celui de l'annexe), projet A, projet B. Un échec externe n'entre que s'il touche une règle
existante ou un trou évident, avec sa source.

Champs : Id ; Date ; Source ; Ce qui s'est passé ; Contexte ; Réponse retenue (script,
simplification, règle, ou rien et pourquoi) ; Règle liée.

## Vécus

| Id | Date | Source | Ce qui s'est passé | Contexte | Réponse retenue | Règle liée |
|---|---|---|---|---|---|---|
| E-01 | non datée | vécu, annexe | Quatorze jours de travail faits hors de git. Ils ne se mesurent plus. | premier projet, débutant | règle | G-13, R-04 |
| E-02 | non datée | vécu, annexe | Un nom de champ supposé trois fois le même jour, 51 % d'artefacts sur une mesure. 21 des 209 points clos étaient des arbitrages découverts en route. | premier projet | règle | G-08, M-21, R-06 |
| E-03 | non datée | vécu, annexe | Des sessions poussées à 97 ou 98 % de contexte. Des lots y ont été sautés. | premier projet | règle | G-26, M-38 |
| E-04 | non datée | vécu, annexe | Des questions déjà tranchées rouvertes par l'agent. Au moins deux sessions. | premier projet | règle | G-07, M-02 |
| E-05 | non datée | vécu, annexe | Les fichiers produits pesaient 96,1 % du dépôt. La mesure du code était faussée. | premier projet | script (`./verifier` refuse données et gros fichiers) | R-10 |
| E-06 | non datée | vécu, annexe | 33 décisions annoncées au lieu de 27, 499 verdicts au lieu de 504. Annoncés de bonne foi. | premier projet | règle | G-11, R-13 |
| E-07 | non datée | vécu, annexe | L'étape d'écriture a pris 21 % du budget. Elle concentrait un tiers des défauts. | premier projet, outil qui écrit ailleurs | règle | C-03, R-14 |
| E-08 | non datée | vécu, annexe | Trois fichiers entre 5 400 et 7 600 lignes, les plus réécrits ; une page HTML de 2 612 lignes que la limite Python ne voyait pas. Deux fichiers multipliés par sept en 57 jours. | premier et troisième projets | script (`./verifier`, tous langages) | M-11 |
| E-09 | non datée | vécu, annexe | Une fonction principale de 1 768 lignes, un défaut de commit caché dedans. 90 fonctions de plus de 80 lignes. | premier projet | script (`./verifier`, Python) et règle | M-12, M-13 |
| E-10 | non datée | vécu, annexe | Un fichier de correspondances de 413 Ko modifié par 48 commits. Des lignes de plus de 5 000 caractères. | premier projet | script (plafond d'octets de `./verifier`) | — |
| E-11 | non datée | vécu, annexe | Un fichier de règles de 1 306 lignes et 26 000 tokens, lu par 46 prompts sur 70. Un chantier ouvrait 80 000 tokens avant de commencer. | premier projet | règle, et budget de 400 mots (discipline) | D-23, M-01 |
| E-12 | non datée | vécu, annexe | Sur six formes de défaut déclarées, trois sans garde-fou, dont une revenue quatre fois. Une règle « ne jamais committer » écrite en prose a été ignorée par une session lancée avant son ajout. | premier projet | ordre script, simplification, règle (discipline) | — |
| E-13 | non datée | vécu, annexe | Des lignes indexées par une session emportées dans le commit d'une autre. Un hook activé sans validation dans le dossier partagé. | sessions parallèles dans un même dossier | simplification (un worktree par session) et règle | G-12, G-16 |
| E-14 | non datée | vécu, annexe | Une réécriture de fichier en diff de 1 287 lignes. Des fins de ligne converties par erreur. | premier projet | script (plafond de diff de `./verifier`) | — |
| E-15 | non datée | vécu, annexe | Ratio réel sur estimé médian de 1,70. 88 % de dépassements sur 119 points. | premier projet | règle (écart médian) | CV-07 |
| E-16 | non datée | vécu, annexe | Les indicateurs viraient au rouge vers le point 150. Le ralentissement n'a été ressenti que vers le point 230. | premier projet | règle (recalibrage tous les 30 points) | CV-08 |
| E-17 | non datée | vécu, annexe | Au moins quatre sessions réussies arrêtées au dernier envoi. Il manquait la connexion au dépôt distant. | rapports d'usage | règle et skill `verification-prealable` | G-01 |
| E-18 | ≤ 2026-11-09 | vécu, registre/0001 | `./verifier` sous le bash 3.2 de macOS ne lançait aucun test et finissait à 0 échec. La CI ne tournait que sous Ubuntu. | modèle, macOS | script (CI sous bash 3.2) | — |
| E-19 | 2026-12-07 | vécu, registre/0001 | Un `case` dans une substitution `$( )` cassait l'analyse sous bash 3.2. `verifier-macos` rouge. | ce dépôt, outils | script (CI sous bash 3.2) | — |
| E-20 | 2026-12-01 | vécu, registre/0007 | L'agent allait écrire le premier fichier de code sans structure écrite, contrat au premier jet. L'utilisateur l'a arrêté. | projet du modèle, débutant | règle et sujet de `SUJETS.md` | M-04, M-08 |
| E-21 | 2026-12-02 | vécu, registre/0008 | Le contrat n'était écrit que pour le premier écran. Quatre chantiers à la file au lieu de quatre en parallèle. | projet A, sessions parallèles | hypothèse, pas de règle (un seul projet) | — |
| E-22 | 2026-12-02 | vécu, registre/0008 | Chaque chantier retouchait les mêmes fichiers communs aux couches. Deux chantiers ensemble se seraient heurtés à la fusion. | projet A, sessions parallèles | hypothèse, pas de règle (un seul projet) | — |
| E-23 | 2026-12-02 | vécu, registre/0008 | Un budget « 100 ko à l'ouverture » mesuré sur tous les écrans non compressés. Le contrôle aurait refusé le deuxième écran à tort. | projet A | règle | M-25 |
| E-24 | 2026-12-04 | vécu, registre/0009 Aa, A15 | Une même branche vérifiée trois fois sur le même arbre : en session, à la fusion, à l'envoi. | projet A | script en cours (état vert partagé, 0018) | — |
| E-25 | 2026-12-04 | vécu, registre/0009 Ab, Ai | Huit sessions sur un portable de moins de 8 Go : 0,3 Go libres, une fusion en 2 007 s au lieu d'environ 390 s. | projet A, sessions parallèles | règle, puis script en cours (verrou par poste, 0018 b) | G-20 |
| E-26 | 2026-12-04 | vécu, registre/0009 Ac | La consigne « compte les `./verifier` en cours » se fondait sur l'observation des processus. Elle bloquait toutes les sessions. | projet A, sessions parallèles | verrou plutôt qu'observation (0018) | cause : consigne du projet A |
| E-27 | 2026-12-04 | vécu, registre/0009 Ad | Une fiche ou une passation modifiées seules relançaient la suite complète. | projet A | script en cours (mode `.md`, 0018) | — |
| E-28 | ≤ 2026-12-04 | vécu, registre/0009 B1, B3 | Plus d'une heure sur environ 3 h 30 à rejouer la même suite. La skill chantier la jouait aux étapes 1 bis, 8 et 9, les crochets encore. | projet B, skill chantier | règle de la skill modifiée, puis Ak | cause : skill chantier, étapes 1 bis, 8, 9 |
| E-29 | ≤ 2026-12-04 | vécu, registre/0009 B2 | Deux suites complètes lancées ensemble : 18,6 minutes au lieu de 7. | projet B | règle | G-20, skill chantier |
| E-30 | 2026-12-04 | vécu, registre/0009 Ae | Le gabarit de CI n'installait pas les dépendances déclarées. | projet A | script (`verifier.yml` installe, échoue sinon) | — |
| E-31 | 2026-12-04 | vécu, registre/0009 Af ; 0019 | Un contrôle mesuré en pixels changeait de verdict entre poste et CI : police non embarquée, la CI prenait une police de secours. | projet A | script (`tests/pixels.txt`) et ligne de revue | skill chantier, étape 7 |
| E-32 | 2026-12-04 | vécu, registre/0009 Ah | Chaque worktree neuf démarrait sans ses dépendances. L'état de référence était rouge pour un module absent. | projet A, sessions parallèles | règle de la skill | skill chantier, étape 1 bis |
| E-33 | 2026-12-03 | vécu, registre/0009 A8, B7 | `.claude/launch.json` pointait vers un dossier retiré ; la vérification visuelle n'avait pas de serveur. | projets A et B | règle de la skill (serveur déclaré par le projet) | skill chantier, étape 8 |
| E-34 | 2026-12-02 | vécu, registre/0009 A1 | Chaque session fusionnait son chantier. Deux fusions pouvaient se croiser. | projet A, sessions parallèles | règle | M-32, skill chantier, étape 9 |
| E-35 | ≤ 2026-12-04 | vécu, registre/0009 B4 | Des tests existants figeaient ce que le chantier changeait. Le codeur, sans droit sur les tests, était bloqué. | projet B, skill chantier | règle de la skill | cause : skill chantier (rôles séparés) |
| E-36 | ≤ 2026-12-04 | vécu, registre/0009 B5 | Un nouveau test rattaché à 125 lignes au lieu de 6 modules. Il joue depuis à presque chaque commit. | projet B | règle de la skill | skill chantier, étapes 5, 7 |
| E-37 | 2026-12-04 | vécu, registre/0009 A12, B8 ; 0010 | Deux chantiers lancés sans contrat d'avance ont fini à ×3,1 et ×2,6 de leur estimation. Les cinq suivants, avec contrat, entre ×0,79 et ×1,07. | projet A | règle | M-04, CV-07, skill chantier |
| E-38 | 2026-12-04 | vécu, registre/0009 A10, A14 | Une revue de sécurité faite après cinq écrans a trouvé deux défauts graves. Le code avait passé plusieurs revues de chantier. | projet A | règle de la skill (ligne de sécurité à la revue) | skill chantier, étape 7 |
| E-39 | 2026-12-03 | vécu, registre/0009 A4 | Trois sessions allaient prendre le même numéro de fiche. | projet A, sessions parallèles | règle, script prévu (0032) | CV-02 |
| E-40 | 2026-12-03 | vécu, registre/0009 A5, A16 ; 0017 | Presque chaque fusion s'arrêtait sur le journal et la passation. Puis le fichier d'idées, deux fusions sur trois. | projet A, sessions parallèles | script (`merge=union`, contrôle des titres en double) | — |
| E-41 | 2026-12-03 | vécu, registre/0009 A6 | `git commit … \| tail -1 && …` a caché le refus du crochet. Une fusion est restée à moitié faite. | projet A | règle de la skill | skill chantier, étape 9 |
| E-42 | 2026-12-03 | vécu, registre/0009 A7 | Le contrôle de taille de diff a refusé une fusion légitime. La session maître l'a passé avec `GROS_DIFF_OK=1`. | projet A | script à corriger (0018) | cause : plafond de diff de `./verifier` |
| E-43 | 2026-12-03 | vécu, registre/0009 A9 | Le logo a fait changer la couleur de deux écrans déjà codés. | projet A | sujet de `SUJETS.md` (identité avant le premier écran) | S (carte) |
| E-44 | 2026-12-04 | vécu, registre/0009 A11, A19 | La nuit, l'application a refusé de lancer une session depuis un tour né d'une note. Le travail prévu a attendu. | projet A, sans surveillance | règle au guide (préparer les absences) | — |
| E-45 | 2026-12-04 | vécu, registre/0009 A17 | Chaque étape d'une session à part réveillait la session maître, qui relisait tout son contexte. | projet A, sessions parallèles | règle au guide | — |
| E-46 | 2026-12-04 | vécu, registre/0009 A18 | Des sessions bloquées sur une question pendant que l'auteur était dans une autre. Les choix pris en son absence dispersés dans quatre fiches. | projet A, sessions parallèles | règle de la skill (section « À décider ») | skill passation |
| E-47 | 2026-12-04 | vécu, registre/0009 Ag | Une passation écrite avant le résultat de la CI, rouge, sans le dire. La vague suivante l'a découvert en route. | projet A | règle de la skill (« main rendue ») | skill passation |
| E-48 | 2026-12-04 | vécu, registre/0009 Ah, suite | Des sessions à part revenaient demander l'accord pour une pièce commune évidente. | projet A, sessions parallèles | règle au guide (brief qui nomme les pièces communes) | — |
| E-49 | 2026-12-05 | vécu, registre/0011 | Une fiche `chantier` close sans coût estimé ni réel. L'écart médian se calculait sans elle. | projet A | script (`./verifier` refuse) | CV-04 |
| E-50 | ≤ 2026-12-07 | vécu, registre/0013 | `PASSATION.md` atteignait 57 496 octets et 26 sections, lu en entier à chaque démarrage. | projet A | script (seuils de taille) et règle de la skill | P-01, P-02 |
| E-51 | ≤ 2026-12-07 | vécu, registre/0014 | Une mesure promise (« moins de cinq messages ») jamais comptée. Rien ne la réclamait. | projet A | règle de la skill (ligne « Mesures ») | skill passation |
| E-52 | ≤ 2026-12-07 | vécu, registre/0015 | La CI de la principale rouge sur quatre envois de suite. Deux fusions ont suivi. | projet A, sessions hors vague | script (`pre-merge-commit`) | M-34 |
| E-53 | ≤ 2026-12-07 | vécu, registre/0016 | En session cloud, sous root, un test de droits échouait et `pre-push` bloquait l'envoi. Deux sessions sur trois bloquées. | projet A, sessions cloud | rien encore : reconnaître une machine cloud de façon sûre reste à trouver | — |
| E-54 | ≤ 2026-12-07 | vécu, registre/0018 | 68 CI dont 11 rouges ; `./verifier` complet en 907 s contre 15 s en rapide, joué par chaque crochet d'envoi. | projet A | Ak à l'essai : la CI seule juge de la suite complète | cause : `pre-push` complet |
| E-55 | ≤ 2026-12-07 | vécu, registre/0020 | Deux lancements de session sur trois refusés par le filtre de l'outil. Ils sont passés quand l'auteur l'a écrit en ses propres mots. | projet A, session maître | règle au guide (accord sur la liste des sessions) | — |
| E-56 | 2026-12-07 | vécu, registre/0023 | La règle « deux projets » abandonnée par l'auteur n'était inscrite nulle part. Six fiches restaient bloquées `en cours` à cause d'elle. | ce dépôt | règle remplacée (un essai mesuré dans un projet) | cause : ancienne D-30 |
| E-57 | 2026-12-07 | vécu, registre/0026 | Le faux Python du Microsoft Store répond à `command -v`. Les contrôles Python se taisaient. | projet A, Windows | rien encore : proposition de défaut du modèle | — |
| E-58 | 2026-12-07 | vécu, registre/0026 | Un prototype séparé divergeait de l'app : cinq écarts, chaque changement écrit deux fois. | projet A | prototype arrêté, écran par plan puis dans l'app | skill construire-ecran |
| E-59 | 2026-12-07 | vécu, registre/0022 | À l'essai de la skill de revue d'écran, le verdict n'était pas déclaré sur trois écrans sur cinq ; sa déduction était fausse deux fois sur deux. | projet A | règle de la skill (verdict déclaré) | skill revue-ecran |
| E-60 | 2026-12-07 | vécu, registre/0027 | Un envoi coupé par le délai de l'outil, lu comme un échec, relancé sans relire l'état. L'arrêt par motif a coupé l'envoi d'une autre session. | projet A, poste partagé | règle | G-18, G-19 |
| E-61 | 2026-12-07 | vécu, registre/0027 | Six suites lancées en parallèle par un sous-agent de revue de ce dépôt. Quinze tests d'un autre projet arrêtés par leur délai, envoi refusé. | ce dépôt et projet A, poste partagé | règle, puis script en cours (verrou par poste) | G-20 |
| E-62 | 2026-12-08 | vécu, registre/0027 | Une pause demandée trois fois n'a pas tenu : le processus arrêté, pas l'agent qui l'avait lancé ; reprise programmée à l'heure. | ce dépôt et projet A, poste partagé | candidate K-22, en attendant le verrou de 0018 (b) | — |
| E-63 | 2026-12-08 | vécu, registre/0028 | Trois envois de main refusés : des auto-tests de `./verifier` arrêtés par leur délai (482 s pour 480 s). Les mêmes passent en CI en 1 à 11 s. | projet A | essai d'Ak commandé au projet A | cause : auto-tests lents du vérifieur |
| E-64 | 2026-12-08 | vécu, registre/0028 | Trois envois identiques avant de lire les durées. | projet A | candidate K-04 (signaux de boucle trop longue) | — |
| E-65 | 2026-12-05 | vécu, registre/0030 | Un écran à 96 473 octets a fini bloqué à 102 530 pour un plafond de 100 000. Le découpage s'est fait après coup. | projet A | candidates K-11, K-12 (skill architecte) | — |
| E-66 | 2026-12-08 | vécu, registre/0031 | La vérification a été corrigée incident par incident, chaque correctif l'alourdissant, au lieu d'être revue au passage aux sessions parallèles. | projet A | candidates K-13 à K-21 | — |
| E-67 | ≤ 2026-12-05 | vécu, registre/0024 | À la première recette sur téléphone, un rectangle gris du navigateur au toucher des boutons et un écran qui défilait à vide sous la barre d'adresse. La charte avait les règles, aucun contrôle ne les faisait respecter, et les captures sans affichage ne les montraient pas. | projet A, téléphone | script (construire-ecran F14, F18) ; règle de la skill revue-ecran (essai sur l'appareil) | CE-55 ; F18 ; RE-39 |
| E-68 | ≤ 2026-12-05 | vécu, registre/0024 | Une interface correcte mais sans profondeur ni finesse : tout ce qui se mesure était tenu, rien ne guidait le reste. | projet A | règle de la skill revue-ecran (axe finesse de la relecture à froid, en repères), hypothèse | RE-20 |
| E-69 | 2026-12-08 | vécu, registre/0029 ; `JOURNAL_METHODE.md` | Première lecture du projet A : son journal n'avait aucun bloc de vague. La lecture n'a rien compté (0 bloc, 0 constat), les constats restaient dans le récit. | projet A, lecture des journaux | gabarit (`modele/JOURNAL_METHODE.md`, posé à l'ouverture et à la migration, registre/0031) | — |
| E-70 | 2026-12-08 | vécu, retour du projet A | `budget.mjs` de construire-ecran, appelé par le lien de `~/.claude/skills`, n'affichait rien et sortait en 0 : son test « script lancé » comparait le chemin réel au chemin du lien. `plancher.mjs` avait le même défaut. | projet A, Windows, skill reliée par jonction | script (chemins réels comparés, test par un lien, construire-ecran 1.3) | — |
| E-71 | 2026-12-08 | vécu, retour du projet A ; registre/0028 | Intégrer la principale dans une branche (`./verifier --fusion`) refusé deux fois, crochet de 577 s puis 604 s : les auto-tests du vérifieur coupés à 480 s. Au second, un autre `./verifier` tournait sur le poste, dans un projet jetable, probablement un banc de ce dépôt. Un commit à 109 s pour un plafond de 60 s, même cause. | projet A, poste partagé | en attendant : auto-tests dans `tests/lents.txt` (accord de l'auteur) ; script : registre/0033 (fusion jugée par la CI, verrou, budgets) | — |
| E-72 | 2026-12-08 | vécu, retour du projet A | Une session a choisi les tests à jouer en local d'après le nom des fichiers. Deux tests visant l'élément qu'elle retirait lui ont échappé ; CI de la branche rouge, un aller-retour de plus. | projet A | candidate : chercher dans les tests le nom accessible et le rôle d'un élément retiré, pas seulement son texte (skill chantier ou construire-ecran) ; un seul cas | — |
| E-73 | 2026-12-08 | vécu, retour du projet A | Playwright lancé sans `PLAYWRIGHT_BROWSERS_PATH` a cherché ses navigateurs sous AppData : 17 échecs factices avant relance. | projet A, Windows | candidate : la variable fixée dans la configuration Playwright du projet ; un seul cas | — |
| E-74 | 2026-12-08 | vécu, retour du projet A | Une session a lancé des tests de `./verifier` pendant que son crochet de fusion tournait : verrou disputé, premier échec. | projet A | script : registre/0033 (verrou par poste ; le message dit qui tient chaque place) | — |
| E-75 | 2026-12-08 | vécu, retour du projet A | Sous Windows PowerShell 5.1, `Set-Content -Encoding utf8` ajoute un BOM : deux sujets de commit commencent par un caractère invisible. | projet A, Windows | réglage du poste, hors dépôt (environnement PowerShell 5.1), ajouté avec l'accord de l'auteur | — |
| E-77 | 2026-12-08 | vécu, retour du projet A ; registre/0035 | L'installation sur le poste qui sert l'app rejouait la suite complète : version refusée après 602,7 s pour un auto-test du vérifieur coupé par son délai, alors que la CI du commit était verte. Rien ne vérifiait que l'app relancée répondait. | projet A, poste qui sert l'app | essai commandé (registre/0035) : CI verte du commit, contrôles du poste seuls, contrôle de santé et retour arrière, durées mesurées | — |

## Externes

| Id | Date | Source | Ce qui s'est passé | Contexte | Réponse retenue | Règle liée |
|---|---|---|---|---|---|---|
| X-01 | 2025-07 | externe, [IFScale, arXiv 2507.11538](https://arxiv.org/abs/2507.11538) | Les meilleurs modèles ne suivent que 68 % de 500 instructions données ensemble. Les premières instructions sont favorisées. Un suivi de 2026 ([Arize](https://arize.com/blog/llm-instruction-following-benchmark-2026.md), source secondaire) trouve les modèles récents bien meilleurs. | consignes de rédaction, pas de code | hypothèse : budget de 400 mots par `CLAUDE.md`, à vérifier sur un petit cas | discipline, budget |
| X-02 | non datée | externe, annexe (lien à retrouver) | Sur sept projets vibe codés, une suite de tests d'authentification au vert avec un login cassé. | projets étudiés | règle du socle | R-12 |
| X-03 | non datée | externe, annexe (lien à retrouver) | 970 vulnérabilités sur sept projets vibe codés, plus de 70 % en chemins, secrets en dur et entrées non validées. | projets étudiés | script (`./verifier`, secrets) et règle | G-21 |
