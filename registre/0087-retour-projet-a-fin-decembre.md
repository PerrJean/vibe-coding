# 0087 — Retour du projet A sur la 4.8 : vagues du 26 au 29 décembre

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `global` | `en cours` | | | `claude-opus-5-6` |

Suite de registre/0070. Lu le 2026-12-30 par la skill de dépôt prendre-en-compte :
`python outils/lire_projets.py --projet A`, main du projet A de `4995dac` à `0931478`, 156 commits, puis de `0931478` à
`afc7e1c`, 2 commits (`--depuis 0931478`), sans ligne « Attention ». Constats : majeur 2 et mineur 2, puis majeur 3 et
mineur 1 ; mesures pour le modèle : 1. Les deux vagues sont finies. Sauf mention, une mesure vient de la fiche citée,
lue par `git show`.

## Tri

### Bloc du 2026-12-28, vague du 26 décembre (4 constats, 1 mesure)

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| Majeur : revue sans fin d'un écran qui envoie et cherche ; la spec disait « hors ligne » sans lister les coupures (avant, pendant, réponse illisible) | 0132 : cinq tours, tous NE PASSE PAS ; ×2,17 ; reprise 52 % | 0054, famille « geste réel », sans les coupures | E-125 ; chantier 0088, point 1 |
| Majeur : règle de calcul modifiée, comparée à l'ancien moteur seulement au quatrième tour ; le contrôle de masse ne tirait ni retouche, ni annulation | 0131 : trois refus sur la même pièce ; ×1,87 ; reprise 40 % | 0054, contrôle de masse : version naïve, pas l'ancien moteur | E-126 ; chantier 0088, point 2 |
| Fusion à trois branches en conflit sur un fichier en union, annulée | 1 cas, rien perdu | skill chantier, « Fusion dans la principale » : une branche à la fois | rien : la règle existe |
| Passation en retard sur la fusion | 1 cas | 0074, documents de la session maître à chaque lot | rien : la règle existe, le projet l'a reprise |
| Mesure `M54-1`, revue | plus bas | 0054 | triée plus bas |

### Bloc du 2026-12-30, vague du 29 décembre (4 constats)

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| Majeur : règle de calcul fausse, livrée ; l'auteur l'a vue dès l'installation | trois tours de revue et 20 000 cas tirés ne l'ont pas vue : la version naïve suivait la même règle que le moteur | 0054 : le contrôle prouve le code, pas la règle | E-127 ; chantier 0088, point 3 |
| Majeur : la spec redemandait à l'utilisateur une donnée déjà saisie | 1 cas, corrigé après livraison | aucune | E-128 ; chantier 0088, point 4 |
| Majeur : un parcours rouge deux fois à la fusion, pris pour instable ; c'était un vrai défaut, une saisie perdue | 1 rouge sur 200 rejoué seul | skill chantier, étape 7 : arrêt au troisième rouge, sans rien dire d'un rouge intermittent | E-129 ; rien de plus : premier cas, à revoir au deuxième |
| Un garde-fou du projet a refusé une commande sans dire quel morceau l'a déclenché | 1 cas | aucune | rien : l'outil est au projet |

### Lu ailleurs

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| Estimations dépassées | lots : 887 pour 446, 861 pour 465, 2 088 pour 1 488, 1 958 pour 1 581 (bloc du 2026-12-30) ; écart médian ×1,86 | 0058, 0079 | rien de plus : `M58-1` et `M79-1` ne sont pas encore appliquées au projet |
| `M54-1` notée sous une phrase « Relève », hors de la puce « Migrations appliquées » : l'outil la dit « non notée » | 1 action | 0051 : le format est écrit | au projet : la reporter dans la puce de son prochain bloc |
| `./verifier --fusion` proche de son budget | 576 s et 567 s pour 600 s | 0033 | rien : au projet |

## Mesure de 0054 (`M54-1`)

Livraisons de code closes ou relues après l'application, premier tour de la revue du code :

| | 0130 | 0131 | 0132 | 0133 | 0134 | 0136 lot 1 | 0137 | 0138 lot 1 | 0138 lot 2 |
|---|---|---|---|---|---|---|---|---|---|
| Premier tour sans NE PASSE PAS | non | non | non | non | non | oui, sous réserve | non | non | non |

- **1 sur 9**, contre 3 sur 19 avant (registre/0070). L'attendu était une hausse : pas atteint. Neuf livraisons ne
  prouvent pas une baisse.
- Les refus portent sur de vrais défauts, pas seulement sur des tests manquants : la revue trouve, mais tard. Pour
  0132 et les deux lots de 0138, le manque était dans la spec ou dans la règle, avant le code.
- Défauts trouvés par l'auteur après livraison : au moins un pour chacun des deux lots de 0138 ; attendu 0.
- Tokens des rôles revue et tests : non comparés, toutes les fiches ne les donnent pas.

## Actions de migration

Section « Migrations » : 15 dues, 15 non notées, 14 mesures non revenues.

| Action | Statut lu | Mesure | Suite |
|---|---|---|---|
| M60-1, M62-1, M68-1, M68-2, M68-3 | non notée | non revenue | rien ici : la révision 0086 décide quelles mesures garder |
| M54-1 | non notée (voir « Lu ailleurs ») | revenue | triée ci-dessus |
| M71-1, M71-2, M58-1, M77-1, M72-1, M73-1, M79-1, M74-1, M69-1 | non notée | non revenue | rien ici : la révision 0086 décide quelles mesures garder |

## Chantier

- **0088 — La spec d'abord : cas, règle, données.** Numéro réservé. Quatre points, tous avant le code, dans la skill
  chantier, étape 4 et « Contrôle de masse », en remplaçant des phrases plutôt qu'en ajoutant :
  1. écran qui envoie ou cherche : la spec liste ses coupures (avant, pendant, réponse illisible) ;
  2. règle de calcul modifiée : ancien et nouveau moteur comparés avant le premier tour, sur des suites d'événements,
     retouches et annulations comprises ;
  3. règle de calcul nouvelle : une propriété que l'auteur comprend et valide, à côté de la version naïve ;
  4. une donnée déjà saisie ne se redemande pas ; la spec se joue sur des données déjà classées.

  Après la révision 0086, qui raccourcit la même skill. Gain visé, à chiffrer à l'estimation : la part de reprise (40 %
  et 52 % sur 0131 et 0132) et le premier tour sans refus (1 sur 9).

## Tranché
