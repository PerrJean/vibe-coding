# 0010 — Estimation : contrat écrit d'avance et écart médian dans la skill chantier

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 30 | | `claude-opus-5-5` |

Groupe : skill `chantier`. Source : note de transmission du projet A (2026-12-07), leçon 1.
Reprend les points A12, A13 et B8 de registre/0009, que la fiche 0012 laisse donc de côté.

## Constat

Au projet A, réel sur estimé : deux chantiers lancés sans contrat écrit d'avance ont fini à
×3,1 et ×2,6. Les cinq suivants, lancés avec contrat d'avance, liste « Prêt à coder » et
estimation corrigée par l'écart médian des cinq derniers chantiers clos : ×1,07, ×0,79, ×1,03,
×1,03, ×1,05 (en-têtes des fiches du projet A).

## Correctif proposé

Dans la skill `chantier` :

- étape d'entrée : un chantier ne passe au code que si son contrat, son plan d'écran et
  l'identité visuelle sont validés (A12) ;
- étape 1 : l'estimation part de l'écart médian des cinq derniers chantiers clos, écrit dans la
  fiche ; un lot de n points s'estime point par point (A13, B8) ;
- étape 10 : la clôture relève le coût par rôle (tests, code, revue) et recalcule l'écart médian.

`modele/registre/0000-convention.md`, « Mesure » : l'écart médian se lit à chaque estimation.

## Où

`global/skills/chantier/SKILL.md`, étapes d'entrée, 1 et 10 ; `modele/registre/0000-convention.md`.

## À tester

- Attendu : `cout_reel / cout_estime` sous 1,5.
- Mesure : le ratio des cinq chantiers suivants, dans un projet autre que le projet A.
- Essai : le prochain projet qui ouvre des chantiers par la skill.

## Général ou particulier

Général : tout projet qui estime ses chantiers. La liste « Prêt à coder » dépend du type de
projet (plan d'écran et identité visuelle n'ont de sens que pour une interface) : la skill les
demande seulement quand le projet a des écrans.

## Reste

- Retouche d'une skill globale : accord de l'auteur du dépôt avant d'écrire.
- 2026-12-07, fait : skill chantier 1.1 (entrée, étapes 1 et 10) et convention du modèle, « Mesure » (fusion c9c553c). Reste la mesure de « À tester ».

## Tranché

- 2026-12-07, l'auteur du dépôt, questionnaire des retouches de skills : « Tout sauf l'attente » pour la skill chantier.
