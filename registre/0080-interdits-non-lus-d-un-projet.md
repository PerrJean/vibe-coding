# 0080 — La lecture d'un projet ne voit pas tous ses interdits

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `outils` | `en cours` | 1200 | | |

Méthode : skill complète

Réservée et écrite le 2026-12-28 par la session maître, à la clôture de registre/0073, « Reste ». Lancée le même jour à la demande de
l'auteur, en session à part, avec registre/0057, skill chantier 1.20, branche `chantier/0080`, partie de `449a095`. Nature
passée de `defaut` à `chantier`, étape de `global` à `outils` : le script vit dans `outils/`.
Liens : registre/0029, registre/0057, registre/0073.

## Constat

`outils/lecture_projet.py` lit un projet en respectant les interdits de lecture qu'il déclare. Depuis registre/0073, il les
cherche dans `CLAUDE.md` (racine ou `.claude/`), `.claude/rules/` et `.claude/settings.json`. Restent hors de sa vue, relevés
au tour 2 de la revue de registre/0073 :

- un fichier importé par `@` dans un `CLAUDE.md` ;
- `AGENTS.md` ;
- le `CLAUDE.md` ou le `.claude/` d'un sous-dossier.

Un interdit écrit là se perd sans avertissement. Le défaut est antérieur à registre/0073, et la limite est écrite en tête du
script. Risque borné : l'outil n'ouvre que les fichiers de sa liste locale.

À y joindre, trouvé au tour 3 : `"deny": null` dans `settings.json` arrête la lecture par une trace Python, sans message clair.

## À faire

À trancher au questionnaire du chantier.

- **A.** Lire ces sources. Demande de dire d'abord à quel dossier se rapporte un interdit importé ou écrit dans un sous-dossier.
- **B.** Sans les lire : arrêter la lecture, ou avertir, quand le projet en contient une.
- Dans les deux cas : un message clair pour un `settings.json` à la forme inattendue.

## Mesure

Sur les projets de la liste locale : nombre de ces sources présentes, et d'interdits qu'elles portent.

### Relevé du 2026-12-28

Script jetable, lecture seule, à la tête de la branche lue, nombres seuls ; un fichier interdit n'est pas ouvert :

| Projet | Fichiers suivis | `AGENTS.md` | `CLAUDE.md` ou `.claude/` de sous-dossier | Imports par `@` | Interdits portés |
|---|---|---|---|---|---|
| A | 1187 | 0 | 0 | 0 | 0 |
| C | 70 | 0 | 0 | 0 | 0 |
| D | 530 | 0 | 0 | 0 | 0 |

Aucun interdit perdu à ce jour. Les fichiers de la liste locale : 275 en tout, aucun refusé.

## Lancement

`python modele/outils/cout_chantier.py --ecart registre`, skill complète : écart médian ×1,45 ; session 430, spec 182, tests 311,
code 138, revue par tour 161, tours 3.

| Rôle | Estimé | Pourquoi |
|---|---|---|
| session | 350 | deux petits mécanismes |
| spec | 100 | une relecture |
| tests | 250 | deux agents : les tests, puis les cassures et le contrôle de masse |
| code | 90 | un module neuf, deux scripts touchés |
| revue | 320 | deux tours à 161 |
| corrections | 50 | un retour |
| essai | 0 | joué par la session |
| autre | 40 | une lecture de documentation |

Écart médian à ×1,45, sous le seuil de contrôle. Découpe : deux mécanismes, posée au questionnaire. Idées : pas de backlog ;
`grep -n remplacer registre/0*.md | grep -E "lire_projets|lecture_projet"` : rien.

Architecte : appelée, cas 1, `carte.py --racine .` : aucun fichier de blocs. Plafond du dépôt : 500 lignes par fichier. `wc -l` :
`lire_projets.py` 421, `lecture_projet.py` 177, `tester_lire_projets.py` 431. Avis : l'inscription (0057) dans un module neuf,
`outils/inscription_projet.py`, `lire_projets.py` n'en gardant que l'appel ; la recherche des sources (0080) dans
`lecture_projet.py` ; les tests neufs dans des fichiers à part. Relu avec la spec.

État de référence : CI verifier-depot 52328607970, verte, sur `449a095`.
