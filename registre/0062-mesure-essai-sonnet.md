# 0062 — Mesurer l'essai Sonnet : coût et qualité

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `clos 2026-12-17` | 1685 | 1328 | `claude-opus-5-5`, `claude-sonnet-5-5` |

Méthode : skill complète

Ouverte le 2026-12-11 depuis registre/0059 (« Chantiers », « Tranché », ligne « Essai du modèle
d'exécution Sonnet » de « Lu ailleurs »), sur consigne de la session maître ; menée le même jour,
skill chantier 1.12, branche `chantier/0062` (worktree du harnais, renommé). Mesure seule : aucune
règle ne change ; elle ne tombe pas le même jour qu'un changement de méthode (0058, 0054 après).

## Pourquoi

Depuis le 2026-12-10, le `CLAUDE.md` global déclare Opus 5.5 en modèle de plan (spec, revue) et
Sonnet 5.5 en modèle d'exécution (tests, code), section « Modèles (à l'essai) » de la skill
chantier. L'auteur demande si ce passage est bon en coût et en qualité (registre/0059, Tranché).
Quatre chantiers du projet A ont tourné ainsi (0074, 0077, 0082, 0084 de son registre) ; sept
autres de la skill complète, le même jour, avec Opus seul (0066, 0067, 0069, 0070, 0071, 0073,
0075). L'outil de coût ne sépare pas les modèles et compte des tokens, pas des prix ; il est au
plafond de 500 lignes.

## But

Dire, chiffres à l'appui, si l'exécution par Sonnet vaut mieux qu'Opus seul :
- coût par modèle et par rôle (spec, tests, code, revue, corrections), en tokens et en prix ;
- qualité : revue passée au premier tour, nombre de tours de revue, remontées au modèle de plan,
  CI rouges, cassures trouvées par le relecteur ;
- un tableau Sonnet contre Opus seul, chaque chiffre suivi de sa commande, et une conclusion
  « garder / revoir / retirer Sonnet en exécution » soumise à l'auteur.

Attention : les `cout_estime` du projet A à partir de 0074 sont déjà corrigés par un écart (×3,62
ou ×3,30) : les rapports réel sur estimé ne se comparent pas d'un groupe à l'autre.

## Lancement

Écart médian, `python -I modele/outils/cout_chantier.py --ecart registre` (2026-12-11) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0039, clos 2026-12-08 : cout_estime 543, cout_reel 403, ×0,74
  0046, clos 2026-12-09 : cout_estime 352, cout_reel 732, ×2,08
  0048, clos 2026-12-09 : cout_estime 250, cout_reel 303, ×1,21
  0049, clos 2026-12-09 : cout_estime 555, cout_reel 1613, ×2,91
  0056, clos 2026-12-10 : cout_estime 60, cout_reel 306, ×5,10
médiane : ×2,08
chantiers clos écartés :
  0006, clos 2026-11-27 : non recomptée
  0018, clos 2026-12-08 : partielle
  0042, clos 2026-12-09 : partielle
  0043, clos 2026-12-09 : partielle
  0044, clos 2026-12-09 : partielle
  0051, clos 2026-12-09 : partielle
  0052, clos 2026-12-09 : partielle
  0053, clos 2026-12-09 : partielle
  0055, clos 2026-12-10 : partielle
```

Estimation brute, par rôle (registre/0058) : session (lecture, questionnaire, fiche, clôture) 150 ;
regard neuf de l'architecte 30 ; spec 60 ; refacto de la scission 60 ; tests 80 ; code 80 ; deux
tours de revue 150 ; corrections 40 ; mesure du projet A (onze relevés, qualité lue dans les
fiches) 120 ; texte (guides, CHANGELOG) 40. Somme 810, × 2,08 = 1685
(`python -c "print(round(810*2.08))"`).

Découpe : un mécanisme, l'outil de coût du modèle ; la mesure en est l'usage. Pas de découpe.

Idées : ce dépôt ne tient pas de backlog. Lignes « remplacer » au « Reste » des fiches pour ces
fichiers : `grep -n "remplacer" registre/0*.md | grep -i "cout_chantier"` : aucune ligne.

Architecte, `python -I ~/.claude/skills/architecte/outils/carte.py --racine .` (extrait) :

```
Carte de structure : 184 fichier(s) lus par git ls-files.
10 bloc(s), plafond par fichier : aucun, seuil d'alerte : 80 %.
Aucun fichier de blocs : un bloc par dossier de premier niveau. [...]
  outils     sans budget     -       24           6946             337759  outils/test_cout_chantier.py (499 l.)
  modele     sans budget     -       20           2816             131323  modele/verifier (500 l.)
```

`wc -l modele/outils/cout_chantier.py outils/test_cout_chantier.py` : 500 et 499. Bloc `modele`
sans budget : il ne compte que par le plafond de 500 lignes du `CLAUDE.md`. Marge de
`cout_chantier.py` : 0 ligne ; ajout estimé : 60 à 100 lignes. Marge du fichier de tests : 1 ligne ;
les nouveaux tests vont dans un fichier à part. Architecte : appelée, deux cas : la carte n'a aucun
fichier de blocs, et l'ajout estimé dépasse la moitié de la marge d'un fichier touché face au
plafond. Prévision au seuil : « Décider » et « Le regard neuf », plus bas ; la découpe est une
question du questionnaire.

État de référence, sur `2a55a91` : `python -m unittest outils/test_cout_chantier.py` :
`Ran 23 tests in 3.204s`, `OK` ; `python .githooks/garde_publication.py --disque` : code 0.

Existant : l'ajout lit un champ de plus (`message.model`) dans des lignes que l'outil lit déjà ; un
relevé tiers du coût par modèle des transcriptions ne connaîtrait ni les rôles, ni la branche, ni
la reprise, et demanderait une installation. Pas de recherche plus large. La table des prix vient
de la skill claude-api (tableau « Current Models », mis en cache le 2026-11-03, et
`shared/prompt-caching.md`, « Economics »), jamais de mémoire.

## Décider (architecte)

Regard neuf (sous-agent, rôle spec, Opus), sur la carte, le plafond et le plan : trois options
chiffrées par `wc -l` et les numéros de ligne des fonctions.
- A, le mode `--ecart` (lignes 359 à 439) tel quel dans `ecart_chantier.py`, environ 94 lignes ;
  `cout_chantier.py` vers 420 lignes, 480 à 520 après l'ajout : le haut dépasse.
- B, le prix seul dans `prix_chantier.py` : 20 à 30 lignes restent dans `cout_chantier.py`
  (modèle et partage 5 min / 1 h dans `compter`, cumul dans `agreger`, appel) : 520 à 530.
- C, A puis B : `cout_chantier.py` vers 440 à 450 lignes, `ecart_chantier.py` vers 94,
  `prix_chantier.py` vers 45 à 75 ; quatre fichiers à copier dans un projet (trois `.py` et la
  table). Sous `python -I`, le dossier du script n'est pas dans `sys.path` : deux lignes,
  `sys.path.append(os.path.dirname(os.path.abspath(__file__)))` puis l'import.

Recommandation du regard neuf : C, en deux commits (déplacement sans changement, puis l'ajout).
Accord avec la session : retenue, et posée au questionnaire. Point vérifié par la session :
le partage 5 min / 1 h existe dans les transcriptions réelles (`usage.cache_creation`,
`ephemeral_5m_input_tokens`, `ephemeral_1h_input_tokens`, lus sur les onze branches du projet A).

## Tranché

Questionnaire du 2026-12-11, l'auteur, « Tout tel quel » : l'option recommandée aux trois
questions.

1. 2026-12-11, l'auteur (découpe) : **écart et prix à part**, option C : `ecart_chantier.py`
   (mode `--ecart` déplacé sans changement), `prix_chantier.py` et sa table JSON ;
   `cout_chantier.py` vers 450 lignes ; deux commits.
2. 2026-12-11, l'auteur (table absente) : **relevé sans prix** : tokens et rôles comme
   aujourd'hui, une ligne « prix : table absente ou illisible », code 0 ; `cout_reel` reste
   relevable.
3. 2026-12-11, l'auteur (règle de conclusion, fixée avant la mesure) : **prix et qualité** :
   prix par chantier et pour 100 lignes de code et de tests, plus l'économie directe (tokens
   Sonnet au prix d'Opus). Garder si moins cher et qualité au moins égale (revue au premier tour,
   tours, CI rouges, cassures non vues) ; retirer si la qualité est pire ; revoir si quatre
   chantiers ne tranchent pas.
4. 2026-12-11, l'auteur : spec **validée** telle qu'écrite (« Spec », plus bas).
5. 2026-12-17, l'auteur (Sonnet en exécution), sur la mesure : « **Revoir**, puis fusionne » :
   Sonnet reste à l'essai en exécution, aucune règle ne change, remesure au huitième chantier
   Sonnet.

## Spec

Spec écrite par un sous-agent (rôle spec, Opus) ; la session y a ajouté la migration (critère
23) et vérifié la table contre la skill claude-api (Opus 5.5 4 / 0,20 / 20, Sonnet 5.5
2 / 0,10 / 10, Haiku 5.5 0,10 / 0,50 et 0,50 / 2,50 au-delà de 100K ; lectures de Haiku
déduites, 0,1 × entrée). `--prix-comme` sans table valide : code 2 (l'option demande un prix ;
Tranché 2 vise le relevé ordinaire).

Fichiers : dans `modele/outils/`, `cout_chantier.py` et, nouveaux, `ecart_chantier.py`,
`prix_chantier.py`, `prix_chantier.json` ; `outils/test_cout_chantier_prix.py` (nouveau),
`controles.yml`, `guide/migration.md`, `guide/outillage.md`, `modele/JOURNAL_METHODE.md`,
`CHANGELOG.md`, cette fiche. Python
3.8, bibliothèque standard seule. Deux commits de code : la scission (A), puis l'ajout (B à E).

### A. Scission, sans changement de comportement

1. `ecart_chantier.py` reçoit les lignes 359 à 439 (`cellules` à `mode_ecart`), `FICHE`, `CLOS`,
   leurs imports (`fractions`, `math`, `os`, `re`) et une copie de `lister`. Elles sortent de
   `cout_chantier.py`, leur corps inchangé hors le test de dossier absent.
2. Le test de dossier absent et son `ErreurUsage` (code 2, même message) restent dans `executer`,
   avant l'appel de `ecart_chantier.mode_ecart`. `ecart_chantier.py` n'importe pas `cout_chantier`.
3. Sous `python -I`, `cout_chantier.py` trouve ses modules par
   `sys.path.append(os.path.dirname(os.path.abspath(__file__)))`, puis `import`. Chaque nouveau
   `.py` commence par `# Modèle vibe-coding 4.8`, sans shebang ni bit exécutable ; le JSON, sans.
4. Preuve de la scission : `python -m unittest outils/test_cout_chantier.py`, `Ran 23 tests`, `OK`,
   avant et après ; `python -I <absolu>/cout_chantier.py --ecart <absolu>/registre`, lancé depuis
   le scratchpad, même sortie avant et après (`diff` vide, collé dans la fiche).

### B. Séparation par modèle

5. Modèle d'une réponse : `message.model` de la première de ses lignes qui le porte en chaîne non
   vide, sinon `inconnu`. Une de ses lignes porte `usage.speed` égal à `"fast"` : elle compte sous
   `<modèle> (fast)`. Dédoublonnage, maximum par compteur et bornes : critères 1 et 5 de 0034.
6. Création 1 h : `usage.cache_creation.ephemeral_1h_input_tokens`, au plus grand des lignes de
   la réponse, ramené à `cache_creation_input_tokens` s'il le dépasse ; création 5 min : le reste
   de `cache_creation_input_tokens`, partage absent compris. Jamais plus de création que le total.
7. Garde : jamais une ligne existante changée. Les lignes de `fichiers lus` à `reprise`, et celles
   de `--branche`, restent identiques octet pour octet, `total` (donc `cout_reel`) compris.
8. Après `reprise`, le bloc `modèles :`, une ligne `  <modèle> : <milliers> (<exact>), cache
   <milliers> (<exact>)` par modèle ; puis `rôles par modèle :`, une ligne `  <rôle>, <modèle> :
   <milliers> (<exact>)` par couple, le rôle étant celui du bloc `rôles :` (corrections comprises).
9. Ordre : modèles par nom, ordre des points de code (`claude-opus-5-5` avant `claude-opus-5-5
   (fast)`, `inconnu` après les `claude-`) ; couples dans l'ordre de `ROLES`, puis par modèle.
   Ligne à zéro omise (modèle à total et cache nuls, couple à total nul) ; titres toujours écrits.
10. Garde : jamais une somme qui diffère. Les exacts de `modèles :`, et ceux de `rôles par
    modèle :`, ont pour somme le total exact.

### C. Prix

11. `prix_chantier.py` est pur : il lit la table, calcule, rend des lignes ; il n'importe pas
    `cout_chantier`. Il reçoit la table et, par réponse, `(modèle, rôle, entrée, création 5 min,
    création 1 h, lecture, sortie)`. Table lue à côté du module, par `__file__`. Absente :
    `OSError` ; illisible ou mal formée : `ValueError`. `cout_chantier.py` traduit les deux.
12. `prix_chantier.json` : `source` (« skill claude-api, tableau Current Models mis en cache le
    2026-11-03, et shared/prompt-caching.md, Economics »), `releve` `2026-12-11`, `notes` (lecture
    de Haiku déduite : 0,1 × entrée), `ecriture_cache` `{"5m": 1.25, "1h": 2}` (× entrée),
    `modeles` : en dollars par million, `entree`, `lecture`, `sortie`, et `au_dela`
    `{"prompt_plus_de": N, ...}` pour une tranche haute. Opus 5.5 : 4, 0.20, 20 ; Sonnet 5.5 :
    2, 0.10, 10 ; Haiku 5.5 : 0.10, 0.01, 0.50, au-delà de 100000 : 0.50, 0.05, 2.50.
13. Mal formée : JSON invalide, clé requise absente, prix non nombre (chaîne, booléen, `NaN`,
    `Infinity`) ou négatif, `releve` hors `AAAA-MM-JJ`, `prompt_plus_de` non entier positif.
    Aucun flottant : `parse_float=decimal.Decimal`, `parse_constant` qui refuse.
14. Prix d'une réponse : (entrée × E + 5 min × 1,25 × E + 1 h × 2 × E + lecture × L + sortie × S)
    / 1 000 000. Prompt : entrée + création + lecture de la réponse ; s'il dépasse strictement
    `prompt_plus_de`, toute la réponse prend E, L, S de la tranche haute. Calcul exact (`Decimal`
    ou `Fraction`) ; chaque montant s'arrondit une fois, sur sa valeur exacte (total compris,
    jamais la somme des lignes arrondies), au centime, moitié vers le haut : `1,05 $`.
15. Après `rôles par modèle :` : `prix (table du 2026-12-11) :`, `  <modèle> : <montant> $` par
    modèle tarifé (ordre du critère 9), `  total : <montant> $` ; puis `prix par rôle :`,
    `  <rôle> : <montant> $` dans l'ordre de `ROLES`, prix exact nul omis.
16. Modèle absent de la table (`inconnu` et `(fast)` compris) : compté en tokens, hors des
    montants. La ligne devient `  total : <montant> $, hors modèles sans prix`, suivie par modèle
    de `  sans prix : <modèle> (<n> réponse)` (`réponses` au-delà de 1). Une réponse aux quatre
    compteurs nuls (réponse synthétique) n'entre dans aucun bloc de B ni de C.
17. Garde : jamais un prix sans table valide. Table absente, illisible ou mal formée : à la place
    des deux blocs de prix, la seule ligne `prix : table absente ou illisible` ; code 0 ; toute
    autre ligne inchangée (Tranché 2).
18. `--prix-comme MODELE` : chaque réponse, de tout modèle (`inconnu` et `(fast)` compris), au
    prix de MODELE, tranche haute comprise ; lignes au vrai modèle ; titre `prix au tarif de
    <MODELE> (table du <date>) :`. MODELE hors table, ou table invalide : code 2 et un message.
19. Garde : `--ecart` ne lit jamais la table, et refuse `--prix-comme` comme toute autre option
    (code 2, « --ecart s'emploie seul »).

### D. Tests

20. `outils/test_cout_chantier_prix.py` : `unittest`, outil lancé par `sys.executable -I`, `HOME`
    et `USERPROFILE` sur un faux dossier (aucun test ne lit `~/.claude`), transcriptions fabriquées,
    les trois `.py` copiés en dossier temporaire pour la table ; `ast.parse` en 3.8 des trois `.py`.
    L'étape « Relevé du coût des chantiers » de `controles.yml` lance aussi ce fichier.
21. Cas chiffrés (O : `claude-opus-5-5`, S : `claude-sonnet-5-5`, H : `claude-haiku-5-5` ;
    e entrée, c création, l lecture, s sortie) :
    - base : session O, e 100000, l 1000000, s 20000 ; sous-agent « Coder selon la spec » S,
      e 200000, l 2000000, s 50000. Sortie entière comparée à un texte en dur (garde 7) ; O 120
      (120000), cache 1000 (1000000) ; S 250 (250000), cache 2000 (2000000) ; `session, O` 120,
      `code, S` 250 ; prix O 1,00 $, S 1,10 $, total 2,10 $ ; par rôle session 1,00 $, code 1,10 $.
    - partage : O, c 300000, 1 h 200000, 5 min 100000 : 2,10 $ ; même réponse sur deux lignes,
      1 h 100000 puis 200000 : 2,10 $ ; 1 h 100000 seul : 1,80 $ ; partage absent : 1,50 $.
    - tranche haute : H, e 60000, l 40000, s 100000 (prompt 100000) : 0,06 $ ; l 40001 : 0,28 $.
    - hors table : base plus `claude-autre-1`, e 1000, s 1000 : `claude-autre-1 : 2 (2000)`,
      `total : 2,10 $, hors modèles sans prix`, `sans prix : claude-autre-1 (1 réponse)`.
    - fast : O, `speed` `fast`, e 1000, s 1000 : `claude-opus-5-5 (fast) : 2 (2000), cache 0
      (0)`, sans prix ; avec `--prix-comme claude-opus-5-5` : 0,02 $.
    - `--prix-comme claude-opus-5-5` sur la base : S 2,20 $, total 3,20 $, titre au tarif d'O ;
      `--prix-comme claude-absent` : code 2 ; `--prix-comme` avec `--ecart` : code 2.
    - table absente, puis mal formée (chaque cas du critère 13) : la seule ligne de prix, code 0,
      les autres lignes égales à celles de la base ; `--ecart` : sortie égale, aucune ligne `prix`.
    - synthétique : base plus une réponse `<synthetic>` à zéro : sortie égale à la base.
    - arrondi : O, s 250 : 0,01 $ ; O s 245 et S s 490 : 0,00 $, 0,00 $, total 0,01 $.
22. Les 23 tests de `outils/test_cout_chantier.py` restent verts, inchangés, après chaque commit.

### E. Texte et tailles

23. `guide/migration.md` : une section `## De 4.8 à la version suivante (à paraître)` avant
    « De 4.7 à 4.8 », une ligne `outils/cout_chantier.py` à son tableau (les quatre fichiers, trois
    `.py` et la table, se copient ensemble dans `outils/` : `cout_chantier.py` seul ne se lance
    plus) et l'action `M62-1` à sa table d'actions, mesure attendue : à la clôture suivante, les
    blocs `modèles :` et de prix collés dans la fiche. `M62-1` s'ajoute à la ligne « Migrations
    comprises à la copie » de `modele/JOURNAL_METHODE.md`. La ligne 86 (section 4.4 à 4.5) ne
    change pas. `guide/outillage.md`, ligne 26 : blocs par modèle, prix, `--prix-comme`.
    `CHANGELOG.md`, « À paraître » : une entrée (registre/0062), qui le redit.
24. `wc -l` : chaque fichier de code sous 500 lignes ; aucune fonction au-delà de 80.

## Mesure

Relevé le 2026-12-11 avec l'outil de ce chantier (`cde9ff3`), sur les transcriptions du poste ;
le projet A lu seulement, rien écrit dans son dossier. Prix : table `prix_chantier.json`, tarifs
publics de l'API au 2026-11-03, lectures de cache comprises ; un abonnement ne paie pas ces
montants, ils servent à comparer. Groupe « Opus seul » : 0066, 0067, 0069, 0070, 0071, 0073, 0075 ;
groupe « Sonnet » : 0074, 0077, 0082, 0084 (fiches du projet A, champ `modele`).

Commandes :
- coût : `python -I modele/outils/cout_chantier.py --branche <branche>`, puis la même avec
  `--prix-comme claude-opus-5-5` ; branches : 0066 `claude/elastic-blackburn-7a19d0`, 0067
  `claude/chantier-0067-regles-ecrites`, 0069 `claude/chantier-0069-veille-failles`, 0070
  `claude/dazzling-lumiere-e200a4`, 0071 `claude/nostalgic-sutherland-e4ba2f`, 0073
  `claude/chantier-0073-classifieur`, 0075 `claude/upbeat-gauss-a01abb`, 0074
  `claude/eloquent-haslett-09090a`, 0077 `claude/festive-lamarr-14419c`, 0082 `chantier/0082`, 0084
  `claude/wonderful-chaplygin-22304d`. Les tokens dépassent un peu le `cout_reel` des fiches :
  les sessions ont continué après leur relevé.
- lignes : au projet A, `git diff --numstat <fusion>^1 <fusion>`, une ligne `.md` comptée en texte,
  une ligne sous `tests/` ou d'un `.test.` en tests, le reste en code ; fusions 0066 `37b67fb`,
  0067 `c2acd6c`, 0069 `369e4be`, 0070 `d515e2e`, 0071 `f38230c`, 0073 `b7eef3c`, 0075 `c8ad8cc`,
  0074 `9e40535`, 0077 `a8a4a28`, 0082 `9bf9f72`, 0084 `3b99d34`.
- qualité : lecture des fiches du projet A par un sous-agent (`grep -n`, `sed -n` sur les lignes
  citées), sondée par la session sur 0070, 0074, 0075, 0077, 0082, 0084 ; lignes : 0066 69-73 et
  336-353, 0067 323-346, 0069 273-304, 0070 212-238, 0071 198-213, 0073 289-305, 0075 675-779,
  0074 376-403, 0077 305-334, 0082 154-222, 0084 317-342.
- médianes et tests exacts : `python -c` sur les colonnes ci-dessous (`statistics.median`, Fisher
  unilatéral par `math.comb`).

### Coût

Prix en dollars ; exécution = rôles tests, code et corrections ; économie = prix au tarif d'Opus
moins prix réel ; tokens en milliers.

| Fiche | Exécution | Tokens | Prix | Exécution $ | Part | Session $ | Revue $ | Au tarif d'Opus | Économie | Code + tests (l.) | $ / 100 l. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0066 | Opus | 1284 | 20,89 | 6,68 | 32 % | 9,04 | 3,63 | 20,89 | 0 | 1411 | 1,48 |
| 0067 | Opus | 1353 | 19,81 | 6,40 | 32 % | 8,72 | 4,68 | 19,81 | 0 | 1283 | 1,54 |
| 0069 | Opus | 1056 | 15,93 | 3,92 | 25 % | 8,40 | 3,62 | 15,93 | 0 | 1768 | 0,90 |
| 0070 | Opus | 1034 | 20,29 | 10,00 | 49 % | 7,72 | 2,57 | 20,29 | 0 | 1721 | 1,18 |
| 0071 | Opus (session seule) | 646 | 11,23 | 0 | 0 % | 7,49 | 3,73 | 11,23 | 0 | 657 | 1,71 |
| 0073 | Opus | 669 | 10,61 | 2,85 | 27 % | 6,65 | 1,10 | 10,61 | 0 | 408 | 2,60 |
| 0075 | Opus | 5108 | 77,70 | 40,01 | 51 % | 25,36 | 3,58 | 77,70 | 0 | 5085 | 1,53 |
| 0074 | Sonnet | 2186 | 27,94 | 5,29 | 19 % | 14,10 | 6,10 | 33,23 | 5,29 | 2124 | 1,32 |
| 0077 | Sonnet | 1178 | 16,23 | 1,51 | 9 % | 12,12 | 2,61 | 18,18 | 1,95 | 1182 | 1,37 |
| 0082 | Sonnet | 715 | 11,06 | 0,68 | 6 % | 7,70 | 2,67 | 11,74 | 0,68 | 1053 | 1,05 |
| 0084 | Sonnet | 1352 | 18,78 | 1,28 | 7 % | 12,73 | 4,78 | 20,06 | 1,28 | 670 | 2,80 |

Médianes, Opus seul contre Sonnet : prix par chantier 19,81 $ contre 17,51 $ ; pour 100 lignes de
code et de tests 1,53 $ contre 1,35 $ ; part de l'exécution 32 % contre 8 % ; session 8,40 $
contre 12,43 $ ; tokens de session 329 contre 534 milliers. Économie directe : 0,68 à 5,29 $ par
chantier, 6 à 16 % du prix qu'il aurait eu au tarif d'Opus (`--prix-comme`) ; chaque tarif de
Sonnet 5.5 vaut la moitié de celui d'Opus 5.5, donc l'économie égale le prix de l'exécution. Plafond : sous Opus seul,
l'exécution pèse 25 à 51 % du prix (0071 mis à part) ; Sonnet n'en retire que la moitié.

Ce qui reprend une part de l'économie : dans 0074, 0077 et 0084, les corrections des tours de
revue ont été faites par la session (Opus), non par l'exécutant (fiches du projet A, sources
plus haut) ; la session des chantiers Sonnet coûte 1,5 fois celle des chantiers Opus seul
(médianes).

### Qualité

Cassures non vues : celles du relecteur qu'aucun test n'a vues rougir, sommées sur les tours ;
« non dit » quand la fiche ne le dit pas. CI rouges : celles de la CI qui compte sur la branche ;
« non dit » quand la fiche ne cite que des CI vertes, ce qui ne prouve pas qu'il n'y en a eu aucune.

| Fiche | Exécution | Revue au 1er tour | Tours | Remontées | CI rouges | Cassures non vues | Grave au 1er tour |
|---|---|---|---|---|---|---|---|
| 0066 | Opus | NE PASSE PAS | 3 | 0 | non dit | 6 | non |
| 0067 | Opus | NE PASSE PAS | 3 | 0 | non dit | 6 | non |
| 0069 | Opus | NE PASSE PAS | 3 | non dit | non dit | 5 | oui (sécurité) |
| 0070 | Opus | PASSE | 1 | 0 | non dit | 0 | non |
| 0071 | Opus | NE PASSE PAS | 3 | 0 | non dit | 6 | non |
| 0073 | Opus | NE PASSE PAS | 2 | 0 | non dit | 2 | non |
| 0075 | Opus | NE PASSE PAS | 1 | non dit | 1 (police de la CI) | 2 | non |
| 0074 | Sonnet | NE PASSE PAS | 3 | 0 | non dit | 6 et plus | oui (comportement faux) |
| 0077 | Sonnet | NE PASSE PAS | 3 | 0 | non dit | 4 et plus | oui (sécurité) |
| 0082 | Sonnet | NE PASSE PAS | 2 | 0 | non dit | 3 | non |
| 0084 | Sonnet | NE PASSE PAS | 3 | 0 | non dit | non dit | non |

Revue passée au premier tour : 1 sur 7 contre 0 sur 4 (Fisher unilatéral 0,64). Tours : médiane 3
contre 3. Problème grave au premier tour : 1 sur 7 contre 2 sur 4 (Fisher unilatéral 0,28).
Remontées de l'exécutant : 0 sur les quatre chantiers Sonnet. CI rouges de la branche : une seule
citée, dans 0075 (Opus seul), due à la police absente de la CI.
Les écarts de qualité sont dans le bruit d'un échantillon de 4 contre 7.

### Conclusion, selon la règle tranchée (Tranché 3)

- Moins cher : oui, de peu et à coup sûr pour la part exécutée : économie directe 6 à 16 % du prix
  d'un chantier au tarif d'Opus ; médianes plus basses par chantier (−12 %) et pour 100 lignes (−12 %).
- Qualité au moins égale : non démontrée ; ni pire non plus (tests exacts 0,28 et 0,64).
- Donc : **revoir** (« quatre chantiers ne tranchent pas »). Recommandation soumise à l'auteur :
  garder Sonnet en exécution à l'essai, sans autre changement, et remesurer avec cet outil au
  huitième chantier Sonnet (blocs `modèles :` et prix collés à la clôture, action `M62-1`) ; y
  regarder d'abord les problèmes graves au premier tour et la part de la session, qui reprend
  l'économie quand elle fait elle-même les corrections.

## Clôture

`python -I modele/outils/cout_chantier.py --branche chantier/0062` (2026-12-17, avant le commit de
clôture ; l'envoi, la fusion et la passation n'y sont pas) :

```
fichiers lus : 2 sessions, 9 sous-agents, 0 ligne illisible
total : 1328 (1328121 tokens : entrée, création de cache, sortie)
cache : 28741 (28741470 tokens lus en cache, hors total)
contexte le plus long : 332 (331716 tokens), session
reprise : 0 %, aucune revue NE PASSE PAS
rôles par modèle :
  session, claude-opus-5-5 : 642 (642391)
  spec, claude-opus-5-5 : 231 (230712)
  tests, claude-sonnet-5-5 : 90 (90159)
  code, claude-sonnet-5-5 : 128 (128221)
  revue, claude-opus-5-5 : 142 (141603)
  autre, claude-sonnet-5-5 : 95 (95035)
prix (table du 2026-12-11) :
  claude-opus-5-5 : 14,07 $
  claude-sonnet-5-5 : 1,32 $
  total : 15,39 $
```

Sous l'estimation (×0,79). Écart médian recalculé, celui-ci compris : ×2,08 (`--ecart registre`).

- Tests : 57 verts (`python -m unittest outils/test_cout_chantier_prix.py
  outils/test_cout_chantier.py`), dont 34 neufs.
- Revue : 1 tour, PASSE, sur la CI verte 48824231605 ; 14 cassures tentées, 3 non vues, dont une
  sans effet sur le comportement. Six remarques : cinq reprises par la session (`cde9ff3`), non
  relues par un second tour ; une acceptée, le chemin de la table calculé dans `cout_chantier.py`
  et non dans `prix_chantier.py` (critère 11), au comportement égal.
- Remontées : 1. L'agent de code a signalé deux assertions de test contraires à la spec (critères 8
  et 15) ; la session les a corrigées (`7a51a93`).
- Ce chantier a lui-même tourné avec Sonnet en exécution : il compte pour la remesure, pas dans le
  tableau.

## Reste

- Remesure au huitième chantier Sonnet, ceux du tableau et celui-ci compris : mêmes colonnes, même
  règle (Tranché 3). Regarder d'abord les problèmes graves au premier tour et le prix de la
  session quand elle fait elle-même les corrections.
- Projet A : action `M62-1` à son prochain relais.
