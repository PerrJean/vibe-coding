# 0080 — La lecture d'un projet ne voit pas tous ses interdits

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `outils` | `clos 2026-12-28` | 1200 | 1796 | `claude-opus-5-6`, `claude-sonnet-5-6`, `claude-haiku-5-5` |

Méthode : skill complète

Réservée et écrite le 2026-12-28 par la session maître, à la clôture de registre/0073, « Reste ». Lancée le même jour à la demande de
l'auteur, en session à part, avec registre/0057, skill chantier 1.20, branche `chantier/0080`, partie de `449a095`. Nature
passée de `defaut` à `chantier`, étape de `global` à `outils` : le script vit dans `outils/`.
Liens : registre/0029, registre/0057, registre/0073.

## Constat

`outils/lecture_projet.py` lit un projet en respectant les interdits de lecture qu'il déclare. Depuis registre/0073, il les
cherche dans `CLAUDE.md` (racine ou `.claude/`), `.claude/rules/` et `.claude/settings.json`. Restent hors de sa vue, relevés
au tour 2 de la revue de registre/0073 :

- un fichier importé par `@` dans un `CLAUDE.md` ;
- `AGENTS.md` ;
- le `CLAUDE.md` ou le `.claude/` d'un sous-dossier.

Un interdit écrit là se perd sans avertissement. Le défaut est antérieur à registre/0073, et la limite est écrite en tête du
script. Risque borné : l'outil n'ouvre que les fichiers de sa liste locale.

À y joindre, trouvé au tour 3 : `"deny": null` dans `settings.json` arrête la lecture par une trace Python, sans message clair.

## À faire

À trancher au questionnaire du chantier.

- **A.** Lire ces sources. Demande de dire d'abord à quel dossier se rapporte un interdit importé ou écrit dans un sous-dossier.
- **B.** Sans les lire : arrêter la lecture, ou avertir, quand le projet en contient une.
- Dans les deux cas : un message clair pour un `settings.json` à la forme inattendue.

## Mesure

Sur les projets de la liste locale : nombre de ces sources présentes, et d'interdits qu'elles portent.

### Relevé du 2026-12-28

Script jetable, lecture seule, à la tête de la branche lue, nombres seuls ; un fichier interdit n'est pas ouvert :

| Projet | Fichiers suivis | `AGENTS.md` | `CLAUDE.md` ou `.claude/` de sous-dossier | Imports par `@` | Interdits portés |
|---|---|---|---|---|---|
| A | 1187 | 0 | 0 | 0 | 0 |
| C | 70 | 0 | 0 | 0 | 0 |
| D | 530 | 0 | 0 | 0 | 0 |

Aucun interdit perdu à ce jour. Les fichiers de la liste locale : 275 en tout, aucun refusé.

## Lancement

`python modele/outils/cout_chantier.py --ecart registre`, skill complète : écart médian ×1,45 ; session 430, spec 182, tests 311,
code 138, revue par tour 161, tours 3.

| Rôle | Estimé | Pourquoi |
|---|---|---|
| session | 350 | deux petits mécanismes |
| spec | 100 | une relecture |
| tests | 250 | deux agents : les tests, puis les cassures et le contrôle de masse |
| code | 90 | un module neuf, deux scripts touchés |
| revue | 320 | deux tours à 161 |
| corrections | 50 | un retour |
| essai | 0 | joué par la session |
| autre | 40 | une lecture de documentation |

Écart médian à ×1,45, sous le seuil de contrôle. Découpe : deux mécanismes, posée au questionnaire. Idées : pas de backlog ;
`grep -n remplacer registre/0*.md | grep -E "lire_projets|lecture_projet"` : rien.

Architecte : appelée, cas 1, `carte.py --racine .` : aucun fichier de blocs. Plafond du dépôt : 500 lignes par fichier. `wc -l` :
`lire_projets.py` 421, `lecture_projet.py` 177, `tester_lire_projets.py` 431. Avis : l'inscription (0057) dans un script neuf et autonome,
`outils/inscrire_projet.py` ; la recherche des sources (0080) dans
`lecture_projet.py` ; les tests neufs dans des fichiers à part. Relu avec la spec.

État de référence : CI verifier-depot 52328607970, verte, sur `449a095`.

## Documentation lue

[Page memory](https://code.claude.com/docs/en/memory.md) et [page permissions](https://code.claude.com/docs/en/permissions.md)
de Claude Code, 2026-12-28 : un import se résout depuis le fichier qui le porte ; un `@` entre accents graves n'importe rien ;
les espaces s'échappent par une barre oblique inverse ; un import peut viser le dossier personnel ou un chemin absolu.
`AGENTS.md` est lu sans import quand aucun `CLAUDE.md` n'existe. Le `CLAUDE.md` et les règles d'un sous-dossier se chargent à la
demande. `CLAUDE.local.md` et `.claude/settings.local.json` comptent aussi, d'ordinaire hors de git.

## Spec (0080)

Spec relue par un agent neuf avant validation : 12 points, tous repris.

**Source hors de vue** : un endroit où le projet peut écrire un interdit et que l'outil ne lit pas. Cherchée dans l'arbre git du
commit lu, sans égard à la casse :

1. `AGENTS.md`, `CLAUDE.md`, `CLAUDE.local.md`, dans tout dossier, sauf les deux `CLAUDE.md` déjà lus ;
2. dans tout `.claude/` : `settings.local.json` ; dans le `.claude/` d'un sous-dossier : aussi `settings.json`, `rules/**/*.md`, et
   `.claude` ou `rules` lui-même s'il est un lien ;
3. un import dans un texte déjà lu (`CLAUDE.md`, règles) : un `@` qui ne suit ni lettre, ni chiffre, ni accent grave, puis un chemin,
   espaces échappés compris, ponctuation finale et `#ancre` ôtées, barres inverses normalisées, résolu depuis le dossier du fichier.
   Il compte si sa cible est un fichier ou un lien de l'arbre, nom non rogné compris, si son chemin passe par un lien ou un sous-module, s'il sort du projet (`~`, chemin
   absolu, `..`), ou s'il finit par `.md`. Le reste (`@equipe`, `@types/node`) n'est pas un import. Un bloc de code n'est pas exclu :
   au pire, un arrêt de trop.

Une source ou une cible déjà lue par l'outil ne compte pas ; de même un lien vers elle, cas courant d'`AGENTS.md` lié à `CLAUDE.md`.

**Arrêt** : une source hors de vue non confirmée arrête la commande entière, comme toute `Erreur`, avant toute sortie sur ce projet : code
1, rien de marqué. Le message nomme la lettre, le commit examiné et chaque source, et dit la suite : les regarder ; recopier leurs
interdits dans le `CLAUDE.md` du projet, sous la forme que l'outil reconnaît, « Ne lis jamais `chemin/depuis/la/racine` », sans joker ;
puis confirmer par la commande qu'il donne. L'outil n'ouvre pas ces fichiers ; d'un lien, il lit la seule cible.

**Confirmer** : `--sources-vues COMMIT`, avec un seul `--projet`. Ajoute à la liste locale les sources de ce commit, pas celles de la
tête : une source arrivée depuis arrête encore. Affiche les sources confirmées et les interdits que l'outil reconnaît à la tête, ne lit
rien d'autre, sort en 0. COMMIT est un ancêtre de la branche, ou sa tête. Refusé avec `--marquer`, `--jusqua`, `--depuis` ou
`--depuis-date` : code 1. Champ `sources_vues` du projet : une liste de textes, « empreinte git, espace, chemin résolu ». Pour un lien,
l'empreinte est suivie de celle de chaque lien suivi, puis de sa cible. Pour une cible hors de l'arbre : « - » et le chemin résolu, `../` compris, ou tel qu'écrit pour `~` et un chemin
absolu. Une source dont le contenu change n'est plus confirmée, sauf ce que visent les liens contenus dans un dossier lié (limite acceptée au
tour 3).

**`settings.json` à la forme inattendue** : `permissions` ou la racine qui n'est pas un objet, `deny` qui n'est pas une liste de textes
(`null`, texte seul, objet, nombre dans la liste) : arrêt, code 1, message qui nomme le fichier et ce qui ne va pas. `permissions` ou
`deny` absent : aucun interdit, comme avant.

**Refus `Read(...)` déjà perdus** (trouvés à la relecture, dans la fonction que ce chantier modifie ; entrée validée par l'auteur) :
`Read(secret.md)` et `Read(prive/**)` ne protègent rien à la racine, `Read(./prive)` ne protège pas son contenu, `Read` seul est ignoré.
Désormais : un motif sans dossier de départ vaut aussi à la racine, un motif de dossier vaut pour son contenu, `Read` seul refuse tout.

**Skill prendre-en-compte 1.2** : à l'étape 2, une ligne pour cet arrêt : montrer les sources à l'utilisateur, attendre qu'il les ait
vues, ne jamais confirmer sans lui.

Limites écrites en tête du script : les imports d'une source confirmée ne sont pas suivis ; une cible hors de l'arbre est confirmée par
son seul nom ; les fichiers absents de git ne se voient pas.

### Critères

- S1 : chaque sorte des points 1 et 2, seule dans un projet, arrête la lecture : code 1, lettre, commit et source nommés, aucun contenu
  affiché ; à plusieurs projets, la commande s'arrête et `--marquer` n'écrit rien.
- S2 : import vers un fichier de l'arbre (depuis `CLAUDE.md`, `.claude/CLAUDE.md` et une règle, résolu depuis son dossier), hors du
  projet, vers un `.md` absent, avec espace échappé, barre inverse, autre casse, ponctuation, à travers un dossier lié : arrêt.
- S3 : `@equipe` même si le dossier `equipe/` existe, `@types/node`, une adresse e-mail, un `@` collé à un accent grave, un import vers
  une règle déjà lue, `AGENTS.md` lié à `CLAUDE.md`, un fichier d'une skill de sous-dossier : aucun arrêt.
- S4 : `--sources-vues` confirme, la lecture suivante passe ; s'arrêtent de nouveau : contenu changé, cible d'un lien changée, source
  arrivée après le commit confirmé, même nom d'import depuis un autre dossier ; `--jusqua` : les sources des deux commits comptent.
- S5 : `--sources-vues` sans `--projet`, avec deux, avec une option refusée, ou sur un commit inconnu ou hors branche : code 1, liste
  inchangée ; projet jamais modifié ; les interdits reconnus sont affichés.
- S6 : chaque forme inattendue de `settings.json` : `Erreur` claire, aucune trace Python ; `deny` absent ou vide : lecture normale.
- S8 : les quatre formes de refus `Read` ci-dessus refusent ; un fichier voisin (`public/secret.md.txt`, `privee/a.md`) reste lisible.
- S7 : tous les essais existants restent verts sans changement.

Règles existantes réutilisées : lien ou texte pas en UTF-8 (sans objet : une source hors de vue n'est jamais ouverte) ; BOM, casse
(S1) ; interdits de la tête et du commit lu (S4) ; révision introuvable, `Erreur` (S7).
Contrôle de masse dû : la recherche des imports. Des textes tirés à graine fixe, avec ou sans import, comparés à ce qu'on y a mis.
Fichiers : `outils/lecture_projet.py` (177 lignes, + 130), `outils/lire_projets.py` (421, + 55), plafond 500 ;
`outils/test_sources_hors_de_vue.py`, neuf ; `.github/workflows/controles.yml`, une étape pour les deux
fichiers de test neufs.

## Tranché

- 2026-12-28, l'auteur du dépôt, au questionnaire commun avec registre/0057, « Question par question » : une source d'interdits hors
  de vue, « S'arrêter et le dire » ; livraison, « Les deux ensemble ».
- 2026-12-28, l'auteur du dépôt : spec de registre/0080 et registre/0057, « Valider » ; les refus `Read(...)` bien lus mais sans effet,
  « Corriger maintenant ».
- 2026-12-28, l'auteur du dépôt, au troisième refus de la revue : le changement au bout d'un lien contenu dans un dossier lié et
  confirmé, « L'écrire comme limite ».

## Cassures et contrôle de masse

Un agent neuf, dans des copies jetables : 52 cassures, 23 vues par les tests en place, 29 non vues, toutes vues après ajout de tests
(« + »). « lecture » : `lecture_projet.py` ; « lire » : `lire_projets.py` ; « inscrire » : `inscrire_projet.py`. Numéros de ligne
d'avant les deux corrections ci-dessous.

| famille | cassure (fichier:ligne, remplacement) | test qui rougit |
|---|---|---|
| absent/type | lecture:219 `if not isinstance(permissions, dict)` → `if permissions is not None and not …` | s6_forme_inattendue |
| borne | lecture:222 `not all(isinstance(r, str)…)` → seul `refus[0]` contrôlé | s6_forme_inattendue |
| borne | lecture:231 `r.strip() == "Read"` → `r == "Read"` | +read_entoure_d_espaces |
| combinés | lecture:247 `m + "/*" for m in motifs` → `… if "/**/" not in m` | masse Reglages.test_tirage |
| hors plan | lecture:243 `normaliser(p).rstrip("/")` → `normaliser(p)` | +read_entoure_d_espaces |
| hors plan | lecture:263 `sorted(jetons) + [règles Read]` → `sorted(jetons)` | +regles_read_affichees |
| borne | lecture:263 `startswith("Read")` → `startswith("Read(")` | +regles_read_affichees |
| hors plan | lecture:154 sous-module omis du relevé (`if mode != "160000"`) | +sous_module_dans_le_claude |
| borne | lecture:162 `startswith(".claude/rules/")` → `startswith(".claude/")` | +import_d_un_md_de_claude |
| absent/type | lecture:173 `not mode.startswith("100")` → `mode == "120000"` | +sous_module_dans_les_regles_de_la_racine |
| borne | lecture:281 casse exacte non prioritaire (`sans_casse.get` seul) | +casse_exacte_passe_avant |
| combinés | lecture:286 empreinte de dossier → `return "-"` | s4_un_changement_arrete |
| borne | lecture:304 `..` au-dessus de la racine ignoré au lieu de sortir | s2_hors_de_l_arbre |
| hors plan | lecture:297 `startswith(("/", "~"))` → `startswith("/")` | s2_hors_de_l_arbre |
| combinés | lecture:323 `posixpath.dirname(lien)` → `""` | s4_un_changement_arrete |
| hors plan | lecture:328 `if not lu_par_l_outil(c)` → `if True` | s3_ce_que_l_outil_lit_deja |
| absent/type | lecture:333 garde `lu_par_l_outil` retirée d'`entrees_de` | s3_ce_que_l_outil_lit_deja |
| borne | lecture:346 `range(1, …)` → `range(2, …)` | s1_chaque_sorte |
| combinés | lecture:355 `endswith(".md") or not fichier` → `endswith(".md")` | +lien_sans_md_dans_les_regles |
| hors plan | lecture:353 `if not fichier` → `if mode == "120000"` | +sous_module_dans_le_claude |
| combinés | lecture:363 second `rstrip(PONCTUATION)` retiré après `#` | +ancre_apres_une_ponctuation |
| borne | lecture:37 `(?<![^\W_])` → `(?<![A-Za-z0-9])` | masse Imports.test_tirage |
| borne | lecture:379 `chemin.lower().endswith(".md")` → sans `lower` | masse Imports.test_tirage |
| combinés | lecture:390 seul le premier texte lu fournit des imports | +import_porte_par_le_second_texte |
| borne | lire:257 `--first-parent` retiré | i8_date_avant_le_premier_commit |
| borne | lire:296 `partition(" ")[2]` → `split(" ")[1]` | s2_ecritures_d_un_import |
| geste réel | lire:306 `--liste` retiré de la commande affichée | +commande_affichee_se_recopie |
| combinés | lire:302 `for rev in revs` → `revs[:1]` | s4_jusqua |
| hors plan | lire:320 `revs = … [tete, jusqu]` → `[jusqu]` | s4_jusqua |
| borne | lire:369 `isinstance(projet.get("dossier"), str)` → `"dossier" in projet` | +dossier_et_fichiers_mal_formes |
| absent/type | lire:376 `get("sources_vues", [])` → `get("sources_vues") or []` | ListeLue.forme_inattendue |
| combinés | lire:373 `if inconnues or not all` → `if not all` | +dossier_et_fichiers_mal_formes |
| geste réel | lire:383 la commande d'inscription remplacée par la copie de l'exemple | liste_absente_donne_la_commande |
| borne | lire:395 `+ "/"` retiré dans `ecrire_liste` | +liste_a_cote_du_projet |
| absent/type | lire:419 refus de `--sources-vues ""` retiré | +sources_vues_vide_refuse |
| combinés | lire:427 union des sources vues → `set(sources)` | s4_jusqua |
| hors plan | lire:454 `is not None` → test de vérité | +sources_vues_vide_refuse |
| hors plan | inscrire:34 contrôle du worktree lié → `if False` | i4_dossiers_et_arguments |
| borne | inscrire:44 `max(prises) == "Z"` → `len(prises) == 26` | i2_lettre_suivante |
| combinés | inscrire:46 lettre suivante → premier trou | i2_lettre_suivante |
| combinés | inscrire:53 `== "HEAD"` → `… or branche == "master"` | +master_passe_avant |
| hors plan | inscrire:76 `--fichier` répété : la dernière valeur écrase | +fichier_repete_barres |
| absent/type | inscrire:71 `or not chemin` retiré | +fichier_au_chemin_vide |
| combinés | inscrire:75 barre finale perdue | +fichier_repete_barres |
| geste réel | inscrire:74 `\` non converti en `/` | +fichier_repete_barres |
| borne | inscrire:93 absents jugés à `HEAD` au lieu de la tête inscrite | +absents_juges_a_la_tete |
| hors plan | inscrire:104 `as_posix()` → `str()` | i1_liste_absente |
| absent/type | inscrire:112 `setdefault("projets", {})` → `liste["projets"]` | +liste_sans_cle_projets |
| hors plan | inscrire:128 sorte écartée écrite vide au lieu d'omise | +sorte_entierement_ecartee_omise |
| geste réel | inscrire:115 « déjà inscrit » ignoré si `--fichier` ou `--branche` | +inscrire_deux_fois |
| combinés | inscrire:122 `--depuis` écrit tel quel, hors de la branche | +depuis_hors_de_la_branche |
| absent/type | inscrire:156 `OSError` non attrapée | +liste_sans_cle_projets |

Deux défauts trouvés, corrigés à la garde :

- `Read(**/.env)` ne protégeait pas `.env` à la racine, ni `Read(a/**/b)` le chemin `a/x/b` : chaque « /**/ » vaut aussi une seule
  barre (`variantes`) ;
- un import suivi de `”`, `’` ou `_` n'était pas vu : ponctuation finale complétée, avec `|`, `<` et `-`.

Contrôle de masse, `python -m unittest outils/test_sources_hors_de_vue_masse.py`, graine 80 : 6000 textes d'import, 0 écart ; refus
`Read` sur 4800 chemins, 0 écart, puis 4800 à étoiles en tête, 794 écarts avant la première correction, 0 après.

## Essais

- Geste conseillé, script jetable : inscrire deux fois, lire, confirmer deux fois par la commande copiée du message, relire, selon que la
  source est absente ou présente, et que rien, un changement, une source nouvelle, un retrait ou un autre commit arrive entre-temps :
  49 cas, 0 faute, 5 arrêts confirmés.
- Projets A, C et D, lecture seule, nombres seuls, code corrigé : 0 source hors de vue ; 132, 12 et 131 fichiers lisibles, 0 refusé ;
  0,4 s au plus par projet.

## Choix hors plan

Du codeur, chacun testé : trois fonctions déplacées de `lire_projets.py` à `lecture_projet.py`, pour les 500 lignes ; la commande
affichée reprend `--liste` ; forme de `dossier` et de `fichiers` contrôlée ; un sous-module compte comme un lien ; `--fichier` répété
pour une sorte ajoute ; un chemin donné est mis au net ; `--depuis` hors de la branche part de la base commune, comme la lecture. De la
session : l'empreinte d'un dossier visé par un lien, pour voir changer son contenu.

## Revue

| Tour | Verdict | Nature | Défauts | Tests manquants | Nés d'une correction |
|---|---|---|---|---|---|
| 1 | NE PASSE PAS | complet, CI 52350544604 verte | 3 | 3 | 0 |
| 2 | NE PASSE PAS | complet, CI 52352852449 verte | 3 | 5 | 3 |
| 3 | NE PASSE PAS | complet, CI 52356125400 verte | 1 | 1 | 0 |

Tour 1, corrigé à la garde, chaque cassure rejouée et vue :

- un import à travers un sous-module se perdait : tout ce qui n'est pas un fichier compte comme traversé (`est_fichier`) ;
- `@../../x.md` confirmé dans un dossier valait dans un autre : le chemin résolu est noté ;
- un nom fini par un signe (`docs/n(1)`) se perdait, rogné : tout début du texte qui désigne un fichier de l'arbre compte aussi. Même
  garde, autres entrées : `a#b.txt`, `r.txt?raw`, `@a,@b` ;
- tests : rien ne s'imprime avant l'arrêt, la lettre est nommée, l'inscription cherche les sources à la tête ;
- remarques reprises : un dossier interdit finit par `/`, `settings.local.json` cité, dossier lié d'une autre casse, message d'une sorte
  mal formée, guide sans renvoi à `outils/`.

Tour 2, les trois défauts dans le suivi des liens : un nom à signe à travers un lien se perdait ou se notait rogné ; `@module/../r.txt`
prenait l'empreinte du module. Au lieu de cas de plus, un seul suivi de chemin (`suivre`), celui du système : le chemin est mis au net,
puis suivi, liens vers des liens compris ; une seule fonction, `entrees_vers`, note toute entrée. La limite « un seul lien suivi » tombe.
Contrôle de masse ajouté : 1000 arbres de liens tirés au hasard, 5 chemins chacun, comparés à une version naïve, 0 écart. 20 cassures de
la partie réécrite, 4 non vues, vues après ajout de tests. Aussi : `-`, `.` et `_` ne coupent plus un nom que devant de la ponctuation
(`@makefile-equipe` n'arrête plus) ; longueur bornée.

Tour 3, arrêt au troisième refus, suite demandée à l'auteur, qui l'accepte comme limite (« Tranché ») : écrite en tête du script, au
guide et au CHANGELOG, sans changement de code ni nouveau tour. Un défaut : le `.claude/` d'un sous-dossier est un lien vers un dossier
qui contient lui-même un lien ; ce que vise ce second lien change après la confirmation, et rien ne s'arrête. Le premier arrêt a bien
lieu. Les trois défauts du tour 2 sont corrigés. Test manquant ajouté, la cassure du relecteur rejouée et vue : le nom
le plus long est noté quand un sous-module est traversé.

## Clôture

`main` (`f443cbb`, 0074 et 0085) intégrée une fois, en `0d5401e` : conflits sur `CHANGELOG.md` et `ECHECS.md`, les ajouts des deux
côtés gardés ; `git diff origin/main` n'y montre que des ajouts de ce chantier. `python .githooks/garde_publication.py --disque`,
code 0 ; `python outils/controler_versions_skills.py` : « `ouverture-projet` : 2.3 → 2.4, mineure ; accepté ».

`python -I modele/outils/cout_chantier.py <transcription>`, relevé avant le commit de clôture (l'envoi et la CI n'y sont pas), pour
registre/0080 et registre/0057 ensemble :

```
fichiers lus : 1 session, 8 sous-agents, 0 ligne illisible
total : 1796 (1795613 tokens : entrée, création de cache, sortie)
cache : 20862 (20861842 tokens lus en cache, hors total)
contexte le plus long : 363 (363222 tokens), session
rôles :
  session : 398 (397937)
  spec : 131 (130574)
  tests : 363 (362727)
  code : 314 (313746)
  revue : 509 (508568)
  autre : 82 (82061)
reprise : 23 % après la coupure du 2026-12-28T17:54:43Z, premier rendu NE PASSE PAS d'une revue : revue : 0080 et 0057, tour 1
prix (table du 2026-12-26) :
  total : 14,78 $
```

| Rôle | Estimé | Réel |
|---|---|---|
| session | 350 | 398, corrections comprises |
| spec | 100 | 131 |
| tests | 250 | 363 |
| code | 90 | 314 |
| revue | 320 (deux tours) | 509 (trois tours) |
| corrections | 50 | dans la session |
| autre | 40 | 82 |

1796 / 1200 = ×1,50. Écart médian de la méthode, celui-ci compris : ×1,45, inchangé. Remontées de modèle : aucune.

Cause de l'écart : périmètre ajouté

L'estimation date d'avant la relecture de la spec, qui a ajouté le suivi des liens, la confirmation par empreinte, les refus `Read`
et la forme de la liste ; `lecture_projet.py` devait gagner 90 lignes. Les trois tours ont porté sur le suivi des liens.

## Reste

- `Read( secret.md )`, `Read(././secret.md)`, `Read(prive//a.md)`, `Read(prive/../secret.md)` et `Read(.)` restent sans effet : hors spec.

- Une entrée écrite à la main dans la liste sous la forme `./secret.md` ou `a//b` échappe aux interdits dans la section « Migrations » :
  `controler` ne met pas le chemin au net. Antérieur ; l'inscription par la commande l'évite.
- Un dossier de projet dont le chemin contient `[`, `*` ou `?` fausse les motifs `Read(...)`. Antérieur.
- `signal_demarrage.executer` et `lecture_projet.git_octets` lancent tous deux git : remplacer dans `outils/signal_demarrage.py`.
- Un import suivi aussitôt de `~~`, `—`, `[` ou `(` ne se voit pas : `@docs/r.md[^1]`. Remarque du tour 3.
- Skills ouverture-projet 2.4 et prendre-en-compte 1.2 : à jouer sur un vrai projet, à la prochaine inscription et à la prochaine lecture.
