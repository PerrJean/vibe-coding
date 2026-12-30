# 0090 — Retour du projet B sur la 4.7 : première lecture du journal et migration

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `global` | `clos 2026-12-30` | | | `claude-opus-5-6` |

Premier relevé du journal du projet B, inscrit à la liste locale le 2026-12-30 ; ses retours précédents, du 2026-12-04, étaient
venus par message (registre/0009). Lu le même jour par la skill de dépôt prendre-en-compte : `python outils/lire_projets.py
--projet B`, de `0f143ad` à `756a5b4`, 3 commits, sans ligne « Attention ». Blocs de vague ajoutés : 1 ; constats : mineur 9 ;
mesures pour le modèle : 0. Seul le journal a été lu : le registre et la passation du projet portent des noms. Sauf mention, une
mesure vient du journal du projet.

Le projet B est un projet web à dépôt privé, sans CI. Il suit la méthode sans avoir copié le modèle : vérifieur et crochets
propres. Son journal reste au tampon 4.7, deux actions de la 4.8 étant remises à plus tard.

## Tri

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| Le guide de migration commence à « De 4.3 à 4.4 », le projet partait de 4.1 | `grep -n '^## ' guide/migration.md` ; au CHANGELOG, la 4.2 ne touche pas `modele/`, la 4.3 y ajoute la CI | aucune | rien : premier cas, réponse trouvée au CHANGELOG ; aucun des projets A, B, D et E n'est plus sous la 4.7 |
| `modele/` porte le tampon 4.8 et contient déjà la section à paraître ; aucune étiquette ne marque une version | 21 fichiers diffèrent (`git diff --stat 2ae2059 HEAD -- modele`) ; `git tag` : vide | aucune | E-134 ; étiquette `v4.8` sur `2ae2059`, une par version (Tranché) |
| `--branche chantier/<id>` ne suffit pas pour recompter les cinq derniers chantiers clos | 1 sur 5 a des lignes sur sa branche, 3 menés dans une même session | 0034 : un chantier par session à part ; la convention donne les bornes et la marque `Mesure : partielle (session maître)` | rien : c'est ce que le projet a fait |
| L'unité de `cout_reel` change, sans consigne pour les forfaits ni pour l'écart médian | nouveau sur ancien : de 1,3 à 3,6, médiane 2,2 ; au projet E, 2,4 sur un cas (0088) | 0034 : le guide demande le recomptage, pas la conversion des forfaits | rien au guide : deux projets touchés, et tous deux l'ont passé. Le remède du projet B, convertir par la médiane des cinq rapports, est noté ici |
| Le vérifieur complet passe du premier coup dans un worktree neuf | 719 s, 196 fichiers de tests | E-131 : cas contraire au projet E | rien : la cause d'E-131 est bien propre au projet E |
| La suite complète se joue à la fusion, puis à l'envoi, sur le même contenu | 719 s la liste, 444 s en deux parts | 0009, Aa : une liste des arbres déjà verts, jamais écrite au modèle, où la CI juge la suite | rien au modèle ; au projet B, retenir l'arbre déjà vert dans son crochet d'envoi (Tranché) |
| Plusieurs listes complètes en même temps s'allongent | déjà relevé : 18,6 minutes au lieu de 7 (0009, Ab) | 0018 : verrou du poste ; 0082 : la table des services le propose aux projets sans copie | rien : inscrit à la passation du projet |
| Des tests existants figent ce que le chantier change | retour du 2026-12-04 | 0009, B4, appliqué par 0012 : skill chantier, étape 5 | rien : fait |
| Un nouveau test rattaché à 125 lignes de la table | retour du 2026-12-04 | 0009, B5, appliqué par 0012 : skill chantier, étapes 5 et 7 | rien : fait |

Signal du bloc : passation à 33 409 octets pour un plafond de 25 000 au modèle, sans avertissement, le projet n'ayant pas ce
contrôle. Rien au modèle : le projet l'a ramenée sous 12 000 octets.

## Mesure de 0082

Troisième migration d'un projet sans copie, de 4.1 à 4.8 : **469 milliers de tokens** pour 500 estimés, fusion et envoi non
comptés, contre 246 au projet E et 814 au projet D. Pas à périmètre égal : le projet B a aussi recompté cinq chantiers, converti
ses forfaits et ajouté un délai à son vérifieur. Le journal ne signale aucune action classée à la main ; il ne le mesure pas.

## Actions de migration

Section « Migrations » : 22 dues, 17 non notées, 2 mesures non revenues.

| Action | Statut lu | Mesure | Suite |
|---|---|---|---|
| `M60-1` | non notée | sans objet | rien : rappelée au démarrage, due après `M42-1` |
| `M62-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M68-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M68-2` | non notée | sans objet | rien : rappelée au démarrage |
| `M68-3` | non notée | sans objet | rien : rappelée au démarrage |
| `M54-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M71-1` | non notée | non revenue | rien : rappelée au démarrage ; la mesure porte sur la CI, que le projet n'a pas |
| `M71-2` | non notée | sans objet | rien : rappelée au démarrage |
| `M58-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M77-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M72-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M73-1` | non notée | non revenue | attendue, comme au projet E (0086, 0088) |
| `M79-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M74-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M69-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M42-1` | non notée | sans objet | rien : remise au prochain chantier de code, rappelée au démarrage |
| `M45-1` | adaptée | sans objet | rien |
| `M46-1` | appliquée | sans objet | rien |
| `M46-2` | appliquée | sans objet | rien |
| `M48-1` | appliquée | sans objet | rien |
| `M49-1` | non notée | sans objet | rien : attend `M42-1` |
| `M51-1` | appliquée | sans objet | rien |

## Étiquettes de version

- Gain espéré : une recherche de commit et une copie fausse évitées à chaque migration d'un projet sans copie. Coût : une
  commande, une phrase au guide, une ligne de script.
- Pas de règle écrite : `outils/estampiller_modele.py`, déjà relancé à chaque version, rappelle la commande.

## Tranché

2026-12-30, l'auteur du dépôt, au questionnaire de cette fiche, « Question par question » :

- lecture du projet B : « Journal seul ». Son entrée de la liste locale ne porte plus que le journal ; aucun nom de personne ni
  d'organisation n'en est repris ;
- étiquettes de version : « Oui » ;
- double suite : « Dans » le projet B, rien au modèle.
