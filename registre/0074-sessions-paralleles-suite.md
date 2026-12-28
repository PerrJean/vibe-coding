# 0074 — Sessions parallèles, suite

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-28` | 595 | 583 | `claude-opus-5-6` |

Méthode : texte seul

Réservé par registre/0070 (« Chantiers »), complété par registre/0081 (chantier interrompu) et par le journal de méthode
(vagues du 2026-12-26). Suite de registre/0061. Échecs : E-100, E-107, et E-116 à E-120, inscrits ici. Mené en session à
part, sur consigne de la session maître, branche `chantier/0074`.

## Constat

| Point | Ce qui s'est passé | Source |
|---|---|---|
| Fichiers croisés | Projet A : trois chantiers sur le même fichier sans carte au lancement ; plus tard, deux chantiers ajoutent une ligne au même endroit d'une fonction du moteur, conflit invisible au premier essai de fusion | 0070 |
| Documents de la session maître | Gardés sur sa branche jusqu'à la relève : 11 commits, une vingtaine de minutes d'attente | E-107 |
| Messages | Une fusion annoncée sans être lancée, deux sessions s'attendent ; une hypothèse transmise comme un fait, deux fois ; ici, « poste surchargé » relayé à l'auteur, processeur à 10 % | 0070, journal |
| Question en double | Deux questions posées par la session à part et par la session maître | 0070 |
| Plafond de trois | Une session qui attend l'auteur occupe une place sans user la limite d'usage | 0070, « Chantiers » |
| Chantier interrompu | Invisible depuis la branche principale : sa passation reste sur sa branche | 0081 |
| Worktree retiré | L'application venait de réattribuer le dossier à une autre session ; la liste avait été lue avant, pas juste avant | journal, 2026-12-26 |

## Mesuré

Le 2026-12-28.

1. **Conflits de ce dépôt.** Les 139 fusions depuis le 2026-12-01 (`git log --merges --since=2026-12-01`), rejouées par
   `git merge-tree --write-tree` : 27 en conflit. Fichiers : `CHANGELOG.md` 21, `guide/migration.md` 6, `ECHECS.md` 5,
   `controles.yml` 4, `README.md` 2, une skill 1, une fiche 1. Les documents communs d'abord, le code presque jamais.
2. **Même rejeu avec `merge=union`**, un réglage de git qui garde les ajouts des deux côtés, sur les trois premiers : 7 en
   conflit au lieu de 27. Le contenu obtenu n'a pas été relu.
3. **Attente d'une réponse de l'auteur.** 76 questionnaires dans 44 transcriptions de ce dépôt modifiées depuis le
   2026-12-09 : médiane 2,6 minutes, 9 au-delà de 30 minutes, 6 au-delà d'une heure. Une session qui questionne repart donc
   presque toujours aussitôt.
4. **Attente du verrou, projet A**, journal des mesures du 18 au 28 décembre : 99 passages de `--fusion`, 32 ont attendu,
   médiane 243,5 s, maximum 997 s, 2,4 heures au total ; aucun délai dépassé, aucun rejeu, avec une seule place.
5. **CI de ce dépôt** : 30 dernières vertes, médiane 3,1 minutes, maximum 3,9 (`gh run list --workflow verifier-depot`).

**Absent** au cadrage : toute mesure de deux suites lourdes en même temps, faite depuis (« Essai à deux places »). Restent
non relevés, de registre/0061 : sessions au
travail au plus, heures d'arrêt après la limite, réveils partis (registre/0070).

## Discipline (entrer)

| | Consigne et fichiers | Documents par lot | Messages, questions | Plafond | Interrompu | Worktree |
|---|---|---|---|---|---|---|
| 1. Échec | E-116 | E-107 | E-117, E-118 | E-100 | E-119 | E-120 |
| 2. Plus léger | `merge=union` ôte les conflits de documents, pas ceux du code : question à part ; pour le reste, règle | aucun script ne sait qu'un lot finit | aucun | aucun réglage de l'application | lister les branches non fusionnées ne donne ni la raison ni l'état : question à part | `git worktree remove` refuse un dossier modifié, pas une autre branche |
| 3. Pour qui | sessions parallèles | sessions parallèles | sessions parallèles | sessions parallèles | tous | sessions parallèles |
| 4. Un seul endroit | skill chantier, « Session à part » | même section | même section | puce « plafond », modifiée | convention du registre pour le statut, skill chantier pour le geste | skill chantier, « Garde-fous » |
| 5. Forme | impératif | impératif | impératif | impératif | impératif | impératif |

« Vérifier un chiffre avant de le mettre dans une question » n'entre pas : c'est déjà la règle « tout chiffre cité sort
d'une commande » et, depuis registre/0084, l'étape 3 de la skill chantier.

## Estimation

`python -I modele/outils/cout_chantier.py --ecart registre`, méthode « texte seul » : écart médian ×1,30 ; médianes :
session 231, spec 95, revue par tour 92, 1 tour.

- session : 300, sept points, trois mesures, un geste à jouer ;
- spec : 110, sept points à relire ;
- tests, code : 0, sans objet ;
- revue : 185, deux tours à 92, le diff touchant neuf fichiers ;
- corrections, essai, autre : 0, comptés dans la session.

Somme : 595.

Étapes 5 et 6 sautées (texte seul) ; à leur place, la garde et le contrôle des versions des skills. Pas de backlog ; aucune
ligne « remplacer » ne vise les fichiers touchés. Architecte : non requis (aucun code).

État de référence, sur `5338cd0` : garde `--disque` code 0 ; versions des skills « aucune skill modifiée, accepté » ; CI
verifier-depot 52313957155 verte ; verifier-macos rouge, indicatif, hors du chantier.

## Spec

Validée par l'auteur le 2026-12-28, trois points changés par ses réponses (« Tranché ») : 2, 5 et 6. Toute règle nouvelle
porte « (à l'essai) ». Spec relue par un sous-agent neuf : 12 points (3 bloquants, 8 à corriger, 1 de trop), 11 repris en
entier, 1 en partie : à la reprise d'un chantier interrompu, la principale garde `interrompu` jusqu'à la clôture, porter
`en cours` coûterait une fusion de plus.

Fichiers : `global/skills/chantier/SKILL.md` (1.20 → 1.21), `global/skills/passation/SKILL.md` (4.14 → 4.15),
`modele/registre/0000-convention.md`, `guide/plus-loin.md`, `guide/outillage.md`, `guide/migration.md`, `CHANGELOG.md`,
`ECHECS.md`, cette fiche.

1. **Consigne**, skill chantier, « Session à part », puce nouvelle :
   « Côté session maître, consigne (à l'essai) : la consigne de chaque session à part nomme les fichiers prévus de son
   chantier et de chaque chantier ouvert à côté, code commun et documents compris, et l'ordre de fusion. Une même fonction
   prévue par deux chantiers : les mener l'un après l'autre, ou la confier à un seul. Une session à part dont la spec
   validée touche un fichier hors de cette liste le dit aussitôt ; refaire alors le croisement, et prévenir les seules
   sessions concernées. À chaque « prêt », rejouer l'essai de fusion entre cette branche et chaque autre branche ouverte,
   sur leurs derniers commits (`git merge-tree --write-tree <branche> <autre>` : code 0, sans conflit ; code 1 et un hash en
   première ligne, conflit ; sortie vide, essai non joué). Conflit : nommer le fichier à la session qui sera fusionnée en
   second ; elle le résout quand vient son tour d'intégrer la principale, pas avant. »
   « Envoi unique », point 1 : l'essai de fusion « contre ces mêmes références » excepte l'essai entre deux branches.
   Convention du registre : les numéros que la consigne réserve comprennent ceux du registre des échecs.
2. **Documents**, puce nouvelle : « Côté session maître, documents (à l'essai) : ce qu'elle tient et que git suit
   (passation, idées, journal, fiches) part sur une branche à part, par la voie normale. Dépôt public : à chaque lot de
   fusions, cette branche fusionnée la dernière du lot ; un lot, ce sont les branches prêtes au même moment, fusionnées à
   la suite. Dépôt privé, dont la CI consomme un quota : une fois par vague, avant de rendre la main. Rien de changé : pas
   de branche. »
3. **Messages**, puce nouvelle, pour toute session : « Messages entre sessions (à l'essai) : une action s'y dit « lancée »,
   avec le numéro ou la commande qui le montre, ou « pas lancée » ; une cause ou un chiffre, « mesuré », avec sa commande,
   ou « supposé ». Avant de relayer la cause donnée par une autre session, lire la sortie qu'elle cite ; non lue, la dire
   « supposée ». »
4. **Questions**, puce nouvelle : « Question à l'utilisateur (à l'essai) : le questionnaire de l'étape 3, et toute question
   qui bloque, se posent dans la session à part ; la session maître y renvoie par un lien, sans les reposer. Une question
   née ensuite, qui peut attendre, part avec « prêt », et la session maître seule la pose. Jamais les deux. »
   `guide/plus-loin.md` : la puce « À décider », sa justification et la mesure finale (« toutes les questions d'une vague
   tranchées en une séance ») disent la même distinction ; la puce des messages à la session maître gagne le fichier hors
   liste.
5. **Plafond**, puce existante : une session qui attend une réponse de l'utilisateur ne compte pas tant qu'elle attend,
   session à part sans « prêt » comprise ; elle recompte dès qu'elle repart. Une session à part dont le chantier est `interrompu` ne compte pas. Un plafond dépassé parce qu'une session
   repart n'arrête personne : ne rien lancer avant d'être repassé sous 3. Le nombre reste 3.
6. **Vérifications lourdes** : rien dans la skill, le verrou du poste les limite déjà. `guide/outillage.md`, « Le verrou du
   poste » : une place par défaut ; passer à deux seulement après un essai, poste libre : deux `./verifier --fusion` dans deux
   copies d'un projet, l'un après l'autre, puis ensemble, avec un dossier de places jetable (`VIBE_PLACES`) dont le fichier `places` vaut
   2 ; garder deux places si les deux ensemble finissent plus tôt que l'une après l'autre, sans échec, délai dépassé ni rejeu ;
   résultat valable pour ce seul poste.
   `guide/migration.md`, qui porte déjà une condition voisine, y renvoie. L'auteur a demandé l'essai tout de suite : son
   résultat va dans « Essai à deux places » et dans l'outillage.
7. **Interrompu.**
   - Convention du registre : statut `interrompu` ajouté à la liste, et une puce : « `interrompu` (à l'essai) : un travail
     commencé, arrêté avant la fin, qu'aucune session ne reprend aussitôt ; `gelé` : une décision de ne pas avancer. Sous le
     tableau d'un point interrompu : `Branche : <branche>, <hash court du dernier commit de travail>, AAAA-MM-JJ,
     <raison>`. »
   - Skill chantier, « Garde-fous », puce nouvelle : « Chantier interrompu (à l'essai) : sur la branche du chantier, écrire
     dans la fiche le statut `interrompu` et la ligne `Branche :`, puis envoyer la branche si la règle d'envoi du projet le
     permet, hors du compte d'« Envoi unique ». Envoi non permis ou refusé par un crochet : ne pas le contourner, ajouter
     « locale, non envoyée » à la ligne. La session maître, prévenue, porte la
     fiche dans la principale par la voie normale, sur sa branche de documents (dépôt privé : donc en fin de vague) ; sans
     session maître, cette session le fait aussitôt, sur une branche à part. De la branche du chantier, n'y prendre que la
     fiche : `git restore --source=<branche> -- <fiche>`. Reprise : vérifier par la liste des sessions que personne n'y
     travaille, puis `git worktree list` : son worktree est resté, le reprendre ; sinon `git worktree add <chemin>
     <branche>`, sans `-b`. Statut `en cours`. Après l'intégration de la principale, conflit ou non sur la fiche, la relire : statut et texte de la branche, sans la ligne `Branche :`, plus les lignes ajoutées dans la principale depuis l'interruption. »
   - Étape 1 : une fiche `interrompu` se reprend sur la branche qu'elle nomme.
   - Skill passation : `interrompu` rejoint `ouvert` et `en cours` dans « Mesures », et `ouvert` dans la projection des blocs.
8. **Worktree**, skill chantier, « Garde-fous », puce nouvelle, avec un renvoi à l'étape 9 : « Retrait d'un worktree (à
   l'essai) : juste avant, relire `git worktree list` ; le chemin porte la branche fusionnée, ou c'est le worktree de cette
   session ; sinon ne rien retirer et le dire. »
9. **Autour** : `guide/migration.md`, action `M74-1` (reprendre la convention, sa mesure) ; `CHANGELOG.md`, une entrée ;
   `ECHECS.md`, E-116 à E-120 et la réponse retenue de E-100 et E-107.

Hors du changement : `merge=union` (question à part), CI raccourcie pour des documents seuls (0076), le nombre 3,
`global/CLAUDE.md`, `modele/SESSIONS_PARALLELES.md` et `CLAUDE.md`, qui renvoient déjà à « Côté session maître ».

### Critères

- C1 : le diff de la skill chantier ne touche que la version, les étapes 1 et 9, la phrase sur l'essai de fusion d'« Envoi
  unique », « Session à part » et « Garde-fous » ; hors cette phrase et la puce du plafond, il n'enlève rien.
- C2 : la puce du plafond garde le nombre 3, la conduite au plafond et celle sans liste des sessions.
- C3 : aucun nom de fichier de projet en dur nouveau, ni commande propre à un système, ni outil de l'application nommé dans
  les deux skills.
- C4 : `guide/plus-loin.md` et la skill ne se contredisent ni sur les questions, ni sur les messages, ni sur les documents.
- C5 : les trois gestes (essai de fusion, fiche interrompue portée puis reprise, retrait d'un worktree) joués dans un dépôt
  jetable, résultats collés ici.
- C6 : `python outils/controler_versions_skills.py` accepte ; `python .githooks/garde_publication.py --disque` sort en 0.

### Gestes joués

Dépôt jetable, 2026-12-28.

- Essai de fusion : deux branches qui touchent la même ligne ; joué avant le commit de la seconde, code 0 ; sur les derniers
  commits, code 1. Une branche absente rend aussi 1, sortie vide : la spec distingue les deux.
- Fiche interrompue, portée puis reprise : 12 cas (fiche absente, `ouvert` ou `en cours` dans la principale au départ ;
  réponse ajoutée entre-temps ou non ; branche `en cours` ou `clos` à l'intégration), un dépôt neuf par cas. Première
  version de la règle, « en cas de conflit » : fausse dans 2 cas sur 12, où git fusionne sans conflit et remet
  `interrompu` ; la règle dit maintenant « conflit ou non ». Rejouée : 12 cas, 0 faute, 0 arrêt.
- Worktree dont la branche a changé : `git worktree remove` le retire sans rien dire, code 0. La relecture est nécessaire ;
  `git worktree list` montre les trois états : branche fusionnée, autre branche, tête détachée.

### Essai à deux places

Demandé par l'auteur au questionnaire, joué le 2026-12-28 de 16 h 42 à 17 h 05, sur deux copies jetables du projet A
(`5f3bbf0`), `./verifier --fusion`, places jetables. Avant : processeur entre 2 et 7 %, 16,5 Go libres sur 31,1, 12 cœurs
logiques ; pendant : la session maître travaillait à un texte et cette session écrivait, sans suite lourde.

| Passage | Copie 1 | Copie 2 | Du premier départ à la dernière fin |
|---|---|---|---|
| L'une après l'autre | 429,6 s | 430,3 s | 860 s |
| Ensemble | 477,1 s | 477,0 s | 477 s |

Chaque suite prend 11 % de plus, les deux finissent 45 % plus tôt. Quatre passages à 0 échec ; délais et rejeux : 0 au journal
des mesures. Selon le critère du guide, deux places tiennent **sur ce poste**, et lui seul (précision de l'auteur, même
jour). Réserves : un seul essai, un seul projet.

Après la clôture, à la demande de l'auteur, trois copies ensemble (rapporté par la session du chantier, le 2026-12-28 de 18 h 04 à
18 h 13, même projet, même commit) : 526,5 s, 530,1 s et 528,0 s ; 0 échec, 0 délai, 0 rejeu ; mémoire libre au plus bas 12,9 Go ;
processeur 56 % en médiane, 100 % au plus. L'auteur a réglé ce poste, et lui seul, à trois places.

## Tranché

- 2026-12-28, l'auteur du dépôt, au questionnaire de cette fiche, « Question par question » :
  - découpage : « D'un bloc » ;
  - plafond : « Libérée tout de suite », contre la recommandation (après 30 minutes) ; le risque, quatre sessions au travail,
    était dit dans l'option ;
  - réglage `merge=union` : « Chantier à part » ;
  - chantier interrompu : « Statut sur la fiche » ;
  - documents de la session maître : « dépôt public chaque lot, dépôt privé chaque vague », pour économiser les minutes de
    CI ;
  - vérifications lourdes : « on va mesurer maintenant », après contrôle que rien d'autre ne travaille sur le poste ; puis : « c'est la règle pour
    ce poste pas pour tous mes postes » ;
  - reste de la spec : « Valider ».

## Mesure

À la prochaine vague à deux sessions à part ou plus : conflits non annoncés à la fusion (attendu : 0) ; questions posées
deux fois (0) ; commits de documents en attente à la passation de vague (0) ; sessions au travail au plus, une session
qui repart après sa réponse comprise ; chantiers interrompus, et ceux que la principale nomme (tous).

## Revue

| Tour | Verdict | Nature | Défauts |
|---|---|---|---|
| 1 | PASSE | complet, diff contre la spec, sur `7d28309` | 0 ; six remarques mineures |

Cinq remarques reprises : délai en dépôt privé dit, « à l'essai » ajouté à deux endroits, ligne `Branche :` dans `M74-1`,
reprise d'une branche qui existe déjà, sorties des contrôles à la clôture. La sixième va au « Reste ».

## Clôture

`main` (`449a095`, 0082) intégrée une fois, en `3410059` : conflits sur `CHANGELOG.md` et `guide/migration.md`, les ajouts des
deux côtés gardés, `M74-1` complétée de la colonne « Sans copie du modèle » et ajoutée au gabarit du journal, comme le
demande la convention des identifiants. Fichier hors de la liste de la spec : `modele/JOURNAL_METHODE.md`, une ligne.

Sur `3410059` : `python outils/controler_versions_skills.py`, « `chantier` : 1.20 → 1.21, mineure ; `passation` : 4.14 → 4.15,
mineure ; accepté » ; `python .githooks/garde_publication.py --disque`, code 0. Avant l'ajout au gabarit, `python -m unittest
test_migrations test_lire_projets_migrations test_controler_versions_skills` : 99 tests, OK ; la suite entière revient à la CI.

`python -I modele/outils/cout_chantier.py --branche chantier/0074`, relevé avant le commit de clôture (l'envoi et la CI n'y
sont pas) :

```
total : 583 (583243 tokens : entrée, création de cache, sortie)
cache : 9566 (9566306 tokens lus en cache, hors total)
contexte le plus long : 312 (311883 tokens), session
rôles :
  session : 315 (314576)
  spec : 124 (124448)
  revue : 144 (144219)
reprise : 0 %, aucune revue NE PASSE PAS
prix (table du 2026-12-26) :
  claude-opus-5-6 : 6,68 $
```

| Rôle | Estimé | Réel |
|---|---|---|
| session | 300 | 315 |
| spec | 110 | 124 |
| revue | 185 (deux tours) | 144 (un tour) |

583 / 595 = ×0,98. Écart médian de la méthode, celui-ci compris : ×1,30, inchangé. Remontées de modèle : aucune, un seul modèle.
Décision hors spec : le délai d'un chantier interrompu en dépôt privé, porté en fin de vague avec les autres documents, dit à
la revue ; il suit la réponse de l'auteur sur les documents.

## Reste

- `merge=union` sur les documents communs : chantier à part, tranché le 2026-12-28, numéro à réserver par la session maître.
  Base de mesure : 27 fusions en conflit sur 139, 7 avec le réglage. À vérifier d'abord : le contenu obtenu, et une ligne
  modifiée des deux côtés. Le projet A a déjà un contrôle « Titres en double dans les fichiers fusionnés en union »
  (`./verifier --fusion`) : le lire avant d'écrire.
- Skill passation, passation de vague : la section « Main rendue » s'écrit après l'envoi de la principale. Un projet dont
  `PASSATION.md` est suivi par git garde donc un commit de documents en attente ; la mesure ci-dessus ne le compte pas.
- Quatre places sur un poste : non mesurées.
- `modele/JOURNAL_METHODE.md`, « Migrations comprises à la copie » : `M73-1` et `M79-1`, qui changent `modele/`, n'y sont pas ;
  vu à l'intégration, hors de ce chantier.
- Inventaire de registre/0032 : les règles nouvelles, à noter à la prochaine révision mensuelle.
