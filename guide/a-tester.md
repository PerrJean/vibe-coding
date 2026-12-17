# À tester

*Pour qui : l'initié qui veut essayer une pratique pas encore éprouvée et en relever la mesure. Avant : les règles du [README](../README.md) et de [Pour aller plus loin](plus-loin.md), déjà appliquées.*

Une pratique éprouvée a marché dans au moins un projet, sa mesure relevée, et sa preuve est dans l'[annexe](annexe.md). Une pratique à tester dit ce qu'on en attend, comment on le mesure et sur quel projet elle sera essayée. Elle passe dans les règles quand un essai dans un projet a donné la mesure attendue, et pas avant : une idée qui paraît juste n'a encore rien prouvé.

## Partir de l'existant

*À tester.*

Ce qui ne te différencie pas ne se code pas : un tableau de bord, une synchronisation ou un calcul standard viennent d'un outil ou d'une bibliothèque existante. Ce qui est propre au métier se code.

- À l'interview (règle 1), une question de plus : « Quels outils de l'organisation, produits ou projets open source font déjà l'essentiel de ce besoin ? »
- Le circuit du premier jour (règle 5) part du gabarit officiel d'un framework, ou d'un projet existant, quand il y en a un. Deux réserves : vérifier la licence, et ne pas partir d'un code mal fait, dont on hérite la dette.
- On cherche d'abord une bibliothèque là où l'erreur coûte cher : découpage (SQL, HTML), protection des caractères, validation d'un format. Une dépendance se choisit sur preuves : nom exact vérifié, maintenance, adoption, failles connues, licence, dépendances ajoutées.
- En fin de projet, demande à l'agent ce qu'une bibliothèque aurait remplacé, pour le savoir au projet suivant.

La skill [chercher-l-existant](../global/skills/chercher-l-existant/SKILL.md) fait cette recherche avant de coder un composant : elle classe le besoin, banal ou propre au métier, cherche dans l'ordre (outils de l'organisation, bibliothèque standard, open source, gabarits officiels), vérifie chaque candidat avec ses sources et n'installe rien.

Première observation : l'audit d'un projet a relevé trois découpages de SQL faits à la main, et trois défauts déjà payés. C'est une observation dans un seul projet, pas encore une preuve.

- Attendu : moins de code écrit pour des besoins banals, et moins de défauts dans le découpage et la validation.
- Mesure : ce qu'une bibliothèque aurait remplacé, d'après la question de fin de projet, et les défauts du registre dans ces zones.
- Essai : le prochain projet démarré.

## Décisions irréversibles et seuils d'exposition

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

## Choisir son niveau de contrôle

*À tester.*

Trois familles d'outils, du plus rapide au plus autonome :

- un builder va vite et inclut l'hébergement, mais laisse peu de contrôle sur le code ;
- un éditeur donne le contrôle du code, et le déploiement est à ta charge ;
- un agent travaille en autonomie dans ton propre dépôt.

Quel que soit l'outil, vérifie avant de commencer que tu peux exporter ton code. Sinon, l'outil ne pourra jamais être repris.

- Attendu : aucun projet bloqué chez son fournisseur au moment de la reprise.
- Mesure : pour chaque projet, l'outil choisi et la date de l'export vérifié.
- Essai : le prochain projet démarré dans un builder.

## Ouvrir un projet par la carte des sujets

*À l'essai dans la skill [ouverture-projet](../global/skills/ouverture-projet/SKILL.md).*

Un projet numérique a une vingtaine de sujets : le besoin et les données, mais aussi l'accessibilité, la sauvegarde, le juridique, l'adoption. Les traiter tous au jour 0 alourdit l'ouverture et fait décider trop tôt. Les découvrir au fil de l'eau fait décider trop tard, quand le code a déjà choisi à ta place. La carte des sujets, `SUJETS.md`, donne à chacun deux bornes : un déclencheur, avant lequel on n'en parle pas, et un butoir, après lequel il est trop tard. Les deux sont des événements qu'on peut constater (la spec validée, le premier écran codé, le premier utilisateur autre que l'auteur), jamais « plus tard », qui n'arrive à aucune date qu'on voit.

- L'agent propose un sujet quand son déclencheur est atteint, un seul à la fois, en fin de réponse. Avant une tâche qui franchirait le butoir d'un sujet ouvert, il s'arrête. Un report se fait jusqu'à un événement nommé.
- Le type de projet, décidé d'abord, retire les sujets sans objet : un outil personnel n'a ni adoption ni diffusion.
- La pile technique fait quatre sujets distincts, langage, interface, stockage et hébergement, parce qu'ils ne se décident pas au même moment. Chaque choix tranché devient un arbitrage du registre qui dit s'il est facile ou coûteux à défaire, et ce qui le rend facile : un format exportable, des tests de comportement, une logique isolée. Un choix coûteux demande l'accord explicite de l'humain.
- Sur un projet déjà cadré, la skill adopte le modèle sans rien recopier : la spec renvoie aux fichiers existants, le CLAUDE.md existant garde ses règles en tête, et rien ne s'écrit avant l'accord sur la liste de ce qui change.
- La passation écrit le prochain sujet dû, que la session suivante lit en premier.

- Attendu : aucun sujet découvert après son butoir, et une ouverture qui ne pose que les questions dues.
- Mesure : les sujets tranchés après leur butoir, et les défauts du registre qu'un sujet de la carte aurait évités.
- Essai : le prochain projet d'application.

## Cadrer le design par les moments et les principes

*À l'essai dans la skill [cadrage-design](../global/skills/cadrage-design/SKILL.md).*

*À l'essai : la skill [construire-ecran](../global/skills/construire-ecran/SKILL.md) tient le budget d'écran pendant la construction ; [revue-ecran](../global/skills/revue-ecran/SKILL.md) revoit un écran avant de le montrer.*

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

## Séparer le plan de l'exécution

*Essai clos, pratique gardée dans la skill [chantier](../global/skills/chantier/SKILL.md).*

Un modèle de plan écrit la spec et fait la revue. Un modèle d'exécution écrit les tests et le code, avec le plan pour seul contexte. Il rend la main au modèle de plan quand il échoue deux fois, s'écarte du plan ou tombe sur une question que le plan ne tranche pas. Une petite correction se fait sans relais.

- Attendu : un coût réel plus bas sans plus de défauts, et un plan assez complet pour que l'exécutant remonte rarement.
- Mesure : le coût réel, les défauts ouverts après la clôture et le nombre de remontées, notés dans chaque fiche du registre.
- Résultat : sur un projet d'application, douze chantiers avec un modèle d'exécution moins cher, comparés à sept avec le modèle de plan seul. Environ 11 % d'économie par chantier, trois tours de revue dans les deux cas, aucune remontée. Réserve : les douze cassaient souvent le code avant la revue, les sept non, et les problèmes graves au premier tour y sont plus nombreux (4 sur 12 contre 1 sur 7), sans que l'écart soit concluant. La revue reste au modèle de plan.

## Lancer des chantiers d'écrans en parallèle

*À tester.*

Le contrat d'un seul écran ne suffit pas pour travailler en parallèle. Sur un projet d'application, le sujet « structure du code et contrats » a été traité pour le premier écran. Les chantiers suivants ont inventé chacun leur contrat d'échanges, donc chacun attendait la fusion du précédent : quatre chantiers à la file. L'architecture en couches (moteur, stockage, serveur, écrans) aggravait les choses : chaque chantier de bout en bout traversait toutes les couches et retouchait les mêmes fichiers communs, la table des échanges et les types. C'est une observation dans un seul projet.

- Avant de lancer deux chantiers d'écrans en même temps, CONTRAT.md décrit pour chaque écran ses échanges avec le serveur (requête, réponse, erreurs) et les fichiers qu'il écrit. Un chantier code contre ce contrat, sur des données fictives, sans attendre la fusion d'un autre. La carte des sujets reçoit un sujet de plus, les contrats de chaque écran, du premier écran codé jusqu'aux chantiers d'écrans en parallèle.
- Au deuxième écran, chaque fichier commun aux couches se scinde en un fichier par moment du parcours. C'est le deuxième cas réel, pas une abstraction anticipée. Un chantier ajoute ses fichiers et ne modifie pas ceux d'un autre moment.
- La fiche de chaque chantier nomme les fichiers qu'il crée ou modifie. Deux chantiers ouverts en même temps n'ont aucun fichier en commun ; sinon, le second attend la fusion du premier.

- Attendu : des chantiers d'écrans menés en même temps, sans attente de fusion ni conflit.
- Mesure : pour chaque chantier, la date d'ouverture, la date de fusion et les conflits rencontrés, notés dans sa fiche du registre.
- Essai : le projet qui a fait le constat, puis le prochain projet d'application à plusieurs écrans.

## Un port et un dossier temporaire par session

*À tester.*

Le worktree sépare les fichiers suivis de deux sessions, pas ce qu'elles prennent hors de git : un port réseau, un dossier temporaire. Deux sessions qui lancent le même serveur de développement sur le même port, ou des tests qui écrivent dans le même dossier temporaire, se gênent sans que l'une le sache. Aucun incident de ce genre n'est encore relevé : c'est une hypothèse, tirée du travail en parallèle prévu d'emblée.

- Chaque session lance ses serveurs sur un port à elle : le port 0, que le système choisit libre, ou un port lu dans une variable d'environnement de la session, jamais un port écrit en dur dans un test.
- Les tests écrivent dans un dossier temporaire créé pour eux (`tempfile.mkdtemp`, `mktemp -d`, le dossier temporaire que fournit le lanceur de tests), jamais dans un chemin fixe partagé par les sessions.

- Attendu : aucun échec de lancement ni de test dû à un port occupé ou à un fichier écrit par une autre session.
- Mesure : ces échecs, notés en constats au journal de méthode, avec la vague où ils sont arrivés.
- Essai : la prochaine vague où deux sessions lancent un serveur ou des tests qui écrivent sur le disque.

## L'effort par étape

*Prévu, pas encore à l'essai.*

Un effort de raisonnement élevé pour la spec, le plan et la revue, normal pour les tests et le code.

- Attendu : moins de défauts, le surcoût restant sur les étapes qui décident.
- Mesure : le coût réel et les défauts du registre.
- Essai : après celui de la séparation du plan et de l'exécution, pour ne pas mesurer deux changements à la fois.
