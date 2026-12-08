# États de données et contenu caché

Passages repris, traduits et adaptés ; licences : `licences-tierces.md`.

## Les états à lister avant de coder (F9)

D'après `ui-states` (UXKIN, MIT, https://github.com/uxkin/agent), § 1 :

| État | Question à se poser |
|---|---|
| Première utilisation | Que voit-on avant d'avoir rien ajouté ? |
| Vide | Et si une liste n'a rien à montrer ? « Rien encore » et « aucun résultat pour ce filtre » sont deux états |
| Chargement | Que montre l'écran pendant la lecture des données, et combien de temps ? |
| Erreur | Et si la lecture ou l'enregistrement échoue ? |
| Hors ligne | Et sans réseau ? |
| Beaucoup de données | Et avec beaucoup d'éléments dans chaque liste ? |
| Valeurs très longues | Un nom très long, un nombre à six chiffres, zéro ? |

Ce que chaque état demande (même source, § 2, adapté) :
- **première utilisation et vide** : dire à quoi sert l'endroit et donner l'étape suivante en un bouton, pas
  « aucune donnée » ; un vide dû à un filtre le dit et propose de l'enlever ;
- **chargement** : garder la mise en page stable ; jamais « aucun résultat » pendant un chargement ; un composant qui
  attend (bouton qui envoie, liste qui se recharge) le montre sur place (registre/0024 du dépôt vibe-coding) ;
- **erreur** : dire en mots simples ce qui n'a pas marché, ce qu'on peut faire, et offrir l'action ; garder ce qui
  a été saisi ; jamais de code d'erreur brut ;
- **hors ligne** : dire que la connexion manque, garder visible ce qui est déjà chargé ;
- **valeurs longues** : couper un texte long en gardant un accès au texte entier ; un montant ou un chiffre clé ne se
  coupe jamais.

Chaque état se fait **apparaître pour de vrai** sur les données fictives du projet (données vides, requête échouée,
hors ligne, texte très long), puis se mesure : un état de `ecrans.json` (`etats`, avec ses clics), ou un jeu fictif
servi à part. Un état qu'on ne sait pas faire apparaître s'écrit comme tel : « non mesuré ».

## Indiquer le contenu caché (F2, F3)

D'après `better-layout` (Jakub Krehel, MIT, https://github.com/jakubkrehel/skills), « Hint at hidden content » :
- tout contenu hors de l'écran ou replié a un indice visible : l'élément suivant qui dépasse de 16 à 32 px du bord de
  défilement, ou un contrôle de dépliage ;
- une rangée qui s'arrête pile au bord du conteneur paraît complète, et personne ne la fait défiler : c'est le
  « faux plancher » de F2 ;
- un dépliant nomme ce qu'il cache : « Voir plus (6) », pas « Plus ».

Même source, « One primary action per view » (F5) : une action principale par vue ; préférer une vue courte qui
mène plus loin à une vue longue qui montre tout.
