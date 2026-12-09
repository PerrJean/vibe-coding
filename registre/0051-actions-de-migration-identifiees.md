# 0051 — Actions de migration identifiées, avec leur mesure

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `guide` | `clos 2026-12-09` | 200 | 622 | `claude-opus-5-5` |

Ouverte le 2026-12-09 par la session maître, non lancée. Origine : une proposition de l'auteur, née dans la session du chantier 0048, en trois fiches, une par mécanisme (celle-ci et les deux autres parmi 0051, 0052 et 0053).

Lancée le 2026-12-09 en session à part d'une session maître, branche `chantier/0051`, partie de
main `be82c29`, dans le worktree de la session (pas de worktree de plus). Suivent 0052 et 0053,
chacune partie de la précédente. En parallèle : 0049 (skill architecte, construire-ecran) ; le
CHANGELOG, le guide de migration et `ECHECS.md` sont partagés.

Texte seul (skill chantier 1.11, « Texte seul (à l'essai) ») : le guide, le gabarit du journal,
`ECHECS.md`, le CHANGELOG, la fiche ; aucun script. Estimation brute, sans l'écart médian, point
par point : spec et relecture 50 ; table des actions et marche à suivre 40 ; gabarit, outillage
et tour de contrôle 30 ; échec et CHANGELOG 10 ; revue 50 ; fiche et clôture 20. Somme 200.
Étapes 5 et 6 sautées ; à leur place, la garde et le contrôle des versions des skills.

Écart médian, pour mémoire, `python -I modele/outils/cout_chantier.py --ecart registre`
(2026-12-09) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0037, clos 2026-12-08 : cout_estime 802, cout_reel 180, ×0,22
  0038, clos 2026-12-08 : cout_estime 855, cout_reel 464, ×0,54
  0039, clos 2026-12-08 : cout_estime 543, cout_reel 403, ×0,74
  0046, clos 2026-12-09 : cout_estime 352, cout_reel 732, ×2,08
  0048, clos 2026-12-09 : cout_estime 250, cout_reel 303, ×1,21
médiane : ×0,74
```

Découpe : déjà faite, une fiche par mécanisme (0051 le format, 0052 le hook, 0053 le tri).
Idées du backlog : ce dépôt n'en tient pas ; aucune ligne « remplacer » dans les « Reste » du
registre (`grep -rn "remplacer" registre/ | grep -i "par .*module"` : seuls les constats de
0051 à 0053, qui citent la règle). Architecte : non requis (texte seul, aucun code).

État de référence : `python .githooks/garde_publication.py --disque` sort en 0 sans message ;
`python outils/controler_versions_skills.py` : « aucune skill modifiée, accepté ».

## Discipline (entrer)

1. **Échec** : E-90, vécu, ce dépôt et le projet A ; un seul projet, tout entre « à l'essai ».
2. **Plus léger** : le signal au démarrage (0052) et le tri (0053) lisent ce format par script ;
   restent écrits ici le format des identifiants et la puce où le projet les note.
3. **Pour qui** : la session d'un projet qui migre ; la session de ce dépôt qui écrit une action.
   Lieu : le guide de migration (lu à la migration) et le gabarit du journal.
4. **Un seul endroit** : la puce 7 complète le bloc de vague (gabarit) ; la marche à suivre garde
   la procédure ; rien dans les `CLAUDE.md`.
5. **Forme** : impératif dans le gabarit, descriptif dans le guide.

## Constat

| Sens | Quoi | Automatique ? |
|---|---|---|
| dépôt → projet | skills et hooks | oui : reliés à `~/.claude`, mis à jour au démarrage par `global/hooks/maj-main.py` |
| dépôt → projet | fichiers copiés, actions côté projet | non : `guide/migration.md` doit être lu par une session du projet |
| projet → dépôt | constats, mesures | à moitié : la skill de dépôt prendre-en-compte lit et trie, sur demande |

Cas déclencheur : la skill chantier 1.11 (registre/0048) suppose au backlog du projet un type de ligne « refacto » et des lignes « remplacer X par le module partagé ». Cette action côté projet n'est écrite qu'en prose, dans la section `global/` du guide de migration. Le projet A a reçu la skill à la fusion, sans ce type de ligne : l'action lui a été transmise à la main le 2026-12-09.

Écarté pour les trois fiches : la migration appliquée automatiquement (elle modifierait des fichiers adaptés par le projet sans l'accord de l'humain), le tri automatique des retours (il ne passerait pas par le questionnaire de l'auteur), une tâche planifiée (le signal au démarrage ne coûte rien quand il n'y a rien).

## À faire

- Chaque section de version de `guide/migration.md` gagne une ligne par action à faire dans le projet : un identifiant stable (par exemple `M48-1`, fiche et rang), l'action, la mesure attendue en retour.
- Les actions couvrent aussi celles qui ne touchent aucun fichier copié : type de ligne au backlog, fichier propre au projet.
- Le projet note chaque identifiant appliqué dans le bloc de vague de son `JOURNAL_METHODE.md` (tranché) : une puce de plus dans le gabarit du modèle, ou la puce « Mesures pour le modèle » élargie ; à trancher à la spec, avec une ligne de migration.
- Première ligne : `M48-1`, le type de ligne « refacto » au backlog.

## Spec

Écrite par la session (texte seul), à partir de la fiche, de la consigne de la session maître et
de la proposition née dans la session 0048 ; relue avant l'écriture par un sous-agent neuf (rôle
spec) : 11 points, dont 1 bloquant (faux signaux pour un projet ouvert entre deux versions), tous
repris.

1. **Identifiant** : `M<numéro de la fiche d'origine, sans les zéros de tête>-<rang dans la
   fiche>` : `M48-1` pour la première action née de registre/0048. Un identifiant ne change
   jamais et ne se réemploie pas. Une action retirée garde sa ligne, sa colonne « À faire »
   commençant par « (retirée) » ; les lecteurs la sautent.
2. **Table des actions** : chaque section de version de `guide/migration.md`, à partir de « De 4.7
   à la version suivante (à paraître) », finit par la phrase « Actions à noter au journal : » et
   une table de trois colonnes : `Action` (l'identifiant entre backticks), `À faire dans le
   projet` (une phrase, qui renvoie à la ligne du tableau des fichiers quand il y en a une),
   `Mesure attendue en retour` (ce que le projet relève, avec quelle commande, ou « aucune »).
   Aucune cellule ne contient de barre verticale. Une ligne par action, fichiers copiés compris,
   et aussi les actions qui ne touchent aucun fichier copié (type de ligne au backlog, fichier
   propre au projet). Les sections plus anciennes ne reçoivent pas d'identifiants : un projet qui
   les doit encore est signalé par l'écart entre sa version et celle du modèle (registre/0052).
3. **Les actions de la section à paraître** :
   - `M42-1` : un projet de code sans `blocs.json` l'écrit par la skill architecte avant son
     prochain chantier de code ; mesure : au chantier suivant, « architecte : non requis » ou son
     cas ;
   - `M45-1` : `verifier` et `.githooks/lancer_tests.py` horodatés ; mesure : `./verifier
     --mesures`, médiane et maximum des trois étapes les plus lentes ;
   - `M46-1` : la ligne « chercher-l-existant » du `CLAUDE.md` ; mesure : au prochain outil,
     script ou skill écrit au projet, la skill chargée ou non ;
   - `M46-2` : la sixième puce du bloc de vague ; mesure : aucune ;
   - `M48-1` : le type de ligne « refacto » au backlog, s'il en tient un ; mesure : au premier
     chantier qui touche un fichier d'une ligne de refacto, remplacements faits et refusés ;
   - `M51-1` : la septième puce du bloc de vague, la ligne « Migrations comprises à la copie » et
     le tampon du journal tenu à jour ; mesure : aucune.
   Toute mesure autre que « aucune » revient par une sous-puce de la puce 6 du bloc de vague, qui
   nomme l'identifiant dans son premier champ.
4. **Le journal du projet** (`modele/JOURNAL_METHODE.md`) :
   - le bloc de vague gagne une septième puce, `Migrations appliquées :`, une sous-puce par action
     notée, trois champs séparés par `|` : l'identifiant ; `appliquée`, `adaptée` ou `écartée` ;
     ce qui a été fait, avec le commit, ou la raison de l'écart. « aucune » quand la vague n'en a
     pas. Le gabarit passe de « six puces » à « sept puces » ;
   - la puce 6 : le premier champ nomme l'identifiant quand la mesure vient d'une action (par
     exemple `M48-1, refacto au fil des chantiers`) ;
   - sous l'introduction, une ligne `Migrations comprises à la copie : M42-1, M45-1, M46-1, M46-2,
     M51-1.` : les actions à paraître déjà dans les fichiers du modèle, tenues pour appliquées
     chez un projet ouvert depuis ce gabarit. `M48-1` n'y est pas : le modèle n'a pas de backlog.
     À chaque version publiée, la ligne se vide (le tampon couvre les sections publiées).
5. **Version du projet** : le tampon « Modèle vibe-coding X.Y » de son journal de méthode.
   « La marche à suivre » :
   - étape 6 : à chaque migration vers une version publiée, le tampon du journal passe à cette
     version, même si le journal ne change pas d'autre façon ; une migration vers « à paraître »
     ne touche pas au tampon, les notes suffisent ;
   - étape nouvelle, après l'étape 7 : chaque action de la table, appliquée, adaptée ou écartée,
     se note par son identifiant à la septième puce ; la migration ouvre sa propre section de
     vague, `### <AAAA-MM-JJ> — Migration vers <version>`, avec son bloc (« aucun » ailleurs).
     Une action déjà faite avant les identifiants, transmise par message par exemple, se note une
     fois `appliquée`, « avant les identifiants ». Un identifiant noté ne se signale plus ; un
     identifiant d'une section postérieure à la version du projet, absent du journal, reste dû ;
   - phrase pour ce dépôt : une action qui change un fichier de `modele/` s'ajoute aussi à la
     ligne « Migrations comprises à la copie » du gabarit.
6. **Ligne de migration** pour le gabarit : une ligne `JOURNAL_METHODE.md` dans le tableau de la
   section à paraître (septième puce et tampon du journal). La ligne « Migrations comprises à la
   copie » ne se reporte pas dans un journal existant : elle ne vaut que pour une copie neuve.
7. **Guide** : `guide/outillage.md`, section du journal : sept lignes au bloc, l'exemple et la
   puce décrite ; `guide/tour-de-controle.md`, temps 4 (Relais) : la migration nomme chaque action
   par un identifiant, que le projet note dans son journal ; temps 6 (Retour) : la mesure nomme
   l'identifiant de son action. Le guide ne renvoie ni à `registre/` ni à `outils/`.
8. **Échec** : une ligne dans `ECHECS.md` (action côté projet écrite en prose seulement,
   transmise à la main au projet A). **CHANGELOG** : une entrée dans « À paraître », à l'essai,
   qui cite l'échec.

### Critères

- A1 : la section à paraître de `guide/migration.md` porte la table, six lignes, chaque
  identifiant au format `M\d+-\d+`, unique dans la page (`grep -o`).
- A2 : `M48-1` y est, et au moins une action ne touche aucun fichier copié.
- A3 : `modele/JOURNAL_METHODE.md` dit « sept puces », décrit la septième avec ses trois champs,
  et porte la ligne des migrations comprises, sans `M48-1`.
- A4 : « La marche à suivre » dit où noter un identifiant, quand le tampon du journal passe, et
  comment noter une action faite avant les identifiants.
- A5 : le tableau à paraître porte la ligne `JOURNAL_METHODE.md` de la septième puce.
- A6 : `guide/outillage.md` dit « sept lignes » et montre `Migrations appliquées` dans son
  exemple ; `guide/tour-de-controle.md` nomme l'identifiant aux temps 4 et 6 (`grep`).
- A7 : `python .githooks/garde_publication.py --disque` sort en 0 ; aucune skill modifiée.

CI de la branche, verifier-depot 48311795859, sur `b0ae375` : verte (`gh run watch 48311795859
--exit-status`, code 0).

Revue 1 (sous-agent neuf, diff contre la spec, sans cassure) : NE PASSE PAS, A1 à A7 tenus ; un
bloquant, l'étape 3 de « La marche à suivre » lisait encore la version « en tête de ses
fichiers » : elle lit désormais le tampon du journal, la ligne la plus ancienne en tête des
fichiers à défaut. Six remarques reprises : la phrase du tampon dans le gabarit à l'impératif ;
le paragraphe des règles d'écriture des identifiants placé avant la table, « sans les zéros de
tête » compris ; `remplacer <X> par <module partagé>` entre backticks (deux fois, la seconde
dans le paragraphe `global/` né de 0048, où `<X>` disparaissait à l'affichage) ; l'introduction
ne date plus la section (« À partir de la section « De 4.7 à … » »).

Écarts à la spec, retenus : l'étape nouvelle de « La marche à suivre » est la 7, avant `./verifier`
et le commit (8), pour que les notes entrent dans le commit de la migration ; les règles
d'écriture des identifiants, propres à ce dépôt, vont sous le titre de la section à paraître et
non dans « La marche à suivre », lue par les projets ; la ligne `M51-1` ne demande pas la ligne
des migrations comprises (le point 6 l'interdit à un journal existant ; le point 3 se
contredisait).

Revue 2 (sous-agent neuf, diff de la correction) : PASSE ; deux remarques reprises (la phrase du
retour des mesures sous la table, les règles d'écriture des identifiants avant ; « le tampon
« Modèle vibe-coding X.Y » » au lieu de « le tampon ci-dessus »). CI de la correction,
verifier-depot 48312442872, sur `c2cd28e` : verte (`gh run watch`, code 0).

Après : `python .githooks/garde_publication.py --disque` sort en 0 ; `python
outils/controler_versions_skills.py` : aucune skill modifiée, accepté.

Mesure : partielle (trois chantiers dans une session ; le départ et les trois specs, communes,
comptent ici). Clôture, `python -I modele/outils/cout_chantier.py <transcription de la session>
--jusqua 2026-12-09T13:30:03Z` :

```
fichiers lus : 1 session, 4 sous-agents, 0 ligne illisible
période : du 2026-12-09T13:03:10Z au 2026-12-09T13:30:01Z
total : 692 (692323 tokens : entrée, création de cache, sortie)
cache : 17341 (17340572 tokens lus en cache, hors total)
contexte le plus long : 261 (260936 tokens), session
rôles :
  session : 287 (287230)
  spec : 140 (139669)
  tests : 70 (70013)
  revue : 128 (128017)
  corrections : 67 (67394)
reprise : 22 % après la coupure du 2026-12-09T13:26:43Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0051 texte seul
```

`cout_reel` : 692 moins les 70 de l'agent des tests de 0052, lancé pendant la revue de 0051 :
622. Au-delà du double de l'estimation (×3,11). Cause de l'écart : aucune des quatre valeurs de
la convention ne convient : le départ (lecture de la skill, des fiches, du hook et de
`lire_projets.py`) et l'écriture puis la relecture des trois specs (140 pour la relecture seule)
servent aussi à 0052 et 0053, et sont comptés ici. Le rôle « corrections » est le second tour
de revue. Hors écart médian (mesure partielle).

## Reste

- La ligne « Migrations comprises à la copie » du gabarit se tient à la main : aucun contrôle ne
  vérifie qu'une action qui change `modele/` y figure. À mesurer au premier projet ouvert entre
  deux versions.
- `ECHECS.md` : E-90 pris ici ; si 0049 prend aussi E-90, renuméroter à la fusion.
- Au projet A, à sa migration : noter une fois `M48-1 | appliquée | avant les identifiants`.

## Tranché

- 2026-12-09, l'auteur du dépôt : les trois fiches ouvertes, « Tout tel quel » ; le projet note les actions appliquées dans son journal de méthode, puce du bloc de vague ; le type de ligne « refacto » transmis tout de suite au projet A par un message.
- 2026-12-09, l'utilisateur, au questionnaire commun des trois chantiers, « Tout tel quel » :
  identifiants à partir de la section à paraître, les sections publiées signalées par l'écart de
  version ; septième puce « Migrations appliquées » ; version du projet lue au tampon du journal ;
  ligne « Migrations comprises à la copie » pour un projet ouvert entre deux versions ; specs
  validées telles qu'écrites (note partagée de la session).
