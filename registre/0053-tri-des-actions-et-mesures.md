# 0053 — Prendre en compte : actions appliquées et mesures revenues

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `outils` | `ouvert` | | | |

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

## Tranché

- 2026-12-09, l'auteur du dépôt : les trois fiches ouvertes, « Tout tel quel » ; le projet note les actions appliquées dans son journal de méthode, puce du bloc de vague ; le type de ligne « refacto » transmis tout de suite au projet A par un message.
- 2026-12-09, l'utilisateur, au questionnaire commun des trois chantiers, « Tout tel quel » :
  specs validées telles qu'écrites (note partagée de la session) ; architecte non jouée (option
  recommandée du second appel, non posé).
