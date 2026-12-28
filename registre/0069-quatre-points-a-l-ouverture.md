# 0069 — Quatre points à l'ouverture d'un projet

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `en cours` | 400 | | `claude-opus-5-6` |

Méthode : texte seul

Réservé par registre/0067 (« Chantiers »), lancé le 2026-12-28 à la demande de l'auteur. Mené en session à part, branche
`chantier/0069`, à côté de 0080, qui se fusionne avant.

## Constat

Tous viennent du projet C, outil personnel mené en une session (registre/0064, 0067) :

1. Dépôt distant absent à l'ouverture : cinq fusions sans CI. Son absence était notée dans la passation ; personne n'a
   redemandé sa création. Échec E-123.
2. Incréments rangés par domaine technique ; l'auteur a changé l'ordre à l'incrément 3 pour se servir de l'outil plus tôt. E-124.
3. Un critère que seul l'auteur pouvait jouer lui a été dit au moment de fusionner. E-124.
4. Une sonde non filtrée a laissé les noms d'auteurs de 100 commentaires dans l'historique de l'outil de l'agent, leur
   exclusion étant décidée. E-99.

Fait qui décide des lieux : le projet C n'a jamais appelé la skill chantier (registre/0064). Une règle posée là n'y aurait
pas été lue. Il avait `CLAUDE.md`, chargé à chaque session, et `SUJETS.md`.

## Déjà couvert ?

| Point | Règle proche | Verdict |
|---|---|---|
| 1 | ouverture-projet, 6.2 : la création se demande à l'ouverture, sinon « À savoir » de la passation. Skill chantier, « Envoi et CI » : aucune distante, « sans objet ». Crochet de fusion : avertit que la CI n'est pas lue | rien ne la repose : à compléter |
| 2 | README, jour 0, étape 6 : le circuit complet, une vraie donnée et une vraie sortie. Prouve que ça tourne, pas que l'outil sert. `modele/SPEC.md` : aucun ordre | à compléter |
| 3 | skill chantier, étape 4 : la spec validée porte ses critères, sans dire qui les joue | à compléter |
| 4 | `global/CLAUDE.md`, « Secrets et données » : données de personnes absentes des sorties qui n'en ont pas besoin. Vaut déjà pour une sonde, et existait avant E-99 (`git log -S`, dd224f4) ; ne nomme ni la sonde, ni les traces de l'agent, et ce fichier est à 400 mots pour 400 | à préciser dans le sujet « données » |

Aucun point ne sort.

## Discipline (entrer)

1. **Échecs** : E-99, E-123, E-124, vécus, un seul projet. Tout entre « à l'essai ».
2. **Plus léger** : point 1, un message du crochet de fusion est possible, mais c'est un chantier de code pour un rappel que
   la carte des sujets sait déjà faire ; proposé au questionnaire. Points 2 à 4 : aucun script ne juge qu'un incrément sert,
   qu'un critère demande une main humaine, ou qu'un champ nomme une personne.
3. **Pour qui** : un auteur seul, sans session maître ni skill chantier. Lieu : la carte des sujets pour ce qui se décide une
   fois, le socle pour ce qui revient à chaque incrément.
4. **Un seul endroit** : chaque règle a le sien ; la carte s'appuie sur la règle « Cadrage » de `modele/CLAUDE.md`, inchangée.
5. **Forme** : impérative, positive.

Budget : `modele/CLAUDE.md` 276 mots avant, 400 au plus (`wc -w`).

## Estimation

`python modele/outils/cout_chantier.py --ecart registre`, méthode « texte seul » : écart médian ×0,98 ; médianes session 269,
spec 117, revue par tour 94, tours 1.

- session : 220, quatre retouches courtes ;
- spec : 90, la seule relecture ;
- revue : 90, un tour ;
- tests, code, corrections, essai, autre : 0.

Somme : 400. Étapes 5 et 6 sautées (texte seul) : la garde, les versions des skills et les tests de `prochain_sujet.py` les remplacent.
Architecte : sans objet, aucun code. Pas de backlog ici.
État de référence : CI 52348416149, verte sur f443cbb.

## Spec

1. **Dépôt distant**, `modele/SUJETS.md` :
   - événement reconnu « première fusion », après « premier fichier de code » ;
   - sujet, après « tests » : `| dépôt distant et CI | premier fichier de code | première fusion | ouvert | |`.

   Lu à ce moment par la règle « Cadrage » de `modele/CLAUDE.md`, toujours chargée : avant une tâche qui franchit le butoir
   d'un sujet ouvert, s'arrêter et poser la question. Et avant, par la ligne « Prochain sujet dû ».

   Skill ouverture-projet, 4.2, une puce : « dépôt distant et CI » (à l'essai) : `tranché` si le dépôt distant existe, colonne
   « où » : le workflow de CI. Sinon `ouvert`, même si sa création est remise à plus tard à l'étape 6 ; `sans objet` seulement si
   l'utilisateur dit que le projet n'en aura jamais.
2. **Premier incrément**, `modele/SUJETS.md` : le sujet « besoin » devient « besoin (premier incrément utilisable compris) ».
   `modele/SPEC.md`, section nouvelle entre « Critères d'acceptation » et « Questions ouvertes » :
   ```
   ## Incréments
   1. <Le premier qui rend l'outil utilisable : ce que l'auteur fera vraiment avec. C'est lui qui le choisit.>
   2. <Les suivants, dans l'ordre où ils servent, pas par domaine technique.>
   ```
3. **Critère à jouer par l'humain**, `modele/CLAUDE.md`, section « Preuve » : « Quand tu présentes une spec ou un incrément,
   avant le code, dis quels critères seul l'humain peut jouer, et le geste attendu. »
4. **Sondes**, `modele/SUJETS.md` : le sujet « données » devient « données (champs écartés, filtrés avant affichage dès la
   première sonde ; copies, traces de l'outil de l'agent comprises) ».
5. **Autour** : ouverture-projet 2.5 ; CHANGELOG ; action `M69-1` et ses lignes de fichiers dans `guide/migration.md` ;
   `M69-1` à la ligne « Migrations comprises à la copie » ; E-99 complétée, E-123 et E-124 ajoutées.

Hors périmètre : étapes 6.2 et 6.3 d'ouverture-projet (0080 y travaille), skill chantier, `global/CLAUDE.md`, crochets.

### Critères

- C1 : `python modele/outils/prochain_sujet.py`, sur une copie du gabarit à l'ouverture datée, rend « besoin » ; besoin,
  données, vocabulaire, tests et les sujets dus avant le code tranchés et « premier fichier de code » atteint, il rend « dépôt
  distant et CI, butoir première fusion ». Aucun signal hors la date du gabarit.
- C2 : `python -m unittest outils/test_prochain_sujet.py outils/test_migrations.py` passe.
- C3 : `modele/CLAUDE.md` à 400 mots au plus ; versions des skills et garde de publication acceptées.
- C4 : chaque règle n'est écrite qu'à un endroit ; l'étape 6 d'ouverture-projet est inchangée.

## Mesure

À la prochaine ouverture de projet, puis à la suivante : fusions faites avant que la question du dépôt distant soit reposée
(attendu : 0) ; incrément à partir duquel l'auteur se sert de l'outil (attendu : le premier) ; critères à jouer par l'humain
découverts à la fusion (attendu : 0) ; champs écartés trouvés dans les traces de l'agent (attendu : 0).
