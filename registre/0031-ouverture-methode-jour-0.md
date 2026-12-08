# 0031 — Ouverture d'un projet : la bonne méthode dès le premier jour

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 80 | | |

Écart médian : un seul chantier clos chiffré au registre, 0025 (543 / 50 = ×10,86) ; moins de cinq,
pris tel quel. Estimation brute, point par point : point 1, 20 ; point 5, 5 ; point 6, 5 ; point 8,
10 ; point 9, 20 ; liste de contrôle, 10 ; fiche, CHANGELOG et guide, 10 : 80. Corrigée : 80 × 10,86
= 869 (`python -c "print(80*543/50)"`).

Demande de l'auteur, relayée par le projet A le 2026-12-08, à inscrire dans la skill
ouverture-projet et dans `modele/`. Au projet A, la vérification a été corrigée incident par
incident, chaque correctif l'alourdissant, au lieu d'être revue en entier au passage aux sessions
parallèles (historique : premier commit le 2026-11-26 ; `pre-push` complet le 2026-11-30 ;
sessions parallèles le 2026-12-03 ; verrou, faux Python et cinq auto-tests du vérifieur le
2026-12-04 ; main bloquée le 2026-12-08, registre/0028).

## Proposition

1. Un squelette qui marche de bout en bout, avec sa CI, avant toute fonction : au premier commit,
   la commande de vérification, une CI qui la joue, un test trivial qui passe.
2. Des niveaux de vérification, chacun avec un budget de durée écrit et mesuré : avant un commit
   (format, lint, types des fichiers changés : quelques secondes) ; avant un envoi (tests
   rapides : moins d'une minute) ; CI de la branche ou de main (suite complète, seule juge :
   quelques minutes) ; CI de nuit ou à la demande (tests lents). Un test qui dépasse le budget de
   son niveau change de niveau, signalé par une mesure avant tout blocage.
3. La pyramide des tests : beaucoup de tests unitaires indépendants de l'horloge, du réseau et
   de la charge du poste ; moins d'intégration ; très peu de bout en bout.
4. main protégée par la CI, pas par le poste : on travaille sur des branches ; une branche
   n'entre dans main que si sa CI est verte.
5. La carte de structure de la skill architecte (registre/0030), avec un budget par bloc.
6. Des outils existants plutôt que des contrôles maison (skill chercher-l-existant) ; un contrôle
   maison doit lui-même être testé, et c'est l'origine des auto-tests lents du projet A.
7. Le parallèle prévu d'emblée : un worktree, des ports et des dossiers temporaires par session ;
   une suite lourde à la fois sur le poste, par mécanisme (registre/0018, partie (b)).
8. Chaque règle de méthode porte un déclencheur de révision (sessions parallèles, CI au-delà de
   son budget, nouvel utilisateur, plafond à 80 %) ; pas de règle avant le deuxième cas réel.
9. L'amélioration continue branchée dès le départ (registre/0029) : constats dans la passation,
   journal de méthode avec son bloc structuré, inscription du projet dans la liste des projets
   lus par ce dépôt.

Les projets existants rattrapent la méthode à leur prochaine migration, avec une liste de
contrôle des points 1 à 9.

Les points 2, 3, 4 et 7 sont passés à registre/0033 (niveaux de vérification), le 2026-12-08,
par décision de l'auteur : ils s'y spécifient et s'y codent ; cette fiche garde les autres.

## Partage avec 0033

Le 2026-12-08, l'auteur a accepté de regrouper la partie vérification dans une fiche à part : les
points 2 (niveaux de vérification et leurs budgets), 3 (pyramide des tests), 4 (main protégée par
la CI) et 7 (le parallèle prévu d'emblée, une suite lourde à la fois par mécanisme) sont passés à
registre/0033 « niveaux de vérification ». Cette fiche garde les points 1, 5, 6, 8, 9 et la liste de
contrôle des projets existants, menés en session à part (branche `chantier/0031`) sur la skill
ouverture-projet et les gabarits de `modele/` qui ne touchent pas à la vérification.

## Fait (session à part, 2026-12-08)

Chaque point passe la discipline d'entrée (`DISCIPLINE-DES-REGLES.md`) : échec évité, pourquoi pas
plus léger, public, un seul endroit, forme. Toutes entrent comme `hypothèse` : leurs échecs viennent
d'un seul projet, et une règle commune demande deux projets (0032, conflit 1). Elles sont inscrites
à la demande de l'auteur (en tête de fiche) et montent après l'essai de « À tester » puis un second
projet. `modele/CLAUDE.md` n'est pas touché : il est déjà au-delà
de son budget (813 mots pour 400, sortie plus bas), une règle de plus devrait en faire sortir une.

- **Point 1, squelette de bout en bout** (K-13). Échec : E-66, vérification construite incident par
  incident au projet A. Plus léger : un gabarit de test dans `modele/` a été écarté. Il serait d'un
  seul langage ; `./verifier` refuse le commit d'un test qu'il ne peut pas lancer (essai ci-dessous :
  pytest absent, commit refusé) ; et `outils/tester_verifier.sh` compte les tests d'une copie de
  `modele/` (« 1 fichier(s) de test »), qu'un test de plus casserait. Lieu : la skill, étapes 2.1
  (lanceur vérifié avec l'environnement), 2.5 (test du squelette avec le lanceur présent), 3.2
  (adoption, même chose sans remplacer) et 6.2 (envoi accordé, CI lue jusqu'au vert ; sans dépôt
  distant, « À savoir » de `PASSATION.md` le dit). La CI elle-même existe déjà (`verifier.yml`).
  Le test ne date pas l'événement « premier fichier de code » et ne tranche pas le sujet « langage » ;
  dans un autre langage, `lister_tests` et `lancer_tests` s'adaptent dans la copie du projet ; la CI
  n'est dite verte qu'avec au moins un test lancé. Le jour 0 du README, à la main, le dit aussi.
  Public : débutant, au jour 0.
- **Point 5, carte de structure** (K-17). Échec : E-65 (0030). Lieu : un renvoi, étape 4.3 : colonne
  « où » du sujet « structure du code et contrats » : `skill architecte`, si le dépôt du modèle porte
  elle est reliée parmi les skills de l'agent (écrite par la session 0030, non fusionnée à cette date). Rien de la
  skill architecte n'est recopié.
- **Point 6, outils existants** (K-18). Échec : E-63 (auto-tests lents d'un vérifieur maison). Un
  seul endroit : `modele/CLAUDE.md` dit déjà « Avant d'écrire un utilitaire, cherche une
  bibliothèque » (M-18), doublon de CX-02 ; l'étendre aux contrôles coûterait des mots à un fichier
  déjà hors budget. Lieu : étape 4.3, colonne « où » du sujet « tests » : `skill chercher-l-existant`
  (lanceur et outils de contrôle existants avant tout contrôle écrit pour le projet), sur le modèle
  de cadrage-design. Le libellé du sujet « tests » ne change pas : un sujet renommé serait ajouté une
  seconde fois aux projets existants par l'étape 3.2. La seconde moitié du point (« un contrôle maison
  est lui-même testé ») n'entre pas comme règle : c'est le coût qui fait préférer l'existant, et le
  budget des tests est à 0033.
- **Point 8, déclencheur de révision** (K-20). Échec : E-66 (vérification non revue au passage aux
  sessions parallèles). Plus léger : le mécanisme existe, la carte des sujets (déclencheur, butoir,
  arrêt avant un butoir franchi, M-05, M-06). `modele/SUJETS.md` gagne l'événement « premières
  sessions parallèles » et le sujet « méthode revue en entier avant le parallèle (vérification et ses
  durées, crochets, CI) : écarts en constats au journal de méthode », déclencheur « premier fichier de
  code », butoir « premières sessions parallèles ». Les projets ne gardent pas de règle de méthode à
  eux (0032, tranché) : la revue produit des constats, pas des règles locales. Les autres
  déclencheurs du point : CI au-delà de son budget, à 0033 (budgets mesurés) ; plafond à 80 %, à 0030
  (K-12, avertissement de `./verifier`) ; nouvel utilisateur, voir « Reste ». La seconde moitié (« pas
  de règle avant le deuxième cas réel ») est tranchée par 0032, conflit (1) : rien à ajouter. Dans ce
  dépôt, la révision des règles est la révision mensuelle de la discipline.
- **Point 9, amélioration continue** (K-21). Échec : E-69, ajouté à `ECHECS.md` (première lecture du
  projet A : aucun bloc de vague, rien compté). Plus léger : un gabarit, `modele/JOURNAL_METHODE.md`,
  copié à l'ouverture avec les autres fichiers du modèle et fusionné en union (`.gitattributes`). Sa
  forme du bloc est une liste numérotée qui décrit les cinq puces : écrite en puces d'exemple,
  `outils/lire_projets.py` comptait un faux constat (« <majeur… 1, mineur 1 ») ; corrigée, gabarit
  plus une vague donnent « Blocs de vague ajoutés : 1 ; constats : mineur 1 ». La skill passation,
  qui ajoute un paragraphe au journal « s'il existe », le trouve désormais ; elle n'est pas modifiée.
  Inscription dans la liste des projets lus : étape 6.3 de la skill, proposée, écrite seulement avec
  accord dans `<dépôt>/outils/projets-lus.json`, locale et ignorée par git, `dernier_commit` posé au
  dernier commit de l'ouverture (`lire_projets.py` refuse une entrée sans lui ni `--depuis`). Adoption : un journal
  existant reçoit le paragraphe du bloc (étape 3.2).
- **Liste de contrôle des projets existants** : `guide/migration.md`, section « De 4.4 à la version
  suivante » : trois lignes au tableau (`JOURNAL_METHODE.md`, `.gitattributes`, `SUJETS.md`) et une
  liste de contrôle de quatre puces (test et CI verte, sujet « tests », sujet « structure », journal
  et inscription). Les points 2, 3, 4 et 7 y entreront avec 0033.
- Autour : `guide/outillage.md` (ligne du journal au tableau de `modele/`, paragraphe du squelette à
  « Ouvrir un projet », journal posé par le modèle) ; README, jour 0, étape 2 ; CHANGELOG, deux
  lignes ; skill en `Version 2.0`, majeure : les étapes 2 et 6 sont renumérotées et l'ouverture fait
  un test, un envoi et la lecture de la CI (règle de `outils/controler_versions_skills.py`).

Budget, recompté après les changements :

```
$ wc -w global/CLAUDE.md modele/CLAUDE.md CLAUDE.md
  713 global/CLAUDE.md
  813 modele/CLAUDE.md
  862 CLAUDE.md
 2388 total
$ grep -L 'disable-model-invocation: true' global/skills/*/SKILL.md | xargs grep -h '^description:' | wc -w
585
```

Mêmes chiffres qu'avant : aucun mot ajouté aux fichiers toujours chargés ni aux descriptions. Corps
de la skill : 1 392 mots avant, 1 754 après la revue (`wc -w`), lus seulement quand elle est appelée.

## Essais (2026-12-08, dossier jetable du scratchpad)

- Copie de `modele/` avec les nouveaux gabarits, `LISTE_INTERDITS` vidée, pytest absent du poste,
  test du squelette écrit pour node : premier commit (scripts) en 6,7 s, second (ouverture, test
  compris) en 15,1 s, « 1 fichier(s) de test », « pass 1 », « 0 échec(s), 0 avertissement(s) »
  (`time git commit`, sortie des crochets). Titres en double du journal en union : aucun refus.
- Même projet, `tests/test_squelette.py` ajouté sans pytest : « No module named pytest », « 1
  échec(s) », commit refusé. D'où le lanceur vérifié avant d'écrire le test.
- Journal : gabarit puis une vague avec un bloc, `python outils/lire_projets.py --liste <liste
  jetable> --depuis <commit initial>` : « Blocs de vague ajoutés : 1 ; constats : mineur 1 ».
- Garde : `python .githooks/garde_publication.py --disque`, code 0.
- Non joué : la CI d'un projet jetable (pas de dépôt distant jetable) ; la skill de bout en bout
  dans une vraie ouverture.

## Revue

Un sous-agent neuf, qui n'a vu que le diff et la fiche d'origine, a rendu NE PASSE PAS au premier
tour, sept problèmes. Corrigés : test du squelette sans dater « premier fichier de code » ; numéro
E-67 déjà pris, passé à E-69 ; version 2.0 au lieu de 1.3 ; CI verte seulement avec un test lancé,
absence de lanceur notée, autre langage traité ; statut `hypothèse` écrit ; skill architecte
conditionnée à son lien ; doublons du gabarit du journal retirés. Mineures reprises : commande de
lecture de la CI, `dernier_commit`, niveau sans backticks, libellé du sujet raccourci, jour 0 du
README, phrase du guide sur les projets anciens. Un tour.

## À tester

- Attendu : un projet ouvert avec cette méthode n'a, à sa première vague parallèle, aucun envoi
  refusé pour un délai et aucune vérification d'envoi au-delà de son budget.
- Essai : le prochain projet ouvert.
- Essai de la skill ouverture-projet 2.0, au prochain projet ouvert (ou à la prochaine adoption).
  Mesures à relever dans cette fiche : le premier commit contient `./verifier`, un test qui passe et
  `JOURNAL_METHODE.md` (`git show --stat` des deux premiers commits) ; numéro et durée de la première
  CI, verte, et délai entre le premier commit et elle (`gh run list`) ; projet inscrit dans la liste
  des projets lus, et blocs comptés à sa première vague (`outils/lire_projets.py`) ; sujet « méthode
  revue » proposé avant la première vague parallèle. La fiche se clôt sur ces mesures.

## Reste

- Essai au prochain projet ouvert (« À tester ») : la modification de skill n'est finie qu'après
  lui ; statut `en cours` jusque-là, `cout_reel` relevé à la clôture.
- Question pour l'auteur : « nouvel utilisateur » au point 8 désigne-t-il une nouvelle personne qui
  travaille sur le projet, ou le premier utilisateur autre que l'auteur (événement qui existe déjà
  dans `SUJETS.md`) ? Dans le premier cas, un événement et un déclencheur de plus.
- Points 2, 3, 4 et 7 : registre/0033, avec leurs lignes de migration.
- Hors périmètre, vu en route : la skill passation pourrait nommer le bloc de vague quand elle ajoute
  son paragraphe au journal (aujourd'hui le gabarit le dit seul) ; M-18 et CX-02 restent en doublon,
  à fondre au dédoublonnage des `CLAUDE.md` (0032, « Reste »).
- Numéro E-69 de `ECHECS.md` pris sans réservation (E-67 et E-68 sont sur `chantier/0024`).

## Avant d'écrire

Passer par la discipline d'entrée (session « tour de contrôle ») : plusieurs points recoupent des
règles existantes (registre/0009, 0018, 0023, 0027), à fondre plutôt qu'à doubler.
