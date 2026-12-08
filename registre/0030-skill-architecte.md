# 0030 — Skill architecte : structurer le code avant de l'écrire

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `ouvert` | 90 | | |

Constat mineur du projet A, transmis le 2026-12-08 : il y a des plafonds (poids compressé par
écran, lignes par fichier), mais personne ne propose à l'avance comment découper. Le découpage se
voit après coup.

## Constat

Chiffres relevés par le projet A.

- Un écran pesait 96 473 octets le 2026-12-05, avec la réserve « la prochaine fonction
  dépassera » ; le contrôle l'a ensuite bloqué à 102 530 octets (plafond : 100 000).
- Embarquer la police de la charte le porterait à environ 145 000 octets : elle n'est pas
  embarquée.
- Une partie d'un écran devient une page à part sur un retour d'usage, pas sur un plan.
- Le plafond de lignes n'est pas en cause : le plus gros fichier de l'app fait 361 lignes.
- Le document de structure du projet fait 1 404 lignes : trop long pour servir de carte.
- Dans `global/skills/`, la seule mention du découpage est réactive (revue-ecran : « sinon
  l'écran se découpe ou se réduit »).

Cause supposée : les plafonds mesurent et bloquent, rien ne prévoit ; chaque chantier ajoute son
code là où c'est le plus simple.

## Proposition

- **Quand** : à l'ouverture d'un projet (carte initiale : blocs, responsabilités, sens des
  dépendances, budget de taille et de poids de chacun) ; au début de chaque chantier qui écrit du
  code, avant le premier fichier (fichiers touchés ou créés, où vit chaque responsabilité
  nouvelle, poids et taille prévus après le chantier, ce qui mérite son fichier, son module ou un
  chargement à part) ; sur alerte, `./verifier` avertissant à 80 % d'un plafond ; au deuxième cas
  réel d'une même logique ; à chaque passation de vague (les cinq éléments les plus proches de
  leur plafond, les doublons, une dépendance à contresens).
- **Ce qu'elle rend** : une carte de structure d'une page, calculée par un script (taille et
  poids de chaque bloc face à son budget, en %) ; pour chaque décision, deux ou trois options
  chiffrées et une recommandation ; des questions à l'humain seulement quand la structure change
  quelque chose de visible pour lui, le reste tranché par la grille et inscrit au registre.
- **Sans être juge et partie** : le regard vient d'un sous-agent neuf, qui reçoit la carte
  mesurée et le plan du chantier, pas les conclusions de la session qui code. Un fichier dédié
  n'est pas une abstraction : séparer une responsabilité est permis dès le premier cas, seule
  l'interface commune attend le deuxième.

## À tester

- Attendu, sur une vague du projet A : aucun plafond atteint par surprise (chaque dépassement
  annoncé par l'avertissement à 80 % au moins un chantier avant) ; aucun découpage fait dans
  l'urgence d'un contrôle rouge.
- Essai : le projet A, sur commande de cette fiche.

## Tranché

- 2026-12-08, l'auteur du dépôt : « Skill à part, appelée » : une skill architecte, appelée par
  chantier et construire-ecran avant le premier fichier ; `./verifier` avertit à 80 % d'un
  plafond et renvoie à la skill. Elle passe par la discipline d'entrée (session « tour de
  contrôle ») avant d'être écrite.
