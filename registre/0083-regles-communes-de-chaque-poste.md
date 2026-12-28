# 0083 — Les règles communes, les mêmes sur chaque poste

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-28` | 1080 | 1003 | `claude-opus-5-6`, `claude-sonnet-5-6`, `claude-haiku-5-5` |

Méthode : skill complète

Réservée le 2026-12-28 par registre/0081 (« Tri », « Chantiers »), échec E-114. Lancée le même jour en session à part, à la
demande de l'auteur, skill chantier 1.19, branche `chantier/0083`, partie de `c36423e`. La session maître mène
registre/0084 en même temps : `global/skills/` n'est pas touché ici.

## Constat

`global/CLAUDE.md` est copié dans `~/.claude/CLAUDE.md`, pas relié : sa section Environnement est propre au poste. Quand le
fichier existe déjà, les installateurs posent le modèle à côté, « Fusionner à la main », et rien ne dit ensuite ce qui
manque. Le second poste de l'auteur n'avait ni « Commandes longues », ni l'interdit de contourner un crochet. Vu par
hasard.

## But

Quand le `CLAUDE.md` global d'un poste n'a pas une règle de `global/CLAUDE.md`, le poste le dit, avec le nom des règles
absentes, sans jamais écraser ni modifier ce fichier.

## Mesures avant de choisir

Sur le poste qui a toutes les règles, script jetable, lecture seule, sections Environnement exclues (2026-12-28) :

- 14 règles communes ; 5 y sont mot pour mot, 9 reformulées ou fusionnées.
- Reconnaître une règle par ses mots communs (part des mots de la règle retrouvés dans la ligne la plus proche) : de 0,45 à
  1,00 quand la règle est là, de 0,20 à 0,65 quand on retire sa ligne. Les deux plages se recouvrent : aucun seuil ne
  sépare une règle reformulée d'une règle absente.
- `python -B outils/signal_demarrage.py --projet .` : 0,17 s.

## Ce qui existe déjà

Documentation de Claude Code, page « memory », lue le 2026-12-28 :

| Candidat | Constat | Suite |
|---|---|---|
| `~/.claude/rules/` | chargé dans tous les projets au démarrage ; liens symboliques admis, jonctions Windows non citées | possible : relier les règles au lieu de les comparer, posé au questionnaire |
| ligne `@chemin` dans `~/.claude/CLAUDE.md` | admise hors du projet, sans demande d'accord | même option |
| commentaires HTML en bloc | retirés avant l'envoi au modèle ; en fin de ligne : non dit | identifiants dans les fichiers : possible |
| comparaison entre postes | rien d'intégré n'est décrit | à écrire |

## Lancement

`python modele/outils/cout_chantier.py --ecart registre`, skill complète : écart médian ×1,45 ; session 456, spec 187, tests
262, code 127, revue 600, revue par tour 186, tours 3,5.

| Rôle | Estimé | Pourquoi |
|---|---|---|
| session | 300 | un seul mécanisme, plus petit que les cinq de la médiane |
| spec | 90 | une relecture |
| tests | 200 | deux agents : les tests, puis les cassures et le contrôle de masse |
| code | 80 | un module neuf, trois appels |
| revue | 370 | deux tours à 186 |
| corrections | 40 | un retour |
| essai, autre | 0 | essais joués par la session |

Écart médian à ×1,45, sous le seuil de contrôle. Découpe : un seul mécanisme.

Idées : pas de backlog. `grep -n remplacer registre/0*.md`, filtré sur `global/|signal|maj-main|installer` : aucune copie à
remplacer.

Architecte : appelée, cas 1, `carte.py --racine .` : aucun fichier de blocs. Plafond du dépôt : 500 lignes par fichier.
`wc -l` : `outils/signal_demarrage.py` 165, `global/hooks/maj-main.py` 274, `outils/test_maj_main.py` 285. Une seule place
possible, un module neuf dans `outils/` ; structure relue avec la spec, comme pour registre/0079.

État de référence : CI verifier-depot 52304321888, verte, sur `c36423e`.

## Tranché

Questionnaire du 2026-12-28, l'auteur, « Question par question » :

1. Principe : « Signaler », pas relier.
2. Où : « Installation et démarrage », au démarrage là où le signal parle déjà (ce dépôt, un projet qui a un
   `JOURNAL_METHODE.md`).
3. Reconnaître : « Tri noté une fois » : mot pour mot reconnu seul, le reste noté « reportée » ou « écartée » dans un
   fichier du poste ; une règle qui change dans le dépôt revient.
4. Spec, à une question à part du même jour : « Valider ».

## Spec

Spec relue par un sous-agent neuf : 12 points (4 bloquants, 6 à corriger, 2 de trop), tous repris, plus son avis de
structure : le script vit dans `global/`, à côté de `declarer_hooks.py`.

Fichiers : `global/regles_poste.py` (créé), `outils/signal_demarrage.py`, `global/installer.ps1`, `global/installer.sh`,
`global/hooks/maj-main.py` (docstring seule), `outils/test_regles_poste.py` (créé), `outils/test_migrations.py` et
`outils/test_maj_main.py` (fixtures), `outils/tester_installateur.sh`, `.github/workflows/controles.yml` (le nouveau test),
`guide/outillage.md`, `CHANGELOG.md`, `ECHECS.md`, cette fiche.

Python 3.8, bibliothèque standard seule. Dossier du poste : `--poste`, sinon `CLAUDE_CONFIG_DIR`, sinon `~/.claude`.

1. **Lire les règles.** Une règle est une puce (`-`, `*` ou `+`) au bord gauche, avec ses lignes en retrait. Un titre `#` ou
   `##` ouvre une section. Hors règle : bloc de code, commentaire HTML qui commence une ligne, texte sans puce. Une ligne
   vide ne ferme pas la règle ; une ligne non vide au bord gauche la ferme. Dans `global/CLAUDE.md`, la section
   Environnement ne compte pas. BOM et CRLF admis. Zéro règle lue dans `global/CLAUDE.md` est une erreur.
2. **Reconnaître.** Présente : la même règle, espaces réunis et Unicode en NFC, à n'importe quel endroit du `CLAUDE.md` du
   poste. Sinon notée : son empreinte (SHA-256 du texte normalisé) est dans `regles-communes.json` du dossier du poste, à
   l'état `reportée` ou `écartée`. Sinon absente. Un texte changé dans le dépôt change l'empreinte : la règle revient.
3. **`python global/regles_poste.py`** : le compte des règles présentes, reportées, écartées et absentes ; chaque absente avec
   son identifiant (6 premiers caractères de l'empreinte), sa section et son texte entier ; chaque notée en une ligne
   courte, avec identifiant et état ; s'il y a des absentes, les deux commandes de tri, avec `--poste` quand le dossier
   n'est pas celui par défaut. Sortie en UTF-8. Code 0, absentes ou non.
4. **`--reportee ID…`, `--ecartee ID…`** : notent, avec le texte et la date, puis impriment le même état. Tout ou rien : un
   identifiant inconnu, ambigu ou donné aux deux options sort en 2 sans rien écrire. Écriture par fichier temporaire puis
   remplacement. Noter de nouveau change l'état.
5. **Gardes.** Le `CLAUDE.md` du poste n'est jamais ouvert en écriture. Un `regles-communes.json` illisible ou d'une autre
   forme arrête tout, code 2, sans l'écraser. `CLAUDE.md` du poste absent : le dire, avec « lancer l'installateur », code
   0 en lecture, 2 pour un tri. `CLAUDE.md` illisible ou pas en UTF-8 : le dire, code 2. Les fonctions lèvent une exception ;
   seul le point d'entrée sort en 2.
6. **Au démarrage.** `signal_demarrage.py`, dans ses deux modes, ajoute en dernier une ligne au plus : `vibe-coding : N
   règle(s) commune(s) absente(s) du CLAUDE.md de ce poste (<section> « <premiers mots> » ; …) : python
   global/regles_poste.py, dans le dépôt du modèle.` Toutes les absentes y sont nommées, 50 caractères de texte au plus
   chacune, coupés entre deux mots. Aucune absente : rien. Pas de
   `CLAUDE.md` : une seule ligne, « aucun CLAUDE.md sur ce poste, lancer l'installateur ». Une erreur se dit en une ligne et n'enlève pas les autres. Le
   code du hook ne change pas.
7. **À l'installation.** Quand le `CLAUDE.md` existe et n'est pas remplacé, l'installateur lance l'état du point 3 sur la
   destination, en simulation aussi. Un échec, `python` introuvable compris, s'affiche et n'arrête pas l'installation.

### Critères

- C1 : point 1, chaque cas ; sur le vrai `global/CLAUDE.md`, autant de règles que de puces hors Environnement.
- C2 : présente à une autre section, espaces et CRLF différents ; un mot changé : absente ; dans un commentaire ou un bloc
  de code du poste : absente.
- C3 : notée reportée ou écartée : plus d'alerte ; texte changé dans le dépôt : revient.
- C4 : tout ou rien du tri ; états changés ; JSON cassé jamais écrasé.
- C5 : octets du `CLAUDE.md` du poste identiques après chaque commande et chaque installateur.
- C6 : ligne de démarrage dans les deux modes, par le hook ; rien si tout est présent ou noté ; erreur isolée.
- C7 : `installer.sh` nomme la règle retirée, plus après le tri ; `installer.ps1`, essai dans un dossier jetable ; échec du script : le reste s'installe.
- C8 : garde `--disque` à 0, CI verifier-depot verte.

Règle existante réutilisée : le signal au démarrage (registre/0052). Hors ligne, délai, erreur du script, `-B` : portés par
le hook, inchangés, tests B5 à B10. Projet sans journal : aucun lancement, inchangé.

Contrôle de masse : dû, analyse de texte. Propriété : une règle insérée telle quelle dans un `CLAUDE.md` tiré au hasard, hors
bloc de code et hors commentaire, suivie d'une puce, d'un titre ou de la fin du fichier, est présente ; dans un bloc ou un
commentaire, elle est absente.

Limite acceptée au tranché : une règle notée « reportée » puis effacée du poste ne revient pas. Le guide le dit.

Structure : un module neuf d'environ 180 lignes ; `signal_demarrage.py` 165 → environ 180 ; plafond 500. La logique ne va
pas dans le hook : une erreur y couperait les autres lignes. Fixtures : `batir_modele` pose un `global/CLAUDE.md` et un
dossier de poste à jour, visé par `CLAUDE_CONFIG_DIR` ; aucun test ne lit le vrai `~/.claude`.

## Construction

- **Tests d'abord**, agent neuf : 35 tests dans `outils/test_regles_poste.py`, 5 dans `outils/test_maj_main.py`, une section
  du banc de l'installateur. Les 40 rouges par comportement absent. Aucune assertion ancienne changée, fixtures seules.
- **Code**, agent neuf, vert au premier rendu : `global/regles_poste.py` 281 lignes pour 180 prévues,
  `outils/signal_demarrage.py` 180. Choix hors plan : identifiant de 6 caractères au moins, casse ignorée, cherché parmi
  toutes les règles du dépôt ; un bloc de code en retrait reste dans sa règle, un commentaire en retrait en sort ; dans les
  notes, seul `etat` est exigé ; `--poste` affiché en chemin absolu.
- **`installer.ps1`**, dossier jetable, `CLAUDE.md` intact à chaque fois : simulation, installation, notes cassées, code 0,
  liste ou erreur affichée, jonctions posées. Sans `python` : message, skills et hooks reliés, puis code 1 à la déclaration
  des hooks, comme avant ce chantier.
- **Gestes du guide**, script jetable, 5 états du `CLAUDE.md` × 6 états des notes × 4 gestes, deux fois de suite : 240 cas,
  0 faute, 174 arrêts voulus.
- **Sur le vrai poste**, en lecture seule : 5 présentes, 9 absentes, comme la mesure de départ. Signal : 0,34 s.

### Cassures

Agent neuf, une à la fois, 51 : 18 vues par les tests déjà là, 31 par les 26 tests ajoutés (`outils/test_regles_poste_bords.py`),
2 sans effet observable. `git diff --exit-code` à 0 après chacune.

| Famille | Fonctions cassées | Exemples | Test qui rougit |
|---|---|---|---|
| 1. bornes | `lire`, `hors_bloc`, `lire_regles`, `lire_notes`, `debut`, `etat`, `trouver`, `ligne_signal` | `<=` → `<` à 50 caractères ; 6 → 1 caractère ; pluriel à partir de 3 | `c6_coupe_a_50`, `identifiant_de_5_caracteres` |
| 2. absent, type | `fermer`, `lire`, `dans_le_bloc`, `hors_bloc`, `lire_regles`, `lire_texte`, `regles_du_modele`, `poste_par_defaut`, `lire_notes`, `classer`, `commandes`, `ecrire_notes`, `ligne_signal`, `signal_regles` | BOM gardé ; variable vide ; `etat` non vérifié | `bom_admis`, `variable_vide`, `etat_inconnu` |
| 3. combinés | `fermer`, `lire`, `dans_le_bloc`, `hors_bloc`, `lire_regles`, `lire_texte`, `classer`, `debut`, `etat`, `trouver`, `noter`, `principal`, `signal_demarrage.principal` | notée avant présente ; même identifiant aux deux options ; ambigu accepté | `presente_et_notee`, `c4_tout_ou_rien`, `c4_ambigu` |
| 4. hors plan | `dans_le_bloc`, `hors_bloc`, `empreinte`, `regles_du_modele`, `lire_notes`, `commandes`, `trouver`, `noter`, `signal_demarrage.principal` | bloc en retrait perdu ; casse non ignorée ; ligne en premier | `bloc_en_retrait_garde`, `c6_modele_ligne_en_dernier` |
| 5. geste | `commandes`, `ecrire_notes`, `noter`, `principal`, `installer.ps1` | temporaire laissé ; second tri efface le premier ; barre finale du dossier | `ecriture_interrompue`, `c4_noter_de_nouveau`, `ps1_dossier_avec_espace` |

Sans effet : `ajouter`, liste vide au lieu de `None`, jamais vide ; `noter`, un dossier au nom des notes échoue aussi à
l'écriture. `installer.sh` : non cassé, le banc de la CI le joue.

Contrôle de masse, `python -m unittest outils/test_regles_poste_masse.py`, graine 83 : 20 000 fichiers, lecture naïve et code
d'accord ; 3 335 règles insérées hors bloc et hors commentaire, toutes présentes ; 2 431 dedans, toutes absentes.

## Revue

| Tour | Verdict | Portée | Défauts | Tests manquants | Même famille ou né d'une correction |
|---|---|---|---|---|---|
| 1 | PASSE SOUS RÉSERVE | complet | 3, de texte | 3 | sans objet |

Tour 1, sur `0eaa4ca`, CI verifier-depot 52311478733 verte. Repris : le guide dit de recopier la puce entière ; le tableau du
guide nomme le script ; une phrase du « Reste » était fausse ; deux tests ajoutés pour les trois cassures non vues (temporaire
hors du dossier du poste, erreurs hors UTF-8, « ambigu » et « inconnu » échangés). Non testé, sans effet établi : les deux
réglages de console d'`installer.ps1`. Autres endroits qui parlent de ce report, `git grep -nE "recopi|report(e|er|ent) à la
main" -- guide README.md CHANGELOG.md global` : `guide/migration.md`, trois lignes, rien à changer.

## Clôture

`main` a avancé pendant le chantier (registre/0084) : intégrée une fois, deux conflits de texte sur des lignes voisines,
`CHANGELOG.md` et `ECHECS.md`, les deux côtés gardés, aucun code touché. Tests rejoués ensuite sur le poste : 157, verts
(`python -m unittest`, six fichiers).

`python modele/outils/cout_chantier.py <session>`, relevé avant l'envoi final :

```
total : 1003 (1003416 tokens : entrée, création de cache, sortie)
cache : 11158 (11158258 tokens lus en cache, hors total)
rôles :
  session : 279 (279166)
  spec : 124 (124458)
  tests : 311 (310940)
  code : 138 (137910)
  revue : 151 (150942)
reprise : 0 %, aucune revue NE PASSE PAS
```

| Rôle | Estimé | Réel |
|---|---|---|
| session | 300 | 279 |
| spec | 90 | 124 |
| tests | 200 | 311 |
| code | 80 | 138, dont 29 pour la lecture d'une documentation, classée là par l'outil |
| revue | 370 | 151, un tour au lieu de deux |
| corrections | 40 | 0, par la session |

1003 / 1080 = ×0,93. Remontées : 0. Tours de revue : 1. Écart médian de la méthode, celui-ci compris : ×1,45.
Décisions hors spec : les choix de « Construction ». Hors de la zone donnée par la session maître : `guide/outillage.md`, pour
documenter la commande, et `.github/workflows/controles.yml`, pour jouer les tests.

## Reste

- Lecture du Markdown, cas rares : un ` ``` ` en retrait de 4 est pris pour une clôture, `<!-->` pour un commentaire ouvert.
  Une règle peut alors être dite absente à tort, ce que le tri règle, ou présente à tort dans un bloc de code.
- Les commandes affichées disent `python` ; sous macOS et Linux, c'est souvent `python3`.
- Défaut antérieur : `installer.ps1 -Destination "<dossier avec espace>\"`, barre finale comprise, s'arrête à la déclaration
  des hooks, code 2.
- Mesure : sur chaque poste, le tri fait, puis zéro alerte jusqu'à la prochaine règle changée.
