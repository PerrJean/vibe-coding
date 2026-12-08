---
name: chantier
description: Dérouler de bout en bout un chantier du registre du projet courant, de sa fiche à sa clôture, à partir de son identifiant. À charger quand l'utilisateur demande « /chantier <id> », « fais le chantier <id> » ou « lance <id> », et dès qu'un travail de code né en cours de discussion reçoit une fiche `chantier`.
argument-hint: <identifiant du chantier>
---

# Chantier $ARGUMENTS

Version 1.7

Les règles du projet priment sur cette skill. Avant tout, repérer dans le `CLAUDE.md` du projet, et dans `PASSATION.md` s'il existe :
- le **registre** : où vivent les fiches ouvertes et closes (parfois une archive figée en plus du registre vivant : lire les deux), et la forme d'une fiche, `registre/0000-convention.md` s'il existe ;
- les **commandes de vérification** complète et rapide ;
- la **façon de clore** : commande, champs, d'où vient le coût réel ;
- les règles de **délégation** (qui code, fichier de prompt, modèles, chantiers simultanés) et de **git** (commit, push) ;
- la **session maître**, si une session coordonne la vague (consigne reçue, `PASSATION.md`) : cette session est alors une session à part, voir « Session à part (à l'essai) » ;
- les **serveurs** que le projet déclare pour voir l'app (`.claude/launch.json` ou ce qui en tient lieu).
Ce qui manque se demande à l'utilisateur, rien ne s'invente. Un format se recopie d'une fiche close récente, jamais de mémoire.

## Déroulé
0. **Entrée** : un chantier né en cours de discussion passe par cette skill dès qu'il reçoit une fiche `chantier`, et reprend ici. Relever ce que le projet a parmi le contrat (`CONTRAT.md` ou ce qui en tient lieu), le plan d'écran et l'identité visuelle : chacun doit être validé par l'utilisateur. Un manque se pose au questionnaire de l'étape 3 ; pas de code (étapes 5 et 6) avant sa validation.
1. **Lire** `PASSATION.md`, la fiche $ARGUMENTS et deux fiches closes récentes. Fiche introuvable ou déjà close : s'arrêter et le dire. **Estimer** : relever l'écart médian (`cout_reel / cout_estime`) des cinq derniers chantiers clos du registre par le mode écart de l'outil de relevé que nomme la convention (`outils/cout_chantier.py --ecart registre` au modèle), et coller sa sortie sous le tableau de la fiche. L'estimation part de lui : estimation brute × écart médian (texte seul : voir « Texte seul (à l'essai) »). Un lot de n points s'estime point par point, puis se somme. `cout_estime` vide : le poser ainsi ; déjà posé : le garder, écrire l'estimation corrigée sous le tableau. Moins de cinq chantiers clos chiffrés : prendre ceux qui existent et le dire. **Découper** (à l'essai) : un chantier qui touche plus de deux mécanismes (par exemple crochets, vérifieur et CI) se propose en une fiche par mécanisme, au questionnaire de l'étape 3 ; le garder entier se note au tranché. **Idées** (à l'essai) : si le projet tient un backlog (son `CLAUDE.md` ou sa convention le nomme), relever par une commande les idées ouvertes dont la colonne « touche » (chemin ou motif de fichiers) couvre un fichier du chantier, et coller la commande et sa sortie dans la fiche. Sans backlog, rien.
1 bis. **Isoler** : créer la branche `chantier/<id>` dans un worktree à part (`git worktree add <chemin> -b chantier/<id>`) et y faire tout le travail ; chaque prompt de sous-agent donne ce chemin. Y installer d'abord les dépendances que le projet déclare (par exemple `npm ci --ignore-scripts` ou `uv sync`, selon son verrou). Les autres fichiers ignorés par git n'y sont pas : si le code ou la vérification en ont besoin, demander à l'utilisateur, ne rien copier d'office. Puis, dans le worktree, jouer la commande de vérification complète (session à part : la rapide) et noter dans la fiche l'état de référence, vert ou rouge par test : les étapes 8 et 9 s'y comparent, dans ce même worktree.
2. **Le tranché** : chercher dans le registre (ouvert et clos), les décisions et `PASSATION.md` ce qui est déjà décidé. Une question tranchée n'est jamais présentée comme ouverte ; une règle marquée obsolète, remplacée ou écartée n'est jamais appliquée.
3. **Les questions ouvertes**, et elles seules, en un seul questionnaire. Reporter les réponses dans la section `## Tranché` de la fiche, datées et attribuées à l'utilisateur. Idées relevées à l'étape 1 (à l'essai) : une seule question groupée dans ce questionnaire, jamais au fil du code, qui propose pour chacune intégrer, repousser ou écarter ; option recommandée : « intégrer » pour une idée de la plus petite classe d'effort du backlog, « repousser » pour les autres. Intégrée : ajouter son estimation brute × écart médian à l'estimation de l'étape 1, avant le code, et la passer à l'état « en chantier » avec l'identifiant de la fiche. Écartée : la passer à l'état « écartée » du backlog, avec la raison de l'utilisateur citée.
4. **La spec** : si la fiche ne pointe pas une spec avec ses critères d'acceptation, la faire écrire par un sous-agent au format du projet, puis la faire valider par l'utilisateur. Un chantier qui remplace ou allège un contrôle (à l'essai) : la spec commence par sa liste d'équivalence, une ligne par garantie, en trois colonnes : ce que garantissait l'ancien contrôle, ce que garantit le nouveau, l'écart accepté par l'utilisateur. Chaque ligne donne un critère d'acceptation.
5. **Les tests d'abord** : un sous-agent écrit un test qui échoue par critère. Les jouer : chaque échec doit venir du comportement absent, jamais d'un import, d'un nom ou d'un fichier manquant. Sinon, renvoyer. Un test existant qui fige ce que le chantier change : l'agent des tests le révise lui-même et le dit, test par test. Un nouveau test se rattache aux seuls modules du chantier (fichier de correspondance entre tests et modules, s'il existe).
6. **Le code** : un autre sous-agent code jusqu'au vert. Il ne touche pas aux tests ; s'il doit le faire, il dit lequel et pourquoi, et le rapporter à l'utilisateur.
7. **La revue** : un sous-agent neuf, qui n'a vu ni tests ni code s'écrire, lit le diff contre la spec et rend PASSE ou NE PASSE PAS, avec la liste des problèmes. Il casse aussi le code de deux ou trois façons, puis le rétablit : une cassure qu'aucun test ne voit rougir est un problème de la liste. NE PASSE PAS : retour au codeur, trois tours au plus, puis s'arrêter et exposer à l'utilisateur ce qui reste. Grille, en plus de la spec :
   - sécurité : origine et type des requêtes, noms servant de clés, en-têtes, ce que garde le client ;
   - tests : le diff du rattachement des nouveaux tests ne nomme que les modules du chantier ; un test révisé l'est pour ce qui change ;
   - vert sur le poste seul : quelle police, quelle taille d'écran ? Un test de mise en page mesure les boîtes fixées par la CSS, jamais la hauteur des lettres.
8. **Vérifier** : jouer la commande de vérification complète (session à part : la rapide et les tests du chantier, la complète est la CI de la branche) et la comparer à l'état de référence de l'étape 1 bis, pour savoir quels rouges sont les siens. Tout chiffre donné (tests, verdicts, lignes, coût) sort d'une commande ou du harnais, et la commande l'accompagne. Chantier qui touche un écran : le voir avec les serveurs que le projet déclare ; il n'en déclare aucun : l'écrire dans la fiche et le dire à l'utilisateur.
9. **Committer** sur la branche les seuls fichiers du chantier (`git add <fichiers>`, jamais `-A` ; un nouveau script suit la règle du bit exécutable du `CLAUDE.md`), contrôler `git diff --cached --stat` avant, l'identifiant dans le message. Jamais de tube sur la sortie d'un commit, d'une fusion ou d'un envoi : lire le refus d'un crochet en entier. Un envoi ou une vérification complète se lance en arrière-plan, sa sortie dans un fichier, et un délai d'outil dépassé se vérifie (processus, branche distante) avant toute relance. Après toute fusion, `git rev-parse -q --verify MERGE_HEAD` ne rend rien ; sinon, finir la fusion ou le dire. Pas de branche de vague : la branche du chantier va dans la branche principale par la voie normale.
   - Session à part : ne jamais fusionner dans la branche principale ; clore d'abord la fiche sur la branche (étape 10), puis suivre « Session à part (à l'essai) ».
   - Sinon : jouer la vérification complète dans le worktree. Un rouge absent de l'état de référence : ne pas fusionner, retour à l'étape 6. Vert : `git merge --no-ff chantier/<id>` dans la branche principale, pour que les hooks jouent, puis `git worktree remove <chemin>` et `git branch -d chantier/<id>`. Pousser selon la règle du projet ; si l'authentification échoue, donner la commande exacte (`git push origin <branche>`) sans réessayer.
10. **Clore** par la voie du projet, selon `registre/0000-convention.md` s'il existe : `statut` à `clos AAAA-MM-JJ`, `cout_reel` relevé par l'outil de relevé de la convention (`outils/cout_chantier.py` au modèle) sur la session du chantier et ses sous-agents, nature, étape, modèle. Sous le tableau : la sortie de l'outil (total, cache, coût par rôle, part de reprise), la cause de l'écart et la marque de mesure partielle selon la convention, et l'écart médian recalculé, celui-ci compris. Chaque idée intégrée à l'étape 3 (à l'essai) passe « faite » au backlog, avec l'identifiant de la fiche. Pour que le coût par rôle se mesure, chaque sous-agent se lance avec une description qui commence par son rôle : spec, tests, code, revue ou corrections. Montrer à l'utilisateur la fiche close et le commit, avec le nombre de tests, le nombre de tours de revue, le coût par rôle et toute décision prise hors spec. La section du chantier dans `PASSATION.md` se retire à sa fusion, la fiche en garde le contenu. Session à part : rien dans `PASSATION.md`, le reste va dans la section « Reste » de la fiche, et « prêt » tient lieu de passation. Sinon : retirer la section, puis lancer la skill `passation`.

## Session à part (à l'essai)
Une session maître coordonne la vague ; cette session mène un chantier à part.
- En local, la vérification de son niveau selon le `CLAUDE.md` du projet (au modèle : `./verifier --rapide`) et les tests du chantier ; la suite complète est la CI de sa branche.
- À la fin : intégrer la branche principale (`git merge --no-ff <principale>`), pousser la branche selon la règle du projet, dire « prêt » à la session maître avec le hash, fait, reste, décisions et le numéro de la CI de la branche.
- Ne jamais fusionner dans la branche principale. Ne rien écrire dans `PASSATION.md` : seule la session maître l'écrit.
- Côté session maître : fusionner une branche seulement si sa dernière CI est verte ; ne pas attendre une CI en cours.

## Texte seul (à l'essai)
Un chantier de texte seul ne touche ni script, ni test, ni fichier de configuration exécuté : doc, registre, skill sans script.
- Le mener dans la session qui le reçoit, session maître comprise, sans session à part : une branche, ses commits, la CI de la branche, la fusion par la voie du projet.
- Étapes 1 et 3 : estimer brut, sans l'écart médian, idées intégrées comprises ; l'écrire ainsi dans la fiche.
- Étapes 5 et 6 : les sauter et l'écrire dans la fiche ; à la place des tests, jouer les contrôles que le projet applique au texte (versions des skills, garde).
- Étape 7 : faire relire par un sous-agent neuf, sur la base du diff et de la spec, sans autre lecture ni cassure tentée.
- Un script, un test ou un fichier de configuration exécuté entre en cours de route : reprendre la voie normale à l'étape 4.

## Modèles (à l'essai)
Le CLAUDE.md global déclare un modèle de plan et un modèle d'exécution. S'il n'en déclare pas, tout se fait avec le modèle courant.
- Modèle de plan : la spec (étape 4) et la revue (étape 7).
- Modèle d'exécution : les tests (étape 5) et le code (étape 6). Son prompt contient le plan en entier : il ne voit rien d'autre.
- Remontée : l'exécutant échoue deux fois, ou s'écarte du plan, ou découvre une question que le plan ne tranche pas : retour au modèle de plan, qui complète le plan.
- Petite correction (un fichier, quelques lignes) : pas de relais, le modèle courant la fait.
- À la clôture, le champ modele liste les modèles utilisés, et la fiche note le nombre de remontées.

## Garde-fous
- Avant chaque sous-agent : committer un point d'étape sur la branche du chantier ; nommer dans son prompt les fichiers qu'il ne touche pas ; interdire `git stash`, `checkout`, `reset`. Ne jamais utiliser `--no-verify`.
- Au-delà de 80 % de contexte : committer un point d'étape sur la branche, lancer `passation` en nommant l'étape où reprendre, et s'arrêter.
- Chaque prompt nomme la base sur laquelle mesurer, la plus petite qui suffise à la décision.
- Le coût d'un sous-agent se relève au harnais dès qu'il rend, jamais en le lui demandant ; la clôture en fait la somme.
- Un pas sauté ou non joué se dit ; rien n'est déclaré vert sans avoir été joué.
- Environnement : la section du `CLAUDE.md` global de l'utilisateur fait foi, ne pas la recopier ici.
