# 0018 — Application de 0009 : vérification, une par état, une à la fois

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `en cours` | 120 | | `claude-opus-5-5` |

Partie (a), lancée le 2026-12-07 : estimée à 90 brut. Écart médian non calculable : aucun
chantier clos chiffré dans le registre (0001 et 0006, seules fiches closes, n'ont pas de
`cout_reel`). Estimation gardée à 90.

État de référence, worktree `chantier/0018` sur a2b1ad8, poste Windows (Git Bash) :
`outils/tester_verifier.sh` 0 échec ; `outils/tester_installateur.sh` 14 échecs, liens
symboliques absents sous Git Bash, vert en CI Linux et macOS ; garde de publication `--disque`
code 0.

## Partie (a) — spec

Crochets de `modele/.githooks/`, suite au tranché du 2026-12-07 et aux réponses du même jour.

1. **`pre-push`** lit sur son entrée les lignes que Git lui passe (réf. locale, sha local, réf.
   distante, sha distant). Une ligne de suppression (sha local nul) est ignorée.
   - Une réf. distante `refs/heads/<principale>` : `./verifier` complet, comme aujourd'hui.
   - Toute autre branche : `./verifier --plage <base> <sha local>`. Base : le sha distant ; s'il
     est nul (première poussée), la base commune avec `<distant>/<principale>`, à défaut avec
     `<principale>`. Aucune base trouvée : vérification complète.
   - Plusieurs réfs dans un envoi : la complète une fois si l'une vise la principale, sinon une
     vérification par réf. ; refus si l'une échoue.
2. **`./verifier --plage BASE TIP`** : la vérification rapide, appliquée aux fichiers ajoutés ou
   modifiés entre BASE et TIP, lus dans TIP (pas sur le disque) : chemins interdits, données,
   tailles, secrets dans les lignes ajoutées de la plage, termes interdits, CONTRAT.md, fiches du
   registre, puis les tests des modules touchés par la plage, non bloquants sur `chantier/*`,
   bloquants ailleurs, comme `--rapide`. La taille de diff par commit n'est pas rejouée :
   `pre-commit` l'a jugée commit par commit.
3. **`termes_interdits.py --plage BASE TIP [--auteur]`** : les fichiers ajoutés ou modifiés de la
   plage, lus dans TIP ; `--auteur` contrôle l'auteur et le validateur de chaque commit de la
   plage.
4. **`pre-commit`**, commit qui conclut une fusion en conflit (`MERGE_HEAD` présent) sur la
   branche principale : refus si la dernière CI terminée de la principale est rouge, sauf si
   `MERGE_HEAD` est la tête d'une branche `reparation/*`, locale ou distante. Mêmes messages et
   mêmes cas tolérés (gh absent, réseau, CI illisible : avertit, laisse passer) que
   `pre-merge-commit`.
5. La lecture de la CI de la principale vit dans un seul fichier, `.githooks/ci_principale.sh`,
   lu par `pre-commit` et `pre-merge-commit` ; `PRINCIPALE`, `PREFIXE_REPARATION` et
   `WORKFLOW_CI` s'y déclarent une fois, et `pre-push` y prend `PRINCIPALE`.
6. Tout reste compatible avec le bash 3.2 de macOS.

### Critères d'acceptation

Testés par `outils/tester_crochets.sh`, dans un projet jetable tiré de `modele/`, avec un dépôt
distant nu local et un faux `gh` qui rend la conclusion voulue. Joué en CI par `controles.yml`,
avec le bash du système.

- C1. Poussée d'une branche autre que la principale : mode plage ; seuls les tests des modules
  touchés par la plage tournent ; un défaut ancien hors de la plage ne bloque pas.
- C2. Première poussée d'une branche : base prise sur la principale distante ; mêmes effets.
- C3. Secret ajouté dans la plage : poussée refusée.
- C4. Poussée de la principale : vérification complète, tous les tests.
- C5. Fusion en conflit conclue sur la principale, CI rouge : commit refusé ; CI verte : accepté ;
  depuis `reparation/<nom>`, CI rouge : accepté ; sur une autre branche, CI rouge : accepté ; gh
  absent : averti, accepté.
- C6. `pre-merge-commit` inchangé dans ses effets : fusion sans conflit sur la principale, CI
  rouge, refusée ; depuis `reparation/<nom>`, acceptée.
- C7. `outils/tester_verifier.sh` reste vert ; le mode `--plage` y est ajouté au tour des modes.

Hors partie (a) : Aa, Ab, Ad, A7 (attendent le résultat de Ak au projet A).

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
- 2026-12-07, l'auteur du dépôt : une « branche de session à part », pour `pre-push`, est toute
  branche autre que la principale.
- 2026-12-07, l'auteur du dépôt : sur une telle branche, `pre-push` contrôle les fichiers de la
  plage poussée et lance les tests des modules qu'elle touche ; la CI de la branche joue la suite
  complète.
