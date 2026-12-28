# 0085 — Fusion en union des documents communs

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `outils` | `en cours` | 400 | | `claude-opus-5-6` |

Méthode : texte seul

Réservé par registre/0074 (« Tranché », réglage `merge=union` : « Chantier à part »). Mené en session à part, sur consigne
de la session maître, branche `chantier/0085`, à côté de 0080.

## Constat

Les sessions parallèles écrivent dans les mêmes documents, au même endroit : chaque fusion ou presque s'arrête sur un conflit
à résoudre à la main (registre/0074, « Mesuré », point 1). `merge=union`, un réglage de git, garde les lignes des deux côtés
sans s'arrêter. Il ne prévient jamais : une ligne modifiée des deux côtés reste en double.

Question : le mettre sur `CHANGELOG.md`, `guide/migration.md` et `ECHECS.md`, sur certains, ou sur aucun ?

## Mesuré

Le 2026-12-28, git 2.53, dans un clone jetable, le réglage posé dans son `.git/info/attributes` : rien de changé au dépôt ni
au poste. Pour chaque fusion M de `git log --merges --since=2026-12-01`, `git merge-tree --write-tree <parent 1> <parent 2>`,
sans puis avec le réglage ; le fichier obtenu se compare, ligne à ligne, à celui que M a retenu
(`git show <M>:<fichier>`).

### 1. Le rejeu

142 fusions, dont 28 en conflit : les 139 et 27 de registre/0074, plus trois fusions faites depuis, dont une en conflit.

| Réglage sur | Fusions encore en conflit |
|---|---|
| aucun fichier | 28 |
| `CHANGELOG.md` | 17 |
| `ECHECS.md` | 27 |
| `guide/migration.md` | 28 |
| `CHANGELOG.md` et `ECHECS.md` | 13 |
| `CHANGELOG.md` et `guide/migration.md` | 11 |
| les trois | 7 |

Le texte obtenu, face au texte retenu :

| Fichier | Fusions en conflit | Même texte | Ordre ou ligne vide différents | Fausses | Lignes absentes du texte retenu |
|---|---|---|---|---|---|
| `CHANGELOG.md` | 22 | 11 | 10 | 0 | 1 |
| `ECHECS.md` | 5 | 2 | 1 | 2 | 3 |
| `guide/migration.md` | 7 | 1 | 1 | 5 | 21 |

- `CHANGELOG.md` : la 22e fusion (`bc60ae7`) diffère par la mention `M79-1` que la session a ajoutée en résolvant le conflit, pas par une faute
  de l'union. Neuf fois l'ordre des entrées change, une fois une ligne vide s'ajoute. Aucune entrée perdue, doublée ni coupée.
- `ECHECS.md` : une ligne corrigée d'un côté, à côté d'une ligne ajoutée de l'autre, garde aussi son ancien texte :
  E-114 et E-115 en double (`2267777`), E-75 en double (`97a0b90`).
- `guide/migration.md` : la table des actions recopiée en entier quand une branche y ajoute une colonne (`3410059`) ; une
  ligne de table rejetée sous le paragraphe qui suit la table (`27e8735`, `8798556`) ; un paragraphe gardé dans ses deux
  versions (`8798556`, `a917de5`) ; la ligne vide entre table et paragraphe perdue (`9bf7b66`).

### 2. Les cas dangereux

17 cas joués sur les vrais fichiers, deux branches et une fusion chacun. Sans le réglage, git s'arrête sur les 17. Avec, il
n'en arrête aucun et ne dit rien :

| Cas | Résultat avec l'union |
|---|---|
| Une entrée ou une ligne ajoutée de chaque côté (`CHANGELOG.md`, `ECHECS.md`) | Juste |
| Une sous-puce ajoutée de chaque côté à la même entrée du CHANGELOG | Juste |
| Même entrée du CHANGELOG retouchée des deux côtés | Deux versions de l'entrée |
| Entrée ajoutée en tête, première entrée retouchée de l'autre côté (deux sens) | Ancienne et nouvelle version gardées |
| Entrée du CHANGELOG retirée d'un côté, retouchée de l'autre | L'entrée revient |
| Version publiée dans la branche courante, entrée ajoutée dans la branche fusionnée | L'entrée nouvelle tombe sous la version déjà publiée |
| Même cas, la branche courante portant l'entrée | Juste : c'est le sens d'une branche qui intègre `main` |
| Réponse retenue de E-100 changée des deux côtés | Ligne en double |
| Dernière ligne d'`ECHECS.md` retouchée, ligne ajoutée de l'autre côté | Ancienne et nouvelle version gardées |
| Même numéro d'échec pris des deux côtés | Numéro en double |
| Ligne d'`ECHECS.md` ou action de migration retirée d'un côté, modifiée de l'autre | La ligne revient |
| Même cellule d'une action de migration | Action en double |
| Colonne ajoutée à la table des actions, action ajoutée de l'autre côté | Table recopiée, 15 actions en double |
| Titre de section de version changé des deux côtés (tampon) | Deux titres de suite |

### 3. Les contrôles qui existent

Aucun n'attrape ces fautes :

- `outils/migrations.py` lit 34 actions au lieu de 21 sur la fusion `3410059` rejouée, sans rien dire ; ses tests, joués sur ce même
  résultat (`python -m unittest outils/test_migrations.py outils/test_lire_projets_migrations.py`, 69 tests), passent : ils
  lisent des textes d'essai, pas le guide.
- L'étape « Titres en double » de `modele/verifier` n'est pas jouée dans ce dépôt ; sa fonction, essayée sur les trois
  fichiers de `3410059`, ne rend rien : elle ne lit que les titres, les fautes sont des lignes.
- La garde de publication ne cherche pas de doublon (`grep -ci "doublon\|en double" .githooks/garde_publication.py` : 0).
- La relecture du diff avant l'envoi (`CLAUDE.md`, « Envoi ») montre une ligne en trop comme une ligne ajoutée : seul filet en place.

Contrôle léger possible, pour le CHANGELOG : refuser deux entrées de même début (60 caractères) dans une section. Sur les
80 états du fichier dans l'historique de `main`, aucun faux refus, et aucune faute non plus. Il ne verrait ni une entrée
retirée qui revient, ni une entrée sous la mauvaise version. Pour `ECHECS.md`, refuser un numéro en double attraperait les
deux fusions fausses. Pour `guide/migration.md`, il faudrait contrôler tables, numéros et paragraphes.

### 4. Plus simple qu'un réglage

- **Un fichier par entrée**, assemblés à la publication : plus aucun conflit, aucun doublon. Il faut un script
  d'assemblage, changer `outils/controler_versions_skills.py`, qui lit la section « À paraître », et l'habitude de lire
  un seul fichier. Pour `ECHECS.md`, plus de cent fichiers, et la vue d'ensemble perdue.
- **Ne rien faire** : le conflit se résout en gardant les deux ajouts, une fois par branche, à l'intégration de `main`.

## Discipline

Sans objet : aucune règle de `modele/`, de `global/` ni de `CLAUDE.md` n'entre, ne monte ni ne sort.

## Estimation

`python -I modele/outils/cout_chantier.py --ecart registre`, méthode « texte seul » : écart médian ×1,30 ; médianes :
session 269, spec 95, revue par tour 94, 1 tour.

- session : 230, trois mesures à jouer, un texte court à écrire ;
- spec : 80, fiche courte à relire ;
- tests, code : 0, sans objet ;
- revue : 90, un tour, trois fichiers ;
- corrections, essai, autre : 0, comptés dans la session.

Somme : 400.

Étapes 5 et 6 sautées (texte seul) ; à leur place, la garde et les cas rejoués avec le vrai `.gitattributes`. Pas de backlog ;
aucune ligne « remplacer » ne vise les fichiers touchés. Architecte : non requis (aucun code).

État de référence, sur `7ec3dd2` : CI verifier-depot 52337189301 verte.

## Spec

Option recommandée : l'union sur `CHANGELOG.md` seul, sans contrôle nouveau.

Fichiers : `.gitattributes`, `CHANGELOG.md`, cette fiche.

1. `.gitattributes`, à la fin :

   ```
   # Chaque session y ajoute une entrée en tête : fusion en union, sans conflit (registre/0085).
   # Une entrée existante modifiée ou retirée d'un côté peut rester en double ou revenir, sans
   # avertissement : relire le diff de ce fichier après chaque fusion.
   # Pas d'union sur ECHECS.md ni guide/migration.md : leurs tables en sortent fausses.
   CHANGELOG.md merge=union
   ```
2. `CHANGELOG.md`, « À paraître » : une entrée.

Hors du changement : `modele/`, `.githooks/`, `CLAUDE.md`, tout script. Le numéro E-123, réservé, n'est pas pris : aucune
règle n'entre.

### Critères

- C1 : `git check-attr merge -- CHANGELOG.md ECHECS.md guide/migration.md` rend `union`, `unspecified`, `unspecified`.
- C2 : `git check-attr text eol -- CHANGELOG.md` rend la même chose avant et après ; `LICENSE-TEXTES` garde `-text`.
- C3 : dans un clone, le réglage lu depuis le `.gitattributes` committé et non d'un fichier local : deux branches qui ajoutent
  chacune une entrée fusionnent sans conflit, les deux entrées entières ; deux branches qui ajoutent chacune une ligne à
  `ECHECS.md` s'arrêtent encore sur un conflit.
- C4 : `python .githooks/garde_publication.py --disque` sort en 0.

## Mesure

Aux 20 prochaines fusions : conflits sur `CHANGELOG.md` (attendu : 0) ; entrées en double, revenues ou sous la mauvaise
version (attendu : 0). Une seule faute publiée : ajouter le contrôle léger, ou retirer le réglage.

## Reste

- La mesure ci-dessus.
