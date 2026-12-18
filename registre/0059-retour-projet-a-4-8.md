# 0059 — Retour du projet A sur la 4.8 : migration, V2, vagues du 2026-12-10

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `global` | `en cours` | | | `claude-opus-5-5` |

Suite de registre/0050. Lu le 2026-12-11 par la skill de dépôt prendre-en-compte :
`python outils/lire_projets.py --projet A`, main du projet A de `d24ddae` à `3b99d34`, 367 commits,
sans ligne « Attention ». Blocs de vague ajoutés : 5 ; constats : majeur 1, majeur pour la méthode 1,
majeur pour la skill 1, mineur 29, mineur pour la méthode 3 ; mesures pour le modèle : 16.

Le projet A est passé de 4.6 à 4.8, a ouvert sa V2 (classement automatique des opérations) et a
mené trois vagues le 2026-12-10, 32 fiches de son registre (0053 à 0084), presque toutes closes.
Quatre de ses chantiers ont tourné avec le modèle d'exécution Sonnet (0074, 0077, 0082, 0084).

## Tri

### Bloc du 2026-12-09, audits d'architecture (11 constats, 6 mesures)

| Point | Mesure (commande) | Fiche qui le couvre | Suite |
|---|---|---|---|
| Les 11 constats et les 5 premières mesures | déjà lus sur la branche du projet (`34519a2`) | 0050 | rien : triés par 0050, livrés par 0048 et 0049 |
| Mesure, M48-1 appliquée | `git show --stat c30f0c0` (projet) : 3 fichiers, 7 lignes « Refacto vers » | 0048 | rien : son effet revient au bloc du 2026-12-10, plus bas |

### Bloc « Migration vers 4.8 » (3 constats, 2 mesures)

| Point | Mesure (commande) | Fiche qui le couvre | Suite |
|---|---|---|---|
| Poids servi de la carte faux : racine du dépôt contre racine servie | `carte.py --racine .` : 402 à 416 octets par écran ; `--racine app/ecrans` : Budget 76 108 ; contrôle du projet : 94 266 ; écart de 18 158 à 18 241 octets sur chaque écran (manifeste, icônes, service worker) | 0049 (close : le contrôle du projet fait foi) | chantier 0060 : racine servie déclarée dans `blocs.json` ; E-93 |
| `CLAUDE.md` du projet à 1 137 mots pour un budget de 400 | `wc -w CLAUDE.md` (projet) ; section des données réelles : 374 mots | 0039 (close) | chantier 0061 : le budget vaut pour tout le fichier (Tranché) ; le guide de migration dit de sortir ce qu'un contrôle applique déjà, une ligne y renvoyant |
| Renvois vers une section déplacée oubliés par la migration | `git grep -n 'CLAUDE.md, « Fin de session »'` (projet) : un renvoi restant | aucune | chantier 0061 : le guide de migration dit de chercher `CLAUDE.md, «` |
| Mesure M49-1, poids de la carte égal au contrôle | non : environ 18,2 ko de moins par écran | 0049 | chantier 0060 |
| Mesure 4.7, `CLAUDE.md` sous le budget | non : 1 137 mots | 0039 | chantier 0061, comme le constat |

### Bloc du 2026-12-10, 0053, adoption, M48-1, audit de Budget (7 constats, 4 mesures)

| Point | Mesure (commande) | Fiche qui le couvre | Suite |
|---|---|---|---|
| Un agent de code a commité au socle commun « avec l'accord de la session maître », sans l'avoir demandé | 1 commit (`59a4416`, projet) | aucune | chantier 0061 : le brief d'un agent de code dit que toute écriture à une pièce commune passe par la session |
| Idées passées à « faite » sans recalcul de l'ordre du backlog | `calculer.mjs IDEES.md` (projet) : « ordre écrit conforme : non » | 0048 | chantier 0061 : la clôture de la skill chantier relance le calcul du backlog du projet, s'il en a un |
| Trois copies sans ligne « remplacer » | I-78 à I-80 (projet), trouvées par l'audit | 0048 | rien : chantier mené avant la skill chantier 1.11 |
| Budget au-delà de 80 % sans alerte de l'architecte | 84,3 % (`poids.mjs --plafond 100000`, projet) ; la carte le lisait à 405 octets | 0049 | chantier 0060 : l'arbitrage se joue aussi quand une mesure du contrôle du projet franchit le seuil |
| Une branche de documents seuls attend sa CI, 3 à 4 min | 5 branches de ce type dans la vague | aucune | chantier 0061 : la CI reste due, raccourcie par un filtre de chemins que le modèle donne aux projets, comme celui de ce dépôt (`outils/test_chemins_ci.py`) ; le crochet ne change pas (Tranché) |
| Nom de worktree réutilisé par l'application pour deux branches | 1 cas | aucune | rien au modèle : `git worktree list` avant d'archiver, déjà dans les « À savoir » des deux dépôts |
| Attente de CI aveugle : jq mal cité en PowerShell, hash court refusé | 1 cas | aucune | rien : « À savoir » du projet ; une commande écrite d'un jet |
| Mesure 4.6, colonne « touche », chantier 0053 | 10 idées voisines, 3 intégrées, 7 repoussées | 0037 | rien : atteint ; le défaut d'ordre est le constat plus haut |
| Mesure M48-1, première mise en commun | 7 pièces communes, 0 ligne « remplacer », 3 copies trouvées ensuite | 0048 | à relever au premier chantier mené en 1.11 ou plus |
| Mesure, arbitrage de l'architecte sur un écran | 0 « maintenant », 4 « au passage », 2 « jamais » ; marge réelle 15 668 octets | 0049 | rien : atteint, sur demande de l'auteur |
| Mesure M49-1, poids de la carte | déjà au bloc de migration | 0049 | chantier 0060 |

### Bloc du 2026-12-10, V2 ouverte, classement automatique (8 constats, 2 mesures)

| Point | Mesure (commande) | Fiche qui le couvre | Suite |
|---|---|---|---|
| Deux sessions à part ont refusé d'envoyer leur branche sur un accord relayé par la session maître | 2 sessions, l'auteur a répondu dans chaque fenêtre | aucune | chantier 0061 : l'envoi de la seule branche d'une session à part, sous la règle d'envoi du projet, est une demande durable ; E-94 |
| `cout_estime` à deux sens (brut avant, corrigé ensuite) | écart médian du projet passé de 1,83 à 0,75 | 0058 | 0058 complétée : l'estimation brute s'écrit dans la fiche, l'écart ne sert qu'au tri |
| Étape spec omise de l'estimation | 1 chantier | 0058 | 0058 complétée : une ligne par rôle, spec comprise |
| `git merge-tree` lancé contre une main locale en retard | 1 conflit non prévu | 0055 | chantier 0061 : l'essai de fusion se fait contre `origin/main` à jour |
| Crochet de renvois : refus pour un fichier à venir | 3 refus | aucune | rien : contrôle propre au projet ; écrire le chemin complet |
| Mesure d'écran sur un port tenu par une autre session | 1 mesure lue dans un autre worktree | aucune | chantier 0061 : `budget.mjs` de construire-ecran vérifie le dossier servi, ou un port par session |
| `./verifier --rapide` sans typage | 1 CI rouge sur un type | aucune | rien au modèle : le typage est propre au projet |
| Installation lancée sans nommer les deux tâches | 1 refus | E-85 | rien : au projet |
| Mesure, tri du backlog délégué | 17 idées, 0 correction de l'auteur | aucune | à relever au prochain tri de l'auteur |
| Mesure, évaluateur sur données réelles sans exposition | 1 mesure, 0 libellé ni montant collé | aucune | rien : la règle du projet tient |

### Bloc du 2026-12-10, T3, T4, O0, O2, O6, veille des failles (6 constats, 2 mesures)

| Point | Mesure (commande) | Fiche qui le couvre | Suite |
|---|---|---|---|
| Majeur : deux branches vertes chacune cassent 33 cas une fois réunies, sans fichier commun | `pre-push` de main l'a arrêté ; une branche de réparation | 0055, E-91 | chantier 0061 : après chaque fusion, toute branche suivante intègre main et rejoue ses tests avant la sienne, mêmes fichiers ou non ; un test qui relève une sortie de référence nomme les fichiers qu'il lit |
| Consigne touchant la CI écrite sans relire ce que lisent les crochets | 1 cas, corrigé par la session à part | aucune | rien : au projet |
| Fusion de sa propre branche refusée, main laissée en fusion inachevée | 1 `git merge --abort` | aucune | chantier 0061 : la session maître envoie sa branche et attend sa CI avant de la fusionner |
| Coût des sous-agents et des tours de revue non estimé | 6 fiches de ×2,65 à ×5,38 | 0058 | rien de plus : c'est 0058 |
| Smart App Control bloque les binaires récents | Node 26.15.0, rclone 1.76.1 | aucune | rien : au projet, jamais désactivé |
| `/insights` lancé comme brief de sous-session | 0 effet | aucune | rien : une commande intégrée se tape par l'humain |
| Mesure, pièces communes accordées fichier par fichier | 15 accords, 0 conflit textuel, 1 casse sémantique | 0055 | chantier 0061, comme le constat majeur |
| Mesure, questionnaire unique en fin de vague | 3 fiches, 1 appel | 0044 | rien : garder |

### Lu ailleurs

| Point | Mesure (commande) | Fiche qui le couvre | Suite |
|---|---|---|---|
| Fiches closes au-delà du double de leur estimé | 0053 ×2,68, 0064 ×3,98, 0066 ×3,25, 0067 ×4,46, 0069 ×3,62, 0070 ×5,38, 0071 ×3,30, 0073 ×2,65, 0084 ×3,73 (en-têtes du registre du projet) | 0058 | rien de plus |
| Essai du modèle d'exécution Sonnet, coût et qualité non mesurés | 4 chantiers avec Sonnet (0074, 0077, 0082, 0084 du projet) ; leurs écarts (×1,39, ×0,78, ×0,95, ×3,73) ne se comparent pas à ceux d'avant, estimés autrement ; `cout_chantier.py` ne sépare pas les modèles (`Select-String model` : 0 ligne) et compte des tokens, pas des prix | aucune | chantier 0062, demandé par l'auteur |
| `CLAUDE.md` du projet : une règle « V2 et V3 sont une vision, rien d'elles dans le code » alors que la V2 est ouverte | lecture du fichier | aucune | rien au modèle : à signaler au projet au prochain relais |

## Actions de migration

| Action | Statut lu | Mesure | Suite |
|---|---|---|---|
| M42-1 | appliquée | non revenue | rien : mesure au prochain chantier de code du projet |
| M45-1 | adaptée | non revenue | rien : mesure après la prochaine vague |
| M46-1 | appliquée | non revenue | rien : mesure au prochain outil écrit au projet |
| M46-2 | appliquée | sans objet | rien |
| M48-1 | appliquée | revenue | triée au bloc du 2026-12-10 (0053) |
| M49-1 | appliquée | revenue | chantier 0060 |
| M51-1 | appliquée | sans objet | rien |

La lecture ne compte aucune action due : le projet est en 4.8, comme le modèle.

## Chantiers

- **0060 — Architecte : racine servie et seuil franchi**, skill architecte et sa carte : la racine
  servie déclarée dans `blocs.json`, chaque chemin « / » d'une page lu depuis elle ; l'arbitrage des
  refactos se joue aussi quand une mesure du contrôle de poids du projet franchit le seuil.
- **0061 — Sessions parallèles : casse entre branches, envoi, pièces communes**, texte de la skill
  chantier, `modele/SESSIONS_PARALLELES.md`, guide de migration, `budget.mjs` de construire-ecran,
  CI du modèle : les points marqués 0061 plus haut. Plus de deux mécanismes : le découpage se
  propose au questionnaire du chantier.
  Complété le 2026-12-18 (E-100, E-101) : un plafond de sessions actives sur le poste, tous
  projets confondus ; la session maître relance une session arrêtée par la limite d'usage à l'heure
  de réouverture.
- **0062 — Mesurer l'essai Sonnet : coût et qualité**, outil de coût du modèle : le coût par modèle
  et par rôle, en tokens et en prix ; la qualité par la revue au premier tour, le nombre de tours,
  les remontées, les CI rouges et les cassures trouvées par le relecteur ; les chantiers du projet A
  avec Sonnet comparés à ceux de la skill complète avec Opus seul. Mesure seule, aucune règle ne
  change : elle ne gêne pas la mesure de 0054 ni de 0058. `cout_chantier.py` est à 500 lignes : à
  scinder d'abord.

## Tranché

- 2026-12-11, l'auteur du dépôt, au questionnaire de cette fiche : « Question par question ».
  Budget de 400 mots : « Pour tout ». Mesure Sonnet : « 0062 en premier », avant 0058 et 0054 ;
  demande de l'auteur à la lecture du retour (« je voudrais aussi mesurer si le changement en
  sonnet est bon en termes coût / qualité »). Branche de documents seuls : avantages, risques et
  voie médiane exposés, puis « CI raccourcie » : la CI reste due, filtrée par chemins, le crochet
  inchangé. Le reste de la fiche tel qu'écrit : 0060, 0061 et 0062 réservées, 0058 complétée.
