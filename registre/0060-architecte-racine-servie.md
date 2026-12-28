# 0060 — Architecte : racine servie déclarée

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-17` | 978 | 1169 | `claude-opus-5-5`, `claude-sonnet-5-5` |

Méthode : skill complète

Ouverte le 2026-12-17 depuis registre/0059 (bloc « Migration vers 4.8 », « Chantiers ») et E-93,
sur consigne de la session maître ; menée le même jour en session à part, skill chantier 1.13,
branche `chantier/0060` (worktree du harnais, branche renommée). Suite de registre/0049.

## Pourquoi

Un écran servi depuis un sous-dossier écrit ses liens depuis la racine du serveur
(`/design/jetons.css`). La carte de la skill architecte les lit depuis la racine du dépôt : aucun
ne se résout, et le poids servi se réduit à la page. Au projet A, chaque écran ressort entre 402 et
416 octets, sous 1 % de son budget : un écran peut dépasser 80 % sans que la carte le voie.

Lancer la carte sur le dossier servi (`--racine <dossier servi>`) corrige les liens, mais perd les
blocs déclarés et le reste du projet.

## But

- `blocs.json` déclare la racine servie ; chaque chemin « / » d'une page se lit depuis elle ;
- sans elle, le comportement reste identique ;
- la carte dit ce qu'elle ne compte pas : les fichiers ajoutés par un script d'enregistrement
  (manifeste, icônes, service worker). Le contrôle de poids du projet fait foi.

Hors périmètre, reporté au « Reste » : l'alerte et l'arbitrage des refactos quand un écran franchit
son seuil (changement de méthode).

## Lancement

Écart médian, `python -I modele/outils/cout_chantier.py --ecart registre` (2026-12-17) :

```
chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :
  0046, clos 2026-12-09 : cout_estime 352, cout_reel 732, ×2,08
  0048, clos 2026-12-09 : cout_estime 250, cout_reel 303, ×1,21
  0049, clos 2026-12-09 : cout_estime 555, cout_reel 1613, ×2,91
  0056, clos 2026-12-10 : cout_estime 60, cout_reel 306, ×5,10
  0062, clos 2026-12-17 : cout_estime 1685, cout_reel 1328, ×0,79
médiane : ×2,08
chantiers clos écartés :
  0006, clos 2026-11-27 : non recomptée
  0018, clos 2026-12-08 : partielle
  0042, clos 2026-12-09 : partielle
  0043, clos 2026-12-09 : partielle
  0044, clos 2026-12-09 : partielle
  0051, clos 2026-12-09 : partielle
  0052, clos 2026-12-09 : partielle
  0053, clos 2026-12-09 : partielle
  0055, clos 2026-12-10 : partielle
```

Estimation brute, par rôle : session (lecture, fiche, questionnaire, mesure, clôture) 120 ; regard
neuf et spec 70 ; scission de `carte.py` 40 ; tests 60 ; code 60 ; revue 80 ; corrections 20 ;
texte 20. Somme 470, × 2,08 = 978 (`python -c "print(round(470*2.08))"`).

Découpe : un mécanisme, les outils de la carte et leur texte. Pas de découpe.

Idées : ce dépôt ne tient pas de backlog. Lignes « remplacer » du registre pour ces fichiers
(`Select-String -Path registre/0*.md -Pattern 'remplacer'`, filtré sur
`carte|imports\.py|poids\.py|architecte`) : une ligne, registre/0056:19, sans rapport avec une copie.

Existant : registre/0049 (« Ce qui existe déjà ») vaut encore : aucun outil ne suit les modules
natifs et les cartes d'import pour sommer le poids servi d'un écran. Pas de nouvelle recherche : le
chantier ajoute un champ à un outil existant.

Architecte, `python -I global/skills/architecte/outils/carte.py --racine . --plafond-lignes 500
--paires 0` (extrait) :

```
Carte de structure : 190 fichier(s) lus par git ls-files.
10 bloc(s), plafond par fichier : 500 lignes, seuil d'alerte : 80 %.
Aucun fichier de blocs : un bloc par dossier de premier niveau. [...]
  global     sans budget     -       53           6691             392426  global/skills/architecte/evals/test_carte.py (465 l., 93 %)
```

`wc -l global/skills/architecte/outils/*.py` : `carte.py` 400, `imports.py` 255, `fichiers.py` 150,
`rendu.py` 135, `poids.py` 61, `doublons.py` 53. La limite de `carte.py` est 400 lignes (critère 11
de registre/0049, tenu par `test_carte_decoupe.py`) : marge 0 ; ajout estimé de 15 à 30 lignes dans
`carte.py`, 10 à 20 dans `imports.py`, 2 à 5 dans `rendu.py`. Architecte : appelée, deux cas : la
carte n'a aucun fichier de blocs, et l'ajout dépasse la moitié de la marge d'un fichier touché.

État de référence, sur `5960195` : `python -m unittest discover -s global/skills/architecte/evals` :
`Ran 120 tests in 7.405s`, `OK (skipped=3)` ; `python .githooks/garde_publication.py --disque` :
code 0. Le dépôt n'a pas d'autre vérification rapide.

## Décider (architecte) et regard neuf

Sous-agent neuf (rôle spec, Opus), sur la carte, les plafonds et le besoin ; lignes comptées par
`wc -l` sur une maquette jetable :

| Option | Sort de `carte.py` | `carte.py` après scission | Module qui reçoit | `carte.py` après l'ajout |
|---|---|---|---|---|
| A | lecture et validation de `blocs.json` | 299 | `blocs.py`, créé, 116 | 308 |
| B | mesures, de `fixer_plafonds` à `modifications` | 292 | `mesures.py`, créé, 121 | environ 317 |
| C | `modifications` seule, vers `fichiers.py` | 384 | aucun | environ 409, au-dessus de 400 |

Recommandation du regard neuf : A, le champ est une déclaration et sa validation va dans le module
qui lit les déclarations. Accord avec la session : retenue. Rien de visible pour l'auteur.

Tranché par la recommandation, sans question :
- une page hors de la racine servie lit aussi ses « / » depuis elle, sans repli sur la racine du
  dépôt : un repli compterait un fichier que le serveur ne sert pas ;
- une racine servie sans aucun fichier lu : code 2, comme `entree` ; un avertissement laisserait
  revenir le poids faux ;
- la ligne « Non compté » sort seulement avec le champ : sans lui, la sortie reste identique ; la
  skill le dit toujours.

## Spec

Fichiers : `global/skills/architecte/outils/blocs.py` (créé : lecture et validation de
`blocs.json`), `carte.py`, `imports.py`, `rendu.py` ; `global/skills/architecte/SKILL.md`
(`Version 1.2`) ; `evals/test_carte_decoupe.py` ; `evals/test_carte_servie.py` (créé). Hors spec,
une ligne chacun : `CHANGELOG.md`, `guide/migration.md`. Python 3.8, bibliothèque standard seule.

Champ de tête : `{"racine_servie": "app/ecrans", "blocs": [...]}`. Aucune option nouvelle. Les
critères 1 à 29 de 0030 et 0049 restent, sauf 11 : sept modules au lieu de six.

Critères d'acceptation, outils :

30. **Scission, commit à part** : `blocs.py` reçoit `ErreurUsage`, `BUDGETS`, `JETONS` et les
    fonctions d'`entier_positif` à `verifier_entrees`, corps inchangés ; il n'importe aucun module
    local. Les 120 tests passent ; seul `test_carte_decoupe.py` change : `blocs` dans `MODULES`,
    « sept ». À la livraison : 400 lignes au plus par fichier, 80 par fonction.
31. **Validation** : texte non vide, mis en forme par `posixpath.normpath` (« app/ecrans/ » et
    « ./app/ecrans » valent « app/ecrans » ; « . » : la racine du dépôt), avec au moins un
    fichier lu dessous. `""`, 3, true, liste, « /app/ecrans », « ../x », « app\ecrans », dossier
    absent, ou fichier au lieu d'un dossier : code 2, message qui nomme `racine_servie`.
32. **Identité** : champ absent ou null : texte et `--json` égaux, octet pour octet, à ceux de
    `carte.py` d'avant le chantier. Test : ni clé `racine_servie` ni « Non compté », « / » lu
    depuis la racine, import JS « /x » ignoré. À la livraison : sorties d'avant et d'après
    comparées sur ce dépôt et sur le cas 33, collées.
33. **Lecture** : champ déclaré, tout « / » de `href`, de `src` et de cible de carte d'import se
    lit depuis la racine servie, quelle que soit la page. Cas, en octets, sous `app/ecrans/` :
    `accueil/index.html` 300, lien `/design/jetons.css` (300), carte `"noyau/": "/noyau/"`, script
    `/accueil/main.js` (100) qui importe `noyau/a.js` (500) et `/noyau/b.js` (200) ; pièges de 6
    octets à la racine du dépôt : `design/jetons.css`, `noyau/a.js`. Bloc `accueil/**`, budget
    2 000. Avec le champ : 1 400 octets, 5 fichiers, socle 71 %, 70 %. Sans : 306, 2 fichiers, 15 %.
34. **Import JS « /x »** (question 1) : champ déclaré, `import`, `export … from`, `import()` et
    `require()` d'un chemin « / », fichier ou module en ligne, se lisent depuis la racine servie,
    par les suffixes d'un import relatif ; « //x » reste ignoré.
35. **Gardes**, un test chacune : jamais de repli sur la racine du dépôt quand le fichier manque
    sous la racine servie (le piège seul : rien) ; jamais un fichier hors d'elle par un chemin
    « / » (`/../hors.css` et cible de carte `/../hors.js` : ignorés) ; jamais un chemin relatif
    (« x », « ./ », « ../ ») changé par le champ ; une page hors de la racine servie
    (`essais/banc.html`, lien `/design/jetons.css`) vise `app/ecrans/design/jetons.css`.
36. **Sortie** : champ déclaré et au moins un bloc à entrée, une seule ligne de plus, dernière de
    la section « Poids servi, par entrée : » : « Racine servie : app/ecrans. Non compté : fichiers
    ajoutés par un script d'enregistrement (manifeste, icônes, service worker) ; le contrôle de
    poids du projet fait foi. » Une page : 1 ligne de plus que le critère 21. JSON : clé de tête
    `racine_servie`, mise en forme, seulement si déclarée.
37. **En-têtes** : `carte.py` : `racine_servie` dans l'exemple, sa règle, le non compté, la clé
    JSON, le code 2 ; `imports.py` : « / » avec et sans le champ, sans repli, page hors de la
    racine servie, import JS « /x ». Testés par mot (`racine_servie`, « non compté »).

Critères d'acceptation, texte (lecture du fichier) :

38. **SKILL.md 1.2**, 140 lignes au plus. « Les conventions du projet » : écrans servis depuis un
    sous-dossier : déclarer `racine_servie`, le dossier que le serveur sert en « / ». « Marche mal
    quand » : fichiers ajoutés par un script d'enregistrement, jamais comptés ; plusieurs racines
    servies : une seule se déclare. « Conflits connus » : la carte donne moins que le contrôle de
    poids du projet, de ces fichiers ; le contrôle fait foi. « Preuves » : E-93, 402 à 416 octets
    par écran en 1.1 ; la 1.2 à mesurer.
39. **CHANGELOG**, « À paraître » : une ligne : le champ, sans lui rien ne change, le non compté,
    E-93, action `M60-1`. Ni nom de projet ni chemin personnel.
40. **`guide/migration.md`**, « De 4.8 à la version suivante » : une ligne `blocs.json` au tableau
    (des dépendances peuvent apparaître ou disparaître) et `M60-1` : écrans servis depuis un
    sous-dossier : déclarer `racine_servie`, relancer la carte. Mesure attendue : pour chaque
    écran, octets servis selon la carte, selon le contrôle du projet, écart et fichiers en cause.

## Tranché

Questionnaire du 2026-12-17, l'auteur, « Tout tel quel » : l'option recommandée aux trois questions.

1. 2026-12-17, l'auteur (imports JS « / ») : **oui, si déclaré** : lus depuis la racine servie,
   comme le navigateur ; ignorés sans le champ.
2. 2026-12-17, l'auteur (racines servies) : **une par projet**.
3. 2026-12-17, l'auteur : spec **validée** telle qu'écrite.

## Réalisation

Scission (critère 30), par la session, déplacement joué par un script : `blocs.py` 116 lignes,
`carte.py` 299 (`wc -l`) ; `Ran 120 tests in 8.201s`, `OK (skipped=3)` ; sorties texte et `--json`
de la carte sur ce dépôt, avant et après, comparées par `cmp` : identiques.

Tests (critères 31 à 37) par un sous-agent (Sonnet) : `test_carte_servie.py`, 24 tests ; la session
en ajoute un, la garde « jamais hors de la racine servie » pour un import JS. Rouges avant le code,
`FAILED (failures=32, skipped=3)`, chaque échec du comportement absent ; les gardes et l'identité
passaient déjà, le champ étant ignoré. Code par un sous-agent (Sonnet), sans remontée ni test
modifié ; la session a seulement raccourci la construction du JSON et coupé deux lignes trop
longues. `python -m unittest discover -s global/skills/architecte/evals` : `Ran 145 tests in
7.575s`, `OK (skipped=3)`. `wc -l` : `blocs.py` 141, `carte.py` 313, `imports.py` 277, `rendu.py` 141 (avant la revue).

Identité sans le champ (critère 32), `carte.py` de `5960195` contre la nouvelle, `cmp` : ce dépôt,
texte (2 300 octets) et `--json` (6 101) identiques ; projet A et son `blocs.json` tel quel, texte
(4 557) et `--json` (22 236) identiques.

## Mesure au projet A

Relevé le 2026-12-17, projet A à `d92177d`, en lecture seule : `blocs.json` copié hors du projet,
`racine_servie` ajoutée, passé par `--blocs`. Commandes : `python -I carte.py --racine <projet A>
--blocs <copie> --paires 0` ; `node outils/controles/poids.mjs --plafond 100000` (projet A).
Octets compressés :

| Écran | Carte 1.1 | Carte 1.2 | Contrôle du projet | Écart | Manquent | `import()` en plus | Reste |
|---|---|---|---|---|---|---|---|
| accueil | 407 | 46 974 | 59 445 | −12 471 | 12 535 | 0 | 64 |
| bilan | 404 | 45 298 | 57 787 | −12 489 | 12 535 | 0 | 46 |
| budget | 405 | 77 161 | 79 828 | −2 667 | 12 535 | 9 744 | 124 |
| categorie | 416 | 44 312 | 56 837 | −12 525 | 12 535 | 0 | 10 |
| classer | 405 | 60 920 | 73 378 | −12 458 | 12 535 | 0 | 77 |
| modifier | 413 | 44 944 | 57 450 | −12 506 | 12 535 | 0 | 29 |
| point | 407 | 58 015 | 70 469 | −12 454 | 12 535 | 0 | 81 |
| simuler | 402 | 49 499 | 61 966 | −12 467 | 12 535 | 0 | 68 |

Écart = − manquent + `import()` + reste, relevé fichier par fichier (script jetable qui compare
l'ensemble servi de la carte à celui du contrôle) :
- manquent : manifeste 244, service worker 1 749, deux icônes 3 211 et 7 331 ; les seuls fichiers
  du contrôle absents de la carte, sur les huit écrans ;
- en plus : cinq modules que Budget charge par `import()`, comptés par la carte (critère 14 de
  registre/0049), exclus par le contrôle ;
- reste : 10 à 124 octets sur les fichiers communs, gzip de Python contre gzip de Node.

L'écart de 18 158 à 18 241 octets relevé le 2026-12-09 (E-93) a la même cause : les icônes pesaient
alors 4 918 et 11 337 octets (`git ls-tree -l ac10386`), soit 18 248 avec le manifeste et le service
worker d'aujourd'hui ; elles ont été réduites depuis (`edb4a29`).

Conclusion : la carte est juste à ce qu'elle annonce près. L'écart n'est pas constant d'un écran à
l'autre dès qu'un écran charge à la demande : la skill le dit (« Conflits connus »).

## Revue

Tour 1 (sous-agent neuf, Opus), sur la CI verte verifier-depot 50086848346 (`d81ad9e`) : NE PASSE
PAS, deux bloquants.
- Un préfixe de carte d'import faisait sortir de la racine servie (critère 35) : `{"n/": "/noyau/"}`
  et `n/../../hors.js` comptaient un fichier hors d'elle. Corrigé : la suite d'un préfixe à cible
  « / » ne remonte jamais au-dessus de sa cible, comme dans le navigateur ; `import "/"` ne vise plus
  le fichier voisin du dossier servi.
- Le test « import JS « /x » ignoré sans le champ » ne pouvait pas échouer. Corrigé : un piège à la
  racine du dépôt.
- Non bloquants repris : cinq cas sans test, un test chacun ; avec « . », la ligne dit « . (racine du
  dépôt) ». Non repris : avec « . », un lien `href="/"` ne trouve pas `index.html`, comme avant ce
  chantier ; aucun effet sur le poids.

Après correction, par la session (petite correction, sans relais) : `Ran 153 tests in 9.183s`,
`OK (skipped=3)` ; identité sans le champ rejouée, ce dépôt et le projet A, texte et `--json` :
identiques ; mesure au projet A avec le champ : inchangée (`cmp`). Douze cassures jouées sur une
copie : onze vues ; la douzième, le contrôle « // » retiré, ne change aucun résultat.

Le relecteur a aussi comparé l'ancien et le nouveau `carte.py` sans le champ sur 120 projets tirés
au hasard, 600 comparaisons : 0 différence.

Tour 2 (autre sous-agent neuf, Opus), sur la CI verte verifier-depot 50089795521 (`08251ff`) : NE
PASSE PAS, un bloquant de la même famille et sept cassures non vues.
- On sortait encore par une clé exacte à cible « / » (`{"k": "/"}` comptait le voisin du dossier
  servi) et par une double barre après un préfixe (`n//../../hors.js`). Corrigé à la racine du
  défaut : la borne porte sur le chemin final, plus sur la suite du spécificateur.
- Sept tests ajoutés, deux pages et clés multiples compris.

Après correction, par la session : `Ran 160 tests in 7.744s`, `OK (skipped=3)` ; onze cassures des
corrections jouées sur une copie, onze vues ; identité sans le champ et poids du projet A rejoués :
inchangés. Contrôle au hasard (script jetable, 200 000 tirages de cartes, pages et imports) : 0
différence sans le champ avec l'ancien `imports.py` ; avec lui, 0 cible hors de la racine servie sur
342 374. Le même contrôle sur la version du tour 1 en trouve.

Tour 3 (autre sous-agent neuf, Opus), sur la CI verte verifier-depot 50091798618 (`bab4230`) :
PASSE, critères 30 à 40 tenus. Son propre contrôle au hasard, qui calcule le résultat attendu :
60 000 projets, 0 écart, avec et sans le champ. Un test manquant signalé, ajouté par la session :
`Ran 161 tests in 7.475s`, `OK (skipped=3)`, et la cassure signalée le fait rougir.

Tours, tableau ajouté le 2026-12-28 d'après ce texte (registre/0079) :

| Tour | Verdict |
|---|---|
| 1 | NE PASSE PAS |
| 2 | NE PASSE PAS |
| 3 | PASSE |

## Clôture

`python -I modele/outils/cout_chantier.py --branche chantier/0060`, relevé avant le commit de
clôture (l'envoi, la CI finale et « prêt » n'y sont pas) :

```
total : 1169 (1168500 tokens : entrée, création de cache, sortie)
cache : 17252 (17251951 tokens lus en cache, hors total)
contexte le plus long : 321 (321398 tokens), session
rôles :
  session : 333 (332850)
  spec : 157 (157289)
  tests : 157 (156706)
  code : 93 (92916)
  revue : 429 (428739)
reprise : 28 % après la coupure du 2026-12-17T15:29:42Z, premier rendu NE PASSE PAS d'une revue : revue : chantier 0060, tour 1
modèles :
  claude-opus-5-5 : 919 (918878), cache 15580 (15579844)
  claude-sonnet-5-5 : 250 (249622), cache 1672 (1672107)
rôles par modèle :
  session, claude-opus-5-5 : 333 (332850)
  spec, claude-opus-5-5 : 157 (157289)
  tests, claude-sonnet-5-5 : 157 (156706)
  code, claude-sonnet-5-5 : 93 (92916)
  revue, claude-opus-5-5 : 429 (428739)
prix (table du 2026-12-11) :
  claude-opus-5-5 : 10,49 $
  claude-sonnet-5-5 : 1,07 $
  total : 11,56 $
prix par rôle :
  session : 5,83 $
  spec : 1,40 $
  tests : 0,67 $
  code : 0,40 $
  revue : 3,25 $
```

1169 / 978 = ×1,20 (`python -c "print(round(1169/978,2))"`). Cause de l'écart : `défaut évitable par
le processus` : la revue a coûté 429 pour 80 estimés brut, trois tours. Au tour 1, la session a
corrigé le cas signalé (la suite d'un préfixe) et non la garde elle-même (le chemin final) : le tour
2 a trouvé deux autres chemins du même défaut. Un contrôle au hasard de la garde, écrit seulement
après le tour 2, l'aurait vu dès le premier. La convention demande une fiche `defaut` : numéro à
réserver par la session maître.

Remontées au modèle de plan : 0. Corrections de revue par la session, sans sous-agent.
Décisions prises hors spec : avec « . », la ligne dit « . (racine du dépôt) » ; une clé exacte de
carte d'import qui vise la racine servie est prise, sans cible ; la skill dit aussi que la carte
compte les `import()` que le contrôle du projet peut exclure.

Écart médian recalculé, `python -I modele/outils/cout_chantier.py --ecart registre`, 0060 comprise
(retenus : 0048 ×1,21, 0049 ×2,91, 0056 ×5,10, 0060 ×1,20, 0062 ×0,79) : ×1,21, contre ×2,08 à
l'ouverture.

## Reste

- **Reporté, changement de méthode** : l'alerte et l'arbitrage des refactos quand un écran franchit
  son seuil au contrôle de poids du projet (registre/0059, ligne « Budget au-delà de 80 % sans
  alerte de l'architecte »). À ouvrir dans une fiche à part, une fois mesurés les changements de
  méthode en cours.
- Au prochain relais du projet A : action `M60-1` ; déclarer `"racine_servie": "app/ecrans"`.
- Un projet qui sert deux dossiers n'en déclare qu'un (Tranché, 2) : à revoir au premier cas réel.
- Une carte d'import dont la clé est elle-même un chemin (`{"/app.js": "/app.v2.js"}`) n'est pas
  appliquée à un import « / » (tour 3) : seuls les spécificateurs nus passent par la carte.
- Sans le champ, un écran dont aucun lien « / » ne se résout ne se signale pas : la sortie reste
  identique (consigne). `M60-1` et la skill le disent.
