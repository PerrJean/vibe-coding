# 0080 — La lecture d'un projet ne voit pas tous ses interdits

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `outils` | `en cours` | 1200 | | |

Méthode : skill complète

Réservée et écrite le 2026-12-28 par la session maître, à la clôture de registre/0073, « Reste ». Lancée le même jour à la demande de
l'auteur, en session à part, avec registre/0057, skill chantier 1.20, branche `chantier/0080`, partie de `449a095`. Nature
passée de `defaut` à `chantier`, étape de `global` à `outils` : le script vit dans `outils/`.
Liens : registre/0029, registre/0057, registre/0073.

## Constat

`outils/lecture_projet.py` lit un projet en respectant les interdits de lecture qu'il déclare. Depuis registre/0073, il les
cherche dans `CLAUDE.md` (racine ou `.claude/`), `.claude/rules/` et `.claude/settings.json`. Restent hors de sa vue, relevés
au tour 2 de la revue de registre/0073 :

- un fichier importé par `@` dans un `CLAUDE.md` ;
- `AGENTS.md` ;
- le `CLAUDE.md` ou le `.claude/` d'un sous-dossier.

Un interdit écrit là se perd sans avertissement. Le défaut est antérieur à registre/0073, et la limite est écrite en tête du
script. Risque borné : l'outil n'ouvre que les fichiers de sa liste locale.

À y joindre, trouvé au tour 3 : `"deny": null` dans `settings.json` arrête la lecture par une trace Python, sans message clair.

## À faire

À trancher au questionnaire du chantier.

- **A.** Lire ces sources. Demande de dire d'abord à quel dossier se rapporte un interdit importé ou écrit dans un sous-dossier.
- **B.** Sans les lire : arrêter la lecture, ou avertir, quand le projet en contient une.
- Dans les deux cas : un message clair pour un `settings.json` à la forme inattendue.

## Mesure

Sur les projets de la liste locale : nombre de ces sources présentes, et d'interdits qu'elles portent.

### Relevé du 2026-12-28

Script jetable, lecture seule, à la tête de la branche lue, nombres seuls ; un fichier interdit n'est pas ouvert :

| Projet | Fichiers suivis | `AGENTS.md` | `CLAUDE.md` ou `.claude/` de sous-dossier | Imports par `@` | Interdits portés |
|---|---|---|---|---|---|
| A | 1187 | 0 | 0 | 0 | 0 |
| C | 70 | 0 | 0 | 0 | 0 |
| D | 530 | 0 | 0 | 0 | 0 |

Aucun interdit perdu à ce jour. Les fichiers de la liste locale : 275 en tout, aucun refusé.

## Lancement

`python modele/outils/cout_chantier.py --ecart registre`, skill complète : écart médian ×1,45 ; session 430, spec 182, tests 311,
code 138, revue par tour 161, tours 3.

| Rôle | Estimé | Pourquoi |
|---|---|---|
| session | 350 | deux petits mécanismes |
| spec | 100 | une relecture |
| tests | 250 | deux agents : les tests, puis les cassures et le contrôle de masse |
| code | 90 | un module neuf, deux scripts touchés |
| revue | 320 | deux tours à 161 |
| corrections | 50 | un retour |
| essai | 0 | joué par la session |
| autre | 40 | une lecture de documentation |

Écart médian à ×1,45, sous le seuil de contrôle. Découpe : deux mécanismes, posée au questionnaire. Idées : pas de backlog ;
`grep -n remplacer registre/0*.md | grep -E "lire_projets|lecture_projet"` : rien.

Architecte : appelée, cas 1, `carte.py --racine .` : aucun fichier de blocs. Plafond du dépôt : 500 lignes par fichier. `wc -l` :
`lire_projets.py` 421, `lecture_projet.py` 177, `tester_lire_projets.py` 431. Avis : l'inscription (0057) dans un script neuf et autonome,
`outils/inscrire_projet.py` ; la recherche des sources (0080) dans
`lecture_projet.py` ; les tests neufs dans des fichiers à part. Relu avec la spec.

État de référence : CI verifier-depot 52328607970, verte, sur `449a095`.

## Documentation lue

[Page memory](https://code.claude.com/docs/en/memory.md) et [page permissions](https://code.claude.com/docs/en/permissions.md)
de Claude Code, 2026-12-28 : un import se résout depuis le fichier qui le porte ; un `@` entre accents graves n'importe rien ;
les espaces s'échappent par une barre oblique inverse ; un import peut viser le dossier personnel ou un chemin absolu.
`AGENTS.md` est lu sans import quand aucun `CLAUDE.md` n'existe. Le `CLAUDE.md` et les règles d'un sous-dossier se chargent à la
demande. `CLAUDE.local.md` et `.claude/settings.local.json` comptent aussi, d'ordinaire hors de git.

## Spec (0080)

Spec relue par un agent neuf avant validation : 12 points, tous repris.

**Source hors de vue** : un endroit où le projet peut écrire un interdit et que l'outil ne lit pas. Cherchée dans l'arbre git du
commit lu, sans égard à la casse :

1. `AGENTS.md`, `CLAUDE.md`, `CLAUDE.local.md`, dans tout dossier, sauf les deux `CLAUDE.md` déjà lus ;
2. dans tout `.claude/` : `settings.local.json` ; dans le `.claude/` d'un sous-dossier : aussi `settings.json`, `rules/**/*.md`, et
   `.claude` ou `rules` lui-même s'il est un lien ;
3. un import dans un texte déjà lu (`CLAUDE.md`, règles) : un `@` qui ne suit ni lettre, ni chiffre, ni accent grave, puis un chemin,
   espaces échappés compris, ponctuation finale et `#ancre` ôtées, barres inverses normalisées, résolu depuis le dossier du fichier.
   Il compte si sa cible est un fichier ou un lien de l'arbre, si son chemin passe par un lien, s'il sort du projet (`~`, chemin
   absolu, `..`), ou s'il finit par `.md`. Le reste (`@equipe`, `@types/node`) n'est pas un import. Un bloc de code n'est pas exclu :
   au pire, un arrêt de trop.

Une source ou une cible déjà lue par l'outil ne compte pas ; de même un lien vers elle, cas courant d'`AGENTS.md` lié à `CLAUDE.md`.

**Arrêt** : une source hors de vue non confirmée arrête la commande entière, comme toute `Erreur`, avant toute sortie sur ce projet : code
1, rien de marqué. Le message nomme la lettre, le commit examiné et chaque source, et dit la suite : les regarder ; recopier leurs
interdits dans le `CLAUDE.md` du projet, sous la forme que l'outil reconnaît, « Ne lis jamais `chemin/depuis/la/racine` », sans joker ;
puis confirmer par la commande qu'il donne. L'outil n'ouvre pas ces fichiers ; d'un lien, il lit la seule cible.

**Confirmer** : `--sources-vues COMMIT`, avec un seul `--projet`. Ajoute à la liste locale les sources de ce commit, pas celles de la
tête : une source arrivée depuis arrête encore. Affiche les sources confirmées et les interdits que l'outil reconnaît à la tête, ne lit
rien d'autre, sort en 0. COMMIT est un ancêtre de la branche, ou sa tête. Refusé avec `--marquer`, `--jusqua`, `--depuis` ou
`--depuis-date` : code 1. Champ `sources_vues` du projet : une liste de textes, « empreinte git, espace, chemin résolu ». Pour un lien,
l'empreinte est suivie de celle de sa cible. Pour une cible hors de l'arbre : « - » et le chemin résolu, ou tel qu'écrit s'il sort du
projet. Une source dont le contenu change n'est plus confirmée.

**`settings.json` à la forme inattendue** : `permissions` ou la racine qui n'est pas un objet, `deny` qui n'est pas une liste de textes
(`null`, texte seul, objet, nombre dans la liste) : arrêt, code 1, message qui nomme le fichier et ce qui ne va pas. `permissions` ou
`deny` absent : aucun interdit, comme avant.

**Refus `Read(...)` déjà perdus** (trouvés à la relecture, dans la fonction que ce chantier modifie ; entrée validée par l'auteur) :
`Read(secret.md)` et `Read(prive/**)` ne protègent rien à la racine, `Read(./prive)` ne protège pas son contenu, `Read` seul est ignoré.
Désormais : un motif sans dossier de départ vaut aussi à la racine, un motif de dossier vaut pour son contenu, `Read` seul refuse tout.

**Skill prendre-en-compte 1.2** : à l'étape 2, une ligne pour cet arrêt : montrer les sources à l'utilisateur, attendre qu'il les ait
vues, ne jamais confirmer sans lui.

Limites écrites en tête du script : les imports d'une source confirmée ne sont pas suivis ; une cible hors de l'arbre est confirmée par
son seul nom ; d'un lien vers un lien, seule la première cible compte ; les fichiers absents de git ne se voient pas.

### Critères

- S1 : chaque sorte des points 1 et 2, seule dans un projet, arrête la lecture : code 1, lettre, commit et source nommés, aucun contenu
  affiché ; à plusieurs projets, la commande s'arrête et `--marquer` n'écrit rien.
- S2 : import vers un fichier de l'arbre (depuis `CLAUDE.md`, `.claude/CLAUDE.md` et une règle, résolu depuis son dossier), hors du
  projet, vers un `.md` absent, avec espace échappé, barre inverse, autre casse, ponctuation, à travers un dossier lié : arrêt.
- S3 : `@equipe` même si le dossier `equipe/` existe, `@types/node`, une adresse e-mail, un `@` collé à un accent grave, un import vers
  une règle déjà lue, `AGENTS.md` lié à `CLAUDE.md`, un fichier d'une skill de sous-dossier : aucun arrêt.
- S4 : `--sources-vues` confirme, la lecture suivante passe ; s'arrêtent de nouveau : contenu changé, cible d'un lien changée, source
  arrivée après le commit confirmé, même nom d'import depuis un autre dossier ; `--jusqua` : les sources des deux commits comptent.
- S5 : `--sources-vues` sans `--projet`, avec deux, avec une option refusée, ou sur un commit inconnu ou hors branche : code 1, liste
  inchangée ; projet jamais modifié ; les interdits reconnus sont affichés.
- S6 : chaque forme inattendue de `settings.json` : `Erreur` claire, aucune trace Python ; `deny` absent ou vide : lecture normale.
- S8 : les quatre formes de refus `Read` ci-dessus refusent ; un fichier voisin (`public/secret.md.txt`, `privee/a.md`) reste lisible.
- S7 : tous les essais existants restent verts sans changement.

Règles existantes réutilisées : lien ou texte pas en UTF-8 (sans objet : une source hors de vue n'est jamais ouverte) ; BOM, casse
(S1) ; interdits de la tête et du commit lu (S4) ; révision introuvable, `Erreur` (S7).
Contrôle de masse dû : la recherche des imports. Des textes tirés à graine fixe, avec ou sans import, comparés à ce qu'on y a mis.
Fichiers : `outils/lecture_projet.py` (177 lignes, + 130), `outils/lire_projets.py` (421, + 55), plafond 500 ;
`outils/test_sources_hors_de_vue.py`, neuf ; `.github/workflows/controles.yml`, une étape pour les deux
fichiers de test neufs.

## Tranché

- 2026-12-28, l'auteur du dépôt, au questionnaire commun avec registre/0057, « Question par question » : une source d'interdits hors
  de vue, « S'arrêter et le dire » ; livraison, « Les deux ensemble ».
- 2026-12-28, l'auteur du dépôt : spec de registre/0080 et registre/0057, « Valider » ; les refus `Read(...)` bien lus mais sans effet,
  « Corriger maintenant ».
