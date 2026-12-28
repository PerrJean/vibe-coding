# La tour de contrôle des projets

*Pour qui : qui mène plusieurs projets avec le modèle et veut que la méthode s'améliore de l'un à l'autre. Avant : [l'outillage](outillage.md) installé et un premier projet ouvert.*

Une amélioration de méthode se rentabilise souvent au deuxième ou au troisième projet. Ce dépôt joue donc deux rôles : il fournit le modèle, et il lit ce que les projets en apprennent. Cette page dit qui possède quoi, et comment un constat fait l'aller-retour entre un projet et ce dépôt, sans que l'auteur recopie rien à la main.

## Qui possède quoi

| Ce dépôt possède | Un projet possède |
| --- | --- |
| **La méthode** : les règles des `CLAUDE.md`, les skills, les gabarits du modèle. | **Son produit** : son code, sa spec, son contrat, ses données, son registre de décisions. |
| **L'outillage** : le vérifieur, les crochets, la CI et les scripts du modèle, l'installateur. | **Ses constats** : son journal de méthode, `JOURNAL_METHODE.md`, et le bloc de vague qui finit chaque section. |
| **Les versions** : le [CHANGELOG](../CHANGELOG.md) et la [migration](migration.md). | |
| **La lecture des projets** : une liste locale au poste, jamais publiée, qui associe à chaque lettre (projet A, B…) son dossier, les fichiers lisibles et le dernier commit lu. | |

Chacun reste chez soi. Ce dépôt lit les projets en lecture seule, sans jamais y écrire ni ouvrir ce que leur `CLAUDE.md`, leurs `.claude/rules/` ou leurs réglages interdisent. Aucun projet n'écrit ici. Un projet ne garde pas de règle de méthode à lui : un défaut vu chez lui s'écrit en constat, et le correctif vient d'ici, où l'on voit l'ensemble des règles et leurs doublons ([discipline des règles](../DISCIPLINE-DES-REGLES.md)).

## Le contrat d'échange

Six temps, toujours les mêmes :

1. **Constat.** Le projet écrit le défaut de méthode dans le bloc de vague de son journal : une ligne de six champs, du niveau au contournement (voir [l'outillage](outillage.md#le-journal-de-méthode-et-son-bloc-de-vague)). Majeur quand il bloque, mineur sinon. Un constat écrit seulement dans un message ne parvient pas à ce dépôt.
2. **Fiche.** Ce dépôt lit le journal et trie chaque constat : un correctif, un renvoi à une fiche existante, ou un refus motivé. Un constat majeur se traite avant la vague suivante du projet qui l'a remonté.
3. **Version.** Le correctif paraît dans une version du modèle. Le CHANGELOG cite le constat qui l'a fait naître, le projet désigné par sa lettre.
4. **Relais.** Les skills et les hooks suivent par le `git pull` du dépôt. Les fichiers copiés dans le projet, et les actions qui n'en touchent aucun, suivent par la [migration](migration.md), qu'une session du projet applique : chaque action y porte un identifiant (`M48-1`), que le projet note dans son journal, puce « Migrations appliquées » du bloc de vague. Au démarrage de chaque session du projet, le hook `maj-main.py` lui dit les actions qu'il n'a pas notées.
5. **Mesure.** Chaque correctif dit l'effet attendu et comment le mesurer. Le projet le mesure à sa vague suivante.
6. **Retour.** La mesure revient par le même journal, sous la puce « Mesures pour le modèle » du bloc de vague, l'identifiant de son action en tête. Un correctif sans effet mesuré se revoit.

## Repris et reste

La lecture d'un projet s'arrête à un commit, qu'elle marque comme le dernier lu. Tout ce qui le précède a été lu et trié : chaque constat et chaque mesure a sa ligne dans une fiche de tri, avec sa suite (fiche, renvoi, ou rien, et pourquoi). Reste ce que la lecture suivante rendra. Le projet n'a rien à tenir de son côté : il voit ce qui a été repris dans le CHANGELOG de la version vers laquelle il migre.

## Prendre en compte un projet

Dans une session de ce dépôt, dire : « prends en compte projet A ». La skill du dépôt [prendre-en-compte](../.claude/skills/prendre-en-compte/SKILL.md) :

1. trouve le projet dans la liste locale ;
2. lit ce qui a changé depuis le dernier commit lu (journal, registre, passation, idées), sans rien marquer ;
3. trie les constats et les mesures en une fiche de tri, avec une table des actions de migration dues à la version du projet : chacune notée ou non, sa mesure revenue ou non ; et inscrit chaque échec vécu nouveau au [registre des échecs](../ECHECS.md) ;
4. pose un seul questionnaire, l'enjeu d'abord, « tout tel quel » en premier ;
5. une fois la fiche committée, marque comme lu le commit qu'elle a lu, pas ceux arrivés depuis.

Au démarrage de chaque session de ce dépôt, le hook `maj-main.py` dit, par projet de la liste, combien de commits n'ont pas été lus : c'est le moment de dire « prends en compte projet A ». Rien n'est marqué.

Un projet absent de la liste s'y inscrit une fois par poste : à son ouverture (la skill ouverture-projet le propose), ou plus tard, par `python outils/inscrire_projet.py <dossier> --depuis-date AAAA-MM-JJ`, qui crée la liste si elle manque.

## Avant tout outil, l'existant

Un outil, un script, un crochet ou une skill s'écrit après avoir cherché ce qui existe : ce que le projet a déjà, la bibliothèque standard, les projets open source, la documentation officielle de l'outil et les pratiques reconnues de la communauté. La skill [chercher-l-existant](../global/skills/chercher-l-existant/SKILL.md) fait cette recherche, dans ce dépôt comme dans un projet, et son tableau va dans la fiche du chantier.

## Ce que la tour ne fait pas

Pas d'indicateur d'efficience, ni de revue planifiée des projets : la lecture se fait quand l'auteur la demande. La révision mensuelle des règles reste celle de la [discipline des règles](../DISCIPLINE-DES-REGLES.md).
