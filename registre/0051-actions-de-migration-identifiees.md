# 0051 — Actions de migration identifiées, avec leur mesure

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `guide` | `ouvert` | | | |

Ouverte le 2026-12-09 par la session maître, non lancée. Origine : une proposition de l'auteur, née dans la session du chantier 0048, en trois fiches, une par mécanisme (celle-ci et les deux autres parmi 0051, 0052 et 0053).

## Constat

| Sens | Quoi | Automatique ? |
|---|---|---|
| dépôt → projet | skills et hooks | oui : reliés à `~/.claude`, mis à jour au démarrage par `global/hooks/maj-main.py` |
| dépôt → projet | fichiers copiés, actions côté projet | non : `guide/migration.md` doit être lu par une session du projet |
| projet → dépôt | constats, mesures | à moitié : la skill de dépôt prendre-en-compte lit et trie, sur demande |

Cas déclencheur : la skill chantier 1.11 (registre/0048) suppose au backlog du projet un type de ligne « refacto » et des lignes « remplacer X par le module partagé ». Cette action côté projet n'est écrite qu'en prose, dans la section `global/` du guide de migration. Le projet A a reçu la skill à la fusion, sans ce type de ligne : l'action lui a été transmise à la main le 2026-12-09.

Écarté pour les trois fiches : la migration appliquée automatiquement (elle modifierait des fichiers adaptés par le projet sans l'accord de l'humain), le tri automatique des retours (il ne passerait pas par le questionnaire de l'auteur), une tâche planifiée (le signal au démarrage ne coûte rien quand il n'y a rien).

## À faire

- Chaque section de version de `guide/migration.md` gagne une ligne par action à faire dans le projet : un identifiant stable (par exemple `M48-1`, fiche et rang), l'action, la mesure attendue en retour.
- Les actions couvrent aussi celles qui ne touchent aucun fichier copié : type de ligne au backlog, fichier propre au projet.
- Le projet note chaque identifiant appliqué dans le bloc de vague de son `JOURNAL_METHODE.md` (tranché) : une puce de plus dans le gabarit du modèle, ou la puce « Mesures pour le modèle » élargie ; à trancher à la spec, avec une ligne de migration.
- Première ligne : `M48-1`, le type de ligne « refacto » au backlog.

## Tranché

- 2026-12-09, l'auteur du dépôt : les trois fiches ouvertes, « Tout tel quel » ; le projet note les actions appliquées dans son journal de méthode, puce du bloc de vague ; le type de ligne « refacto » transmis tout de suite au projet A par un message.
