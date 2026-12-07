# Pour aller plus loin

À lire quand le projet dépasse quelques semaines, quelques milliers de lignes, ou qu'il doit être repris. Les termes techniques sont définis dans le [lexique](LEXIQUE.md), les chiffres cités dans l'[annexe](ANNEXE.md).

## A. La forme du code

Cinq principes d'architecture, issus de la pratique des développeurs :

- **Responsabilité unique.** Un fichier ou une fonction a une seule raison de changer. On sépare la récupération des données, les calculs et l'affichage.
- **Le métier au centre.** Les règles métier ne dépendent ni de la base, ni de l'API, ni de l'interface.
- **Les outils passés en paramètre.** Le code reçoit sa connexion, son client d'API et son horloge au lieu de les fabriquer. C'est ce qui permet de tester sans la vraie base et à date fixée.
- **Le plus simple qui marche (KISS, YAGNI).** Rien pour un besoin hypothétique.
- **Le vocabulaire du métier.** Les noms dans le code sont ceux du glossaire. Un mot absent du glossaire est une question à poser.

Un principe ne se vérifie pas, une limite chiffrée si. Les plafonds qui suivent ne sont donc pas des objectifs en soi : ce sont des détecteurs. Un fichier ou une fonction qui dépasse signale presque toujours un principe non respecté, le plus souvent la responsabilité unique. Quand un plafond saute, on ne se contente pas de couper : on cherche quel principe a lâché, et c'est lui qu'on corrige. Trois plafonds, contrôlés automatiquement avant chaque commit par le [modèle](modele/) :

- **Un fichier de code plafonne à 500 lignes, 800 en limite dure, quel que soit son langage.** HTML et JavaScript compris : dans un projet audité, une page de 2 612 lignes échappait à la règle parce qu'elle ne visait que le Python. Le fichier qui dépasse se scinde dans le chantier qui l'a fait dépasser, selon ses responsabilités (données, calculs, affichage), pas en tranches de 500 lignes.
- **Une fonction de plus de 80 lignes pose question.** Exceptions légitimes : une table de données littérale, un gabarit de rendu. Non négociable : la ligne de commande lit les arguments et appelle une fonction, elle n'orchestre pas.
- **Les règles valent pour tout le dépôt**, pas seulement pour le dossier principal. Dans les projets audités, la duplication se concentrait dans les scripts annexes : 16 % de lignes copiées dans des scripts d'images, une requête SQL recopiée entre deux fichiers.

Deux règles d'organisation :

- **Un artefact, un lecteur.** Un tableau de bord ou un rapport se découpe par question posée et par personne qui la pose, pas par taille.
- **Si le projet a une interface, il part d'un design system**, celui de l'organisation si possible. Chaque décision y porte sa raison, et un contrôle refuse une couleur ou un composant hors catalogue.

Et une règle d'économie : **avant d'écrire une fonction utilitaire, chercher si une bibliothèque le fait déjà.** Générer du HTML par concaténation de chaînes, par exemple, se remplace par un moteur de gabarits. À tester : où chercher d'abord, et sur quelles preuves choisir une dépendance ([partir de l'existant](#partir-de-lexistant)).

## B. Le contexte, qui est le vrai budget

- **Le fichier de règles plafonne à 300 lignes**, et s'imbrique par dossier (format AGENTS.md ou CLAUDE.md). Test par ligne : son retrait ferait-il faire une erreur ? Sinon, elle sort.
- **Ce qui ne sert que parfois devient une skill**, chargée à la demande. C'est le cas de la connaissance d'une base de données (tables, jointures, définitions validées), à partager entre projets plutôt qu'à reconstruire dans chacun.
- **Une skill se crée quand un même enchaînement de plusieurs étapes, aux conventions stables, a été refait au moins trois fois.** L'agent la propose en fin de tâche et ne l'écrit qu'après validation. Une dizaine de skills au plus, revues chaque trimestre : celle qui n'a pas servi depuis un mois, ou qu'on a dû corriger deux fois sur le même point, est mise à jour ou supprimée. Une skill commune à plusieurs projets ne cite aucun fichier en dur : elle découvre les conventions du projet courant au moment où elle s'exécute, et elle n'est terminée qu'après avoir marché dans un projet, sa mesure relevée.
- **Une règle vérifiable devient un test, une règle de processus devient un hook.** Ce qui reste en prose coûte du contexte à chaque session, pour toujours, et une session lancée avant son ajout l'ignore.
- **Une leçon vit dans son fichier, datée et mesurée.** On la lit pour changer une règle, pas pour agir.
- **Les dépendances sont déclarées.** Le contrat liste les tables et les fichiers que le projet lit et écrit, et un test vérifie que le code n'en touche pas d'autres.
- **Les fichiers tenus à la main restent petits.** Un fichier de correspondances ou de données que l'on retouche commit après commit, et dont les lignes ne tiennent plus à l'écran, se génère ou se découpe.

## C. La vérification avancée

- **Un test donne le même résultat à chaque exécution.** Ni heure, ni ordre non spécifié, ni appel à un modèle : on fixe la date, on trie, on enregistre la réponse du modèle.
- **Un test qui reste vert quand on casse le code ne compte pas.** On casse volontairement le code de petites façons et on regarde si un test le détecte.
- **Les tests vivent à côté du code, et restent plus simples que lui.** Dans un projet audité, les tests intégrés aux fichiers de code occupaient 21,8 % des lignes, et les deux fonctions les plus complexes du dépôt étaient des tests.
- **Un contrôle se range selon sa durée** : quelques secondes au commit, une dizaine de minutes à la fusion, la liste complète à l'envoi. Un contrôle trop long à un moment fréquent finit désactivé.
- À tester : ce qui se décide dès le jour 0, et la revue de sécurité à chaque seuil d'exposition ([décisions irréversibles et seuils d'exposition](#décisions-irréversibles-et-seuils-dexposition)).
- **L'agent travaille avec les droits minimum.** Lecture seule par défaut, écriture seulement à l'étape qui l'exige, jamais d'abord en production.
- **Les données personnelles, dès que le projet manipule des données réelles de personnes.** Structure réelle mais valeurs anonymisées dans les tests, rien dans git, rien dans les fichiers produits qui ne soit nécessaire. La taille du projet ne change rien : un prototype qui exporte des personnes est concerné.
- **Un audit qualité à intervalles réguliers**, avec un prompt fixe et en lecture seule : composition du dépôt, taille, complexité, duplication, code mort, survie du code. Le premier projet audité aurait dû s'arrêter bien plus tôt : ses signaux étaient mesurables. La skill [audit-qualite](global/skills/audit-qualite/SKILL.md) le fait.

## D. Les sessions et le travail en parallèle

- **La frontière de session se prévoit.** Au-delà de 80 % de contexte, on termine : commit, note de passation, session neuve.
- **Une session qui écrit, un chantier, une copie du dépôt (worktree).** Deux sessions dans le même dossier partagent tout ce que git y garde : l'index, la configuration, les hooks actifs. Ce qu'elles partagent, chacune peut le modifier sans que les autres le sachent. Dans un projet audité, une session a emporté dans son commit les lignes qu'une autre venait d'indexer, et une troisième a activé un hook sans validation.
- **Une session ne défait pas le réglage d'une autre.** Elle le signale, et l'humain tranche.
- **Deux chantiers parallèles ne touchent pas les mêmes fichiers.** Sinon, on les enchaîne. On fusionne un chantier à la fois.
- **Aucun fichier modifié par toutes les sessions.** Un registre unique écrit à chaque commit devient le point de conflit garanti : un fichier par décision, sans index tenu à la main.
- **Les hooks utilisés par les worktrees sont committés.** Un worktree ne voit que ce qui est dans git : un hook modifié mais pas committé ne s'y applique pas.
- **À plusieurs** : une branche par chantier, et personne ne pousse directement sur la branche principale.

### Sessions parallèles

Une vague, c'est une session maître et des sessions à part qui travaillent en même temps. La session maître découpe le travail, lance les sessions, répond à leurs questions et fusionne. Chaque session à part fait une seule tâche dans son worktree, puis dit « prêt ». Ces règles viennent d'un projet d'application mené avec jusqu'à huit sessions à part en même temps. Chacune y corrige une perte constatée.

La consigne de la session maître, avant et pendant la vague :

- **Elle demande à l'humain l'accord de lancer la liste nommée des sessions.** Un outil peut refuser de lancer une session que l'humain n'a pas demandée en ses propres mots : c'est le cas de Claude Code dans l'application de bureau. Une liste validée vaut accord pour ces sessions-là, pas pour d'autres. On n'affaiblit aucun réglage de l'outil pour éviter le refus.
- **Elle fixe le nombre de sessions qui codent d'après la mémoire libre**, relevée au lancement. Une session qui ne fait que lire ou écrire du texte ne compte pas. Sur un portable de moins de 8 Go, huit sessions ont saturé la mémoire et fortement ralenti les fusions (chiffres en [annexe](ANNEXE.md)). Le seuil chiffré viendra d'une mesure faite sur une vague.
- **Elle réserve les numéros du registre** dans la consigne de chaque session. Sans cela, trois sessions allaient prendre le même numéro de fiche.
- **Elle prépare les absences.** Avant de partir, l'humain valide une file de tâches, et la session maître lance d'avance les sessions de la file : si l'outil refuse de lancer une session depuis un tour qu'aucun humain n'a écrit, comme Claude Code dans l'application de bureau, aucune ne démarre en son absence. Pendant l'absence, rien d'irréversible. Pour un choix visible, l'option la plus facile à défaire, notée « à confirmer ».
- **Elle tient seule la section « À décider »**, en tête de la passation. Les questions des sessions à part y entrent, et l'humain les tranche en une séance, par un questionnaire en fin de vague. Sans cette boîte unique, une session reste bloquée sur sa question pendant que l'humain est dans une autre, et les choix faits en son absence se dispersent.
- **Elle seule fusionne**, une branche à la fois, après avoir relu son diff : un « prêt » est un rapport, pas une preuve.
- **Elle fusionne une branche dans la branche principale dès qu'elle est prête, sans attendre les autres chantiers, sauf si une autre branche ouverte touche les mêmes fichiers.** Pas de branche de vague qui attendrait la fin de toutes les sessions : chaque branche passe par la voie normale (CI verte, fusion sans avance rapide). Une fusion tôt se relit en petit, libère la session à part, qui peut être archivée, donne aux sessions suivantes une base à jour, et ôte à l'humain la question « tout fusionner maintenant, ou attendre ? ». Quand deux branches ouvertes touchent les mêmes fichiers, elle fusionne d'abord celle dont l'autre dépend ; l'autre intègre ensuite la branche principale et redit « prêt ». Elle compare les fichiers des branches (`git diff --stat`), pas les intitulés des tâches.
- **Elle tient les pièces communes que toutes les sessions alimentent**, comme le journal des changements : chaque session à part met ses lignes dans son rapport, et la session maître les reporte à la fusion.
- **Elle finit par une passation de vague « main rendue »** : la branche principale poussée, et le numéro de la CI en cours. Elle n'attend pas le résultat, qui prend quelques minutes et reste visible de tous. La session maître suivante lit d'abord ce résultat, et répare un rouge avant toute fusion. Une passation écrite avant une CI rouge, sans le dire, a fait découvrir la panne en route à la vague suivante.

La consigne de chaque session à part :

- **Elle ne s'adresse à la session maître que pour « prêt », une question, un blocage ou une pièce commune.** Avec un outil où chaque message réveille la session maître, comme Claude Code dans l'application de bureau, elle relit alors tout son contexte : c'est sa plus grosse dépense, et elle ne se voit pas.
- **Son brief nomme les pièces communes qu'elle touchera probablement, avec l'accord déjà donné.** Une pièce commune, comme le journal des changements ou le fichier de règles, ne se touche qu'avec l'accord de la session maître. Sans accord prévu, la session revient le demander pour une évidence.
- **Son brief nomme les sessions sœurs dont elle dépend, et la question à leur poser en premier.** Elle apprend d'abord ce qui conditionne son travail, au lieu de le découvrir à la fusion.
- **Elle ne fusionne pas.** Elle intègre la branche principale dans sa branche, rejoue la vérification et dit « prêt ». Deux sessions qui fusionnent chacune leur chantier finissent par croiser leurs fusions.

Ce qu'on attend de ces règles, relevé à chaque passation de vague : aucun lancement prévu refusé, aucun numéro en double, moins de cinq messages par session à part (seuil à mesurer), toutes les questions d'une vague tranchées en une séance, aucune fusion sur une branche principale rouge. Une mesure qui manque sa cible remet la règle en question.

## E. La mesure et les arrêts

- **Un chantier s'inscrit avec son coût estimé et se clôt avec son coût réel.** Six champs : statut, coût estimé, coût réel, nature (chantier, défaut, arbitrage), étape, modèle. Le statut est explicite (ouvert, en cours, clos, écarté, remplacé), jamais déduit. Le coût réel se relève dans les compteurs de l'outil, jamais déclaré par l'agent.
- **On recalibre l'estimation tous les 30 points.**
- **On traite par lot borné**, et chaque exécution affiche le nombre d'éléments traités, sa durée et les lignes modifiées, avec un plafond par lot. La taille du code ne dit rien de la durée.
- **L'outil qui sert à faire l'outil a un budget**, plafonné à 15 %.
- **Tous les 30 points clos, cinq chiffres et un arrêt possible** : ratio réel sur estimé (seuil 2), part de défauts (seuil 30 %), taille du plus gros fichier (toute croissance continue), durée de l'exécution la plus lente, et part de lignes supprimées par ligne ajoutée. Ce dernier chiffre est le signal d'accumulation : dans le premier projet audité, on supprimait 0,23 ligne par ligne ajoutée.
- **Une skill se juge sur les erreurs évitées, pas sur les tokens.** On compare le coût réel et le nombre de corrections humaines sur cinq chantiers avant et cinq après.

## F. Les outils et l'environnement

- **L'environnement se règle au jour 0.** Connexion au dépôt distant, shell, droits d'installation : ce qui manque arrête la dernière étape d'une session réussie, pas la première. La skill [verification-prealable](global/skills/verification-prealable/SKILL.md) le contrôle avant une passe longue.
- **Sous Windows**, un shell Linux (WSL2) évite la plupart des commandes qui échouent. À défaut, déclarer le shell dans le fichier de règles global pour que l'agent n'écrive pas de syntaxe incompatible. Si l'agent tourne dans une application empaquetée (installée depuis le Microsoft Store, par exemple), ses écritures dans AppData peuvent être redirigées vers le cache de l'application : des outils installés là deviennent invisibles ou disparaissent. Installe les outils durables dans le dossier personnel, hors d'AppData, et vérifie au jour 0 où ils sont réellement installés.
- **Les outils Python de base** : uv pour les environnements, ruff pour le format et les erreurs simples, pre-commit pour les contrôles, un vérificateur de types. Aucun ne demande de droits d'administration.
- **Un fichier .gitattributes** fixe les fins de ligne une fois pour toutes.
- **Une intégration continue** relance la commande de vérification à chaque envoi.
- À tester : builder, éditeur ou agent, et l'export du code vérifié avant de commencer ([choisir son niveau de contrôle](#choisir-son-niveau-de-contrôle)).
- **L'agent voit l'app qu'il construit.** Pour une app à écrans, le projet déclare comment se lancent ses serveurs locaux, par exemple les maquettes et l'app sur données fictives, pour que l'agent ouvre les écrans et les vérifie lui-même. Avec Claude Code, c'est le fichier `.claude/launch.json` : une entrée par serveur, avec sa commande et son port. Chaque projet écrit les siens : le modèle n'en fournit pas.
- **Côté agent** : les skills pour les enchaînements répétés, les hooks pour les contrôles, les worktrees pour le parallèle, les environnements distants pour les passes longues, le bac à sable et le mode automatique pour les passes sans surveillance.
- **Le langage se choisit d'après la destination de l'outil** : celui de l'équipe qui le reprendra, ou à défaut le plus adapté au problème.

## G. À tester

Une pratique éprouvée a marché dans au moins un projet, sa mesure relevée, et sa preuve est dans l'[annexe](ANNEXE.md). Une pratique à tester dit ce qu'on en attend, comment on le mesure et sur quel projet elle sera essayée. Elle passe dans les règles quand un essai dans un projet a donné la mesure attendue, et pas avant : une idée qui paraît juste n'a encore rien prouvé.

### Partir de l'existant

*À tester.*

Ce qui ne te différencie pas ne se code pas : un tableau de bord, une synchronisation ou un calcul standard viennent d'un outil ou d'une bibliothèque existante. Ce qui est propre au métier se code.

- À l'interview (règle 1), une question de plus : « Quels outils de l'organisation, produits ou projets open source font déjà l'essentiel de ce besoin ? »
- Le circuit du premier jour (règle 5) part du gabarit officiel d'un framework, ou d'un projet existant, quand il y en a un. Deux réserves : vérifier la licence, et ne pas partir d'un code mal fait, dont on hérite la dette.
- On cherche d'abord une bibliothèque là où l'erreur coûte cher : découpage (SQL, HTML), protection des caractères, validation d'un format. Une dépendance se choisit sur preuves : nom exact vérifié, maintenance, adoption, failles connues, licence, dépendances ajoutées.
- En fin de projet, demande à l'agent ce qu'une bibliothèque aurait remplacé, pour le savoir au projet suivant.

La skill [chercher-l-existant](global/skills/chercher-l-existant/SKILL.md) fait cette recherche avant de coder un composant : elle classe le besoin, banal ou propre au métier, cherche dans l'ordre (outils de l'organisation, bibliothèque standard, open source, gabarits officiels), vérifie chaque candidat avec ses sources et n'installe rien.

Première observation : l'audit d'un projet a relevé trois découpages de SQL faits à la main, et trois défauts déjà payés. C'est une observation dans un seul projet, pas encore une preuve.

- Attendu : moins de code écrit pour des besoins banals, et moins de défauts dans le découpage et la validation.
- Mesure : ce qu'une bibliothèque aurait remplacé, d'après la question de fin de projet, et les défauts du registre dans ces zones.
- Essai : le prochain projet démarré.

### Décisions irréversibles et seuils d'exposition

*À tester.*

Les décisions irréversibles se prennent correctement dès le jour 0, même pour un prototype :

- où vivent les données ;
- l'authentification ;
- aucun secret dans le code ;
- une séparation des données par client, si l'outil peut servir plusieurs organisations ;
- aucune donnée personnelle stockée sans besoin.

Tout le reste avance vite, jusqu'à chaque seuil d'exposition : du poste vers des collègues, puis vers des clients ou une URL publique. Avant de franchir un seuil, une revue de sécurité. Un prototype local, jetable et sans données personnelles n'en a pas besoin.

- Attendu : aucune réécriture imposée par l'une de ces décisions au moment d'ouvrir l'outil à plus de monde.
- Mesure : les décisions tranchées au jour 0, et les défauts du registre qui remettent l'une d'elles en cause.
- Essai : le prochain projet destiné à d'autres personnes que son auteur.

### Choisir son niveau de contrôle

*À tester.*

Trois familles d'outils, du plus rapide au plus autonome :

- un builder va vite et inclut l'hébergement, mais laisse peu de contrôle sur le code ;
- un éditeur donne le contrôle du code, et le déploiement est à ta charge ;
- un agent travaille en autonomie dans ton propre dépôt.

Quel que soit l'outil, vérifie avant de commencer que tu peux exporter ton code. Sinon, l'outil ne pourra jamais être repris.

- Attendu : aucun projet bloqué chez son fournisseur au moment de la reprise.
- Mesure : pour chaque projet, l'outil choisi et la date de l'export vérifié.
- Essai : le prochain projet démarré dans un builder.

### Ouvrir un projet par la carte des sujets

*À l'essai dans la skill [ouverture-projet](global/skills/ouverture-projet/SKILL.md).*

Un projet numérique a une vingtaine de sujets : le besoin et les données, mais aussi l'accessibilité, la sauvegarde, le juridique, l'adoption. Les traiter tous au jour 0 alourdit l'ouverture et fait décider trop tôt. Les découvrir au fil de l'eau fait décider trop tard, quand le code a déjà choisi à ta place. La carte des sujets, `SUJETS.md`, donne à chacun deux bornes : un déclencheur, avant lequel on n'en parle pas, et un butoir, après lequel il est trop tard. Les deux sont des événements qu'on peut constater (la spec validée, le premier écran codé, le premier utilisateur autre que l'auteur), jamais « plus tard », qui n'arrive à aucune date qu'on voit.

- L'agent propose un sujet quand son déclencheur est atteint, un seul à la fois, en fin de réponse. Avant une tâche qui franchirait le butoir d'un sujet ouvert, il s'arrête. Un report se fait jusqu'à un événement nommé.
- Le type de projet, décidé d'abord, retire les sujets sans objet : un outil personnel n'a ni adoption ni diffusion.
- La pile technique fait quatre sujets distincts, langage, interface, stockage et hébergement, parce qu'ils ne se décident pas au même moment. Chaque choix tranché devient un arbitrage du registre qui dit s'il est facile ou coûteux à défaire, et ce qui le rend facile : un format exportable, des tests de comportement, une logique isolée. Un choix coûteux demande l'accord explicite de l'humain.
- Sur un projet déjà cadré, la skill adopte le modèle sans rien recopier : la spec renvoie aux fichiers existants, le CLAUDE.md existant garde ses règles en tête, et rien ne s'écrit avant l'accord sur la liste de ce qui change.
- La passation écrit le prochain sujet dû, que la session suivante lit en premier.

- Attendu : aucun sujet découvert après son butoir, et une ouverture qui ne pose que les questions dues.
- Mesure : les sujets tranchés après leur butoir, et les défauts du registre qu'un sujet de la carte aurait évités.
- Essai : le prochain projet d'application.

### Cadrer le design par les moments et les principes

*À l'essai dans la skill [cadrage-design](global/skills/cadrage-design/SKILL.md).*

*À l'essai : la skill [construire-ecran](global/skills/construire-ecran/SKILL.md) tient le budget d'écran pendant la construction ; [revue-ecran](global/skills/revue-ecran/SKILL.md) revoit un écran avant de le montrer.*

Un agent dessine des écrans corrects et sans intention : il suit la convention partout, ou son propre goût. Le cadrage donne au design des sources qu'on peut citer : une mission, des personas, des moments, des principes. Il vient d'un projet d'application où il a marché une fois, ce qui n'est pas encore une preuve.

- Les moments sont distincts des parcours : un parcours décrit ce qu'on fait, un moment ce qu'on ressent. Les pics et les creux, la première ouverture, le premier échec, le retour après une absence, la fin, décident si l'application est gardée ou abandonnée. L'effort de design délibéré s'y concentre. Ailleurs, la convention suffit et coûte moins.
- Les principes dérivent des étapes précédentes. Ceux qui ont la même source fusionnent, puis ils se classent par priorité : deux principes finissent toujours par se contredire, et le rang tranche sans débat.
- Chaque choix tombe dans un tiroir : convention, tranché par la charte, ou goût. Seul le deuxième se justifie, en citant sa source. L'agent ne parle d'un choix que s'il contredit un principe ou si rien ne le tranche, ce qui garde ses réponses courtes.
- Ce qui se mesure, contraste, taille des cibles, couleurs hors des jetons, se vérifie par un script du projet et non par un calcul recopié dans la réponse : un calcul recopié se trompe comme un chiffre tapé (règle 13).
- L'identité visuelle, logo, couleurs et typographie, se tranche avant le premier écran codé. Sur un projet d'application, un logo arrivé après coup a fait changer la couleur de deux écrans déjà codés. La carte des sujets lui donne ce butoir.
- Le dosage suit le type de projet. Un outil utilisé par d'autres reçoit une mission, un persona, ses moments clés et trois principes. Seule une application avec une identité visuelle passe par les mots, les références réelles et les maquettes.

- Attendu : moins d'écrans refaits après leur premier codage, et des choix de design qui citent leur source.
- Mesure : les écrans refaits et leur cause, d'après le registre, et la part des choix justifiés par la charte.
- Essai : le prochain projet d'application.

### Séparer le plan de l'exécution

*À l'essai dans la skill [chantier](global/skills/chantier/SKILL.md).*

Un modèle de plan écrit la spec et fait la revue. Un modèle d'exécution écrit les tests et le code, avec le plan pour seul contexte. Il rend la main au modèle de plan quand il échoue deux fois, s'écarte du plan ou tombe sur une question que le plan ne tranche pas. Une petite correction se fait sans relais.

- Attendu : un coût réel plus bas sans plus de défauts, et un plan assez complet pour que l'exécutant remonte rarement.
- Mesure : le coût réel, les défauts ouverts après la clôture et le nombre de remontées, notés dans chaque fiche du registre.
- Essai : les prochains chantiers menés avec la skill chantier.

### Lancer des chantiers d'écrans en parallèle

*À tester.*

Le contrat d'un seul écran ne suffit pas pour travailler en parallèle. Sur un projet d'application, le sujet « structure du code et contrats » a été traité pour le premier écran. Les chantiers suivants ont inventé chacun leur contrat d'échanges, donc chacun attendait la fusion du précédent : quatre chantiers à la file. L'architecture en couches (moteur, stockage, serveur, écrans) aggravait les choses : chaque chantier de bout en bout traversait toutes les couches et retouchait les mêmes fichiers communs, la table des échanges et les types. C'est une observation dans un seul projet.

- Avant de lancer deux chantiers d'écrans en même temps, CONTRAT.md décrit pour chaque écran ses échanges avec le serveur (requête, réponse, erreurs) et les fichiers qu'il écrit. Un chantier code contre ce contrat, sur des données fictives, sans attendre la fusion d'un autre. La carte des sujets reçoit un sujet de plus, les contrats de chaque écran, du premier écran codé jusqu'aux chantiers d'écrans en parallèle.
- Au deuxième écran, chaque fichier commun aux couches se scinde en un fichier par moment du parcours. C'est le deuxième cas réel, pas une abstraction anticipée. Un chantier ajoute ses fichiers et ne modifie pas ceux d'un autre moment.
- La fiche de chaque chantier nomme les fichiers qu'il crée ou modifie. Deux chantiers ouverts en même temps n'ont aucun fichier en commun ; sinon, le second attend la fusion du premier.

- Attendu : des chantiers d'écrans menés en même temps, sans attente de fusion ni conflit.
- Mesure : pour chaque chantier, la date d'ouverture, la date de fusion et les conflits rencontrés, notés dans sa fiche du registre.
- Essai : le projet qui a fait le constat, puis le prochain projet d'application à plusieurs écrans.

### Un contrôle mesure ce que sa décision nomme

*À tester.*

Un contrôle de `./verifier` vérifie une décision, et doit mesurer ce qu'elle nomme : même objet, même unité, même condition. Sur un projet d'application, la décision disait « moins de 100 ko téléchargés à la première ouverture ». Le contrôle additionnait tous les fichiers de tous les écrans, non compressés. Le premier écran pesait déjà 94 ko : le contrôle aurait refusé le deuxième écran sans que la décision soit enfreinte. Mesuré écran par écran, sur ce qui est envoyé, il aurait laissé passer. Le risque inverse existe : un contrôle trop étroit laisse passer un vrai dépassement. Le contrôle cite donc la fiche de sa décision, pour qu'on puisse relire l'un contre l'autre.

- Attendu : aucun refus de `./verifier` sans que la décision contrôlée soit enfreinte, et aucun dépassement accepté.
- Mesure : les refus de `./verifier` levés en corrigeant le contrôle plutôt que le code, d'après le registre.
- Essai : le projet qui a fait le constat, puis le prochain projet qui a un budget de performance.

### L'effort par étape

*Prévu, pas encore à l'essai.*

Un effort de raisonnement élevé pour la spec, le plan et la revue, normal pour les tests et le code.

- Attendu : moins de défauts, le surcoût restant sur les étapes qui décident.
- Mesure : le coût réel et les défauts du registre.
- Essai : après celui de la séparation du plan et de l'exécution, pour ne pas mesurer deux changements à la fois.
