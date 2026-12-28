# 0061 — Sessions parallèles : ce qui coûte (casse entre branches, envoi, plafond, relance)

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-18` | 570 | 418 | `claude-opus-5-5` |

Méthode : texte seul

Règle remplacée le 2026-12-26 par registre/0071 : une fusion ne fait plus réintégrer la principale par les
autres branches ; son résultat se vérifie sur le poste. Envoi, plafond et relance restent ; `M61-1` est retirée.

Réservée le 2026-12-11 dans registre/0059 (« Chantiers »), complétée le 2026-12-18 (E-100, E-101) ;
écrite le 2026-12-18, réduite à ce qui coûte, non lancée. Liens : E-91, E-94, E-100, E-101,
registre/0055, registre/0059, registre/0054.

## Pourquoi la réduire

registre/0059 réservait sous ce numéro tous les points marqués « chantier 0061 » : sept mécanismes,
de la casse entre branches au budget de mots du guide de migration. L'auteur la veut maintenant pour
ce qu'elle coûte (« 0061 me coute beaucoup en ce moment », 2026-12-18) : chaque point gardé ici a
coûté une intervention de l'auteur, une branche de réparation ou des heures d'arrêt. Les autres
attendent une fiche à part (voir « Sorti »).

## Constat

| Point | Ce qui s'est passé | Source |
|---|---|---|
| Casse entre branches | Deux branches vertes chacune cassent 33 cas une fois réunies, sans fichier commun ; arrêtées par le `pre-push` de main, réparées par une branche à part | registre/0059, constat majeur ; E-91 |
| Casse entre branches | `git merge-tree` lancé contre une main locale en retard : un conflit non prévu | registre/0059 |
| Envoi | Deux sessions à part ont refusé d'envoyer leur branche sur l'accord relayé par la session maître, alors que la règle d'envoi du projet le permettait : l'auteur a répondu dans chaque fenêtre | E-94 |
| Envoi | La session maître a fusionné sa propre branche sans l'avoir envoyée : fusion refusée, main laissée en fusion inachevée, un `git merge --abort` | registre/0059 |
| Plafond | Le 2026-12-17, six sessions du projet A ouvertes, dont trois au travail, en même temps que 0068 : 25 minutes d'attente du verrou, puis la limite d'usage ; 367 minutes de CI au projet A dans la journée | E-100 |
| Relance | 0068, arrêtée par la limite d'usage, n'a été relancée par personne : 13 heures d'arrêt, dont environ 10 après la réouverture annoncée | E-101 |

Cause commune : chaque session, maître ou à part, ne voit que son chantier et son projet. Aucune règle
ne dit qui rejoue les tests après une fusion voisine, qui peut envoyer, combien de sessions tournent sur
le poste, ni qui reprend une session arrêtée.

## À faire

Skill chantier (sections « Session à part » et étape 9), `modele/SESSIONS_PARALLELES.md`,
`global/CLAUDE.md` (« Git », « Avant d'agir »), guide de migration, CHANGELOG. Chaque règle nouvelle
entre « à l'essai » selon `DISCIPLINE-DES-REGLES.md`.

1. **Casse entre branches.** Après chaque fusion dans la branche principale, toute branche ouverte
   l'intègre et rejoue sa vérification avant son « prêt », mêmes fichiers ou non (aujourd'hui : mêmes
   fichiers seulement). Un « prêt » déjà donné se redit. L'essai de fusion se fait contre
   `origin/<principale>` à jour. Un test qui compare à une sortie de référence nomme les fichiers qu'il
   lit.
2. **Envoi.** Sous la règle d'envoi du projet, l'envoi de la seule branche d'une session à part vaut
   demande durable : la règle globale « rien n'est envoyé sans ma demande » (G-17) le dit, pour qu'aucun
   relais de l'auteur ne soit plus nécessaire. La session maître envoie sa propre branche et attend sa
   CI avant de la fusionner.
3. **Plafond de sessions sur le poste.** Avant de lancer une session à part, la session maître compte
   les sessions au travail sur le poste, tous projets confondus ; au plafond, elle attend une fin au lieu
   d'en lancer une autre, et le dit. Valeur du plafond et lieu de la règle : au questionnaire.
4. **Relance après la limite d'usage.** Quand une session à part s'arrête sur la limite, la session
   maître note l'heure de réouverture annoncée et la relance à cette heure, par un réveil programmé,
   sans attendre l'auteur. Session maître arrêtée elle aussi : la passation porte l'heure et la commande
   de relance.

Quatre mécanismes, plus de deux : le découpage en fiches se propose au questionnaire du chantier (skill
chantier, étape 1, « Découper »). Recommandé : garder 0061 entière, l'auteur voulant mesurer le lot.

## Lancement

Lancée le 2026-12-18 par la session maître, en session à part, skill chantier 1.13, branche
`chantier/0061` (worktree du harnais, branche renommée). Texte seul (« Texte seul (à l'essai) ») :
une skill sans script, `modele/SESSIONS_PARALLELES.md`, `global/CLAUDE.md`, guide de migration,
`ECHECS.md` et CHANGELOG ; menée en session à part sur consigne de la session maître, qui prime sur
la voie du texte seul.

Estimation brute, sans l'écart médian : 570, point par point : casse entre branches 120, envoi 70,
plafond 90, relance 90, guide de migration, CHANGELOG et `ECHECS.md` 50, essai des outils de
l'application 30, relecture de la spec 60, revue 60 (comparable : registre/0065, 346 pour un seul
mécanisme, essai compris, E-102). Écart médian pour mémoire, `python -I modele/outils/cout_chantier.py
--ecart registre` (2026-12-18) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0049, clos 2026-12-09 : cout_estime 555, cout_reel 1613, ×2,91
  0056, clos 2026-12-10 : cout_estime 60, cout_reel 306, ×5,10
  0060, clos 2026-12-17 : cout_estime 978, cout_reel 1169, ×1,20
  0062, clos 2026-12-17 : cout_estime 1685, cout_reel 1328, ×0,79
  0068, clos 2026-12-18 : cout_estime 702, cout_reel 2271, ×3,24
médiane : ×2,91
```

Étapes 5 et 6 sautées (texte seul) ; à leur place, la garde, le contrôle des versions des skills et
le compte des mots. Idées du backlog : ce dépôt n'en tient pas ; aucune ligne « remplacer » ne touche
les fichiers du chantier. Architecte : non requis (aucun code).

État de référence : `python .githooks/garde_publication.py --disque` sort en 0 sans message ;
`python outils/controler_versions_skills.py` : « aucune skill modifiée, accepté » ; `wc -w` :
`global/CLAUDE.md` 400, `modele/CLAUDE.md` 370, `CLAUDE.md` 901, `modele/SESSIONS_PARALLELES.md` 136.

## Essai des outils de l'application

Le plafond et la relance supposent que la session maître lise l'état des sessions et l'heure de
réouverture. Relevé le 2026-12-18 vers 10 h 47 (UTC), depuis cette session :
- la liste des sessions de l'application rend les sessions de tous les projets du poste, chacune
  avec son état (`working`, `unread`, `idle`, `needs_input`, `failed`) : 3 autres sessions, dont 1
  au travail, un chantier du projet A ; avec celle-ci, 2 au travail sur le poste ;
- l'outil d'usage de l'application rend la limite de 5 heures, son taux (35 %) et son heure de
  réouverture (11 h 30 UTC) ;
- un réveil programmé de l'application existe, propre à la session qui le crée, et ne part que si
  elle est inactive.

Essai court du réveil : un réveil unique posé à 11 h 52 (heure locale) pour 11 h 56 est parti à
12 h 06 min 02 s (`Get-Date`), soit dès que la session est redevenue inactive, après deux
questionnaires et l'écriture : un réveil ne coupe pas un tour, il attend sa fin. Non essayé : un
réveil qui part pendant la limite, et la suite d'un réveil récurrent après un tour échoué.

Une session arrêtée par la limite ne peut rien faire avant la réouverture, et la session maître, sur
le même compte, est arrêtée elle aussi : un réveil posé seulement à l'arrêt risque de ne jamais être
posé.

## Discipline (entrer)

Quatre règles, chacune « à l'essai ».

| | Casse entre branches | Envoi | Plafond | Relance |
|---|---|---|---|---|
| 1. Échec | E-91 (vécu, projet A, une branche de réparation), registre/0059 (merge-tree contre une main en retard) | E-94 (vécu, projet A, deux fois) | E-100 (vécu, ce dépôt et projet A) | E-101 (vécu, ce dépôt, 13 heures) |
| 2. Plus léger | La CI d'une branche ne voit pas les fusions voisines ; un crochet ne sait pas quelles branches sont ouvertes : règle | Une permission ne distingue pas une demande durable : règle | Aucun réglage ne plafonne les sessions de l'application : règle, appliquée par la session maître avec la liste des sessions | Pas de relance automatique dans l'application : règle, appliquée par un réveil programmé |
| 3. Pour qui | sessions parallèles | sessions parallèles, poste | sessions parallèles, tous projets | sessions parallèles, sans surveillance |
| 4. Un seul endroit | CH-40 et la puce « Côté session maître » de la skill chantier, `modele/SESSIONS_PARALLELES.md` (même règle, déjà en deux lieux), complétées | G-17 complétée | une puce nouvelle, à côté de CH-41 | une puce nouvelle, à côté de CH-41 |
| 5. Forme | impératif | impératif | impératif | impératif |

Budget : `global/CLAUDE.md` est à 400 mots ; G-17 complétée y ajoute 6 mots, repris par trois
reformulations sans changement de sens (spec, point 5), mesurées sur une copie jetable : 400
(`wc -w`).

## Spec

Écrite par la session à partir de la fiche et de la consigne, avec l'option recommandée de chaque
question du questionnaire ; une autre réponse change le point qu'elle nomme. Spec relue par un
sous-agent neuf : 12 points, 12 repris (compte de mots faux, étape 9 oubliée, principale distante en
retard, ancien « prêt » encore fusionnable, relance sans repli quand la session maître est arrêtée,
session « arrêtée par la limite » non définie, compte du plafond sous-estimé, règles hors de la
lecture de la session maître, réveil non essayé, G-17 élargie sans le dire, points sans critère,
fichiers ajoutés sans le dire).

Fichiers ajoutés à la liste « À faire » de la fiche : le `CLAUDE.md` de ce dépôt, qui porte les
mêmes règles de session maître que `modele/SESSIONS_PARALLELES.md`, et `ECHECS.md`, dont la
réponse retenue pointe vers cette fiche.

1. **Skill chantier, section « Session à part », puce « À la fin »** : « intégrer la branche
   principale (`git merge --no-ff <principale>`) » devient « intégrer la branche principale à jour
   (`git fetch`, puis `git merge --no-ff origin/<principale>` ; si `<principale>` locale porte des
   commits absents d'`origin/<principale>`, intégrer `<principale>` et le dire à la session maître),
   puis rejouer la vérification de son niveau et les tests du chantier ». S'ajoute : « Tout essai de
   fusion (`git merge-tree`) se fait contre cette même principale à jour. »
2. **Même section, puce « Côté session maître »**, trois changements :
   - « dire aux sessions ouvertes dont la branche touche les mêmes fichiers d'intégrer la branche
     principale avant leur « prêt », ou de le redire s'il est déjà donné » devient « envoyer la
     branche principale selon la règle d'envoi du projet, puis dire à chaque session à part ouverte,
     mêmes fichiers ou non, de l'intégrer et de rejouer sa vérification avant son « prêt », ou de le
     redire s'il est déjà donné » ;
   - « fusionner une branche seulement si sa dernière CI est verte » devient « fusionner une branche
     seulement si sa dernière CI est verte et qu'elle contient la branche principale courante
     (`git merge-base --is-ancestor <principale> <branche>`) ; sinon, lui demander de l'intégrer » ;
   - s'ajoute : « Sa propre branche suit la même voie : envoyée, CI verte, puis fusionnée. »
3. **Même section, deux puces nouvelles, côté session maître, « (à l'essai) »** :
   - **Plafond** : avant de lancer une session à part, compter par la liste des sessions de
     l'application les sessions au travail sur le poste, tous projets confondus, celle-ci comprise :
     état au travail ou en attente d'une réponse de l'utilisateur, plus chaque session à part de
     cette session maître qui n'a pas dit « prêt ». Une session dont l'état ne se lit pas compte.
     À 3 ou plus, n'en lancer aucune : attendre qu'une finisse, et le dire à l'utilisateur. Sans
     liste des sessions : le dire, et demander à l'utilisateur avant de lancer.
   - **Relance** : une session arrêtée par la limite est une session à part dont le dernier tour
     s'est terminé sur l'erreur de limite d'usage, lue dans la session ; une session que
     l'utilisateur a arrêtée ou mise en pause n'en est pas une. Dès le lancement de la première
     session à part, et tant qu'une est ouverte, garder un réveil programmé récurrent, environ toutes
     les heures, qui s'efface quand plus aucune n'est ouverte. À chaque réveil, et à toute reprise
     après la limite, relancer d'abord par un message chaque session arrêtée par la limite, la plus
     ancienne d'abord, dans la limite du plafond. Sans réveil programmé : au lancement de la première
     session à part, le dire à l'utilisateur, avec la conduite : relancer les sessions arrêtées à
     l'heure de réouverture que donne l'outil d'usage de l'application.
4. **Skill chantier, étape 9, puce « Sinon »** : avant la fusion, s'ajoute l'envoi de la branche
   selon la règle d'envoi du projet et l'attente de la CI qui compte, verte, comme à l'étape 7 ;
   projet sans CI : la vérification complète, comme aujourd'hui.
5. **`global/CLAUDE.md`**, section Git, G-17 : « Rien n'est envoyé au dépôt distant sans ma
   demande. » devient « Rien n'est envoyé au dépôt distant sans ma demande ou la règle d'envoi du
   projet. » (à l'essai, à noter dans l'inventaire de registre/0032 au prochain passage). La
   fiche ne visait que la branche d'une session à part : l'élargissement à tout envoi que permet la
   règle du projet se tranche au questionnaire. Pour rester à 400 mots : « L'agent ne devine rien
   de cette section. Une valeur absente se demande, puis se propose ici. » devient « Ne devine
   rien : une valeur absente se demande, puis se propose ici. » ; « Avant de me poser une question,
   cherche » devient « Avant de me questionner, cherche » ; « La suite complète est la CI, quand le
   projet en a une. » devient « La suite complète est la CI, s'il y en a une. ».
6. **`modele/SESSIONS_PARALLELES.md`** : l'exception de la première puce devient « Après chaque
   fusion, envoie la branche principale selon la règle d'envoi du projet ; toute autre branche
   ouverte, mêmes fichiers ou non, l'intègre et rejoue sa vérification avant de dire « prêt », ou le
   redit. Deux branches sur les mêmes fichiers : fusionne d'abord celle dont l'autre dépend. » La
   deuxième puce : « chaque branche, celle de la session maître comprise, va dans la branche
   principale par la voie normale (envoyée, CI verte, git merge --no-ff) ». Une puce s'ajoute :
   « Avant de lancer une session à part, et tant qu'une est ouverte : skill chantier, « Côté
   session maître ». » Tampon de version inchangé (il change à la publication).
7. **`CLAUDE.md` de ce dépôt**, section Git : ses deux puces de session maître deviennent mot pour
   mot celles du point 6, et la puce de renvoi s'y ajoute.
8. **Test qui compare à une sortie de référence** : sorti. Il servait à rendre applicable la règle
   « mêmes fichiers » ; la casse ne dépendant plus des fichiers communs, il ne servirait qu'au
   diagnostic. Le garder (étape 5 de la skill) se tranche au questionnaire.
9. **Version** : skill chantier 1.13 → 1.14.
10. **`guide/migration.md`**, section à paraître : une ligne `SESSIONS_PARALLELES.md` au tableau,
    une action `M61-1` ; la ligne G-17 et les trois reformulations à reporter à la main dans
    `~/.claude/CLAUDE.md` sont dites au CHANGELOG, comme pour 0056. **`CHANGELOG.md`**, « À
    paraître » : une entrée. **`ECHECS.md`** : la réponse retenue de E-91, E-94, E-100 et E-101
    pointe vers registre/0061, à l'essai.

Retiré de la fiche : « Session maître arrêtée elle aussi : la passation porte l'heure et la commande
de relance. » Une session arrêtée par la limite ne peut rien écrire ; le réveil posé dès le
lancement et la relance à toute reprise (point 3) tiennent ce cas.

Hors du changement : la section « Sorti », 0054 et 0066 ; le reste de la skill chantier, mot pour
mot.

### Critères

Chacun se vérifie par la commande citée, dans le worktree.

- C1. `git diff -U0 main -- global/skills/chantier/SKILL.md` ne touche que l'en-tête de version,
  l'étape 9 et la section « Session à part ».
- C2. Casse : `grep -n "mêmes fichiers ou non"` trouve la règle dans la skill,
  `modele/SESSIONS_PARALLELES.md` et `CLAUDE.md` ; `grep -n "touche les mêmes fichiers"` n'y trouve
  plus l'ancienne condition ; `grep -n "origin/<principale>"` trouve l'intégration et l'essai de
  fusion dans la skill ; `grep -n "is-ancestor"` trouve la condition de fusion de la session maître.
- C3. Envoi de la session maître : `grep -n "envoyée, CI verte"` trouve la voie de sa propre branche
  dans la skill et dans `modele/SESSIONS_PARALLELES.md` ; l'étape 9, puce « Sinon », nomme l'envoi et
  la CI avant `git merge --no-ff`.
- C4. G-17 : `grep -n "règle d'envoi du projet" global/CLAUDE.md` rend une ligne ; `wc -w
  global/CLAUDE.md` rend 400 au plus.
- C5. Plafond : la puce donne le nombre 3, le compte (tous projets, celle-ci comprise, états
  comptés, sessions à part sans « prêt »), la conduite au plafond et sans liste des sessions.
- C6. Relance : la puce définit la session arrêtée par la limite et exclut celle que l'utilisateur
  a arrêtée ; le réveil est posé dès le lancement de la première session à part ; la relance se fait
  la plus ancienne d'abord, dans le plafond ; la conduite sans réveil est dite au lancement.
- C7. Renvoi : `grep -n "Côté session maître"` le trouve dans `modele/SESSIONS_PARALLELES.md` et
  `CLAUDE.md` ; les deux puces de session maître de `CLAUDE.md` et de `SESSIONS_PARALLELES.md` sont
  identiques (`diff` des puces extraites par `grep`).
- C8. Aucune commande ni aucun chemin propre à un système, aucun nom d'outil de l'application, dans
  la skill : `git diff main -- global/skills/chantier/SKILL.md` relu.
- C9. Migration et historique : `grep -n "M61-1" guide/migration.md` rend la ligne de l'action ;
  `grep -n "registre/0061" CHANGELOG.md ECHECS.md` rend l'entrée et les quatre échecs.
- C10. `python outils/controler_versions_skills.py` accepte (1.13 → 1.14) ; `python
  .githooks/garde_publication.py --disque` sort en 0.

## Revue

Tour 1, après la CI de la branche verte (verifier-depot 50282310131, sur 56e5a04) : PASSE, critères
C1 à C10 rejoués, aucun point bloquant. Sept remarques ; six reprises après coup, sans nouvelle revue :
- « ne pas attendre une CI en cours » ne vise plus que la CI d'une session à part, et la branche de
  la session maître attend la sienne (étape 9) ;
- étape 9 : « envoi refusé » devient « envoi non permis par la règle du projet » (un refus du
  `pre-push` se corrige, il ne se remplace pas) ;
- plafond : une même session ne compte pas deux fois ; relance : « dans la limite du plafond » sort,
  les sessions arrêtées y étant déjà comptées ;
- réveil : « l'effacer », à l'infinitif ; CHANGELOG : « à 3 ou plus » ; `ECHECS.md`, E-94 : « G-17 ».
La septième va au « Reste ».

## Mesure

Le lot 0061 puis 0054 (avec 0066) se mesure en entier sur la vague qui suit leurs deux fusions, pas
règle par règle (« À décider » de la passation du 2026-12-18). Pour 0061, relever :
- interventions de l'auteur pour un envoi relayé (2 dans la vague de registre/0059, 0 attendu) ;
- casses révélées par une fusion voisine, et branches de réparation (1 dans registre/0059) ;
- heures d'arrêt d'une session après la réouverture de la limite (environ 10 pour 0068, moins d'une
  attendue) ;
- sessions au travail en même temps sur le poste, au plus, contre le plafond ; minutes d'attente du
  verrou (25 pour 0068).
- réveils de relance partis, sessions relancées par eux, et leur coût (tokens de la session maître
  par réveil, nuit comprise).

Tours, tableau ajouté le 2026-12-28 d'après ce texte (registre/0079) :

| Tour | Verdict |
|---|---|
| 1 | PASSE |

## Clôture

`python -I modele/outils/cout_chantier.py --branche chantier/0061`, relevé avant le commit de
clôture :

```
sessions de la branche chantier/0061 : 1
  a15994cb-a6a0-4a66-b70d-1be001c31f2c : 2026-12-18T10:44:59Z → 2026-12-18T11:11:15Z, branches claude/chantier-0061-bf7ff7, chantier/0061 ; coût 418 (417709)
fichiers lus : 1 session, 2 sous-agents, 0 ligne illisible
période : du 2026-12-18T10:45:01Z au 2026-12-18T11:11:15Z
total : 418 (417709 tokens : entrée, création de cache, sortie)
cache : 10934 (10934126 tokens lus en cache, hors total)
contexte le plus long : 219 (219492 tokens), session
rôles :
  session : 231 (231408)
  spec : 117 (116659)
  revue : 70 (69642)
reprise : 0 %, aucune revue NE PASSE PAS
modèles :
  claude-opus-5-5 : 418 (417709), cache 10934 (10934126)
rôles par modèle :
  session, claude-opus-5-5 : 231 (231408)
  spec, claude-opus-5-5 : 117 (116659)
  revue, claude-opus-5-5 : 70 (69642)
prix (table du 2026-12-11) :
  claude-opus-5-5 : 6,04 $
  total : 6,04 $
prix par rôle :
  session : 4,54 $
  spec : 0,89 $
  revue : 0,61 $
```

Sous l'estimation (×0,73) : pas de ligne de cause. Écart médian recalculé, `python -I modele/outils/cout_chantier.py
--ecart registre`, 0061 comprise : ×1,20 (×2,91 avant ; 0049 sort des cinq derniers). Tests : aucun (texte seul) ; contrôles : garde
`--disque` code 0, `outils/controler_versions_skills.py` accepté (1.13 → 1.14), `wc -w
global/CLAUDE.md` 400. Tours de revue : 1, PASSE. Remontées : 0, un seul modèle. Décisions hors spec,
prises à la revue : l'étape 9 garde la vérification complète quand l'envoi n'est pas permis par la
règle du projet ; « dans la limite du plafond » sort de la relance.

## Reste

- Redite dans `modele/SESSIONS_PARALLELES.md` et `CLAUDE.md`, deuxième puce : « Une branche encore
  en cours intègre la branche principale avant de dire « prêt ». » répète la première, sans la
  contredire ; à retirer à la prochaine révision.
- Non essayé : un réveil qui part pendant la limite d'usage, et la suite d'un réveil récurrent après
  un tour échoué ; à relever à la première limite de la vague qui suit le lot.
- Inventaire de registre/0032 : G-17 complétée, à l'essai, et les deux puces nouvelles de la skill
  chantier, à noter à la prochaine révision mensuelle.
- Quatre lignes de `global/CLAUDE.md` à reporter à la main dans `~/.claude/CLAUDE.md` (CHANGELOG).

## Quand la lancer

Après la fusion de 0068 : 0068 touche CHANGELOG.md et `guide/migration.md`, et un seul chantier à la
fois (E-100). Avant 0054 et 0066, jamais en même temps : les deux changent la skill chantier. La skill
étant reliée à `~/.claude`, la fusion s'applique aussitôt aux projets suivis : fusionner entre deux
vagues.

## Sorti

Points de registre/0059 marqués 0061, laissés pour une fiche à part :
- budget de 400 mots pour tout `CLAUDE.md`, sortir du fichier ce qu'un contrôle applique déjà, chercher
  `CLAUDE.md, «` à la migration (guide de migration) ;
- brief d'un agent de code : toute écriture à une pièce commune passe par la session ;
- clôture de la skill chantier : relancer le calcul du backlog du projet ;
- CI raccourcie pour une branche de documents seuls, par un filtre de chemins donné aux projets ;
- `budget.mjs` de construire-ecran : vérifier le dossier servi, ou un port par session ;
- étudier `.claude/rules/` pour le modèle, sections « Code » et « Tests » de `modele/CLAUDE.md`.

## Tranché

- 2026-12-11, l'auteur, à la lecture du retour du projet A : « transmets le prompt et le chantier au
  projet A avec les consignes » ; la refacto du `CLAUDE.md` du projet A est lancée chez lui, en session
  à part, avant 0061 (registre/0059).
- 2026-12-18 : « 0061 me coute beaucoup en ce moment » ; 0061 et 0054 ensemble, la mesure par règle
  abandonnée, le lot mesuré en entier ; lot à mener « Dans une nouvelle discussion maitre qund 68 a
  fini ».
- 2026-12-18, nouvelle discussion maître : 0061 réduite proposée en premier, puis 0054 avec 0066, en
  deux chantiers à la suite ; « Oui, écris-la ».
- 2026-12-18, l'auteur, au questionnaire du chantier, « Question par question », chaque fois
  l'option recommandée : découpage, « Garder 0061 entière » ; plafond, « 3 » sessions au travail sur
  le poste, celle qui compte comprise ; lieu du plafond et de la relance, « Skill chantier + renvois »
  (rien dans `global/CLAUDE.md`) ; relance, « Réveil horaire dès le lancement » ; envoi, G-17
  couvre « Tout envoi qu'elle permet », la règle d'envoi du projet ; test qui compare à une sortie de
  référence, « Sortir » ; spec « Telle qu'écrite ».
