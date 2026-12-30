# Discipline des règles

*Pour qui : qui propose, modifie ou retire une règle de `modele/`, de `global/` ou du `CLAUDE.md` de ce dépôt. Avant : l'échec que la règle doit éviter.*

Chaque règle de plus affaiblit l'attention portée aux autres. Une règle n'existe donc que pour
éviter un échec documenté, et sort quand elle ne sert plus ou quand elle nuit. Décidé dans
registre/0032.

## Entrer

Une règle n'entre qu'avec ces cinq réponses, écrites dans sa fiche. Tout autre chantier de méthode
(script, skill, simplification) donne au moins la première, gain espéré compris :

1. **L'échec évité**, inscrit au [registre des échecs](ECHECS.md). Vécu : la fiche ou l'incident. Externe : le lien.
   Avec lui, le **gain espéré sur douze mois**, en temps, tokens, minutes de CI ou défauts évités, chacun compté au
   coût de sa correction. Sous le coût estimé du chantier : pas de chantier, sauf garde-fou de l'irréversible ou du
   public, ou échec externe à essayer.
2. **Pourquoi pas plus léger**, dans cet ordre : un script ou un réglage qui l'applique seul ;
   sinon une simplification qui rend l'échec impossible ; sinon seulement, une règle écrite.
3. **Pour qui, dans quel contexte** : débutant, avancé, sessions parallèles ou sans
   surveillance. Le contexte décide du lieu : socle toujours chargé, fichier lu à la demande,
   skill.
4. **Un seul endroit.** Chercher la règle proche dans l'inventaire (registre/0032) et la
   compléter plutôt que d'en écrire une seconde. Une skill renvoie à un `CLAUDE.md`, elle ne le
   répète pas.
5. **La forme** : à l'impératif, en consigne positive quand c'est possible (« fais X » plutôt
   que « ne fais pas Y »).

Budget : 400 mots au plus pour `global/CLAUDE.md` et pour `modele/CLAUDE.md`. Une règle qui
entre au-delà en fait sortir une autre. Les règles à la demande (`modele/.claude/rules/`) se comptent
à part, sans plafond pour l'instant (registre/0073).

## Monter : hypothèse, règle de projet, règle commune

- **Hypothèse** : une pratique née d'un échec externe, ou dont la mesure est abandonnée. Un échec externe
  n'est jamais une règle directe : il se vérifie d'abord sur un petit cas.
- **Règle d'un projet** : après un essai mesuré dans un projet (registre/0023).
- **Règle commune** (`modele/`, `global/`) : après avoir marché dans deux projets, mesure
  relevée dans chacun.

Les projets ne gardent pas de règle de méthode à eux : ils remontent le constat ici, où l'on
voit l'ensemble des documents et leurs doublons.

## Sortir

- **Jamais déclenchée en six mois** : la situation qu'elle vise ne s'est présentée dans aucun
  journal, passation, fiche ou refus de script. Elle sort, ou repasse en hypothèse.
- **Nuisible** : citée comme cause d'un échec au [registre des échecs](ECHECS.md) (blocage, temps perdu,
  contradiction avec une autre règle). Elle se revoit ou sort à la révision suivante, sans
  attendre six mois.
- **Remplacée** par un script ou un réglage : la phrase sort du `CLAUDE.md` le jour où le
  script la tient.
- Les garde-fous de l'irréversible ou du public (rien de personnel, licences, `--no-verify`,
  envoi, secrets) ne sortent pas faute de déclenchement : ils sortent seulement quand un script
  les tient, ou par décision de l'auteur.

Chaque entrée, changement de niveau et sortie se décide dans une fiche, et se relève à la
révision mensuelle.

## Réviser chaque mois

Une session, une fiche `registre/NNNN-revision-AAAA-MM.md`, nature `arbitrage`. Cinq temps :

1. **Frictions.** Lancer `/insights` sur le mois ; lire les journaux, passations et fiches des
   projets suivis. Une friction qui revient, ou un blocage, devient une ligne de `ECHECS.md`.
2. **Échecs externes.** Relire la veille, thème « Échecs documentés d'agents et de skills ».
   Garder seulement ce qui touche une règle existante ou un trou évident, avec son lien ; il
   entre comme hypothèse.
3. **Chaque échec nouveau** reçoit sa réponse dans l'ordre : script ou réglage, simplification,
   règle écrite, ou rien et pourquoi. Une règle nouvelle passe par « Entrer ».
4. **Chaque règle** : a-t-elle servi depuis la dernière révision (situation rencontrée, refus de
   script, échec évité) ? Une règle citée comme cause dans `ECHECS.md` se revoit. Six mois sans
   déclenchement : elle sort ou repasse en hypothèse. Une hypothèse essayée avec sa mesure monte.
5. **Budget.** Recompter, et coller la sortie dans la fiche :
   `wc -w global/CLAUDE.md modele/CLAUDE.md CLAUDE.md`, plus les descriptions des skills chargées
   (`grep -L 'disable-model-invocation: true' global/skills/*/SKILL.md | xargs grep -h '^description:' | wc -w`).
   À part, les règles à la demande : `wc -w modele/.claude/rules/*.md`.
   Au-delà de 400 mots pour `global/CLAUDE.md` ou `modele/CLAUDE.md`, une règle sort avant
   toute entrée.

La fiche donne les chiffres avant et après : règles, mots toujours chargés, règles sans échec,
règles passées en script. Elle donne aussi la part de ce dépôt dans les tokens du
poste (`modele/outils/cout_chantier.py`) et, pour chaque chantier de méthode clos, le gain constaté face au gain espéré.
