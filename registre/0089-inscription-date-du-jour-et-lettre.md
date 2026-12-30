# 0089 — L'inscription d'un projet : la date du jour et la lettre

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `outils` | `ouvert` | | | |

Ouvert le 2026-12-30, réservé par registre/0088 (tri, « Lu ailleurs »). Suite de registre/0057. Échec E-133.

## Constat

- `outils/lire_projets.py`, `resoudre_depuis`, passe la date telle quelle à `git rev-list --before=`. Git complète une date
  sans heure par l'heure courante : le jour même, le départ est la tête de la branche, et rien n'est lu. Aucun message. Une
  date passée perd de même les commits du matin de ce jour. `outils/inscrire_projet.py` appelle la même fonction.
- `outils/inscrire_projet.py`, `lettre_suivante`, ne compte que les clés d'une lettre. Une clé d'une autre forme est
  ignorée, et la lettre rendue peut déjà désigner un autre projet dans le registre.

## À faire

- Une date sans heure vaut minuit, heure du poste ; une date avec heure reste inchangée.
- Une clé qui n'est pas une lettre seule arrête l'inscription, code 1, en la nommant, liste inchangée.
- À trancher au chantier : une option pour imposer la lettre.
- Tests dans `outils/tester_lire_projets.py` et `outils/test_inscrire_projet.py`, joués par la CI.

Gain espéré : un journal entier ignoré sans message, à chaque inscription datée du jour. À chiffrer avant de commencer
(`DISCIPLINE-DES-REGLES.md`, « Entrer »).

En attendant : écrire `--depuis-date "AAAA-MM-JJ 00:00"`, et chercher la lettre rendue dans `registre/`.
