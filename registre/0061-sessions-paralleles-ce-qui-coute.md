# 0061 — Sessions parallèles : ce qui coûte (casse entre branches, envoi, plafond, relance)

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `ouvert` | | | |

Réservée le 2026-12-11 dans registre/0059 (« Chantiers »), complétée le 2026-12-18 (E-100, E-101) ;
écrite le 2026-12-18, réduite à ce qui coûte, non lancée. Liens : E-91, E-94, E-100, E-101,
registre/0055, registre/0059, registre/0054.

## Pourquoi la réduire

registre/0059 réservait sous ce numéro tous les points marqués « chantier 0061 » : sept mécanismes,
de la casse entre branches au budget de mots du guide de migration. L'auteur la veut maintenant pour
ce qu'elle coûte (« 0061 me coute beaucoup en ce moment », 2026-12-18) : chaque point gardé ici a
coûté une intervention de l'auteur, une branche de réparation ou des heures d'arrêt. Les autres
attendent une fiche à part (voir « Sorti »).

## Constat

| Point | Ce qui s'est passé | Source |
|---|---|---|
| Casse entre branches | Deux branches vertes chacune cassent 33 cas une fois réunies, sans fichier commun ; arrêtées par le `pre-push` de main, réparées par une branche à part | registre/0059, constat majeur ; E-91 |
| Casse entre branches | `git merge-tree` lancé contre une main locale en retard : un conflit non prévu | registre/0059 |
| Envoi | Deux sessions à part ont refusé d'envoyer leur branche sur l'accord relayé par la session maître, alors que la règle d'envoi du projet le permettait : l'auteur a répondu dans chaque fenêtre | E-94 |
| Envoi | La session maître a fusionné sa propre branche sans l'avoir envoyée : fusion refusée, main laissée en fusion inachevée, un `git merge --abort` | registre/0059 |
| Plafond | Le 2026-12-17, six sessions du projet A ouvertes, dont trois au travail, en même temps que 0068 : 25 minutes d'attente du verrou, puis la limite d'usage ; 367 minutes de CI au projet A dans la journée | E-100 |
| Relance | 0068, arrêtée par la limite d'usage, n'a été relancée par personne : 13 heures d'arrêt, dont environ 10 après la réouverture annoncée | E-101 |

Cause commune : chaque session, maître ou à part, ne voit que son chantier et son projet. Aucune règle
ne dit qui rejoue les tests après une fusion voisine, qui peut envoyer, combien de sessions tournent sur
le poste, ni qui reprend une session arrêtée.

## À faire

Skill chantier (sections « Session à part » et étape 9), `modele/SESSIONS_PARALLELES.md`,
`global/CLAUDE.md` (« Git », « Avant d'agir »), guide de migration, CHANGELOG. Chaque règle nouvelle
entre « à l'essai » selon `DISCIPLINE-DES-REGLES.md`.

1. **Casse entre branches.** Après chaque fusion dans la branche principale, toute branche ouverte
   l'intègre et rejoue sa vérification avant son « prêt », mêmes fichiers ou non (aujourd'hui : mêmes
   fichiers seulement). Un « prêt » déjà donné se redit. L'essai de fusion se fait contre
   `origin/<principale>` à jour. Un test qui compare à une sortie de référence nomme les fichiers qu'il
   lit.
2. **Envoi.** Sous la règle d'envoi du projet, l'envoi de la seule branche d'une session à part vaut
   demande durable : la règle globale « rien n'est envoyé sans ma demande » (G-17) le dit, pour qu'aucun
   relais de l'auteur ne soit plus nécessaire. La session maître envoie sa propre branche et attend sa
   CI avant de la fusionner.
3. **Plafond de sessions sur le poste.** Avant de lancer une session à part, la session maître compte
   les sessions au travail sur le poste, tous projets confondus ; au plafond, elle attend une fin au lieu
   d'en lancer une autre, et le dit. Valeur du plafond et lieu de la règle : au questionnaire.
4. **Relance après la limite d'usage.** Quand une session à part s'arrête sur la limite, la session
   maître note l'heure de réouverture annoncée et la relance à cette heure, par un réveil programmé,
   sans attendre l'auteur. Session maître arrêtée elle aussi : la passation porte l'heure et la commande
   de relance.

Quatre mécanismes, plus de deux : le découpage en fiches se propose au questionnaire du chantier (skill
chantier, étape 1, « Découper »). Recommandé : garder 0061 entière, l'auteur voulant mesurer le lot.

## Lancement

Lancée le 2026-12-18 par la session maître, en session à part, skill chantier 1.13, branche
`chantier/0061` (worktree du harnais, branche renommée). Texte seul (« Texte seul (à l'essai) ») :
une skill sans script, `modele/SESSIONS_PARALLELES.md`, `global/CLAUDE.md`, guide de migration,
`ECHECS.md` et CHANGELOG ; menée en session à part sur consigne de la session maître, qui prime sur
la voie du texte seul.

Estimation brute, sans l'écart médian : 570, point par point : casse entre branches 120, envoi 70,
plafond 90, relance 90, guide de migration, CHANGELOG et `ECHECS.md` 50, essai des outils de
l'application 30, relecture de la spec 60, revue 60 (comparable : registre/0065, 346 pour un seul
mécanisme, essai compris, E-102). Écart médian pour mémoire, `python -I modele/outils/cout_chantier.py
--ecart registre` (2026-12-18) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0049, clos 2026-12-09 : cout_estime 555, cout_reel 1613, ×2,91
  0056, clos 2026-12-10 : cout_estime 60, cout_reel 306, ×5,10
  0060, clos 2026-12-17 : cout_estime 978, cout_reel 1169, ×1,20
  0062, clos 2026-12-17 : cout_estime 1685, cout_reel 1328, ×0,79
  0068, clos 2026-12-18 : cout_estime 702, cout_reel 2271, ×3,24
médiane : ×2,91
```

Étapes 5 et 6 sautées (texte seul) ; à leur place, la garde, le contrôle des versions des skills et
le compte des mots. Idées du backlog : ce dépôt n'en tient pas ; aucune ligne « remplacer » ne touche
les fichiers du chantier. Architecte : non requis (aucun code).

État de référence : `python .githooks/garde_publication.py --disque` sort en 0 sans message ;
`python outils/controler_versions_skills.py` : « aucune skill modifiée, accepté » ; `wc -w` :
`global/CLAUDE.md` 400, `modele/CLAUDE.md` 370, `CLAUDE.md` 901, `modele/SESSIONS_PARALLELES.md` 136.

## Essai des outils de l'application

Le plafond et la relance supposent que la session maître lise l'état des sessions et l'heure de
réouverture. Relevé le 2026-12-18 vers 10 h 47 (UTC), depuis cette session :
- la liste des sessions de l'application rend les sessions de tous les projets du poste, chacune
  avec son état (`working`, `unread`, `idle`, `needs_input`, `failed`) : 3 autres sessions, dont 1
  au travail, un chantier du projet A ; avec celle-ci, 2 au travail sur le poste ;
- l'outil d'usage de l'application rend la limite de 5 heures, son taux (35 %) et son heure de
  réouverture (11 h 30 UTC) ;
- un réveil programmé de l'application existe, propre à la session qui le crée, et ne part que si
  elle est inactive.

Une session arrêtée par la limite ne peut rien faire avant la réouverture, et la session maître, sur
le même compte, est arrêtée elle aussi : un réveil posé seulement à l'arrêt risque de ne jamais être
posé.

## Discipline (entrer)

Quatre règles, chacune « à l'essai ».

| | Casse entre branches | Envoi | Plafond | Relance |
|---|---|---|---|---|
| 1. Échec | E-91 (vécu, projet A, une branche de réparation), registre/0059 (merge-tree contre une main en retard) | E-94 (vécu, projet A, deux fois) | E-100 (vécu, ce dépôt et projet A) | E-101 (vécu, ce dépôt, 13 heures) |
| 2. Plus léger | La CI d'une branche ne voit pas les fusions voisines ; un crochet ne sait pas quelles branches sont ouvertes : règle | Une permission ne distingue pas une demande durable : règle | Aucun réglage ne plafonne les sessions de l'application : règle, appliquée par la session maître avec la liste des sessions | Pas de relance automatique dans l'application : règle, appliquée par un réveil programmé |
| 3. Pour qui | sessions parallèles | sessions parallèles, poste | sessions parallèles, tous projets | sessions parallèles, sans surveillance |
| 4. Un seul endroit | CH-40 et la puce « Côté session maître » de la skill chantier, `modele/SESSIONS_PARALLELES.md` (même règle, déjà en deux lieux), complétées | G-17 complétée | une puce nouvelle, à côté de CH-41 | une puce nouvelle, à côté de CH-41 |
| 5. Forme | impératif | impératif | impératif | impératif |

Budget : `global/CLAUDE.md` est à 400 mots ; G-17 complétée y ajoute 6 mots, repris par trois
reformulations sans changement de sens (spec, point 4).

## Spec

Écrite par la session à partir de la fiche et de la consigne, avec l'option recommandée de chaque
question du questionnaire ; une autre réponse change le point qu'elle nomme.

1. **Skill chantier, section « Session à part », puce « À la fin »** : « intégrer la branche
   principale (`git merge --no-ff <principale>`) » devient « intégrer la branche principale distante
   à jour (`git fetch`, puis `git merge --no-ff origin/<principale>`), puis rejouer la vérification
   de son niveau et les tests du chantier ». Une phrase s'ajoute : « Tout essai de fusion
   (`git merge-tree`) se fait contre `origin/<principale>` à jour. »
2. **Même section, puce « Côté session maître »** : « dire aux sessions ouvertes dont la branche
   touche les mêmes fichiers d'intégrer la branche principale avant leur « prêt », ou de le redire »
   devient « dire à chaque session à part ouverte, mêmes fichiers ou non, d'intégrer la branche
   principale et de rejouer sa vérification avant son « prêt », ou de le redire s'il est déjà
   donné ». S'ajoute : « Sa propre branche suit la même voie : envoyée, CI verte, puis fusionnée. »
3. **Même section, deux puces nouvelles, côté session maître, « (à l'essai) »** :
   - **Plafond** : avant de lancer une session à part, compter par la liste des sessions de
     l'application les sessions au travail sur le poste, tous projets confondus, celle-ci comprise.
     À 3 ou plus, n'en lancer aucune : attendre qu'une finisse, et le dire à l'utilisateur. Une
     session dont l'état ne se lit pas compte comme au travail. Sans liste des sessions : le dire, et
     demander à l'utilisateur avant de lancer.
   - **Relance** : tant qu'une session à part est ouverte, garder un réveil programmé récurrent,
     environ toutes les heures. À chaque réveil, et à toute reprise après la limite d'usage, relancer
     d'abord, par un message, chaque session à part arrêtée par la limite ; le réveil s'efface quand
     plus aucune n'est ouverte. Sans réveil programmé : dire à l'utilisateur l'heure de réouverture
     (outil d'usage de l'application) et les sessions à relancer.
4. **`global/CLAUDE.md`**, section Git, G-17 : « Rien n'est envoyé au dépôt distant sans ma
   demande. » devient « Rien n'est envoyé au dépôt distant sans ma demande ou la règle d'envoi du
   projet. ». Pour rester à 400 mots : « L'agent ne devine rien de cette section. Une valeur absente
   se demande, puis se propose ici. » devient « Rien ne s'y devine : une valeur absente se demande,
   puis se propose ici. » ; « Avant de me poser une question, cherche » devient « Avant de me
   questionner, cherche » ; « par leur numéro noté » devient « par leur numéro ».
5. **`modele/SESSIONS_PARALLELES.md`** : la première puce garde la fusion au fil de l'eau ; son
   exception devient « Après chaque fusion, toute autre branche ouverte, mêmes fichiers ou non,
   intègre la branche principale distante à jour et rejoue sa vérification avant de dire « prêt »,
   ou le redit. Deux branches sur les mêmes fichiers : fusionne d'abord celle dont l'autre
   dépend. » La deuxième puce : « chaque branche, celle de la session maître comprise, va dans la
   branche principale par la voie normale (envoyée, CI verte, git merge --no-ff) ». Tampon de
   version inchangé (il change à la publication).
6. **`CLAUDE.md` de ce dépôt**, section Git : les deux puces de la session maître suivent le
   point 5, mot pour mot.
7. **Skill chantier, étape 5** : une phrase « (à l'essai) » : « Un test qui compare à une sortie de
   référence nomme dans son code les fichiers qu'il lit. »
8. **Version** : skill chantier 1.13 → 1.14.
9. **`guide/migration.md`**, section à paraître : une ligne `SESSIONS_PARALLELES.md` au tableau et
   une action `M61-1` ; la ligne G-17 à reporter à la main dans `~/.claude/CLAUDE.md` est dite au
   CHANGELOG, comme pour 0056. **`CHANGELOG.md`**, « À paraître » : une entrée. **`ECHECS.md`** :
   la réponse retenue de E-94, E-100 et E-101 pointe registre/0061 « à l'essai ».

Hors du changement : la section « Sorti », 0054 et 0066 ; le reste de la skill chantier, mot pour
mot.

### Critères

- C1. `git diff -U0` sur la skill chantier ne touche que l'en-tête de version, l'étape 5 et la
  section « Session à part ».
- C2. La règle de casse ne dépend plus des fichiers communs, dans la skill, `SESSIONS_PARALLELES.md`
  et le `CLAUDE.md` du dépôt, et chaque intégration ou essai de fusion vise `origin/<principale>` à
  jour.
- C3. Plafond : un nombre, un compte qui comprend tous les projets et la session qui compte, une
  conduite à l'atteinte, une conduite sans outil.
- C4. Relance : tient sans que la session maître ait vu l'arrêt (réveil posé avant), et dit quoi faire
  sans réveil programmé.
- C5. `wc -w global/CLAUDE.md` rend 400 au plus.
- C6. Aucune commande ni aucun chemin propre à un système dans la skill ; aucun nom d'outil de
  l'application.
- C7. `python outils/controler_versions_skills.py` accepte (1.13 → 1.14) ; `python
  .githooks/garde_publication.py --disque` sort en 0.

## Mesure

Le lot 0061 puis 0054 (avec 0066) se mesure en entier sur la vague qui suit leurs deux fusions, pas
règle par règle (« À décider » de la passation du 2026-12-18). Pour 0061, relever :
- interventions de l'auteur pour un envoi relayé (2 dans la vague de registre/0059, 0 attendu) ;
- casses révélées par une fusion voisine, et branches de réparation (1 dans registre/0059) ;
- heures d'arrêt d'une session après la réouverture de la limite (environ 10 pour 0068, moins d'une
  attendue) ;
- sessions au travail en même temps sur le poste, au plus, contre le plafond ; minutes d'attente du
  verrou (25 pour 0068).

## Quand la lancer

Après la fusion de 0068 : 0068 touche CHANGELOG.md et `guide/migration.md`, et un seul chantier à la
fois (E-100). Avant 0054 et 0066, jamais en même temps : les deux changent la skill chantier. La skill
étant reliée à `~/.claude`, la fusion s'applique aussitôt aux projets suivis : fusionner entre deux
vagues.

## Sorti

Points de registre/0059 marqués 0061, laissés pour une fiche à part :
- budget de 400 mots pour tout `CLAUDE.md`, sortir du fichier ce qu'un contrôle applique déjà, chercher
  `CLAUDE.md, «` à la migration (guide de migration) ;
- brief d'un agent de code : toute écriture à une pièce commune passe par la session ;
- clôture de la skill chantier : relancer le calcul du backlog du projet ;
- CI raccourcie pour une branche de documents seuls, par un filtre de chemins donné aux projets ;
- `budget.mjs` de construire-ecran : vérifier le dossier servi, ou un port par session ;
- étudier `.claude/rules/` pour le modèle, sections « Code » et « Tests » de `modele/CLAUDE.md`.

## Tranché

- 2026-12-11, l'auteur, à la lecture du retour du projet A : « transmets le prompt et le chantier au
  projet A avec les consignes » ; la refacto du `CLAUDE.md` du projet A est lancée chez lui, en session
  à part, avant 0061 (registre/0059).
- 2026-12-18 : « 0061 me coute beaucoup en ce moment » ; 0061 et 0054 ensemble, la mesure par règle
  abandonnée, le lot mesuré en entier ; lot à mener « Dans une nouvelle discussion maitre qund 68 a
  fini ».
- 2026-12-18, nouvelle discussion maître : 0061 réduite proposée en premier, puis 0054 avec 0066, en
  deux chantiers à la suite ; « Oui, écris-la ».
