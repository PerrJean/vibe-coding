# 0088 — Retour du projet E sur la 4.7 : première lecture, migration et deux petits chantiers

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `global` | `clos 2026-12-30` | | | `claude-opus-5-6` |

Premier relevé du projet E, inscrit à la liste locale le 2026-12-30, sur demande de l'auteur. Lu le même jour par la skill de
dépôt prendre-en-compte : `python outils/lire_projets.py --projet E`, de `593d330` à `bf436e3`, 23 commits, sans ligne
« Attention ». Blocs de vague ajoutés : 3 ; constats : mineur 5 ; mesures pour le modèle : 0. Une source d'interdits hors de
vue, vue par l'auteur (« Vu, aucun interdit ») avant la lecture. Sauf mention, une mesure vient du journal du projet.

Le projet E est un outil interne en Python, à dépôt privé, sans CI. Il suit la méthode sans avoir copié le modèle : vérifieur
et contrôles propres. Son journal reste au tampon 4.7, trois actions de la 4.8 étant remises à plus tard.

## Tri

### Constats des trois blocs du 2026-12-30

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| L'unité du coût change en passant à `cout_chantier.py` | même sous-agent : 274 au harnais, 668 à l'outil, soit ×2,4 | 0034 : l'écart est connu, et `guide/migration.md`, « De 4.4 à 4.5 », demande de recompter les cinq derniers chantiers clos | rien au guide : la consigne existe. Au projet : ce recomptage, qu'il n'a pas fait |
| Le vérifieur est faux dans un worktree neuf | deux échecs de trop sur quatre, pour une vérification de 904 s ; verts une fois recopiés les dates et un fichier ignoré | skill chantier, étape 1 bis, pour les fichiers ignorés (0009, E-32) ; rien pour les dates de fichier, que git ne garde pas | E-131 ; rien de plus (Tranché) |
| Un petit chantier a un plancher de coût | une ligne changée : 129 pour 40 estimés, dont 124 de contexte ; second cas, 95 sur 156 | 0058 : l'estimation par rôle part de coûts constatés, plancher compris | rien : au projet, `M58-1`, puis `M73-1` si son `CLAUDE.md` pèse dans ce contexte |
| Une session arrêtée par une erreur réseau, deux commits non poussés | 1 cas, rien perdu, reprise par un message | aucune | rien : la note d'échec a suffi, premier cas |
| Un fichier source avalé par `.gitignore` : un motif sans `/` initial, écrit pour une page générée, vaut aussi pour son gabarit | 1 fichier, trouvé par `git check-ignore -v` ; un clone neuf ne peut pas générer la page | aucune | E-132 ; rien de plus : premier cas. Au projet : ancrer le motif, suivre le gabarit |

### Lu ailleurs

| Point | Mesure | Fiche qui le couvre | Suite |
|---|---|---|---|
| Estimations dépassées | 0345 : ×3,23 ; 0352 : ×2,60 ; 0356 : ×1,92 ; 0351 : ×1,10 au harnais, ×2,67 à l'outil (668 pour 250) | 0034, 0058 | rien : au moins une des estimations datait de l'ancienne unité, selon sa fiche ; le recomptage ci-dessus la corrige |
| Quinze actions de la section à paraître ni notées, ni annoncées comme remises | section « Migrations » | 0082 | rien : le signal au démarrage du projet les rappelle |
| `--depuis-date` du jour même saute toute la journée : git complète une date sans heure par l'heure courante | `git rev-list -1 --before=2026-12-30` rend `bf436e3`, la tête ; avec `00:00`, `593d330`, 23 commits plus tôt | 0057, sans ce cas | E-133 ; chantier 0089 |
| L'outil d'inscription redonne une lettre déjà prise au registre quand une clé de la liste n'est pas une lettre seule | il aurait donné A ; lettre E imposée à l'appel, sans changer le code | 0057 : limite connue pour une lettre retirée, pas pour ce cas | E-133 ; chantier 0089 |

## Mesure de 0082

Première migration d'un projet sans copie depuis la section qui lui est destinée, de 4.1 à 4.8 :

- **246 milliers de tokens**, contre 814 au projet D : `cout_chantier.py <transcription> --jusqua 2026-12-30T10:17:30Z`, une
  session, aucun sous-agent.
- Actions de la section 4.8 : quatre notées, trois remises à plus tard et laissées sans note, comme le dit la section. Le
  journal n'en signale aucune classée à la main ; il ne le mesure pas.
- Pas à périmètre égal : le projet D avait noté 20 actions, le projet E en a traité 7, plus les lignes sans identifiant.

## Actions de migration

Section « Migrations » : 22 dues, 18 non notées, 2 mesures non revenues.

| Action | Statut lu | Mesure | Suite |
|---|---|---|---|
| `M60-1` | non notée | sans objet | rien : rappelée au démarrage, due après `M42-1` |
| `M62-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M68-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M68-2` | non notée | sans objet | rien : rappelée au démarrage |
| `M68-3` | non notée | sans objet | rien : rappelée au démarrage |
| `M54-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M71-1` | non notée | non revenue | rien : rappelée au démarrage ; la mesure porte sur la CI, que le projet n'a pas |
| `M71-2` | non notée | sans objet | rien : rappelée au démarrage |
| `M58-1` | non notée | sans objet | rien : rappelée au démarrage ; utile au plancher de coût, voir le tri |
| `M77-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M72-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M73-1` | non notée | non revenue | attendue : c'est le projet qui manque encore à cette mesure (0086) |
| `M79-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M74-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M69-1` | non notée | sans objet | rien : rappelée au démarrage |
| `M42-1` | non notée | sans objet | rien : remise au prochain chantier de code, rappelée au démarrage |
| `M45-1` | non notée | sans objet | rien : remise à un chantier de code, rappelée au démarrage |
| `M46-1` | adaptée | sans objet | rien |
| `M46-2` | appliquée | sans objet | rien |
| `M48-1` | adaptée | sans objet | rien |
| `M49-1` | non notée | sans objet | rien : attend `M42-1` |
| `M51-1` | appliquée | sans objet | rien |

## Chantiers

Numéro réservé.

- **0089 — L'inscription d'un projet : la date du jour et la lettre**, `outils/`, défaut : une date sans heure vaut minuit, et
  une clé de la liste qui n'est pas une lettre seule arrête l'inscription.

## Tranché

- 2026-12-30, l'auteur du dépôt, au questionnaire de cette fiche : vérifieur faux dans un worktree neuf, « Tel quel » ; outil
  d'inscription, « Réserver 0089 ».
- 2026-12-30, l'auteur du dépôt, sur la lettre du projet : « donne une lettre non prise ».
