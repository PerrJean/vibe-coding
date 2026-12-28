# 0078 — Une correction de revue n'ajoute pas de cas hors spec

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `global` | `en cours` | 280 | | `claude-opus-5-6`, `claude-sonnet-5-6` |

Méthode : texte seul

Réservée et écrite le 2026-12-26 par la session maître, à la clôture de registre/0058, dont l'écart de coût a pour
cause `défaut évitable par le processus`. Lancée le 2026-12-28 avec sa voisine (0078, 0079), à la demande de l'auteur, en session à part,
skill chantier 1.18, branche unique `chantier/0078-0079`, partie de `30545aa`. Liens : registre/0058, registre/0066, registre/0077.

## Constat

registre/0058 et 0077 : cinq tours de revue pour deux estimés, 537 milliers de tokens pour 250. Le code était
juste au premier. Les trois refus suivants portent sur une puce de règle.

| Tour | Ce qui s'est passé |
|---|---|
| 1 | Geste joué sur deux états de la principale seulement ; un troisième le rend faux. |
| 2 | La correction ajoute un geste qui modifie l'état avant de le lire : deux cas de panne de plus. |
| 3 et 4 | La session a ajouté au tour 2, sans question, un cas hors spec, la tête détachée : quatre défauts. |
| 5 | PASSE, une fois ce cas restreint sur décision de l'auteur. |

## À faire

À trancher au questionnaire du chantier.

- **A.** Entre deux tours, une correction ne traite que les problèmes de la liste ; un cas de plus est une question
  pour l'auteur ou une ligne du « Reste ».
- **B.** Un geste de règle à plusieurs états reçoit son contrôle de masse avant la première revue, comme un calcul :
  la règle écrite pas à pas dans un script, jouée sur tous ses états. Ici 36, 48 puis 64 cas, moins d'une minute
  chacun, venus après les refus.
- Passer par `DISCIPLINE-DES-REGLES.md` ; ajouter l'échec à `ECHECS.md`.

## Mesure

Avec `M77-1` : problèmes nés d'une correction par tour de revue. Référence : 5 en quatre tours. Attendu : 0.

## Lancement

`python -I modele/outils/cout_chantier.py --ecart registre`, texte seul : écart médian ×1,30 (0048, 0056, 0061, 0054,
0072) ; session 231, spec 95, revue 92. Deux fiches sur une branche : lecture, relecture de la spec et tours de revue
sont communs, comptés par moitié dans chacune.

| Rôle | Estimé | Pourquoi |
|---|---|---|
| session | 130 | moitié d'une lecture commune, deux phrases à écrire |
| spec | 45 | moitié d'une relecture |
| revue | 105 | moitié de deux tours ; un tour sur un petit diff avec code a coûté 107 (registre/0058) |
| tests, code, corrections, essai, autre | 0 | texte seul |

Découpe : un mécanisme. Idées : pas de backlog ; aucune ligne « remplacer » ne touche ces fichiers (`grep -n remplacer
registre/0*.md`, filtré sur `ecart_chantier|cout_chantier|chantier/SKILL`). Architecte : sans objet, aucun code. Étapes
5 et 6 sautées. État de référence, `30545aa` : CI verifier-depot 52005379875 verte ; garde `--disque` 0 ;
`controler_versions_skills.py` accepté.

## Discipline (entrer)

1. **Échec** : E-112, vécu (registre/0058, « Revue », tours 2 à 5).
2. **Plus léger** : aucun script ne sait qu'un cas est hors spec ; jugement, donc règle.
3. **Pour qui** : tout chantier relu par un agent, texte seul compris. Lieu : skill chantier.
4. **Un seul endroit** : A à l'étape 7, que suivent les deux méthodes ; B complète la puce « Geste conseillé », qui
   demande déjà chaque valeur d'un état et deux passages, mais ni script, ni combinaisons, ni moment.
5. **Forme** : impératif, « à l'essai ».

## Spec

Spec relue par un agent neuf (rôle spec), avec celle de registre/0079 : 12 points, dont 2 bloquants, 12 repris.

Fichiers : `global/skills/chantier/SKILL.md` (1.19, version commune avec 0079), `CHANGELOG.md`, `ECHECS.md` (E-112),
cette fiche.

1. **Entre deux tours** (A), étape 7, texte seul compris. Une correction traite les problèmes de la liste du relecteur,
   avec leurs autres chemins (« Après NE PASSE PAS ») et leurs autres endroits (« Texte répété »), rien d'autre.
   - Un cas de plus, c'est-à-dire un état ou un usage que la spec ne prévoit pas, va au « Reste » de la fiche. Un autre
     chemin vers un défaut de la liste, une faute née de la correction ou un manquement à la spec trouvé en route n'en est
     pas un : il se corrige. (Reformulé au tour 1 ; d'abord « que la règle ou le code ne couvrait pas ».)
   - La correction ne tient pas sans lui : une question à l'utilisateur, avant de l'écrire. Accepté, il entre dans la
     spec, et le tour suivant est complet, texte seul compris.
2. **Contrôle de masse d'un geste** (B), puce « Geste conseillé ». Un geste qui lit un état avant d'agir se joue avant la
   première revue sur chaque valeur de cet état, comme aujourd'hui ; si deux états ou plus se combinent, par un script
   de la session, qui suit la règle écrite pas à pas dans des dépôts jetables, sur leurs combinaisons. Nombre de cas, de
   fautes et d'arrêts dans la fiche. Une correction qui touche le geste : le rejouer avant le tour suivant. La phrase
   actuelle est remplacée, pas doublée.
3. **Ne change pas** : une garde corrigée reçoit toujours un test par autre chemin trouvé ; un plafond dépassé suit sa
   section ; les remarques mineures d'un PASSE font partie de la liste.

### Critères

- A1 : registre/0058 rejouée sur le texte : la tête détachée, ajoutée au tour 2, va au « Reste » ou en question ; les
  états de la spec, deux fusions de suite, se jouent par script avant le tour 1.
- A2 : aucune contradiction dans la skill : `git grep -nE "autres chemins|chaque valeur|entre deux tours"` sur `global`,
  `modele`, `guide` : chaque endroit relu, son verdict noté dans la fiche.
- A3 : `controler_versions_skills.py` accepte ; garde `--disque` à 0 ; CI `verifier-depot` verte.

## Tranché

Questionnaires du 2026-12-28, l'auteur, « Question par question » :

1. A, un cas de plus en corrigeant : « Noté pour plus tard », question seulement si la correction ne tient pas sans lui.
2. B, un geste à plusieurs états : « Avant la 1re revue ».
3. Specs de 0078 et 0079, une seule branche, une revue commune : « Validées ».

## Construction

Skill chantier 1.19 : étape 7 (A), puce « Geste conseillé » (B, phrase remplacée).

- A1, registre/0058 rejouée sur le texte : la tête détachée est un état que la spec ne prévoyait pas, donc « Reste » ou
  question ; la principale (à jour, en retard, en avance, divergée) et la distante (présente, absente, injoignable) se
  combinent, donc script avant le tour 1, deux fusions de suite.
- A2, `git grep -nE "autres chemins|chaque valeur|[Ee]ntre deux tours" -- global modele guide` : quatre endroits, tous dans la
  skill chantier. Ligne 29, « aucune CI entre deux tours » : autre sujet. Ligne 29, la règle neuve. Ligne 66, « chercher les
  autres chemins » : repris par la règle neuve. Ligne 82, la puce remplacée. Aucune contradiction.
- Geste conseillé par ces textes : aucune commande neuve.

## Revue

Commune avec registre/0079. Défauts comptés pour les deux fiches.

- Tour 1, complet, agent neuf, sur `fe8f1a5`, CI verifier-depot 52261717929 verte : NE PASSE PAS, « code juste ».
  - Bloquant, cette fiche : « un état que la règle ou le code ne couvrait pas » envoyait au « Reste » un manquement à la
    spec trouvé entre deux tours. Corrigé : « que la spec ne prévoit pas », un manquement se corrige. Tous les endroits,
    `git grep -noE "([Uu]n cas de plus|ne couvrait pas)" -- global modele guide CHANGELOG.md ECHECS.md` et les deux fiches :
    skill, `CHANGELOG.md`, `ECHECS.md`, cette fiche ; quatre corrigés.
  - Mineurs, registre/0079 : aucun test ne fixait l'en-tête exact, cas « Verdict rendu » ajouté, la cassure du relecteur
    rejouée rougit ; la convention ne disait pas « un numéro seul », repris, dans la skill aussi.
  - Hors spec, au « Reste » de registre/0079 : signaler un tableau de tours dont aucune ligne n'est comptée.
