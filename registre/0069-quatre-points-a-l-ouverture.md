# 0069 — Quatre points à l'ouverture d'un projet

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `clos 2026-12-28` | 400 | 345 | `claude-opus-5-6` |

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
| 4 | `global/CLAUDE.md`, « Secrets et données » : données de personnes absentes des sorties qui n'en ont pas besoin. Vaut déjà pour une sonde, et existait avant E-99 (`git log -S`, dd224f4) ; ne nomme ni la sonde, ni les traces de l'agent, et ce fichier est à 400 mots pour 400 | à préciser dans `modele/CLAUDE.md` et le sujet « données » |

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

Spec relue par un sous-agent neuf : 11 points, dont 3 bloquants, tous repris.

1. **Dépôt distant**, `modele/SUJETS.md` :
   - événement reconnu « première fusion », après « premier fichier de code » ;
   - sujet, après « tests » : `| dépôt distant et CI | premier fichier de code | première fusion | ouvert | |`.

   Lu à ce moment par la règle « Cadrage » de `modele/CLAUDE.md`, chargée à chaque session : avant une tâche qui franchit le
   butoir d'un sujet ouvert, s'arrêter et poser la question. Son exemple se complète : « le premier fichier de code franchit
   celui de « structure du code et contrats », la première fusion celui de « dépôt distant et CI » ». Lu aussi avant, par la
   ligne « Prochain sujet dû ».

   Skill ouverture-projet :
   - étape 4.2, une puce : « dépôt distant et CI » (à l'essai) : `tranché` à la première CI verte, colonne « où » : le workflow
     de CI ; verte à l'étape 6 : passer alors le sujet à `tranché` et recalculer la ligne de l'étape 5.2. Sinon `ouvert`, même
     création remise à plus tard. `sans objet` seulement si l'utilisateur dit que le projet n'aura pas de dépôt distant ;
   - étape 3.2, puce `SUJETS.md` existant : les événements reconnus qui manquent s'ajoutent aussi, à leur place.
2. **Premier incrément**, `modele/SUJETS.md` : le sujet « besoin » devient « besoin (premier incrément utilisable compris) ».
   `modele/SPEC.md`, section nouvelle entre « Critères d'acceptation » et « Questions ouvertes » :
   ```
   ## Incréments
   1. <Le premier qui rend l'outil utilisable : ce que l'auteur fera vraiment avec. C'est lui qui le choisit.>
   2. <Les suivants, dans l'ordre où ils servent, pas par domaine technique.>
   ```
   Skill ouverture-projet, 4.2, une puce : « besoin » (à l'essai) : `ouvert` tant que l'utilisateur n'a pas choisi le premier
   incrément qui rend l'outil utilisable, même besoin déjà écrit ailleurs.
3. **Critère à jouer par l'humain**, `modele/CLAUDE.md`, « Preuve » : « Quand tu présentes une spec ou un incrément, avant le
   code, dis quels critères seul l'humain peut jouer, et le geste attendu. » `modele/SPEC.md`, critère type : « vérifiable par
   un test, par ./verifier ou par un geste de l'humain, nommé ».
4. **Sondes**, `modele/CLAUDE.md`, « Preuve » : « Première lecture d'une API ou d'une source : affiche les noms des champs, et
   les valeurs des seuls champs retenus au sujet « données ». Les traces de l'outil de l'agent sont une copie des données. » `modele/SUJETS.md` : le sujet devient
   « données (champs écartés, copies et leurs traces compris) ».
5. **Autour** : skill ouverture-projet, version 2.5 (2.4 est à 0080) ; CHANGELOG ; action `M69-1` et ses lignes de fichiers
   dans `guide/migration.md` ; `M69-1` à la ligne « Migrations comprises à la copie » ; E-99 complétée, E-123 et E-124 ajoutées.

La mention « à l'essai » se porte dans la skill, le CHANGELOG, le guide de migration et cette fiche ; pas dans les gabarits copiés.

Hors périmètre : étape 6 d'ouverture-projet (0080 y travaille), skill chantier, `global/CLAUDE.md`, crochets.

### Critères

- C1 : `python modele/outils/prochain_sujet.py`, sur une copie du gabarit, « ouverture » datée, rend « besoin » ; « SPEC validée »
  et « premier fichier de code » datés, les sujets au butoir antérieur tranchés, il rend « dépôt distant et CI, butoir première
  fusion ». Aucun signal.
- C2 : `python -m unittest outils/test_prochain_sujet.py outils/test_migrations.py` passe.
- C3 : `modele/CLAUDE.md` à 400 mots au plus ; versions des skills et garde de publication acceptées.
- C4 : `git diff main -- global/skills/ouverture-projet/SKILL.md` ne touche pas l'étape 6 ; `git grep -nE "seul l'humain peut
  jouer|Première lecture d'une API" -- modele global` rend une ligne par règle.

## Tranché

- 2026-12-28, l'auteur du dépôt, au questionnaire de cette fiche, « Question par question » : rappel du dépôt absent, « La carte
  des sujets », sans message du crochet ; premier incrément, « Avant de valider la spec » ; les deux règles, « Lu à chaque
  session ». La spec est donc validée telle quelle.
- Précisé à l'écriture, par la session : une sonde affiche les noms des champs ; sinon, sujet « données » pas encore tranché, aucun
  champ ne serait affichable.

## Revue

| Tour | Verdict | Nature | Défauts |
|---|---|---|---|
| 1 | PASSE | complet, `git diff f443cbb b343f83` contre la spec | 0 ; quatre remarques mineures, reprises |

C1 à C4 rejoués par le relecteur. Le contrôle des versions refuse 2.3 → 2.5 jusqu'à l'intégration de 0080, qui porte 2.4.

## Mesure

À la prochaine ouverture de projet, puis à la suivante : fusions faites avant que la question du dépôt distant soit reposée
(attendu : 0) ; incrément à partir duquel l'auteur se sert de l'outil (attendu : le premier) ; critères à jouer par l'humain
découverts à la fusion (attendu : 0) ; champs écartés trouvés dans les traces de l'agent (attendu : 0).

## Clôture

`python -I modele/outils/cout_chantier.py --branche chantier/0069`, relevé avant le commit de clôture (l'intégration de `main`,
l'envoi et la CI n'y sont pas) :

```
total : 345 (344853 tokens : entrée, création de cache, sortie)
cache : 3355 (3354661 tokens lus en cache, hors total)
contexte le plus long : 232 (232234 tokens), session
rôles :
  session : 202 (201528)
  spec : 73 (72804)
  revue : 71 (70521)
reprise : 0 %, aucune revue NE PASSE PAS
prix (table du 2026-12-26) :
  claude-opus-5-6 : 3,43 $
```

| Rôle | Estimé | Réel |
|---|---|---|
| session | 220 | 202 |
| spec | 90 | 73 |
| revue | 90 | 71 |

345 / 400 = ×0,86. Écart médian « texte seul », celui-ci compris : ×0,98. Remontées de modèle : aucune, un seul modèle. `modele/CLAUDE.md` : 276 mots avant, 347 après (`wc -w`).

## Reste

- La mesure ci-dessus, aux deux prochaines ouvertures de projet.
- Un rappel par le crochet de fusion, écarté pour l'instant : à reprendre si la carte des sujets ne suffit pas.
