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

## Spec

## Mesure

## Reste
