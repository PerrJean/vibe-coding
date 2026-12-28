# 0054 — Moins de tours de revue : casser aux bons endroits, refuser pour un vrai défaut

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-26` | 500 | 652 | `claude-opus-5-6` |

Méthode : texte seul

Ouverte le 2026-12-10 sous le titre « La cassure faite par l'agent des tests, avant la revue »,
réécrite le 2026-12-17, non lancée. Origine : le rapport d'usage de Claude Code (Insights) du
2026-12-04 au 2026-12-10, puis la remesure de l'essai Sonnet (registre/0063). Liens : E-82, E-95,
registre/0043, registre/0058.

## Pourquoi la réécrire

La première version confiait à l'agent des tests une passe de cassures avant la revue. Le projet A l'a
pratiquée sans l'attendre, menée par la session, dans huit chantiers (0074, 0077, 0082, 0084, 0085,
0089, 0090, 0092 de son registre). Résultat : aucun n'a passé la revue au premier tour, et la médiane
reste à 3 tours, comme sans elle (registre/0063). La passe seule ne suffit pas.

## Constat

Ce que les relecteurs ont trouvé après la passe (clôtures des fiches du projet A,
`git show main:<fiche>`) :

| Famille | Exemples | Fiches |
|---|---|---|
| Bornes et égalités | `<` contre `<=`, premier et dernier jour, départage de deux valeurs égales | 0074, 0084, 0085, 0086 |
| Absent, `null`, mauvais type, nom hérité | champ absent contre `null`, montant en nombre, `__proto__` | 0077, 0084, 0086, 0087 |
| Cas combinés | identiques à trois et plus, groupes partagés, ordre des entrées | 0085, 0092 |
| Branches hors de la liste des gardes | choix pris par le codeur ou la session, garde héritée d'un module commun | 0074, 0085, 0087 |
| Geste réel de l'utilisateur | étape absente de la doc, essai coupé puis repris | 0090 |

Deux causes, distinctes :
1. **La passe vise à côté** : les branches du code et les gardes de la spec, pas ces cinq familles. Dans
   0087, elle a porté sur une implémentation de référence, pas sur le code réel.
2. **Le verdict coûte un tour pour un test manquant.** À l'étape 7, une cassure qu'aucun test ne voit est
   un problème de la liste, donc un NE PASSE PAS et un tour complet. Dans 0082, 0084, 0086 et 0092, chaque
   NE PASSE PAS porte sur des tests manquants, le code étant jugé juste par la fiche : 10 refus sur 11
   tours de revue. Un relecteur neuf trouve toujours une cassure de plus (0092). Réserve : au premier
   tour de 0084, une remarque a aussi fait corriger le code (un élément `null` arrêtait le programme).

## À faire

Skill chantier, étapes 5 et 7 ; à trancher au questionnaire du chantier.

- **A. Le verdict sépare défaut et test manquant** (recommandé). Un défaut de code, un écart à la spec ou
  un problème de sécurité : NE PASSE PAS, nouveau tour, comme aujourd'hui. Seulement des tests
  manquants, le code étant juste : PASSE SOUS RÉSERVE. Chaque test s'ajoute, la cassure du relecteur est
  rejouée et doit rougir, la CI repasse au vert, sans nouveau tour. Si un test ajouté oblige à changer
  le code, un nouveau tour est dû (il l'aurait été au premier tour de 0084).
- **B. La passe avant la revue vise les cinq familles** (recommandé). L'agent des tests, repris et non
  relancé à neuf, casse le code réel une fois vert, une cassure à la fois, et rend un tableau « famille →
  cassure → test qui rougit ». Une famille sans objet se dit. Le relecteur reçoit le tableau et cherche
  ailleurs. Pour un texte d'installation ou une commande, dérouler le geste pas à pas.
- **C. Le contrôle croisé pour un calcul pur** (option). Une version naïve de la spec, écrite dans les
  tests, comparée au code sur des milliers de petits cas à graine fixe. Proposé par 0092, essayé nulle
  part : à n'employer que si la spec nomme un calcul sans entrée ni sortie.
- Tout choix pris hors plan par le codeur ou la session reçoit son test au moment où il est pris (0085).
- Passer par `DISCIPLINE-DES-REGLES.md` : entrée « à l'essai ».

Risque de A : un défaut de code que seul un tour de plus aurait vu. Garde-fou : le relecteur dit
explicitement « code juste » pour rendre PASSE SOUS RÉSERVE, et la mesure compte les défauts trouvés
après la clôture.

- Complété par registre/0070 (E-105) : une doublure d'une API du navigateur se vérifie une fois contre le
  vrai navigateur avant les tests ; une spec qui réutilise une règle existante liste les cas de cette
  règle. L'agent des tests n'écrit pas de version complète pour valider ses tests : la version naïve de
  l'option C suffit, et chaque série de tests prend un agent neuf (472 pour 170 et 815 pour 266 estimés).
- Complété par registre/0070 : la référence de la mesure devient les onze chantiers de sa section
  « Référence de 0054 » (médiane 2 tours, 2 sur 11 au premier tour), le projet A ayant changé sa revue
  et ses modèles depuis registre/0063.
- Complété par registre/0070, « Seconde lecture » : huit chantiers de plus, 3 sur 19 au premier tour en tout.
  Trois se sont clos sur un NE PASSE PAS repris sans second tour, dont deux avec des défauts de code : dire
  dans la skill quand un second tour est dû. Le brief de l'agent des tests donne le dossier de ses sorties.

## Lancement

Lancée le 2026-12-26 avec registre/0066, en session à part, skill chantier 1.14, branche
`chantier/0054` (worktree du harnais, branche renommée). Texte seul : une skill sans script, guide de
migration, `ECHECS.md`, CHANGELOG, registre. Étapes 5 et 6 sautées ; à leur place, la garde et le
contrôle des versions des skills. Découpage : non proposé, « en un chantier » est déjà tranché.
Backlog : aucun ; aucune ligne « remplacer » ne touche la skill. Architecte : non requis (aucun code).

Estimation brute, sans l'écart médian : 500 (session 240, relecture de la spec 120, revue en deux tours
140 ; comparable : registre/0061, 418 en un tour). Écart médian pour mémoire, `python -I
modele/outils/cout_chantier.py --ecart registre` : ×1,20.

État de référence : `python .githooks/garde_publication.py --disque` sort en 0 ; `python
outils/controler_versions_skills.py` : « aucune skill modifiée, accepté » ; `wc -w
global/skills/chantier/SKILL.md` : 4185.

Relevé en plus, fiches du projet A à `4995dac` (lecture seule) :
- un tour de revue coûte 189 milliers de tokens en moyenne (7 383 pour 39 tours, tableaux de registre/0070) ;
- 0124, clos sur un NE PASSE PAS repris : ses reprises, relues avec 0125, cachaient un défaut de plus ;
- 0116 : la correction du tour 3 a créé une perte de donnée, vue au tour suivant ;
- 0118 et 0123 : le relecteur dit « code juste », seuls des tests manquent, soit deux des neuf refus de la
  dernière vague (registre/0070, « Huit chantiers de plus »).

## Discipline (entrer)

| | Verdict et second tour | Cassures par familles | Contrôle de masse | Corriger à la garde | Tests et spec |
|---|---|---|---|---|---|
| 1. Échec | E-95 | E-95 | E-106, registre/0066 | registre/0066 (0060, 0068) | E-105 ; 0095, 0099 et 0127 du projet A |
| 2. Plus léger | aucun script ne juge « code juste » | un outil de mutation dépend du langage et ne vise pas ces familles | dépend du calcul : règle | jugement : règle | jugement : règle |
| 3. Pour qui | tout chantier de code | tout chantier de code | calcul pur, analyse de texte, dates | tout chantier de code | tout chantier de code |
| 4. Un seul endroit | étape 7, renvoi à la section nouvelle | étape 6, renvoi | étape 4, renvoi | étape 7, renvoi | étapes 4 et 5 |
| 5. Forme | impératif | impératif | impératif | impératif | impératif |

Budget : la skill se charge à la demande ; `global/CLAUDE.md` et `modele/CLAUDE.md` ne bougent pas.

## Spec

Écrite avec l'option recommandée de chaque question ; une autre réponse change le point qu'elle nomme.
Spec relue par un sous-agent neuf : 12 points, 12 repris (problèmes sans verdict, conduite au troisième
tour, tour ciblé trop étroit, spec déjà écrite, mesure périmée, geste d'un texte seul, trop d'agents,
choix hors plan, défauts et tests mêlés, tableau jamais contrôlé, code non rétabli, critères vagues).

1. **Section nouvelle « Cassures et verdict (à l'essai) »** dans la skill chantier, avant « Session à
   part ». Les étapes y renvoient, sans la répéter. Elle porte les points 2 à 7.
2. **Agent des tests.** Un agent neuf par série de tests : ceux de la spec, les cassures, puis ceux de
   chaque tour de revue. Un ou deux
   tests de quelques lignes dans un seul fichier : la session les écrit elle-même. Son prompt donne en chemin
   absolu le dossier de ses sorties : le dossier temporaire de la session, sinon un dossier du worktree
   ignoré par git. Il n'écrit pas de version complète du code pour valider ses tests ; seule la version
   naïve du contrôle de masse est permise.
3. **Doublure.** Une doublure d'une API du navigateur se compare une fois au vrai navigateur, avant les
   tests qui s'en servent, sorties collées dans la fiche. Pas de vrai navigateur : l'écrire dans la fiche
   et le dire au relecteur.
4. **Cassures avant la revue.** Code vert et committé, un agent neuf de rôle tests casse le code réel par
   les cinq familles du constat : une cassure par famille et par fonction changée, au plus ; une famille
   sans objet se dit, avec sa raison. Une cassure à la fois, rétablie par l'édition inverse : `git diff
   --exit-code` sur le code sort en 0 après chacune, et avant tout commit. Cassure non vue : il ajoute le
   test, qui rougit sur la cassure et passe sur le code intact ; rouge sur le code intact, c'est un défaut,
   rendu au codeur. Il rend un tableau « famille, cassure (fichier, ligne, remplacement), test qui
   rougit », collé dans la fiche et donné au relecteur.
5. **Contrôle de masse**, écrit et joué par l'agent des cassures avant la première revue, dans trois cas que la spec nomme : un calcul pur
   (version naïve de la spec écrite dans les tests, comparée au code sur des milliers de petits cas à
   graine fixe) ; une analyse de texte, garde ou parseur (entrées tirées à graine fixe, contre la
   propriété que la garde promet) ; une règle de dates ou de périodes (balayage des cas de bord par la
   vraie tâche, sur des données d'essai et sans envoi, une suite de passages traversant un changement de
   mois et toute bascule prévue). Rejoué après chaque correction, en tirant aussi les entrées qu'elle
   touche. Nombre de cas, résultat et commande dans la fiche.
6. **Verdict**, sur la première ligne du rendu :
   - PASSE : rien, ou des remarques mineures, dites non bloquantes ;
   - PASSE SOUS RÉSERVE : le relecteur écrit « code juste », et il ne manque que des tests, un
     livrable sans code que la spec demande, ou un point de la grille sans effet sur le code. Chaque test s'ajoute, la cassure du relecteur rejouée doit rougir, la
     vérification qui juge le tour repasse au vert, sans nouveau tour. Un test ajouté qui oblige à changer
     le code vaut NE PASSE PAS ;
   - NE PASSE PAS : un défaut de code, un écart du code à la spec, un problème de sécurité, ou un doute qui nomme
     une entrée ou un chemin concret.
   Le relecteur garde ses deux ou trois cassures, hors du tableau ; il juge les « sans objet » et rejoue
   une ligne du tableau à son choix.
7. **Après un NE PASSE PAS.** Corriger à la garde : pour chaque défaut, nommer la garde ou la règle en
   défaut, chercher les autres chemins qui y mènent, corriger la garde, un test par chemin trouvé. Ajouter
   aussi les tests manquants, cassures du relecteur rejouées, et rejouer les lignes du tableau que la
   correction touche. Puis un tour est toujours dû : ciblé (agent neuf : diff des corrections, garde
   corrigée, ses appelants, liste des problèmes et de leurs chemins, critères concernés), ou complet si la
   correction sort des fichiers de code déjà relus, change la spec ou touche la sécurité. Au troisième NE PASSE
   PAS, tours ciblés compris : s'arrêter, exposer à l'utilisateur ce qui reste, ne pas clore sans sa décision.
8. **Étape 4**, spec déjà écrite comprise : une spec qui réutilise une règle existante en liste les cas,
   lus dans son code et ses tests ; chacun donne un critère, ou « sans objet » avec sa raison. Elle nomme
   le contrôle de masse dû, ou « sans objet ».
9. **Étape 6** : le codeur liste dans son rendu ses choix hors plan ; chacun reçoit son test au plus tard
   pendant les cassures, comme ceux de la session.
10. **Étape 10** : la fiche porte une ligne par tour de revue : verdict, défauts, tests manquants, et
    parmi eux ceux de la famille d'un problème du tour d'avant ou nés de sa correction.
11. **Texte seul** : la session y déroule pas à pas tout geste d'installation ou commande que le texte
    donne, avant la revue ; le relecteur rend PASSE ou NE PASSE PAS, sans réserve ; un NE PASSE PAS se
    corrige et se relit, trois tours au plus. Dans un chantier de code, ce geste entre dans la cinquième famille.
12. **Autour** : skill chantier 1.14 → 1.15 ; CHANGELOG ; `ECHECS.md`, E-95, E-105, E-106 ; action `M54-1`
    au guide de migration (rien à copier : aligner une règle de revue du projet qui contredit la skill,
    rendre la mesure sur cinq chantiers de code) ; « Mesure » de cette fiche et de registre/0066 sur la
    référence de registre/0070.

### Critères

- C1. `git diff -U0 main -- global/skills/chantier/SKILL.md` ne touche que la version, les étapes 4, 5, 6,
  7 et 10, « Texte seul » et la section nouvelle.
- C2. Chaque point 2 à 11 se retrouve une fois dans la skill : tableau « point, ligne » dans la fiche.
- C3. L'ancienne phrase « une cassure qu'aucun test ne voit rougir est un problème de la liste » n'y est
  plus (`grep`) ; les trois verdicts sont définis à un seul endroit.
- C4. Trois cas ont une conduite sans ambiguïté :
  a. code juste, sept cassures non vues (0118) : PASSE SOUS RÉSERVE, tests ajoutés, pas de tour ;
  b. quatre défauts et trois cassures non vues (0124) : NE PASSE PAS, corrigés à la garde, tests ajoutés,
  tour dû ;
  c. un double compte corrigé pour un chemin, encore ouvert par un autre (0128) : la recherche des chemins
  le vise avant le tour 2, qui est ciblé.
- C5. Rien de 0058, 0071, 0072, 0074 ; aucune commande ni aucun chemin propre à un système ou à un projet.
- C6. `grep -n "M54-1" guide/migration.md CHANGELOG.md` ; `python outils/controler_versions_skills.py`
  accepte ; la garde `--disque` sort en 0.

## Revue

- Tour 1, complet, sur 7004a6b, CI verifier-depot 51945613303 verte : NE PASSE PAS. Un défaut : une réserve qui fait changer le code ne comptait
  pas parmi les trois tours. Dix remarques mineures. Tout repris ; remarque de même famille cherchée dans les
  autres comptes de tours de la skill (étape 7, « Texte seul ») : aucune.
- Tour 2, ciblé, agent neuf, sur 763c881 : PASSE, cinq remarques mineures, reprises sans nouveau tour (un
  livrable sans code manquant relève de la réserve ; la passe de cassures se finit avant de se rejouer en
  partie ; le contrôle de masse se rejoue aussi). Même famille ou né d'une correction : une remarque mineure.

## Mesure

Sur les cinq chantiers de code suivants du projet A (action `M54-1`), contre les dix-neuf de registre/0070
(0107 à 0112, 0114 à 0116, 0118, 0119, 0121 à 0128 ; médianes par `statistics.median`) :

| Mesure | Référence | Attendu |
|---|---|---|
| Premier tour sans NE PASSE PAS (PASSE, et à part PASSE SOUS RÉSERVE) | 3 sur 19 | en hausse : la mesure qui juge le lot |
| Tours de revue, ciblés comptés à part | médiane 2, dont trois chantiers clos sur un NE PASSE PAS sans second tour, deux avec des défauts de code | à lire avec la ligne d'avant, jamais seule |
| Revue, milliers de tokens | médiane 401 (18 relevés, 0124 avec 0125) | en baisse |
| Rôle tests, milliers de tokens | non relevé dans registre/0070 | à relever : ce que coûtent les cassures |
| Défauts trouvés après la clôture | non relevé | 0 |

Verdicts, cassures et corrections agissent sur la même mesure : elle dira si le lot marche, pas quelle
règle agit. Réserve : la part de reprise de `cout_chantier.py` part du premier NE PASSE PAS ; les tests
ajoutés après un PASSE SOUS RÉSERVE n'y entrent pas.

Tours, tableau ajouté le 2026-12-28 d'après ce texte (registre/0079) :

| Tour | Verdict |
|---|---|
| 1 | NE PASSE PAS |
| 2 | PASSE |

## Clôture

`python -I modele/outils/cout_chantier.py --branche chantier/0054`, relevé avant le commit de clôture ;
le coût de registre/0066 y est compris :

```
sessions de la branche chantier/0054 : 1
  d56cb7de-8de2-418c-be8f-60d8ff23a444 : 2026-12-26T09:30:12Z → 2026-12-26T12:11:55Z, branches claude/peaceful-jang-c2db3f, chantier/0054 ; coût 652 (651637)
fichiers lus : 1 session, 3 sous-agents, 0 ligne illisible
période : du 2026-12-26T09:30:14Z au 2026-12-26T12:11:55Z
total : 652 (651637 tokens : entrée, création de cache, sortie)
cache : 3398 (3398232 tokens lus en cache, hors total)
contexte le plus long : 223 (223269 tokens), session
rôles :
  session : 366 (366131)
  spec : 95 (95468)
  revue : 190 (190038)
reprise : 13 % après la coupure du 2026-12-26T12:10:43Z, premier rendu NE PASSE PAS d'une revue : revue : skill chantier 1.15
modèles :
  claude-opus-5-6 : 652 (651637), cache 3398 (3398232)
rôles par modèle :
  session, claude-opus-5-6 : 366 (366131)
  spec, claude-opus-5-6 : 95 (95468)
  revue, claude-opus-5-6 : 190 (190038)
prix (table du 2026-12-11) :
  total : 0,00 $, hors modèles sans prix
  sans prix : claude-opus-5-6 (25 réponses)
prix par rôle :
```

Réel sur estimé : ×1,30. Cause de l'écart : périmètre ajouté (relevé, non demandé, des revues du projet A
pour fonder la règle du second tour ; revue 190 pour 140 estimés). Écart médian recalculé, `--ecart
registre`, 0054 comprise : ×1,20. Tests : aucun (texte seul) ; contrôles : garde `--disque` code 0,
`outils/controler_versions_skills.py` accepté (1.14 → 1.15). Tours de revue : 2, dont un ciblé. Remontées :
0. Relectures lancées sur le modèle courant de la famille du modèle de plan, `claude-opus-5-6`, non sur
`claude-opus-5-5`.

C2, point de la spec et ligne de `global/skills/chantier/SKILL.md` :

| Point | Ligne | Point | Ligne |
|---|---|---|---|
| 1 section, renvois | 40 à 62 ; 26 à 29 | 7 après NE PASSE PAS | 58 à 62 |
| 2 agent des tests | 42 | 8 étape 4 | 26 |
| 3 doublure | 43 | 9 choix hors plan | 28 |
| 4 cassures | 44 à 51 | 10 ligne par tour | 38 |
| 5 contrôle de masse | 52 | 11 texte seul | 79 |
| 6 verdict | 53 à 57 | 12 autour | 9, et les autres fichiers |

## Reste

- Mesure à relever sur les cinq prochains chantiers de code du projet A (« Mesure », action `M54-1`), avec
  celle de registre/0066 ; puis garder, alléger ou retirer chaque règle à l'essai. La skill n'a encore mené
  aucun chantier de code en 1.15.
- `modele/outils/prix_chantier.json` n'a pas de prix pour `claude-opus-5-6` : le relevé rend « sans prix »,
  ici comme pour les chantiers du projet A menés avec ce modèle. La mesure se lit donc en tokens.
  Fait le 2026-12-26 : prix ajoutés, avec ceux de `claude-sonnet-5-6`.
- Inventaire de registre/0032 : la section « Cassures et verdict » de la skill chantier, à noter à la
  prochaine révision mensuelle.

## Quand la lancer

Après cinq chantiers menés au projet A avec son `CLAUDE.md` de 400 mots, pour ne pas mêler deux
changements de méthode. Jamais en même temps que 0058 ou 0061. La skill étant reliée à `~/.claude`,
la fusion s'applique aussitôt au projet A : fusionner entre deux vagues.

## Tranché

- 2026-12-26, l'auteur, au questionnaire du chantier, « Question par question », chaque fois l'option
  recommandée : tests manquants seuls, « Passe sous réserve » ; après un défaut corrigé, « Tour ciblé » ;
  cassures, « Agent neuf, dosé », ce qui écarte « repris et non relancé à neuf » de l'option B ; contrôle
  de masse, « Avant, dans 3 cas » ; correction, « À la garde » ; compléments, « Les cinq » ; spec et action
  `M54-1`, « Telle qu'écrite ».
- 2026-12-25, l'auteur : premier chantier de méthode une fois la vague du projet A finie (registre/0070) ;
  « Tu peux lancer dès que tu as la main ». Vague finie à `4995dac`.
- 2026-12-10, l'auteur du dépôt : ouvrir la fiche.
- 2026-12-17, l'auteur du dépôt : « ok pour ces deux chantiers », dont la réécriture de cette fiche,
  sans la lancer.
- 2026-12-18, l'auteur du dépôt : 0061 et 0054 ensemble, mesure du lot entier ; deux chantiers à la
  suite, 0061 d'abord (fusionnée, 31156a1), puis cette fiche avec 0066, en un chantier.
- 2026-12-20, l'auteur du dépôt, au questionnaire de la passation de vague : « 0066 écrite, lot après
  A » : lancée quand le projet A aura clos son cinquième chantier sous son `CLAUDE.md` de 400 mots.
