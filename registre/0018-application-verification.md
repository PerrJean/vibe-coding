# 0018 — Application de 0009 : vérification, une par état, une à la fois

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `clos 2026-12-08` | 120 | 1661 | `claude-opus-5-5` |

Coût réel partiel : partie (a) seule, sous-agents seuls, la session maître qui l'a menée non
comptée. Hors écart médian (méthode de registre/0034). Clôture et retour : sections « Clôture
de la partie (a) » et « Retour ».

Mesure : partielle (session maître)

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

### Second tour (revue du 2026-12-07 : NE PASSE PAS)

Ajouts à la spec, après la revue et le tranché « contient » (fiche 0026, écart 1).

7. **Noms de branche** : une branche de réparation est une branche dont le nom contient
   `reparation` ; une branche de chantier, une branche dont le nom contient `chantier`, avec ou
   sans préfixe (`claude/…`). `pre-merge-commit` et `pre-commit` reconnaissent la réparation par
   la même règle, sur le nom de la branche fusionnée et sur toute branche, locale ou distante,
   qui pointe sur le commit fusionné. `./verifier` rend non bloquants les tests d'une branche de
   chantier, en rapide comme en plage. `PREFIXE_REPARATION` devient `MOT_REPARATION`.
8. **Plage, changements de type** : les fichiers changés de type (lien devenu fichier, `T`)
   sont contrôlés comme les ajoutés et modifiés (`ACMRT`), dans `./verifier` et dans
   `termes_interdits.py`.
9. **Plage, historique** : les secrets se cherchent dans les lignes ajoutées de chaque commit de
   la plage (`git log -p BASE..TIP`), et les termes interdits dans les fichiers de chaque commit,
   lus à ce commit : un secret ajouté puis retiré dans la plage est refusé.
10. **Plage, CONTRAT.md** : contrôlé seulement s'il est dans la plage.
11. **Plage, tests** : si TIP n'est pas le commit sorti (`HEAD`), les tests de la plage ne
    tournent pas sur le poste ; un avertissement le dit, la CI de la branche les joue.
12. **`pre-push` sans entrée de Git** (lancé à la main, entrée sur un terminal) : vérification
    complète, comme avant ce chantier. Git appelle aussi `pre-push` pour un envoi déjà à jour,
    avec un tube vide : rien à vérifier, le crochet laisse passer (constaté le 2026-12-08, dans
    un dépôt jetable).
13. **`termes_interdits.py`** passe BASE et TIP à git après `--end-of-options`.
14. **CI** : `controles.yml` joue `outils/tester_crochets.sh` avec le bash du système, délai du
    job porté à 25 minutes.

Troisième tour (revue du 2026-12-08 : NE PASSE PAS ; tranché du même jour) :

15. **Plage sans base** : aucune base commune trouvée, la base est l'arbre vide ; tout le contenu
    de TIP est contrôlé, lu dans TIP, jamais sur le disque. Remplace « aucune base trouvée :
    vérification complète » du point 1.
16. **Envoi mixte** : un envoi qui vise la principale et d'autres branches joue la complète pour
    la principale et la plage de chacune des autres ; refus si l'une échoue.
17. **Plage, commit par commit** : fichiers interdits, données et poids sont jugés aussi sur les
    fichiers de chaque commit de la plage, lus à ce commit (fusions comprises, contre leur
    premier parent) ; les secrets et les termes des fusions aussi (C17).
18. **Secrets, fichiers marqués binaires** : le diff des lignes ajoutées passe `--text`, en
    rapide comme en plage.

Critères ajoutés, dans `outils/tester_crochets.sh` ou `outils/tester_verifier.sh` :

- C8. Branche `claude/reparation-x` fusionnée sur la principale rouge : acceptée, sans conflit
  comme après conflit ; `claude/autre` : refusée.
- C9. Branche `claude/chantier-x` : tests de la plage en échec, poussée acceptée avec « NON
  bloquant » ; `claude/autre` : refusée.
- C10. Lien symbolique devenu fichier avec un secret, dans la plage : poussée refusée.
- C11. Secret ajouté puis retiré dans deux commits de la plage : poussée refusée.
- C12. Terme interdit (la liste de test en porte un vrai) dans un fichier de la plage : refusée ;
  le même terme dans un fichier lu sur le disque mais pas dans TIP : sans effet.
- C13. CONTRAT.md trop long déjà dans BASE, plage qui ne le touche pas : acceptée.
- C14. Poussée d'une branche qui n'est pas celle sortie, test rouge dans la plage : acceptée
  avec l'avertissement « tests non joués ».
- C15. `pre-push` lancé sans entrée de Git : vérification complète.
- C16. Envoi déjà à jour (tube vide) : accepté, aucun test lancé, aucune vérification jouée.
- C17. Secret, ou terme, ajouté par la résolution d'une fusion de la plage puis retiré : refusée.
- C18. Terme interdit ajouté puis retiré dans deux commits de la plage : poussée refusée.
- C19. Lien devenu fichier, trop long ou portant un terme (règles sur la liste des fichiers) : refusée.
- C20. Terme dans l'auteur, ou le validateur, d'un commit de la plage autre que TIP : refusée.
- C21. Branche orpheline portant un secret, poussée sans être sortie : refusée.
- C22. `git push origin main b`, b portant un secret absent du disque : refusé.
- C23. `.env` ajouté puis retiré dans la plage : refusée ; de même un fichier trop lourd.
- C24. Secret dans un fichier marqué `binary` par `.gitattributes`, dans la plage : refusée ; et
  au commit (`--rapide`) : refusé.
- C4 rendu stable : son refus doit venir du défaut ancien qu'il vise, et la liste des tests lancés
  se relève pour la seule poussée de C4.

Hors tour : un sous-module vers un commit inconnu refusé à tort (déjà vrai en `--index`) ;
`--source` de `git check-attr` (git 2.40, absent du git d'Apple).

Hors partie (a) : Aa, Ad, A7 (attendent le résultat de Ak au projet A) ; Ab passe en partie (b).

## Partie (b) — verrou par poste (inscrite le 2026-12-08, à lancer après la (a))

Remplacée par registre/0033 (niveaux de vérification, verrou de poste), lancée à part le
2026-12-08. Le texte ci-dessous reste comme trace de la proposition.

Constat : registre/0027, second incident. Le verrou de `./verifier` du projet A, dans le dossier
commun git, ne couvre qu'un dépôt ; six suites de test d'un autre dépôt ont fait tomber sa
vérification complète en faux échecs par délai (15 tests arrêtés vers 480 s). Ak ne rend pas Ab
inutile : l'envoi de la branche principale reste complet.

Proposition, revue contre la pratique publiée :

1. **Verrou tenu par le système, pas par un fichier témoin.** Un `verrou_poste.py` sans
   dépendance prend un verrou `fcntl` (Linux, macOS) ou `msvcrt.locking` (Windows) dans le dossier
   utilisateur, puis lance la vérification ; le système le relâche à la mort du processus. Pas de
   `mkdir` ni de détection par numéro de processus : un tel verrou survit à un arrêt brutal, et
   les numéros se recyclent. `flock` en ligne de commande manque sous Git Bash et dans macOS.
2. **N places, une par défaut**, réglables en tête de `./verifier`, comme le pot de jetons de
   GNU make. Les modes complet et fusion et les bancs de `outils/` attendent une place, avec un
   message qui nomme qui la tient ; le mode rapide et le mode plage n'en prennent pas. Attendre,
   pas échouer, comme les files des serveurs de CI.
3. **Délais** : un test arrêté par son délai est étiqueté « délai », à part des échecs ; un
   rejeu unique, visible et compté, pour cette seule catégorie ; le compte va dans la ligne
   « Mesures » de la passation de vague. Règle des tests : attendre une condition, pas une durée.
4. **Budget de durée par test** (constat du projet A, 2026-12-08, registre/0028) : `./verifier`
   mesure chaque test et avertit au-delà d'un budget (par exemple 10 s pour un test unitaire),
   avant qu'un délai ne fasse échouer quoi que ce soit ; le test qui dépasse change de niveau.
5. **Auto-tests de `./verifier` sans `./verifier` réel** : ils vérifient un comportement (le
   second attend, le verrou est rendu, une erreur de l'interpréteur est un échec) avec de fausses
   étapes de quelques dixièmes de seconde et une horloge injectée. Au projet A, ceux qui relancent
   le vrai `./verifier` complet prennent de 301 à 485 s sur le poste, contre 1 à 11 s en CI.
6. **Une pause n'est plus à demander** : une session qui attend le verrou n'a rien à mettre en
   pause (registre/0027, troisième incident).

Sources consultées le 2026-12-08 : BashFAQ 045 (Wooledge) ; `lock-and-run.sh` de GCC ;
documentation de `filelock` et de `fasteners` ; manuel de GNU make, « POSIX Jobserver » ;
Jenkins « Throttle Concurrent Builds » ; arXiv 2402.05223 ; étude des tests système de SAP HANA
(TUM) ; GitLab, « Unhealthy tests » ; Google Testing Blog, mai 2016 ; VS Code, « Dealing with
Test Flakiness ».

- Attendu : aucune vérification tombée en faux échec par délai quand deux sessions vérifient.
- Mesure : à la passation de vague, les attentes de place (nombre, durée) et les tests
  étiquetés « délai ».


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

## Clôture de la partie (a) (2026-12-08)

Coût réel 1661 (milliers de tokens), somme des compteurs `subagent_tokens` du harnais pour les
sous-agents dont la description cite 0018 : tests 631, code 462, revue 568 (1 661 164 tokens,
`python -c "print(631290+461645+568229)"`). Écart 1661 / 90 = ×18,46. Écart médian : ×10,85,
registre/0025 seul ; 0018 compté, il passerait à ×14,66 (médiane de deux), mais un coût partiel
en reste hors. Modèle de plan et d'exécution : le courant, aucune remontée.

Fait : `pre-push` (complet vers la principale, plage ailleurs, envoi mixte, tube vide, terminal),
`./verifier --plage` (fichiers et chaque commit de la plage lus dans git, fusions comprises,
arbre vide pour une branche orpheline, secrets dans les seules lignes de hunk),
`termes_interdits.py --plage`, `pre-commit` et `pre-merge-commit` sur la CI de la principale,
`ci_principale.sh` partagé ; bancs `outils/tester_crochets.sh` et `outils/tester_crochets_plage.sh`,
131 appels de contrôle (61 et 70, `grep -cE '^\s*(accepte|refuse|verifie) '`), critères C1 à
C28, joués en CI par `controles.yml` ; `guide/outillage.md` et `guide/migration.md`. Diff contre
`main` : 14 fichiers, 1 305 lignes ajoutées, 79 retirées (`git diff --stat 5bf4f9d...HEAD`).

Revue : quatre revues NE PASSE PAS, puis une vérification PASSE (tours de code nommés dans les
commits). Première revue : noms de branche, changements de type, historique de la plage,
CONTRAT.md, tests hors HEAD, crochet lancé à la main (points 7 à 14, C8 à C16). Deuxième :
branche sans base, envoi mixte, commit par commit, fichiers marqués binaires (points 15 à 18,
C17 à C24). Troisième : secret dans une ligne qui commence par « + », déjà-vu trop lent, réf.
locale avec espaces (C25 à C27 ; banc ramené de 37 995 ms à 16 180 ms). Quatrième, ciblée :
faux secret tiré de l'en-tête `+++ b/` du diff, corrigé par le filtre des hunks (C28), seau
jamais négatif.

## Retour

Prévu 90, mesuré 1661 sans la session maître. Causes de l'écart, par catégorie :

- **Défaut évitable par le processus** (la plus lourde) : la spec remplaçait un contrôle
  complet par un contrôle partiel sans dire ce que le complet garantissait. Chaque tour de revue
  a trouvé une garantie perdue (historique, fusions, auteurs, binaires, orphelines) : quatre
  revues au lieu d'une, et dix-huit points de spec au lieu de six. Une liste d'équivalence écrite avant
  les tests (« ce que vérifiait le complet ; ce que vérifie la plage ; l'écart accepté ») les
  aurait posés au premier tour. Le chantier touchait aussi trois mécanismes d'un bloc (crochets,
  vérifieur, CI) : chaque correction rejouait tous les bancs.
- **Incompréhension** : « branche de session à part » lue comme un préfixe ; tranché le
  2026-12-07 (toute branche autre que la principale), puis « contient » au second tour.
- **Périmètre ajouté** : la partie (b), inscrite en cours de route, sortie ensuite vers
  registre/0033 ; sans effet sur le coût de la (a).
- **Poste ou outil** : bancs lents sous Git Bash, bash 3.2 de macOS à tenir (tableaux indexés au
  lieu de tableaux associatifs), et les suites de revue lancées en parallèle qui ont fait échouer
  un autre projet (E-61, E-62, E-71).

Échec inscrit : E-78. Ligne candidate pour la skill chantier, soumise à l'auteur.

## Reste

- Points 5 et 6 de la troisième revue, passés à registre/0033 : bancs jamais joués sous
  bash 3.2 avant fusion ; `git push origin b:main` contrôle le disque et non le commit poussé.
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
- 2026-12-08, l'auteur du dépôt : « oui, inscris-le en partie (b) de 0018 », la proposition
  corrigée après la revue de la pratique publiée ; à lancer après la partie (a).
- 2026-12-08, l'auteur du dépôt, après la revue du second tour : branche sans base, « Arbre vide
  comme base » ; envoi mixte, « Plage de b2 en plus » ; fichiers interdits, poids et données,
  « Oui, commit par commit » ; secrets des fichiers marqués binaires, « Oui, partout » (`--text`).
