# 0029 — Amélioration continue : le processus vit ici, les constats remontent

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `modele` | `ouvert` | 60 | | |

Demande de l'auteur, relayée par le projet A le 2026-12-08. L'auteur codera longtemps, avec des
IA et sur plusieurs projets : une amélioration de méthode se rentabilise souvent au deuxième,
troisième ou quatrième projet. Il veut un fonctionnement qui s'améliore de lui-même, le plus
tôt possible.

Garde-fou, même jour : la session « tour de contrôle » trie les règles existantes et pose une
discipline d'entrée (échec cité, ordre script, simplification, règle). Ce qui suit entre par
elle : rien de cette fiche n'arrive dans un `CLAUDE.md` avant d'y être passé.

## Demandes

1. **Le processus vit dans ce dépôt.** Un changement de méthode (crochets, `./verifier` et ses
   modes, règles de méthode des `CLAUDE.md`, skills, session maître et sessions à part) s'écrit
   d'abord ici, avec sa fiche ; un projet l'adopte par migration. Un projet qui voit un défaut de
   méthode ne le corrige pas chez lui : il écrit un constat. Un essai dans un projet n'a lieu que
   sur commande d'une fiche d'ici (comme registre/0028), et son résultat y revient.
2. **Tout problème de processus remonte**, majeur (blocage : envoi ou fusion refusés pour une
   raison de méthode, verrou, règles qui se contredisent, session arrêtée faute de règle) ou
   mineur (boucle d'itération trop longue, même si elle aboutit ; décision prise après coup qui
   pouvait l'être avant).
3. **Signaux d'une boucle trop longue** (seuils proposés, à trancher) : même commande ou même
   test relancé une troisième fois pour le même sujet ; troisième aller-retour avec l'auteur sur
   un même point ; `cout_reel` au-delà du double de `cout_estime` ; étape au-delà du double de sa
   durée attendue ; question dont la réponse était dans un fichier du projet ; plafond atteint
   sans avertissement. Signal atteint : la session s'arrête, écrit le constat, change de méthode
   ou demande ; pas un essai de plus dans les mêmes conditions.
4. **Forme du constat** : projet (anonymisé), date, niveau ; faits et mesures avec leur commande ;
   cause supposée ; correctif proposé et où il irait ; ce que le projet a fait en attendant.
5. **Traitement ici** : chaque constat reçoit une fiche, correctif ou refus motivé ; un constat
   majeur se traite avant la vague suivante du projet qui l'a remonté. Priorité au gain par
   projet multiplié par le nombre de projets à venir. Chaque correctif dit comment on saura
   qu'il a marché ; sans effet mesuré, il se revoit. La migration reste courte et sûre, et son
   coût se mesure.
6. **Bilan à chaque version du modèle** : constats par niveau et par famille, délai de
   traitement, mesures des correctifs ; une famille qui revient est un défaut de conception. À
   chaque version majeure, revue face aux pratiques reconnues (pyramide des tests, crochets
   rapides, CI comme juge, tests indépendants de l'horloge, quarantaine des tests instables,
   revue d'architecture), une fiche par écart.
7. **Lecture des journaux des projets**, en lecture seule, à chaque vague de ce dépôt : ce qui a
   changé depuis le dernier commit lu (journal de méthode, clôtures et `cout_reel` du registre,
   « À savoir » de la passation, idées, `git log`). Une liste locale, ignorée par git, associe
   chaque lettre (projet A, B…) à son dossier, aux fichiers lisibles et au dernier commit lu.
   Jamais d'écriture dans un projet, jamais les dossiers que son `CLAUDE.md` interdit.
8. **Un journal plus exploitable** : chaque section de vague garde son récit et ajoute un bloc
   structuré, toujours le même : constats, coûts estimés et réels des fiches closes, durées de
   vérification et de CI, allers-retours avec l'auteur par sujet. Ce dépôt tient le sien : ce
   qu'il a lu, les leçons, les fiches ouvertes, les correctifs livrés et leur mesure.

## Constats déjà reçus (2026-12-08, projet A)

| constat | niveau | fiche |
|---|---|---|
| main bloquée par les auto-tests lents du vérifieur | majeur | 0028, 0018 (b) |
| trois envois identiques avant de chercher la cause | mineur (signal 1) | ici, point 3 |
| pause demandée trois fois à ce dépôt, sans effet | majeur | 0027, troisième incident |
| structure décidée après coup, un écran au bord de son plafond de poids | mineur (signal 6) | 0030 |

## Fait

- 2026-12-08, point 7 : `outils/lire_projets.py`, en lecture seule, et sa liste locale ignorée
  par git (`outils/projets-lus.json`, modèle `outils/projets-lus.exemple.json`), testé par
  `outils/tester_lire_projets.py` en CI. Première lecture du projet A (2026-12-07 au 2026-12-08,
  59 commits) en 1,4 s, sans écriture dans son `.git` ; ce qu'elle a appris est dans
  `JOURNAL_METHODE.md`.
- 2026-12-08, point 8 : `JOURNAL_METHODE.md` de ce dépôt, tranché par l'auteur (même nom et même
  forme que dans les projets) ; forme du bloc de vague, « liste à champs fixes », tranchée par
  l'auteur et décrite dans `guide/outillage.md`.
- Reste : chaque projet ajoute le bloc à sa prochaine section de vague (à porter par la
  migration) ; la liste locale se crée sur chaque poste de lecture, après la fusion de cette
  branche (le chemin par défaut n'est ignoré qu'à partir d'elle).

## À tester

- Attendu : chaque constat majeur traité avant la vague suivante du projet qui l'a remonté ;
  20 % du coût estimé de chaque vague de ce dépôt passés à des fiches de processus.
- Mesure : au bilan de version, constats reçus et délai de traitement par niveau.

## Tranché

- 2026-12-08, l'auteur du dépôt : part réservée, « Constats majeurs + 20 % » : les constats
  majeurs passent avant la vague suivante, hors quota ; 20 % du coût estimé de chaque vague vont
  en plus aux fiches de processus.
- 2026-12-08, l'auteur du dépôt : arrivée des constats, « Lecture des journaux » : les constats
  vont dans le bloc structuré du journal de méthode de chaque projet, lu ici en lecture seule ;
  pas de boîte de réception commune, aucun projet n'écrit dans ce dépôt.
