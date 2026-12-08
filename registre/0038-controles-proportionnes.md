# 0038 — Contrôles du dépôt proportionnés au changement

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `outils` | `ouvert` | | | |

Ouvert le 2026-12-08 à la demande de l'auteur : « les tests ne sont toujours pas proportionnés
sur ce projet ». Échec E-80. Deux mécanismes, une partie chacun : la CI du dépôt (a), la skill
chantier (b). Le chantier se propose en deux fiches à son étape 3 s'il le faut (registre/0036).

## Constat

Mesures du 2026-12-08, sur ce dépôt :

| Niveau | Mesure | Commande |
|---|---|---|
| Commit, garde de publication | 0,45 s (`--disque`), 0,6 s (plage de 3 commits) | `date +%s%N` autour de la garde |
| Premier envoi d'une branche neuve | 6,9 s : la garde relit tout l'historique, 311 commits | idem, plage `0000…..HEAD` |
| CI `verifier-depot` | 63 passages dans la journée, 49,1 min en tout, 7 rouges | `gh run list --workflow verifier-depot --created 2026-12-08` |
| CI d'un commit de registre seul (0037, fiche et une ligne d'`ECHECS.md`) | les 4 jobs lancés ; sur main, `ecrans` en 3 min 38, la CI en 3 min 42 | `gh run view 48083618356 --json jobs` |
| Fusion | deux CI à la suite, branche puis main, même quand main n'a pas bougé | `gh run list --branch …` |
| Chantier 0037, texte seul (skill, guide, CHANGELOG) | 180 milliers de tokens, dont 81 pour la revue ; estimé à 802 sur l'écart d'un seul chantier de code | `outils/cout_chantier.py`, fiche 0037 |

Les crochets locaux sont proportionnés. La CI ne l'est pas : `verifier-depot` lance tous ses
jobs à chaque envoi (`on: push`, sans filtre), alors que seul `verifier-macos` filtre ses chemins.
La skill chantier n'a pas de voie pour un changement de texte seul. La session maître a ouvert une
session à part pour 0037, alors qu'une branche et un commit suffisaient, comme pour la 4.5.

## (a) CI par chemins

Le workflow joue à chaque envoi et finit vert : la session maître lit « CI verte » pour chaque
branche, et un workflow sauté se lirait « absent ». Le filtre porte donc sur les jobs, pas sur le
déclencheur. Un job sauté compte comme réussi.

Liste d'équivalence (registre/0036), à compléter et faire valider à la spec :

| Contrôle | Garanti avant | Garanti après | Écart à accepter |
|---|---|---|---|
| Garde de publication (CI) | à chaque envoi | à chaque envoi | aucun |
| Versions des skills | à chaque envoi | à chaque envoi | aucun |
| Installateur, HOME jetable | à chaque envoi | si `global/**` ou son banc change | une dérive extérieure (image du runner) vue plus tard |
| Lecture des projets, coût des chantiers, carte d'architecte, verrou et `lancer_tests.py` | à chaque envoi | si leur script, leurs tests ou `modele/**` change | idem |
| `./verifier` et crochets du modèle, bash du système et bash 3.2 | à chaque envoi | si `modele/**`, `outils/tester_*.sh` ou `.githooks/**` change | idem |
| Essais de construire-ecran, Playwright | à chaque envoi | si `global/skills/construire-ecran/**` ou `revue-ecran/**` change | Playwright n'est pas épinglé (`playwright@1`) : une nouvelle version cassante vue plus tard |
| Tout | — | tout joue si `.github/**` change, et chaque nuit ou à la main | — |

Attendu : un commit de texte seul joue la garde et les versions, en moins de 30 s de CI.

## (b) Voie légère du chantier

Pistes à trancher à l'étape 3 :
- Un changement de texte seul (doc, registre, skill sans script) se mène dans la session maître :
  une branche, un commit, la CI, la fusion, sans session à part ni skill chantier.
- Sinon, dans la skill chantier, un chantier de texte seul saute les étapes 5 et 6 (déjà fait par
  0037, à écrire) et son estimation ne part pas de l'écart des chantiers de code.
- La revue d'un texte de règle (skill, `CLAUDE.md`) : par un sous-agent neuf, ou par la session.

Le double passage de CI à la fusion se règle par (a) : une fois le texte filtré, la seconde CI
coûte quelques secondes. Rien d'autre à changer de ce côté.

## À tester

- Mesure : durée de la CI d'un envoi de texte seul et nombre de jobs joués (`gh run view
  --json jobs`), avant (3 min 42, 4 jobs) et après ; minutes de CI par jour (`gh run list`) ; coût
  du prochain chantier de texte seul (`outils/cout_chantier.py`), avant 180.
- Essai : les dix envois qui suivent la fusion de (a).

## Tranché

- 2026-12-08, l'auteur du dépôt : « Oui, ouvre 0038 ».
