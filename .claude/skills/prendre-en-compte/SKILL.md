---
name: prendre-en-compte
description: Prendre en compte les retours d'un projet suivi par ce dépôt : lire en lecture seule ce qui a changé dans son journal de méthode, son registre, sa passation et ses idées depuis le dernier commit lu, trier constats et mesures en une fiche du registre, poser un seul questionnaire, puis marquer ce qui a été lu. À charger quand l'utilisateur dit « prends en compte projet A », « lis le projet A » ou « retours du projet A ».
---
# Prendre en compte un projet

Version 1.0

Lecture seule : rien ne s'écrit dans le projet, ni dans ses fichiers ni dans son `.git`. Les commandes se lancent à la racine de ce dépôt.

1. **Trouver le projet.** Sa lettre est une clé de la liste locale `outils/projets-lus.json` du dossier principal du dépôt, celle que `outils/lire_projets.py` lit par défaut. Liste ou lettre absente : le dire, proposer d'inscrire le projet au format de `outils/projets-lus.exemple.json`, son dossier demandé à l'utilisateur, et s'arrêter.
2. **Lire**, sans marquer : `python outils/lire_projets.py --projet <lettre>`. Noter le commit lu, à droite de `..` dans l'en-tête `# Projet <lettre> : <depuis>..<lu>`.
   - Code 2, chemins refusés : montrer les refus, proposer de corriger la liste, s'arrêter.
   - « pas de dernier commit lu » : demander la date de départ, relancer avec `--depuis-date AAAA-MM-JJ`.
   - Autre code 1 (liste, dossier ou commit introuvable) : montrer l'erreur, s'arrêter.
   - Sortie tronquée (« lignes de plus ») : relancer avec `--max-lignes` plus haut.
   - Ligne « Attention : … lecture depuis leur base commune » : le dernier commit lu n'est plus sur la branche ; le dire dans la fiche.
3. **Trier** dans une fiche `registre/NNNN-retour-projet-<lettre>-<version du modèle du projet>.md`, nature `arbitrage`, au format de la dernière fiche de tri d'un retour du registre ; numéro : le suivant libre, ou celui que la session maître a réservé. Une ligne par constat des blocs de vague, par mesure pour le modèle, et par défaut de méthode lu ailleurs (récit, « À savoir », fiche close au-delà du double de son estimé) : le point, sa mesure avec sa commande, la fiche du registre qui le couvre déjà (ouverte ou close, cherchée par `grep` dans `registre/`), la suite : chantier à réserver, fiche existante complétée, mesure inscrite au « À tester » de sa fiche, ou rien et pourquoi. Chaque échec vécu nouveau : une ligne dans `ECHECS.md`, au format des siennes. Le projet n'y est désigné que par sa lettre : ni nom, ni chemin, ni donnée de personne.
4. **Un seul questionnaire**, sur les suites à trancher : l'enjeu d'abord, en une phrase ; première option, « tout tel quel », la fiche telle qu'écrite. Reporter les réponses au `## Tranché` de la fiche, datées et attribuées à l'utilisateur.
5. **Committer** la fiche et `ECHECS.md`, puis **marquer** le seul commit lu à l'étape 2 : `python outils/lire_projets.py --projet <lettre> --jusqua <commit lu> --marquer`, avec la même option de départ (`--depuis-date`, `--depuis`) qu'à l'étape 2 s'il y en avait une. Sa sortie finit par « Dernier commit lu mis à jour ». Rendre la fiche, le nombre de constats et de mesures lu sur la ligne « Blocs de vague ajoutés », et les numéros réservés.
