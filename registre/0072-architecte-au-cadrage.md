# 0072 — L'architecte au cadrage, pas au dépassement

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-26` | 400 | 551 | `claude-opus-5-6` |

Méthode : texte seul

Numéro réservé par registre/0070 (« Chantiers »). Lancé le 2026-12-26 à la demande de l'auteur, malgré le plafond de
trois sessions au travail, en session à part, skill chantier 1.17, branche `chantier/0072` (worktree du harnais,
branche renommée), partie de `ae418ec`. Liens : registre/0042, 0049, 0060 (« Reste »), E-104. La proposition du projet A
du 2026-12-18 est une source, pas une spec validée.

## Constat

E-104 : au projet A, un chantier d'écran a conclu « architecte : non requis » sur un bloc à 81 183 octets pour 100 000. Il a
fini à 82 996 pour un plafond de 83 000, en raccourcissant des commentaires ; le suivant a relevé le plafond à 84 000.
L'auteur veut que l'architecture se décide au cadrage et dans la spec, pas après un dépassement.

Cause : les quatre cas d'appel de la skill chantier ne regardent ni l'alerte de 80 %, ni le contrôle de poids du projet.

Référence, cinq chantiers d'écran clos après E-104, choisis parce qu'ils touchent les deux écrans les plus lourds (fiches
du projet A, `git show main:<fiche>`, `3bfa38c`, lecture seule ; octets du contrôle de poids du projet) :

| Chantier | Bloc | Au cadrage, ajout estimé | Plafond le plus bas | Prévu | À la fin | Architecte noté |
|---|---|---|---|---|---|---|
| 0107 | Budget | 82 933, positif | 83 000 | plus de 99 % | sous 84 000 | non requis ; plafond relevé au questionnaire |
| 0119 | Classer | 76 827 + 3 000 | 100 000 | 79,8 % | 82 866 | non requis |
| 0122 | Budget | 83 985 + 0, à la demande | 84 000 | 99,9 % | 83 985 | non requis |
| 0125 | Classer | 82 866 + 3 000 | 100 000 | 85,9 % | 88 422 | non requis |
| 0130 | Budget | 61 167 + 600 | 65 000 | 95,0 % | 64 257 | non requis, « à tort » selon sa clôture |

- Avis rendus avant le questionnaire : 0 sur 5. Plafonds relevés : 1, sans avis.
- **La carte seule ne verrait rien.** Sans `racine_servie` (action `M60-1`, non appliquée), elle donne aujourd'hui
  `ecran-budget  ok  0  410/100000` (`carte.py --racine <projet A> --paires 0`). Avec elle, sur une copie de
  `blocs.json` : 108 623 octets, 108 %, commentaires compris, que le projet ne sert plus depuis son registre/0118.
  La mesure doit venir du contrôle du projet.
- **Le budget de `blocs.json` seul non plus** : 0130 tenait à 62 % de 100 000, et à 95 % du plafond de 65 000 que le projet
  s'est donné dans un test. Le plafond à lire est le plus bas de ceux qui s'appliquent.
- L'ajout réel dépasse l'estimé : 6 039 pour 3 000 (0119), 3 090 pour 600 (0130). Une mesure après le code est due.

## Lancement

`python -I modele/outils/cout_chantier.py --ecart registre`, méthode texte seul :

```
  0039, clos 2026-12-08 : cout_estime 543, cout_reel 403, ×0,74
  0048, clos 2026-12-09 : cout_estime 250, cout_reel 303, ×1,21
  0056, clos 2026-12-10 : cout_estime 60, cout_reel 306, ×5,10
  0061, clos 2026-12-18 : cout_estime 570, cout_reel 418, ×0,73
  0054, clos 2026-12-26 : cout_estime 500, cout_reel 652, ×1,30
médiane : ×1,21
  session : 231 (5 fiches sur 5)
  spec : 80 (4 fiches sur 5)
  revue : 92 (5 fiches sur 5)
```

| Rôle | Estimé | Pourquoi |
|---|---|---|
| session | 230 | médiane ; beaucoup à lire, peu à écrire |
| spec | 70 | une relecture, deux skills |
| revue | 100 | deux tours |
| tests, code, corrections, essai, autre | 0 | aucun script touché |

Découpe : un mécanisme, l'appel de l'architecte. Idées : pas de backlog ; aucune ligne « remplacer » ne touche ces
fichiers (`grep -n remplacer registre/0*.md`, filtré sur `architecte|chantier/SKILL|carte.py`). Architecte : sans objet,
aucun code. Étapes 5 et 6 sautées (texte seul). Existant : la carte rend déjà l'état « alerte » et le plus gros
fichier ; rien à écrire en script.

## Discipline (entrer)

1. **Échec** : E-104, vécu, et la référence ci-dessus.
2. **Plus léger** : la carte et le contrôle du projet mesurent déjà ; aucun crochet ne sait qu'un cadrage commence.
   Le cas « déjà dépassé qui grossit » est remplacé, pas complété : il reste quatre cas.
3. **Pour qui** : chantier de code d'un projet à budgets déclarés. Lieu : skills, rien dans un `CLAUDE.md`.
4. **Un seul endroit** : quand appeler et quoi faire d'un dépassement, skill chantier ; ce que rend l'avis, skill
   architecte. construire-ecran renvoie aux deux.
5. **Forme** : impératif. Tout entre « à l'essai » (un seul projet).

## Spec

Validée par l'auteur le 2026-12-26 (« Tranché ») ; les points 6, 12 et 13 suivent ses réponses. Spec relue par un agent neuf (rôle spec) : 17 points, dont 9
bloquants, 17 repris.

Fichiers : `global/skills/chantier/SKILL.md` (1.18), `global/skills/architecte/SKILL.md` (1.3),
`global/skills/construire-ecran/SKILL.md` (1.5), `global/skills/passation/SKILL.md` (4.13), `CHANGELOG.md`, `guide/migration.md` (`M72-1`), `ECHECS.md` (E-104),
cette fiche. Aucun script.

1. **Mesure et plafonds qui font foi.** Chantier, étape 1, « Architecte » : relever chaque plafond qui s'applique à un
   bloc touché (budget de `blocs.json`, contrôle ou test du projet, décision du registre), chacun avec la mesure de son
   propre contrôle, celle de la carte à défaut ; le pourcentage le plus haut compte, et la marge de ce plafond-là. Un
   contrôle qui demande les dépendances se joue après l'étape 1 bis. Un bloc sans aucun de ces plafonds ne compte que
   par le plafond par fichier.
2. **Cas de l'alerte.** Le troisième cas (« un bloc touché déjà « dépassé » grossit ») devient : l'ajout estimé est
   positif et mène un bloc touché à l'alerte (80 % d'un de ses plafonds) ou au-delà ; déjà en alerte ou dépassé compris.
   Quatrième cas : « ajout positif » ajouté ; un fichier ne compte que là.
3. **Avis déjà rendu.** Troisième cas seul, le quatrième primant : un avis d'une fiche close vaut encore si l'option
   qu'il a retenue est en place et si l'ajout de ce chantier, plus ceux faits depuis, tient dans l'ajout qu'il
   prévoyait. La fiche écrit « architecte : avis de <id> » avec ces chiffres ; ni appel, ni question à l'étape 3.
4. **Avant le questionnaire, et vérifiable.** L'avis s'écrit dans une section `## Avis d'architecte` de la fiche,
   committée avant la question qui le porte ; le commit qui remplit `## Tranché` vient après.
5. **La spec chiffre**, spec déjà écrite comprise (étape 4) : pour chaque bloc touché qui a un plafond, la mesure de
   départ, l'ajout prévu, le plafond à tenir et l'option de structure retenue.
6. **Dépassement en cours de chantier.** Section nouvelle de la skill chantier. Code vert, puis après chaque
   correction : remesurer les blocs touchés, par les mêmes contrôles.
   - Plafond franchi par le chantier, ou bloc déjà dépassé qui grossit au-delà de l'ajout prévu : retour à l'étape 4 ;
     avis de l'architecte sur la mesure réelle, regard neuf compris, spec complétée, puis étape 5 pour l'option
     recommandée, sans attendre l'utilisateur ; désaccord : celle du regard neuf. Les deux se disent à la clôture. Une
     revue déjà passée : tour complet, la spec ayant changé.
   - Seuls un plafond relevé et une fonction retirée attendent la réponse de l'utilisateur. Sans lui : committer, écrire
     la question dans la fiche, s'arrêter, sans « prêt ». Ne raccourcir ni commentaire ni nom pour tenir.
   - Alerte franchie, aucun plafond dépassé, aucun avis : jouer « Arbitrer » de la skill architecte sur les refactos en
     attente du bloc, inscrire au « Reste » le pourcentage et les issues ; le chantier continue.
7. **Refactos en attente** (reste de registre/0060). Skill architecte, « Prévoir » : un bloc que l'ajout, positif, mène à l'alerte fait passer par
   « Arbitrer » les refactos en attente qui touchent ses fichiers ; celles qui sortent « maintenant » entrent parmi les
   options chiffrées. À l'étape 3 du chantier, cet arbitrage remplace la question d'idée pour les lignes « maintenant » et
   « jamais » ; une ligne « au passage » reste une idée. Titre de la
   section 7, table « Quand » et description : ce moment s'ajoute à la passation de vague.
8. **Options de structure.** Skill architecte, « Décider » : un bloc à l'alerte reçoit au moins une option qui ne relève
   aucun plafond (chargement différé, mise en commun, découpe, fonction réduite) ; raccourcir commentaires ou noms
   n'en est pas une.
9. **Écran hors chantier.** construire-ecran : l'avis va avec le plan d'écran, avant sa validation (déjà écrit) ; à la
   fin de la section 3, remesurer le poids et suivre « Dépassement d'un plafond », le plan d'écran tenant lieu de spec.
10. **Écarté de la proposition du 2026-12-18** : l'avis dû au deuxième cas réel d'une même logique (« Mise en commun » de
    la skill chantier le traite) ; changer la carte, qui n'écrit jamais « non requis ».
11. **Migration `M72-1`** : rien à copier ; `M60-1` d'abord si elle est due. Mesure, sur cinq chantiers d'écran :
    plafonds relevés sans avis (référence 1, attendu 0) ; avis dus et committés avant la question (0 sur 3, attendu
    tous) ; alertes franchies en route sans arbitrage (1, attendu 0).
12. **Prévenir, à la spec.** Étape 4, chantier d'écran : chaque élément ajouté dit « chargé à l'ouverture » ou « à la
    demande » ; à la demande par défaut pour ce qui n'est pas visible à l'ouverture, sinon une raison. construire-ecran :
    la même ligne au plan d'écran, par renvoi.
13. **Prévenir, en fin de vague.** Skill passation, passation de vague, avant le questionnaire : pour chaque bloc à
    plafond qu'un chantier prévu fait grossir, projeter mesure + deux fois l'ajout estimé ; 80 % atteints : une question,
    alléger d'abord. La ligne « Architecte » prend les mesures du point 1. Facteur deux : le réel a valu ×2,0 (0119),
    ×5,2 (0130) et ×1,9 (0124 et 0125, sur Classer) l'estimé. Le rythme passé est écarté : avant 0119, Classer prenait de
    92 à 1 673 octets d'un relevé à l'autre (fiches 0083 à 0114 du projet), et n'annonçait rien ; le double de
    l'estimé donnait 82,8 %.

### Critères

- A1 : la référence, rejouée sur le texte : 0107, 0125 et 0130 donnent « appelée » ; 0122 non, ajout nul ; 0119 non, à
  79,8 % prévus, puis l'arbitrage et une ligne au « Reste », l'alerte étant franchie à la fin.
- A2 : un bloc en alerte ou dépassé dont l'ajout est nul ou négatif n'appelle rien et n'arrête rien.
- A3 : `git grep -nE "déjà « dépassé »|passation d.une vague" -- global modele guide` : aucune règle en vigueur au
  texte d'avant.
- A4 : 0119, projeté avant son lancement par le point 13, donne 82,8 % : une question.
- A5 : `python outils/controler_versions_skills.py` accepte ; garde `--disque` à 0.

## Tranché

Questionnaire du 2026-12-26, l'auteur, « Question par question » :

1. Quand l'avis est dû : « Oui ta reco. Mais surtout il faut prévenir plutôt qu'agir comment faire? ». Retenu : dès 80 %
   du plafond le plus serré, si le bloc grossit, mesuré par le contrôle du projet ; un avis qui couvre l'ajout se cite.
2. Dépassement pendant le code : « Avis sans arrêt », contre la recommandation (arrêt et question).
3. Refactos en attente : « Dans l'avis ».
4. Prévenir : « Spec et fin de vague ». La question citait à tort un rythme de 6 000 octets par chantier sur Classer avant
   l'alerte ; erreur dite à l'auteur aussitôt, projection refaite sur les chantiers prévus (point 13).
5. Spec : « Validée » ; l'avis au deuxième cas d'une même logique reste écarté.

## Revue

Contrôles du texte sur `1ef11c2`, avant le tour 1 : `controler_versions_skills.py` : « 4 skill(s) contrôlée(s), accepté » ;
garde `--disque` : code 0. Aucun script touché ; les tests de la skill architecte (161) et des migrations (69), joués
quand même : `OK`. Geste conseillé par le texte : aucune commande neuve.

- Tour 1, agent neuf, complet : NE PASSE PAS, un bloquant, cinq mineurs. Bloquant : la skill architecte, « Décider »,
  faisait encore poser une question pour un temps de chargement pendant un dépassement, contre « Avis sans arrêt ».
  Corrigé, avec quatre mineurs (refactos « au passage », ajout positif, estimation manquante en fin de vague, « avis
  récent »). Non repris : les noms d'écrans de cette fiche, déjà publics dans registre/0060, « Mesure au projet A ».

Endroits qui disent la même chose, avant le tour 2 :
`git grep -nE "prévision.{0,40}(seuil|au-delà)|deux fois l.ajout|compté double|fonction retirée|budget relevé|plafond relevé|avis récent|arbitrée" -- global modele guide CHANGELOG.md` :

```
CHANGELOG.md:7, 8, 10 (cette entrée) et 38 (version 4.8, historique)
global/skills/architecte/SKILL.md:80, 81, 90, 97, 136
global/skills/chantier/SKILL.md:22, 25, 129
global/skills/passation/SKILL.md:46
```
- Tour 2, agent neuf, complet : PASSE, deux mineurs, repris sans nouveau tour : l'exception du dépassement vaut aussi pour un
  écran hors chantier ; « ajout positif » manquait à la puce des refactos. Tous deux sont nés des corrections du tour 1
  ou de la même famille : la condition « ajout positif » était encore absente d'un endroit que la commande ne cherchait pas.

| Tour | Verdict | Étendue | Défauts | Tests manquants | Même famille, ou nés d'une correction |
|---|---|---|---|---|---|
| 1 | NE PASSE PAS | complet | 6 | sans objet | — |
| 2 | PASSE | complet | 2, mineurs | sans objet | 2 |

## Clôture

`python -I modele/outils/cout_chantier.py --branche chantier/0072`, relevé avant le commit de clôture (l'envoi, la CI et
« prêt » n'y sont pas) :

```
total : 551 (550769 tokens : entrée, création de cache, sortie)
cache : 6033 (6032668 tokens lus en cache, hors total)
contexte le plus long : 270 (270208 tokens), session
rôles :
  session : 269 (269435)
  spec : 95 (94719)
  revue : 187 (186615)
reprise : 19 % après la coupure du 2026-12-26T20:12:01Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0072, tour 1
prix (table du 2026-12-26) :
  claude-opus-5-6 : 5,54 $
```

| Rôle | Estimé | Réel |
|---|---|---|
| session | 230 | 269 |
| spec | 70 | 95 |
| revue | 100 | 187 |

551 / 400 = ×1,38.
Cause de l'écart : `défaut évitable par le processus` : la médiane « revue » du texte seul vaut à peu près un tour, et la
session l'a prise pour deux. S'y ajoute la prévention demandée au questionnaire (points 12 et 13, une skill de plus).
La convention demande une fiche `defaut` : numéro à réserver par la session maître.

Écart médian recalculé, `--ecart registre`, texte seul : ×1,30, contre ×1,21 avant.

Remontées au modèle de plan : sans objet, un seul modèle. Décisions hors spec : une refacto « au passage » reste une idée ;
pendant un dépassement, le désaccord se règle pour le regard neuf ; projection au double de l'ajout estimé.

## Reste

- Mesure : `M72-1`, au projet A, sur cinq chantiers d'écran. `M60-1` y est encore due.
- Les quatre skills modifiées n'ont pas encore marché dans un projet avec ces règles : tout reste à l'essai.
- Au cadrage, l'ajout n'est pas doublé, seule la projection de fin de vague l'est : 0119, à 79,8 % prévus, y échapperait
  encore. À revoir après `M72-1`, avec l'écart entre estimé et réel.
- Estimation de la revue par tour et non par chantier : à joindre à registre/0058.
