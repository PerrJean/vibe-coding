# 0053 — Prendre en compte : actions appliquées et mesures revenues

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `outils` | `clos 2026-12-09` | 281 | 803 | `claude-opus-5-5` |

Ouverte le 2026-12-09 par la session maître, non lancée. Origine : une proposition de l'auteur, née dans la session du chantier 0048, en trois fiches, une par mécanisme (celle-ci et les deux autres parmi 0051, 0052 et 0053).

Lancée le 2026-12-09 en session à part d'une session maître, branche `chantier/0053`, partie de
`chantier/0052` (`d10336f`), dans un worktree à part du scratchpad (le worktree de la session
portait la revue de 0052). En parallèle : 0049 ; le CHANGELOG et `guide/tour-de-controle.md`
sont partagés.

Estimation brute, point par point : spec et relecture 30 ; scission de `lire_projets.py` 60 ;
tests 80 ; code 80 ; skill et guide 20 ; revue 80 ; fiche et clôture 30. Somme 380, × écart
médian 0,74 (relevé dans registre/0051, même jour) : **281**.

Découpe : déjà faite (0051, 0052, 0053). Idées du backlog : ce dépôt n'en tient pas ; aucune
ligne « remplacer » dans les « Reste » du registre. Mise en commun : `outils/migrations.py`,
écrit par 0052 pour le hook, sert ici une seconde fois (lecture du journal d'un projet) ;
aucune copie à remplacer.

Architecte : appelée, cas « aucun fichier de blocs » (même carte que registre/0052). Non jouée,
même décision que 0052 (« Tout tel quel », Tranché). Ajout estimé, `wc -l` : `outils/lire_projets.py`
496 → ~360 après la scission puis ~400 ; `outils/lecture_projet.py` neuf, ~150 ;
`outils/migrations.py` 150 → ~175 ; test neuf ~250. Tous sous 500.

État de référence (session à part) : `PYTHONIOENCODING=utf-8 python outils/tester_lire_projets.py` :
« 0 échec(s) » ; `python -m unittest outils/test_migrations.py outils/test_maj_main.py` : 48 tests,
OK (registre/0052) ; garde `--disque` en 0.

## Constat

| Sens | Quoi | Automatique ? |
|---|---|---|
| dépôt → projet | skills et hooks | oui : reliés à `~/.claude`, mis à jour au démarrage par `global/hooks/maj-main.py` |
| dépôt → projet | fichiers copiés, actions côté projet | non : `guide/migration.md` doit être lu par une session du projet |
| projet → dépôt | constats, mesures | à moitié : la skill de dépôt prendre-en-compte lit et trie, sur demande |

Cas déclencheur : la skill chantier 1.11 (registre/0048) suppose au backlog du projet un type de ligne « refacto » et des lignes « remplacer X par le module partagé ». Cette action côté projet n'est écrite qu'en prose, dans la section `global/` du guide de migration. Le projet A a reçu la skill à la fusion, sans ce type de ligne : l'action lui a été transmise à la main le 2026-12-09.

Écarté pour les trois fiches : la migration appliquée automatiquement (elle modifierait des fichiers adaptés par le projet sans l'accord de l'humain), le tri automatique des retours (il ne passerait pas par le questionnaire de l'auteur), une tâche planifiée (le signal au démarrage ne coûte rien quand il n'y a rien).

## À faire

- La skill de dépôt prendre-en-compte : son tri gagne une colonne, action `Mxx` appliquée ou non, mesure revenue ou non, pour chaque action de la version qu'a le projet.
- `outils/lire_projets.py` est à 496 lignes sur 500 : le prochain ajout le scinde.
- Dépend de 0051 (le format des identifiants).

## Spec

Écrite par la session, relue par un sous-agent neuf avant l'écriture : 12 points, dont 3
bloquants (import circulaire à la scission, ordre des chantiers, journal lu sans `controler()`),
tous repris. Dépend de 0051 (format) et de 0052 (`outils/migrations.py`) : mené après eux.

1. **Scinder d'abord** `outils/lire_projets.py` (496 lignes), en un commit de refacto à part, sans
   changement de comportement : `Erreur`, `Refus`, `git`, `montrer` et la section « Interdits du
   projet » (`MARQUES`, `normaliser`, `absolu`, `ressemble_a_un_chemin`, `jetons_interdits`,
   `motifs_settings`, `interdits`, `controler`) passent dans `outils/lecture_projet.py`, qui
   n'importe pas `lire_projets` ; `lire_projets.py` les importe et les garde accessibles sous
   leurs noms (`outils/signal_demarrage.py` et les tests continuent de marcher).
   `outils/tester_lire_projets.py` reste vert sans changer d'assertion.
2. **Section « Migrations » de la lecture** : pour chaque projet lu, `lire_projets.py` ajoute,
   avant « Blocs de vague ajoutés », une section calculée par `outils/migrations.py` au commit lu
   (`jusqu`) :
   - le journal : les entrées de la sorte `journal` de la liste, chacune passée par `controler()`
     avant toute lecture (refusée : « journal refusé », compté dans les refus, code 2) ; entrée
     absente au commit lu, ou dossier : sa ligne ; version : le premier fichier, dans l'ordre de
     la liste, qui porte un tampon ; notes et mesures : celles de tous les fichiers réunies.
     Aucun autre fichier du projet n'est ouvert ;
   - le guide et le CHANGELOG : ceux du disque du dépôt qui porte le script, dit dans la section ;
   - rendu :
     ```
     ## Migrations : projet en 4.6, modèle en 4.7 (guide du dépôt lu sur le disque) ;
        6 dues, dont 2 non notées et 1 mesure non revenue
     - M48-1 : appliquée ; mesure : revenue
     - M45-1 : non notée ; mesure : non revenue
     - M46-2 : écartée ; mesure : sans objet
     ```
     Statut : celui de la septième puce ou de la ligne des migrations comprises, sinon « non
     notée ». Mesure : « revenue » si l'identifiant est nommé dans le premier champ d'une
     sous-puce de la puce « Mesures pour le modèle » ; « sans objet » si la mesure attendue est
     « aucune » ou l'action écartée ; sinon « non revenue ». Les comptes suivent le calcul de la
     ligne du hook (0052). Version absente : « version inconnue ». Pas de journal dans la liste :
     « Migrations : pas de journal dans la liste ». Guide ou CHANGELOG illisibles : « Migrations :
     illisibles (<raison>) », sans changer le code de sortie ;
   - `migrations.py` gagne `mesures_revenues(journal)`.
3. **Skill de dépôt prendre-en-compte 1.0 → 1.1** : à l'étape 3, la fiche de tri porte une table
   « Actions de migration », une ligne par action de la section « Migrations » : identifiant,
   statut lu, mesure revenue ou non, suite : rien (le signal au démarrage du projet rappelle une
   action non notée), ou mesure à relancer dans la fiche d'origine, ou fiche à ouvrir. Étape 5 :
   le rendu dit le nombre d'actions non notées et de mesures non revenues.
4. **Tests d'abord** : `outils/test_lire_projets_migrations.py` (unittest, dépôts jetables),
   ajouté à `controles.yml` ; `tester_lire_projets.py` inchangé hors scission.
5. **CHANGELOG**, « À paraître » ; `guide/tour-de-controle.md`, « Prendre en compte » : la table.

### Critères

- C1 : après la scission, `outils/tester_lire_projets.py` vert, aucune assertion changée (`git
  diff -U0` du test : rien) ; `outils/test_migrations.py` et `outils/test_maj_main.py` verts.
- C2 : projet jetable en 4.6, journal qui note `M48-1 | appliquée` et une mesure `M48-1, … | …` :
  « M48-1 : appliquée ; mesure : revenue » et « M51-1 : non notée ».
- C3 : action à mesure « aucune » : « sans objet » ; action écartée : « sans objet ».
- C4 (garde) : un fichier tamponné hors liste (par exemple `CLAUDE.md` en 4.9) ne change pas la
  version lue.
- C5 (garde) : le statut se lit au commit lu (`--jusqua`), pas à la tête.
- C6 : un projet sans journal dans sa liste : « Migrations : pas de journal dans la liste ».
- C7 (garde) : un journal refusé par le `CLAUDE.md` du projet n'est pas lu : « journal refusé »,
  code 2.
- C8 : les sous-puces de la septième puce ne comptent ni comme mesures ni comme constats.
- C9 : la skill jouée une fois sur un projet jetable, sans `--marquer`, sa table relevée dans la
  fiche.
- C10 : à la clôture, `wc -l` de `lire_projets.py`, `lecture_projet.py`, `migrations.py`,
  `signal_demarrage.py` sous 500 ; aucune fonction au-delà de 80 lignes.
- C11 : garde `--disque` en 0 ; `.claude/skills/prendre-en-compte/SKILL.md` en 1.1.

Écart à la skill chantier (étape 4) : même écart que 0052.

Scission (sous-agent, rôle code), commit de refacto `bf22a98` : `outils/lecture_projet.py`
141 lignes (lecture git et interdits), `outils/lire_projets.py` 496 → 372 ; aucun fichier de
test touché (`git show --stat bf22a98` : les deux fichiers seuls) ; `PYTHONIOENCODING=utf-8
python outils/tester_lire_projets.py` : « 0 échec(s) » ; `python -m unittest
outils/test_migrations.py outils/test_maj_main.py` : 48 tests, OK.

Tests (sous-agent, rôle tests), commit `1f08a9d` : `outils/test_lire_projets_migrations.py`, 17
tests ; sur les bouchons, 15 échecs sur assertion, aucune erreur d'import ; passaient déjà C8
(`compter_blocs` coupait déjà la liste sur toute puce non indentée) et un cas « rien ne
compte ». Étape ajoutée à `controles.yml`.

Code (sous-agent, rôle code), commit `4ebc85e` : `PYTHONIOENCODING=utf-8 python -m unittest
outils/test_lire_projets_migrations.py outils/test_migrations.py outils/test_maj_main.py` :
« Ran 65 tests », OK ; `tester_lire_projets.py` : « 0 échec(s) ». `wc -l` : `lire_projets.py`
408, `migrations.py` 198, `lecture_projet.py` 141. Écarts du codeur : le calcul de la section
est une fonction pure de `migrations.py`, `lignes_migrations(guide, changelog, journaux)` ;
une entrée journal n'est lue que si `git cat-file -t` la dit « blob » (un dossier est sauté).
Laissés tels quels : deux journaux qui notent la même action, le dernier de la liste
l'emporte ; un identifiant en double dans le guide compterait deux fois.

C9, la lecture jouée sur un projet jetable du scratchpad (en 4.6, `M51-1` noté), sans
`--marquer`, liste inchangée (`cmp` : identiques) :

```
$ python outils/lire_projets.py --liste <scratchpad>/liste.json --projet A
## Migrations : projet en 4.6, modèle en 4.7 (guide et CHANGELOG lus sur le disque du dépôt) ; 6 dues, dont 5 non notées, 4 mesures non revenues
- M42-1 : non notée ; mesure : non revenue
- M45-1 : non notée ; mesure : non revenue
- M46-1 : non notée ; mesure : non revenue
- M46-2 : non notée ; mesure : sans objet
- M48-1 : non notée ; mesure : non revenue
- M51-1 : appliquée ; mesure : sans objet
```

Table que la skill 1.1 en tire, à l'étape 3 :

| Action | Statut | Mesure | Suite |
|---|---|---|---|
| `M42-1` | non notée | non revenue | rien : le signal au démarrage du projet la rappelle |
| `M45-1` | non notée | non revenue | rien : le signal la rappelle |
| `M46-1` | non notée | non revenue | rien : le signal la rappelle |
| `M46-2` | non notée | sans objet | rien : le signal la rappelle |
| `M48-1` | non notée | non revenue | rien : le signal la rappelle |
| `M51-1` | appliquée | sans objet | rien |

CI de la branche, verifier-depot 48318132841, sur `4ce1087` (fusion des corrections de 0052) :
verte ; l'étape nouvelle « ✓ Section Migrations de la lecture des projets » y a joué.

Revue 1 (sous-agent neuf, deux diffs, avec cassures) : NE PASSE PAS. Le commit de refacto
`bf22a98` ne touche que ses deux fichiers et aucun test ; cinq cassures, toutes rouges
(`controler()` retiré, « aucune » non reconnue, lecture à la tête, identifiant cherché hors du
premier champ, guide absent qui lève). Un bloquant : la section ne disait rien des entrées
journal refusées, absentes ou dossiers. Remarques : la puce des mesures lue sous une seule
forme ; « aucune » ponctuée non reconnue ; un identifiant en double compté deux fois ; la skill
muette sur un statut inconnu et sur une action notée hors de `JOURNAL_METHODE.md`, que le
signal ne lit pas.

Corrections (sous-agent, rôle corrections) : tests `72c3432` (rouges avant : « Ran 27 tests,
FAILED (failures=12) »), code `48a3127`. `PYTHONIOENCODING=utf-8 python -m unittest
outils/test_lire_projets_migrations.py outils/test_migrations.py outils/test_maj_main.py` :
« Ran 86 tests », OK ; `tester_lire_projets.py` : « 0 échec(s) ». `wc -l` : `lire_projets.py`
421, `migrations.py` 224, test 434. La skill reprise par la session (statut inconnu, journal
autre que `JOURNAL_METHODE.md`, entrées non lues dites sous la table).

Écarts à la spec, retenus : l'en-tête garde un format fixe (« 1 mesures non revenues »), plus sûr
à lire par un script ; les lignes des entrées non lues nomment l'entrée entre backticks
(`` - `ABSENT.md` : absente au commit lu ``), pour ne pas se confondre avec les lignes de la
section « Refusés » ; un test existant (`test_aucun_journal_lisible_au_commit_lu`) rendu plus
strict, sans assertion retirée (`git diff -U0 72c3432^ 72c3432` : une ligne retirée, deux
ajoutées) ; `lire_projets.py` ne réexporte que les noms de `lecture_projet.py` qu'il emploie
(aucun appelant des autres, `grep` vide).

Revue 2 (sous-agent neuf, sur la CI verte 48321404862) : PASSE. Les points du tour 1, chacun
corrigé et testé ; lecture seule, refus comptés une fois, code de sortie et tailles sans
régression. Quatre cassures, toutes rouges (ligne « journal refusé » retirée, dédoublonnage
retiré, `re.IGNORECASE` retiré de `PUCE_MESURES`, « aucune » revenu à `.strip()`). Deux
remarques non bloquantes : la skill demande de repérer une action notée hors de
`JOURNAL_METHODE.md`, que la sortie ne permettait pas de voir ; `compter_blocs` ne lit la puce
des mesures que sous une forme (antérieur au chantier, voir Reste). L'en-tête dit « guide et
CHANGELOG lus sur le disque du dépôt » au lieu de « guide du dépôt lu sur le disque » : écart
retenu, plus exact.

Corrections de la session, première remarque : test `cb4234f` (rouge avant le code : une
erreur, un échec), code `225b514`. Une note prise dans une autre entrée journal que
`JOURNAL_METHODE.md` est suivie de cette entrée entre parenthèses (« appliquée (NOTES.md) ») ;
celle de `JOURNAL_METHODE.md` l'emporte, sinon la première de la liste. Test existant révisé
pour ce qui change : `test_plusieurs_journaux_dossier_et_absent` attend « appliquée
(NOTES.md) ». Cassure (préséance retirée) : rouge, puis rétablie. `PYTHONIOENCODING=utf-8
python -m unittest outils/test_lire_projets_migrations.py outils/test_migrations.py
outils/test_maj_main.py` : « Ran 87 tests », OK ; `tester_lire_projets.py` : « 0 échec(s) ».
`wc -l` : `lire_projets.py` 421, `migrations.py` 227, test 442.

Mesure : partielle (trois chantiers dans une session). Clôture : les six sous-agents du
chantier, `python -I modele/outils/cout_chantier.py <les six transcriptions>` :

```
fichiers lus : 0 session, 6 sous-agents, 0 ligne illisible
période : du 2026-12-09T13:38:34Z au 2026-12-09T14:24:41Z
total : 580 (580311 tokens : entrée, création de cache, sortie)
cache : 9971 (9971101 tokens lus en cache, hors total)
contexte le plus long : 137 (136944 tokens), tests : 0053 section Migrations
rôles :
  tests : 135 (134571)
  code : 150 (149887)
  revue : 201 (201288)
  corrections : 95 (94565)
reprise : 32 % après la coupure du 2026-12-09T14:09:18Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0053
```

plus la moitié de la session entre la clôture de 0051 et celle de 0052, partagée avec 0052
(`--depuis 2026-12-09T13:30:03Z --jusqua 2026-12-09T14:05:30Z`, rôle session : 121) : 61 ; plus
la session après la clôture de 0052 (`--depuis 2026-12-09T14:05:30Z`, rôle session) : 162, qui
porte aussi l'intégration de main dans 0051 et de 0051 dans 0052. `cout_reel` 580 + 61 + 162 =
803, au-delà du double de l'estimation (×2,86). Cause de l'écart : défaut évitable par le
processus : la spec voulait les entrées journal non lues dites dans la section, aucun test ne
le vérifiait, trouvé à la revue 1 ; un tour de revue et une passe de corrections de plus (201
de revue et 95 de corrections pour 80 de revue estimés). Hors écart médian (mesure partielle).

## Reste

- `outils/lire_projets.py`, `compter_blocs` : la puce « Mesures pour le modèle » n'y est lue que
  sous la forme `- mesures pour le modèle :` ; en gras ou entre backticks, la section
  « Migrations » dit « revenue » et la ligne « Blocs de vague ajoutés » compte 0 mesure.
  Antérieur au chantier ; remplacer par `migrations.PUCE_MESURES`.
- La version du projet est celle du premier journal tamponné de la liste, alors que le signal
  au démarrage ne lit que `JOURNAL_METHODE.md` : les deux peuvent différer.
- `outils/test_migrations.py` est à 493 lignes (registre/0052) : le prochain ajout le scinde.
- Cause « défaut évitable par le processus » : avec celle de registre/0052, une fiche `defaut`
  de méthode est due (une garde de la spec sans test qui casse) ; à ouvrir par la session
  maître.
- Projet A : à sa prochaine lecture, `M48-1` y paraîtra « non notée » jusqu'à sa note
  « `M48-1 | appliquée | avant les identifiants` » (guide de migration, étape 7).

## Tranché

- 2026-12-09, l'auteur du dépôt : les trois fiches ouvertes, « Tout tel quel » ; le projet note les actions appliquées dans son journal de méthode, puce du bloc de vague ; le type de ligne « refacto » transmis tout de suite au projet A par un message.
- 2026-12-09, l'utilisateur, au questionnaire commun des trois chantiers, « Tout tel quel » :
  specs validées telles qu'écrites (note partagée de la session) ; architecte non jouée (option
  recommandée du second appel, non posé).
