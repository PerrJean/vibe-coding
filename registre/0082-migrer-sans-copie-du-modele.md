# 0082 — Migrer un projet qui n'a pas copié le modèle

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `guide` | `clos 2026-12-28` | 400 | 571 | `claude-opus-5-6` |

Méthode : texte seul
Mesure : partielle (session maître)

Ouvert le 2026-12-28, réservé par registre/0081 (tri, « Chantiers »). Mené par la session maître, sur la branche
`chantier/0082`, pendant que 0074 se mène dans une session à part.

## Constat

- Le projet D suit la méthode sans avoir copié le modèle : vérifieur et crochets propres. Sa migration de 4.2 à 4.8 a
  classé chaque ligne du guide à la main : 11 actions écartées sur 20 notées, un chantier de 814 milliers de tokens pour
  450 estimés (registre/0081).
- La marche à suivre compare des fichiers copiés (`git diff --no-index <fichier du projet> <dépôt>/modele/<fichier>`) :
  sans copie, l'étape n'a pas d'objet. La plupart des lignes disent quel fichier reprendre, pas quel service il rend.
- Le projet D a noté `écartée` deux actions seulement remises à plus tard (`M42-1`, `M49-1`). Une action notée n'est plus
  rappelée au démarrage (`outils/migrations.py`, `ligne_migration`) : le rappel est perdu.
- Le gabarit du journal porte une ligne « Migrations comprises à la copie ». Recopiée dans un projet qui n'a rien copié,
  elle marque comme appliquées des actions qu'il n'a pas faites. Le projet D l'a vu et l'a retirée. Son tampon 4.8, recopié
  tel quel, éteint de même les sept actions de la section 4.8 (`outils/migrations.py`, `dues`).

## Discipline

Sans objet : `guide/` est une doc, aucune règle de `modele/` ni de `global/` n'entre, ne monte ni ne sort.

## Estimation

`python modele/outils/cout_chantier.py --ecart registre`, méthode « texte seul » : écart médian ×1,30 ; médianes : session
231, spec 95, revue par tour 92, 1 tour.

- session : 150, une section, une colonne de 20 cellules, la fiche, le CHANGELOG ;
- spec : 90, une relecture, le guide entier à lire ;
- tests, code : 0, sans objet ;
- revue : 160, deux tours : chaque cellule est une affirmation à vérifier ;
- corrections, essai, autre : 0.

Somme : 400.

Étapes 5 et 6 sautées (texte seul) ; à leur place, la garde et la lecture du guide par `outils/migrations.py`. Ce dépôt n'a
pas de backlog. `git grep -n "remplacer .* par" registre` : aucune ligne « Reste » ne vise `guide/migration.md`.

## Spec

Spec relue par un sous-agent neuf : 10 points, dont 3 bloquants (tampon et rappel), tous repris.

Fichiers : `guide/migration.md`, `CHANGELOG.md`, cette fiche.

1. **Section nouvelle « Projet qui n'a pas copié le modèle »**, entre « La marche à suivre » et la première section de
   version ; « Pour qui » et l'introduction y renvoient en une phrase. Elle dit ce qui change dans la marche à suivre :
   1. point 3, la version : pas de journal, le créer depuis le gabarit, sans sa ligne « Migrations comprises à la copie », et
      son tampon remplacé par la version de départ, celle dont le projet suit la méthode ; inconnue : pas de tampon, le
      signal liste alors toutes les actions ;
   2. point 4, la comparaison : comparer des services, pas des fichiers, avec la table du point 2. L'équivalent fait déjà ce
      que dit « Ce qui change » : rien à écrire. Il ne le fait pas : l'ajout se fait dans l'équivalent. Pas d'équivalent : la
      table et la colonne disent si c'est sans objet, la colonne l'emportant ; sinon, le proposer à l'humain, jamais l'ajouter d'office ;
   3. point 6, le tampon : seul le journal en porte un ; il passe à une version quand toutes les actions de sa section sont
      notées, pas avant. Une action publiée remise à plus tard le retient donc, et le signal affiche aussi le retard ;
   4. point 7, la note : équivalent en place ou complété, `adaptée`, en le nommant ; sans objet durable, ou refusée par l'humain,
      `écartée`, avec la raison ; « plus tard », ne rien noter, car tout statut noté, même inventé, éteint le rappel. Une
      ligne sans identifiant remise à plus tard s'inscrit au registre ou à la passation du projet. Une mesure se prend avec
      l'équivalent ; impossible, l'écrire à la puce « Mesures pour le modèle », avec la raison ;
   5. point 8 et verification-prealable : `./verifier` se lit « le vérifieur du projet » ; la comparaison des fichiers
      tamponnés ne s'applique pas.
2. **Table des services**, dans cette section, une ligne par groupe de fichiers : fichiers entre accents graves, service rendu,
   équivalents fréquents, sans objet quand. Elle couvre `git ls-files modele`, et `blocs.json`. Elle sert surtout aux
   sections de 4.3 à 4.7, dont les lignes n'ont pas d'identifiant.
3. **Quatrième colonne « Sans copie du modèle »** dans les deux tables d'actions : ce que l'action apporte, puis « Sans objet : »
   et le cas durable, et « Plus tard : » et la condition quand il y en a une. Action sans fichier à copier : « Vaut telle
   quelle », puis son cas sans objet. Action retirée : « Sans objet ».
4. **Convention des identifiants** (section « De 4.7 à 4.8 ») : une action nouvelle remplit cette colonne ; un fichier nouveau
   de `modele/` entre dans la table des services.
5. **CHANGELOG**, « À paraître » : une entrée.

Contraintes : `outils/migrations.py` lit les trois premières cellules d'une ligne dont la première est un identifiant seul. La
colonne nouvelle vient en quatrième ; aucune première cellule de la table des services n'est un identifiant seul ; aucune
cellule nouvelle ne contient de barre verticale.

Hors périmètre : `outils/migrations.py`, un statut « reportée » au journal, les skills, `modele/`.

### Critères

- C1 : les actions que lit `outils/migrations.py` (identifiant, version cible, à faire, mesure) sont identiques avant et après.
- C2 : comptées par `migrations.cellules`, les lignes des tables touchées ont autant de cellules que leur en-tête ; chaque
  quatrième cellule est remplie.
- C3 : un script compare les chemins et motifs entre accents graves de la table à `git ls-files modele` : aucun fichier oublié.
- C4 : sur les 20 actions que lit le script, classées pour le projet D par la seule colonne : `M42-1`, `M49-1` et `M60-1` tombent
  en « plus tard » ; moins de 5 ne se classent pas par elle. Rien ne s'écrit dans le projet.
- C5 : `migrations.ligne_migration`, sur des journaux en mémoire écrits selon la section : une action de 4.8 remise à plus tard
  est nommée ; une action écartée ne l'est pas ; tout noté et tampon à 4.8, aucune action de 4.8 n'est nommée.
- C6 : `python .githooks/garde_publication.py --disque` sort en 0.

## Mesure

À la prochaine migration d'un projet sans copie : actions classées par la seule colonne, actions classées à la main,
tokens du chantier. Attendu : moins d'un quart classées à la main ; 814 milliers de tokens au projet D.

## Tranché

- 2026-12-28, l'auteur du dépôt : « Lance 0082 » ; contenu, « Valider » ; une action remise à plus tard, le numéro de version du
  projet, « Il attend ».

## Contrôles

Joués sur le texte écrit, avant la revue, par un script du scratchpad qui importe `outils/migrations.py` :

- C1 : `actions` rend la même liste avant (`origin/main`) et après, 20 actions.
- C2 : 21 quatrièmes cellules remplies, l'action retirée comprise ; tables touchées régulières.
- C3 : aucun fichier de `git ls-files modele` oublié ; `blocs.json` en plus, voulu.
- C5 : `M42-1` non notée, tampon 4.7 : nommée ; `M48-1` écartée : tue ; tout noté, tampon 4.8 : aucune action de 4.8 ; journal
  sans tampon : version inconnue, 20 actions.
- C6 : garde `--disque`, code 0.
- « Ces fichiers se copient sans le reste du modèle » : les quatre scripts de coût copiés seuls dans un dossier jetable rendent
  l'écart par méthode et le relevé d'une transcription.

C4, rejoué par le relecteur du tour 1, à l'aveugle : 20 actions classées par la seule colonne, 0 non classable ; `M42-1`,
`M49-1`, `M60-1` en « plus tard ». Les 13 actions de la section à paraître concordent avec registre/0081.

Tour 1, défauts et endroits (`git grep -nE "protection de branche|passe-le à|quand toutes les actions" guide modele`) :
la phrase du gabarit du journal contredit la règle du tampon, corrigée dans le journal du projet, `modele/` étant hors
périmètre ; la protection de branche, aux deux endroits ; `M71-1`, dont `M77-1` suit le cas.

## Revue

| Tour | Verdict | Nature | Défauts |
|---|---|---|---|
| 1 | NE PASSE PAS | complet, diff contre la spec | 3 ; six remarques mineures, reprises |
| 2 | NE PASSE PAS | ciblé, corrections | 1, né d'une remarque mineure reprise au tour 1 (`M45-1`) ; deux remarques mineures reprises |
| 3 | PASSE | ciblé, correction | 0 ; deux remarques mineures, dont une reprise dans la spec |

## Clôture

`python -I modele/outils/cout_chantier.py <transcription> --depuis 2026-12-28T15:20:00Z`, relevé avant le commit de clôture
(l'envoi, la CI et la fusion n'y sont pas ; une part du lancement de 0074 peut y être) :

```
fichiers lus : 1 session, 6 sous-agents, 0 ligne illisible
période : du 2026-12-28T15:26:48Z au 2026-12-28T15:39:41Z
total : 571 (570633 tokens : entrée, création de cache, sortie)
cache : 7218 (7217577 tokens lus en cache, hors total)
contexte le plus long : 253 (253469 tokens), session
rôles :
  session : 236 (236478)
  spec : 90 (90205)
  revue : 244 (243950)
reprise : 23 % après la coupure du 2026-12-28T15:38:23Z, premier rendu NE PASSE PAS d'une revue : revue : tour 1 de 0082
modèles :
  claude-opus-5-6 : 571 (570633), cache 7218 (7217577)
rôles par modèle :
  session, claude-opus-5-6 : 236 (236478)
  spec, claude-opus-5-6 : 90 (90205)
  revue, claude-opus-5-6 : 244 (243950)
prix (table du 2026-12-26) :
  claude-opus-5-6 : 5,80 $
  total : 5,80 $
prix par rôle :
  session : 3,57 $
  spec : 0,62 $
  revue : 1,62 $
```

| Rôle | Estimé | Réel |
|---|---|---|
| session | 150 | 236 |
| spec | 90 | 90 |
| revue | 160 | 244 |

571 / 400 = ×1,43. Cause de l'écart : trois tours de revue pour deux prévus, le deuxième refus étant né d'une remarque mineure
reprise au tour 1. Mesure partielle : elle n'entre pas dans l'écart médian. Remontées de modèle : aucune, un seul modèle.

## Reste

- La mesure ci-dessus, à la prochaine migration d'un projet sans copie.

- `guide/migration.md`, section à paraître, ligne `verifier` du tableau des fichiers : `||` non échappé entre accents graves, donc
  des cellules en trop à l'affichage. Défaut antérieur, hors spec.
- Les projets qui ont copié le modèle ont le même risque : le point 6 de la marche à suivre fait avancer le tampon même quand
  une action publiée est remise à plus tard. À étendre si le cas se présente.
