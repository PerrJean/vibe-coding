# 0019 — Application de 0009 : CI, poste et worktrees

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `modele` | `en cours` | 80 | | `claude-opus-5-5` |

Groupe : vérification et crochets. Fiche d'application de registre/0009, section 2 (déjà en
attente avant la note du projet A du 2026-12-07), plus la leçon 4 de cette note. Ah passe à la
fiche 0012 ; Aj et A11 à la fiche 0021.

## Leçons à trier, général ou particulier

| leçon | correctif | où |
|---|---|---|
| Ae, réponse 4a | le gabarit de CI installe ce que le projet déclare et échoue sinon ; en CI, un outil manquant est un échec | `modele/.github/workflows/verifier.yml`, `modele/verifier` |
| Af, réponse 5a | un contrôle mesuré en pixels avertit en CI et fait foi sur le poste | `modele/verifier`, guide partie G |
| Note du 2026-12-07, leçon 4 | un test de mise en page mesure les boîtes fixées par la CSS, pas la hauteur des lettres ; la revue demande « vert sur le poste seul : quelle police, quelle taille d'écran ? » | grille de revue de la skill `chantier`, étape 7 |
| A8, B7 | `modele/.claude/launch.json` avec le serveur des maquettes et l'app sur données fictives | `modele/.claude/launch.json` (nouveau) |

Au projet A, la leçon 4 vient d'une police non embarquée : la CI prenait une police de secours
et le test, qui mesurait les glyphes, changeait de résultat.

## À tester

- Attendu : la première CI d'un projet neuf installe ses dépendances sans retouche ; aucune CI
  rouge ou verte à tort sur un contrôle de mise en page.
- Mesure : la CI du prochain projet ouvert par le modèle ; les rouges de CI dus à la police ou à
  la taille d'écran sur une vague.
- Essai : le prochain projet ouvert, et le projet A.

## Reste

- Seule des fiches d'application de 0009 qui n'attend rien du projet A (PASSATION.md, 2026-12-04).
- La ligne de revue de la leçon 4 retouche une skill globale : accord avant d'écrire.
- 2026-12-07, fait au modèle : Ae (`verifier.yml` installe depuis `package-lock.json`, `uv.lock`
  ou `requirements.txt` et échoue sur un manifeste sans verrou ; `outil_absent` dans `verifier`),
  Af (`tests/pixels.txt` : non bloquants en CI, bloquants sur le poste), A8 et B7
  (`.claude/launch.json` : maquettes et app sur données fictives). `estampiller_modele.py` laisse
  les `.json` sans tampon. Restent la partie G du guide et la ligne de revue de la leçon 4.
- 2026-12-07, fait : ligne de revue de la leçon 4, skill chantier 1.1, étape 7 (fusion c9c553c). `.claude/launch.json` retiré du modèle par l'audit (fusion bbbef0a).
- 2026-12-07, réparé : le saut des `.json` du contrôle de dérive de `outils/tester_installateur.sh`
  cassait l'analyse sous bash 3.2 (`verifier-macos` rouge) ; motif `(*.json)`, voir 0001.
- 2026-12-07, fait : Af écrit comme règle dans `guide/plus-loin.md`, partie C. Reste la mesure.
- 2026-12-08, fait (écart 2 de 0026) : `tests/pixels.txt` ne vaut que pour les tests que lance
  `./verifier` ; au projet A, les parcours Playwright s'adoucissaient en CI par `process.env.CI`.
  Le guide, partie C, nomme cette seconde voie ; `./verifier` ne change pas.

## Tranché

- 2026-12-07, l'auteur du dépôt, à l'entretien du registre : Af s'écrit comme règle dans
  `guide/plus-loin.md`, pas comme pratique à tester (tranché 7a de 0009). Ensuite, 0019 n'attend
  plus que sa mesure.
