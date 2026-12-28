# 0083 — Les règles communes, les mêmes sur chaque poste

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 1080 | | `claude-opus-5-6` |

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
