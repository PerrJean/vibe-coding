# 0058 — Estimation par rôle, revue à deux tours, écart médian par méthode

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `ouvert` | | | |

Ouverte le 2026-12-10 par la session maître, non lancée. Origine : un retour du projet A (son
registre, fiche de tri du 2026-12-10), collé par l'auteur.

## Constat

- Au projet A, six chantiers clos le même jour, menés par la skill chantier complète, ont coûté
  ×2,65 à ×5,38 leur estimation : 1 599 estimés, 5 928 réels (chiffres du projet).
- Chaque sous-agent lit 170 à 300 milliers de tokens du projet avant tout travail ; l'estimation
  brute ne le compte pas.
- La revue s'estime à un tour ; il y en a eu trois dans quatre chantiers sur six.
- L'écart médian mêle des chantiers sans sous-agent (×0,75) et avec (×2,65 à ×5,38) : il est
  passé de ×0,75 à ×3,62 en un jour.
- Dans ce dépôt : 0055, texte seul, ×3,15 (relecture de la spec non comptée) ; 0056, ×5,1 ;
  l'écart médian est passé de ×1,21 à ×2,08 (`python -I modele/outils/cout_chantier.py --ecart
  registre`, registre/0056).
- La troisième cause, les cassures que seule la revue trouve, est registre/0054.

## À faire

- Skill chantier, étape 1 : une estimation brute par rôle (spec, tests, code, revue,
  corrections) ; chaque sous-agent à son coût fixe mesuré (coût par rôle de
  `outils/cout_chantier.py` sur les chantiers clos) plus son travail ; la revue à deux tours par
  défaut.
- Écart médian calculé sur les seuls chantiers de même méthode (skill complète, texte seul,
  session seule) : la méthode notée dans la fiche, et `cout_chantier.py --ecart` qui les sépare.
- Complété par registre/0059 : l'estimation brute s'écrit dans la fiche, l'écart médian ne sert
  qu'au tri (au projet A, des `cout_estime` déjà corrigés et d'autres bruts faussaient la
  médiane) ; la spec a sa ligne parmi les rôles (un chantier l'avait omise).
- Complété le 2026-12-18 (E-102) : l'essai et les contrôles (essai sur une copie jetable, contrôles au
  hasard, rejeux, projet d'essai) forment un rôle de l'estimation brute ; un projet d'essai se
  dimensionne sur les projets réels.
- Passer par `DISCIPLINE-DES-REGLES.md`.
- Ordre : ne pas lancer le même jour que 0054, ni le même jour que le premier chantier sous le
  modèle d'exécution Sonnet, pour que chaque mesure dise ce qui agit.

- Complété par registre/0070 : neuf fiches closes du projet A au-delà du double de leur estimé ; sur ses
  onze derniers chantiers de code, écart médian ×1,35, trois au-delà de ×1,5, la revue à 30 % du total.

## Mesure

`cout_reel / cout_estime` sous 1,5 sur les cinq chantiers suivants, au projet A et dans ce dépôt.

- Complété par registre/0071 : ×2,88 (1 972 pour 684) ; revue 843 pour 110 estimés, en quatre tours ; tests et
  cassures 464 pour 100. Premier chantier de code mené avec les cassures de la skill 1.15 : leur coût entre
  dans l'estimation par rôle.

## Tranché

- 2026-12-26, l'auteur, au questionnaire de la session maître : prochain chantier de méthode, « 0077 avec
  0058 ». Pas le même jour que 0054 et 0071 (« Ordre »).
- 2026-12-10, l'auteur du dépôt : ouvrir la fiche (correctif demandé par le retour du projet A).
