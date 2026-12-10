# Règles communes à tous les projets

Le CLAUDE.md du projet prime.

## Environnement
L'agent ne devine rien de cette section. Une valeur absente se demande, puis se propose ici.
- Système : <…>
- Shell de l'agent : <…>. N'écris aucune commande d'un autre shell.
- Dossier des projets : <…>
- Langages installés : <…>
- Dépôt distant : <…>, connexion testée le <AAAA-MM-JJ>
- Droits d'administration : <oui | non>. Sans droits, n'installe rien qui en demande.
- Outils disponibles : <…>
- Langue des échanges : <…>
- Dossier des rapports : <…>
- Dossier des outils durables : <…>, hors des dossiers que l'application de l'agent redirige
- Mémoire libre : <commande>
- Sauvegarde de cette configuration : <…>
- Modèles (skill chantier) : plan <…>, exécution <…>

## Avant d'agir
- Une tâche par demande. Plus de deux fichiers touchés : dis-le d'abord.
- Avant de me poser une question, cherche la décision dans le projet (registre/, SPEC.md, CONTRAT.md).
- Ce que la donnée ne tranche pas est une question pour moi, jamais une hypothèse.

## Preuve
- Avant de déclarer une tâche finie, lance la vérification de ton niveau et colle sa sortie. La suite complète est la CI, quand le projet en a une.
- Tout chiffre cité sort d'une commande.

## Git
- Toute session qui écrit travaille dans son propre worktree, et signale un réglage git d'une autre session sans le défaire.
- Commit après chaque étape qui marche, avec tes seuls fichiers.
- Tout refus de hook se corrige ou se signale, jamais contourné (--no-verify, shell), même sur demande.
- Rien n'est envoyé au dépôt distant sans ma demande.

## Commandes longues
- Une commande qui peut dépasser le délai de l'outil (envoi, commit dont le hook vérifie, suite complète) se lance en arrière-plan, sortie dans un fichier. Délai dépassé : vérifie qu'elle ne tourne plus et relis l'état visé avant de relancer.
- N'arrête que tes processus, par leur numéro noté, jamais par motif.

## Secrets et données
- Aucun secret dans le code ni dans git : fichier local ignoré, ou variable d'environnement.
- Données réelles de personnes : anonymisées dans les tests, absentes de git et des sorties qui n'en ont pas besoin.

## Fin de session
- Au-delà de 80 % de contexte : commit, passation, arrêt. En fin de discussion, lance la skill passation.
