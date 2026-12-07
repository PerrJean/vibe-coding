# 0021 — Application de 0009 : coordination des sessions parallèles

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `guide` | `en cours` | 60 | | `claude-opus-5-5` |

Groupe : consigne de session maître. Fiche d'application de registre/0009, section 4 (déjà en
attente avant la note du projet A du 2026-12-07), plus la leçon 8 de cette note. Selon la réponse
7a de 0009 : une section du guide (partie G) porte les règles ; la skill `chantier` en garde deux
lignes (A1, B2, fiche 0012). A5 et A16 passent à la fiche 0017.

## Leçons à trier, général ou particulier

| leçon | règle |
|---|---|
| A4 | la session maître réserve les numéros du registre dans la consigne de chaque session |
| A17 | une session à part ne s'adresse à la session maître que pour « prêt », une question, un blocage ou une pièce commune |
| A18 | une section « À décider » en tête de `PASSATION.md`, tenue par la seule session maître, posée en un questionnaire en fin de vague |
| Ag, amendé | passation de vague « main rendue » avec le numéro de la CI en cours ; la suivante lit ce résultat et répare un rouge avant toute fusion |
| Ah, suite | le brief d'une session à part nomme les pièces communes probables, avec l'accord déjà donné |
| Ai, réponse 6a | le nombre de sessions qui codent se fixe sur la mémoire libre au lancement |
| Aj | `verification-prealable` : mémoire libre, verrou tenu, dépendances absentes |
| A11, A19 | avant une absence, une file de tâches validée, lancée d'avance ; rien d'irréversible pendant l'absence |
| A9 | l'identité visuelle se traite avant le premier écran codé (`modele/SUJETS.md`) |
| Note du 2026-12-07, leçon 8 | la consigne d'une session à part nomme les sessions sœurs dont elle dépend et la question à leur poser en premier |

Ag et A18 touchent aussi `global/skills/passation/SKILL.md` ; Aj touche
`global/skills/verification-prealable/SKILL.md`.

## À tester

- Attendu : aucun numéro en double, moins de cinq messages par session à part, toutes les
  questions d'une vague tranchées en une séance, aucune fusion sur une main rouge.
- Mesure : relevées à la passation de vague (fiche 0014).
- Essai : le projet A.

## Reste

- Fait le 2026-12-07 : guide, partie D, section « Sessions parallèles » (règles, selon la
  réponse 7a de 0009 : A4, A11 et A19, A17, A18, Ag amendé, Ah suite, Ai, A1, leçon 8) ; lexique
  (pièce commune, session à part, session maître, vague) ; A9 : ligne « identité visuelle » de
  `modele/SUJETS.md` et son pourquoi dans le guide (cadrage du design).
- A4 : `modele/registre/0000-convention.md`, « Un point = un fichier », à compléter.
- A9 : la skill `ouverture-projet` doit proposer « identité visuelle » sans objet pour un outil
  personnel et pour un outil utilisé par d'autres, et la colonne « où » à `skill cadrage-design`.
- Mesures à relever à la passation de la prochaine vague (fiche 0014).
- Retouche de deux skills globales : accord de l'auteur du dépôt avant d'écrire.
- 2026-12-07, fait : A4, convention du modèle (fusion c9c553c) ; A9, skill ouverture-projet 1.2 et Aj sauf le verrou, skill verification-prealable 1.1 (fusion 09cc66e) ; Ag amendé et A18, skill passation 4.7 (fusion 088fcea).

## Tranché

- 2026-12-07, l'auteur du dépôt, sur la fusion de la branche guide : « Oui, fusionne maintenant ;
  il faut définir des règles ». Règle écrite au guide, partie D : la session maître fusionne une
  branche dès qu'elle est prête, sauf si une autre branche ouverte touche les mêmes fichiers,
  après relecture de son diff ; elle reporte elle-même les lignes du journal des changements.
- 2026-12-07, l'auteur du dépôt : « oui, ajoute-les partout ». Fusion dans la branche principale dès
  qu'une branche est prête, sans branche de vague : `CLAUDE.md` du dépôt et du modèle, section
  « Git », et guide, partie D. Les skills (`chantier`, étape 9) suivront avec 0012.
- 2026-12-07, l'auteur du dépôt, questionnaire des retouches de skills : passation « Les quatre », verification-prealable « Dépendances et mémoire », ouverture-projet et convention « Les deux ».
- 2026-12-07, l'auteur du dépôt, sur la fiche 0047 du projet A : « Oui, s'il existe » : la passation de vague ajoute un paragraphe au journal de méthode du projet.
