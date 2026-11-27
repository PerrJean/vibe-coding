# 0003 — Skill ouverture-projet et carte des sujets

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 150 | | `claude-opus-5-5` |

## Demande

Une skill `global/skills/ouverture-projet` ouvre un projet au bon moment, sans lourdeur, et un
gabarit `modele/SUJETS.md` tient la carte des sujets.

- Déclenchement : « ouverture de projet », « jour 0 », « /ouverture-projet », ou avant le premier
  fichier de code d'un dossier sans `./verifier`.
- Étape 0 : le type de projet (outil personnel, outil utilisé par d'autres, app avec identité
  visuelle). Il décide des sujets « sans objet » et de la proposition de la skill cadrage-design.
- Dossier vide : le jour 0 du README (copie de `modele/`, hooks, bit exécutable).
- Projet déjà cadré : adoption sans doublon. SPEC.md renvoie aux fichiers existants ; un CLAUDE.md
  existant est fusionné, ses règles en tête ; la liste de ce qui sera créé, modifié ou relié est
  montrée, et rien ne s'écrit sans accord.
- SUJETS.md : sujet, déclencheur (pas avant), butoir (pas après), état, où. Déclencheur et butoir
  sont des événements observables. États : ouvert, reporté jusqu'à un événement, tranché, sans
  objet. Les réponses vont dans la section « Tranché » du registre.
- Le CLAUDE.md du projet reçoit deux renvois : la ligne « Prochain sujet dû » de PASSATION.md en
  début de session, la charte de design avant tout écran.

## Fait

- `global/skills/ouverture-projet/SKILL.md`, version 1.0.
- `modele/SUJETS.md` : 21 sujets, une section « Événements atteints » datée, pour savoir quel
  déclencheur est atteint sans le supposer.
- Essais dans un dossier jetable : un dossier vide, un faux projet déjà cadré.

## Reste

- Faire marcher la skill dans deux projets avant de la dire terminée.
