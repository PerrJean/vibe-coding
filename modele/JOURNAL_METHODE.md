# Journal de méthode : <projet>

Modèle vibe-coding 4.8

Le récit de la méthode, vague après vague : ce qui a été fait, les retours, les erreurs et leur correction. Une section par vague sous « Vagues », la plus récente en bas, titrée `### <AAAA-MM-JJ> — <sujet de la vague>`. Un défaut de méthode ne se corrige pas dans le projet : il s'écrit ici en constat. Le dépôt du modèle lit ce journal : un retour écrit seulement dans un message ne lui parvient pas.

Le tampon « Modèle vibe-coding X.Y » dit la version du modèle qu'a le projet : à chaque migration vers une version publiée, passe-le à cette version.

Migrations comprises à la copie : M42-1, M45-1, M46-1, M46-2, M51-1, M62-1, M68-1, M68-2, M68-3, M71-1, M71-2, M58-1, M77-1, M74-1, M69-1.

Chaque section finit par son bloc de vague, titré `#### Bloc de vague` : sept puces toujours présentes, dans cet ordre, « aucun » quand l'une est vide.

1. `Constats :`, puis une sous-puce par constat, six champs séparés par `|` : le niveau, écrit sans backticks : majeur quand il bloque (envoi ou fusion refusés, verrou, règles contradictoires, session arrêtée faute de règle), mineur sinon ; la famille ; le fait et sa mesure, avec la commande ; la cause supposée ; le correctif proposé et où il irait ; ce que le projet a fait en attendant.
2. `Fiches closes :` chacune avec son coût estimé, son coût réel et l'écart.
3. `Vérification :` la durée de chaque niveau, avec sa commande, et celle de la CI, avec son numéro.
4. `Allers-retours avec l'auteur :` par sujet, le nombre de retours sur un même point.
5. `Signaux atteints :` même commande relancée une troisième fois, coût réel au-delà du double de l'estimé, plafond atteint sans avertissement, question dont la réponse était dans un fichier du projet.
6. `Mesures pour le modèle :`, puis une sous-puce par mesure qu'une version du modèle attend du projet, quatre champs séparés par `|` : la version et le correctif mesuré, l'identifiant de l'action en tête quand la mesure en vient (`M48-1, refacto au fil des chantiers`) ; la mesure, avec la commande ; l'effet attendu ; atteint ou non.
7. `Migrations appliquées :`, puis une sous-puce par action de migration notée, trois champs séparés par `|` : l'identifiant de l'action (`M48-1`) ; `appliquée`, `adaptée` ou `écartée` ; ce qui a été fait, avec le commit, ou la raison de l'écart.

## Vagues
