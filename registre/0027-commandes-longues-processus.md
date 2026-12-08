# 0027 — Commandes longues et arrêt des processus

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `global` | `en cours` | 30 | | `claude-opus-5-5` |

Leçon du projet A, incident du 2026-12-07, transmise le même jour. Nature `defaut` : la
convention n'a pas de nature « leçon », un défaut du modèle en tient lieu. Numéro réservé par la
session maître de ce dépôt. Écart médian non calculable : aucun chantier clos chiffré.

## Constat

Chiffres relevés par le projet A.

1. Au projet A, `git push origin main` déclenche `pre-push`, qui joue `./verifier` complet,
   Playwright compris : 473,5 s mesurées sur la fusion du même soir, environ 8 minutes.
2. La session maître a lancé l'envoi au premier plan, avec le délai maximal de l'outil
   (10 minutes). L'outil a coupé et rendu « code 1 », pendant que git et son `./verifier`
   continuaient hors de sa vue.
3. Elle a pris ce code pour un échec et relancé un second envoi, sans relire `origin/main` ni
   chercher un `git push` encore vivant : deux envois de main, chacun avec sa vérification
   complète, en même temps.
4. Pour les arrêter, elle a ciblé le motif « push origin main », puis, comme il en restait un,
   le motif « push » : elle a coupé un `git push -u origin <branche>` d'une autre session du même
   poste. Un `./verifier` orphelin a continué de tourner.
5. Le mode automatique a refusé l'arrêt suivant ; l'utilisateur a fini à la main.

Causes : un code de retour de l'outil lu comme celui de la commande ; une relance sans relire
l'état ; un arrêt par motif au lieu des numéros de processus connus, sur un poste où plusieurs
sessions lancent des vérifications et des envois en même temps.

La leçon n'était écrite que dans la passation et le journal de méthode du projet A, et dans la
mémoire d'une session : aucune session d'un autre projet ne la voyait.

### Second incident, même soir (vers 23 h 45)

Un sous-agent de revue de ce dépôt (chantier 0018 (a)) a lancé six suites de test en parallèle
dans des copies d'essai. Pendant ce temps, l'envoi de main du projet A jouait `./verifier`
complet : 15 tests arrêtés chacun vers 480 s par leur délai, envoi refusé. Les mêmes tests
étaient passés à 0 échec une heure plus tôt, sur un poste calme. Rien de cassé : la charge.

- Le verrou de `./verifier` du projet A (dans le dossier commun git) ne couvre qu'un dépôt :
  deux projets, ou les copies d'essai d'un même projet, ne se voient pas. Un verrou par poste
  pour les vérifications lourdes relève de registre/0018 (Ab).
- Les délais des tests lourds supposent un poste calme : sous charge, ils tombent en faux
  échecs. Délais proportionnels ou relevés sous charge : à trancher avec Ab.
- Le banc qui lance N suites en parallèle doit se limiter et prévenir avant de démarrer.

### Troisième incident, nuit du 2026-12-07 au 2026-12-08 : la pause sans effet

Constat majeur du projet A, transmis le 2026-12-08 : l'auteur a demandé trois fois à ce dépôt
de mettre en pause ses suites pour laisser l'envoi de main du projet A finir ; selon le projet
A, elles ont repris vers 00 h 20, pendant son envoi de 00 h 24, refusé (registre/0028).

Ce que montre la session de ce dépôt :

- À 00 h 11, la session a arrêté par son numéro la suite en cours (`tester_crochets.sh`), mais
  pas l'agent qui l'avait lancée. Cet agent, toujours vivant, a ensuite lancé une autre suite
  (`tester_verifier.sh`, d'après son rapport) : la pause ne tenait pas.
- La reprise était programmée à heure fixe (00 h 43), avec pour seule condition un poste calme
  (charge du processeur relevée à 4 %), sans demander au projet A s'il avait fini.

Causes : une pause qui arrête les processus et pas les agents qui les lancent ; une reprise à
l'heure plutôt qu'à la fin de l'autre travail ; une coordination entre sessions par messages
relayés à la main, que rien ne fait respecter.

- Correctif de mécanisme : le verrou par poste de registre/0018, partie (b) ; une session qui
  attend le verrou n'a pas besoin qu'on lui demande une pause.
- En attendant : mettre en pause, c'est arrêter les agents en cours, pas seulement leurs
  processus ; reprendre, c'est d'abord demander à l'autre session (ou à l'auteur) si elle a
  fini. Candidat à la discipline d'entrée des règles (session « tour de contrôle ») avant
  d'entrer dans un `CLAUDE.md`.

## Règles proches

- Skill `chantier`, étape 9 : « Jamais de tube sur la sortie d'un commit ou d'une fusion ». À
  compléter, pas à doubler.
- registre/0009, B1 et Ab : une suite complète à la fois, en arrière-plan. Elle vise la
  vérification, pas l'envoi ni l'arrêt des processus.
- registre/0018, Ak : la CI seule juge de la suite complète, `pre-push` léger hors de la branche
  principale (partie (a), en cours). Elle raccourcit l'envoi d'une branche, pas celui de la
  branche principale, qui reste complet.

## À faire

Texte et emplacement à faire valider par l'auteur, puis : `global/CLAUDE.md`, `modele/CLAUDE.md`,
skills `passation` (section 2, point 3) et `chantier` (étape 9), versions des skills,
`guide/migration.md`, CHANGELOG.

## À tester

- Attendu : aucun envoi relancé sur un délai d'outil dépassé ; aucun processus d'une autre
  session arrêté.
- Mesure : à la passation de vague, les envois relancés et les arrêts de processus de la vague,
  relevés dans la ligne « Mesures » (fiche 0014).

## Fait

- 2026-12-07 : section « Commandes longues » dans `global/CLAUDE.md` et `modele/CLAUDE.md` ; skill
  passation 4.8 (section 2, point 3) et skill chantier 1.2 (étape 9) ; `guide/migration.md` et
  CHANGELOG. Reste la mesure, et le report de la section dans le `CLAUDE.md` global du poste.

## Tranché

- 2026-12-07, l'auteur du dépôt : « Partout » : `global/CLAUDE.md`, `modele/CLAUDE.md` et une ligne
  dans chacune des skills passation et chantier ; les textes proposés, « Validés ».
- 2026-12-07, l'auteur du dépôt, après le second incident : « prévenir avant de lancer une
  batterie de suites en parallèle sur ce poste, et l'inscrire avec la règle sur les commandes
  longues ». Troisième ligne de la section, et une phrase dans les garde-fous de la skill
  chantier (prompt de chaque sous-agent).
