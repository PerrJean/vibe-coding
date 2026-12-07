# 0011 — Un chantier clos sans coût échappe à la mesure

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `modele` | `en cours` | 25 | | `claude-opus-5-5` |

Groupe : skill `chantier`. Source : note de transmission du projet A (2026-12-07), leçon 2.

## Constat

Au projet A, une fiche `chantier` close le 2026-12-05 n'a ni `cout_estime`, ni `cout_reel`, ni
liste « Prêt à coder ». Elle est née hors vague, dans une session de retours, sans passer par
la skill `chantier`. L'écart médian (fiche 0010) se calcule donc sans elle.

## Correctif proposé

1. Un contrôle de `./verifier` refuse une fiche de nature `chantier` au statut `clos …` dont
   `cout_reel` est vide.
2. La skill `chantier` dit qu'elle s'ouvre aussi pour un chantier né en cours de discussion :
   dès qu'un travail de code reçoit une fiche `chantier`, il passe par la skill.

## Où

`modele/verifier` (contrôle du registre) ; `global/skills/chantier/SKILL.md`, description et
étape d'entrée.

## À tester

- Attendu : aucune fiche `chantier` close sans coût réel.
- Mesure : `grep` des fiches `chantier` closes à `cout_reel` vide, sur le registre du projet
  d'essai, à la fin de sa prochaine vague.
- Essai : le projet A, puis un second projet.

## Général ou particulier

Général : la convention commune rend déjà `cout_reel` obligatoire à la clôture ; le contrôle la
fait respecter. Le contrôle lit l'en-tête de la convention, pas un format propre à un projet.

## Reste

- Le point 2 retouche une skill globale : accord de l'auteur du dépôt avant d'écrire.
- 2026-12-07, fait au modèle, point 1 : `./verifier` refuse une fiche `chantier` au statut
  `clos …` dont `cout_reel` est vide. L'en-tête se lit par le nom des colonnes, hors blocs de
  code ; une fiche sans l'en-tête de la convention est ignorée.
- 2026-12-07, fait, point 2 : skill chantier 1.1, description et étape 0 (fusion c9c553c).

## Tranché

- 2026-12-07, l'auteur du dépôt, questionnaire des retouches de skills : « Tout sauf l'attente » pour la skill chantier.
