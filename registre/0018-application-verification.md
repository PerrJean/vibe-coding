# 0018 — Application de 0009 : vérification, une par état, une à la fois

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `ouvert` | 120 | | `claude-opus-5-5` |

Groupe : vérification et crochets. Fiche d'application de registre/0009, section 1 (déjà en
attente avant la note du projet A du 2026-12-07). B1 à B3 passent à la fiche 0012.

## Leçons à trier, général ou particulier

| leçon de 0009 | correctif | où |
|---|---|---|
| Aa, A15 | liste des états verts dans le dossier commun du dépôt, lue par les crochets | `modele/verifier`, `pre-merge-commit`, `pre-push` |
| Ab | verrou : une vérification complète à la fois sur le poste | `modele/verifier` |
| Ac | un garde-fou s'essaie avant d'être diffusé ; un verrou plutôt que l'observation des processus | `modele/CLAUDE.md`, « Preuve » |
| Ad | mode « seulement des `.md` » | `modele/verifier` |
| A7 | la garde de taille de diff juge les commits d'origine d'une fusion | `modele/verifier` |
| Ak (piste) | la CI seule juge de la suite complète ; crochets locaux légers | `modele/verifier`, `.githooks/`, `CLAUDE.md` |

Registre/0009 attend, avant d'écrire, que le verrou, l'état vert partagé et le mode `.md` aient
tourné au projet A, et l'essai de la piste Ak. La note du 2026-12-07 relève un seul gain mesuré
de la vérification partagée (1 s et 4 s contre 333,5 s) ; rien sur le verrou ni sur Ak.

## À tester

- Attendu : une fusion ou un envoi d'un état déjà vérifié en moins d'une minute ; aucun faux
  échec de chronométrage sur une vague.
- Mesure : durées des crochets sur une vague, relevées dans la ligne « Mesures » (fiche 0014).
- Essai : le projet A, puis le projet B.

## Reste

- Demander au projet A le résultat de l'essai de Ak : s'il est retenu, Aa, Ab et une part de 0012
  deviennent en partie sans objet. Cette fiche attend ce résultat.
- Mesure de Ak, relevée par le projet A à sa prochaine vague : durée d'une session à part entre « code fini » et « prêt », commits qui touchent `PASSATION.md` par vague, heures de CI de la branche principale rouge. Avant : 68 CI dont 11 rouges, `./verifier` complet 907 s contre 15 s en rapide ; après adoption, une seule soirée : 6 CI, 0 rouge.

## Tranché

- 2026-12-07, l'auteur du dépôt, sur la fiche 0047 du projet A : la piste Ak, retenue en partie par le projet A, est écrite à l'essai : skill chantier (fait) ; `pre-push` du modèle limité à la vérification rapide sur une branche de session à part, et `pre-commit` qui refuse une fusion conclue après conflit sur une branche principale rouge (session du modèle à lancer).
