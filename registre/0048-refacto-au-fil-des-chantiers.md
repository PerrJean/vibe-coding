# 0048 — Refacto au fil des chantiers

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 250 | | `claude-opus-5-5` |

Ouvert le 2026-12-09, réservé par registre/0050 (« Chantiers »), qui remplace registre/0047 pour
ses points 1, 4 et 5. Échec : E-89. Session à part d'une session maître, branche
`chantier/0048`, partie de main `847d8b7`. En parallèle : 0049 (skill architecte, construire-ecran
et leurs outils) ; seuls le CHANGELOG et le guide de migration sont partagés.

Texte seul (skill chantier 1.10, « Texte seul (à l'essai) ») : une skill sans script, la fiche, le
CHANGELOG, le guide de migration. Estimation brute, sans l'écart médian, point par point : méthode
de mise en commun et garde-fou 70 ; commits séparés et grille de revue 20 ; points 1, 4 et 5 de
0047 30 ; spec et sa relecture 40 ; CHANGELOG et migration 20 ; revue 50 ; fiche et clôture 20.
Somme 250. Étapes 5 et 6 sautées ; à leur place, la garde et le contrôle des versions des skills.

Écart médian, pour mémoire, `python -I modele/outils/cout_chantier.py --ecart registre`
(2026-12-09) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0025, clos 2026-12-08 : cout_estime 50, cout_reel 668, ×13,36
  0037, clos 2026-12-08 : cout_estime 802, cout_reel 180, ×0,22
  0038, clos 2026-12-08 : cout_estime 855, cout_reel 464, ×0,54
  0039, clos 2026-12-08 : cout_estime 543, cout_reel 403, ×0,74
  0046, clos 2026-12-09 : cout_estime 352, cout_reel 732, ×2,08
médiane : ×0,74
chantiers clos écartés :
  0006, clos 2026-11-27 : non recomptée
  0018, clos 2026-12-08 : partielle
  0042, clos 2026-12-09 : partielle
  0043, clos 2026-12-09 : partielle
  0044, clos 2026-12-09 : partielle
```

Découpe : un seul mécanisme, le texte de la skill chantier ; chantier gardé entier. Idées du
backlog : ce dépôt n'en tient pas. Architecte : non requis (texte seul, aucun code).

État de référence : `python .githooks/garde_publication.py --disque` sort en 0 sans message ;
`python outils/controler_versions_skills.py` : « aucune skill modifiée, accepté ».

## Constat

Au projet A, deux audits d'architecture ont trouvé douze définitions identiques en deux ou trois
copies et tiré treize idées de refacto, une par fichier (colonne « touche ») ; la grille du
backlog les classe du 9e au 47e rang sur 49, car elle note l'intérêt pour l'utilisateur. Aucune
règle ne met le code en commun au fil des chantiers (E-89). Le projet A a écrit une méthode,
validée par l'auteur, seuils à calibrer : registre/0050, « Tri », lignes « Refacto au fil des
chantiers » et « Deuxième cas contre troisième cas ».

Restes de la vague 0042 à 0044 (registre/0047) : spécifications de texte seul écrites sans
relecture, trous trouvés à la revue (0042 trois tours, 0044 deux) ; aucune borne aux CI rouges
avant la revue ; question groupée des idées trop large pour les quatre options de l'outil.

## Discipline (entrer)

1. **Échec** : E-89, vécu, un seul projet ; registre/0047 pour les restes (0042, 0043, 0044).
   Tout entre « à l'essai ».
2. **Plus léger** : aucun script ne sait qu'une logique a un deuxième cas réel, ni ce qu'est un
   corps identique dans le langage d'un projet ; les cinq conditions du garde-fou, elles, se
   vérifient chacune par une commande. Le reste est une consigne de la skill.
3. **Pour qui** : chantier de code mené par la skill chantier, dans un projet qui tient un
   backlog ou non. Lieu : la skill.
4. **Un seul endroit** : la règle « pas d'abstraction avant le deuxième cas réel » reste au
   `CLAUDE.md` du modèle, la skill y renvoie sans la répéter. Le type de ligne « refacto », le
   butoir et `REVIEW.md` restent au projet (Tranché de 0050). Les points de 0047 complètent les
   étapes 3, 4 et 7 et « Texte seul », sans règle nouvelle ailleurs.
5. **Forme** : impératif.

## Spec

Écrite par la session à partir de la consigne de la session maître, de 0050 et de 0047.

1. **Section nouvelle « Mise en commun (à l'essai) »**, après « Texte seul » :
   - au deuxième cas réel d'une même logique (règle du `CLAUDE.md` du projet), le chantier crée
     le module partagé, ou exporte la fonction d'un fichier existant ;
   - **remplacement petit** : il remplace toutes les copies d'un coup seulement si cinq
     conditions tiennent, chacune vérifiée par une commande collée dans la fiche : corps
     identiques comparés par un outil ; 3 fichiers au plus ; 30 lignes changées au plus
     (`git diff --stat`) ; chaque copie appelée par un test vert avant et après ; aucun écran dont
     le poids monte. Les trois premières et le « avant » se vérifient avant d'écrire, le reste
     sur le commit de refacto ; une condition qui ne tient pas : remplacer la seule copie du
     fichier du chantier (ou n'exporter que depuis lui) ;
   - **copies restantes** : une ligne par copie au backlog du projet, « remplacer <X> par
     <module partagé> », colonne « touche » sur le fichier de la copie ; le chantier qui touchera
     ce fichier la reprendra par l'étape 1 ; sans backlog : la section « Reste » de la fiche ;
   - **deux commits** : d'abord celui de refacto, sans changement de comportement, aucun test
     attendu changé, les tests qui passaient toujours verts ; puis celui des retours de
     l'humain et du reste du chantier ;
   - **calibrer** : les seuils 3 et 30 sont des valeurs de départ ; la clôture relève chaque
     remplacement fait, ses fichiers, ses lignes, ses conditions.
2. **Étape 1, Idées** : les lignes de refacto et les retours de l'humain comptent parmi les idées
   croisées par « touche ».
3. **Étape 3, idées** : option recommandée « intégrer » aussi pour une ligne de refacto ou un
   retour de l'humain qui touche un fichier du chantier. Plus d'une idée : la question groupée
   n'a que deux options, « les recommandations » (le choix recommandé de chaque idée écrit en
   texte avant l'appel) puis « idée par idée », qui ouvre une question par idée (intégrer,
   repousser, écarter), quatre par appel.
4. **Étape 6** : le codeur fait d'abord la mise en commun et les lignes de refacto intégrées, en
   un commit à part, puis le reste ; renvoi à la section.
5. **Étape 7** : à la troisième CI rouge de suite avant une revue, s'arrêter, écrire le constat
   dans la fiche (les trois rouges et leur cause) et demander à l'utilisateur ; un rouge ne
   compte pas comme tour de revue. Grille : chantier avec refacto, deux diffs jugés à part ; le
   commit de refacto ne change aucun test attendu, vu par une commande sur ses fichiers de test ;
   chaque condition du remplacement petit a sa commande dans la fiche.
6. **Étape 10** : la clôture relève les remplacements faits et leur taille.
7. **Texte seul, étape 4** : la spec, écrite par la session, est relue par un sous-agent neuf
   avant l'écriture, contre la fiche et la consigne, et la session reprend ce qu'il trouve.
8. **Version** : chantier 1.11 ; une ligne dans « À paraître » du CHANGELOG ; dans
   `guide/migration.md`, « De 4.7 à la version suivante », une phrase au paragraphe `global/` :
   un projet qui tient un backlog lui donne un type de ligne pour ces remplacements s'il n'en a
   pas.

### Critères

- A1 : la section dit les cinq conditions, chacune avec sa commande ou sa mesure, les seuils 3 et
  30 comme valeurs de départ, et ce qui se passe quand une condition ne tient pas.
- A2 : une copie non remplacée laisse une trace que l'étape 1 d'un chantier futur retrouve par
  « touche » (ou, sans backlog, dans la fiche).
- A3 : le commit de refacto précède celui des retours, et la revue vérifie qu'il ne change aucun
  test attendu.
- A4 : la règle du deuxième cas réel est renvoyée au `CLAUDE.md` du projet, pas répétée ; le
  backlog, son type de ligne et `REVIEW.md` ne sont pas décrits dans la skill.
- A5 : à plus d'une idée, la question tient dans les quatre options de l'outil, réponse idée par
  idée comprise.
- A6 : la troisième CI rouge de suite arrête le chantier avant la revue, constat écrit.
- A7 : un chantier de texte seul ne part pas à l'écriture sans spec relue.
- A8 : `python outils/controler_versions_skills.py` accepte 1.10 → 1.11 ; `python
  .githooks/garde_publication.py --disque` sort en 0.

## Tranché

- 2026-12-09, l'auteur du dépôt, au tri de registre/0050 : 0048 couvre les points 1, 2 et 5 du
  complément du projet A et les points 1, 4 et 5 de 0047 ; tout à l'essai ; la skill backlog et
  `REVIEW.md` restent au projet.
- 2026-12-09, l'auteur du dépôt, registre/0047 : point 4, « Trois, puis s'arrêter ».
