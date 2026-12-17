# 0064 — Retour du projet C sur la 4.8 : premier relevé, outil personnel mené en une session

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `global` | `clos 2026-12-17` | | | `claude-opus-5-5` |

Premier relevé du projet C, inscrit à la liste locale le 2026-12-17, sur demande de l'auteur (« Oui,
ajoute-le »). Lu le même jour par la skill de dépôt prendre-en-compte :
`python outils/lire_projets.py --projet C --depuis 9b2d870`, de `9b2d870`, la copie du modèle, à
`ffce214`, 16 commits. Blocs de vague ajoutés : 0 ; constats : aucun ; mesures pour le modèle : 0.

Le journal étant vide, le tri vient du registre, de la passation, de `SUJETS.md` et de la transcription
de la session, comptée par script sans en citer le texte.

Le projet C est une automatisation sans écran, de type « outil personnel » : un autre terrain que le
projet A. Ouvert avec la 4.8, il a livré cinq incréments le jour même, puis s'est mis en pause.

## Tri

| Point | Mesure (commande) | Fiche qui le couvre | Suite |
|---|---|---|---|
| Journal de méthode vide après cinq incréments | `lire_projets.py` : 0 bloc de vague ; la skill passation n'écrit au journal qu'à l'étape 4 de la passation de vague, celle d'une session maître (`grep -n -i journal global/skills/passation/SKILL.md`) | aucune | chantier 0065 ; E-96 |
| Aucun coût relevé : cinq incréments de code rangés en `arbitrage` | 9 fiches closes, 0 `cout_estime`, 0 `cout_reel` ; la convention n'ouvre ces champs qu'à un `chantier` | aucune | observer d'abord (Tranché) |
| Skill chantier jamais appelée ; un accord de l'auteur avant chaque incrément à la place | transcription : skills ouverture-projet, chercher-l-existant et passation ; 16 messages de l'auteur, 1 questionnaire ; règle ajoutée au `CLAUDE.md` du projet | aucune | observer d'abord (Tranché) |
| Aucune revue par un relecteur neuf | transcription : 10 sous-agents, tous de lecture web | aucune | observer d'abord (Tranché) ; la qualité du projet C n'est donc pas mesurée |
| Coût du projet entier, ouverture comprise | `cout_chantier.py <transcription>` : 1 817 milliers de tokens, 18,42 $ ; 2 092 lignes de code et 844 de tests (`git diff --numstat`, `src/`, `outils/`, `tests/`), soit 0,63 $ pour 100 lignes | aucune | à relever ; ne se compare pas au 1,34 $ du projet A (registre/0063) : ni revue, ni écran, 81 tests |
| Carte des sujets : 9 sans objet, 7 tranchés, 11 ouverts sur 27 | `awk` sur `SUJETS.md` | registre/0053 | rien : la carte s'est adaptée à un outil sans écran |
| Aucune vérification locale en échec, CI verte au premier envoi | transcription : 0 ; CI 50088099029, après les cinq incréments | aucune | rien ; le projet n'a eu de dépôt distant qu'à la fin |
| Contrôle des termes interdits désactivé à l'ouverture | `SUJETS.md` et registre/0001 du projet ; le projet A l'a aussi désactivé | aucune | à la prochaine révision mensuelle : deux projets sur deux, le défaut du modèle est à revoir |
| Projet absent de la liste des projets lus | trouvé par un repérage du poste, alors que l'ouverture doit proposer l'inscription (skill ouverture-projet, dernière étape) | 0057 | 0057 complétée |
| Premier relevé d'un projet né après la date de départ : `--depuis-date` échoue | « aucun commit avant le 2026-12-01 », code 1 ; contourné par `--depuis <premier commit>` | 0057 | 0057 complétée : partir du premier commit |

## Actions de migration

| Action | Statut lu | Mesure | Suite |
|---|---|---|---|
| M62-1 | non notée | non revenue | rien : le signal au démarrage du projet la rappelle ; entrée dans le modèle le jour même, sept minutes après la copie |

## Chantiers

- **0065 — Une session unique écrit aussi au journal de méthode**, skill passation : quand aucune session
  maître ne coordonne, la session écrit elle-même son bloc de vague, court, à la fin d'un travail livré.
  Texte seul. Sans effet sur le projet A, dont la session maître tient déjà le journal.

## Tranché

- 2026-12-17, l'auteur du dépôt, au questionnaire de cette fiche : « Question par question ». Parcours
  léger du projet C (un accord par incrément, ni skill chantier, ni relecteur neuf, ni coût) :
  « Observer d'abord » : rien ne change ; à la reprise du projet, relever les défauts trouvés à l'usage,
  puis décider. Le reste de la fiche tel qu'écrit : 0065 réservée, 0057 complétée.
