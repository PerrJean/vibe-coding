# 0048 — Refacto au fil des chantiers

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-09` | 250 | 303 | `claude-opus-5-5` |

Méthode : texte seul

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

Écrite par la session à partir de la consigne de la session maître, de 0050 et de 0047, puis
relue avant l'écriture par un sous-agent neuf (rôle spec) : 12 points, dont 5 bloquants (ordre
entre tests et commit de refacto ; imports des tests ; trace sans backlog ; poids sans contrôle ;
« fichier du chantier » pour un fichier neuf), tous repris ci-dessous.

1. **Section nouvelle « Mise en commun (à l'essai) »**, après « Texte seul » :
   - au deuxième cas réel d'une même logique (règle du `CLAUDE.md` du projet, renvoyée sans être
     répétée), le chantier crée le module partagé, ou exporte la fonction d'un fichier existant ;
     les fichiers du chantier sont ceux que sa spec crée ou modifie, et les leurs passent au module ;
   - **quand** : avant les tests du chantier (entre les étapes 4 et 5), en un commit à part, sur
     la suite existante ; une ligne « remplacer » intégrée à l'étape 3 y entre aussi. Découverte
     au code : le codeur s'arrête et le dit, la mise en commun se fait alors en un commit à part ;
   - **remplacement petit** : les copies hors des fichiers du chantier sont remplacées d'un coup
     seulement si cinq conditions tiennent, chacune vérifiée par une commande collée dans la
     fiche : (1) corps identiques, comparés par un outil ; (2) 3 fichiers au plus ; (3) 30 lignes
     changées au plus, module neuf compris, tests exclus, par `git diff --stat` avant le commit ;
     (4) chaque copie appelée par un test, vert avant et après ; (5) aucun écran dont le poids
     monte, par le contrôle de poids du projet, sinon la carte de la skill architecte, ni l'un ni
     l'autre : la condition tombe ; aucun écran dans le diff (`git diff --name-only`) : sans objet. Une condition qui ne tient pas : ne
     remplacer que dans les fichiers du chantier, rendre les autres fichiers à leur état
     (`git restore` sur eux seuls) et inscrire leurs copies ;
   - **copies restantes** : une ligne par copie au backlog du projet, « remplacer <X> par
     <module partagé> », colonne « touche » sur le fichier de la copie ; sans backlog, dans la
     section « Reste » de la fiche ;
   - **commit de refacto** : aucun changement de comportement ; les tests verts à l'état de
     référence le restent ; dans les fichiers de test, seules des lignes d'import changent. Puis
     les commits des retours de l'humain et du reste du chantier ;
   - **calibrer** : les seuils 3 et 30 sont des valeurs de départ ; la clôture relève chaque
     remplacement fait (fichiers, lignes) et chaque remplacement refusé (condition tombée).
2. **Étape 1, Idées** : les lignes de refacto et les retours de l'humain comptent parmi les idées
   croisées par « touche » ; des retours de l'humain hors backlog se lisent au lieu que nomme le
   projet, sinon se demandent. Sans backlog : les lignes « remplacer » des sections « Reste » du
   registre, relevées de même par une commande.
3. **Étape 3, idées** : le texte actuel est remplacé. Option recommandée « intégrer » pour une
   ligne de refacto ou un retour de l'humain qui touche un fichier du chantier, et pour une idée
   de la plus petite classe d'effort ; « repousser » pour les autres. Une idée : une question,
   intégrer, repousser, écarter. Plus d'une : une question à deux options, « les
   recommandations » (choix de chaque idée écrit en texte avant l'appel) puis « idée par idée »,
   qui ouvre une question par idée, quatre par appel. « Écarter » : la raison de l'utilisateur,
   en texte libre.
4. **Étape 6** : renvoi à la section pour la découverte au code.
5. **Étape 7** : à la troisième CI rouge de suite avant une revue, texte seul compris, s'arrêter,
   écrire le constat dans la fiche (les trois rouges et leur cause) et demander à l'utilisateur ;
   un rouge que porte déjà la principale ne compte pas (il suit la règle existante), une CI verte
   remet le compte à zéro, un rouge ne compte pas comme tour de revue. Grille : chantier avec
   refacto, deux diffs jugés à part ; le commit de refacto ne change aucune assertion, vu par
   `git diff -U0` sur ses fichiers de test ; chaque condition du remplacement petit a sa commande
   dans la fiche.
6. **Étape 10** : la clôture relève les remplacements faits et refusés ; une ligne « remplacer »
   intégrée passe « faite » comme toute idée intégrée.
7. **Texte seul, étape 4** : par exception à l'étape 4, la session écrit la spec ; un sous-agent
   neuf (rôle spec) la relit avant l'écriture contre la fiche et la consigne ; la session reprend
   ce qu'il trouve, note dans la fiche « spec relue » avec le nombre de points repris, puis la
   fait valider par l'utilisateur au questionnaire de l'étape 3.
8. **Version** : chantier 1.11 ; une ligne dans « À paraître » du CHANGELOG ; dans
   `guide/migration.md`, « De 4.7 à la version suivante », une phrase au paragraphe `global/` :
   un projet qui tient un backlog lui donne un type de ligne pour ces remplacements s'il n'en a
   pas.

### Critères

- A1 : la section dit les cinq conditions, chacune avec sa commande ou sa mesure, les seuils 3 et
  30 comme valeurs de départ, ce qui compte dans les 30 lignes, et ce qui se passe quand une
  condition ne tient pas.
- A2 : une copie non remplacée laisse une trace que l'étape 1 d'un chantier futur retrouve, par
  « touche » au backlog, ou sans backlog par une commande sur le registre.
- A3 : le commit de refacto précède les tests et le code du chantier ; la revue vérifie qu'il ne
  change aucune assertion.
- A4 : la règle du deuxième cas réel est renvoyée au `CLAUDE.md` du projet, pas répétée ; le
  backlog, son type de ligne et `REVIEW.md` ne sont pas décrits dans la skill.
- A5 : à plus d'une idée, la question tient dans les quatre options de l'outil, réponse idée par
  idée comprise ; l'ancien texte de l'étape 3 ne subsiste pas.
- A6 : la troisième CI rouge de suite arrête le chantier avant la revue, constat écrit ; ce qui
  remet le compte à zéro est dit.
- A7 : un chantier de texte seul ne part pas à l'écriture sans spec relue, notée dans la fiche.
- A8 : `python outils/controler_versions_skills.py` accepte 1.10 → 1.11 ; `python
  .githooks/garde_publication.py --disque` sort en 0.

Écriture : `global/skills/chantier/SKILL.md` (1.10 → 1.11), `CHANGELOG.md` (« À paraître »),
`guide/migration.md` (paragraphe `global/` de « De 4.7 à la version suivante »). Étapes 5 et 6
sautées (texte seul).

CI de la branche, verifier-depot 48281601745, sur `9f0ad2e` : verte (`gh run watch 48281601745
--exit-status`, code 0).

Revue (sous-agent neuf, diff contre la spec, sans cassure) : un tour, PASSE ; A1 à A8 tenus.
Sept remarques reprises : validation de la spec quand le questionnaire de l'étape 3 est déjà
posé ; une ligne « remplacer » d'un « Reste » nomme le chemin de la copie, et se marque « faite
(<id>) » à l'intégration ; l'étape 9 committe aussi les fichiers du remplacement petit ; le commit
de refacto est fait par un sous-agent de rôle code ; la spec nomme la mise en commun due ; la
raison d'un « écarter » par le champ libre de la question ; deux mentions au CHANGELOG.

Après : `python outils/controler_versions_skills.py --base main` : « `chantier` : 1.10 → 1.11,
mineure ; accepté » ; `python .githooks/garde_publication.py --disque` sort en 0.

Tours, tableau ajouté le 2026-12-28 d'après ce texte (registre/0079) :

| Tour | Verdict |
|---|---|
| 1 | PASSE |

Clôture, `python -I modele/outils/cout_chantier.py --branche chantier/0048`, relevé avant le
commit de clôture (l'intégration de main, l'envoi et « prêt » n'y sont pas) :

```
total : 303 (302549 tokens : entrée, création de cache, sortie)
cache : 4832 (4831891 tokens lus en cache, hors total)
contexte le plus long : 167 (166588 tokens), session
rôles :
  session : 157 (156851)
  spec : 54 (53941)
  revue : 92 (91757)
reprise : 0 %, aucune revue NE PASSE PAS
```

Au-dessus de l'estimation (×1,21). Cause de l'écart : aucune des quatre valeurs de la convention
ne convient : l'estimation brute sous-comptait la revue (92 pour 50) et la relecture de la spec
(54 pour 40, comptée avec l'écriture). La relecture de la spec avant l'écriture a trouvé cinq
bloquants que la revue n'a pas eu à trouver : un tour de revue, contre trois pour 0042 et deux
pour 0044.

Écart médian recalculé, `python -I modele/outils/cout_chantier.py --ecart registre`, 0048
comprise (retenus : 0037 ×0,22, 0038 ×0,54, 0039 ×0,74, 0046 ×2,08, 0048 ×1,21) : ×0,74,
inchangé.

## Reste

- Calibrer les seuils 3 fichiers et 30 lignes : au premier chantier du projet A qui touche un
  fichier de ses treize idées de refacto, relever les remplacements faits et refusés (registre/0050,
  dernière ligne du tri).
- Au projet A : le type de ligne « refacto » et le butoir de sa skill backlog, son `REVIEW.md`,
  l'écart « deuxième cas » contre « troisième cas » d'une de ses fiches.
- Points 2 et 3 de registre/0047 : au chantier 0049.
- Le CHANGELOG et le guide de migration sont partagés avec 0049 : à résoudre à la fusion.

## Tranché

- 2026-12-09, l'auteur du dépôt, au tri de registre/0050 : 0048 couvre les points 1, 2 et 5 du
  complément du projet A et les points 1, 4 et 5 de 0047 ; tout à l'essai ; la skill backlog et
  `REVIEW.md` restent au projet.
- 2026-12-09, l'auteur du dépôt, registre/0047 : point 4, « Trois, puis s'arrêter ».
- 2026-12-09, l'utilisateur, au questionnaire de l'étape 3, « question par question » : spec de
  texte seul écrite par la session et relue par un sous-agent neuf ; question des idées groupée
  (« les recommandations » ou « idée par idée »), puis une question par idée ; écran touché sans
  mesure de poids : la condition 5 tombe. Spec validée avec ces trois réponses.
