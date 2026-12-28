# 0078 — Une correction de revue n'ajoute pas de cas hors spec

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `global` | `en cours` | 270 | | `claude-opus-5-6`, `claude-sonnet-5-6` |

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
| revue | 95 | moitié de deux tours, à 92 à 95 le tour (calcul de registre/0079) |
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

Fichiers : `global/skills/chantier/SKILL.md` (1.19, version commune avec 0079), `CHANGELOG.md`, `ECHECS.md` (E-112),
cette fiche.

1. **Entre deux tours** (A), étape 7, texte seul compris. Une correction traite les problèmes de la liste du relecteur,
   avec leurs autres chemins (« Après NE PASSE PAS ») et leurs autres endroits (« Texte répété »), rien d'autre.
   - Un cas que ni la liste ni la spec ne nomment va au « Reste » de la fiche.
   - La correction ne tient pas sans lui : une question à l'utilisateur, avant de l'écrire. Accepté, il entre dans la
     spec ; le tour suivant est complet, la spec ayant changé (règle existante).
2. **Contrôle de masse d'un geste** (B), puce « Geste conseillé ». Un geste qui lit un état avant d'agir se joue avant la
   première revue par un script qui suit la règle écrite pas à pas, dans des dépôts jetables, sur les combinaisons de
   ses états, absence et échec de lecture compris, puis deux fois de suite. Commande, nombre de cas, de fautes et
   d'arrêts dans la fiche. Une correction qui touche le geste : le rejouer avant le tour suivant.
3. **Ne change pas** : une garde corrigée reçoit toujours un test par autre chemin trouvé ; un plafond dépassé suit sa
   section ; les remarques mineures d'un PASSE font partie de la liste.

### Critères

- A1 : registre/0058 rejouée sur le texte : la tête détachée, ajoutée au tour 2, va au « Reste » ou en question ; les
  36 cas se jouent avant le tour 1.
- A2 : aucune contradiction dans la skill : `git grep -nE "autres chemins|chaque valeur|entre deux tours"` sur `global`,
  `modele`, `guide`, sortie dans la fiche.
- A3 : `controler_versions_skills.py` accepte ; garde `--disque` à 0 ; CI `verifier-depot` verte.
