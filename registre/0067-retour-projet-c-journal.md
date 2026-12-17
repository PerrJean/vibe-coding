# 0067 — Retour du projet C : premier bloc de journal, huit constats

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `global` | `clos 2026-12-17` | | | `claude-opus-5-5` |

Suite de registre/0064. Lu le 2026-12-17 par la skill de dépôt prendre-en-compte :
`python outils/lire_projets.py --projet C`, de `ffce214` à `72b523d`, 1 commit. Blocs de vague ajoutés :
1 ; constats : 8 mineurs ; mesures pour le modèle : 0.

Bloc écrit avec la skill passation 4.11 (registre/0065), à la demande de l'auteur : il montre que la
règle produit un retour utile, pas qu'elle se déclenche seule. La mesure de 0065 reste à relever.

## Tri

| Constat | Mesure (commande) | Fiche qui le couvre | Suite |
|---|---|---|---|
| La CI du modèle n'installe Node que si `package.json` existe ; un projet en `.mjs` sans dépendance n'en a pas | `grep -n hashFiles modele/.github/workflows/verifier.yml` : lignes 35 et 72 | aucune | chantier 0068 ; E-97 |
| « aucun test à son nom », jusqu'à 14 fois en un passage, pour des modules testés dans des fichiers communs | `tests_modules` de `modele/verifier` : le test se cherche par le nom du module. Plus grave que dit : un tel module modifié n'est testé ni en rapide ni à l'envoi, seulement à la fusion et en CI | aucune | chantier 0068 ; E-97 |
| « Prochain sujet dû » faux depuis l'incrément 1, gardé tel quel par la passation de fin | `git log -S` sur la ligne : `f5215ff` ; la skill passation décrit le calcul, l'agent l'a fait de mémoire | 0004 | chantier 0068 : calcul par script ; E-98 |
| Une sonde a laissé les noms d'auteurs de 100 commentaires dans l'historique de l'outil, leur exclusion étant décidée | `CONSERVATION.md` du projet ; trouvée sur demande de l'auteur | aucune | chantier 0069 ; E-99 ; suppression : à la main de l'auteur, dans l'outil |
| Cinq fusions sans CI : dépôt distant absent, noté dans la passation, sa création non demandée | CI 50088099029, première, après la cinquième fusion ; la skill ouverture-projet (étape 6.2) dit déjà « sa création se demande » | aucune | chantier 0069 : la reposer à la première fusion |
| Critère d'essai que seul l'auteur pouvait jouer, signalé au moment de fusionner | bloc de vague | aucune | chantier 0069 : le dire à la présentation de l'incrément |
| Ordre des incréments fixé par domaine technique, changé par l'auteur à l'incrément 3 pour un outil utilisable plus tôt | registre/0007 du projet | aucune | chantier 0069 : demander à l'ouverture quel incrément rend l'outil utilisable |
| Deux défauts invisibles aux tests, trouvés dans l'outil hôte | bloc de vague | aucune | observer : propre aux projets hébergés par un outil, un seul cas |

Ce qui a aidé, à garder en vue pour le parcours léger (registre/0064, « Observer d'abord ») : chaque
incrément présenté avant le code, que l'auteur a ajusté quatre fois ; l'API sondée avant de coder ;
chaque critère joué dans le vrai outil.

## Actions de migration

| Action | Statut lu | Mesure | Suite |
|---|---|---|---|
| M60-1 | non notée | non revenue | sans objet pour un projet sans écran : à noter « écartée » à sa prochaine passation |
| M62-1 | non notée | non revenue | inscrite au « Reste » de sa passation |

## Chantiers

- **0068 — Vérifieur et CI d'un projet sans `package.json` ni test par module**, `modele/` : Node installé
  en CI dès qu'un fichier ou un test JavaScript existe ; pour un module sans test à son nom, les tests
  qui l'importent sont joués, et l'avertissement ne reste que s'il n'y en a aucun ; « Prochain sujet
  dû » calculé par un script depuis `SUJETS.md`. Outillage seul, sans changement de méthode : ne
  fausse pas le compte des cinq chantiers du projet A.
- **0069 — Quatre points à l'ouverture d'un projet**, skill ouverture-projet et sujet « données » :
  création du dépôt distant redemandée à la première fusion ; premier incrément utilisable ; critères
  qui demandent la main de l'auteur ; sondes filtrées dès la première, et traces de l'outil comptées
  parmi les copies de données. À mener avant la prochaine ouverture de projet, pas avant.

## Tranché

- 2026-12-17, l'auteur du dépôt, au questionnaire de cette fiche : tri « Tout tel quel » : 0068 et 0069
  réservées. 0068 « Maintenant », dans sa propre session ; 0069 avant la prochaine ouverture de projet.
