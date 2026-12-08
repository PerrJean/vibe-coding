# 0031 — Ouverture d'un projet : la bonne méthode dès le premier jour

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `ouvert` | 80 | | |

Demande de l'auteur, relayée par le projet A le 2026-12-08, à inscrire dans la skill
ouverture-projet et dans `modele/`. Au projet A, la vérification a été corrigée incident par
incident, chaque correctif l'alourdissant, au lieu d'être revue en entier au passage aux sessions
parallèles (historique : premier commit le 2026-11-26 ; `pre-push` complet le 2026-11-30 ;
sessions parallèles le 2026-12-03 ; verrou, faux Python et cinq auto-tests du vérifieur le
2026-12-04 ; main bloquée le 2026-12-08, registre/0028).

## Proposition

1. Un squelette qui marche de bout en bout, avec sa CI, avant toute fonction : au premier commit,
   la commande de vérification, une CI qui la joue, un test trivial qui passe.
2. Des niveaux de vérification, chacun avec un budget de durée écrit et mesuré : avant un commit
   (format, lint, types des fichiers changés : quelques secondes) ; avant un envoi (tests
   rapides : moins d'une minute) ; CI de la branche ou de main (suite complète, seule juge :
   quelques minutes) ; CI de nuit ou à la demande (tests lents). Un test qui dépasse le budget de
   son niveau change de niveau, signalé par une mesure avant tout blocage.
3. La pyramide des tests : beaucoup de tests unitaires indépendants de l'horloge, du réseau et
   de la charge du poste ; moins d'intégration ; très peu de bout en bout.
4. main protégée par la CI, pas par le poste : on travaille sur des branches ; une branche
   n'entre dans main que si sa CI est verte.
5. La carte de structure de la skill architecte (registre/0030), avec un budget par bloc.
6. Des outils existants plutôt que des contrôles maison (skill chercher-l-existant) ; un contrôle
   maison doit lui-même être testé, et c'est l'origine des auto-tests lents du projet A.
7. Le parallèle prévu d'emblée : un worktree, des ports et des dossiers temporaires par session ;
   une suite lourde à la fois sur le poste, par mécanisme (registre/0018, partie (b)).
8. Chaque règle de méthode porte un déclencheur de révision (sessions parallèles, CI au-delà de
   son budget, nouvel utilisateur, plafond à 80 %) ; pas de règle avant le deuxième cas réel.
9. L'amélioration continue branchée dès le départ (registre/0029) : constats dans la passation,
   journal de méthode avec son bloc structuré, inscription du projet dans la liste des projets
   lus par ce dépôt.

Les projets existants rattrapent la méthode à leur prochaine migration, avec une liste de
contrôle des points 1 à 9.

Les points 2, 3, 4 et 7 sont passés à registre/0033 (niveaux de vérification), le 2026-12-08,
par décision de l'auteur : ils s'y spécifient et s'y codent ; cette fiche garde les autres.

## À tester

- Attendu : un projet ouvert avec cette méthode n'a, à sa première vague parallèle, aucun envoi
  refusé pour un délai et aucune vérification d'envoi au-delà de son budget.
- Essai : le prochain projet ouvert.

## Avant d'écrire

Passer par la discipline d'entrée (session « tour de contrôle ») : plusieurs points recoupent des
règles existantes (registre/0009, 0018, 0023, 0027), à fondre plutôt qu'à doubler.
