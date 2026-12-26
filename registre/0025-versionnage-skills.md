# 0025 — Versionnage des skills globales

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-08` | 50 | 668 | `claude-opus-5-5` |

Méthode : skill complète

Inscrit le 2026-12-07 à la demande de l'auteur du dépôt, sans être lancé. Écart médian non
calculable : aucun chantier clos chiffré au registre.

## Constat

Le 2026-12-07, relevé par `grep -m1 '^Version' global/skills/*/SKILL.md` : sept skills sur neuf
portent une ligne `Version` (cadrage-design 1.2, chantier 1.1, construire-ecran 1.0, ouverture-projet
1.2, passation 4.7, revue-ecran 1.0, verification-prealable 1.1). Deux n'en ont pas : `audit-qualite`
et `chercher-l-existant`. Le CHANGELOG cite la version de chaque skill changée, à la main.

Rien ne vérifie qu'une skill modifiée a changé de numéro, ni que le CHANGELOG le cite. Les
skills sont reliées à `~/.claude` depuis le dossier principal du dépôt : toutes les sessions du
poste utilisent la version du `main` local, tenu à jour par le hook `maj-main`. Un projet ne peut
pas garder une version donnée d'une skill.

## À faire

1. Une ligne `Version X.Y` dans chaque `SKILL.md` de `global/skills/`, au même endroit et sous la
   même forme (les deux manquantes, et `1.0.` sans point final).
2. Un contrôle, joué par la CI `verifier-depot` et sur le poste : une skill dont un fichier change
   entre la base et la tête porte un numéro différent de celui de la base, et le CHANGELOG,
   section « À paraître », cite `<skill> X.Y`. Sur le modèle du contrôle de tampon de `modele/`
   (`outils/estampiller_modele.py`, contrôle de dérive de `outils/tester_installateur.sh`).
3. Règle d'incrément écrite dans `CLAUDE.md` du dépôt, section « Contenu » : quel changement
   monte la version mineure, lequel la majeure.
4. Question pour l'auteur au lancement : une version figée par projet (un projet note dans son
   CLAUDE.md la version des skills qu'il attend, et la skill avertit si la sienne diffère) vaut-elle
   son coût ?

## À tester

- Attendu : aucune skill modifiée sans numéro changé ni ligne de CHANGELOG, sur les dix fusions
  suivantes.
- Mesure : nombre de refus du contrôle et de corrections avant fusion.

## Lancement (2026-12-08)

Session à part, branche `chantier/0025`. Estimation : `cout_estime` 50 gardé, aucun chantier clos
chiffré au registre pour le corriger. État de référence : `python .githooks/garde_publication.py
--disque`, code 0 ; le dépôt n'a pas d'autre vérification rapide.

## Spec

Fichiers : `outils/controler_versions_skills.py` (le contrôle), `outils/test_controler_versions_skills.py`
(ses tests, `unittest`, dépôts git jetables), `.github/workflows/verifier-depot.yml` (un job),
`.githooks/pre-push` (une ligne), les quatre `SKILL.md` à aligner, `CHANGELOG.md`,
`guide/outillage.md`. Python 3, bibliothèque standard seule, moins de 500 lignes.

Usage : `python outils/controler_versions_skills.py [--base REF] [--tete REF]`. Tête par défaut
`HEAD`. Base par défaut : `git merge-base <tete> origin/main` ; si elle vaut la tête (CI sur `main`),
le premier parent de la tête. Tout se lit dans les commits (`git show`), jamais sur le disque. Code
0 accepté, 1 refusé, 2 erreur d'usage ou de git. La sortie nomme la base retenue.

Critères d'acceptation :

1. **Forme** : dans chaque `global/skills/*/SKILL.md` de la tête, la première ligne non vide après
   le premier titre `# ` est `Version X.Y` (entiers), seule sur sa ligne. Sinon : refus, skill nommée.
2. **Montée** : une skill dont un fichier quelconque de son dossier diffère entre base et tête, et
   qui existe à la tête, porte une version montée d'un pas depuis la base : mineure, X.Y vers
   X.(Y+1), ou majeure, X.Y vers (X+1).0 ; la sortie dit « mineure » ou « majeure ». Tout autre
   numéro (inchangé, en baisse, saut de plus d'un pas) est refusé. Skill nouvelle, ou sans ligne
   `Version` à la base : toute version de forme valide.
   Skill supprimée : ignorée. Refus : « `<skill>` modifiée, version X.Y inchangée », avec la règle
   d'incrément (mineure : ajout, précision, correction ; majeure : une session ou un projet doit
   faire autrement, par exemple une étape retirée ou renumérotée, un fichier produit au format
   changé).
3. **CHANGELOG** : pour chacune de ces skills, la section `## À paraître` de `CHANGELOG.md` à la
   tête (jusqu'au titre `## ` suivant) cite `<skill> X.Y` : nom entre accents graves ou non, suivi
   d'un espace ou de « , version », puis le numéro exact, sans chiffre ni `.chiffre` après. Section
   absente : refus.
4. **Rien à contrôler** : aucune skill modifiée, le contrôle passe et le dit.
5. **CI** : `verifier-depot` gagne un job `versions` (Ubuntu, historique complet) qui joue les tests
   puis le contrôle ; `controles.yml` et `verifier-macos` ne changent pas.
6. **Poste** : `.githooks/pre-push` joue le contrôle pour chaque référence envoyée (sauf une
   suppression), tête = le commit envoyé ; un refus bloque l'envoi.
7. **Alignement** : `audit-qualite` et `chercher-l-existant` reçoivent `Version 1.0` ;
   `construire-ecran` et `revue-ecran` passent à `Version 1.1`, seule sur sa ligne (la phrase qui
   suivait le numéro passe au paragraphe suivant). Le contrôle joué sur cette branche passe.
8. **Doc** : `CHANGELOG.md` (À paraître) décrit le contrôle et cite les quatre skills ;
   `guide/outillage.md` dit la ligne `Version`, la règle d'incrément et où joue le contrôle.

## Clôture (2026-12-08)

Coût réel 543 (milliers de tokens), somme des compteurs `subagent_tokens` du harnais, cinq
lancements : tests 212 (27 tests, puis 4 de plus après la revue), code 88, revue 243 (deux tours).
Commande : `python -c "print(sum([96156,115418,88392,115577,127110]))"`, 542653. Écart 543 / 50 =
×10,85 ; écart médian recalculé sur les chantiers clos chiffrés du registre : ×10,85, ce chantier
seul (aucun autre clos n'a de `cout_reel`). Modèle de plan et d'exécution : le courant, aucune
remontée.

Fait : `outils/controler_versions_skills.py` (263 lignes) et ses 30 tests ; job `versions` de
`verifier-depot` ; `.githooks/pre-push` ; ligne `Version` alignée dans les neuf skills
(audit-qualite 1.0, chercher-l-existant 1.0, construire-ecran 1.1, revue-ecran 1.1) ; CHANGELOG et
`guide/outillage.md`. Revue : NE PASSE PAS au premier tour (faux refus au pre-push de `main` après
deux fusions empilées sur la même skill, reproduit ; quatre cassures invisibles aux tests), PASSE
au second. Le pre-push de `main` contrôle désormais chaque commit de premier parent contre son
premier parent ; `origin/main` absente (premier envoi) : contrôle sauté et dit.

Recompte du 2026-12-08 (registre/0034) : `cout_reel` passe de 543 à 668. 543 était la somme des
compteurs `subagent_tokens`, sous-agents seuls ; 668 compte la session du chantier et ses
sous-agents, chaque réponse une fois. Commande : `python -I modele/outils/cout_chantier.py
--branche chantier/0025` ; sortie, liste des sessions omise :

```
fichiers lus : 1 session, 3 sous-agents, 0 ligne illisible
période : du 2026-12-08T08:53:28Z au 2026-12-08T09:53:11Z
total : 668 (667790 tokens : entrée, création de cache, sortie)
cache : 17561 (17561248 tokens lus en cache, hors total)
contexte le plus long : 200 (199625 tokens), session
rôles :
  session : 196 (196135)
  tests : 111 (110792)
  code : 67 (66554)
  revue : 202 (202281)
  corrections : 92 (92028)
reprise : 37 % après la coupure du 2026-12-08T09:23:06Z, premier rendu NE PASSE PAS d'une revue : Revue à froid du chantier 0025
```

Écart 668 / 50 = ×13,36.

## Reste

- Une base mal formée (`Version 1.0. Texte`) compte comme sans version : toute version est
  acceptée. Ne se reproduit plus, le critère 1 refusant toute tête mal formée.
- Une branche antérieure envoyée depuis un worktree qui a le script est refusée par la forme
  sans le conseil « intégrer main ».
- Pre-push : un envoi forcé de `main` dont le SHA distant est inconnu en local n'est pas contrôlé,
  sans le dire ; un `origin/main` local en retard peut faire refuser à tort une branche qui a
  intégré un `main` local non envoyé (deux pas). La CI rattrape le premier, le second est rare.
- Le contrôle ne joue au `pre-push` du poste qu'une fois la branche fusionnée : le hook lu est
  celui du dossier principal.
- Les branches ouvertes qui touchent une skill sans monter sa version seront refusées par la CI
  dès qu'elles auront intégré `main`.
- À tester : la mesure promise (refus du contrôle et corrections avant fusion, sur les dix
  fusions suivantes).

## Tranché

- 2026-12-08, l'auteur du dépôt : la règle d'incrément vit dans le message de refus du contrôle
  et dans `guide/outillage.md`, pas dans `CLAUDE.md` (point 3 de « À faire » remplacé).
- 2026-12-08, l'auteur du dépôt : le contrôle joue aussi au `pre-push` du dépôt (accord donné pour
  modifier `.githooks/pre-push`).
- 2026-12-08, l'auteur du dépôt : pas de version figée par projet (point 4 écarté) : un poste n'a
  qu'une version de chaque skill, la ligne `Version` et le CHANGELOG disent ce qui a changé.
- 2026-12-08, l'auteur du dépôt : tout le dossier d'une skill compte, `evals/` compris.
- 2026-12-08, l'auteur du dépôt, spec validée : « il faut distinguer évolution majeure et
  mineure ». Le contrôle n'accepte qu'un pas mineur ou un pas majeur, et dit lequel (critère 2).
