# 0081 — Retour du projet D sur la 4.8 : migration d'un projet qui n'a pas copié le modèle

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `global` | `clos 2026-12-28` | | | `claude-opus-5-6` |

Premier relevé du projet D, inscrit à la liste locale le 2026-12-28, sur demande de l'auteur (« Oui, projet D »).
Lu le même jour par la skill de dépôt prendre-en-compte :
`python outils/lire_projets.py --projet D --depuis-date 2026-11-09`, de `efcdf92` à `e2d9c8a`, 109 commits. Blocs de
vague ajoutés : 1 ; constats : 1 mineur ; mesures pour le modèle : 1. Date de départ choisie par la session : le premier
gros lot de chantiers d'outillage du projet. Le reste du tri vient de son registre et de sa passation.

Le projet D est un site statique public, à dépôt public. Il suit la doctrine depuis la 4.2 sans avoir jamais copié le
modèle : vérifieur et crochets propres, en Node. Il se mène sur un second poste, avec sa propre configuration globale.

## Tri

| Point | Mesure (commande) | Fiche qui le couvre | Suite |
|---|---|---|---|
| Le guide de migration suppose une copie du modèle : 11 actions écartées sur 20 notées, la plupart visant des fichiers absents du projet | bloc de vague ; classement à la main, une ligne par action, chantier de 814 milliers de tokens pour 450 estimés | aucune | chantier 0082 |
| `CLAUDE.md` allégé de 768 à 399 mots : une règle perdue, une affaiblie, cinq pertes mineures acceptées | `M73-1`, `wc -w CLAUDE.md` ; la relecture règle par règle du guide (point 6) les a trouvées, les deux sont rétablies | 0073 ; E-111 | mesure inscrite au « Reste » de 0073 : la relecture par un agent neuf est nécessaire, second projet sur deux |
| Règles à `paths:` : leur chargement n'a pas été vu | « Reste » de sa fiche de migration | 0073 | mesure attendue, inscrite au « Reste » de 0073 |
| Quatre tours de revue sur un texte seul ; le défaut du tour 3 est né de la correction du tour 2 | tableau des tours de sa fiche : NE PASSE PAS, NE PASSE PAS, NE PASSE PAS, PASSE | 0077, 0078 ; E-110, E-112 | rien de plus : troisième cas de la même famille, les règles 1.17 et 1.19 datent du 26 et du 28 décembre |
| Question sur la CI par branche non comprise : « pas compris la question et les enjeux coût risque utilité », reposée avec les trois pour chaque option, puis tranchée | 1 retour (bloc de vague) | 0044 ; E-83 | chantier 0084 ; E-115 |
| La configuration globale du second poste n'a pas toutes les règles communes : il y manque « Commandes longues » et l'interdit de contourner un crochet | « Reste » de sa fiche de migration et sa passation ; l'installateur pose le modèle à côté d'un `CLAUDE.md` existant, « Fusionner à la main » (`global/installer.ps1`) | aucune | chantier 0083 ; E-114 |
| Un chantier interrompu ne se voit pas depuis la branche principale : sa passation reste sur sa branche. Proposition du projet : un statut « interrompu » sur la fiche, avec la branche | passation du 2026-11-09 ; `git grep interrompu` : rien dans les skills ni au modèle | 0074 | versée à 0074, sans le commit direct sur la principale, que nos règles refusent |
| Estimation : médiane de ×2,95 sur les 15 derniers points au 2026-11-09, puis ×1,81, ×1,11 et ×0,91 depuis l'estimation par sous-agent | sa fiche de recalibrage ; `cout_reel / cout_estime` des trois fiches chiffrées suivantes | 0010, 0058 | rien : va dans le sens de l'estimation par rôle ; trois points ne suffisent pas à conclure |
| Alertes de sécurité des dépendances montrées au démarrage d'une session, par un crochet et un script | sa fiche du 2026-12-28, le jour même ; aucun équivalent au modèle (`grep -ri dependabot modele`) | aucune | observer : un seul projet, aucun recul |
| Budget de 400 mots tenu par aucun contrôle | « Reste » de sa fiche de migration | aucune | rien : à faire dans le projet, qui l'a déjà proposé à sa fiche de contrôles |

## Actions de migration

| Action | Statut lu | Mesure | Suite |
|---|---|---|---|
| `M60-1` | non notée | non revenue | rien : le signal au démarrage du projet la rappelle, due avec sa carte des blocs |
| `M62-1` | écartée | sans objet | rien : le projet relève son coût par un autre moyen |
| `M68-1` | écartée | sans objet | rien : version de Node fixée dans ses workflows |
| `M68-2` | écartée | sans objet | rien : tous ses tests jouent à chaque passage |
| `M68-3` | écartée | sans objet | rien : pas de carte des sujets |
| `M54-1` | appliquée | non revenue | attendue sur ses cinq prochains chantiers de code |
| `M71-1` | écartée | sans objet | rien : pas de CI sur l'envoi d'une branche, choix de l'auteur |
| `M71-2` | adaptée | non revenue | attendue à sa prochaine vague |
| `M58-1` | adaptée | non revenue | attendue sur ses prochains chantiers |
| `M77-1` | écartée | sans objet | rien : suit `M71-1` |
| `M72-1` | appliquée | non revenue | attendue quand il aura sa carte des blocs |
| `M73-1` | adaptée | revenue | voir le tri |
| `M79-1` | adaptée | non revenue | attendue sur ses prochains chantiers |

Aucune raison d'écart ne met une règle en cause : elles tiennent à la forme du projet, d'où 0082.

## Chantiers

Numéros réservés.

- **0082 — Migrer un projet qui n'a pas copié le modèle**, `guide/migration.md`, texte seul : dire par action à quoi elle
  sert et dans quel cas elle est sans objet, pour que le projet cherche son équivalent au lieu de classer à la main.
- **0083 — Les règles communes, les mêmes sur chaque poste**, `global/` : l'installateur, ou le signal au démarrage, dit
  quelles règles de `global/CLAUDE.md` manquent à celui du poste, sans jamais l'écraser. À trancher au chantier : le
  moyen de reconnaître une règle reformulée.
- **0084 — Coût, risque et utilité dans une question technique**, skills chantier et passation, texte seul, à l'essai : une
  question technique dit pour chaque option son coût, son risque et son utilité. Tranche aussi la question laissée sans
  réponse sur les colonnes d'un questionnaire de méthode. Les autres questions restent courtes (registre/0044).

## Tranché

- 2026-12-28, l'auteur du dépôt, au questionnaire de cette fiche, « Question par question » : 0083 « Réserver » ; 0082
  « Réserver » ; coût, risque et utilité dans les questions techniques, « Oui, à l'essai » (0084). Le chantier interrompu,
  versé à 0074, n'a pas eu de question à part : la fiche telle qu'écrite.
