# 0054 — Moins de tours de revue : casser aux bons endroits, refuser pour un vrai défaut

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `ouvert` | | | |

Ouverte le 2026-12-10 sous le titre « La cassure faite par l'agent des tests, avant la revue »,
réécrite le 2026-12-17, non lancée. Origine : le rapport d'usage de Claude Code (Insights) du
2026-12-04 au 2026-12-10, puis la remesure de l'essai Sonnet (registre/0063). Liens : E-82, E-95,
registre/0043, registre/0058.

## Pourquoi la réécrire

La première version confiait à l'agent des tests une passe de cassures avant la revue. Le projet A l'a
pratiquée sans l'attendre, menée par la session, dans huit chantiers (0074, 0077, 0082, 0084, 0085,
0089, 0090, 0092 de son registre). Résultat : aucun n'a passé la revue au premier tour, et la médiane
reste à 3 tours, comme sans elle (registre/0063). La passe seule ne suffit pas.

## Constat

Ce que les relecteurs ont trouvé après la passe (clôtures des fiches du projet A,
`git show main:<fiche>`) :

| Famille | Exemples | Fiches |
|---|---|---|
| Bornes et égalités | `<` contre `<=`, premier et dernier jour, départage de deux valeurs égales | 0074, 0084, 0085, 0086 |
| Absent, `null`, mauvais type, nom hérité | champ absent contre `null`, montant en nombre, `__proto__` | 0077, 0084, 0086, 0087 |
| Cas combinés | identiques à trois et plus, groupes partagés, ordre des entrées | 0085, 0092 |
| Branches hors de la liste des gardes | choix pris par le codeur ou la session, garde héritée d'un module commun | 0074, 0085, 0087 |
| Geste réel de l'utilisateur | étape absente de la doc, essai coupé puis repris | 0090 |

Deux causes, distinctes :
1. **La passe vise à côté** : les branches du code et les gardes de la spec, pas ces cinq familles. Dans
   0087, elle a porté sur une implémentation de référence, pas sur le code réel.
2. **Le verdict coûte un tour pour un test manquant.** À l'étape 7, une cassure qu'aucun test ne voit est
   un problème de la liste, donc un NE PASSE PAS et un tour complet. Dans 0082, 0084, 0086 et 0092, chaque
   NE PASSE PAS porte sur des tests manquants, le code étant jugé juste par la fiche : 10 refus sur 11
   tours de revue. Un relecteur neuf trouve toujours une cassure de plus (0092). Réserve : au premier
   tour de 0084, une remarque a aussi fait corriger le code (un élément `null` arrêtait le programme).

## À faire

Skill chantier, étapes 5 et 7 ; à trancher au questionnaire du chantier.

- **A. Le verdict sépare défaut et test manquant** (recommandé). Un défaut de code, un écart à la spec ou
  un problème de sécurité : NE PASSE PAS, nouveau tour, comme aujourd'hui. Seulement des tests
  manquants, le code étant juste : PASSE SOUS RÉSERVE. Chaque test s'ajoute, la cassure du relecteur est
  rejouée et doit rougir, la CI repasse au vert, sans nouveau tour. Si un test ajouté oblige à changer
  le code, un nouveau tour est dû (il l'aurait été au premier tour de 0084).
- **B. La passe avant la revue vise les cinq familles** (recommandé). L'agent des tests, repris et non
  relancé à neuf, casse le code réel une fois vert, une cassure à la fois, et rend un tableau « famille →
  cassure → test qui rougit ». Une famille sans objet se dit. Le relecteur reçoit le tableau et cherche
  ailleurs. Pour un texte d'installation ou une commande, dérouler le geste pas à pas.
- **C. Le contrôle croisé pour un calcul pur** (option). Une version naïve de la spec, écrite dans les
  tests, comparée au code sur des milliers de petits cas à graine fixe. Proposé par 0092, essayé nulle
  part : à n'employer que si la spec nomme un calcul sans entrée ni sortie.
- Tout choix pris hors plan par le codeur ou la session reçoit son test au moment où il est pris (0085).
- Passer par `DISCIPLINE-DES-REGLES.md` : entrée « à l'essai ».

Risque de A : un défaut de code que seul un tour de plus aurait vu. Garde-fou : le relecteur dit
explicitement « code juste » pour rendre PASSE SOUS RÉSERVE, et la mesure compte les défauts trouvés
après la clôture.

- Complété par registre/0070 (E-105) : une doublure d'une API du navigateur se vérifie une fois contre le
  vrai navigateur avant les tests ; une spec qui réutilise une règle existante liste les cas de cette
  règle. L'agent des tests n'écrit pas de version complète pour valider ses tests : la version naïve de
  l'option C suffit, et chaque série de tests prend un agent neuf (472 pour 170 et 815 pour 266 estimés).
- Complété par registre/0070 : la référence de la mesure devient les onze chantiers de sa section
  « Référence de 0054 » (médiane 2 tours, 2 sur 11 au premier tour), le projet A ayant changé sa revue
  et ses modèles depuis registre/0063.
- Complété par registre/0070, « Seconde lecture » : huit chantiers de plus, 3 sur 19 au premier tour en tout.
  Trois se sont clos sur un NE PASSE PAS repris sans second tour, dont deux avec des défauts de code : dire
  dans la skill quand un second tour est dû. Le brief de l'agent des tests donne le dossier de ses sorties.

## Mesure

Sur les cinq chantiers de code suivants du projet A, contre les douze de registre/0063 : tours de revue
(médiane 3), revues sans NE PASSE PAS au premier tour (2 sur 12), prix de la revue (médiane 3,54 $,
`modele/outils/cout_chantier.py`), problèmes graves au premier tour (4 sur 12), défauts de code trouvés
après la clôture (0 attendu). Compter à part les PASSE et les PASSE SOUS RÉSERVE.

A et B agissent sur la même mesure : lancés ensemble, elle dira s'ils marchent, pas lequel agit.

## Quand la lancer

Après cinq chantiers menés au projet A avec son `CLAUDE.md` de 400 mots, pour ne pas mêler deux
changements de méthode. Jamais en même temps que 0058 ou 0061. La skill étant reliée à `~/.claude`,
la fusion s'applique aussitôt au projet A : fusionner entre deux vagues.

## Tranché

- 2026-12-25, l'auteur : premier chantier de méthode une fois la vague du projet A finie (registre/0070) ;
  « Tu peux lancer dès que tu as la main ». Vague finie à `4995dac`.
- 2026-12-10, l'auteur du dépôt : ouvrir la fiche.
- 2026-12-17, l'auteur du dépôt : « ok pour ces deux chantiers », dont la réécriture de cette fiche,
  sans la lancer.
- 2026-12-18, l'auteur du dépôt : 0061 et 0054 ensemble, mesure du lot entier ; deux chantiers à la
  suite, 0061 d'abord (fusionnée, 31156a1), puis cette fiche avec 0066, en un chantier.
- 2026-12-20, l'auteur du dépôt, au questionnaire de la passation de vague : « 0066 écrite, lot après
  A » : lancée quand le projet A aura clos son cinquième chantier sous son `CLAUDE.md` de 400 mots.
