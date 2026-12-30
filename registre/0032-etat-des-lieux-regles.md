# 0032 — Tour de contrôle des règles : état des lieux

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `en cours` | 400 | | `claude-opus-5-5` |

Demande de l'auteur du dépôt, transmise le 2026-12-08 : faire de ce dépôt la tour de contrôle
des règles. Une règle n'existe que si elle répond à un échec documenté ; celles qui ne servent
pas sortent. Le but est de trier, pas d'ajouter : chaque règle de plus affaiblit l'attention
portée aux autres (étude IFScale, [arXiv 2507.11538](https://arxiv.org/abs/2507.11538) : 68 %
de suivi sur 500 instructions données ensemble, pour les meilleurs modèles ; voir `ECHECS.md`, X-01).

Cinq phases : 1, cet état des lieux, sans rien modifier d'autre ; 2, un questionnaire à
l'auteur, réponses dans la section « Tranché » de cette fiche ; 3, la discipline d'entrée et de
sortie des règles ; 4, un registre des échecs ; 5, la révision mensuelle. Aucune règle ne se
retire avant la phase 2. Numéro pris sans réservation de la session maître (0028 à 0031 venaient
d'être fusionnés) : à renommer si un autre chantier le tient. Écart médian non calculable :
aucun chantier clos chiffré au registre.

## Méthode

- **Lu** : `README.md`, `CLAUDE.md`, `global/CLAUDE.md`, `modele/` (`CLAUDE.md`, `SUJETS.md`,
  `SPEC.md`, `CONTRAT.md`, `PASSATION.md`, `registre/0000-convention.md`), les neuf skills de
  `global/skills/` et leurs annexes, le registre 0001 à 0031, le CHANGELOG, et `guide/annexe.md`,
  qui donne l'échec chiffré de chaque règle ancienne du socle.
- **Une règle** : une prescription qui contraint l'agent au-delà du déroulé d'une procédure :
  interdit, obligation garde-fou, seuil chiffré, condition d'arrêt. Une étape neutre, une
  définition ou une donnée de référence n'en est pas une. Une puce qui porte deux prescriptions
  indépendantes compte pour deux.
- **Échec à l'origine** : un incident ou un constat chiffré, retrouvé dans une fiche de nature
  `defaut`, une fiche de leçons (0009 et ses applications), l'annexe ou un commit. Une fiche qui
  n'est qu'une demande (0002 à 0006, 0022 à 0026) donne l'origine de la règle, pas un échec :
  elle compte « sans échec ». Le critère exact est dans `commun.py`, avec les scripts de comptage.
- **Skills** : relevées par un sous-agent en lecture seule, selon la même définition ; trois
  conflits qu'il signale relus à la source avant de les porter ici. Ses jugements « script
  possible » sont larges : à revoir règle par règle en phase 2, pas à prendre comme acquis.
- **Hors inventaire** : `guide/` (pratiques et règles écrites pour l'humain, partie D « Sessions
  parallèles » comprise), les contrôles eux-mêmes (`./verifier`, crochets, garde), qui sont la
  forme d'une règle et non une règle de plus. Le CLAUDE.md global installé sur un poste est une
  copie du gabarit qui peut dériver ; celui du poste de l'auteur porte des sections absentes du
  gabarit. Seul le gabarit est inventorié.
- **Candidates** : les nouveautés du retour du projet A (0027 troisième incident, 0029 à 0031)
  sont comptées à part, comme candidates soumises à la discipline d'entrée, pas comme règles.

## Chiffres

Sortie de `python compter.py <dépôt> <scratch>` et `python doublons.py <dépôt> <scratch>`, le
2026-12-08, sur `95a32fa`. Scripts et TSV hors du dépôt, dans le dossier de notes partagé des
sessions de ce chantier ; à verser dans `outils/` en phase 5 si la révision mensuelle les reprend :

```
== Règles par groupe
AQ 18 · CD 38 · CE 58 · CH 53 · CX 6 · D 33 · G 27 · M 38 · OP 27 · PA 33 · R 14 · RE 43 · S 19 · VP 22
socle (CLAUDE.md, gabarits, README)	131
skills	298
total	429
candidates (fiches 0029 à 0031, hors total)	22

== Règles toujours chargées
dans un projet du modèle (G + M)	65
dans ce dépôt (G + D)	60

== Sans échec retrouvé
skills sans aucune fiche d'origine	104 / 298
socle	66 / 131
  dont toujours chargées	51 / 98
skills	243 / 298
total	309 / 429

== Forme et passage en script
déjà script, en tout ou partie (socle)	16
déjà script, en tout ou partie (skills)	27
pourraient devenir script (socle)	58
pourraient devenir script (skills)	148
simplification possible (socle)	5	G-12 M-26 M-31 D-07 D-11

== Mots toujours chargés
global/CLAUDE.md	713
modele/CLAUDE.md	812
CLAUDE.md	842
descriptions des skills	625
projet du modèle : global + modele + descriptions	2150
ce dépôt : global + CLAUDE.md + descriptions	2180

== Doublons (doublons.py)
global/CLAUDE.md et modele/CLAUDE.md : 8 puces identiques, 213 mots
global/CLAUDE.md et CLAUDE.md : 4 puces identiques, 82 mots
modele/CLAUDE.md et CLAUDE.md : 9 puces identiques, 214 mots
socle : 99 / 131 règles avec un doublon ou un conflit noté
skills : 201 / 298 règles avec un doublon ou un conflit noté
skills qui répètent un CLAUDE.md : 82
```

Les « mots toujours chargés » comptent les descriptions des skills, présentes dans chaque
session, et pas leur corps, chargé à l'appel. Correction du 2026-12-08, phase 5 : `audit-qualite`
porte `disable-model-invocation: true`, sa description n'est pas chargée. Avec la commande de
la révision mensuelle (`DISCIPLINE-DES-REGLES.md`) : descriptions chargées 577 mots, projet du
modèle 2 103, ce dépôt 2 132 avant la phase 3. Le compte par groupe est recopié sur une ligne ;
la sortie brute en donne une par groupe.

## Ce que montre l'inventaire

1. **Une règle sur trois dans les fichiers toujours chargés n'a pas d'échec retrouvé** : 51 sur
   98 (G, M, D). Les règles anciennes du socle en ont presque toutes un, chiffré par l'annexe
   (premier projet) ; celles sans échec sont surtout les règles du dépôt (D-14 à D-30, contenu
   et envoi) et les règles de cadrage (M-05 à M-10), nées de demandes.
2. **La même règle est chargée deux fois dans un projet du modèle.** Huit puces identiques entre
   `global/CLAUDE.md` et `modele/CLAUDE.md`, 213 mots : worktree, commit, bit exécutable, réglage
   d'une autre session, les trois commandes longues, tout chiffre. Plus quatre quasi identiques
   (une tâche, vérification, 80 %, --no-verify). Les skills répètent un CLAUDE.md 82 fois, dont
   « tout chiffre sort d'une commande » dans six skills.
3. **Des règles écrites qu'un script tient déjà** : M-11 (500 lignes), M-34 (CI rouge, crochet
   de fusion), C-01 (contrat de cent lignes), CV-04 (coût réel à la clôture), R-10, R-11. La
   phrase pourrait se réduire au renvoi vers le refus du script, ou disparaître.
4. **Des règles qu'un réglage remplace** : M-31 et D-11 (`git merge --no-ff`) par
   `git config merge.ff false` au jour 0 ; G-12, M-26, D-07 (un worktree par session) quand
   l'application en crée un à chaque session.
5. **Des scripts évidents** : refus de `--no-verify` et des arrêts par motif (`pkill`,
   `Stop-Process -Name`) par un hook PreToolUse (G-15, G-19) ; refus d'un fichier de test hors
   `tests/` (M-19) ; numéro de fiche en double (CV-01, CV-02) ; verrou par poste pour les suites
   lourdes (G-20, déjà en cours dans 0018 (b)).
6. **Le corps des skills est le plus gros gisement** : 298 règles, 243 sans échec documenté. Il
   ne charge pas le contexte de chaque session, mais une skill appelée apporte toutes les
   siennes en même temps : chantier 53, construire-ecran 58.

## Conflits et trous à trancher en phase 2

- **Règle d'entrée « deux projets ».** La consigne de cette tour de contrôle garde « une pratique
  doit avoir marché dans deux projets » comme condition pour passer d'hypothèse à règle ;
  registre/0023, tranché du 2026-12-07 (« Abandon complet »), l'a remplacée par un essai mesuré
  dans un seul projet (D-30). La candidate K-20 (0031, point 8) dit « pas de règle avant le
  deuxième cas réel ». Une seule des trois formes doit rester.
- **Vérification d'une session à part.** CH-39 (en local, jamais la suite complète) contre G-10
  et M-23 (lancer la vérification du projet avant de dire fini) : dire laquelle fait foi pour une
  session à part.
- **Cibles tactiles.** CD-23 (cadrage-design : 48 px au moins) contre CE-52 (construire-ecran,
  F11 : 24 px interdit, 48 px recommandé au téléphone).
- **verification-prealable.** VP-02 (« un point bloquant arrête la skill ») et VP-22 (une action
  par point bloquant, sous le tableau complet) : tension mineure, à reformuler.
- **Glossaire absent.** M-17 exige le vocabulaire du glossaire ; le modèle n'en fournit aucun.
- **Données réelles.** M-20 (tests sur données réelles anonymisées) contre la difficulté 5 de
  registre/0026 (projets où l'agent ne lit jamais le réel) et CE-02, RE-02 (données fictives
  pour l'écran).
- **Abstraction.** M-16 (pas d'abstraction avant le deuxième cas) et la candidate K-11/K-17
  (0030 : « un fichier dédié n'est pas une abstraction ») : à fondre en une règle.
- **Envoi.** G-17 (rien n'est envoyé sans demande) et D-14 (push libre sous conditions) ne se
  contredisent pas : les règles du projet priment. À garder lisible.

## Reste

- 2026-12-08, fait : phase 2, réponses dans « Tranché ».
- 2026-12-08, fait : phase 3, `DISCIPLINE-DES-REGLES.md` à la racine, renvoyé par une ligne du
  `CLAUDE.md` du dépôt (« Contenu ») et ajouté à la phrase de licence des textes du README. À la
  racine plutôt que dans le registre, qui ne range que des fiches numérotées, ou dans `guide/`,
  qui ne renvoie pas au registre.
- 2026-12-08, fait : phase 4, `ECHECS.md` à la racine, distinct de `registre/`, rempli depuis les
  fiches 0001 à 0031 et l'annexe ; trois échecs externes, chacun lié à une règle existante.
  Les échecs causés par une règle ou un contrôle portent « cause : » dans « Règle liée ».
- 2026-12-08, fait : phase 5, section « Réviser chaque mois » de `DISCIPLINE-DES-REGLES.md`
  (pas de fichier de plus). Proposer la skill `revision-regles` après trois révisions faites de
  la même façon.
- Fiches de mise en œuvre à ouvrir, chacune avec son accord, numéros à réserver par la session
  maître : dédoublonnage et plafonds des deux `CLAUDE.md` avec le pack « sessions parallèles » ;
  les quatre lots de scripts ; les quatre conflits ; une colonne de statut (`hypothèse`,
  `règle`) dans un inventaire vivant, que la première révision mensuelle tient à jour. Rien
  n'en est appliqué par cette fiche.
- 2026-12-08, fait par registre/0039 : dédoublonnage et plafonds des deux `CLAUDE.md`, pack
  « sessions parallèles » dans `modele/SESSIONS_PARALLELES.md`. Ce que devient chaque règle G et
  M y est écrit ; l'inventaire ci-dessous reste le relevé de `95a32fa`.
- Règle ajoutée par ce chantier : la ligne de renvoi du `CLAUDE.md` du dépôt (D-34, échecs
  E-11 et X-01 de `ECHECS.md`), seule permise hors de la discipline elle-même.

## Avant et après ce chantier

Commandes : celles de la phase 1 et de la révision mensuelle, le 2026-12-08.

| mesure | avant (95a32fa) | après |
|---|---|---|
| règles inventoriées | 429 | 430 (D-34), plus la discipline elle-même |
| mots toujours chargés, projet du modèle | 2 103 | 2 103 |
| mots toujours chargés, ce dépôt | 2 132 | 2 152 |
| règles sans échec retrouvé | 309 | 309, passées `hypothèse`, aucune retirée |
| règles passées en script | 0 | 0 : quatre lots décidés, à faire par fiche |

Le chantier a posé la méthode ; la baisse viendra des fiches de mise en œuvre.

## Tranché

Questionnaire de la phase 2, 2026-12-08, l'auteur du dépôt. L'auteur n'a pas lu l'inventaire en
entier (« trop long ») : les questions portaient sur des lots, pas règle par règle.

- **Règles sans échec retrouvé (309).** « Il faut garder comme hypothèse et trouver un moyen de
  supprimer celles qui produiraient plus de mal que de bien. » Elles passent `hypothèse` dans
  l'inventaire, sans mot ajouté aux `CLAUDE.md`. Les garde-fous de l'irréversible ou du public
  (rien de personnel, licences, `--no-verify`, envoi, secrets) restent des règles. La
  discipline de la phase 3 porte une sortie pour nuisance : une règle citée comme cause d'un
  échec (blocage, temps perdu, contradiction) se revoit ou sort sans attendre six mois.
- **Évaluation régulière.** « Il faudra une évaluation régulière des règles » : c'est la
  révision mensuelle de la phase 5.
- **CLAUDE.md.** « Un seul endroit, plafonds 400. » Chaque règle vit à un seul endroit : les
  règles communes dans `global/CLAUDE.md`, celles propres au projet dans `modele/CLAUDE.md` ; les
  skills renvoient au lieu de répéter. 400 mots au plus pour chacun des deux, contrôlé par un
  script. Le pack « sessions parallèles » sort dans un fichier lu à la demande ; le socle
  débutant reste chargé. En plus : « que chaque projet reconnaisse que vibe-coding a une vue
  d'ensemble des différents documents sources, pour s'assurer qu'il n'y a pas de doublon » :
  un projet n'ajoute pas de règle de méthode chez lui, il la remonte ici (rejoint la candidate
  K-01, registre/0029).
- **Scripts d'abord**, après un tableau avantage, inconvénient et risque : les quatre lots.
  (1) Hooks d'outil : refus de `--no-verify` et des arrêts par motif ; essai sur copie jetable
  avant activation, puisqu'un hook de `global/hooks/` agit aussitôt sur tout le poste.
  (2) `git config merge.ff false`, avec `pull.ff only`, posé par l'installation, la migration et
  contrôlé par `verification-prealable`. (3) Contrôles de `./verifier` : test hors de `tests/`,
  numéro de fiche en double, « à revoir » laissé par un choix tranché ; après la fusion de 0018,
  qui modifie `./verifier`. (4) Contrôles CI du dépôt : ligne « Pour qui », pas de renvoi à
  `registre/` dans la doc, `py_compile` des hooks, `LICENSE-TEXTES` intact.
- **Conflits.** « Appliquer les quatre. » (1) Une hypothèse devient règle d'un projet après un
  essai mesuré dans un projet (registre/0023) ; elle entre dans `global/` ou `modele/`, communs à
  tous, après deux projets. (2) Une session à part ne joue en local que la vérification rapide
  et les tests de son chantier ; la CI de sa branche fait foi, et G-10, M-23 le disent. (3) Cibles
  tactiles : 24 px interdit (norme), 48 px recommandé ; cadrage-design s'aligne sur
  construire-ecran. (4) M-17 renvoie à la fiche du sujet « vocabulaire » au lieu d'un glossaire
  que le modèle ne fournit pas.

## Inventaire

Relevé du 2026-12-08. La révision de décembre (registre/0086) ne l'a pas refait : les règles venues depuis sont dans leurs fiches.

Colonnes : Id (stable) ; Où ; Énoncé ; Échec à l'origine ; Source (vécu, ou externe) ; Forme ;
Script possible ; Public (débutant, avancé, parallèle : sessions parallèles ou sans
surveillance) ; Toujours chargée (oui si dans un CLAUDE.md) ; Doublons, conflits. Les Id des
skills reprennent leurs initiales : AQ audit-qualite, CD cadrage-design, CH chantier, CX
chercher-l-existant, CE construire-ecran, OP ouverture-projet, PA passation, RE revue-ecran, VP
verification-prealable. Les gabarits de `modele/` portent S (SUJETS), SP (SPEC), C (CONTRAT),
CV (convention), P (PASSATION).

### `global/CLAUDE.md` (gabarit du CLAUDE.md commun)

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| G-01 | global/CLAUDE.md:6 Environnement | L'agent ne devine rien de la section Environnement. | annexe, « Environnement réglé au jour 0 » : quatre sessions arrêtées au dernier envoi | vécu | règle écrite | non | débutant | oui | — |
| G-02 | global/CLAUDE.md:8 Environnement | N'écrire aucune commande d'un autre shell que celui déclaré. | aucun | — | règle écrite | oui partiel : hook PreToolUse qui refuse une syntaxe d'un autre shell | débutant | oui | — |
| G-03 | global/CLAUDE.md:12 Environnement | Sans droits d'administration, ne rien installer qui en demande. | aucun | — | règle écrite | non | débutant | oui | — |
| G-04 | global/CLAUDE.md:16 Environnement | Outils durables hors de tout dossier que l'application de l'agent redirige. | CHANGELOG 4.2, partie F : écritures redirigées par une application empaquetée | vécu | règle écrite | non | avancé | oui | — |
| G-05 | global/CLAUDE.md:26 Avant d'agir | Une tâche par demande. | annexe, règle 8 : sessions poussées à 97-98 % de contexte, lots sautés | vécu | règle écrite | non | débutant | oui | M-03, D-03, README 8 |
| G-06 | global/CLAUDE.md:26 Avant d'agir | Si la tâche touche plus de deux fichiers, le dire avant de commencer. | aucun | — | règle écrite | oui : hook qui compte les fichiers modifiés du tour et avertit | débutant | oui | M-03, D-03 |
| G-07 | global/CLAUDE.md:27 Avant d'agir | Une décision déjà prise est dans un fichier du projet : la chercher avant de poser la question. | annexe, règle 9 : questions tranchées rouvertes dans au moins deux sessions | vécu | règle écrite | non | débutant | oui | M-02, D-02, CV-07, README 9 |
| G-08 | global/CLAUDE.md:28 Avant d'agir | Ce que la donnée ne tranche pas est une question pour l'humain, jamais une hypothèse. | annexe, règle 6 : 21 des 209 points clos étaient des arbitrages découverts en route | vécu | règle écrite | non | débutant | oui | SP-01, README 6 |
| G-09 | global/CLAUDE.md:31 Cadrage | Avant le premier fichier de code d'un dossier sans ./verifier, proposer la skill ouverture-projet. | aucun (0004 : demande, pas incident) | — | règle écrite | oui : hook SessionStart qui avertit quand ./verifier manque | débutant | oui | OP (déclencheur de la skill) |
| G-10 | global/CLAUDE.md:34 Preuve | Avant de déclarer une tâche finie, lancer la vérification du projet et coller sa sortie. | aucun incident chiffré (README 11, pourquoi générique) | — | règle écrite | oui partiel : hook Stop qui exige une sortie de vérification dans le tour | débutant | oui | M-23, D-31, README 11 |
| G-11 | global/CLAUDE.md:35 Preuve | Tout chiffre cité sort d'une commande. | annexe, règle 13 : 33 décisions annoncées au lieu de 27, 499 verdicts au lieu de 504 | vécu | règle écrite | non | débutant | oui | M-24, D-32, README 13 |
| G-12 | global/CLAUDE.md:38 Git | Toute session qui écrit travaille dans son propre worktree. | annexe, « Un worktree par session » : lignes indexées d'une session emportées par une autre | vécu | règle écrite | simplification : l'application crée déjà un worktree par session | parallèle | oui | M-26, D-07 |
| G-13 | global/CLAUDE.md:39 Git | Committer après chaque étape qui marche, avec ses seuls fichiers. | annexe, règle 4 : 14 jours hors historique ; « Un worktree par session » | vécu | règle écrite | non | débutant | oui | M-27, D-08, README 4 |
| G-14 | global/CLAUDE.md:40 Git | Bit exécutable : git commit -- chemins pour un fichier suivi ; git add --chmod=+x puis commit sans chemin pour un script nouveau, contrôle 100755. | README, jour 0 : premier commit refusé sous Windows sans le bit | vécu | script partiel (pre-commit du modèle refuse un hook hors 100755) | oui : étendre le refus à tout fichier à shebang | avancé | oui | M-28, D-09 |
| G-15 | global/CLAUDE.md:41 Git | Jamais --no-verify ; un hook qui refuse se corrige ou se signale. | aucun incident de --no-verify retrouvé | — | règle écrite | oui : hook PreToolUse qui refuse --no-verify | débutant | oui | M-29, D-05 |
| G-16 | global/CLAUDE.md:42 Git | Ne jamais défaire un réglage git d'une autre session : le signaler. | annexe, « Un worktree par session » : hook activé sans validation | vécu | règle écrite | non | parallèle | oui | M-30, D-10 |
| G-17 | global/CLAUDE.md:43 Git | Rien n'est envoyé au dépôt distant sans demande de l'humain. | aucun (0001, tranché : décision, pas incident) | — | règle écrite | oui : permission deny sur git push dans les réglages | débutant | oui | D-14 (le dépôt l'assouplit, ses règles priment) |
| G-18 | global/CLAUDE.md:46 Commandes longues | Commande longue en arrière-plan, sortie dans un fichier ; délai d'outil dépassé : vérifier qu'elle ne tourne plus et relire l'état avant de relancer. | 0027 : envoi relancé sur un délai d'outil, deux envois de main en parallèle | vécu | règle écrite | non | parallèle | oui | M-35, CH (étape 9), PA (section 2) |
| G-19 | global/CLAUDE.md:47 Commandes longues | N'arrêter que ses propres processus, par numéro noté ; jamais par motif. | 0027 : arrêt par motif « push » qui a coupé l'envoi d'une autre session | vécu | règle écrite | oui : hook PreToolUse qui refuse pkill, killall, Stop-Process -Name | parallèle | oui | M-36 |
| G-20 | global/CLAUDE.md:48 Commandes longues | Une suite lourde à la fois sur le poste ; plusieurs en parallèle se demandent avec leur nombre. | 0027, second incident : six suites en parallèle, 15 tests en délai ; 0009 Ab, B2 | vécu | règle écrite | oui : verrou par poste (0018 partie b, en cours) | parallèle | oui | M-37, CH (garde-fous) |
| G-21 | global/CLAUDE.md:51 Secrets et données | Aucun secret dans le code ni dans git. | annexe, « Secrets et entrées » : 970 vulnérabilités sur sept projets | externe, sans lien dans l'annexe | règle écrite (script dans les projets du modèle : ./verifier) | oui : déjà fait par ./verifier du modèle | débutant | oui | M-29, README 10 |
| G-22 | global/CLAUDE.md:52 Secrets et données | Données réelles de personnes anonymisées dans les tests, absentes de git et des sorties inutiles. | aucun | — | règle écrite (script partiel : ./verifier refuse les fichiers de données) | oui partiel : déjà fait pour les fichiers de données | débutant | oui | M-20 |
| G-23 | global/CLAUDE.md:55 Skills | Proposer une skill quand un enchaînement stable a été refait trois fois ; ne l'écrire qu'après validation. | aucun | — | règle écrite | non | avancé | oui | — |
| G-24 | global/CLAUDE.md:56 Skills | Une skill commune ne cite aucun fichier en dur. | aucun | — | règle écrite | oui : contrôle CI qui cherche des chemins en dur dans global/skills/ | avancé | oui | — |
| G-25 | global/CLAUDE.md:57 Skills | Une skill commune n'écrit aucune commande propre à un système : elle lit Environnement ; valeur absente, la demander. | aucun | — | règle écrite | oui partiel : contrôle CI de motifs propres à un shell | avancé | oui | — |
| G-26 | global/CLAUDE.md:60 Fin de session | Au-delà de 80 % de contexte : commit, passation, arrêt. | annexe, règle 8 : sessions à 97-98 % de contexte | vécu | règle écrite | oui partiel : hook PreCompact qui rappelle la passation | débutant | oui | M-38, D-33 |
| G-27 | global/CLAUDE.md:61 Fin de session | En fin de discussion, lancer passation, qui dit si la discussion peut être archivée. | aucun (0002 : demande) | — | règle écrite | non | avancé | oui | PA |

### `modele/CLAUDE.md`

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| M-01 | modele/CLAUDE.md:6 Avant d'agir | Lire PASSATION.md et le dernier commit, rien d'autre sans raison. | annexe, « Fichier de règles court » : 80 000 tokens ouverts avant de commencer | vécu | règle écrite | oui : hook SessionStart qui injecte PASSATION.md | débutant | oui | D-01 |
| M-02 | modele/CLAUDE.md:7 Avant d'agir | Avant une question, chercher la réponse dans les sections « Tranché » du registre. | annexe, règle 9 | vécu | règle écrite | non | débutant | oui | G-07, CV-07 |
| M-03 | modele/CLAUDE.md:8 Avant d'agir | Une tâche par demande ; plus de deux fichiers, le dire. | annexe, règle 8 | vécu | règle écrite | non | débutant | oui | G-05, G-06 (mot pour mot) |
| M-04 | modele/CLAUDE.md:9 Avant d'agir | Avant le premier fichier de code, vérifier soi-même structure écrite, CONTRAT.md à jour et contrat d'entrée essayé sur une vraie source. | 0007 : premier fichier de code sans structure, arrêté par l'utilisateur | vécu | règle écrite | oui partiel : ./verifier refuse du code tant que SUJETS.md n'a pas « structure » tranché | débutant | oui | S (sujet structure), OP |
| M-05 | modele/CLAUDE.md:12 Cadrage | Un sujet de SUJETS.md se propose quand son déclencheur est atteint, en fin de réponse, un seul à la fois. | aucun (0004 : demande) | — | règle écrite | non | débutant | oui | PA (« Prochain sujet dû ») |
| M-06 | modele/CLAUDE.md:12 Cadrage | Avant une tâche qui franchit le butoir d'un sujet ouvert, s'arrêter et proposer son questionnaire. | aucun direct (0007, 0009 A9 : lignes manquantes de la carte) | — | règle écrite | oui partiel : contrôle qui compare « Événements atteints » et butoirs ouverts | débutant | oui | — |
| M-07 | modele/CLAUDE.md:12 Cadrage | Un report se fait jusqu'à un événement nommé. | aucun | — | règle écrite | oui : contrôle de format de la colonne état de SUJETS.md | débutant | oui | S-01 |
| M-08 | modele/CLAUDE.md:13 Cadrage | Quand un choix se tranche, chercher « à revoir » et mettre à jour les documents qui l'attendaient dans le même commit. | 0007, cause 2 : document « à revoir » jamais rouvert | vécu | règle écrite | oui partiel : ./verifier liste les « à revoir » au commit d'un Tranché | débutant | oui | — |
| M-09 | modele/CLAUDE.md:14 Cadrage | Classer chaque choix de design (convention, charte, goût) ; seul le choix de charte se justifie, source citée. | aucun (0005 : reprise d'un prompt qui a marché) | — | règle écrite | non | avancé | oui | CD |
| M-10 | modele/CLAUDE.md:14 Cadrage | Ce qui se mesure (contraste, cibles, couleurs hors jetons) se vérifie par une commande. | aucun | — | règle écrite | oui : outils de cadrage-design et construire-ecran | avancé | oui | CD, CE |
| M-11 | modele/CLAUDE.md:17 Code | Fichier de code : 500 lignes maximum, tous langages. | annexe, « Plafond de taille » et « tous langages » : 33 fichiers de plus de 800 lignes, page HTML de 2 612 lignes | vécu | script (./verifier avertit à 500, échoue à 800) | déjà | débutant | oui | D-27, README (socle) |
| M-12 | modele/CLAUDE.md:18 Code | Fonction : au-delà de 80 lignes, scinder ou justifier. | annexe : 90 fonctions de plus de 80 lignes, une de 1 768 | vécu | script (./verifier, Python seul) | oui : étendre à JS | débutant | oui | D-27 |
| M-13 | modele/CLAUDE.md:19 Code | Séparer récupération des données, calculs et affichage. | annexe, « La ligne de commande n'orchestre pas » : fonction principale de 1 768 lignes | vécu | règle écrite | non | avancé | oui | — |
| M-14 | modele/CLAUDE.md:20 Code | Passer connexions, clients et horloge en paramètre. | aucun (CHANGELOG v3 : kit de contribution, tests déterministes) | externe, sans lien | règle écrite | non | avancé | oui | M-20 |
| M-15 | modele/CLAUDE.md:21 Code | Pas de valeur métier en dur : table de référence. | aucun chiffré (README 7, pourquoi générique) | — | règle écrite | non | débutant | oui | README 7 |
| M-16 | modele/CLAUDE.md:22 Code | Pas d'abstraction avant le deuxième cas réel ; pas d'option non demandée. | aucun (CHANGELOG 4 : relecture d'un développeur) | externe, sans lien | règle écrite | non | débutant | oui | README 5, 7 ; candidat 0030 (« un fichier dédié n'est pas une abstraction ») |
| M-17 | modele/CLAUDE.md:23 Code | Noms : vocabulaire du glossaire ; mot absent, demander. | aucun direct (annexe 6 : nom de champ supposé) | vécu | règle écrite | non | débutant | oui | le modèle ne fournit aucun glossaire |
| M-18 | modele/CLAUDE.md:24 Code | Avant d'écrire un utilitaire, chercher une bibliothèque. | aucun (guide, à tester : partir de l'existant) | — | règle écrite | non | débutant | oui | CX |
| M-19 | modele/CLAUDE.md:27 Tests | Tests dans tests/, jamais dans src/. | annexe : tests intégrés, 21,8 % des lignes de code | vécu | règle écrite (./verifier ne lit les tests que dans tests/) | oui : ./verifier refuse un fichier de test hors tests/ | débutant | oui | — |
| M-20 | modele/CLAUDE.md:28 Tests | Tests sur données réelles anonymisées, date fixée, ordre explicite. | aucun chiffré (CHANGELOG v3 : tests déterministes) | externe, sans lien | règle écrite | non | avancé | oui | G-22 ; 0026 difficulté 5 (projets sans données réelles lisibles) |
| M-21 | modele/CLAUDE.md:29 Tests | Règle métier non tranchée par la donnée : test ignoré marqué ARBITRAGE. | annexe, règle 6 : arbitrages découverts en route | vécu | règle écrite | oui : ./verifier compte les ARBITRAGE et les cite | avancé | oui | G-08 |
| M-22 | modele/CLAUDE.md:30 Tests | Test à données locales ou secret : le nommer dans tests/locaux.txt ; la CI le saute ; ne jamais le supprimer. | aucun | — | script partiel (./verifier saute en CI) | non | avancé | oui | — |
| M-23 | modele/CLAUDE.md:33 Preuve | Lancer ./verifier avant de déclarer une tâche finie, coller sa sortie. | aucun incident chiffré | — | règle écrite | oui partiel : hook Stop | débutant | oui | G-10 (même règle, nom de commande en plus) |
| M-24 | modele/CLAUDE.md:34 Preuve | Tout chiffre cité sort d'une commande. | annexe, règle 13 | vécu | règle écrite | non | débutant | oui | G-11 (mot pour mot) |
| M-25 | modele/CLAUDE.md:35 Preuve | Un contrôle de ./verifier mesure ce que nomme sa décision et cite sa fiche. | 0008, règle 3 : budget de 100 ko mesuré sur tous les écrans non compressés | vécu (un projet) | règle écrite | oui partiel : ./verifier exige un renvoi « fiche NNNN » par contrôle | avancé | oui | — |
| M-26 | modele/CLAUDE.md:38 Git | Toute session qui écrit travaille dans son propre worktree. | annexe, « Un worktree par session » | vécu | règle écrite | simplification : worktree créé par l'application | parallèle | oui | G-12 (mot pour mot) |
| M-27 | modele/CLAUDE.md:39 Git | Committer après chaque étape qui marche, avec ses seuls fichiers. | annexe, règle 4 | vécu | règle écrite | non | débutant | oui | G-13 (mot pour mot) |
| M-28 | modele/CLAUDE.md:40 Git | Bit exécutable (même procédure que G-14). | README, jour 0 | vécu | script partiel | oui | avancé | oui | G-14 (mot pour mot) |
| M-29 | modele/CLAUDE.md:41 Git | Fichiers interdits dans .gitignore et refusés par le hook ; jamais --no-verify. | aucun pour --no-verify | — | script (fichiers interdits) + règle écrite (--no-verify) | oui : hook PreToolUse | débutant | oui | G-15 |
| M-30 | modele/CLAUDE.md:42 Git | Ne jamais défaire un réglage git d'une autre session. | annexe, « Un worktree par session » | vécu | règle écrite | non | parallèle | oui | G-16 (mot pour mot) |
| M-31 | modele/CLAUDE.md:43 Git | Fusionner avec git merge --no-ff : une avance rapide ne joue aucun hook. | aucun | — | règle écrite | simplification : git config merge.ff false posé au jour 0 | parallèle | oui | D-11 |
| M-32 | modele/CLAUDE.md:44 Git | Session maître : fusionner une branche dès qu'elle est prête et relue ; exception des fichiers communs. | aucun (0021, tranché : « il faut définir des règles ») | — | règle écrite | non | parallèle | oui | D-12 ; guide D |
| M-33 | modele/CLAUDE.md:45 Git | Pas de branche de vague ; une branche en cours intègre la principale avant de dire « prêt ». | aucun (0021, tranché) | — | règle écrite | non | parallèle | oui | D-13 ; CH (étape 9) |
| M-34 | modele/CLAUDE.md:46 Git | Dernière CI de la principale rouge : ne fusionner qu'une branche reparation/ ; le hook le vérifie. | 0015 : CI rouge sur quatre envois, deux fusions par-dessus | vécu | script (pre-merge-commit) | déjà | parallèle | oui | — |
| M-35 | modele/CLAUDE.md:49 Commandes longues | Comme G-18. | 0027 | vécu | règle écrite | non | parallèle | oui | G-18 (mot pour mot) |
| M-36 | modele/CLAUDE.md:50 Commandes longues | Comme G-19. | 0027 | vécu | règle écrite | oui | parallèle | oui | G-19 (mot pour mot) |
| M-37 | modele/CLAUDE.md:51 Commandes longues | Comme G-20. | 0027, second incident | vécu | règle écrite | oui : verrou par poste | parallèle | oui | G-20 (mot pour mot) |
| M-38 | modele/CLAUDE.md:54 Fin de session | Au-delà de 80 % de contexte : commit, PASSATION.md, arrêt. | annexe, règle 8 | vécu | règle écrite | oui partiel | débutant | oui | G-26 |

### `CLAUDE.md` du dépôt

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| D-01 | CLAUDE.md:6 Avant d'agir | Lire PASSATION.md et le dernier commit, rien d'autre sans raison. | annexe, « Fichier de règles court » | vécu | règle écrite | oui : hook SessionStart | avancé | oui (dépôt) | M-01 |
| D-02 | CLAUDE.md:7 Avant d'agir | Décision déjà prise : la chercher dans PASSATION.md, le CHANGELOG ou un commit avant de demander. | annexe, règle 9 | vécu | règle écrite | non | avancé | oui (dépôt) | G-07 |
| D-03 | CLAUDE.md:8 Avant d'agir | Une tâche par demande ; plus de deux fichiers, le dire. | annexe, règle 8 | vécu | règle écrite | non | avancé | oui (dépôt) | G-05, G-06 |
| D-04 | CLAUDE.md:11 Rien de personnel | Aucun nom de personne ou d'organisation privée, chemin personnel, adresse, nom de projet, client ou outil interne, secret. | aucun incident retrouvé (règle d'un dépôt public, 02e8c26) | — | script (garde de publication) + règle écrite | déjà, sauf ce qui manque aux listes | avancé | oui (dépôt) | D-14 (relecture du diff) |
| D-05 | CLAUDE.md:12 Rien de personnel | La garde de publication contrôle chaque commit et envoi ; ne jamais la contourner (--no-verify, core.hooksPath, listes). | aucun | — | script + règle écrite | oui : hook PreToolUse (--no-verify, git config core.hooksPath) | avancé | oui (dépôt) | G-15 |
| D-06 | CLAUDE.md:13 Rien de personnel | Un refus de la garde se corrige ou se signale ; une liste privée ne se lit ni ne s'affiche. | aucun | — | règle écrite | oui partiel : permission deny en lecture sur les listes | avancé | oui (dépôt) | G-15 |
| D-07 | CLAUDE.md:16 Git | Toute session qui écrit travaille dans son propre worktree. | annexe, « Un worktree par session » | vécu | règle écrite | simplification | parallèle | oui (dépôt) | G-12 |
| D-08 | CLAUDE.md:17 Git | Committer après chaque étape qui marche, avec ses seuls fichiers ; un commit par point demandé. | annexe, règle 4 | vécu | règle écrite | non | avancé | oui (dépôt) | G-13 |
| D-09 | CLAUDE.md:18 Git | Bit exécutable (même procédure que G-14). | README, jour 0 | vécu | script partiel | oui | avancé | oui (dépôt) | G-14 |
| D-10 | CLAUDE.md:19 Git | Ne jamais défaire un réglage git d'une autre session. | annexe, « Un worktree par session » | vécu | règle écrite | non | parallèle | oui (dépôt) | G-16 |
| D-11 | CLAUDE.md:20 Git | Fusionner avec git merge --no-ff. | aucun | — | règle écrite | simplification : git config merge.ff false | parallèle | oui (dépôt) | M-31 |
| D-12 | CLAUDE.md:21 Git | Session maître : fusionner dès qu'une branche est prête et relue ; exception des fichiers communs. | aucun (0021) | — | règle écrite | non | parallèle | oui (dépôt) | M-32 |
| D-13 | CLAUDE.md:22 Git | Pas de branche de vague ; intégrer la principale avant « prêt ». | aucun (0021) | — | règle écrite | non | parallèle | oui (dépôt) | M-33 |
| D-14 | CLAUDE.md:25 Envoi | Push libre si pre-push, tests et relecture du diff passent. | aucun | — | règle écrite (pre-push : script) | non | avancé | oui (dépôt) | G-17 (l'assouplit) |
| D-15 | CLAUDE.md:26 Envoi | Sur main, seulement par fusion --no-ff d'une branche à CI verifier-depot verte ; verifier-macos indicatif. | aucun (0001 : CI macOS ; CHANGELOG 4.4) | — | règle écrite | oui : protection de branche côté serveur | avancé | oui (dépôt) | M-34 |
| D-16 | CLAUDE.md:27 Envoi | Après fusion et CI verte : retirer worktree, branche locale et distante, sans demander. | aucun | — | règle écrite | oui : script de nettoyage | avancé | oui (dépôt) | — |
| D-17 | CLAUDE.md:28 Envoi | Toujours demander avant push --force, suppression de branche non fusionnée, modification de .githooks/, des listes, des licences, et sur tout doute de donnée personnelle. | aucun | — | règle écrite | oui partiel : permissions ask dans les réglages | avancé | oui (dépôt) | D-22 |
| D-18 | CLAUDE.md:31 Contenu | Textes sous CC BY 4.0, code sous MIT ; un nouveau dossier de code s'ajoute à la phrase de licence du README. | aucun | — | règle écrite | oui : contrôle CI des dossiers de premier niveau | avancé | oui (dépôt) | — |
| D-19 | CLAUDE.md:32 Contenu | Doc à réutiliser dans README et guide/, outillage dans modele/ et global/ ; une page nouvelle s'ajoute au tableau du README. | aucun | — | règle écrite | oui : contrôle CI des liens du tableau | avancé | oui (dépôt) | — |
| D-20 | CLAUDE.md:33 Contenu | Chaque page de guide/ commence par « Pour qui, avant quoi ». | aucun | — | règle écrite | oui : grep en CI | avancé | oui (dépôt) | — |
| D-21 | CLAUDE.md:33 Contenu | La doc ne renvoie jamais à registre/ ni à outils/. | aucun | — | règle écrite | oui : grep en CI | avancé | oui (dépôt) | — |
| D-22 | CLAUDE.md:34 Contenu | Ne jamais modifier LICENSE-TEXTES. | aucun | — | règle écrite | oui : garde qui refuse un diff de ce fichier | avancé | oui (dépôt) | D-17 |
| D-23 | CLAUDE.md:35 Contenu | Le pourquoi vit dans les textes ; modele/ et global/ à l'impératif, sans justification. | annexe, « Fichier de règles court » : 1 306 lignes, 26 000 tokens | vécu | règle écrite | non | avancé | oui (dépôt) | — |
| D-24 | CLAUDE.md:36 Contenu | Tout changement visible au CHANGELOG ; nouvelle version : relancer estampiller_modele.py. | aucun (0025 : rien ne vérifie la version d'une skill) | — | script partiel (contrôle de tampon en CI) | oui : contrôle 0025 | avancé | oui (dépôt) | — |
| D-25 | CLAUDE.md:37 Contenu | global/skills/ et global/hooks/ sont reliés à ~/.claude : une modification y est active aussitôt. | aucun | — | règle écrite (constat) | non | avancé | oui (dépôt) | D-26 |
| D-26 | CLAUDE.md:38 Contenu | Une skill se modifie dans le dépôt, sur une branche et dans un worktree, jamais à travers ~/.claude. | aucun retrouvé (34ae085, sans constat) | — | règle écrite | oui : hook PreToolUse qui refuse une écriture sous ~/.claude/skills | avancé | oui (dépôt) | — |
| D-27 | CLAUDE.md:41 Code | Fichier de code 500 lignes maximum ; fonction de plus de 80 lignes, scinder ou justifier. | annexe, plafond de taille | vécu | règle écrite (pas de ./verifier dans ce dépôt) | oui : contrôle CI | avancé | oui (dépôt) | M-11, M-12 |
| D-28 | CLAUDE.md:42 Code | Un script de modele/ ou global/ se teste dans un dépôt jetable, jamais sur ce dépôt ni sur ~/.claude. | aucun | — | règle écrite | non | avancé | oui (dépôt) | — |
| D-29 | CLAUDE.md:43 Code | Après une modification de global/hooks/ : py_compile, puis un essai sur un fichier jetable. | aucun retrouvé (le texte dit : une erreur coupe la garde en silence) | — | règle écrite | oui : py_compile en CI | avancé | oui (dépôt) | — |
| D-30 | CLAUDE.md:44 Code | Une modification de skill n'est terminée qu'après avoir marché dans un projet, mesure relevée. | aucun (0023 : arbitrage) | — | règle écrite | non | avancé | oui (dépôt) | conflit avec la consigne « deux projets » de cette session (0023 l'a abandonnée) |
| D-31 | CLAUDE.md:47 Preuve | Avant de déclarer fini : garde_publication.py --disque, sortie collée. | aucun | — | règle écrite | oui partiel : hook Stop | avancé | oui (dépôt) | G-10 |
| D-32 | CLAUDE.md:48 Preuve | Tout chiffre cité sort d'une commande. | annexe, règle 13 | vécu | règle écrite | non | avancé | oui (dépôt) | G-11 |
| D-33 | CLAUDE.md:51 Fin de session | Au-delà de 80 % de contexte : commit, PASSATION.md, arrêt. | annexe, règle 8 | vécu | règle écrite | oui partiel | avancé | oui (dépôt) | G-26 |

### Gabarits de `modele/` : `SUJETS.md`, `SPEC.md`, `CONTRAT.md`, convention, `PASSATION.md`

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| S-01 | modele/SUJETS.md:7 Carte | Déclencheur : pas avant ; butoir : pas après ; quatre états seulement. | aucun (0003 : demande) | — | règle écrite | oui : contrôle de format de SUJETS.md | débutant | non | M-05, M-07 |
| S-02 | modele/SUJETS.md:10 Carte | Un choix technique tranché est une fiche arbitrage avec sa réversibilité. | aucun (0003, tranché) | — | règle écrite | non | avancé | non | — |
| S-03 | modele/SUJETS.md:10 Carte | Un choix coûteux à défaire attend l'accord explicite de l'utilisateur. | aucun | — | règle écrite | non | débutant | non | — |
| S-04 | modele/SUJETS.md:14 Événements | Un événement par ligne, daté, ajouté le jour où il se produit. | aucun | — | règle écrite | non | débutant | non | — |
| SP-01 | modele/SPEC.md:5 | Toute réponse « je ne sais pas » va dans Questions ouvertes, pas dans une hypothèse. | annexe, règle 6 | vécu | règle écrite | non | débutant | non | G-08 |
| C-01 | modele/CONTRAT.md:5 | Cent lignes au plus ; au-delà, découper le projet. | aucun chiffré (README 2) | — | script (./verifier) | déjà | débutant | non | README 2 |
| C-02 | modele/CONTRAT.md:21 | Le code ne lit et n'écrit que ses dépendances déclarées ; un test le vérifie. | aucun | — | règle écrite (test du projet) | oui : test fourni par le modèle | avancé | non | — |
| C-03 | modele/CONTRAT.md:25 | Avant d'écrire ailleurs : registre de ce qui sera écrit, retour arrière testé. | annexe, règle 14 : 21 % du budget et un tiers des défauts sur l'étape d'écriture | vécu | règle écrite | non | avancé | non | README 14 |
| CV-01 | modele/registre/0000-convention.md:11 | Un point par fichier, numéro le plus grand plus un ; aucun index tenu à la main. | guide D : registre unique, point de conflit garanti | vécu | règle écrite | oui : ./verifier refuse un numéro en double | débutant | non | — |
| CV-02 | modele/registre/0000-convention.md:17 | En parallèle, la session maître réserve les numéros. | 0009 A4 : trois sessions sur le même numéro | vécu | règle écrite | oui : ./verifier refuse un numéro en double | parallèle | non | CV-01 |
| CV-03 | modele/registre/0000-convention.md:36 | Six champs ; statut toujours écrit, jamais déduit. | aucun (CHANGELOG 4.1) | — | script partiel (./verifier lit l'en-tête) | oui : contrôle des six champs | avancé | non | — |
| CV-04 | modele/registre/0000-convention.md:38 | cout_reel relevé dans les compteurs de l'outil, jamais déclaré par l'agent ; chantier clos sans cout_reel refusé. | 0011 : chantier clos sans coût | vécu | script (./verifier refuse le chantier clos sans cout_reel) | déjà | avancé | non | CH |
| CV-05 | modele/registre/0000-convention.md:44 | Un chantier mené en session principale n'a aucun coût mesurable : il passe par un sous-agent. | aucun (constat des fiches de ce dépôt sans coût réel) | vécu | règle écrite | non | avancé | non | CH |
| CV-06 | modele/registre/0000-convention.md:52 | La section « Tranché » se consulte avant toute question ; une question tranchée n'est plus présentée comme ouverte. | annexe, règle 9 | vécu | règle écrite | non | débutant | non | G-07, M-02 |
| CV-07 | modele/registre/0000-convention.md:67 | L'estimation se multiplie par l'écart médian des cinq derniers chantiers clos ; un lot s'estime point par point. | 0010 : ×3,1 et ×2,6 sans contrat, ×0,79 à ×1,07 avec | vécu | règle écrite | oui : script qui calcule l'écart médian | avancé | non | CH (étapes 1 et 10) |
| CV-08 | modele/registre/0000-convention.md:73 | Recalibrage tous les 30 points clos, cinq chiffres, arrêt possible. | annexe, « Arrêts tous les 30 points » : rouge vers le point 150, ressenti vers 230 | vécu | règle écrite | oui : script qui compte les points clos et sort les cinq chiffres | avancé | non | — |
| CV-09 | modele/registre/0000-convention.md:82 | Budget de l'outil qui sert à faire l'outil : plafond 15 %. | aucun | — | règle écrite | oui partiel : somme des coûts par étape | avancé | non | — |
| P-01 | modele/PASSATION.md:5 | Quand une session maître coordonne, elle seule écrit PASSATION.md. | 0013 : PASSATION.md à 57 496 octets | vécu | règle écrite (taille : script) | oui partiel : ./verifier borne déjà la taille | parallèle | non | PA |
| P-02 | modele/PASSATION.md:5 | Une section par session, remplacée par sa session, retirée à la fusion de sa branche. | 0013 | vécu | règle écrite | oui : ./verifier refuse un titre en double (déjà) et la taille (déjà) | parallèle | non | PA, CH (étape 10) |

### README, le socle des quatorze règles (texte humain)

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| R-01 | README.md:26 Socle 1 | Se faire interviewer, puis faire écrire la spec ; une session neuve pour coder. | aucun chiffré | — | règle écrite (texte humain) | non | débutant | non | OP |
| R-02 | README.md:30 Socle 2 | Écrire le contrat ; plus de cent lignes, découper. | aucun chiffré | — | règle écrite (texte humain) | déjà (C-01) | débutant | non | C-01 |
| R-03 | README.md:33 Socle 3 | Décider outil personnel ou à reprendre, et le langage en conséquence. | aucun chiffré | — | règle écrite (texte humain) | non | débutant | non | S (sujet langage) |
| R-04 | README.md:39 Socle 4 | Git au premier fichier, commit après chaque étape qui marche. | annexe, règle 4 | vécu | règle écrite (texte humain) | non | débutant | non | G-13 |
| R-05 | README.md:42 Socle 5 | Le premier jour, un circuit complet qui tourne. | aucun chiffré | — | règle écrite (texte humain) | non | débutant | non | candidat 0031 point 1 |
| R-06 | README.md:47 Socle 6 | Lire la donnée avant de la supposer. | annexe, règle 6 | vécu | règle écrite (texte humain) | non | débutant | non | G-08 |
| R-07 | README.md:51 Socle 7 | Valeurs hors du code dès le premier cas, logique simple jusqu'au deuxième. | aucun chiffré | — | règle écrite (texte humain) | non | débutant | non | M-15, M-16 |
| R-08 | README.md:57 Socle 8 | Un prompt, une tâche ; une session finit sur un commit et une passation. | annexe, règle 8 | vécu | règle écrite (texte humain) | non | débutant | non | G-05, G-26 |
| R-09 | README.md:60 Socle 9 | Ce qui est décidé vit dans un fichier, consulté avant toute question. | annexe, règle 9 | vécu | règle écrite (texte humain) | non | débutant | non | G-07 |
| R-10 | README.md:63 Socle 10 | Ni secret, ni données produites, ni fichiers générés jetables dans le dépôt. | annexe, règle 10 : 96,1 % du dépôt | vécu | script (./verifier) | déjà | débutant | non | G-21 |
| R-11 | README.md:68 Socle 11 | Une seule commande de vérification, la même pour tous. | aucun chiffré | — | script (./verifier) | déjà | débutant | non | G-10 |
| R-12 | README.md:71 Socle 12 | Le relecteur n'est pas l'auteur ; qui code n'écrit pas les tests. | annexe : suite d'authentification verte avec login cassé, sept projets | externe, sans lien | règle écrite (texte humain) | non | débutant | non | CH (rôles séparés) |
| R-13 | README.md:74 Socle 13 | Exiger la preuve ; un chiffre se calcule. | annexe, règle 13 | vécu | règle écrite (texte humain) | non | débutant | non | G-11 |
| R-14 | README.md:77 Socle 14 | Retour arrière construit avant toute écriture. | annexe, règle 14 | vécu | règle écrite (texte humain) | non | débutant | non | C-03 |

### Skill audit-qualite

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| AQ-01 | global/skills/audit-qualite/SKILL.md:12 « Règles » | Lecture seule stricte du dépôt : rien modifié, déplacé, supprimé ni committé ; ni add, commit, stash, checkout, reset. | aucun | — | règle écrite | oui : comparer HEAD et git status --porcelain avant/après | débutant | non | CH-47, PA-30, VP-01 |
| AQ-02 | global/skills/audit-qualite/SKILL.md:12 « Règles » | Relever git status --porcelain au début et à la fin ; un écart se montre et se prouve étranger à l'audit. | aucun | — | règle écrite | oui : diff des deux relevés écrit dans le rapport | parallèle | non | AQ-17, VP-11 |
| AQ-03 | global/skills/audit-qualite/SKILL.md:13 « Règles » | Figer le SHA au départ : toutes les mesures portent sur lui même si HEAD avance ; le non-committé est hors périmètre. | aucun | — | règle écrite | oui : vérifier que chaque commande du rapport cite le SHA figé | parallèle | non | — |
| AQ-04 | global/skills/audit-qualite/SKILL.md:14 « Règles » | Les mesures hors historique portent sur une copie git archive du SHA, jamais sur l'arbre de travail. | aucun | — | règle écrite | oui : script d'audit qui travaille dans la copie extraite | avancé | non | — |
| AQ-05 | global/skills/audit-qualite/SKILL.md:15 « Règles » | Le dossier des rapports vient de la section Environnement du CLAUDE.md global ; absent, le demander. | aucun | — | règle écrite | oui : lecture de la ligne Environnement, arrêt si absente | débutant | non | global/CLAUDE.md:57 ; AQ-07 |
| AQ-06 | global/skills/audit-qualite/SKILL.md:15 « Règles » | Rapport, scripts et sorties brutes jamais dans le dossier temporaire ni dans le dépôt. | aucun | — | règle écrite | oui : contrôle du chemin $D | débutant | non | — |
| AQ-07 | global/skills/audit-qualite/SKILL.md:16 « Règles » | Copie extraite et outils toujours dans le dossier des outils durables, jamais sous Documents ; dossier non déclaré : le demander. | aucun | — | règle écrite | oui : contrôle du chemin | avancé | non | global/CLAUDE.md:16 et :57 ; AQ-05 |
| AQ-08 | global/skills/audit-qualite/SKILL.md:16 « Règles » | La copie extraite est supprimée à la fin de l'audit. | aucun | — | règle écrite | oui : test d'absence en fin de script | avancé | non | — |
| AQ-09 | global/skills/audit-qualite/SKILL.md:16 « Règles » | Rien n'est installé qui demande des droits d'administrateur. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:12 (partiel) ; OP-07, CX-05 |
| AQ-10 | global/skills/audit-qualite/SKILL.md:16 « Règles » | Appeler les outils Python par python -m (lanceurs possiblement bloqués). | aucun | — | règle écrite | oui : grep des commandes du script d'audit | avancé | non | — |
| AQ-11 | global/skills/audit-qualite/SKILL.md:16 « Règles » | Un outil qui ne s'installe pas se dit, et l'audit continue. | aucun | — | règle écrite | non | débutant | non | — |
| AQ-12 | global/skills/audit-qualite/SKILL.md:17 « Règles » | Chaque chiffre sort d'une commande écrite à côté de lui ; jamais estimé ni de mémoire. | aucun | — | règle écrite | oui : contrôle que chaque ligne de synthèse porte une commande | débutant | non | global/CLAUDE.md:35 ; modele/CLAUDE.md:34 ; CLAUDE.md:48 ; CH-24, PA-14, CX-04, VP-21 |
| AQ-13 | global/skills/audit-qualite/SKILL.md:18 « Règles » | Toute correction en cours de route s'écrit dans le rapport avec l'ancienne et la nouvelle valeur. | aucun | — | règle écrite | non | débutant | non | — |
| AQ-14 | global/skills/audit-qualite/SKILL.md:23 « Étape 0 » | Attendre la validation de la règle de classement par l'utilisateur avant de mesurer. | aucun | — | règle écrite | non | débutant | non | — |
| AQ-15 | global/skills/audit-qualite/SKILL.md:28 « Les dix mesures » | Historique de moins de 90 jours : la survie du code est marquée « non interprétable », pas commentée. | aucun | — | règle écrite | oui : calcul de l'âge du premier commit dans le script | avancé | non | — |
| AQ-16 | global/skills/audit-qualite/SKILL.md:31 « Les dix mesures » | jscpd lancé avec --max-lines et --max-size levés ; les fichiers non lus sont listés dans les limites. | aucun | — | règle écrite | oui : options figées dans le script d'audit | avancé | non | — |
| AQ-17 | global/skills/audit-qualite/SKILL.md:46 « Avant de rendre » | Comparer le git status final à l'initial et écrire le résultat dans le rapport. | aucun | — | règle écrite | oui : diff automatique | parallèle | non | AQ-02 (interne) |
| AQ-18 | global/skills/audit-qualite/SKILL.md:34 « Les dix mesures » | Seuls les générés jetables comptent comme « pourraient ne pas être versionnés » ; chaque groupe livré cite la ligne de convention qui le déclare. | aucun | — | règle écrite | non | avancé | non | — |

### Skill cadrage-design

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| CD-01 | global/skills/cadrage-design/SKILL.md:9 (en-tête) | Les règles du projet priment sur la skill. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:3 ; CH-01, OP-01, CE-01, RE-01 |
| CD-02 | global/skills/cadrage-design/SKILL.md:13 « 0. Avant de commencer » | Sans SUJETS.md ni SPEC.md, proposer d'abord ouverture-projet ; refusée, demander le besoin puis le type. | registre/0005 (corrections tirées de deux essais, d7a0847) | vécu | règle écrite | oui : test de présence des deux fichiers | débutant | non | global/CLAUDE.md:31 (déclencheur voisin) |
| CD-03 | global/skills/cadrage-design/SKILL.md:14 « 0. Avant de commencer » | Nom du projet pris dans SUJETS.md, CLAUDE.md ou README, sinon demandé. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | OP-05 ; global/CLAUDE.md:28 |
| CD-04 | global/skills/cadrage-design/SKILL.md:15 « 0. Avant de commencer » | Type de projet absent de SUJETS.md : le demander, ne pas le supposer. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:28 |
| CD-05 | global/skills/cadrage-design/SKILL.md:19 « 0. Avant de commencer » (tableau) | Outil personnel : la skill n'est pas proposée, seulement faite sur demande. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | OP table :22 |
| CD-06 | global/skills/cadrage-design/SKILL.md:23 « 0. Avant de commencer » | Une étape hors dosage s'écrit « sans objet » dans la charte dès sa création. | aucun (origine : registre/0005, demande) | — | règle écrite | oui : contrôle des sections vides de CHARTE_DESIGN.md | débutant | non | CD-38 (charte.md:3) |
| CD-07 | global/skills/cadrage-design/SKILL.md:23 « 0. Avant de commencer » | La section 8 « Mesures » se remplit au premier écran codé quel que soit le dosage. | registre/0005 (essais, d7a0847) | vécu | règle écrite | oui : verifier refuse un écran codé avec section 8 vide | débutant | non | CD-35 (charte.md:60), CD-28 |
| CD-08 | global/skills/cadrage-design/SKILL.md:23 « 0. Avant de commencer » | Tout choix fondé sur une supposition sur l'utilisateur va dans la liste des hypothèses, quel que soit le dosage. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | CD-37 (charte.md:82) |
| CD-09 | global/skills/cadrage-design/SKILL.md:26 « Règles de forme » | Un questionnaire à la fois, à choix, avec une option recommandée et sa raison. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | OP-02, CE-03 |
| CD-10 | global/skills/cadrage-design/SKILL.md:26 « Règles de forme » | Attendre la réponse avant de continuer. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | — |
| CD-11 | global/skills/cadrage-design/SKILL.md:27 « Règles de forme » | À la fin de chaque étape, écrire la charte puis committer si le dossier est un dépôt git. | registre/0005 (essais : commit seulement dans un dépôt git) | vécu | règle écrite | non | débutant | non | global/CLAUDE.md:39 |
| CD-12 | global/skills/cadrage-design/SKILL.md:28 « Règles de forme » | Chaque choix est classé convention, tranché par la charte ou goût ; seul le deuxième se justifie, en citant sa source. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | modele/CLAUDE.md:14 ; CD-33 (charte.md:5) |
| CD-13 | global/skills/cadrage-design/SKILL.md:28 « Règles de forme » | L'effort délibéré va aux moments de l'étape 4 ; ailleurs, suivre la convention. | aucun (origine : registre/0005, demande) | — | règle écrite | non | avancé | non | — |
| CD-14 | global/skills/cadrage-design/SKILL.md:29 « Règles de forme » | Conséquences dites en termes concrets (objets, montants, durées, écrans), sans jugement. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | — |
| CD-15 | global/skills/cadrage-design/SKILL.md:30 « Règles de forme » | Une intuition de l'utilisateur se confronte à des faits, jamais à un goût. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | — |
| CD-16 | global/skills/cadrage-design/SKILL.md:34 « Les étapes », 2 | Deux ou trois personas au plus. | aucun (origine : registre/0005, demande) | — | règle écrite | oui : compter les lignes du tableau Personas | débutant | non | CD-05 (un seul pour un outil, :20) |
| CD-17 | global/skills/cadrage-design/SKILL.md:36 « Les étapes », 4 | Au moins quatre moments : première ouverture, premier échec, retour après absence, fin. | aucun (origine : registre/0005, demande) | — | règle écrite | oui : contrôle des lignes M1 à M4 | débutant | non | — |
| CD-18 | global/skills/cadrage-design/SKILL.md:38 « Les étapes », 6 | Principes classés par priorité ; en conflit, le rang tranche. | aucun (origine : registre/0005, demande) | — | règle écrite | non | avancé | non | CD-34 (charte.md:46) |
| CD-19 | global/skills/cadrage-design/SKILL.md:38 « Les étapes », 6 | Six à huit principes pour une app avec identité visuelle, trois pour un outil utilisé par d'autres. | aucun (origine : registre/0005, demande) | — | règle écrite | oui : compter les lignes P du tableau | débutant | non | — |
| CD-20 | global/skills/cadrage-design/SKILL.md:39 « Les étapes », 7 | Références : vraies captures seulement, jamais une imitation ; dire quand l'écran est posé dans un cadre marketing. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | — |
| CD-21 | global/skills/cadrage-design/SKILL.md:40 « Les étapes », 8 | Couleurs en OKLCH déclarées dans un fichier de jetons. | aucun (origine : registre/0005, demande) | — | règle écrite | oui : contrôle du format du fichier de jetons | avancé | non | RE-16 |
| CD-22 | global/skills/cadrage-design/SKILL.md:40 « Les étapes », 8 | Contraste WCAG 4,5:1 et APCA Lc 75 (texte) / 60 (titres), tenus aussi en simulation des daltonismes. | registre/0005 (essais : seuils en simulation, d7a0847) | vécu | règle écrite | oui : test de contraste du projet sur les jetons | avancé | non | modele/CLAUDE.md:14 |
| CD-23 | global/skills/cadrage-design/SKILL.md:40 « Les étapes », 8 | Cibles tactiles de 48 px au moins. | aucun (origine : registre/0005, demande) | — | règle écrite | oui : axe-core target-size au seuil 48 | débutant | non | CONFLIT CE-52 (F11 : 24 px minimum interdit, 48 seulement recommandé, regles.md:42) |
| CD-24 | global/skills/cadrage-design/SKILL.md:40 « Les étapes », 8 | Formes courbes pour ce qui doit attirer, anguleuses pour ce qui doit alerter. | aucun (origine : registre/0005, demande) | — | règle écrite | non | avancé | non | — |
| CD-25 | global/skills/cadrage-design/SKILL.md:41 « Les étapes », 9 | Maquettes au format de l'appareil visé, avec vraies polices et vrais pictogrammes ; options côte à côte. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | — |
| CD-26 | global/skills/cadrage-design/SKILL.md:42 « Les étapes », 10 | La grille ne consigne que les choix tranchés par la charte. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | CD-36 (charte.md:74) |
| CD-27 | global/skills/cadrage-design/SKILL.md:45 « Mesures » | Contrastes, cibles et couleurs hors jetons se vérifient par un script du projet, jamais par un calcul recopié dans la réponse. | aucun (origine : registre/0005, demande) | — | règle écrite | oui : test du projet lancé par la vérification | débutant | non | modele/CLAUDE.md:14 ; RE-16 |
| CD-28 | global/skills/cadrage-design/SKILL.md:45 « Mesures » | Au premier écran codé sans script : l'écrire comme test lancé par la vérification du projet et coller sa sortie. | registre/0005 (essais : commande nommée) | vécu | règle écrite | non | débutant | non | global/CLAUDE.md:34 ; modele/CLAUDE.md:33 |
| CD-29 | global/skills/cadrage-design/SKILL.md:45 « Mesures » | Au premier écran codé, proposer la skill construire-ecran. | aucun (origine : registre/0022 (721c3bd), demande) | — | règle écrite | non | débutant | non | — |
| CD-30 | global/skills/cadrage-design/SKILL.md:48 « Fin » | L'accessibilité reste ouverte après l'étape 8 (qui n'en couvre qu'une partie). | registre/0005 (essais, d7a0847) | vécu | règle écrite | oui : verifier refuse « accessibilité : tranché » sans fiche dédiée | avancé | non | — |
| CD-31 | global/skills/cadrage-design/SKILL.md:49 « Fin » | Ajouter au CLAUDE.md du projet la ligne « Avant tout écran, lis CHARTE_DESIGN.md » si elle manque. | aucun (origine : registre/0005, demande) | — | règle écrite | oui : grep de la ligne dans CLAUDE.md | débutant | non | OP-27 (ouverture-projet:70) ; CD-32 |
| CD-32 | global/skills/cadrage-design/charte.md:5 (en-tête) | Lire la charte avant tout écran. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | CD-31, OP-27 |
| CD-33 | global/skills/cadrage-design/charte.md:5 (en-tête) | Un choix tranché par la charte cite sa source ; convention ou goût ne se justifient pas. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | CD-12 ; modele/CLAUDE.md:14 |
| CD-34 | global/skills/cadrage-design/charte.md:46 « 6. Principes » | En conflit, le principe de rang le plus haut l'emporte. | aucun (origine : registre/0005, demande) | — | règle écrite | non | avancé | non | CD-18 |
| CD-35 | global/skills/cadrage-design/charte.md:60 « 8. Mesures » | Section remplie au premier écran codé quel que soit le dosage ; avant, « rien à mesurer ». | registre/0005 (essais) | vécu | règle écrite | non | débutant | non | CD-07 |
| CD-36 | global/skills/cadrage-design/charte.md:74 « 10. Grille » | Seulement les choix tranchés par la charte dans la grille. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | CD-26 |
| CD-37 | global/skills/cadrage-design/charte.md:82 « Hypothèses » | La liste des hypothèses se remplit quel que soit le dosage. | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | CD-08 |
| CD-38 | global/skills/cadrage-design/charte.md:3 (en-tête) | Une étape hors dosage porte « sans objet ». | aucun (origine : registre/0005, demande) | — | règle écrite | non | débutant | non | CD-06 |

### Skill chantier

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| CH-01 | global/skills/chantier/SKILL.md:11 (en-tête) | Les règles du projet priment sur la skill. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:3 ; CD-01 |
| CH-02 | global/skills/chantier/SKILL.md:18 (en-tête) | Ce qui manque (registre, vérification, délégation…) se demande ; rien ne s'invente. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:28 ; PA-01, VP-04 |
| CH-03 | global/skills/chantier/SKILL.md:18 (en-tête) | Un format se recopie d'une fiche close récente, jamais de mémoire. | aucun | — | règle écrite | non | débutant | non | — |
| CH-04 | global/skills/chantier/SKILL.md:21 « Déroulé », 0 | Contrat, plan d'écran et identité visuelle validés par l'utilisateur ; pas de code avant. | registre/0010, 0011 ; constat : deux chantiers sans contrat d'avance à ×3,1 et ×2,6 (CHANGELOG) | vécu | règle écrite | oui : verifier refuse un commit de code sans CONTRAT.md daté | débutant | non | modele/CLAUDE.md:9 |
| CH-05 | global/skills/chantier/SKILL.md:22 « Déroulé », 1 | Fiche introuvable ou déjà close : s'arrêter et le dire. | aucun | — | règle écrite | oui : lecture du statut de la fiche | débutant | non | — |
| CH-06 | global/skills/chantier/SKILL.md:22 « Déroulé », 1 | Estimation = brute × écart médian des cinq derniers chantiers clos ; moins de cinq, le dire. | registre/0010 ; constat ×3,1 et ×2,6 | vécu | règle écrite | oui : calcul de la médiane depuis le registre | avancé | non | — |
| CH-07 | global/skills/chantier/SKILL.md:22 « Déroulé », 1 | Un cout_estime déjà posé se garde ; l'estimation corrigée s'écrit sous le tableau. | registre/0010 | vécu | règle écrite | oui : diff du champ cout_estime | avancé | non | — |
| CH-08 | global/skills/chantier/SKILL.md:23 « Déroulé », 1 bis | Tout le travail dans un worktree à part, branche chantier/<id>, chemin donné à chaque sous-agent. | aucun | — | règle écrite | oui : hook qui refuse l'écriture hors du worktree | parallèle | non | global/CLAUDE.md:38 ; modele/CLAUDE.md:38 ; CLAUDE.md:16 |
| CH-09 | global/skills/chantier/SKILL.md:23 « Déroulé », 1 bis | Fichiers ignorés nécessaires au worktree : demander, ne rien copier d'office. | registre/0012, 0019 (0ac22b7) | vécu | règle écrite | non | parallèle | non | global/CLAUDE.md:51 (secrets) |
| CH-10 | global/skills/chantier/SKILL.md:23 « Déroulé », 1 bis | Avant de coder, jouer la vérification dans le worktree et noter l'état de référence par test. | aucun | — | règle écrite | oui : sortie de référence enregistrée dans la fiche | avancé | non | VP (contrôle 6, verification-prealable:23) |
| CH-11 | global/skills/chantier/SKILL.md:24 « Déroulé », 2 | Une question tranchée n'est jamais présentée comme ouverte. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:27 ; modele/CLAUDE.md:7 |
| CH-12 | global/skills/chantier/SKILL.md:24 « Déroulé », 2 | Une règle marquée obsolète, remplacée ou écartée n'est jamais appliquée. | aucun | — | règle écrite | non | avancé | non | — |
| CH-13 | global/skills/chantier/SKILL.md:25 « Déroulé », 3 | Les seules questions ouvertes, en un seul questionnaire. | aucun | — | règle écrite | non | débutant | non | PA-17 |
| CH-14 | global/skills/chantier/SKILL.md:26 « Déroulé », 4 | Spec avec critères d'acceptation validée par l'utilisateur avant les tests. | aucun | — | règle écrite | non | débutant | non | CE-07 |
| CH-15 | global/skills/chantier/SKILL.md:27 « Déroulé », 5 | Chaque test échoue par le comportement absent, jamais par un import, un nom ou un fichier manquant ; sinon renvoyer. | aucun | — | règle écrite | oui : classer les erreurs de collecte (ImportError, NameError) dans la sortie | avancé | non | — |
| CH-16 | global/skills/chantier/SKILL.md:27 « Déroulé », 5 | Un test existant révisé l'est par l'agent des tests, qui le dit test par test. | registre/0012, 0019 | vécu | règle écrite | non | avancé | non | — |
| CH-17 | global/skills/chantier/SKILL.md:27 « Déroulé », 5 | Un nouveau test se rattache aux seuls modules du chantier. | registre/0012, 0019 | vécu | règle écrite | oui : diff du fichier de correspondance tests-modules | avancé | non | — |
| CH-18 | global/skills/chantier/SKILL.md:28 « Déroulé », 6 | Le codeur ne touche pas aux tests ; s'il le doit, il dit lequel et pourquoi, rapporté à l'utilisateur. | aucun | — | règle écrite | oui : git diff --name-only tests/ entre le commit des tests et celui du code | avancé | non | — |
| CH-19 | global/skills/chantier/SKILL.md:29 « Déroulé », 7 | La revue est faite par un sous-agent neuf qui n'a vu ni tests ni code s'écrire. | aucun | — | règle écrite | non | avancé | non | RE-20 |
| CH-20 | global/skills/chantier/SKILL.md:29 « Déroulé », 7 | Le relecteur casse le code de deux ou trois façons ; une cassure qu'aucun test ne voit est un problème. | aucun | — | règle écrite | oui : test de mutation | avancé | non | — |
| CH-21 | global/skills/chantier/SKILL.md:29 « Déroulé », 7 | Trois tours de revue au plus, puis s'arrêter et exposer ce qui reste. | aucun | — | règle écrite | non | avancé | non | — |
| CH-22 | global/skills/chantier/SKILL.md:32 « Déroulé », 7 (grille) | Un test de mise en page mesure les boîtes fixées par la CSS, jamais la hauteur des lettres. | registre/0012, 0019 (« vert sur le poste seul ») | vécu | règle écrite | non | avancé | non | — |
| CH-23 | global/skills/chantier/SKILL.md:33 « Déroulé », 8 | La vérification se compare à l'état de référence de l'étape 1 bis pour savoir quels rouges sont les siens. | aucun | — | règle écrite | oui : diff des listes d'échecs | avancé | non | CH-32 |
| CH-24 | global/skills/chantier/SKILL.md:33 « Déroulé », 8 | Tout chiffre donné sort d'une commande ou du harnais, et la commande l'accompagne. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:35 ; modele/CLAUDE.md:34 ; AQ-12 |
| CH-25 | global/skills/chantier/SKILL.md:33 « Déroulé », 8 | Chantier qui touche un écran : le voir avec les serveurs déclarés ; aucun, l'écrire dans la fiche et le dire. | registre/0012, 0019 | vécu | règle écrite | non | débutant | non | — |
| CH-26 | global/skills/chantier/SKILL.md:34 « Déroulé », 9 | Committer les seuls fichiers du chantier, git add nommé, jamais -A ; contrôler git diff --cached --stat avant. | aucun | — | règle écrite | oui : hook PreToolUse refusant git add -A / . | parallèle | non | global/CLAUDE.md:39 ; PA-30, OP-24 |
| CH-27 | global/skills/chantier/SKILL.md:34 « Déroulé », 9 | Jamais de tube sur la sortie d'un commit, d'une fusion ou d'un envoi : lire le refus d'un crochet en entier. | registre/0012, 0019 ; envoi ajouté par 0027 (596fce4) | vécu | règle écrite | oui : hook PreToolUse refusant « git commit\|merge\|push … \| » | avancé | non | VP-10 |
| CH-28 | global/skills/chantier/SKILL.md:34 « Déroulé », 9 | Envoi ou vérification complète en arrière-plan, sortie dans un fichier ; délai d'outil dépassé vérifié avant toute relance. | registre/0027 : au projet A, envoi de main de 473,5 s coupé, relancé en double (CHANGELOG) | vécu | règle écrite | oui : hook sur délai dépassé | parallèle | non | global/CLAUDE.md:46 ; modele/CLAUDE.md:49 ; PA-20 |
| CH-29 | global/skills/chantier/SKILL.md:34 « Déroulé », 9 | Après toute fusion, MERGE_HEAD doit être vide ; sinon finir la fusion ou le dire. | registre/0012, 0019 | vécu | règle écrite | oui : git rev-parse -q --verify MERGE_HEAD en hook | avancé | non | — |
| CH-30 | global/skills/chantier/SKILL.md:34 « Déroulé », 9 | Pas de branche de vague : la branche du chantier va dans la principale par la voie normale. | constat : branche de vague, l'auteur interrogé à chaque fusion (CHANGELOG) | vécu | règle écrite | non | parallèle | non | modele/CLAUDE.md:45 ; CLAUDE.md:22 |
| CH-31 | global/skills/chantier/SKILL.md:35 « Déroulé », 9 | Session à part : ne jamais fusionner dans la branche principale. | piste Ak, fiche 0047 du projet A (CHANGELOG) | vécu | règle écrite | oui : pre-merge-commit refusant hors session maître | parallèle | non | CH-42 (interne) |
| CH-32 | global/skills/chantier/SKILL.md:36 « Déroulé », 9 | Un rouge absent de l'état de référence : ne pas fusionner, retour à l'étape 6. | aucun | — | règle écrite | oui : diff des échecs avant fusion | avancé | non | CH-23 |
| CH-33 | global/skills/chantier/SKILL.md:36 « Déroulé », 9 | Fusionner par git merge --no-ff pour que les hooks jouent. | aucun | — | règle écrite | oui : config merge.ff=false | avancé | non | modele/CLAUDE.md:43 ; CLAUDE.md:20 |
| CH-34 | global/skills/chantier/SKILL.md:36 « Déroulé », 9 | Après fusion : git worktree remove et git branch -d. | aucun | — | règle écrite | non | parallèle | non | CLAUDE.md:27 |
| CH-35 | global/skills/chantier/SKILL.md:36 « Déroulé », 9 | Authentification du push en échec : donner la commande exacte, sans réessayer. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:43 (envoi sur demande) |
| CH-36 | global/skills/chantier/SKILL.md:37 « Déroulé », 10 | Coût réel relevé au harnais ; coût par rôle et écart médian recalculé à la clôture. | registre/0010 | vécu | règle écrite | oui : somme des coûts depuis le journal du harnais | avancé | non | CH-50 |
| CH-37 | global/skills/chantier/SKILL.md:37 « Déroulé », 10 | La section du chantier dans PASSATION.md se retire à sa fusion. | registre/0013 ; constat : passation de 57 496 octets (CHANGELOG) | vécu | règle écrite | oui : verifier avertit au-delà de 15 000 octets (modèle) | parallèle | non | PA-18 |
| CH-38 | global/skills/chantier/SKILL.md:37 « Déroulé », 10 | Session à part : rien dans PASSATION.md, le reste va dans la fiche, « prêt » tient lieu de passation. | piste Ak, fiche 0047 du projet A | vécu | règle écrite | non | parallèle | non | CH-42, PA-04, PA-11 |
| CH-39 | global/skills/chantier/SKILL.md:41 « Session à part » | En local, seulement la vérification rapide et les tests du chantier, jamais la suite complète. | piste Ak, fiche 0047 du projet A | vécu | règle écrite | non | parallèle | non | CONFLIT partiel global/CLAUDE.md:34 et modele/CLAUDE.md:33 (vérification complète avant « fini ») |
| CH-40 | global/skills/chantier/SKILL.md:42 « Session à part » | Intégrer la branche principale avant de dire « prêt ». | piste Ak, fiche 0047 du projet A | vécu | règle écrite | non | parallèle | non | modele/CLAUDE.md:45 ; CLAUDE.md:22 |
| CH-41 | global/skills/chantier/SKILL.md:44 « Session à part » | Session maître : fusionner une branche seulement si sa dernière CI est verte ; ne pas attendre une CI en cours. | piste Ak, fiche 0047 du projet A | vécu | règle écrite | oui : pre-merge-commit lisant la CI de la branche | parallèle | non | CLAUDE.md:26 ; modele/CLAUDE.md:45 |
| CH-42 | global/skills/chantier/SKILL.md:43 « Session à part » | Ne jamais fusionner dans la principale ; ne rien écrire dans PASSATION.md (seule la session maître l'écrit). | piste Ak, fiche 0047 du projet A | vécu | règle écrite | non | parallèle | non | CH-31, CH-38 (internes) ; PA-11 |
| CH-43 | global/skills/chantier/SKILL.md:50 « Modèles » | L'exécutant remonte au modèle de plan après deux échecs, un écart au plan ou une question non tranchée. | aucun | — | règle écrite | non | avancé | non | — |
| CH-44 | global/skills/chantier/SKILL.md:55 « Garde-fous » | Avant chaque sous-agent, committer un point d'étape sur la branche du chantier. | aucun | — | règle écrite | oui : git status vide avant lancement | parallèle | non | global/CLAUDE.md:39 |
| CH-45 | global/skills/chantier/SKILL.md:55 « Garde-fous » | Nommer dans le prompt du sous-agent les fichiers qu'il ne touche pas. | aucun | — | règle écrite | non | parallèle | non | — |
| CH-46 | global/skills/chantier/SKILL.md:55 « Garde-fous » | Interdire git stash, checkout, reset dans le prompt du sous-agent. | aucun | — | règle écrite | oui : hook PreToolUse refusant ces commandes | parallèle | non | PA-30 ; AQ-01 |
| CH-47 | global/skills/chantier/SKILL.md:55 « Garde-fous » | Ne jamais utiliser --no-verify. | aucun | — | règle écrite | oui : hook PreToolUse | débutant | non | global/CLAUDE.md:41 ; modele/CLAUDE.md:41 ; OP-25 |
| CH-48 | global/skills/chantier/SKILL.md:55 « Garde-fous » | Le prompt dit : une suite lourde à la fois sur le poste, jamais en parallèle sans accord de l'utilisateur. | registre/0027, second incident du projet A : six suites en parallèle ont saturé le poste (497fe62, CHANGELOG) | vécu | règle écrite | oui : verrou de poste autour de la vérification | parallèle | non | global/CLAUDE.md:48 ; modele/CLAUDE.md:51 |
| CH-49 | global/skills/chantier/SKILL.md:56 « Garde-fous » | Au-delà de 80 % de contexte : point d'étape, passation nommant l'étape de reprise, arrêt. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:60 ; modele/CLAUDE.md:54 ; CLAUDE.md:51 |
| CH-50 | global/skills/chantier/SKILL.md:58 « Garde-fous » | Le coût d'un sous-agent se relève au harnais dès qu'il rend, jamais en le lui demandant. | aucun | — | règle écrite | non | avancé | non | CH-36 |
| CH-51 | global/skills/chantier/SKILL.md:57 « Garde-fous » | Chaque prompt nomme la plus petite base de mesure qui suffise à la décision. | aucun | — | règle écrite | non | avancé | non | — |
| CH-52 | global/skills/chantier/SKILL.md:59 « Garde-fous » | Un pas sauté se dit ; rien n'est déclaré vert sans avoir été joué. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:34 |
| CH-53 | global/skills/chantier/SKILL.md:60 « Garde-fous » | La section Environnement du CLAUDE.md global fait foi ; ne pas la recopier dans la skill. | aucun | — | règle écrite | non | avancé | non | global/CLAUDE.md:57 |

### Skill chercher-l-existant

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| CX-01 | global/skills/chercher-l-existant/SKILL.md:6 « 1. Le besoin » | Composant propre au métier : le dire et s'arrêter. | aucun | — | règle écrite | non | débutant | non | — |
| CX-02 | global/skills/chercher-l-existant/SKILL.md:7 « 2. Chercher » | Chercher dans l'ordre : outils de l'organisation, bibliothèque standard, open source, gabarits officiels. | aucun | — | règle écrite | non | débutant | non | modele/CLAUDE.md:24 (chercher une bibliothèque avant un utilitaire) |
| CX-03 | global/skills/chercher-l-existant/SKILL.md:8 « 3. Vérifier » | Vérifier chaque candidat : nom exact et éditeur sans confusion avec un nom proche, activité, adoption, failles connues, licence, dépendances. | aucun | — | règle écrite | oui : requêtes registre npm/PyPI et OSV | avancé | non | — |
| CX-04 | global/skills/chercher-l-existant/SKILL.md:8 « 3. Vérifier » | Chaque chiffre avec sa source ; un critère introuvable s'écrit « non trouvé », jamais estimé. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:35 ; AQ-12, VP-04 |
| CX-05 | global/skills/chercher-l-existant/SKILL.md:10 « 5. Ne rien installer » | Ne rien installer pendant la recherche. | aucun | — | règle écrite | oui : hook refusant npm/pip install sous la skill | débutant | non | OP-07 ; AQ-09 |
| CX-06 | global/skills/chercher-l-existant/SKILL.md:10 « 5. Ne rien installer » | L'installation se fait dans un chantier, après validation de l'utilisateur, version figée. | aucun | — | règle écrite | oui : verifier refuse une dépendance sans verrou | débutant | non | — |

### Skill construire-ecran

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| CE-01 | global/skills/construire-ecran/SKILL.md:8 (en-tête) | Les règles du projet et les décisions de son registre priment sur la skill. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:3 ; CD-01, RE-01 |
| CE-02 | global/skills/construire-ecran/SKILL.md:9 (en-tête) | Tout se construit et se mesure sur des données fictives. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : servir.adresse exigée par couche.mjs (fictif non vérifiable) | débutant | non | global/CLAUDE.md:52 ; RE-02 ; tension modele/CLAUDE.md:28 (tests sur données réelles anonymisées) |
| CE-03 | global/skills/construire-ecran/SKILL.md:32 « 1. Couche » | Champs manquants de ecrans.json demandés en questionnaire à choix avec option recommandée ; ne rien deviner. | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs --plancher (code 2) | débutant | non | CE-20 ; CD-09 ; global/CLAUDE.md:28 |
| CE-04 | global/skills/construire-ecran/SKILL.md:35 « 1. Couche » | Une décision du registre prime sur une règle du tronc. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-01, RE-05 |
| CE-05 | global/skills/construire-ecran/SKILL.md:50 « 2. Plan » | Déclarer action, verdict, barre, écran et états ; longueur_variable avec sa raison. | registre/0022 : essai, verdict non déclaré sur 3 écrans sur 5 | vécu | script | oui : couche.mjs exige la raison de longueur_variable | avancé | non | CE-23 |
| CE-06 | global/skills/construire-ecran/SKILL.md:53 « 2. Plan » | Écran existant : garder la mesure de départ avant de modifier. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : budget.mjs pourrait refuser --avant absent | avancé | non | RE-25 |
| CE-07 | global/skills/construire-ecran/SKILL.md:55 « 2. Plan » | Attendre la validation du plan avant de coder. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | RE-06 ; CH-14 |
| CE-08 | global/skills/construire-ecran/SKILL.md:59 « 3. Construire » | Mesurer après chaque élément ajouté ou agrandi. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : hook PostToolUse sur fichiers d'écran | avancé | non | — |
| CE-09 | global/skills/construire-ecran/SKILL.md:65 « 3. Construire » | Un dépassement se dit tout de suite à l'utilisateur, message de l'outil et recommandation. | registre/0022 (essai : action sous la ligne signalée trois jours avant sa correction) | vécu | règle écrite | non | débutant | non | — |
| CE-10 | global/skills/construire-ecran/SKILL.md:72 « 3. Construire » | Les chiffres viennent de l'outil. | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs | débutant | non | global/CLAUDE.md:35 |
| CE-11 | global/skills/construire-ecran/SKILL.md:72 « 3. Construire » | La recommandation cite sa raison ; l'utilisateur tranche ; chaque option se montre en avant / après. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | RE-24 |
| CE-12 | global/skills/construire-ecran/SKILL.md:74 « 3. Construire » | Un interdit (F1, F2) ne se propose jamais comme option : il se corrige. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : calcul.mjs le signale déjà, pourrait bloquer la sortie | débutant | non | CE-37 (regles.md:18), RE-08 |
| CE-13 | global/skills/construire-ecran/SKILL.md:75 « 3. Construire » | Un déconseillé gardé : sa raison s'écrit dans l'inventaire, section de l'écran. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : rapprocher constats et ECRANS.md | avancé | non | CE-38, RE-11 |
| CE-14 | global/skills/construire-ecran/SKILL.md:76 « 3. Construire » | Un repère se signale ; il ne bloque rien. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-39, RE-12 |
| CE-15 | global/skills/construire-ecran/SKILL.md:79 « 3. Construire » | Une règle Avis ou Hypothèse n'est jamais un interdit, sauf surcharge citée. | aucun (origine : registre/0022 (questions 5 et 6), demande) | — | script | oui : déjà calcul.mjs (surcharge sans fiche ignorée) | avancé | non | CE-25, CE-40, RE-23 |
| CE-16 | global/skills/construire-ecran/SKILL.md:83 « 4. Sans Playwright » | Navigateur intégré seulement avec l'accord de l'utilisateur sur le site local. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | — |
| CE-17 | global/skills/construire-ecran/SKILL.md:84 « 4. Sans Playwright » | Fenêtre du relevé réglée à celle du plancher. | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs (avis si la taille diffère) | avancé | non | — |
| CE-18 | global/skills/construire-ecran/SKILL.md:97 « 5. Outil / œil » | Un « déduit, à confirmer » se confirme à l'œil ou se déclare. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | RE-13 ; CE-24 |
| CE-19 | global/skills/construire-ecran/SKILL.md:101 « 6. Avant de passer la main » | Lancer la commande verification de ecrans.json et coller sa sortie, puis revue-ecran. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:34 ; RE-29 |
| CE-20 | global/skills/construire-ecran/references/couche-projet.md:3 (en-tête) | Skill et outil ne devinent aucun champ ; un champ vide se demande puis s'écrit dans le fichier. | aucun (origine : registre/0022, demande) | — | script | oui : déjà couche.mjs (manques) | débutant | non | CE-03 |
| CE-21 | global/skills/construire-ecran/references/couche-projet.md:17 (tableau) | Une surcharge sans fiche du registre (decision) est ignorée. | aucun (origine : registre/0022, demande) | — | script | oui : déjà calcul.mjs:38 et couche.mjs:40 | avancé | non | CE-15, CE-25 |
| CE-22 | global/skills/construire-ecran/references/couche-projet.md:18 (tableau) | Une règle propre au projet ne prend jamais un identifiant du tronc (F1 à F14). | aucun (origine : registre/0022, demande) | — | script | oui : déjà couche.mjs:43 | avancé | non | — |
| CE-23 | global/skills/construire-ecran/references/couche-projet.md:36 « Attributs » | La phrase-verdict et une action en carte-lien ne se déduisent jamais : elles se déclarent. | registre/0022 : déduction du verdict fausse deux fois sur deux à l'essai du 2026-12-07 | vécu | script | oui : déjà releve.js (verdict déclaré seulement) | avancé | non | CE-05 |
| CE-24 | global/skills/construire-ecran/references/couche-projet.md:35 « Attributs » | Chaque déduction s'écrit « déduit, à confirmer » dans la sortie. | aucun (origine : registre/0022, demande) | — | script | oui : déjà releve.js / budget.mjs | avancé | non | CE-18 |
| CE-25 | global/skills/construire-ecran/references/couche-projet.md:42 « Surcharger » | Durcir une règle (Avis vers interdit) exige une fiche du registre citée dans surcharges. | aucun (origine : registre/0022, demande) | — | script | oui : déjà calcul.mjs | avancé | non | CE-15, CE-40 |
| CE-26 | global/skills/construire-ecran/references/couche-projet.md:43 « Surcharger » | Assouplir une règle Étude ou Norme : avant / après avec preuve d'abord, l'utilisateur tranche, la fiche cite sa réponse. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : calcul.mjs rappelle déjà, pourrait exiger la fiche | avancé | non | CE-41 ; RE-03 |
| CE-27 | global/skills/construire-ecran/references/couche-projet.md:45 « Surcharger » | Une remarque de relecture qui contredit une décision du registre est écartée, fiche citée. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | RE-05, RE-22 |
| CE-28 | global/skills/construire-ecran/references/etats.md:21 « États » | Première utilisation et vide : dire à quoi sert l'endroit et l'étape suivante en un bouton, pas « aucune donnée » ; vide dû à un filtre : le dire et proposer de l'enlever. | aucun | — | règle écrite | non | débutant | non | RE erreurs-et-etats.md:19-20 |
| CE-29 | global/skills/construire-ecran/references/etats.md:22 « États » | Chargement : mise en page stable, jamais « aucun résultat » pendant un chargement. | aucun | — | règle écrite | oui : test e2e sur réseau ralenti | débutant | non | RE erreurs-et-etats.md:21 |
| CE-30 | global/skills/construire-ecran/references/etats.md:23 « États » | Erreur : mots simples, remède, action offerte, saisie gardée, jamais de code d'erreur brut. | aucun | — | règle écrite | oui : grep des messages pour codes bruts | débutant | non | CE-51 (F10) ; RE-34 à RE-36 |
| CE-31 | global/skills/construire-ecran/references/etats.md:25 « États » | Hors ligne : dire que la connexion manque, garder visible ce qui est chargé. | aucun | — | règle écrite | non | débutant | non | RE erreurs-et-etats.md:23 |
| CE-32 | global/skills/construire-ecran/references/etats.md:26 « États » | Texte long coupé avec accès au texte entier ; un montant ou chiffre clé ne se coupe jamais. | aucun | — | règle écrite | oui : relevé des éléments numériques avec text-overflow | débutant | non | RE erreurs-et-etats.md:25 |
| CE-33 | global/skills/construire-ecran/references/etats.md:29 « États » | Chaque état apparaît pour de vrai sur le fictif puis se mesure ; sinon il s'écrit « non mesuré ». | registre/0022 (essai : sélecteur d'état qui ne trouve rien) | vécu | règle écrite | oui : budget.mjs rend déjà « non mesuré » | avancé | non | RE-09, RE-30 |
| CE-34 | global/skills/construire-ecran/references/etats.md:36 « Contenu caché » | Tout contenu hors écran ou replié a un indice visible (16 à 32 px qui dépassent, ou un contrôle). | aucun | — | script | oui : déjà budget.mjs (F2, F3) | avancé | non | CE-43, CE-44 |
| CE-35 | global/skills/construire-ecran/references/etats.md:40 « Contenu caché » | Un dépliant nomme ce qu'il cache (« Voir plus (6) », pas « Plus »). | aucun | — | règle écrite | oui : grep des libellés de dépliants sans compte | débutant | non | — |
| CE-36 | global/skills/construire-ecran/references/telephone.md:3 (en-tête) | Un profil d'appareil s'écrit seulement le jour où un écran du projet l'utilise et peut l'essayer. | aucun (origine : registre/0022, demande) | — | script | oui : déjà couche.mjs:20 (profil non écrit = erreur) | avancé | non | modele/CLAUDE.md:22 (pas d'abstraction avant le deuxième cas) |
| CE-37 | global/skills/construire-ecran/references/regles.md:18 « Statuts » | Interdit : se corrige avant de montrer l'écran ; jamais une option d'arbitrage. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | CE-12, RE-08 |
| CE-38 | global/skills/construire-ecran/references/regles.md:19 « Statuts » | Déconseillé : gardé seulement avec sa raison écrite dans l'inventaire. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-13, RE-11 |
| CE-39 | global/skills/construire-ecran/references/regles.md:20 « Statuts » | Repère : signalé à la construction, la revue ne le compte pas comme défaut. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-14, RE-12 |
| CE-40 | global/skills/construire-ecran/references/regles.md:22 « Statuts » | Une règle Avis ou Hypothèse n'est jamais un interdit dans le tronc ; le projet la durcit par une fiche citée. | aucun (origine : registre/0022 (questions 5 et 6), demande) | — | script | oui : déjà calcul.mjs | avancé | non | CE-15, CE-25 |
| CE-41 | global/skills/construire-ecran/references/regles.md:23 « Statuts » | Assouplir une règle Étude ou Norme demande l'avant / après avec preuve ; l'utilisateur tranche, décision au registre. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-26 |
| CE-42 | global/skills/construire-ecran/references/regles.md:32 F1 | À l'ouverture, action principale et phrase-verdict au-dessus de la ligne (interdit). | registre/0022 (essai : action 37 et 103 px sous la ligne) | vécu | script | oui : déjà budget.mjs | débutant | non | — |
| CE-43 | global/skills/construire-ecran/references/regles.md:33 F2 | Une page qui dépasse montre un élément coupé à la ligne, pas de faux plancher (interdit). | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs | débutant | non | CE-34 |
| CE-44 | global/skills/construire-ecran/references/regles.md:34 F3 | L'élément coupé montre au moins 16 px (repère). | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs | avancé | non | CE-34 |
| CE-45 | global/skills/construire-ecran/references/regles.md:35 F4 | Un dépassement de 1 à 20 % de la hauteur utile s'arbitre (repère). | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs | avancé | non | — |
| CE-46 | global/skills/construire-ecran/references/regles.md:36 F5 | Une seule action principale par écran ou par couche (déconseillé). | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs si déclarée | débutant | non | — |
| CE-47 | global/skills/construire-ecran/references/regles.md:37 F6 | Action principale hors du quart haut, jamais collée au bord bas ni sous la barre (déconseillé, téléphone). | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs (place) ; bord bas à l'œil | avancé | non | — |
| CE-48 | global/skills/construire-ecran/references/regles.md:38 F7 | Pas plus de 3 options pour une décision rapide ou sans préférence claire (déconseillé). | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs (compte) | avancé | non | — |
| CE-49 | global/skills/construire-ecran/references/regles.md:39 F8 | Deux niveaux de dépliants au plus (déconseillé). | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs | avancé | non | — |
| CE-50 | global/skills/construire-ecran/references/regles.md:40 F9 | Lister et construire les sept états ; un état non construit se signale (repère). | aucun (origine : registre/0022, demande) | — | règle écrite | oui : budget.mjs mesure les états déclarés, pas leur liste | avancé | non | RE-31 ; CE-33 |
| CE-51 | global/skills/construire-ecran/references/regles.md:41 F10 | Message d'erreur près de sa cause, avec remède, sans reproche, saisie gardée (déconseillé). | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | CE-30 ; RE-34 à RE-36 |
| CE-52 | global/skills/construire-ecran/references/regles.md:42 F11 | Cibles de 24 × 24 px au moins (interdit), 48 px recommandé au téléphone. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : axe-core target-size (script du projet, pas de la skill) | débutant | non | CONFLIT CD-23 (48 px minimum dans cadrage-design:40) |
| CE-53 | global/skills/construire-ecran/references/regles.md:43 F12 | Les écrans sœurs ont un poids comparable (repère). | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs (mots, cibles, hauteur) | avancé | non | RE-19 |
| CE-54 | global/skills/construire-ecran/references/regles.md:44 F13 | Une feuille du bas se ferme aussi par le retour du téléphone (déconseillé). | aucun (origine : registre/0022, demande) | — | règle écrite | non (Playwright ne simule pas ce retour) | avancé | non | RE-39 |
| CE-55 | global/skills/construire-ecran/references/regles.md:45 F14 | Jamais de hauteur en vh pour remplir l'écran (déconseillé, téléphone). | aucun (origine : registre/0022, demande) | — | script | oui : déjà budget.mjs | avancé | non | — |
| CE-56 | global/skills/construire-ecran/references/telephone.md:8 « Le plancher » | Le budget se tient au plus petit écran servi sans défilement (taille couvrant 80 % du marché). | aucun (origine : registre/0022, demande) | — | script | oui : déjà plancher.mjs | avancé | non | — |
| CE-57 | global/skills/construire-ecran/references/telephone.md:29 « Hauteur utile » | Mode navigateur : fenêtre mesurée sur un téléphone ou un émulateur, écrite datée, jamais supposée. | aucun (origine : registre/0022, demande) | — | script | oui : déjà couche.mjs:23 (largeur, hauteur, date exigées) | avancé | non | — |
| CE-58 | global/skills/construire-ecran/references/telephone.md:34 « Hauteur utile » | Le plancher garde la navigation la plus prudente (48 px, pas 24 des gestes). | aucun (origine : registre/0022, demande) | — | script | oui : déjà calcul de la hauteur utile | avancé | non | — |

### Skill ouverture-projet

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| OP-01 | global/skills/ouverture-projet/SKILL.md:9 (en-tête) | Les règles du projet priment sur la skill. | aucun (origine : registre/0003, demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:3 ; CD-01 |
| OP-02 | global/skills/ouverture-projet/SKILL.md:9 (en-tête) | Un questionnaire à la fois avec option recommandée et raison ; une question ouverte n'en a pas. | aucun (origine : registre/0003 (8dcf68e), demande) | — | règle écrite | non | débutant | non | CD-09 |
| OP-03 | global/skills/ouverture-projet/SKILL.md:12 « 0 » | Pas de lien vers le dépôt du modèle : demander son chemin. | aucun (origine : registre/0003, demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:28 |
| OP-04 | global/skills/ouverture-projet/SKILL.md:12 « 0 » | Lire les fichiers du modèle par git show HEAD, jamais l'arbre de travail du dépôt. | aucun (origine : registre/0003, demande) | — | règle écrite | non | parallèle | non | VP (verification-prealable:32) |
| OP-05 | global/skills/ouverture-projet/SKILL.md:13 « 0 » | Nom du projet pris d'un fichier existant, sinon demandé. | registre/0003 (essais, 26dae63) | vécu | règle écrite | non | débutant | non | CD-03 |
| OP-06 | global/skills/ouverture-projet/SKILL.md:26 « 0 » | Montrer la liste des sujets « sans objet » ; l'utilisateur la corrige avant l'écriture. | aucun (origine : registre/0003, demande) | — | règle écrite | non | débutant | non | — |
| OP-07 | global/skills/ouverture-projet/SKILL.md:35 « 2. Dossier vide » | Vérifier l'environnement, dire ce qui manque, ne rien installer. | registre/0003 (essais, 26dae63) | vécu | règle écrite | non | débutant | non | CX-05 ; AQ-09 ; global/CLAUDE.md:12 |
| OP-08 | global/skills/ouverture-projet/SKILL.md:37 « 2. Dossier vide » | La liste des termes interdits se décide (créer ou vider) avant le premier commit. | registre/0003 (essais : premier commit refusé sans liste) | vécu | règle écrite | oui : déjà ./verifier refuse le commit sans liste | débutant | non | — |
| OP-09 | global/skills/ouverture-projet/SKILL.md:37 « 2. Dossier vide » | Contrôle des termes désactivé : l'écrire dans « Réglages touchés » de PASSATION.md. | aucun (origine : registre/0003 (8dcf68e), demande) | — | règle écrite | oui : verifier avertit si LISTE_INTERDITS vide sans mention | débutant | non | — |
| OP-10 | global/skills/ouverture-projet/SKILL.md:38 « 2. Dossier vide » | Un core.hooksPath déjà réglé ailleurs se signale et ne se change pas. | aucun (origine : registre/0003, demande) | — | règle écrite | oui : git config --get avant réglage | parallèle | non | global/CLAUDE.md:42 ; modele/CLAUDE.md:42 |
| OP-11 | global/skills/ouverture-projet/SKILL.md:45 « 3. Adopter » | Un CLAUDE.md existant est fusionné, jamais écrasé ; ses règles restent en tête. | aucun (origine : registre/0003, demande) | — | règle écrite | oui : diff qui vérifie que les lignes existantes restent | débutant | non | — |
| OP-12 | global/skills/ouverture-projet/SKILL.md:45 « 3. Adopter » | Une règle du modèle qui contredit une règle existante ne s'ajoute pas et se signale. | aucun (origine : registre/0003, demande) | — | règle écrite | non | avancé | non | — |
| OP-13 | global/skills/ouverture-projet/SKILL.md:46 « 3. Adopter » | Un besoin déjà décrit ailleurs : SPEC.md y renvoie, sans recopier. | aucun (origine : registre/0003, demande) | — | règle écrite | non | débutant | non | — |
| OP-14 | global/skills/ouverture-projet/SKILL.md:47 « 3. Adopter » | SPEC.md, CONTRAT.md, PASSATION.md, registre/ existants gardés tels quels. | aucun (origine : registre/0003, demande) | — | règle écrite | oui : git diff vide sur ces chemins | débutant | non | — |
| OP-15 | global/skills/ouverture-projet/SKILL.md:50 « 3. Adopter » | Environnement, hooks, verifier : sans remplacer un fichier existant. | aucun (origine : registre/0003, demande) | — | règle écrite | oui : copie sans écrasement | débutant | non | — |
| OP-16 | global/skills/ouverture-projet/SKILL.md:52 « 3. Adopter » | Montrer la liste de tout ce qui sera écrit et attendre l'accord ; rien ne s'écrit avant. | aucun (origine : registre/0003, demande) | — | règle écrite | non | débutant | non | — |
| OP-17 | global/skills/ouverture-projet/SKILL.md:52 « 3. Adopter » | Un choix technique coûteux à défaire n'est couvert par l'accord que s'il est nommé dans la liste. | registre/0003 (essais, 26dae63) | vécu | règle écrite | non | avancé | non | OP-23 |
| OP-18 | global/skills/ouverture-projet/SKILL.md:56 « 4. SUJETS.md » | Événements atteints datés par git log ou par l'utilisateur, jamais supposés. | aucun (origine : registre/0003, demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:28 |
| OP-19 | global/skills/ouverture-projet/SKILL.md:61 « 4. SUJETS.md » | « Structure du code et contrats » jamais sans objet ; tranché seulement avec structure écrite, CONTRAT à jour et contrat essayé sur une vraie source. | registre/0007 (6c7ed55) | vécu | règle écrite | oui : verifier contrôle l'état et la date dans CONTRAT.md | débutant | non | modele/CLAUDE.md:9 ; CH-04 |
| OP-20 | global/skills/ouverture-projet/SKILL.md:61 « 4. SUJETS.md » | Un sujet traité en partie, ou un CONTRAT de premier jet ou « à revoir », reste ouvert. | registre/0007 | vécu | règle écrite | oui : grep « à revoir » dans CONTRAT.md | avancé | non | modele/CLAUDE.md:13 |
| OP-21 | global/skills/ouverture-projet/SKILL.md:63 « 4. SUJETS.md » | Déclencheur et butoir sont des événements de la liste, jamais « plus tard », « avec l'UI » ni une date seule. | aucun (origine : registre/0003, demande) | — | règle écrite | oui : verifier compare les colonnes de SUJETS.md à la liste des événements | débutant | non | modele/CLAUDE.md:12 |
| OP-22 | global/skills/ouverture-projet/SKILL.md:65 « 4. SUJETS.md » | Un choix technique devient une fiche arbitrage avec sa réversibilité. | aucun (origine : registre/0003 (cbe178e), demande) | — | règle écrite | oui : verifier exige la ligne Réversibilité | avancé | non | — |
| OP-23 | global/skills/ouverture-projet/SKILL.md:65 « 4. SUJETS.md » | Un choix coûteux à défaire attend l'accord explicite de l'utilisateur, même déjà écrit ailleurs. | registre/0003 (essais, 26dae63) | vécu | règle écrite | non | débutant | non | OP-17 |
| OP-24 | global/skills/ouverture-projet/SKILL.md:74 « 6. Fin » | Premier commit : scripts seuls, index vide vérifié, git add --chmod=+x, puis 100755 contrôlé ; second : chaque fichier nommé. | registre/0003 (essais : premier commit en deux temps) | vécu | règle écrite | oui : déjà le pre-commit du modèle refuse un hook hors 100755 (hors skill) | avancé | non | global/CLAUDE.md:40 ; modele/CLAUDE.md:40 ; CH-26, PA-27 |
| OP-25 | global/skills/ouverture-projet/SKILL.md:74 « 6. Fin » | Un hook qui refuse se corrige ou se signale, jamais --no-verify. | registre/0003 (essais) | vécu | règle écrite | oui : hook PreToolUse | débutant | non | global/CLAUDE.md:41 ; CH-47 |
| OP-26 | global/skills/ouverture-projet/SKILL.md:76 « 6. Fin » | Proposer en fin de réponse le sujet dû, un seul. | aucun (origine : registre/0003, demande) | — | règle écrite | non | débutant | non | modele/CLAUDE.md:12 |
| OP-27 | global/skills/ouverture-projet/SKILL.md:70 « 5. CLAUDE.md » | Ajouter au CLAUDE.md la lecture de « Prochain sujet dû » et de CHARTE_DESIGN.md avant tout écran. | aucun (origine : registre/0003, demande) | — | règle écrite | oui : grep des deux lignes | débutant | non | CD-31, CD-32 |

### Skill passation

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| PA-01 | global/skills/passation/SKILL.md:10 « 0. Lire les règles » | Une règle absente du CLAUDE.md du projet se dit à l'utilisateur, elle ne s'invente pas. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:28 ; CH-02 |
| PA-02 | global/skills/passation/SKILL.md:12 « 0. Lire les règles » | PASSATION.md absent : le créer au format, et le dire. | aucun | — | règle écrite | non | débutant | non | — |
| PA-03 | global/skills/passation/SKILL.md:13 « 0. Lire les règles » | CI nommée par « Main rendue » rouge : le dire, aucune fusion avant sa réparation. | registre/0013, 0014, 0021 (d966c5c) ; constat 0015 : CI rouge sur quatre envois, deux fusions ont suivi | vécu | règle écrite | oui : déjà pre-merge-commit du modèle (hors skill) | parallèle | non | modele/CLAUDE.md:46 |
| PA-04 | global/skills/passation/SKILL.md:16 « 0. Rôle » | Session à part : ne pas toucher à PASSATION.md ; reste dans la fiche, résumé dans « prêt ». | même décision que CH-38 (piste Ak) | vécu | règle écrite | oui : hook refusant l'écriture de PASSATION.md hors session maître | parallèle | non | CH-38, CH-42, PA-11 |
| PA-05 | global/skills/passation/SKILL.md:18 « 0. Rôle » | Dépôt de sauvegarde de configuration déclaré avec des écarts : le signaler. | aucun | — | règle écrite | oui : git status du dépôt déclaré | avancé | non | — |
| PA-06 | global/skills/passation/SKILL.md:21 « 1. Fichiers » | Ne retenir que les chemins écrits par cette session ; un fichier non touché appartient à une autre et reste. | aucun | — | règle écrite | oui : journal des Edit/Write de la session | parallèle | non | global/CLAUDE.md:39 ; CH-26 |
| PA-07 | global/skills/passation/SKILL.md:22 « 1. Fichiers » | Retirer les fichiers interdits par le projet et les non suivis que la session n'a pas créés. | aucun | — | règle écrite | oui : rapprocher git status et journal de session | parallèle | non | global/CLAUDE.md:51 |
| PA-08 | global/skills/passation/SKILL.md:23 « 1. Fichiers » | Fichier partagé : ne committer que les passages de la session, par correctif vérifié (git apply --cached --check), jamais de mode interactif. | aucun | — | règle écrite | non | parallèle | non | — |
| PA-09 | global/skills/passation/SKILL.md:23 « 1. Fichiers » | Un passage qui mêle les lignes de deux sessions : s'arrêter et le montrer. | aucun | — | règle écrite | non | parallèle | non | — |
| PA-10 | global/skills/passation/SKILL.md:24 « 1. Fichiers » | Doute sur un fichier : demander au lieu de l'ajouter. | aucun | — | règle écrite | non | débutant | non | — |
| PA-11 | global/skills/passation/SKILL.md:27 « 2. PASSATION.md » | Quand une session maître coordonne, elle seule écrit PASSATION.md. | aucun | — | règle écrite | non | parallèle | non | PA-04, CH-42 |
| PA-12 | global/skills/passation/SKILL.md:27 « 2. PASSATION.md » | Relire PASSATION.md juste avant d'écrire ; ne remplacer que la section de cette session. | aucun | — | règle écrite | non | parallèle | non | — |
| PA-13 | global/skills/passation/SKILL.md:27 « 2. PASSATION.md » | Une section tient en quelques lignes : ni diff, ni liste de fichiers, ni fiche recopiée. | registre/0013 ; constat : passation de 57 496 octets lue à chaque démarrage (CHANGELOG) | vécu | règle écrite | oui : déjà ./verifier du modèle (avertit 15 000, échoue 25 000 octets) | débutant | non | CH-37 |
| PA-14 | global/skills/passation/SKILL.md:38 « 2. PASSATION.md » | Chaque chiffre porte la commande qui l'a produit, jouée pendant la passation ; sans commande, pas de chiffre. | aucun | — | règle écrite | oui : regex « chiffre sans parenthèse de commande » | débutant | non | global/CLAUDE.md:35 ; AQ-12, CH-24 |
| PA-15 | global/skills/passation/SKILL.md:39 « 2. PASSATION.md » | Supprimer une section entièrement committée dont « Reste » est vide. | aucun | — | règle écrite | oui : merge-base sur le hash de « Fait » | avancé | non | PA-18 |
| PA-16 | global/skills/passation/SKILL.md:42 « À décider » | « À décider » tenue par la seule session maître ; une question tranchée sort, sa réponse va dans la fiche. | registre/0013, 0014, 0021 | vécu | règle écrite | non | parallèle | non | — |
| PA-17 | global/skills/passation/SKILL.md:46 « Passation de vague » | Fin de vague : toutes les questions « À décider » en un questionnaire ; sans réponse, elle reste. | registre/0013, 0014, 0021 | vécu | règle écrite | non | parallèle | non | CH-13 |
| PA-18 | global/skills/passation/SKILL.md:47 « Passation de vague » | Retirer la section d'une session fusionnée (merge-base sur la principale locale) ; son reste va d'abord dans la fiche. | registre/0013, 0014, 0021 | vécu | règle écrite | oui : git merge-base --is-ancestor scripté | parallèle | non | CH-37, PA-15 |
| PA-19 | global/skills/passation/SKILL.md:48 « Passation de vague » | Pousser la principale seulement si la section « Envoi » le permet ; sinon demander. | registre/0013, 0014, 0021 | vécu | règle écrite | non | débutant | non | global/CLAUDE.md:43 ; PA-29, PA-31 |
| PA-20 | global/skills/passation/SKILL.md:48 « Passation de vague » | Envoi en arrière-plan ; délai dépassé n'est pas un refus : relire origin et chercher l'envoi vivant avant relance. | registre/0027 : envoi de 473,5 s coupé, relancé en double au projet A (596fce4, CHANGELOG) | vécu | règle écrite | oui : hook sur délai dépassé | parallèle | non | global/CLAUDE.md:46 ; modele/CLAUDE.md:49 ; CH-28 |
| PA-21 | global/skills/passation/SKILL.md:48 « Passation de vague » | Relever les numéros de CI, ne pas attendre leur résultat. | registre/0013, 0014, 0021 | vécu | règle écrite | oui : gh run list --commit | parallèle | non | — |
| PA-22 | global/skills/passation/SKILL.md:49 « Passation de vague » | JOURNAL_METHODE.md absent : ne pas le créer. | aucun | — | règle écrite | non | avancé | non | — |
| PA-23 | global/skills/passation/SKILL.md:54 « Passation de vague » | Chaque mesure promise : valeur avec sa commande, ou « non relevée » avec sa raison. | registre/0021 | vécu | règle écrite | oui : rapprocher fiches ouvertes et ligne Mesures | avancé | non | — |
| PA-24 | global/skills/passation/SKILL.md:58 « Passation de vague » | La prochaine commande ne se recopie pas : git fetch et git log @{u}..HEAD juste avant d'écrire, revérifiée après le commit. | aucun | — | règle écrite | oui : calcul scripté de la ligne | avancé | non | — |
| PA-25 | global/skills/passation/SKILL.md:58 « Passation de vague » | Commits non poussés : la prochaine commande est le push, à valider par l'utilisateur. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:43 |
| PA-26 | global/skills/passation/SKILL.md:61 « 3. Commit » | L'index est commun : rien n'attend dans l'index. | aucun | — | règle écrite | oui : git diff --cached --quiet avant chaque commit | parallèle | non | PA-27 |
| PA-27 | global/skills/passation/SKILL.md:63 « 3. Commit » | Avant un commit sans chemin : index non vide, s'arrêter, ce n'est pas à cette session. | aucun | — | règle écrite | oui : git diff --cached --quiet en tête de commande | parallèle | non | global/CLAUDE.md:40 ; modele/CLAUDE.md:40 ; OP-24 |
| PA-28 | global/skills/passation/SKILL.md:65 « 3. Commit » | git show --stat HEAD ne porte pas exactement les fichiers attendus : s'arrêter et montrer. | aucun | — | règle écrite | oui : comparaison scriptée | parallèle | non | — |
| PA-29 | global/skills/passation/SKILL.md:66 « 3. Commit » | Pousser seulement si le projet le prescrit pour une passation ; sinon le proposer. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:43 ; PA-19 |
| PA-30 | global/skills/passation/SKILL.md:67 « 3. Commit » | Jamais git add -A ni ., ni stash, restore, reset, checkout --. | aucun | — | règle écrite | oui : hook PreToolUse | parallèle | non | CH-26, CH-46, AQ-01 |
| PA-31 | global/skills/passation/SKILL.md:72 « 4. Archivage » | Sans section « Envoi », tout envoi demande une validation ; la vérification échoue tant qu'elle manque. | aucun (origine : registre/0002 (5f340aa), demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:43 ; PA-19 |
| PA-32 | global/skills/passation/SKILL.md:75 « 4. Archivage » | Proposer l'archivage une fois, seulement si les trois vérifications passent ; sinon dire ce qui manque. | aucun (origine : registre/0002, demande) | — | règle écrite | oui : trois commandes scriptées | débutant | non | global/CLAUDE.md:61 |
| PA-33 | global/skills/passation/SKILL.md:70 « 4. Archivage » | Chaque vérification d'archivage par sa commande jouée maintenant. | aucun (origine : registre/0002, demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:35 |

### Skill revue-ecran

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| RE-01 | global/skills/revue-ecran/SKILL.md:8 (en-tête) | Les règles du projet et les décisions du registre priment sur la skill. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:3 ; CE-01 |
| RE-02 | global/skills/revue-ecran/SKILL.md:11 (en-tête) | Tout se mesure et se montre sur des données fictives. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | CE-02 ; global/CLAUDE.md:52 |
| RE-03 | global/skills/revue-ecran/SKILL.md:21 « Fiche de contexte » | Règle Avis/Hypothèse contre le registre : le registre prime ; Étude/Norme : avant / après, l'utilisateur tranche. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-26, CE-41 |
| RE-04 | global/skills/revue-ecran/SKILL.md:30 « 1. Lire » | Revue sans droit de modifier : la couche reste hors du projet (--couche). | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | — |
| RE-05 | global/skills/revue-ecran/SKILL.md:32 « 1. Lire » | Une décision du registre prime sur une remarque. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-04, CE-27 |
| RE-06 | global/skills/revue-ecran/SKILL.md:39 « 2. Plan » | Refaire l'écran : plan validé avant tout code, puis construire avec construire-ecran. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | CE-07 |
| RE-07 | global/skills/revue-ecran/SKILL.md:39 « 2. Plan » | Questions seulement si elles bloquent, posées en avant / après. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | RE-24 |
| RE-08 | global/skills/revue-ecran/SKILL.md:48 « 3. Mesurer » | Tout interdit se corrige avant de montrer (ou se signale si la revue ne doit rien changer) : jusqu'à zéro interdit. | registre/0022 (essai : 2 interdits non mesurés par la méthode du projet) | vécu | règle écrite | oui : budget.mjs pourrait rendre un code non nul | débutant | non | CE-12, CE-37 |
| RE-09 | global/skills/revue-ecran/SKILL.md:45 « 3. Mesurer » | Chaque état de données apparaît sur le fictif et se déclare ; sinon « non mesuré ». | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-33 |
| RE-10 | global/skills/revue-ecran/SKILL.md:47 « 3. Mesurer » | Lancer les vérifications propres au projet (verification, audit, contraste, cibles). | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:34 |
| RE-11 | global/skills/revue-ecran/SKILL.md:48 « 3. Mesurer » | Un déconseillé gardé reçoit sa raison écrite dans l'inventaire. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-13, CE-38 |
| RE-12 | global/skills/revue-ecran/SKILL.md:49 « 3. Mesurer » | Un repère se note sans bloquer. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-14, CE-39 |
| RE-13 | global/skills/revue-ecran/SKILL.md:49 « 3. Mesurer » | Chaque « déduit, à confirmer » est confirmé à l'œil ou déclaré. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-18 |
| RE-14 | global/skills/revue-ecran/SKILL.md:50 « 3. Mesurer » | Composant partagé changé : mesurer tous les écrans. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : diff touchant un composant partagé → budget.mjs sans --ecran | avancé | non | — |
| RE-15 | global/skills/revue-ecran/SKILL.md:54 « 4. Cohérence » | Même cas sur plusieurs écrans : même exemple chiffré, phrases et chiffres comparés mot à mot. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : comparaison textuelle des écrans servis | avancé | non | — |
| RE-16 | global/skills/revue-ecran/SKILL.md:55 « 4. Cohérence » | Aucune couleur hors des jetons. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : grep des couleurs littérales hors fichier de jetons | débutant | non | CD-27 ; modele/CLAUDE.md:14 |
| RE-17 | global/skills/revue-ecran/SKILL.md:55 « 4. Cohérence » | Une fonction, une forme (grille de la charte). | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | — |
| RE-18 | global/skills/revue-ecran/SKILL.md:56 « 4. Cohérence » | Une convention changée sur un écran se reporte sur tous ses écrans, dans le même commit. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | modele/CLAUDE.md:13 (même commit) |
| RE-19 | global/skills/revue-ecran/SKILL.md:57 « 4. Cohérence » | Un fort écart de poids entre écrans sœurs se justifie par la tâche, sinon l'écran se découpe ou se réduit. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : déjà mesuré par budget.mjs (F12) | avancé | non | CE-53 |
| RE-20 | global/skills/revue-ecran/SKILL.md:64 « 5. Relecture à froid » | Le sous-agent de relecture reçoit captures et grille, sans le raisonnement de la session. | aucun (origine : registre/0022 (relecture à froid non essayée), demande) | — | règle écrite | non | avancé | non | CH-19 |
| RE-21 | global/skills/revue-ecran/SKILL.md:64 « 5. Relecture à froid » | Au plus 25 remarques classées. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | — |
| RE-22 | global/skills/revue-ecran/SKILL.md:65 « 5. Relecture à froid » | Chaque remarque triée retenue, reportée (avec l'événement) ou écartée (avec la règle ou fiche contredite). | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-27 |
| RE-23 | global/skills/revue-ecran/SKILL.md:69 « 5. Relecture à froid » | Une remarque qui fait d'une règle Avis ou Hypothèse un interdit est écartée sans fiche du projet. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-15, CE-40 |
| RE-24 | global/skills/revue-ecran/SKILL.md:75 « 6. Montrer » | Chaque question ou décision en avant / après, exemple chiffré, capture, recommandation et choix. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | CE-11 |
| RE-25 | global/skills/revue-ecran/SKILL.md:77 « 6. Montrer » | « C'est mieux ? » : l'ancienne version tirée de git, servie à côté puis effacée, mesurée par le même outil, chiffres donnés. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-06 |
| RE-26 | global/skills/revue-ecran/SKILL.md:79 « 6. Montrer » | Phrase ambiguë (bug ou proposition) : la reproduire d'abord, sinon dire comment elle a été lue. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:28 |
| RE-27 | global/skills/revue-ecran/SKILL.md:84 « 7. Après la validation » | Une décision de l'utilisateur va dans sa fiche ; un statut changé dans surcharges avec la fiche. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : déjà couche.mjs exige decision | avancé | non | CE-25 |
| RE-28 | global/skills/revue-ecran/SKILL.md:85 « 7. Après la validation » | Le document que la décision touche est mis à jour dans le même commit. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | modele/CLAUDE.md:13 |
| RE-29 | global/skills/revue-ecran/SKILL.md:87 « 7. Après la validation » | Commande verification avec sortie collée, puis commit des seuls fichiers de la session. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | global/CLAUDE.md:34 et :39 ; CE-19 |
| RE-30 | global/skills/revue-ecran/references/erreurs-et-etats.md:14 « 2. États » | Chaque écran vu dans chaque état, ou son absence écrite. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-33, RE-09 |
| RE-31 | global/skills/revue-ecran/references/erreurs-et-etats.md:27 « 2. États » | Un état non construit se signale (repère), durcissable par une fiche. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-50 |
| RE-32 | global/skills/revue-ecran/references/erreurs-et-etats.md:33 « 3. Messages d'erreur » | Erreur : jamais la couleur seule, un mot ou un signe (interdit, WCAG 1.4.1). | aucun (origine : registre/0022, demande) | — | règle écrite | oui : axe-core / test de rendu | débutant | non | — |
| RE-33 | global/skills/revue-ecran/references/erreurs-et-etats.md:34 « 3. Messages d'erreur » | Sans reproche : ni « invalide », ni « oups », ni point d'exclamation. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : grep des chaînes d'erreur | débutant | non | CE-51 |
| RE-34 | global/skills/revue-ecran/references/erreurs-et-etats.md:35 « 3. Messages d'erreur » | La saisie est conservée après l'erreur. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : test e2e | débutant | non | CE-30, CE-51 |
| RE-35 | global/skills/revue-ecran/references/erreurs-et-etats.md:36 « 3. Messages d'erreur » | L'erreur s'affiche près de sa cause. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | CE-51 |
| RE-36 | global/skills/revue-ecran/references/erreurs-et-etats.md:37 « 3. Messages d'erreur » | L'erreur donne un remède, pas seulement le constat. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | CE-30, CE-51 |
| RE-37 | global/skills/revue-ecran/references/erreurs-et-etats.md:42 « 3. Messages d'erreur » | Une exigence connue s'affiche avant la saisie. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | — |
| RE-38 | global/skills/revue-ecran/references/erreurs-et-etats.md:43 « 3. Messages d'erreur » | Une même erreur qui revient : changer l'interaction pour qu'elle ne puisse plus arriver. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | — |
| RE-39 | global/skills/revue-ecran/references/erreurs-et-etats.md:49 « 4. Feuille du bas » | Le retour du téléphone ferme la feuille sans quitter l'écran, vérifié sur un vrai téléphone. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | CE-54 |
| RE-40 | global/skills/revue-ecran/references/erreurs-et-etats.md:50 « 4. Feuille du bas » | Un bouton de fermeture visible. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : test e2e | débutant | non | — |
| RE-41 | global/skills/revue-ecran/references/erreurs-et-etats.md:51 « 4. Feuille du bas » | Jamais de feuilles empilées. | aucun (origine : registre/0022, demande) | — | règle écrite | oui : relevé du DOM ouvert | avancé | non | — |
| RE-42 | global/skills/revue-ecran/references/erreurs-et-etats.md:51 « 4. Feuille du bas » | Jamais une feuille du bas pour seulement consulter. | aucun (origine : registre/0022, demande) | — | règle écrite | non | avancé | non | — |
| RE-43 | global/skills/revue-ecran/references/erreurs-et-etats.md:20 « 2. États » | État vide : un titre qui dit pourquoi, une phrase, une action au plus. | aucun (origine : registre/0022, demande) | — | règle écrite | non | débutant | non | CE-28 |

### Skill verification-prealable

| Id | Où | Énoncé | Échec à l'origine | Source | Forme | Script possible | Public | Toujours chargée | Doublons, conflits |
|---|---|---|---|---|---|---|---|---|---|
| VP-01 | global/skills/verification-prealable/SKILL.md:9 (en-tête) | Lecture seule sauf les tests du contrôle 6 : ni fetch, ni stash, ni commit, ni verrou retiré. | aucun | — | règle écrite | oui : hook PreToolUse sous la skill | parallèle | non | AQ-01 ; tension PA-24 (passation exige git fetch) |
| VP-02 | global/skills/verification-prealable/SKILL.md:10 (en-tête) | Un point bloquant arrête la skill. | aucun | — | règle écrite | non | parallèle | non | CONFLIT interne VP-22 (:42 donne une action par point bloquant, donc plusieurs, et le tableau entier) |
| VP-03 | global/skills/verification-prealable/SKILL.md:10 (en-tête) | Dire à l'utilisateur quoi faire, ne pas réparer. | aucun | — | règle écrite | non | débutant | non | VP-07, VP-09, VP-19 |
| VP-04 | global/skills/verification-prealable/SKILL.md:15 « 0. Lire » | Une commande que CLAUDE.md et PASSATION.md ne nomment pas s'inscrit « non trouvée », jamais devinée. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:28 ; CH-02, CX-04 |
| VP-05 | global/skills/verification-prealable/SKILL.md:18 « 1. Contrôles », 1 | ls-remote sans invite (GIT_TERMINAL_PROMPT=0, GCM_INTERACTIVE=never) ; échec ou identifiants demandés : bloquant. | aucun | — | règle écrite | oui : script de contrôle | parallèle | non | — |
| VP-06 | global/skills/verification-prealable/SKILL.md:19 « 1. Contrôles », 2 | Branches divergées ou distant avancé : bloquant si la passe finit par un push. | aucun | — | règle écrite | oui : git merge-base --is-ancestor scripté | parallèle | non | — |
| VP-07 | global/skills/verification-prealable/SKILL.md:20 « 1. Contrôles », 3 | index.lock présent : bloquant ; l'utilisateur vérifie qu'aucun git ne tourne avant de le retirer. | aucun | — | règle écrite | oui : test d'existence | parallèle | non | VP-01 |
| VP-08 | global/skills/verification-prealable/SKILL.md:21 « 1. Contrôles », 4 | Fichiers non committés : bloquant seulement s'ils croisent ceux que la passe écrira. | aucun | — | règle écrite | oui : intersection de listes | parallèle | non | — |
| VP-09 | global/skills/verification-prealable/SKILL.md:22 « 1. Contrôles », 5 | Dépendances déclarées non installées : bloquant si la passe lance tests ou vérificateur ; installation laissée à l'utilisateur. | registre/0021, piste Aj (d41bdb0) | vécu | règle écrite | oui : couples manifeste/verrou/dossier | parallèle | non | CX-05, OP-07 |
| VP-10 | global/skills/verification-prealable/SKILL.md:23 « 1. Contrôles », 6 | Sortie des tests dans un fichier ; lire la fin et le code retour, jamais Out-Null ni filtre qui cache l'échec ; arrière-plan si long. | aucun | — | règle écrite | oui : hook refusant Out-Null sur une commande de test | avancé | non | global/CLAUDE.md:46 ; CH-27, CH-28 |
| VP-11 | global/skills/verification-prealable/SKILL.md:23 « 1. Contrôles », 6 | git status relevé avant et après les tests ; tout écart va dans le tableau. | aucun | — | règle écrite | oui : diff des deux relevés | parallèle | non | AQ-02 |
| VP-12 | global/skills/verification-prealable/SKILL.md:23 « 1. Contrôles », 6 | Tests rouges non bloquants ; une commande qui ne se lance pas est bloquante. | aucun | — | règle écrite | oui : code retour distinct | avancé | non | CH-10 |
| VP-13 | global/skills/verification-prealable/SKILL.md:24 « 1. Contrôles », 7 | Chaque outil cherché dans le PATH ; un écart avec le CLAUDE.md global se signale avec la correction. | aucun | — | règle écrite | oui : boucle Get-Command / command -v | débutant | non | global/CLAUDE.md:13 |
| VP-14 | global/skills/verification-prealable/SKILL.md:25 « 1. Contrôles », 8 | Windows : « cygheap base mismatch » sur bash -c est bloquant. | aucun | — | règle écrite | oui : bash -c "echo ok" scripté | avancé | non | — |
| VP-15 | global/skills/verification-prealable/SKILL.md:26 « 1. Contrôles », 9 | Mémoire libre par session qui code sous le seuil déclaré : bloquant ; sans seuil, non bloquant. | registre/0021, piste Aj | vécu | règle écrite | oui : calcul scripté | parallèle | non | global/CLAUDE.md:48 (une suite lourde à la fois) |
| VP-16 | global/skills/verification-prealable/SKILL.md:26 « 1. Contrôles », 9 | Passe sans l'utilisateur : rappeler la limite d'usage restante et le maintien en éveil. | aucun | — | règle écrite | non | parallèle | non | — |
| VP-17 | global/skills/verification-prealable/SKILL.md:27 « 1. Contrôles », 10 | Contexte au-delà de 50 % : recommander une session neuve pour la passe. | aucun | — | règle écrite | non | parallèle | non | global/CLAUDE.md:60 (seuil 80 %, autre objet) |
| VP-18 | global/skills/verification-prealable/SKILL.md:28 « 1. Contrôles », 11 | Dérive du modèle jamais bloquante ; rien modifié ni dans le projet ni dans le dépôt du modèle. | aucun | — | règle écrite | non | avancé | non | VP-01 |
| VP-19 | global/skills/verification-prealable/SKILL.md:30 « 1. Contrôles », 11 | La mise à jour du dépôt du modèle (git pull) revient à l'utilisateur. | aucun | — | règle écrite | non | avancé | non | VP-03 |
| VP-20 | global/skills/verification-prealable/SKILL.md:34 « 1. Contrôles », 11 | Gabarits remplis : écart attendu, signalé sans le juger ; écart sur hook ou règle : dérive. | aucun | — | règle écrite | oui : liste des chemins « attendus » figée | avancé | non | — |
| VP-21 | global/skills/verification-prealable/SKILL.md:40 « 2. Le tableau » | Chaque résultat avec la commande qui l'a produit. | aucun | — | règle écrite | non | débutant | non | global/CLAUDE.md:35 ; AQ-12 |
| VP-22 | global/skills/verification-prealable/SKILL.md:42 « 2. Le tableau » | Donner l'action exacte de l'utilisateur pour chaque point bloquant ; ne rien lancer d'autre. | aucun | — | règle écrite | non | débutant | non | VP-02 (tension interne) |

### Candidates, hors inventaire (fiches 0027 à 0031)

| Id | Fiche | Énoncé | Échec cité | Forme proposée |
|---|---|---|---|---|
| K-01 | 0029, demande 1 | Un changement de méthode s'écrit d'abord dans ce dépôt ; un projet écrit un constat au lieu de corriger chez lui. | 0031 : vérification du projet A corrigée incident par incident | règle écrite |
| K-02 | 0029, demande 1 | Un essai dans un projet n'a lieu que sur commande d'une fiche d'ici, et son résultat y revient. | 0028 : essai d'Ak commandé | règle écrite |
| K-03 | 0029, demande 2 | Tout problème de processus remonte, majeur ou mineur. | 0027, troisième incident (branche retour-a-processus) | règle écrite |
| K-04 | 0029, demande 3 | Signaux d'une boucle trop longue (troisième relance, double du coût estimé…) : arrêt, constat, changement de méthode. | 0028 : trois envois identiques avant de lire les durées | règle écrite (seuils à trancher) |
| K-05 | 0029, demande 4 | Forme fixe du constat : projet anonymisé, date, niveau, mesures, cause, correctif, attente. | aucun | gabarit |
| K-06 | 0029, demande 5 | Chaque constat reçoit une fiche ; un constat majeur se traite avant la vague suivante ; chaque correctif dit sa mesure. | aucun | règle écrite |
| K-07 | 0029, demande 6 | Bilan des constats à chaque version du modèle ; revue face aux pratiques reconnues à chaque majeure. | aucun | règle écrite |
| K-08 | 0029, demande 7 | Ce dépôt lit les journaux des projets, en lecture seule, à chaque vague. | aucun | règle écrite (tranché le 2026-12-08) |
| K-09 | 0029, demande 8 | Le journal de chaque vague ajoute un bloc structuré toujours le même. | aucun | gabarit |
| K-10 | 0029, à tester | 20 % du coût estimé de chaque vague de ce dépôt vont aux fiches de processus. | aucun | règle écrite (tranché le 2026-12-08) |
| K-11 | 0030 | Une skill architecte, appelée par chantier et construire-ecran avant le premier fichier. | 0030 : écran bloqué à 102 530 octets, découpage après coup | skill |
| K-12 | 0030 | ./verifier avertit à 80 % d'un plafond et renvoie à la skill architecte. | 0030 | script |
| K-13 | 0031, point 1 | Un squelette qui marche de bout en bout, avec sa CI, avant toute fonction. | 0031 : historique du projet A | règle écrite |
| K-14 | 0031, point 2 | Des niveaux de vérification, chacun avec un budget de durée écrit et mesuré. | 0028 : 482 s pour un délai de 480 s | script |
| K-15 | 0031, point 3 | La pyramide des tests, tests unitaires indépendants de l'horloge, du réseau et de la charge. | 0027, second incident : 15 tests en délai sous charge | règle écrite |
| K-16 | 0031, point 4 | main protégée par la CI, pas par le poste. | 0028 | script |
| K-17 | 0031, point 5 | La carte de structure de la skill architecte, un budget par bloc. | 0030 | skill |
| K-18 | 0031, point 6 | Outils existants plutôt que contrôles maison ; un contrôle maison est lui-même testé. | 0028 : auto-tests lents du vérifieur | règle écrite |
| K-19 | 0031, point 7 | Le parallèle prévu d'emblée : worktree, ports et dossiers temporaires par session ; une suite lourde à la fois. | 0027 | script (verrou, 0018 b) |
| K-20 | 0031, point 8 | Chaque règle de méthode porte un déclencheur de révision ; pas de règle avant le deuxième cas réel. | aucun | règle écrite |
| K-21 | 0031, point 9 | L'amélioration continue branchée dès le départ. | aucun | règle écrite |
| K-22 | 0027, troisième incident | Mettre en pause, c'est arrêter les agents en cours et pas seulement leurs processus ; reprendre, c'est d'abord demander à l'autre session si elle a fini. | 0027, troisième incident : pause sans effet, envoi de main refusé | règle écrite (en attendant le verrou de 0018 b) ; sortie sans objet le 2026-12-08, le verrou du poste la remplace (registre/0033) |
