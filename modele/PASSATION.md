# Passation

Modèle vibe-coding 4.7

Quand une session maître coordonne, elle seule écrit ce fichier : une session à part met son reste dans sa fiche du registre et le résume dans son message « prêt ». Sinon, une section par session, la plus récente en bas. Chaque session remplace sa seule section ; la section d'une branche fusionnée se retire, son contenu vit dans la fiche et le commit. La session suivante lit ce fichier et le dernier commit, rien d'autre sans raison.

## À décider
- <Question en attente, avec le fichier du registre. Tenue par la seule session maître quand il y en a une.>

## <AAAA-MM-JJ HH:MM> — <sujet de la session>
- Fait : <commits (hash court + fiche) ; ./verifier : sortie résumée collée, pas recopiée de mémoire>
- Main rendue : <session maître en fin de vague : principale à <hash court>, CI <numéro> en cours>
- Mesures : <session maître en fin de vague : `<fiche> <mesure> : <valeur> (<commande>)`, ou « non relevée, <raison> »>
- Reste : <par fiche du registre, avec son statut>
- Décisions de l'humain : <date, citation courte, où elle est inscrite>
- À savoir : <piège rencontré, commande qui échoue, donnée surprenante>
- Réglages touchés : <configuration git, hooks, environnement modifiés, ou « aucun »>
- Prochaine commande : <une ligne exacte, assez précise pour être lancée telle quelle>
