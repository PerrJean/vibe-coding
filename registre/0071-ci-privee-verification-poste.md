# 0071 — CI d'un dépôt privé et vérification sur le poste

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-26` | 684 | 1972 | `claude-opus-5-6`, `claude-sonnet-5-6` |

Méthode : skill complète

Réservée le 2026-12-25 dans registre/0070 (« Tri », « Seconde lecture », « Chantiers », « Tranché »).
Écrite et menée le 2026-12-26 en session à part, skill chantier 1.15, branche `chantier/0071`, partie de
`acc8ab5`. Échec : E-103. Règles remplacées : registre/0043 (revue sur CI verte), registre/0061 (toute
branche intègre la principale après chaque fusion).

## Constat

| Point | Mesure | Source |
|---|---|---|
| Quota de CI d'un dépôt privé presque vide, fusions bloquées, réparation comprise | 1 887 minutes du 1er au 17 décembre, pour 2 000 par mois (1 937 par la somme des lignes ci-dessous) | projet A, registre/0106 du projet ; E-103 |
| Une CI par tour de revue et par commit intermédiaire | 233 envois pour 75 branches ; 47 tours de revue (249 minutes), 86 commits intermédiaires (433) | idem ; règle de registre/0043 |
| Chaque fusion fait intégrer la principale par toutes les branches | 25 intégrations, 129 minutes | idem ; règle de registre/0061 |
| Un envoi de la principale par fusion | 162 envois, 605 minutes | idem |
| La session à part intègre la principale, puis la session maître la réunit encore | une vérification complète de plus pour trois chantiers, une dizaine de minutes d'attente | registre/0070, « Seconde lecture » |
| Le modèle ne dit rien du quota : ce dépôt, public, ne paie aucune minute | | E-103 |

Ce que donnerait la règle au projet A : calcul sur les minutes de son mois de décembre, 17 jours, hors
raccourcis de la CI (`python -I -c`, sommes des lignes ci-dessus ; 146 minutes hors envois ; principale par
lot comptée 13 jours à 5 minutes). Un calcul, pas une mesure.

| En place | Minutes sur 17 jours | Par jour | Mois de 31 jours |
|---|---|---|---|
| règles actuelles | 1 937 | 114 | 3 532 |
| une CI par branche | 1 126 | 66 | 2 053 |
| une CI par branche, principale par lot | 586 | 34 | 1 069 |

Réserve : le projet A est sans CI d'envoi jusqu'au 2027-01-01. Il juge ses tours de revue sur le poste
depuis le 2026-12-18, mais « une CI par branche » n'y a pas encore tourné : rien ici n'est éprouvé.

## Lancement

Estimation brute, par rôle : session 230 ; spec 90 ; cassures 60 ; tests 40 ; revue 110 ; corrections 40.
Somme 570, × 1,20 = 684. Écart médian, `python -I modele/outils/cout_chantier.py --ecart registre`
(2026-12-26) :

```
  0060, clos 2026-12-17 : cout_estime 978, cout_reel 1169, ×1,20
  0062, clos 2026-12-17 : cout_estime 1685, cout_reel 1328, ×0,79
  0061, clos 2026-12-18 : cout_estime 570, cout_reel 418, ×0,73
  0068, clos 2026-12-18 : cout_estime 702, cout_reel 2271, ×3,24
  0054, clos 2026-12-26 : cout_estime 500, cout_reel 652, ×1,30
médiane : ×1,20
```

Idées : ce dépôt ne tient pas de backlog ; aucune ligne « remplacer » ne touche les fichiers du chantier
(`grep -n remplacer registre/*.md`).

Architecte : `carte.py --racine .` : aucun fichier de blocs, donc cas 1, appel dû. Un seul script touché :
`modele/.githooks/ci_principale.sh`, 134 lignes (`wc -l`), ajout estimé 15, plafond 500. Une seule place
possible, la fonction `fusion_principale`, qui juge déjà la fusion pour les deux crochets : pas de
décision à ouvrir. La structure est relue avec la spec par l'agent neuf.

État de référence, sur `acc8ab5` : `bash outils/tester_crochets.sh bash` : 0 échec, 6 min 5 s ; `python
.githooks/garde_publication.py --disque` : code 0 ; `wc -w` : `modele/CLAUDE.md` 370, `global/CLAUDE.md` 400,
`CLAUDE.md` 950, `modele/SESSIONS_PARALLELES.md` 185.

Existant : le projet A a écrit les trois mécanismes (`ci_principale.sh`, 211 lignes avant son chantier,
`minutes-ci.mjs`, 358). Repris ici : la comparaison des arbres. Le reste attend sa fiche.

## Découpage

Quatre mécanismes : les règles de revue, d'envoi et de fusion ; le crochet qui juge une fusion à l'arbre
différent ; le secours quand le quota est vide ; la CI raccourcie. Proposé :

- **ici** : les règles, le crochet, et le quota noté à l'ouverture d'un projet privé. Le crochet ne peut pas
  attendre : aujourd'hui une CI verte suffit à fusionner sans aucun test, même si la principale a avancé.
  Retirer la réintégration de registre/0061 sans lui rouvrirait E-91.
- **0075, secours du quota** : mode poste daté, refus de quota reconnu, compteur de minutes. Source :
  registre/0105 et registre/0106 du projet A.
- **0076, CI raccourcie** : documents seuls, arbre identique, envoi dépassé, délai de l'installation du
  navigateur. Source : registre/0106 du projet A. Après sa mesure de fin janvier.

Numéros 0075 et 0076 : à confirmer par la session maître, qui les réserve.

## Discipline (entrer)

| | Tour jugé sur le poste, un envoi | Fusion à l'arbre différent | Quota à l'ouverture |
|---|---|---|---|
| 1. Échec | E-103 ; revient sur E-82, dont la garantie reste : aucune revue sur une suite rouge | E-91 | E-103 |
| 2. Plus léger | aucun script ne sait qu'une revue part ou qu'une branche est finie : règle | script : le crochet du modèle ; la règle ne reste que pour un projet sans ce crochet | aucun droit pour lire la facturation : question à l'ouverture |
| 3. Pour qui | tout chantier, session à part ou non | session maître | ouverture d'un projet privé |
| 4. Un seul endroit | étape 7 et « Session à part » de la skill ; les fichiers de règles y renvoient ou gardent leur puce, réécrite | `ci_principale.sh` ; puce « Côté session maître » | skill ouverture-projet, étape 6 |
| 5. Forme | impératif | impératif | impératif |

Toutes « à l'essai ». Une règle commune demande deux projets (`DISCIPLINE-DES-REGLES.md`) : celles-ci
entrent sur décision de l'auteur, comme celles qu'elles remplacent.

## Spec

Écrite avec l'option recommandée de chaque question ; une autre réponse change le point qu'elle nomme.

Relue par un agent neuf (rôle spec) : 15 points, dont 6 bloquants, 15 repris.

« Vérification de la branche » : la commande que joue la CI d'envoi (au modèle, `./verifier --fusion`) ;
à défaut, la vérification complète que nomme le `CLAUDE.md` du projet.

1. **Skill chantier, étape 7.** Avant chaque tour : committer, jouer la vérification de la branche dans le
   worktree, en arrière-plan, sortie dans un fichier ; verte, la noter dans la fiche (commit, commande,
   résultat), puis lancer la revue. Rien n'est envoyé entre deux tours. Rouge : étape 6 ; un rouge de l'état
   de référence se dit à l'utilisateur, et la revue attend. Au troisième rouge de suite : arrêt, comme
   aujourd'hui. Une CI rouge après l'envoi compte dans la même série ; lire d'abord sa cause : un job qui
   n'a pas démarré, faute de quota, n'est pas un rouge (point 6). Étape 1 bis et première puce de « Session
   à part » : l'état de référence se prend avec la vérification de la branche, sinon un rouge ancien passe
   pour neuf.
2. **Étape 8.** La vérification de la branche, déjà verte au dernier tour sur le même contenu, ne se rejoue
   pas ; sinon elle se joue.
3. **Envoi unique, étapes 9 et 10, « Session à part ».** Fiche close dans les deux cas avant l'envoi, puis, si la principale a avancé depuis le
   départ de la branche, une seule intégration, juste avant l'envoi ; la vérification de la branche se joue
   sur le résultat (un crochet qui la joue à la fusion suffit) ; un envoi ; une CI ; verte, « prêt ».
   Renvoi permis dans trois cas : CI rouge, demande de la session maître, conflit ou rouge à la fusion.
   Code changé après la revue (conflit résolu, CI rouge corrigée) : un tour ciblé avant le renvoi ;
   intégration sans conflit : aucun.
4. **Côté session maître.** Fusionner une branche dont la dernière CI est verte, sans lui demander
   d'intégrer la principale après une fusion voisine. Arbre de la fusion identique à celui du commit vert :
   rien à rejouer. Différent : la vérification de la branche se joue sur le poste, sur le résultat de la
   fusion, avant son commit. Le crochet du projet compare les arbres (au modèle : `git grep -q write-tree --
   .githooks` trouve) : la fusion ordinaire suffit. Sinon, voie manuelle obligatoire : aucun fichier suivi
   modifié, `git merge --no-ff --no-commit`, vérification, commit. La skill vaut partout dès sa fusion : sans
   ce test, un projet au crochet ancien fusionnerait sans aucun contrôle. Dépendances changées par la fusion
   (fichier de verrou) : les réinstaller avant de juger. Fusion lancée en arrière-plan. Place du verrou non
   obtenue (code 75) : relancer plus tard, rien n'est rouge. Conflit ou rouge : `git merge --abort`, la
   session de la branche intègre, corrige, renvoie et redit « prêt ».
5. **Principale.** Envoyée selon la règle du projet ; dépôt privé : une fois par lot de fusions, au plus
   tard à la passation ou avant une version à installer.
6. **CI qui ne peut plus tourner** (quota vide). Projet dont les crochets lisent un mode poste daté (le
   projet A ; le modèle, à partir de 0075) : jusqu'à sa date,
   ni envoi ni CI attendus ; « prêt » porte le commit local et la sortie de la vérification de la branche ;
   la session à part n'intègre pas la principale, la session maître seule réunit, et chaque fusion se juge
   sur le poste. Sinon : le dire à l'utilisateur ; un crochet qui refuse ne se contourne pas. Le secours
   tranché dans registre/0070 n'est donc livré au modèle que par 0075.
7. **« Texte seul ».** Les contrôles du texte jouent sur le poste avant la relecture ; une seule CI, à la
   fin.
8. **`modele/.githooks/ci_principale.sh`, `fusion_principale`.** Après une CI verte de chaque commit
   fusionné : si l'arbre de l'index (`git write-tree`) n'est celui d'aucun d'eux, `./verifier --fusion` sur
   le poste, sous le verrou, bloquant, avec une ligne qui le dit. Arbre illisible : traité comme différent.
   Un seul appel à `./verifier --fusion`, pour « CI non lue » et « arbre différent », précédé d'un refus si un
   fichier suivi diffère de l'index (`git diff --quiet`) : le vérifieur lit le disque, le commit prend
   l'index. Fichiers non suivis ni ignorés : un avertissement. Les en-têtes des crochets, de `verifier` et de
   `verifier.yml` le disent.
9. **`modele/SESSIONS_PARALLELES.md` et `CLAUDE.md` de ce dépôt** : les deux puces de session maître
   réécrites selon les points 3 à 5, mot pour mot les mêmes. `modele/CLAUDE.md`, « Preuve » : `./verifier
   --fusion` avant une revue, une CI par branche. `CLAUDE.md` de ce dépôt, « Preuve » : ce qu'est la
   vérification complète ici, où il n'y a pas de `./verifier` : les commandes, selon les chemins touchés, et
   ce qui reste à la CI (bash 3.2, écrans). `global/CLAUDE.md` ne change pas : « la suite complète est la CI »
   y parle de la fin d'une tâche, pas d'un tour de revue.
10. **Skill ouverture-projet, étape 6, point 2** : dépôt distant privé, demander le quota mensuel de minutes de CI du
    compte et ses autres dépôts privés, qui le partagent ; l'écrire dans la fiche de cadrage.
11. **Guide** : `outillage.md` (niveaux, fusion), `plus-loin.md` (fusion, session à part), `migration.md`.
    Actions `M71-1` (règles) et `M71-2` (crochet) ; `M61-1` retirée, remplacée par `M71-1`, qui reprend ses
    mesures ; la ligne `SESSIONS_PARALLELES.md` du tableau se réécrit ; `M54-1` ne dit plus que le lieu
    d'un tour reste au projet. Gabarit du journal : `M71-1` et `M71-2` comprises à la copie.
12. **Autour** : skill chantier 1.16, ouverture-projet 2.2 ; CHANGELOG ; `ECHECS.md`, E-82, E-91 et E-103 ;
    registre/0043 et registre/0061 : une ligne sous le tableau dit la règle remplacée.
13. **Exception, dépôt public** (ajoutée le 2026-12-26, « Tranché ») : chaque tour se juge sur la CI verte du
    commit envoyé, envoi permis avant chaque tour ; sur le poste, les seuls essais ciblés. Inchangé : une
    intégration de la principale, la CI verte du dernier commit avant « prêt », le jugement d'une fusion à
    l'arbre différent sur le poste. Discipline : E-109, vécu ; pas plus léger, aucun script ne sait qu'une
    revue part ; pour un dépôt public avec CI ; section « Envoi et CI », les autres textes en une phrase ;
    impératif, à l'essai. Mesure : `tester_crochets.sh`, 1 414 s sous Windows, 55 s en CI, au
    même commit `d4b9632` (`gh run view 51979675295`, étape « Crochets du modèle, bash du système »).

Liste d'équivalence :

| Garantie d'avant | Après | Écart à accepter |
|---|---|---|
| CI verte avant chaque tour de revue | vérification de la branche verte sur le poste avant chaque tour | une différence propre à la machine de CI se voit à la fin, une fois |
| Chaque branche contient la principale courante avant d'être fusionnée | la fusion dont l'arbre diffère se vérifie sur le poste avant son commit | la casse se trouve à la fusion, par la session maître, et non avant « prêt » |
| Principale envoyée et jugée par la CI après chaque fusion | par lot en dépôt privé | un rouge propre à la machine de CI se voit au lot suivant |
| Fusion à l'arbre différent acceptée sur la seule CI verte | refusée si la suite est rouge sur le poste | plusieurs minutes de poste par fusion de ce cas |

### Critères

- C1. Étape 7, étape 8, « Texte seul » et « Session à part » : aucune phrase n'envoie ni n'attend une CI
  avant un tour de revue, sauf dépôt public (point 13) ; `grep -n "seulement sur la CI"` ne rend rien dans la skill.
- C2. Aucun texte en vigueur (`global/`, `modele/`, `guide/`, `CLAUDE.md`) ne demande à une branche
  d'intégrer la principale après une fusion voisine : `grep -rnE "mêmes fichiers ou non|contient la branche
  principale courante|Une branche encore en cours intègre"` n'y rend rien.
- C3. Les puces de session maître de `CLAUDE.md` et de `modele/SESSIONS_PARALLELES.md` sont identiques
  (`diff`).
- C4. Banc, critère K3, dépôt jetable. a : CI verte, principale non avancée, aucun test. b : CI verte,
  principale avancée, tous les tests lancés, sous le verrou, fusion acceptée. c : même cas, un test rouge,
  fusion refusée, principale inchangée. d : fusion en conflit conclue par un commit, comme b et c.
  e : CI rouge et principale avancée, refus par la CI, aucun test. f : commit fusionné au même arbre que
  l'index bien que la principale ait avancé (commit vide), aucun test. g : arbre différent et fichier suivi
  modifié sur le disque, refus avant les tests.
- C5. Les critères du banc antérieurs restent verts. Un seul test révisé, « K2 conflit : CI verte, aucun
  test lancé » : sa résolution diffère des deux côtés, donc la suite joue.
- C6. `wc -w modele/CLAUDE.md` : 400 au plus ; `global/CLAUDE.md` inchangé.
- C7. `outils/controler_versions_skills.py` accepte ; `outils/test_migrations.py` passe ; la garde
  `--disque` sort en 0.
- C8. Rien de 0072, 0073, 0058, 0074 ; « Cassures et verdict » inchangée, sauf le lieu où un tour se juge.

Cas de la règle réutilisée (`fusion_principale`) : CI verte (a, b, c) ; rouge, en cours, absente (e, et K2) ;
non lue ou commit introuvable : `./verifier --fusion` joue déjà, inchangé (K2, gh absent) ; plage en échec :
refus d'abord, inchangé (K2, secret) ; plusieurs commits fusionnés : un arbre égal à l'un d'eux suffit, il a
été jugé. Contrôle de masse : sans objet, ni calcul, ni analyse de texte, ni dates.

## Mesure

Au projet A, sur les cinq premiers chantiers menés avec CI d'envoi (à partir du 2027-01-02), et sur le mois
de janvier. Référence : décembre, du 1er au 17.

| Mesure | Référence | Attendu |
|---|---|---|
| Minutes de CI du mois, par jour | 114 (1 937 minutes sur 17 jours) | environ 34 sans raccourci de la CI, si la principale part par lot |
| Envois et CI par branche | 233 pour 75, 3,1 | 1, plus les renvois, chacun avec sa cause |
| CI finale rouge après une revue PASSE | non relevé | à relever : ce que le poste ne voit pas |
| Fusions à l'arbre différent : nombre, durée, refus | non relevé | à relever : le coût déplacé sur le poste |
| Attente du verrou du poste, minutes par chantier | une dizaine pour une fusion | à relever |

## Tranché

- 2026-12-25, l'auteur (registre/0070, « Tranché ») : une CI par branche, pour tous les projets ; revue jugée
  sur le poste ; une intégration juste avant l'envoi ; une fusion à l'arbre différent se revérifie sur le
  poste ; le poste seul en secours.
- 2026-12-26, l'auteur, au questionnaire du chantier, « Question par question », chaque fois l'option
  recommandée : intégration de la principale, « Session à part, une fois », la session maître seule en mode
  poste ; principale envoyée « Par lot si dépôt privé » ; découpage, « Règles et crochet » ; quota, « Noté
  ici, secours en 0075 » ; CI raccourcie et délai du navigateur, « 0076, après janvier » ; CI seulement avant
  une installation, « Fin janvier, chiffres en main », non tranchée ici ; spec « Telle qu'écrite ».
- 2026-12-26, l'auteur, après la durée des bancs de ce chantier, dans la discussion maître : « ok pour
  l'exception sur les dépôts publics » ; confirmé ici : « Oui, je confirme ». Revient en partie, pour les seuls
  dépôts publics, sur la réponse du 2026-12-25.
- 2026-12-26, l'auteur, au questionnaire de la session maître : dans un dépôt public, une fusion quand la
  principale a avancé se vérifie « En CI » : la branche intègre la principale et repasse en CI. À écrire dans
  les règles par registre/0077 ; d'ici là, la session maître le demande à la branche (« Renvoi »).

## Construction

- Tests d'abord : K3 a à h, agent neuf ; 20 échecs, tous dus au comportement absent, plus le test révisé de
  K2 (« K2 conflit : CI verte », résolution différente des deux côtés). Rejoué après le code : 0.
- Code : `arbre_deja_juge`, `disque_a_jour` et la fin de `fusion_principale`, dans
  `modele/.githooks/ci_principale.sh`. Écrit par la session : un fichier, une trentaine de lignes.
- Choix hors plan : les fichiers non suivis avertissent en cinq lignes au plus (K3 m).

Cassures, agent neuf, sur des copies jetables. F1 bornes, F2 absent ou illisible, F3 cas combinés, F4 hors
liste, F5 geste réel ; lignes de `ci_principale.sh` à `31c3161`.

| Famille, fonction, cassure | Test qui rougit |
|---|---|
| F1 `arbre_deja_juge`, l. 110 : `"$@"` → `"$1"` | aucun, puis K3 j |
| F2 `arbre_deja_juge`, l. 109 : `return 1` → `return 0` | aucun, puis K3 k |
| F3 `arbre_deja_juge`, après l. 108 : plusieurs commits, `return 0` | aucun, puis K3 i |
| F1 `disque_a_jour`, l. 128 : `return 1` → `return 0` | K3 g, h |
| F2 `disque_a_jour`, l. 120 : échec de `git diff` avalé | aucun, puis K3 k |
| F3 `fusion_principale`, l. 165 : disque jugé même à arbre identique | aucun, puis K3 n |
| F4 `disque_a_jour`, l. 124 : un fichier non suivi refuse | aucun, puis K3 m |
| F1 `fusion_principale`, l. 165 : refus du disque avalé | K3 g, h |
| F2 `fusion_principale`, l. 147 : commit introuvable accepté | aucun, puis K3 l |
| F3 `fusion_principale`, l. 158 : CI non lue, arbre identique, accepté | K2, gh absent |

F4 sans objet pour `arbre_deja_juge` et la fin de `fusion_principale` : aucune liste de cas. F5, déroulé
dans un projet jetable, conforme : refus, `git merge --abort`, fusion refaite ; refus puis `git commit` sans
abandon, rejugé ; `--no-commit` puis `git commit --no-edit`, principale avancée ou non ; fichier suivi
supprimé, refusé ; `core.autocrlf=true`, pas de faux refus.

Relevé par la passe, d'avant ce chantier : une fusion de plusieurs branches conclue par `git commit` ne lit
la CI que de la première (`fusion_principale MERGE_HEAD`, déjà à `acc8ab5`) ; voir « Reste ».

## Vérification avant la revue

Sur un clone jetable, code de `cfd9f59` (`modele/` et `outils/` inchangés depuis `9e4862a`).

| Commande | Résultat |
|---|---|
| `bash outils/tester_crochets.sh bash`, seul | code 0, 0 échec, 168 OK, 27 min 38 s |
| `bash outils/tester_crochets_plage.sh bash`, `bash outils/tester_verifier_modules.sh bash` (sur `31c3161`) | code 0, 0 échec |
| `python -m unittest` des `outils/test_*.py` (sur `31c3161`) | OK, 3 sautés |
| `bash outils/tester_verifier.sh bash`, seul (sur `31c3161`) | code 1, 1 échec, V5, expliqué ci-dessous |
| `python .githooks/garde_publication.py --disque` | code 0 |

Premier passage, cinq commandes lancées à la fois avec les cassures : à ne pas lire comme une preuve.
- `tester_crochets.sh`, code 75 : place du verrou non obtenue en 30 minutes, tenue par un autre banc de cette
  même session. Rien n'a été jugé. `tester_crochets_plage.sh` a attendu le même verrou environ 18 minutes (36
  lignes d'attente, une toutes les 30 s). Temps perdu par ce choix : une trentaine de minutes.
- `tester_verifier.sh`, E1 : le banc attend « Termes interdits » en tête des étapes lentes, « Fin » l'a
  dépassée (4,7 s contre 3,2). Disparu au passage suivant, le poste libre.
- `tester_verifier.sh`, V5 : resté rouge, le banc seul. Cause : le témoin qui tient la place ne vit que 60 s ;
  les vérifications d'avant durent plus sur un poste lent, la place est rendue, plus personne n'attend.
  Prouvé dans les deux sens (`--critere V5`) : témoin de 600 s, cette branche passe ; témoin de 30 s,
  `acc8ab5` échoue de la même façon. À 60 s, `acc8ab5` passe avec 52 s écoulées, cette branche échoue avec 62.
  Le défaut est au banc, d'avant ce chantier, qui n'y change qu'un commentaire de `modele/verifier`.

## Revue

- Tour 1, complet, agent neuf, sur `251cc17` : NE PASSE PAS. Un défaut de code, deux de la skill, un écart à
  la spec, un test manquant, trois remarques mineures ; quatre cassures hors du tableau, dont une non vue.

| Problème | Garde en défaut, autres chemins cherchés | Correction |
|---|---|---|
| Le contenu change pendant la vérification, le commit prend un contenu non jugé | le jugement sur le poste ; deux chemins, l'index et le disque ; même trou dans la voie manuelle de la skill | `juger_sur_le_poste` relit l'index et le disque après ; un test par chemin ; la skill le dit |
| La session seule faisait sa passation avant la fusion | ordre des étapes 9 et 10 | étape 10 : après la fusion et l'envoi de la principale |
| Place du verrou non obtenue : « relancer » échoue, la fusion restant ouverte, et `git merge` rend 1 | puce du verrou | abandonner la fusion, puis la refaire |
| Vérification complète de ce dépôt incomplète | `CLAUDE.md`, « Preuve » | installateur, lecture des projets et tests de l'architecte ajoutés, selon les chemins |
| Fichier suivi supprimé du disque, sans test | `disque_a_jour` | K3 g, fichier supprimé |
| Un avertissement de git pris pour un écart | `disque_a_jour` | la sortie d'erreur n'est plus lue, le code de sortie juge |
| Vérification avant un renvoi non dite | puce « Renvoi » | « Envoi unique » se rejoue depuis son point 1 |
| Section « Reste » citée et absente | fiche | écrite à la clôture |

- CI verifier-depot 51979675295, sur `d4b9632`, verte : les quatre bancs joués, bash 3.2 compris, V5 vert ;
  écrans sautés, non touchés.
- Tour 2, ciblé, agent neuf, sur `251cc17..f66cea3` : NE PASSE PAS. Un défaut, né de la correction du tour 1 ;
  deux points de texte nés de l'exception ; deux remarques. Trois cassures, toutes vues.
  - Le refus conseillait `git merge --abort`, qui efface un fichier ajouté à l'index par une autre session.
    Autres chemins : les trois abandons de la skill, les puces de session maître. Geste vérifié dans un dépôt
    jetable : `git restore --staged` avant l'abandon garde le fichier neuf et le fichier modifié.
  - Exception absente de quatre textes, et envoi avant chaque tour sans rappel de la règle d'envoi : écrits.
  - Remarques gardées au « Reste » : fichier suivi marqué `assume-unchanged` ; `MERGE_HEAD` réécrit à la main.
- Tour 3, ciblé, agent neuf, sur `f66cea3..d8c3845` : NE PASSE PAS, le troisième. Un défaut, de la famille de
  celui du tour 2 et né de sa correction : le second message de refus, celui du disque, conseille encore
  l'abandon sans dire de garder d'abord les fichiers étrangers. Un point mineur dans deux textes. Arrêt, et
  question à l'auteur : « Corriger, un tour de plus ».
  - Correction à la garde : le conseil sort des deux messages et se dit à un seul endroit, après tout refus de
    `fusion_principale`, tests rouges et CI rouge compris. Tests : chaque refus de K3 g, h et des changements
    pendant la vérification le cite, et un cas de plus, index et disque changés ensemble (`k3-deux`).
- CI verifier-depot 51982722082, sur `d8c3845` : verte.
- Tour 4, ciblé, agent neuf, sur `7cda1c6..016e084`, CI 51983174982 verte : PASSE. Trois remarques mineures,
  deux reprises sans nouveau tour (l'issue quand un fichier suivi reste modifié ; le conseil exigé aussi après
  une CI rouge, K3 e), la troisième sans effet (le code 75 du verrou ressort en 1 du crochet).

| Tour | Verdict | Portée | Défauts | Tests manquants | Même famille ou né d'une correction |
|---|---|---|---|---|---|
| 1 | NE PASSE PAS | complet | 4 (un de code, deux de la skill, un écart) | 1 | sans objet |
| 2 | NE PASSE PAS | ciblé | 1 | 0 | 1, plus deux points de texte nés de l'exception |
| 3 | NE PASSE PAS | ciblé | 1 | 1 | 1 |
| 4 | PASSE | ciblé | 0 | 0 | 0 |

## Clôture

`python -I modele/outils/cout_chantier.py --branche chantier/0071`, relevé avant le commit de clôture :

```
sessions de la branche chantier/0071 : 1
fichiers lus : 1 session, 7 sous-agents, 0 ligne illisible
période : du 2026-12-26T13:06:05Z au 2026-12-26T17:36:49Z
total : 1972 (1971741 tokens : entrée, création de cache, sortie)
cache : 37242 (37242322 tokens lus en cache, hors total)
contexte le plus long : 447 (447471 tokens), session
rôles :
  session : 482 (482452)
  spec : 182 (182102)
  tests : 464 (463755)
  revue : 843 (843432)
reprise : 28 % après la coupure du 2026-12-26T16:14:21Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0071, tour 1
modèles :
  claude-opus-5-6 : 1508 (1507986), cache 32148 (32147702)
  claude-sonnet-5-6 : 464 (463755), cache 5095 (5094620)
prix : sans prix pour ces deux modèles (table du 2026-12-11)
```

Réel sur estimé : ×2,88 ; écart médian recalculé, celui-ci compris : ×1,30. Cause de l'écart : défaut évitable par le processus. Revue 843 pour 110 estimés,
quatre tours : les tours 2 et 3 portent sur un même conseil, corrigé au premier endroit vu et non à tous.
Tests et cassures 464 pour 100. S'y ajoute l'exception publique, décidée en cours de route.

Temps : les bancs ont occupé le poste presque sans arrêt de 14 h 57 à 18 h 03, dont une trentaine de minutes
à attendre un verrou tenu par cette même session. `tester_crochets.sh`, même commit : 1 414 s sous Windows,
55 s en CI ; la CI entière, quatre bancs et bash 3.2 compris : 3 min 24 s. D'où l'exception (E-109).

Envois et CI de la branche : trois avant la clôture (51979675295, 51982722082, 51983174982, vertes), un à la
clôture, dont « prêt » porte le numéro. Intégration de la principale : aucune, elle n'a pas avancé depuis
`acc8ab5`. Remontées : 0. Hors spec : le code écrit par la session et non par un agent ; l'exception (point
13), confirmée par l'auteur ; le conseil d'abandon, né de la revue. Critères : C1 à C3, C6 à C8 par leurs
commandes ; C4 et C5 par la CI.

## Reste

- **Mesure** au projet A à partir du 2027-01-02 (« Mesure », actions `M71-1` et `M71-2`) ; la règle n'a pas
  encore tourné dans un dépôt privé.
- **0075**, à écrire : mode poste daté, refus de quota reconnu, compteur de minutes. D'ici là, un quota vide
  bloque encore un projet au crochet du modèle. **0076**, à écrire après janvier : documents seuls, arbre
  identique, envoi dépassé, délai à part pour le navigateur. Numéros à confirmer par la session maître.
- Idée de l'auteur, une CI seulement avant une installation : à trancher fin janvier, avec les CI finales
  rouges après une revue PASSE.
- Fiche `defaut` de méthode due par la cause de l'écart, numéro à réserver : une correction de texte ou de
  message se cherche à tous ses endroits avant le tour suivant ; la revue s'estime à plus d'un tour
  (registre/0058).
- `outils/tester_verifier.sh`, V5 : le témoin ne vit que 60 s, un poste lent fait rougir le banc. Le faire
  vivre jusqu'à l'arrêt demandé. Fait le 2026-12-26, hors chantier : filet porté à 600 s.
- D'avant ce chantier : une fusion de plusieurs branches conclue par `git commit` ne lit la CI et la plage que
  de la première ; la suite joue, l'arbre différant. Un fichier suivi marqué `assume-unchanged` échappe à
  `disque_a_jour`. `git merge --squash` puis `git commit` ne joue que `--rapide`.
- Dans un dépôt public, une fusion quand la principale a avancé se vérifie encore sur le poste, donc
  lentement sous Windows : tranché le 2026-12-26 (« Tranché »), à écrire par registre/0077.
- `outils/tester_crochets.sh` à 495 lignes pour 500 : le scinder au prochain ajout.
- Inventaire de registre/0032 : section « Envoi et CI » de la skill, à noter à la prochaine révision.
