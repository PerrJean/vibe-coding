# 0034 — Mesure du coût des chantiers

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `en cours` | 1628 | | `claude-opus-5-5` |

Écart médian : ×10,85, sur le seul chantier clos chiffré du registre (0025 : 543 / 50) ; moins de
cinq, ceux qui existent. Estimation brute 150 (outil et tests 90, convention, skill, guide et
CHANGELOG 40, recompte 20) ; × 10,85 = 1 628.

But, validé par l'auteur le 2026-12-08 : une méthode commune de mesure du coût des chantiers, où
chaque mesure sert à améliorer le processus ou à mieux arbitrer, sinon on ne la prend pas.

## Constat

- Retour du projet A du 2026-12-08, constat 8 : son chantier 0049 coûte 339 (milliers de tokens)
  en sous-agents seuls, 1 721 tout compté, session du chantier comprise. L'écart médian, calculé
  sur les sous-agents seuls, sous-estimait d'un facteur cinq.
- La convention commune dit « relevé dans les compteurs de l'outil » sans dire lesquels, et « un
  chantier mené en session principale n'a aucun coût mesurable » : la session qui orchestre n'est
  jamais comptée.
- Dans ce dépôt, 0025 (543) et 0030 (1 340 à ce jour) sont la somme des compteurs
  `subagent_tokens` du harnais : sous-agents seuls, session du chantier exclue.

## À faire

Méthode validée par l'auteur le 2026-12-08 (consigne de la session maître) :

1. Coût total (`cout_reel`, en milliers de tokens) : `input_tokens` + `cache_creation_input_tokens`
   + `output_tokens`, chaque réponse comptée une fois (par `message.id`), sur la transcription de
   la session du chantier et celles de tous ses sous-agents, de l'ouverture de la fiche à la
   clôture. Sert à arbitrer (écart médian, estimations).
2. Lectures de cache relevées à part, jamais sommées au total : signal de contexte trop long.
3. Coût par rôle (spec, tests, code, revue, corrections), rendu mesurable.
4. Part de reprise : coût dépensé après la première revue NE PASSE PAS, rapporté au total.
5. Champ « cause de l'écart » à la clôture : défaut évitable par le processus, incompréhension,
   périmètre ajouté, poste ou outil. Les deux premières appellent un correctif de méthode.
6. Durée et allers-retours avec l'auteur : déjà dans le bloc de vague ; y renvoyer.

Règles : un chantier par session à part (compte exact) ; un chantier mené dans une session maître
est marqué « partiel » et sort de l'écart médian ; un seul outil de relevé ; recompter les cinq
derniers chantiers clos tant que leurs transcriptions sont sur le poste, ceux qu'on ne peut
recompter sortent du calcul avec une mention. Écarté (aucune décision n'en dépend) : prix en
euros, détail par outil, coût par ligne de code.

## Lancement (2026-12-08)

Session à part, branche `chantier/0034`, consigne de la session maître. État de référence :
`python .githooks/garde_publication.py --disque`, code 0 ; le dépôt n'a pas d'autre vérification
rapide. Coordination : la session du chantier 0033 modifie les garde-fous de la skill chantier,
`guide/outillage.md`, `guide/migration.md` et le CHANGELOG ; ce chantier ne touche dans la skill
qu'aux étapes 1 et 10 et à la ligne de version.

## Discipline d'entrée

Les cinq réponses de `DISCIPLINE-DES-REGLES.md` pour les lignes de la convention et de la skill
chantier qui changent.

1. **Échec évité** : E-76 (`ECHECS.md`) : au projet A, 339 en sous-agents seuls, 1 721 tout
   compté ; l'écart médian de ce dépôt (0025) porte le même biais.
2. **Pourquoi pas plus léger** : la mesure est un script, `modele/outils/cout_chantier.py` ; la
   règle écrite se réduit à « relevé par l'outil », plus les deux marques que le script ne peut
   pas deviner (mesure partielle, cause de l'écart).
3. **Pour qui, dans quel contexte** : tout projet qui tient un registre, sessions parallèles
   surtout. Lieu : la convention du registre et la skill chantier, lues à la demande ; aucun mot
   ajouté à un `CLAUDE.md`.
4. **Un seul endroit** : CV-04 et CV-07 (convention) et CH-06, CH-36 (skill chantier, étapes 1 et
   10) de l'inventaire (registre/0032) sont complétées ; CV-05 (« un chantier mené en session
   principale n'a aucun coût mesurable ») est remplacée par la marque « partiel ». CH-50 (garde-fous
   de la skill : coût d'un sous-agent relevé au harnais) contredit la méthode : hors du périmètre
   de ce chantier (section tenue par 0033), voir « Reste ».
5. **Forme** : à l'impératif, sans justification dans la convention ni dans la skill.

Statut : **hypothèse** jusqu'à l'essai de l'outil sur un chantier réel.
