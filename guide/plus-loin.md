# Pour aller plus loin

*Pour qui : l'initié dont le projet dépasse quelques semaines, quelques milliers de lignes, ou doit être repris. Avant : les quatorze règles et le jour 0 du [README](../README.md).*

Les termes techniques sont définis dans le [lexique](lexique.md), les chiffres cités dans l'[annexe](annexe.md).

## A. La forme du code

Cinq principes d'architecture, issus de la pratique des développeurs :

- **Responsabilité unique.** Un fichier ou une fonction a une seule raison de changer. On sépare la récupération des données, les calculs et l'affichage.
- **Le métier au centre.** Les règles métier ne dépendent ni de la base, ni de l'API, ni de l'interface.
- **Les outils passés en paramètre.** Le code reçoit sa connexion, son client d'API et son horloge au lieu de les fabriquer. C'est ce qui permet de tester sans la vraie base et à date fixée.
- **Le plus simple qui marche (KISS, YAGNI).** Rien pour un besoin hypothétique.
- **Le vocabulaire du métier.** Les noms dans le code sont ceux du glossaire. Un mot absent du glossaire est une question à poser.

Un principe ne se vérifie pas, une limite chiffrée si. Les plafonds qui suivent ne sont donc pas des objectifs en soi : ce sont des détecteurs. Un fichier ou une fonction qui dépasse signale presque toujours un principe non respecté, le plus souvent la responsabilité unique. Quand un plafond saute, on ne se contente pas de couper : on cherche quel principe a lâché, et c'est lui qu'on corrige. Trois plafonds, contrôlés automatiquement avant chaque commit par le [modèle](../modele/) :

- **Un fichier de code plafonne à 500 lignes, 800 en limite dure, quel que soit son langage.** HTML et JavaScript compris : dans un projet audité, une page de 2 612 lignes échappait à la règle parce qu'elle ne visait que le Python. Le fichier qui dépasse se scinde dans le chantier qui l'a fait dépasser, selon ses responsabilités (données, calculs, affichage), pas en tranches de 500 lignes.
- **Une fonction de plus de 80 lignes pose question.** Exceptions légitimes : une table de données littérale, un gabarit de rendu. Non négociable : la ligne de commande lit les arguments et appelle une fonction, elle n'orchestre pas.
- **Les règles valent pour tout le dépôt**, pas seulement pour le dossier principal. Dans les projets audités, la duplication se concentrait dans les scripts annexes : 16 % de lignes copiées dans des scripts d'images, une requête SQL recopiée entre deux fichiers.

Deux règles d'organisation :

- **Un artefact, un lecteur.** Un tableau de bord ou un rapport se découpe par question posée et par personne qui la pose, pas par taille.
- **Si le projet a une interface, il part d'un design system**, celui de l'organisation si possible. Chaque décision y porte sa raison, et un contrôle refuse une couleur ou un composant hors catalogue.

Et une règle d'économie : **avant d'écrire une fonction utilitaire, chercher si une bibliothèque le fait déjà.** Générer du HTML par concaténation de chaînes, par exemple, se remplace par un moteur de gabarits. À tester : où chercher d'abord, et sur quelles preuves choisir une dépendance ([partir de l'existant](a-tester.md#partir-de-lexistant)).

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
- **Un contrôle mesure ce que nomme sa décision** : même objet, même unité, même condition, et il cite la fiche de sa décision. Sur un projet d'application, la décision disait « moins de 100 ko téléchargés à la première ouverture », et le contrôle additionnait tous les fichiers de tous les écrans, non compressés : il aurait refusé le deuxième écran sans que la décision soit enfreinte. Le risque inverse existe, un contrôle trop étroit qui laisse passer un vrai dépassement ; la fiche citée permet de relire l'un contre l'autre.
- **Un contrôle mesuré en pixels fait foi sur le poste, pas en CI.** La machine de CI n'a ni les mêmes polices ni la même taille d'écran : un test de mise en page ou de capture y avertit sans bloquer, et bloque sur le poste. Le modèle range ces tests dans `tests/pixels.txt`, qui ne vaut que pour les tests que lance `./verifier` ; un test lancé par un autre outil, comme un parcours de navigateur, lit la variable `CI`, que les services de CI définissent, et n'y bloque pas. Un tel test mesure les boîtes que fixe la CSS, jamais la hauteur des lettres : sur un projet, une police non embarquée faisait échouer la CI, qui en prenait une de secours.
- **Un contrôle se range selon sa durée** : quelques secondes au commit, une dizaine de minutes à la fusion, la liste complète à l'envoi. Un contrôle trop long à un moment fréquent finit désactivé.
- À tester : ce qui se décide dès le jour 0, et la revue de sécurité à chaque seuil d'exposition ([décisions irréversibles et seuils d'exposition](a-tester.md#décisions-irréversibles-et-seuils-dexposition)).
- **L'agent travaille avec les droits minimum.** Lecture seule par défaut, écriture seulement à l'étape qui l'exige, jamais d'abord en production.
- **Les données personnelles, dès que le projet manipule des données réelles de personnes.** Structure réelle mais valeurs anonymisées dans les tests, rien dans git, rien dans les fichiers produits qui ne soit nécessaire. La taille du projet ne change rien : un prototype qui exporte des personnes est concerné.
- **Un audit qualité à intervalles réguliers**, avec un prompt fixe et en lecture seule : composition du dépôt, taille, complexité, duplication, code mort, survie du code. Le premier projet audité aurait dû s'arrêter bien plus tôt : ses signaux étaient mesurables. La skill [audit-qualite](../global/skills/audit-qualite/SKILL.md) le fait.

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
- **Elle fixe le nombre de sessions qui codent d'après la mémoire libre**, relevée au lancement. Une session qui ne fait que lire ou écrire du texte ne compte pas. Sur un portable de moins de 8 Go, huit sessions ont saturé la mémoire et fortement ralenti les fusions (chiffres en [annexe](annexe.md)). Le seuil chiffré viendra d'une mesure faite sur une vague.
- **Elle réserve les numéros du registre** dans la consigne de chaque session. Sans cela, trois sessions allaient prendre le même numéro de fiche.
- **Elle dit à chaque session quels fichiers touchent les autres, et l'ordre de fusion.** Le code commun et les documents comptent autant que les écrans : deux chantiers ont ajouté chacun une ligne au même endroit d'une fonction partagée. Un essai de fusion joué trop tôt ne le voit pas ; elle le rejoue sur les derniers commits à chaque « prêt ». À l'essai.
- **Ses messages distinguent le fait de l'intention, et la mesure de l'hypothèse** : « lancée » ou « pas lancée », « mesuré » ou « supposé ». Une fusion annoncée mais pas lancée a laissé deux sessions s'attendre l'une l'autre. À l'essai.
- **Elle publie ses propres documents** (passation, idées, journal) : à chaque lot de fusions dans un dépôt public, une fois par vague dans un dépôt privé, pour ménager son quota de CI. Gardés sur sa branche, ils ont coûté une vingtaine de minutes d'attente à la relève. À l'essai.
- **Elle prépare les absences.** Avant de partir, l'humain valide une file de tâches, et la session maître lance d'avance les sessions de la file : si l'outil refuse de lancer une session depuis un tour qu'aucun humain n'a écrit, comme Claude Code dans l'application de bureau, aucune ne démarre en son absence. Pendant l'absence, rien d'irréversible. Pour un choix visible, l'option la plus facile à défaire, notée « à confirmer ».
- **Elle lance elle-même les sessions d'une vague, depuis un tour écrit par l'humain.** Une session lancée sur le message d'une autre session ne peut pas en lancer une à son tour : c'est le cas de Claude Code dans l'application de bureau, constaté le 2026-12-07. Une session à part qui a besoin d'une session de plus le demande à la session maître.
- **Elle tient seule la section « À décider »**, en tête de la passation. Y entrent les questions qui peuvent attendre, remises avec « prêt » : l'humain les tranche en une séance, par un questionnaire en fin de vague. Sans cette boîte unique, les choix faits en son absence se dispersent. Une question qui bloque une session à part, ou son questionnaire de départ, se pose dans cette session ; la session maître y renvoie par un lien, sans la reposer : la même question arrivait deux fois. À l'essai.
- **Elle seule fusionne**, une branche à la fois, après avoir relu son diff : un « prêt » est un rapport, pas une preuve.
- **Elle fusionne une branche dans la branche principale dès qu'elle est prête, sans attendre les autres chantiers, deux branches sur les mêmes fichiers dans l'ordre de leur dépendance.** Pas de branche de vague qui attendrait la fin de toutes les sessions : chaque branche passe par la voie normale (CI verte, fusion sans avance rapide). Une fusion tôt se relit en petit, libère la session à part, qui peut être archivée, donne aux sessions suivantes une base à jour, et ôte à l'humain la question « tout fusionner maintenant, ou attendre ? ». Quand deux branches ouvertes touchent les mêmes fichiers, elle fusionne d'abord celle dont l'autre dépend. Elle compare les fichiers des branches (`git diff --stat`), pas les intitulés des tâches.
- **Elle ne fait pas réintégrer la branche principale après chaque fusion.** Deux branches vertes chacune peuvent casser une fois réunies, même sans fichier commun. Redemander une intégration et une CI à toutes les branches ouvertes le voit, mais coûte une vérification par branche et par fusion. Quand la principale a avancé, une seule branche est concernée, celle dont c'est le tour d'être fusionnée. Dépôt privé ou sans CI : le résultat de la fusion se teste sur le poste, avant son commit. Dépôt public, où la CI est gratuite et souvent plus rapide que le poste : la branche intègre la principale, repart, et la fusion attend sa CI verte, sans autre fusion entre-temps. Un conflit ou un test rouge annule la fusion, et la branche concernée, elle seule, intègre, corrige et renvoie. Règle à l'essai.
- **Elle tient les pièces communes que toutes les sessions alimentent**, comme le journal des changements : chaque session à part met ses lignes dans son rapport, et la session maître les reporte à la fusion.
- **Elle finit par une passation de vague « main rendue »** : la branche principale poussée, et le numéro de la CI en cours. Elle n'attend pas le résultat, qui prend quelques minutes et reste visible de tous. La session maître suivante lit d'abord ce résultat, et répare un rouge avant toute fusion. Une passation écrite avant une CI rouge, sans le dire, a fait découvrir la panne en route à la vague suivante.

La consigne de chaque session à part :

- **Elle ne s'adresse à la session maître que pour « prêt », une question qui peut attendre (avec « prêt »), un blocage, une pièce commune ou un fichier hors de la liste reçue.** Avec un outil où chaque message réveille la session maître, comme Claude Code dans l'application de bureau, elle relit alors tout son contexte : c'est sa plus grosse dépense, et elle ne se voit pas.
- **Son brief nomme les pièces communes qu'elle touchera probablement, avec l'accord déjà donné.** Une pièce commune, comme le journal des changements ou le fichier de règles, ne se touche qu'avec l'accord de la session maître. Sans accord prévu, la session revient le demander pour une évidence.
- **Son brief nomme les sessions sœurs dont elle dépend, et la question à leur poser en premier.** Elle apprend d'abord ce qui conditionne son travail, au lieu de le découvrir à la fusion.
- **Elle ne fusionne pas.** Finie et relue, elle intègre une fois la branche principale dans sa branche, rejoue la vérification, envoie, attend la CI verte et dit « prêt ». Dans un dépôt public, elle recommence si la principale a avancé quand vient son tour d'être fusionnée. Deux sessions qui fusionnent chacune leur chantier finissent par croiser leurs fusions.

Ce qu'on attend de ces règles, relevé à chaque passation de vague : aucun lancement prévu refusé, aucun numéro en double, moins de cinq messages par session à part (seuil à mesurer), aucune question posée deux fois, celles de « À décider » tranchées en une séance, aucune fusion sur une branche principale rouge. Une mesure qui manque sa cible remet la règle en question.

## E. La mesure et les arrêts

- **Un chantier s'inscrit avec son coût estimé et se clôt avec son coût réel.** Six champs : statut, coût estimé, coût réel, nature (chantier, défaut, arbitrage), étape, modèle. Le statut est explicite (ouvert, en cours, interrompu, gelé, clos, écarté, remplacé), jamais déduit. Le coût réel se relève dans les compteurs de l'outil, jamais déclaré par l'agent.
- **On recalibre l'estimation tous les 30 points.**
- **On traite par lot borné**, et chaque exécution affiche le nombre d'éléments traités, sa durée et les lignes modifiées, avec un plafond par lot. La taille du code ne dit rien de la durée.
- **L'outil qui sert à faire l'outil a un budget**, plafonné à 15 %.
- **Tous les 30 points clos, cinq chiffres et un arrêt possible** : ratio réel sur estimé (seuil 2), part de défauts (seuil 30 %), taille du plus gros fichier (toute croissance continue), durée de l'exécution la plus lente, et part de lignes supprimées par ligne ajoutée. Ce dernier chiffre est le signal d'accumulation : dans le premier projet audité, on supprimait 0,23 ligne par ligne ajoutée.
- **Une skill se juge sur les erreurs évitées, pas sur les tokens.** On compare le coût réel et le nombre de corrections humaines sur cinq chantiers avant et cinq après.

## F. Les outils et l'environnement

- **L'environnement se règle au jour 0.** Connexion au dépôt distant, shell, droits d'installation : ce qui manque arrête la dernière étape d'une session réussie, pas la première. La skill [verification-prealable](../global/skills/verification-prealable/SKILL.md) le contrôle avant une passe longue.
- **Sous Windows**, un shell Linux (WSL2) évite la plupart des commandes qui échouent. À défaut, déclarer le shell dans le fichier de règles global pour que l'agent n'écrive pas de syntaxe incompatible. Si l'agent tourne dans une application empaquetée (installée depuis le Microsoft Store, par exemple), ses écritures dans AppData peuvent être redirigées vers le cache de l'application : des outils installés là deviennent invisibles ou disparaissent. Installe les outils durables dans le dossier personnel, hors d'AppData, et vérifie au jour 0 où ils sont réellement installés.
- **Les outils Python de base** : uv pour les environnements, ruff pour le format et les erreurs simples, pre-commit pour les contrôles, un vérificateur de types. Aucun ne demande de droits d'administration.
- **Un fichier .gitattributes** fixe les fins de ligne une fois pour toutes.
- **Une intégration continue** relance la commande de vérification à chaque envoi.
- À tester : builder, éditeur ou agent, et l'export du code vérifié avant de commencer ([choisir son niveau de contrôle](a-tester.md#choisir-son-niveau-de-contrôle)).
- **L'agent voit l'app qu'il construit.** Pour une app à écrans, le projet déclare comment se lancent ses serveurs locaux, par exemple les maquettes et l'app sur données fictives, pour que l'agent ouvre les écrans et les vérifie lui-même. Avec Claude Code, c'est le fichier `.claude/launch.json` : une entrée par serveur, avec sa commande et son port. Chaque projet écrit les siens : le modèle n'en fournit pas.
- **Côté agent** : les skills pour les enchaînements répétés, les hooks pour les contrôles, les worktrees pour le parallèle, les environnements distants pour les passes longues, le bac à sable et le mode automatique pour les passes sans surveillance.
- **Le langage se choisit d'après la destination de l'outil** : celui de l'équipe qui le reprendra, ou à défaut le plus adapté au problème.
