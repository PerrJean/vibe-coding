# 0082 — Migrer un projet qui n'a pas copié le modèle

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `guide` | `en cours` | 400 | | `claude-opus-5-6` |

Méthode : texte seul
Mesure : partielle (session maître)

Ouvert le 2026-12-28, réservé par registre/0081 (tri, « Chantiers »). Mené par la session maître, sur la branche
`chantier/0082`, pendant que 0074 se mène dans une session à part.

## Constat

- Le projet D suit la méthode sans avoir copié le modèle : vérifieur et crochets propres. Sa migration de 4.2 à 4.8 a
  classé chaque ligne du guide à la main : 11 actions écartées sur 20 notées, un chantier de 814 milliers de tokens pour
  450 estimés (registre/0081).
- La marche à suivre compare des fichiers copiés (`git diff --no-index <fichier du projet> <dépôt>/modele/<fichier>`) :
  sans copie, l'étape n'a pas d'objet. La plupart des lignes disent quel fichier reprendre, pas quel service il rend.
- Le projet D a noté `écartée` deux actions seulement remises à plus tard (`M42-1`, `M49-1`). Une action notée n'est plus
  rappelée au démarrage (`outils/migrations.py`, `ligne_migration`) : le rappel est perdu.
- Le gabarit du journal porte une ligne « Migrations comprises à la copie ». Recopiée dans un projet qui n'a rien copié,
  elle marque comme appliquées des actions qu'il n'a pas faites. Le projet D l'a vu et l'a retirée.

## Discipline

Sans objet : `guide/` est une doc, aucune règle de `modele/` ni de `global/` n'entre, ne monte ni ne sort.

## Estimation

`python modele/outils/cout_chantier.py --ecart registre`, méthode « texte seul » : écart médian ×1,30 ; médianes : session
231, spec 95, revue par tour 92, 1 tour.

- session : 150, une section, une colonne de 20 cellules, la fiche, le CHANGELOG ;
- spec : 90, une relecture, le guide entier à lire ;
- tests, code : 0, sans objet ;
- revue : 160, deux tours : chaque cellule est une affirmation à vérifier ;
- corrections, essai, autre : 0.

Somme : 400.

Étapes 5 et 6 sautées (texte seul) ; à leur place, la garde et la lecture du guide par `outils/migrations.py`. Ce dépôt n'a
pas de backlog. `git grep -n "remplacer .* par" registre` : aucune ligne « Reste » ne vise `guide/migration.md`.

## Spec

Fichiers : `guide/migration.md`, `CHANGELOG.md`, cette fiche.

1. **Section nouvelle « Projet qui n'a pas copié le modèle »**, entre « La marche à suivre » et la première section de
   version. Une phrase dit à qui elle s'adresse : un projet qui suit la méthode avec ses propres outils. Puis ce qui
   change dans la marche à suivre, le reste valant tel quel :
   1. point 3, la version : pas de journal, le créer depuis le gabarit, sans la ligne « Migrations comprises à la copie » ;
      sans tampon, partir de la version dont le projet suit la méthode, à défaut de la première section du guide ;
      le tampon se pose à la fin, à la version atteinte ;
   2. point 4, la comparaison : remplacer la comparaison des fichiers par celle des services, avec la table du point 2 ;
      pour chaque ligne d'une section, trois cas : le projet a l'équivalent et il fait déjà ce que dit « Ce qui change » ;
      il l'a sans le faire, l'ajout se fait dans l'équivalent ; il ne l'a pas, la colonne « Sans objet » décide, et un
      service manquant qui n'est pas sans objet se propose à l'humain, jamais ajouté d'office ;
   3. point 7, la note : équivalent en place ou complété, `adaptée`, en le nommant ; sans objet ou refusée, `écartée`, avec la
      raison ; remise à plus tard, ne rien noter : le signal au démarrage la rappelle.
2. **Table des services**, dans cette section, une ligne par fichier du modèle ou groupe de fichiers : fichier, service
   rendu, équivalents fréquents, sans objet quand. Couvre tous les fichiers de `git ls-files modele`. Elle sert aux
   sections de version dont les lignes n'ont pas d'identifiant (de 4.3 à 4.7).
3. **Quatrième colonne « Sans copie du modèle »** dans les deux tables d'actions (4.7 à 4.8, à paraître) : pour chaque
   action, ce qu'elle apporte en une phrase, puis « Sans objet : » et le cas. L'action retirée porte « sans objet ».
4. **Convention des identifiants** (section « De 4.7 à 4.8 ») : une action nouvelle remplit cette colonne ; un fichier nouveau
   de `modele/` ajoute sa ligne à la table des services.
5. **CHANGELOG**, « À paraître » : une entrée.

Contraintes de lecture : `outils/migrations.py` lit les trois premières cellules d'une ligne dont la première est un
identifiant seul. La colonne nouvelle vient donc en quatrième, et aucune première cellule de la table des services n'est
un identifiant seul. Aucune cellule ne contient de barre verticale.

Hors périmètre : `outils/migrations.py`, un statut « reportée » ou « sans objet » au journal, les skills, `modele/`.

### Critères

- C1 : les actions que lit `outils/migrations.py` (identifiant, version cible, à faire, mesure) sont identiques avant et après.
- C2 : chaque action a sa quatrième cellule, remplie ; chaque ligne de table a autant de cellules que son en-tête.
- C3 : chaque fichier de `git ls-files modele` est couvert par une ligne de la table des services.
- C4 : rejeu sur le projet D : pour ses 20 actions notées, la colonne mène au même classement que le sien, ou l'écart
  s'explique ; compte rendu dans la fiche, sans rien écrire dans le projet.
- C5 : `python .githooks/garde_publication.py --disque` sort en 0.

## Mesure

À la prochaine migration d'un projet sans copie : actions classées par la seule colonne, actions classées à la main,
tokens du chantier. Attendu : moins d'un quart classées à la main ; 814 milliers de tokens au projet D.
