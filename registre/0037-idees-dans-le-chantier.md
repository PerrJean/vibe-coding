# 0037 — Les idées du backlog dans le chantier qui touche leurs fichiers (skill chantier, à l'essai)

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-08` | 802 | 180 | `claude-opus-5-5` |

Méthode : texte seul

Écart médian, `python -I modele/outils/cout_chantier.py --ecart registre` (2026-12-08) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0025, clos 2026-12-08 : cout_estime 50, cout_reel 668, ×13,36
médiane : ×13,36
moins de cinq chantiers retenus : 1
chantiers clos écartés :
  0006, clos 2026-11-27 : non recomptée
  0018, clos 2026-12-08 : partielle
```

Un seul chantier clos chiffré : l'écart ne repose que sur lui. Estimation brute 60 (trois
fichiers de texte, une revue) × 13,36 = 802.

État de référence (session à part, branche `chantier/0037` au départ de 67c9961) :
`python .githooks/garde_publication.py --disque` sort en 0 sans message ;
`python outils/controler_versions_skills.py` : « aucune skill modifiée, accepté ».

Idées du backlog : ce dépôt n'en tient pas, rien à relever.

Clôture, `python -I modele/outils/cout_chantier.py --branche chantier/0037`, relevé avant le
commit de clôture :

```
total : 180 (179668 tokens : entrée, création de cache, sortie)
cache : 2616 (2615740 tokens lus en cache, hors total)
contexte le plus long : 132 (131710 tokens), session
rôles :
  session : 99 (99022)
  revue : 81 (80646)
reprise : 0 %, aucune revue NE PASSE PAS
```

Sous l'estimation (×0,22) : l'écart médian ne reposait que sur 0025, un chantier de code.
Déroulé : spec et tranché déjà dans la fiche, aucune question ouverte, pas de découpe (un seul
mécanisme, la skill, et sa doc). Étapes 5 et 6 non jouées : texte seul, sans test à écrire ;
le critère 5 est le contrôle des versions, accepté (`chantier` : 1.5 → 1.6, mineure). Revue :
un tour, PASSE, sans cassure tentée. Hors spec, sur la remarque 1 de la revue : à l'étape 3,
l'idée intégrée s'ajoute à l'estimation de l'étape 1 (estimation brute × écart médian), la
branche « `cout_estime` s'il est vide » ne pouvant jamais servir.

Écart médian recalculé, `--ecart registre` : 0025 ×13,36 et 0037 ×0,22, médiane ×6,79, deux
chantiers retenus.

Reçu le 2026-12-08 du projet A (échec E-79). Hypothèse pour la skill chantier, à l'essai jusqu'à
une mesure dans un projet.

## Constat

- Au projet A, le même jour, l'humain a demandé deux fois de regrouper le travail sur un même
  écran : six retours d'écran en un lot, « à lancer ensemble sur son go », pour « faire des
  économies d'échelle » ; puis, à la revue du backlog, une idée sur un écran « à ajouter dans le
  prochain chantier dédié » à cet écran, plutôt qu'un chantier à part.
- Rien dans la méthode ne relie une idée du backlog aux chantiers qui touchent ses fichiers.
  Chaque idée finit en chantier à part : relecture, tests, revue et vérification refaits sur le
  même écran.
- À la revue du 2026-12-08, la section « À trier » du backlog du projet A comptait 31 lignes, dont
  5 marquées faites et 4 autres faites sans marque, trouvées en relisant le dépôt : 9 sur 31
  (commandes dans le retour du projet A, `grep -c` sur la section).

## Les cinq réponses (DISCIPLINE-DES-REGLES.md)

1. **Échec évité** : E-79, vécu, un seul projet. La consigne entre comme hypothèse, marquée
   « à l'essai » dans la skill.
2. **Pourquoi pas plus léger** : le croisement se fait par une commande. Chaque idée nomme ce
   qu'elle touche par un chemin ou un motif de fichiers, et les fichiers du chantier s'y
   comparent, sans jugement. Restent écrites la question posée à l'humain et la clôture qui marque
   l'idée faite : ce sont des décisions, pas des calculs.
3. **Pour qui, où** : une session qui mène un chantier, dans un projet qui tient un backlog ; la
   skill chantier, lue à la demande. Aucune ligne dans un `CLAUDE.md`.
4. **Un seul endroit** : la consigne complète CH-13 (étape 3, un seul questionnaire), CH-06 et
   CH-07 (étape 1, estimation) et CH-36 (étape 10, clôture) de l'inventaire de registre/0032.
5. **Forme** : à l'impératif, en consigne positive, et seulement si le projet déclare un backlog.

## Spec (pour le chantier)

Skill chantier 1.6, trois lignes à l'essai, sans effet dans un projet sans backlog :
- Étape 1 : si le projet tient un backlog (son `CLAUDE.md` ou sa convention le nomme), relever
  les idées ouvertes dont la colonne « touche » (chemin ou motif) couvre un fichier du chantier.
  La commande et sa sortie vont dans la fiche.
- Étape 3 : une seule question groupée pour ces idées, au questionnaire de l'étape 3 et jamais au
  fil du code : intégrer, repousser ou écarter. Option recommandée : « intégrer » pour une idée
  de la plus petite classe d'effort du backlog, « repousser » pour les autres. Une idée intégrée
  s'ajoute à l'estimation avant le code (`cout_estime` s'il est vide, sinon l'estimation corrigée
  sous le tableau) et passe à l'état « en chantier » avec l'identifiant de la fiche. Écartée :
  l'état « écartée » du backlog, avec la raison de l'humain citée.
- Étape 10 : chaque idée intégrée passe « faite », avec l'identifiant de la fiche.

Autour :
- `guide/migration.md`, section de la version suivante : un projet qui tient un backlog ajoute à
  chaque idée la colonne « touche » (chemin ou motif de fichiers), remplie au tri. Rien pour un
  projet sans backlog.
- CHANGELOG, « À paraître » : chantier 1.6.
- Ne touche pas : `modele/` (le modèle n'a pas de backlog), aucun `CLAUDE.md`.

Critères d'acceptation :
1. Une session qui lit la skill dans un projet sans backlog ne fait rien de plus.
2. Dans un projet avec backlog, le relevé de l'étape 1 est une commande citée, pas un jugement.
3. Les trois issues et l'option recommandée selon l'effort sont écrites à l'étape 3, dans le
   questionnaire unique.
4. L'idée intégrée entre dans l'estimation avant le code, et passe « faite » à la clôture.
5. `outils/controler_versions_skills.py` accepte la montée à 1.6.

## Texte entré

- Étape 1 : si le projet tient un backlog, relever par une commande les idées ouvertes dont la
  colonne « touche » couvre un fichier du chantier ; commande et sortie dans la fiche.
- Étape 3 : une question groupée au questionnaire unique, intégrer, repousser ou écarter,
  « intégrer » recommandé pour la plus petite classe d'effort ; intégrée, elle s'ajoute à
  l'estimation avant le code et passe « en chantier » ; écartée, avec la raison citée.
- Étape 10 : chaque idée intégrée passe « faite », avec l'identifiant de la fiche.

## Reste

- Un backlog sans classe d'effort n'a pas d'option recommandée (remarque 2 de la revue) : à
  trancher à l'essai au projet A.
- La mesure de « À tester », au projet A, après sa migration.

## À tester

- Attendu : moins de chantiers à part sur un même écran, et aucune idée faite sans marque.
- Mesure : au projet A, pour les deux prochains chantiers qui touchent des fichiers nommés par une
  idée : idées proposées, intégrées, repoussées et écartées, et l'écart de coût du chantier
  (`outils/cout_chantier.py`). À la revue suivante du backlog : idées faites sans marque
  (4 le 2026-12-08), attendu 0.
- Essai : le projet A, après sa migration et l'ajout de la colonne « touche » à sa skill backlog.
- Relevé du projet A, 2026-12-09 (registre/0041, point 5) : départ, 4 idées faites sans marque
  sur 31 lignes « À trier » ; premier chantier : 6 idées voisines proposées, 1 intégrée,
  5 repoussées, et 1 écartée, du lot lui-même. Un chantier sur deux relevé. Une idée repoussée
  portait sur un écran à 94 % de son plafond, sans que la question montre cette mesure : suite
  dans 0042.

## Tranché

- 2026-12-08, l'auteur du dépôt, au tri du retour :
  - « Reste au projet » : la skill backlog reste au projet A ; un seul projet tient un backlog, et
    une règle commune en demande deux. La skill chantier n'agit que si le projet en déclare un.
  - « Un chemin ou un motif » : la colonne « touche » nomme des fichiers, et le croisement se
    fait par une commande.
  - « Oui, à la clôture » : une idée intégrée passe « faite » avec l'identifiant de la fiche.
