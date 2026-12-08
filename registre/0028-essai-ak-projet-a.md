# 0028 — Essai d'Ak commandé au projet A : l'envoi de main en vérification rapide

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `modele` | `en cours` | 5 | | `claude-opus-5-5` |

Commande d'essai de ce dépôt au projet A, sur son constat majeur du 2026-12-08. La piste Ak vient
de registre/0018 (« la CI seule juge de la suite complète ; crochets locaux légers ») ; la
partie (a) de 0018 ne l'applique qu'aux branches autres que la principale. Cet essai l'étend à
l'envoi de la principale, au projet A seulement, jusqu'à sa prochaine migration.

## Constat

Chiffres relevés par le projet A, sortie de son crochet au dernier envoi.

- Depuis le 2026-12-07 au soir, trois `git push origin main` refusés par `pre-push` (vérification
  complète) ; deux commits locaux attendent.
- Aucune erreur de code : les échecs sont des auto-tests de `./verifier`, arrêtés par leur délai.
  Ces tests relancent le vrai `./verifier` complet à l'intérieur d'un test. Le plus long :
  482 s pour un délai de 480 s ; total de la vérification : 577,7 s. Les mêmes tests passent en
  CI en 1 à 11 s.
- Le poste était chargé par les suites de ce dépôt (registre/0027, troisième incident) ; même
  sur un poste calme, ces tests restent au bord de leur délai.
- Trois essais dans les mêmes conditions avant de lire les durées : constat mineur du projet A,
  qui relève de registre/0029.

## Commande

Au projet A, jusqu'à la migration qui apporte 0018 :

1. `pre-push` vers la branche principale joue la vérification rapide, la même que `pre-commit`,
   et les tests des modules touchés ; non plus la suite complète.
2. La CI de la principale juge seule la suite complète. La garde existante reste : CI de la
   principale rouge, aucune fusion sauf une branche de réparation.
3. Les auto-tests lents de `./verifier` se jouent à part, à la main, poste calme, ou en CI.
4. Le projet A ne change rien d'autre à ses crochets ni à ses règles ; il note l'écart dans sa
   fiche d'adoption d'Ak et le retire à la migration.

## À tester

- Attendu : aucune suite complète sur le poste pendant une vague du projet A ; pas plus de CI
  rouges sur la principale qu'avant ; aucun envoi refusé pour un délai.
- Mesure, relevée par le projet A à la passation de sa prochaine vague : envois de la principale
  et leur durée ; CI de la principale, rouges et vertes ; heures de CI rouge. Avant (registre/0018,
  « Reste ») : 68 CI dont 11 rouges ; `./verifier` complet 907 s contre 15 s en rapide.
- Le résultat revient ici, puis à registre/0018 : s'il est bon, la partie (a) de 0018 l'étend au
  modèle (envoi de la principale compris) avant sa clôture.

## Fait

- 2026-12-08, projet A : essai en place (sa fiche 0047, « Essai d'Ak ») ; la principale est
  poussée, l'envoi a pris 10 s en vérification rapide seule ; les deux CI de la principale qui
  ont suivi sont vertes. Les mesures de « À tester » viennent à sa prochaine passation de vague.
- Constat du même jour, projet A : le commit qui met l'essai en place a pris 109 s, au-delà du
  plafond de 60 s, à cause des mêmes auto-tests lents du vérifieur, joués par `pre-commit`. Même
  défaut que le constat de cette fiche ; correctif dans registre/0018, partie (b), point 5.

## Tranché

- 2026-12-08, l'auteur du dépôt, à la question « comment le projet A pousse-t-il main en
  attendant ? » : « (b) Essai d'Ak commandé », plutôt qu'un dernier envoi complet poste arrêté.
