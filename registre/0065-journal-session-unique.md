# 0065 — Une session unique écrit aussi au journal de méthode

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-17` | 150 | 346 | `claude-opus-5-5` |

Ouverte et lancée le 2026-12-17, numéro réservé par registre/0064 (« Chantiers »). Échec : E-96.
Menée sur la branche `chantier/0065`, dans un worktree ; la session maître relit et fusionne.

Texte seul (skill chantier 1.13, « Texte seul (à l'essai) ») : une skill sans script, une page de
guide, `ECHECS.md` et le CHANGELOG. Estimation brute, sans l'écart médian : 150 (comparable :
registre/0055, 189, dont 54 de relecture de la spec et 57 de revue ; session estimée à 40). Étapes 5
et 6 sautées ; à leur place, la garde et le contrôle des versions des skills, plus un essai sur une
copie jetable. Un seul mécanisme, la passation : pas de découpe. Idées du backlog : ce dépôt n'en
tient pas ; aucune ligne « remplacer » ne touche la skill passation.

État de référence : `python .githooks/garde_publication.py --disque` sort en 0 sans message ;
`python outils/controler_versions_skills.py` sort en 0, « aucune skill modifiée, accepté ».

## Constat

- L'ouverture d'un projet copie `JOURNAL_METHODE.md`, mais la skill passation n'y fait écrire que la
  session maître, au point 4 de la « Passation de vague » (`grep -n -i journal
  global/skills/passation/SKILL.md` : une seule ligne).
- Le projet C, mené par une seule session, a livré cinq incréments avec un journal vide :
  `outils/lire_projets.py --projet C` y lit 0 bloc de vague (registre/0064).

## Discipline (entrer)

1. **Échec** : E-96, vécu, une seule occurrence, dans un projet : la règle entre « à l'essai ».
2. **Plus léger** : un script peut signaler un journal vide, pas écrire un constat ni un retour de
   l'utilisateur. Supprimer le journal des projets à session unique rendrait l'échec impossible en
   perdant le retour. Reste une règle écrite.
3. **Pour qui** : un projet mené par une session à la fois, sans session maître. Lieu : la skill
   passation, lue à la demande ; aucun `CLAUDE.md` ne grossit.
4. **Un seul endroit** : la skill passation, à côté de PA-22 (journal absent : ne pas le créer) de
   l'inventaire de registre/0032. Le format du bloc reste dans l'en-tête du journal : la skill y
   renvoie, sans le recopier.
5. **Forme** : impératif.

## Spec

Écrite par la session à partir de la consigne. Spec relue par un sous-agent neuf : 8 points, 8 repris
(aucun bloc encore écrit : tout l'historique compte, sinon le premier bloc ne s'écrirait jamais ;
commits de fusion écartés ; sessions précédentes bornées à ce qu'établissent commits, fiches et
passation ; durée « non relevée » et CI la dernière terminée, sans rien relancer ; essais de C2 et C3 ;
bloc écrit avant la section de PASSATION.md ; journal non suivi signalé ; second projet avant de
sortir de l'essai).

1. **Skill passation, étape 0**, rôle « session unique » : il renvoie aussi au journal de méthode.
2. **Skill passation, section 2**, nouvelle sous-section après « Passation de vague », titrée
   « Journal de méthode d'une session unique (à l'essai) » :
   - projet qui a un `JOURNAL_METHODE.md` : avant d'écrire sa section de PASSATION.md, la session ajoute en bas du
     journal sa section et son bloc de vague, au format de l'en-tête du journal ; le travail livré
     tient lieu de vague. Fichier absent : ne pas le créer ; non suivi par git : le signaler ;
   - condition : cette session a livré, depuis le dernier bloc, au moins un commit ou un fichier à
     committer autre que la passation et le journal. Une session de lecture ou de question n'écrit
     rien ;
   - le bloc couvre tout ce qui est livré depuis le dernier bloc, sessions précédentes comprises ;
     la commande qui trouve le dernier bloc est donnée, avec le cas où il n'y en a aucun ; pour une
     session précédente, seulement ce qu'établissent commits, fiches et passation ;
   - court : récit de trois lignes au plus, toutes les puces de l'en-tête, « aucun » pour les vides ;
   - constats tirés de la session, de ses fiches et des retours de l'utilisateur, jamais inventés ;
     chaque chiffre sort d'une commande citée ; une durée non relevée se dit ; ni test ni CI ne se
     relance pour le bloc.
3. **Skill passation, étape 3** : le journal entre dans le commit, comme `PASSATION.md`.
4. **Version** : passation 4.10 → 4.11, un ajout.
5. **`guide/outillage.md`**, « Le journal de méthode et son bloc de vague » : la phrase « à chaque
   fin de vague » ajoute la session unique.
6. **`CHANGELOG.md`**, « À paraître » : une entrée. **`ECHECS.md`**, E-96 : réponse retenue et règle liée.

Hors du changement : la règle de la session maître (point 4 de la « Passation de vague ») et celle de
la session à part (étape 0) restent mot pour mot. `modele/JOURNAL_METHODE.md` ne change pas (voir
« En-tête du journal »), donc aucune action de migration.

### En-tête du journal

`modele/JOURNAL_METHODE.md` ne dit pas qui écrit, et aucune phrase ne réserve le journal à une session
maître (`grep -n -i "maître\|session" modele/JOURNAL_METHODE.md` : le seul « session » est « session
arrêtée faute de règle », dans les constats). Il dit « une section par vague », et le lexique définit
une vague par ses sessions à part : la skill dit donc que le travail livré tient lieu de vague. Pas de
contradiction, pas de changement.

### Critères

- C1. Session unique, journal présent, travail livré : la skill fait écrire une section et un bloc
  au format de l'en-tête, avant le commit.
- C2. Session de lecture ou de question, ou travail déjà couvert par le dernier bloc : rien d'écrit.
- C3. Journal absent : il n'est pas créé.
- C4. Session à part et session maître : leurs règles inchangées (`git diff -U0` sur la skill).
- C5. Le texte exige des puces vides à « aucun », des constats non inventés et une commande par
  chiffre, sauf le compte des allers-retours, que l'en-tête demande et qu'aucune commande ne donne.
- C6. Essais sur une copie jetable : un premier bloc s'écrit dans un journal qui n'en a aucun, et
  `outils/lire_projets.py` en compte 1 là où il en comptait 0, ses constats à leur niveau ; une
  seconde passation sans travail livré laisse 1 bloc ; un journal retiré n'est pas recréé.
- C7. `python outils/controler_versions_skills.py` et `python .githooks/garde_publication.py --disque`
  sortent en 0.

## Essai

Sur un clone jetable du projet C, sans dépôt distant, un sous-agent neuf a joué trois sessions avec la
skill de cette branche, sans savoir ce qui était essayé. Comptes relus ensuite par `python
outils/lire_projets.py --liste <liste jetable> --projet C --depuis <premier commit> --jusqua <commit>` :

| Session | Journal | Compte lu |
|---|---|---|
| état de départ | aucun bloc | 0 bloc, 0 constat |
| 1 : correction livrée, retour de l'utilisateur | section et premier bloc, sept puces, tout l'historique couvert | 1 bloc, 2 constats mineurs |
| 2 : simple question | inchangé | 1 bloc ; 0 depuis la session 1 |
| 3 : correction livrée, journal retiré avant | non recréé | sans objet |

Le bloc tient les règles de contenu : retour de l'utilisateur cité, commandes à côté des chiffres,
« non relevés » là où rien n'avait été mesuré. Reprise après l'essai : « ne rien relancer » se lisait
contre « chaque chiffre sort d'une commande » ; la règle dit maintenant « ni test ni CI ».

## Revue

Tour 1, après la CI de la branche verte (50092705692) : PASSE, sept critères tenus (C6 sur le récit de
la fiche), trois remarques sans blocage, toutes reprises : le commit qui porte le journal se fait en
dernier, sinon les suivants paraîtraient non couverts ; un bloc écrit mais non committé se complète ;
les allers-retours se comptent dans la discussion, seule exception à « chaque chiffre sort d'une
commande », car l'en-tête du journal les demande. Ces trois phrases n'ont pas été rejouées en essai.

## Mesure

À la prochaine passation du projet C qui livre un travail : au moins un bloc de vague lu par
`python outils/lire_projets.py --projet C` (0 au 2026-12-17). S'y ajoute le contenu : un bloc dont
toutes les puces disent « aucun » ne remonte rien, et se note. La règle reste à l'essai jusqu'à une
mesure relevée aussi dans un second projet (DISCIPLINE-DES-REGLES.md, « Monter »).

## Clôture

Mesure : partielle (chantier mené dans une longue session d'un projet, entre deux bornes).

`python -I modele/outils/cout_chantier.py <transcription de la session> --depuis
2026-12-17T15:40:13Z --jusqua 2026-12-17T15:49:39Z`, relevé avant le commit de clôture :

```
fichiers lus : 1 session, 13 sous-agents, 0 ligne illisible
période : du 2026-12-17T15:40:16Z au 2026-12-17T15:49:36Z
total : 346 (345883 tokens : entrée, création de cache, sortie)
cache : 7710 (7709574 tokens lus en cache, hors total)
contexte le plus long : 397 (397253 tokens), session
rôles :
  session : 128 (128106)
  spec : 61 (61285)
  tests : 96 (95576)
  revue : 61 (60916)
reprise : 0 %, aucune revue NE PASSE PAS
modèles :
  claude-opus-5-5 : 346 (345883), cache 7710 (7709574)
rôles par modèle :
  session, claude-opus-5-5 : 128 (128106)
  spec, claude-opus-5-5 : 61 (61285)
  tests, claude-opus-5-5 : 96 (95576)
  revue, claude-opus-5-5 : 61 (60916)
prix (table du 2026-12-11) :
  claude-opus-5-5 : 4,27 $
  total : 4,27 $
prix par rôle :
  session : 2,63 $
  spec : 0,43 $
  tests : 0,80 $
  revue : 0,41 $
```

Au-dessus de l'estimation (×2,31). Cause de l'écart : aucune des quatre valeurs de la convention ne
convient. L'estimation omettait l'essai joué par un sous-agent (96 à lui seul), et la session portait
déjà un contexte de 397 milliers. Écart médian recalculé, `python -I modele/outils/cout_chantier.py
--ecart registre` : ×2,08, inchangé ; 0065 en est écartée (mesure partielle). Tests : aucun (texte
seul) ; contrôles : garde `--disque` code 0, `outils/controler_versions_skills.py` accepté (4.10 →
4.11). Tours de revue : 1, PASSE. Remontées : 0, un seul modèle. `main` à 646c94a, déjà intégré
(`git merge --no-ff origin/main` : à jour) ; le chantier 0060 n'y est pas encore.

## Reste

- Chantier 0060, non fusionné, touche aussi CHANGELOG.md et ECHECS.md (lignes voisines) : la seconde des
  deux branches à fusionner intègre `main` avant.
- Mesure à relever à la prochaine passation du projet C qui livre un travail, puis dans un second projet.
- Vu pendant l'essai, hors de ce chantier, dans des passages que ce chantier ne change pas : une
  session de question ne sait pas si elle doit une section à PASSATION.md ; `git log '@{u}..HEAD'`
  échoue sans branche suivie ; « la suivante vient du « Reste » » ne dit rien quand il est vide ; une
  section supprimée emporte son « À savoir » ; la « famille » d'un constat n'a pas de liste de valeurs.

## Tranché

- 2026-12-17, l'auteur du dépôt, par la consigne de ce chantier : la session unique écrit son propre
  bloc, seulement si un travail est livré, court, sans invention ; journal absent, pas de création ;
  session à part et session maître inchangées ; mention « à l'essai ». La spec applique cette
  consigne, sans question restée ouverte : pas de questionnaire.
