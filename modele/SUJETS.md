# Sujets : <projet>

Modèle vibe-coding 4.8

Type de projet : <outil personnel | outil utilisé par d'autres | app avec identité visuelle>

Une ligne par sujet. Déclencheur : pas avant cet événement. Butoir : pas après.
États : `ouvert`, `reporté jusqu'à <événement>`, `tranché`, `sans objet`.
Ce fichier ne garde que l'état et le lien. Les réponses vont dans la section « Tranché » de la fiche du registre que nomme la colonne « où ».
Un choix technique tranché (langage, interface, stockage, hébergement) est une fiche de nature `arbitrage`, avec la ligne `Réversibilité : facile | coûteuse` et ce qui la rend facile (format exportable, tests de comportement, logique isolée). Un choix coûteux à défaire attend l'accord explicite de l'utilisateur.

## Événements atteints

Un événement par ligne, daté, ajouté le jour où il se produit.

- ouverture : <AAAA-MM-JJ>

Événements reconnus, dans leur ordre habituel : ouverture, destination connue, SPEC validée, modèle de données esquissé, parcours écrit, première donnée réelle lue, premier fichier de code, première fusion, premier écran codé, premières sessions parallèles, mise en usage, premier utilisateur autre que l'auteur, mise en ligne.

## Carte

| sujet | déclencheur | butoir | état | où |
|---|---|---|---|---|
| besoin (premier incrément utilisable compris) | ouverture | SPEC validée | ouvert | |
| données (champs écartés, copies et leurs traces compris) | ouverture | SPEC validée | ouvert | |
| vocabulaire | ouverture | premier fichier de code | ouvert | |
| tests | ouverture | premier fichier de code | ouvert | |
| dépôt distant et CI | premier fichier de code | première fusion | ouvert | |
| langage | destination connue | premier fichier de code | ouvert | |
| structure du code et contrats (blocs de l'app, chemin d'une donnée, échanges entre écrans et serveur, contrat d'entrée essayé sur une vraie source) | SPEC validée | premier fichier de code | ouvert | |
| interface : web, PWA ou native | parcours écrit | premier écran codé | ouvert | |
| stockage | modèle de données esquissé | première donnée réelle lue | ouvert | |
| règles métier | première donnée réelle lue | mise en usage | ouvert | |
| parcours | SPEC validée | premier écran codé | ouvert | |
| moments de vie et moments clés (pics et creux) | SPEC validée | premier écran codé | ouvert | |
| UI et émotion | SPEC validée | premier écran codé | ouvert | |
| identité visuelle (logo, couleurs, typographie) | SPEC validée | premier écran codé | ouvert | |
| accessibilité | SPEC validée | premier écran codé | ouvert | |
| mesure du succès | SPEC validée | mise en usage | ouvert | |
| arrivée des données | première donnée réelle lue | mise en usage | ouvert | |
| volumétrie | première donnée réelle lue | mise en usage | ouvert | |
| sauvegarde | première donnée réelle lue | mise en usage | ouvert | |
| journaux et alertes | premier fichier de code | mise en usage | ouvert | |
| méthode revue avant le parallèle (vérification, crochets, CI ; écarts en constats au journal de méthode) | premier fichier de code | premières sessions parallèles | ouvert | |
| sécurité | SPEC validée | premier utilisateur autre que l'auteur | ouvert | |
| juridique | SPEC validée | premier utilisateur autre que l'auteur | ouvert | |
| adoption | premier écran codé | premier utilisateur autre que l'auteur | ouvert | |
| maintenance | mise en usage | premier utilisateur autre que l'auteur | ouvert | |
| hébergement | SPEC validée | mise en ligne | ouvert | |
| coûts | SPEC validée | mise en ligne | ouvert | |
| diffusion | mise en usage | mise en ligne | ouvert | |
