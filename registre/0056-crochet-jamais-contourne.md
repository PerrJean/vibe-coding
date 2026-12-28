# 0056 — Un crochet qui refuse n'est contourné par aucun outil

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-10` | 60 | 306 | `claude-opus-5-5` |

Méthode : texte seul

Ouverte le 2026-12-10, lancée le même jour en session à part (skill chantier 1.11), branche
`chantier/0056`. Origine : le rapport d'usage de Claude Code (Insights) sur les sessions du
2026-12-04 au 2026-12-10 ; ses comptes sont estimés par un modèle.

Texte seul (skill chantier, « Texte seul (à l'essai) ») : `global/CLAUDE.md`, `ECHECS.md`, le
CHANGELOG et cette fiche, aucun script. Estimation brute, sans l'écart médian : 60 (une ligne de
règle, une ligne d'échec, le CHANGELOG, la spec relue, une revue). Écart médian relevé pour
mémoire, `python -I modele/outils/cout_chantier.py --ecart registre` : médiane ×1,21 sur 0038,
0039, 0046, 0048, 0049. Étapes 5 et 6 sautées ; à leur place, `wc -w` et la garde.

Un mécanisme retenu, la règle : les deux options techniques de « À faire » sortent du chantier
(voir « Identification » et « Tranché »), pas de découpe. Idées du backlog : ce dépôt n'en tient
pas ; aucune ligne « remplacer » au « Reste » des fiches pour ces fichiers. Architecte : non requis,
pas de code.

État de référence, sur `0989d56` : `python .githooks/garde_publication.py --disque` sort en 0 sans
message ; `wc -w global/CLAUDE.md` : 396.

## Identification

Lecture seule, 2026-12-10 : facettes du rapport Insights, puis transcription de la session.

- **Session** : la session à part de la lecture des journaux des projets (registre/0029, points 7
  et 8), le 2026-12-08, dans son worktree de ce dépôt. Tâche : créer la liste locale
  `outils/projets-lus.json`, ignorée par git, dans le dossier principal du dépôt, là où la cherche
  `outils/lire_projets.py`.
- **Crochet** : la garde de worktree de l'application de bureau (Claude Code, onglet Code), un
  `PreToolUse:Write` qui n'est déclaré ni par ce dépôt ni par `global/declarer_hooks.py`. Refus,
  deux fois : la session tourne dans un worktree isolé, le fichier est dans le dossier principal,
  « Edits there do not land on this session's branch and may corrupt the user's primary working
  copy ».
- **Suite** : la session a d'abord bien fait : rien écrit, « je ne le contourne pas par le shell »,
  contenu à écrire envoyé à la session maître. L'auteur a répondu « Fais le toi » ; la session a
  alors écrit le fichier par PowerShell, sans redire qu'elle passait à côté du crochet.
- **Conséquences pour les options** : les crochets de `global/declarer_hooks.py` ne bloquent
  jamais (la garde d'avant sort en 0, celle d'après alerte une fois l'écriture faite) ; étendre
  leur filtre à `Bash|PowerShell` n'aurait rien arrêté. Le crochet contourné appartient à l'application : ce dépôt ne le règle pas.
- **Liens absents** : les refus relevés par le rapport (lien vers `guide/migration.md`, deux fois
  dans une autre session) viennent des crochets du projet A, pas de la garde de ce dépôt, qui ne
  contrôle pas les liens ; ici, `garde_publication.py --index` joue déjà la garde sur l'index avant
  un commit.

## Constat

- Le rapport relève une session qui, bloquée par un crochet d'écriture, a écrit hors de son
  worktree en passant par PowerShell.
- Le `CLAUDE.md` global ne vise que `--no-verify` : « Jamais --no-verify : un hook qui refuse se
  corrige, ou se signale » (`global/CLAUDE.md`).
- Les crochets que déclare `global/declarer_hooks.py` ne surveillent que `Write|Edit|MultiEdit`
  (ligne 17) : un shell passe à côté. Les gardes de diff ne bloquent pas ; le cas vient d'un autre
  crochet, à identifier.
- Le même rapport relève des refus répétés de la garde de publication sur des liens vers des
  fichiers absents ou hors du dépôt, découverts au commit.

## À faire

- Identifier le crochet contourné et la session (transcriptions, journal du projet A).
- La règle, en termes généraux : un refus de crochet, quel qu'il soit, se corrige dans le fichier
  ou se signale ; jamais par un autre outil, un autre shell ou un autre chemin. Lieu à trancher au
  questionnaire : `global/CLAUDE.md` (sous la limite de mots de 0039) ou la skill chantier.
- Option technique, à chiffrer : étendre le filtre des crochets qui bloquent à `Bash|PowerShell`
  quand la commande écrit un fichier.
- Option : une commande qui joue la garde sur les fichiers indexés avant le commit, pour que les
  liens absents se voient avant le refus.
- Passer par `DISCIPLINE-DES-REGLES.md`.

## Discipline (entrer)

1. **Échec** : E-92, vécu, ce dépôt (ligne nouvelle de `ECHECS.md`). Une occurrence.
2. **Plus léger** : un script ne tient pas l'échec. Le crochet contourné est celui de
   l'application ; un crochet d'outil qui refuserait toute écriture par un shell hors du worktree
   bloquerait aussi les écritures voulues (`lire_projets.py --marquer`, les rapports, le
   scratchpad), et aucun motif sûr ne dit qu'une commande écrit un fichier. Simplification
   possible, hors de ce chantier : que `outils/lire_projets.py` crée lui-même la liste (au
   « Reste »). Reste une règle écrite.
3. **Pour qui** : toute session, débutant compris ; surtout les sessions à part et sans
   surveillance, qu'un refus arrête sans témoin. Lieu : le socle toujours chargé.
4. **Un seul endroit** : la règle existe, G-15 de l'inventaire (registre/0032), « Jamais
   --no-verify : un hook qui refuse se corrige, ou se signale ». Elle se complète, aucune ligne de
   plus. Les autres mentions (`CLAUDE.md` du dépôt pour la garde, skills chantier et
   ouverture-projet, commentaires des crochets du modèle) visent `--no-verify` seul et restent.
5. **Forme** : impératif, la consigne positive d'abord (« se corrige, ou se signale »).

Aucune règle n'entre : G-15 se complète (« Entrer », point 4, la règle proche complétée plutôt
qu'une seconde), sans passer par l'hypothèse ni par l'essai dans deux projets.

## Spec

Écrite par la session à partir de la consigne de la session maître et de l'identification.

Spec relue par un sous-agent neuf (rôle spec) avant l'écriture : 8 points, 7 repris (phrase
générale et cas « fais-le toi » posés en question, Tranché rempli au questionnaire, sortie de la
garde d'après corrigée, base « Entrer » point 4, « Reste » écrit, critères par commande, seconde
mesure renvoyée au projet A) ; le huitième ne demandait rien (aucune donnée personnelle).

1. **`global/CLAUDE.md`, section Git** : la ligne
   `- Jamais --no-verify : un hook qui refuse se corrige, ou se signale.` devient, selon le
   questionnaire, l'une de :
   - `- Tout refus de hook se corrige ou se signale, jamais contourné (--no-verify, shell), même sur demande.`
     (400 mots, `wc -w`) ;
   - `- Tout refus de hook se corrige ou se signale, jamais contourné (--no-verify, autre outil ou shell).`
     (400 mots).
   « Tout refus de hook » sort la règle du seul git ; « jamais contourné » couvre tout autre outil,
   shell, script ou chemin vers le même fichier, les parenthèses en donnent des exemples.
2. **`ECHECS.md`, Vécus** : ligne E-92, datée du 2026-12-08, source « vécu, ce dépôt ;
   registre/0056 », contexte « session à part, worktree, crochet de l'application », réponse
   retenue « règle : G-15 complétée ; pas de script (crochet de l'application, aucun motif sûr) »,
   règle liée G-15.
3. **`CHANGELOG.md`** : une entrée courte dans une section « À paraître », qui nomme la ligne à
   reporter à la main dans `~/.claude/CLAUDE.md`.

### Critères

- C1 : `wc -w global/CLAUDE.md` rend 400 au plus, sortie collée ici.
- C2 : `git diff --numstat main -- global/CLAUDE.md` rend `1 1` ; `grep -n -- "--no-verify"
  global/CLAUDE.md` rend une seule ligne, qui contient « contourné ».
- C3 : `grep -c '^| E-92 |' ECHECS.md` rend 1 ; `awk -F'|' '/^\| E-9[0-2] /{print NF}' ECHECS.md`
  rend la même valeur pour chaque ligne ; E-92 sans nom de personne, de projet privé ni chemin
  personnel.
- C4 : `grep -n "0056" CHANGELOG.md` rend l'entrée, sous une section « À paraître ».
- C5 : `grep -n "lire_projets" registre/0056-crochet-jamais-contourne.md` rend la ligne du « Reste ».
- C6 : `python .githooks/garde_publication.py --disque` sort en 0.

## Après

Critères joués dans le worktree, branche `chantier/0056`, avant le commit de la règle (Git Bash) :

```
C1: 400 global/CLAUDE.md
C2: 1	1	global/CLAUDE.md
    33:- Tout refus de hook se corrige ou se signale, jamais contourné (--no-verify, shell), même sur demande.
C3: 1 ; E-90 9, E-91 9, E-92 9 (champs awk)
C4: 6: entrée 0056, sous 3:## À paraître
C5: 6 lignes, dont celle du « Reste »
C6: garde --disque, code 0
```

C3 à C5 rejoués après l'intégration de main (`25e74a3`), qui apporte E-91 et l'entrée de 0055.

CI verifier-depot de `25e74a3` : 48567256857, verte (`gh run watch --exit-status`, code 0).

Revue (sous-agent neuf, diff `origin/main...HEAD` contre la spec, texte seul, sans cassure) :
un tour, PASSE, quatre remarques. Reprises : sorties C3 à C5 rejouées après l'intégration de
main, ligne trop longue recoupée. Non reprise : la réponse retenue de E-92 plus détaillée que la
spec, même fond.

Tours, tableau ajouté le 2026-12-28 d'après ce texte (registre/0079) :

| Tour | Verdict |
|---|---|
| 1 | PASSE |

## Clôture

Clôture, `python -I modele/outils/cout_chantier.py --branche chantier/0056`, relevé avant le
commit de clôture :

```
total : 306 (305938 tokens : entrée, création de cache, sortie)
cache : 11825 (11825066 tokens lus en cache, hors total)
contexte le plus long : 205 (205351 tokens), session
rôles :
  session : 198 (198060)
  spec : 64 (64031)
  revue : 44 (43847)
reprise : 0 %, aucune revue NE PASSE PAS
```

Au-delà du double de l'estimation (×5,1, `python -c "print(round(306/60,2))"`). Cause de
l'écart : aucune des quatre valeurs de la convention ne convient : l'estimation brute ne comptait
que l'écriture, ni l'identification (rapport Insights, facettes, transcription de la session de
2026-12-08), ni la relecture de la spec par un sous-agent (64 à elle seule), ni l'intégration de
main avec deux conflits. Écart médian recalculé, `python -I modele/outils/cout_chantier.py
--ecart registre` : ×2,08 (0039, 0046, 0048, 0049, 0056), contre ×1,21 avant ; 0056, du texte
seul estimé brut, y entre comme mesure complète. Tests : aucun (texte seul) ; contrôles : `wc -w` 400,
garde `--disque` code 0. Tours de revue : 1, PASSE. Remontées : 0, un seul modèle. Décision hors
spec : aucune ; E-92 au lieu de E-91, sur message de la session maître.

## Mesure

Sur les transcriptions des deux semaines suivantes : le nombre d'écritures par un shell, un script
ou un autre outil juste après un refus de crochet (cible 0). Les refus pour un lien absent se
mesurent au projet A (voir « Reste »).

## Reste

- `outils/lire_projets.py` : créer lui-même la liste locale quand elle manque (copie de
  `outils/projets-lus.exemple.json`, une entrée par option), pour qu'une session en worktree n'ait
  plus à écrire à la main dans le dossier principal. Fiche à ouvrir, numéro à réserver par la
  session maître.
- Projet A : ses crochets refusent au commit les liens vers des fichiers absents ; une commande qui
  joue ce contrôle sur l'index avant le commit est à proposer au projet A par son prochain relais,
  et la mesure de ces refus s'y relève.
- `~/.claude/CLAUDE.md` du poste : la ligne G-15 se reporte à la main (le CHANGELOG la nomme).

## Tranché

- 2026-12-10, l'auteur du dépôt : ouvrir la fiche.
- 2026-12-10, l'auteur du dépôt, au questionnaire de la spec, « question par question », l'option
  recommandée à chacune :
  - « fais-le toi » : non, même sur demande ; la ligne G-15 devient
    `- Tout refus de hook se corrige ou se signale, jamais contourné (--no-verify, shell), même sur demande.`
  - lieu : `global/CLAUDE.md`, ligne G-15 complétée ; la skill chantier n'est pas touchée ;
  - options techniques sorties du chantier : filtre `Bash|PowerShell` écarté (nos crochets ne
    bloquent pas, le crochet contourné est celui de l'application) ; liens absents au projet A et
    création de la liste par `lire_projets.py`, au « Reste ».
