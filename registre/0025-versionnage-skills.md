# 0025 — Versionnage des skills globales

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `ouvert` | 50 | | `claude-opus-5-5` |

Inscrit le 2026-12-07 à la demande de l'auteur du dépôt, sans être lancé. Écart médian non
calculable : aucun chantier clos chiffré au registre.

## Constat

Le 2026-12-07, relevé par `grep -m1 '^Version' global/skills/*/SKILL.md` : sept skills sur neuf
portent une ligne `Version` (cadrage-design 1.2, chantier 1.1, construire-ecran 1.0, ouverture-projet
1.2, passation 4.7, revue-ecran 1.0, verification-prealable 1.1). Deux n'en ont pas : `audit-qualite`
et `chercher-l-existant`. Le CHANGELOG cite la version de chaque skill changée, à la main.

Rien ne vérifie qu'une skill modifiée a changé de numéro, ni que le CHANGELOG le cite. Les
skills sont reliées à `~/.claude` depuis le dossier principal du dépôt : toutes les sessions du
poste utilisent la version du `main` local, tenu à jour par le hook `maj-main`. Un projet ne peut
pas garder une version donnée d'une skill.

## À faire

1. Une ligne `Version X.Y` dans chaque `SKILL.md` de `global/skills/`, au même endroit et sous la
   même forme (les deux manquantes, et `1.0.` sans point final).
2. Un contrôle, joué par la CI `verifier-depot` et sur le poste : une skill dont un fichier change
   entre la base et la tête porte un numéro différent de celui de la base, et le CHANGELOG,
   section « À paraître », cite `<skill> X.Y`. Sur le modèle du contrôle de tampon de `modele/`
   (`outils/estampiller_modele.py`, contrôle de dérive de `outils/tester_installateur.sh`).
3. Règle d'incrément écrite dans `CLAUDE.md` du dépôt, section « Contenu » : quel changement
   monte la version mineure, lequel la majeure.
4. Question pour l'auteur au lancement : une version figée par projet (un projet note dans son
   CLAUDE.md la version des skills qu'il attend, et la skill avertit si la sienne diffère) vaut-elle
   son coût ?

## À tester

- Attendu : aucune skill modifiée sans numéro changé ni ligne de CHANGELOG, sur les dix fusions
  suivantes.
- Mesure : nombre de refus du contrôle et de corrections avant fusion.
