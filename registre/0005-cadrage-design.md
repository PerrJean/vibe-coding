# 0005 — Skill cadrage-design et gabarit de charte

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 150 | | `claude-opus-5-5` |

## Demande

Une skill `global/skills/cadrage-design` cadre le design avant le premier écran, reprise d'un
prompt de cadrage qui a marché dans un projet, généralisée, avec un gabarit de charte dans le
dossier de la skill. Changements par rapport au prompt :

- dosage selon le type de projet de la skill ouverture-projet : outil utilisé par d'autres,
  mission, un persona, moments clés, trois principes ; app avec identité visuelle, toutes les
  étapes ;
- les trois tiroirs (convention, tranché par la charte, goût) à la place de « jamais par un
  goût » ;
- une étape « moments » distincte des parcours, avec les pics et les creux ; l'effort délibéré
  s'y concentre, ailleurs on suit la convention ;
- les principes : fusionnés quand ils ont la même source, puis classés par priorité ;
- les références réelles seulement pour une app avec identité visuelle ;
- contrastes et cibles vérifiés par un script du projet ;
- la grille ne consigne que les choix tranchés par la charte, plus les hypothèses à tester ;
- un questionnaire à la fois, avec une option recommandée et sa raison ; les réponses écrites dans
  la charte à la fin de chaque étape.

## Fait

- `global/skills/cadrage-design/SKILL.md`, version 1.0.
- `global/skills/cadrage-design/charte.md` : moments numérotés M1…, principes P1… par rang, pour
  que la source d'un choix se cite (P2, M3).
- Essais dans un dossier jetable : un dossier vide, un faux projet déjà cadré.

## Reste

- Faire marcher la skill dans un projet, mesure relevée (registre/0023), avant de la dire terminée.
