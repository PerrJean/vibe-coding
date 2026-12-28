---
name: passation
description: Fin de session dans n'importe quel projet : committer les seuls fichiers de cette session, puis mettre à jour PASSATION.md à la racine (fait, reste, décisions, prochaine commande) pour qu'une autre session reprenne ; en fin de vague, la passation de la session maître (questions « À décider », main rendue, mesures), et dire si la discussion peut être archivée. À charger quand l'utilisateur dit « passation », « on s'arrête », « prépare la reprise ».
---
# Passation de session

Version 4.15

## 0. Lire les règles du projet courant
- Son `CLAUDE.md` : le registre des points s'il en nomme un, la section des fichiers à ne jamais committer, sa règle de commit et de push. Une règle absente se dit à l'utilisateur, elle ne s'invente pas.
- `git log -3` : le format réel des messages de commit.
- `PASSATION.md` s'il existe : son format fait foi. S'il est absent, le créer au format ci-dessous, et le dire.
- Une ligne « Main rendue » d'une passation de vague précédente : lire le résultat de la CI qu'elle nomme (avec gh : `gh run view <numéro> --exit-status`). Rouge : le dire, et aucune fusion avant sa réparation.
- Le rôle de cette session :
  - session maître en fin de vague (elle a lancé des sessions à part et fusionne leurs branches) : passation de vague, section 2 ;
  - session à part d'une session maître : ne pas toucher à `PASSATION.md`. Son reste va dans la section « Reste » de sa fiche du registre ; son message « prêt » à la session maître le résume : fait, reste, décisions, questions, numéro de la CI de sa branche. Sauter la section 2 ;
  - session unique, sans session maître : passation de session et journal de méthode, section 2.
- Si la section Environnement du CLAUDE.md global déclare une sauvegarde de la configuration et que ce dépôt a des écarts, le signaler.

## 1. Les fichiers de CETTE session
1. `git status --porcelain`. Ne retenir que les chemins que cette session a écrits (ses Edit/Write, les commandes qu'elle a lancées). Un fichier qu'elle n'a pas touché appartient à une autre session : le laisser.
2. Retirer ceux que le projet interdit (étape 0), et tout fichier non suivi que cette session n'a pas créé.
3. Pour un fichier partagé, `git diff -- <chemin>` : s'il porte aussi les changements d'une autre session, n'en committer que les passages (`@@`) de cette session. Garder ces passages du diff dans un correctif et le vérifier par `git apply --cached --check <correctif>` ; il s'applique à l'étape 3, jamais avant ; jamais de mode interactif. Si un passage mêle les lignes des deux sessions, s'arrêter et le montrer à l'utilisateur.
4. Montrer la liste. En cas de doute sur un fichier, demander au lieu de l'ajouter.

## 2. PASSATION.md
Quand une session maître coordonne, elle seule écrit ce fichier. Relire le fichier juste avant d'écrire (d'autres sessions l'éditent). Une section par session, la plus récente en bas : remplacer la seule section de cette session, garder les autres. Une section tient en quelques lignes, une par champ : ni diff, ni liste de fichiers, ni contenu de fiche recopié ; la fiche et le commit les portent.

    ## AAAA-MM-JJ HH:MM — <sujet de la session>
    - Fait : commits (hash court + id du point s'il y en a), ce qui est publié, sortie résumée de la vérification du projet.
    - Reste : par point du registre (id + son état tel qu'écrit), puis ce qui n'est pas inscrit.
    - Décisions de l'humain : date, citation courte, où elle est inscrite.
    - À savoir : piège rencontré, commande qui échoue, donnée surprenante ; ligne omise si rien.
    - Réglages touchés : configuration git, hooks, environnement modifiés, ou « aucun ».
    - Prochaine commande : UNE ligne exacte, copiable, calculée sur l'état réel au moment d'écrire (voir ci-dessous).
    - Ne pas committer : ce qui traîne dans l'arbre, et à qui c'est ; ligne omise si rien.

Chaque chiffre porte entre parenthèses la commande qui l'a produit, jouée pendant cette passation : `(git log -1)`, `(git status --porcelain)`. Sans commande, pas de chiffre.
Supprimer une section dont tout est committé et dont « Reste » est vide : git garde l'histoire.

### « À décider »
Une section `## À décider` en tête, avant toute section de session : une ligne par question en attente, avec la fiche du registre. Quand le projet a une session maître, elle seule l'écrit ; sinon, chaque session y met ses questions. Une question tranchée sort de la liste ; sa réponse va dans la fiche (`## Tranché`, datée, avec qui a tranché).

### Passation de vague (session maître)
En fin de vague, avant d'écrire sa section, dans cet ordre :
0. Le projet a un `blocs.json` (à l'essai) : projeter chaque bloc à plafond qu'un chantier prévu (« Reste », backlog, fiches `ouvert` ou `interrompu`) fait grossir : mesure du contrôle du projet, celle de la carte de la skill architecte à défaut, plus deux fois l'ajout estimé de ce chantier, à estimer maintenant sur un fichier comparable s'il manque. À 80 % du plafond le plus serré ou au-delà : une question à « À décider », alléger ce bloc d'abord (recommandé) ou lancer le chantier tel quel, avec la mesure, l'ajout et la commande.
1. Poser toutes les questions de « À décider » à l'humain en un questionnaire (l'outil de questions à choix ; au-delà de sa limite, des appels successifs sans travail entre eux). Il s'ouvre sur l'enjeu (à l'essai), en deux lignes au plus avant le premier appel : ce qui change si l'on valide ou non, ce qui se corrigera plus tard. Chaque question porte son option recommandée en premier. Une question sans recommandation dans sa fiche reçoit celle de la session maître, dite comme telle. Plus d'une question : la première du premier appel est « Tout tel quel ? », avec « tout tel quel », qui retient l'option recommandée de chaque question, appels suivants compris, qui ne se font pas, puis « question par question » ; une réponse donnée à une autre question du même appel prime sur elle. Le détail de chaque question se réduit à ce qui distingue ses options, sans retirer de question. Question technique (à l'essai), que l'utilisateur ne peut trancher sans connaître un outil, une architecture, git, la CI, les données ou la sécurité : son énoncé dit en une phrase, sans terme de métier non expliqué, ce qu'elle décide. La description de chaque option dit, en quelques mots chacun, son utilité, son coût (temps de l'utilisateur, minutes de CI, tokens) et son risque ; ce qui est identique pour toutes se dit une seule fois, dans l'énoncé. Un chiffre sort d'une commande ; sans mesure, comparer en mots (« plus long », « rien de plus »). Inscrire chaque réponse dans sa fiche, la retirer de « À décider ». Une question laissée sans réponse y reste.
2. Retirer la section de chaque session dont la branche est fusionnée : le dernier hash de son « Fait » est dans la branche principale locale, fusions de la vague comprises (`git merge-base --is-ancestor <hash> <principale>`, code 0). Son « Reste » non vide va d'abord dans la fiche du point, ou dans le « Reste » de la section de vague s'il n'a pas de fiche.
3. Pousser la branche principale si la section « Envoi » du projet le permet ; sinon, demander la validation. L'envoi se lance en arrière-plan, sa sortie dans un fichier ; un délai d'outil dépassé n'est pas un refus : relire `origin/<principale>` et chercher l'envoi encore vivant avant toute relance. Puis relever le numéro de chaque CI lancée sur ce commit (avec gh : `gh run list --commit <hash>`), celle qui compte d'abord. Ne pas attendre leur résultat. Push refusé ou en attente : « Main rendue : non », avec la raison. Projet sans CI : « CI : aucune ».
4. Le projet a un `JOURNAL_METHODE.md` : y ajouter un paragraphe sur la vague, tiré des messages « prêt » et des retours de l'humain. Absent : ne pas le créer.

La section de la session maître ajoute deux lignes après « Fait », trois avec un `blocs.json` :

    - Main rendue : <principale> à <hash court> (git log -1 --format=%h origin/<principale>), CI <numéro> en cours (<commande>). La session suivante lit ce résultat et répare un rouge avant toute fusion.
    - Mesures : pour chaque mesure promise par une fiche `ouvert`, `en cours` ou `interrompu` (section « À tester », ligne « Mesure »), `<id> <mesure> : <valeur> (<commande>)`, ou `<id> <mesure> : non relevée, <raison>`. Aucune fiche ouverte ne promet de mesure : « Mesures : aucune promise ».

Le projet a un `blocs.json` (à l'essai) : la troisième ligne, après « Mesures », tirée de la carte de la skill architecte (commande de sa section « Mesurer ») relancée pendant cette passation ; sans `blocs.json`, ligne omise :

    - Architecte : <les cinq mesures les plus proches de leur plafond, bloc ou fichier et pourcentage ; pour un bloc que le projet contrôle, la mesure de ce contrôle>, <n> paires de doublons (cinq au plus), <n> dépendances hors du sens déclaré (<commande de la carte>).

Sa prochaine commande est la lecture de la CI qui compte (avec gh : `gh run view <numéro> --exit-status`) ; sans CI, elle vient du « Reste ». Pas de session maître : ni « Main rendue », ni « Mesures », ni « Architecte ».
Le projet a un `SUJETS.md` : une seule ligne `Prochain sujet dû : <sujet>, butoir <événement>` en tête de PASSATION.md, après le titre et la ligne « Modèle vibe-coding » s'il y en a une, remplacée à chaque passation. Le projet a un script qui la calcule (au modèle : `outils/prochain_sujet.py`) : le lancer à ce moment, recopier sa ligne telle quelle, jamais de mémoire, et dire à l'utilisateur ce qu'il signale sur la sortie d'erreur. Sans script : la calculer sur SUJETS.md relu à ce moment. Le sujet dû : état `ouvert`, ou `reporté jusqu'à` un événement atteint, dont le déclencheur figure dans « Événements atteints » ; entre plusieurs, celui dont le butoir vient le premier dans la liste des événements reconnus, puis le premier de la carte. Aucun : `Prochain sujet dû : aucun, prochain déclencheur <événement>`.
La prochaine commande ne se recopie pas d'une passation précédente : jouer `git fetch` puis `git log '@{u}..HEAD' --oneline` (en PowerShell, `@{u}` entre guillemets) juste avant d'écrire. Des commits non poussés : la commande est le push, à valider par l'utilisateur. Aucun : la suivante vient du « Reste ». Une seconde fois après le commit de l'étape 3 : si la ligne écrite ne vaut plus, la corriger.

### Journal de méthode d'une session unique (à l'essai)
Session unique, dans un projet qui a un `JOURNAL_METHODE.md` suivi par git : avant d'écrire sa section de PASSATION.md, ajouter en bas du journal sa section et son bloc de vague, au format que décrit l'en-tête du journal ; le travail livré tient lieu de vague. Journal absent : ne pas le créer ; non suivi : ne rien y écrire et le signaler.
1. Trouver le dernier bloc : `git log -1 --format=%h -G'^#### Bloc de vague' -- JOURNAL_METHODE.md`. Un commit rendu : lister la suite par `git log --no-merges --oneline <commit>..HEAD`. Sortie vide : aucun bloc encore, tout l'historique compte (`git log --no-merges --oneline`). Un bloc de cette session déjà sur le disque, non committé : le compléter, ne pas en ajouter un second.
2. Écrire seulement si cette session a livré, depuis ce bloc, un commit ou un fichier retenu à l'étape 1, autre que la passation et le journal. Une session de lecture ou de question n'écrit rien.
3. Couvrir tout le travail livré depuis ce bloc. Pour une session précédente, seulement ce qu'établissent ses commits, ses fiches et PASSATION.md.
4. Rester court : trois lignes de récit au plus, puis toutes les puces de l'en-tête, « aucun » quand l'une est vide. Constats : ce que la session a rencontré et les retours de l'utilisateur, jamais inventés. Chaque chiffre sort d'une commande, citée, sauf les allers-retours, comptés dans la discussion ; une durée non relevée s'écrit « non relevée » ; la CI est la dernière terminée. Ne relancer ni test ni CI pour remplir le bloc.

## 3. Commit
L'index est commun à toutes les sessions du dossier : une session qui committe sans nommer de chemins emporte tout ce qui y est indexé. Donc rien n'attend dans l'index. Message au format des commits relus à l'étape 0, écrit par Write dans le scratchpad, puis :
- fichiers entièrement à cette session et déjà suivis, `PASSATION.md` et `JOURNAL_METHODE.md` compris : `git commit -F <message> -- <chemins>` (prend le contenu du disque, laisse le reste de l'index) ;
- nouveau script, ou fichier dont le mode change : dans la MÊME commande, `git diff --cached --quiet` (index non vide : s'arrêter, ce n'est pas à cette session), puis `git add --chmod=+x -- <fichier>`, `git commit -F <message>` sans chemin, et `git ls-files -s <fichier>` doit afficher 100755 ;
- lignes seules d'un fichier partagé (étape 1.3) : dans la MÊME commande, `git diff --cached --quiet` (index non vide : s'arrêter, ce n'est pas à cette session), puis `git apply --cached <correctif>`, `git add -- <chemins seuls>` et `git commit -F <message>`.
Plusieurs commits : celui qui porte `JOURNAL_METHODE.md` se fait en dernier.
Puis `git show --stat HEAD` : s'il ne porte pas exactement les fichiers attendus, s'arrêter et le montrer à l'utilisateur.
Pousser seulement si le projet le prescrit pour une passation ; sinon, le proposer à l'utilisateur.
Jamais `git add -A` ni `.`, ni `stash`, `restore`, `reset`, `checkout --`.

## 4. Archivage
Après la transmission, trois vérifications, chacune par sa commande jouée maintenant :
1. Worktree propre : `git status --porcelain` vide, et `git log --oneline <principale>..HEAD` vide (`<principale>` : `git symbolic-ref --short refs/remotes/origin/HEAD` sans `origin/`, à défaut la ligne « HEAD branch » de `git remote show origin`).
2. Envoi fait comme le prescrit la section « Envoi » du CLAUDE.md du projet. Sans cette section, tout envoi demande une validation : tant qu'elle n'est pas donnée, la vérification échoue. Envoi fait : `git log --oneline '@{u}..HEAD'` vide.
3. Passation transmise : section de cette session dans PASSATION.md, fiche du registre à jour, ou rapport remis à la discussion maître.

Les trois remplies : proposer une fois, en une ligne en fin de réponse, d'archiver la discussion. Sinon : une ligne sur ce qui manque (« push en attente de ta validation », « 2 commits non fusionnés »), sans proposer l'archivage.
Discussion maître : la même vérification pour chacune de ses sous-discussions, dans son worktree ; proposer d'archiver celles qui sont closes, dire pour les autres ce qui manque.
