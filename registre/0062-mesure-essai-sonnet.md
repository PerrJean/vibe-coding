# 0062 — Mesurer l'essai Sonnet : coût et qualité

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `en cours` | 1685 | | `claude-opus-5-5` |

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

## Reste
