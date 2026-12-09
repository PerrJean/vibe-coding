# 0042 — Appel de la skill architecte depuis un projet déjà ouvert

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 120 | | `claude-opus-5-5` |

Ouvert le 2026-12-09, réservé par registre/0041 (tri, point 1). Échec : E-81. Règle : K-11 de
l'inventaire (registre/0032), restée au « Reste » de registre/0030.

Texte seul (skill chantier 1.7, « Texte seul (à l'essai) ») : trois skills sans script, une page de
guide, le CHANGELOG. Estimation brute, sans l'écart médian : 120 (trois skills, la migration, le
CHANGELOG, une revue). Estimation corrigée : 130, avec la recherche demandée à l'étape 3. Étapes 5
et 6 sautées ; à leur place, la garde et le contrôle des versions des skills.

Mené avec 0043 et 0044 dans une même session à part, l'un après l'autre : branche `chantier/0042`
dans le worktree de la session, au départ de 7d5084b ; 0043 part de sa tête. Découpe : trois
skills, un seul mécanisme (l'appel de la skill architecte) : pas de découpe. Idées du backlog : ce
dépôt n'en tient pas, rien à relever.

État de référence : `python .githooks/garde_publication.py --disque` sort en 0 sans message.

## Constat

`grep -c architecte` : 0 dans les skills chantier, passation et verification-prealable. Au projet A,
un chantier de code a modifié un écran à 94 % de son plafond de poids sans carte ni budget. La
ligne de migration de la 4.5 ne valait que pour un sujet « structure » ouvert ; il était tranché.

## Discipline (entrer)

1. **Échec** : E-81, vécu, une seule occurrence : les consignes entrent « à l'essai ».
2. **Plus léger** : le script existe, la carte de la skill architecte ; la consigne dit quand le
   lancer et comment lire sa sortie. Aucun crochet ne sait qu'un chantier commence.
3. **Pour qui** : projet de code, chantier mené par la skill chantier ; vague et passe sans
   surveillance. Lieu : les skills, aucun mot dans un `CLAUDE.md`.
4. **Un seul endroit** : le déclencheur vit dans la skill chantier ; la skill architecte garde
   ce qu'elle rend (« Prévoir », « Décider »), la passation de vague relève sa mesure,
   verification-prealable signale le manque. Aucune ne répète l'autre.
5. **Forme** : impératif.

## Spec

Écrite par la session à partir de la consigne de la session maître et du Tranché de 0041, sans
sous-agent de spec : la consigne nomme déjà chaque phrase et chaque fichier.

1. **Skill chantier, étape 1**, une phrase « Architecte (à l'essai) » : si le chantier écrit du
   code, lancer la carte de la skill architecte sur le projet et estimer l'ajout du chantier par
   bloc touché, en lignes et en octets, à partir d'un fichier comparable mesuré par la carte.
   Appeler la skill architecte (sa section « Prévoir », après « Les conventions du projet » s'il
   n'y a pas de `blocs.json`) dans quatre cas seulement : la carte n'a aucun fichier de blocs ; un
   fichier touché ou créé n'est couvert par aucun bloc (« hors carte ») ; un bloc touché est déjà
   « dépassé » et grossit (cliquet) ; l'ajout estimé atteint la moitié de la marge d'un bloc
   touché (budget moins mesure), ou d'un fichier touché face au plafond par fichier. Sinon : la
   ligne « architecte : non requis », la sortie de la carte et, par bloc touché, sa marge et
   l'ajout estimé, dans la fiche.
2. **Skill chantier, étape 3** : une prévision au seuil ou au-delà devient une question du
   questionnaire, avec les options chiffrées et la recommandation de la skill architecte. La
   question des idées donne, pour chacune, le pourcentage du bloc qu'elle touche, lu dans la carte.
3. **Skill passation, passation de vague** : si le projet a un `blocs.json`, une ligne
   « Architecte » dans la section de la session maître : la carte relancée, ses cinq mesures les
   plus proches de leur budget, le nombre de doublons et de dépendances hors du sens déclaré, la
   commande entre parenthèses. Sans `blocs.json`, ligne omise.
4. **Skill verification-prealable** : un contrôle de plus, jamais bloquant : un projet qui suit
   des fichiers de code et n'a pas de `blocs.json` à la racine est inscrit, avec renvoi à la skill
   architecte.
5. **Versions** : chantier 1.8, passation 4.9, verification-prealable 1.2 ; leur ligne dans la
   section « À paraître » du CHANGELOG, créée ; une ligne dans `guide/migration.md`, nouvelle
   section « De 4.7 à la version suivante (à paraître) ».

### Critères

- A1 : un chantier de texte seul ne lance pas la carte ; un chantier de code la lance toujours,
  et la fiche porte soit l'appel de la skill architecte, soit « architecte : non requis » et la
  sortie.
- A2 : les quatre cas d'appel se lisent dans la sortie de la carte et l'ajout estimé, sans autre
  jugement : « Aucun fichier de blocs », « Hors carte » ou un motif de `blocs.json`, état
  « dépassé », marge (budget moins mesure) comparée à l'ajout.
- A3 : `python outils/controler_versions_skills.py` accepte (trois skills, un pas chacune, citées
  au CHANGELOG).
- A4 : `python .githooks/garde_publication.py --disque` sort en 0.
- A5 : aucune skill ne cite un fichier propre à un projet ni une commande propre à un système.

## Reste

- K-11, côté `construire-ecran` (registre/0030, « Reste ») : non traité ici.
- Skill architecte 1.0 (hors périmètre) : sa description et sa table « Quand » gardent « une
  mesure à 80 % de son budget » ; à aligner sur la moitié de la marge, ou à garder pour les
  autres moments que le chantier (passation de vague, ouverture). Sa table « Quand » dit aussi
  de l'appeler au début de chaque chantier qui écrit du code ; la skill chantier 1.8 ne l'appelle
  plus que dans quatre cas.
- Skill architecte, section « Décider » : seules les décisions qui se voient vont à
  l'utilisateur ; la skill chantier 1.8, sur la consigne de 0041, met au questionnaire toute
  prévision au seuil. Écart assumé à l'essai, à relire au premier cas réel.
- Carte de la skill architecte : ni les octets ni les lignes de chaque fichier ne sont rendus
  (seulement le plus gros fichier d'un bloc et les cinq mesures les plus proches) ; l'estimation
  « à partir d'un fichier comparable » se fait par une commande à part. Les doublons sont limités
  aux cinq paires les plus partagées.

## Tranché

- 2026-12-09, l'auteur du dépôt, au tri de 0041 : « il faut une règle simple pour l'appeler »
  systématiquement quand il le faut, et pas sinon. Déclencheur à confirmer à la spec.
- 2026-12-09, l'utilisateur, au questionnaire de l'étape 3 : le seuil fixe de 80 % « manque de
  finesse » ; recherche demandée sur les pratiques courantes. Relevé : budgets à deux paliers
  (avertissement, erreur) d'Angular et de Build Size Diff ; hausse jugée contre la branche de base
  (BundleMon, Rsdoctor, Tuist) ; cliquet des fitness functions ; points chauds de CodeScene,
  écartés (historique des changements requis). Aucune source ne fixe de chiffre. Retenu :
  « Moitié de la marge » : la skill architecte est appelée quand l'ajout estimé atteint la moitié
  de la marge restante d'un bloc touché, en plus des cas sans `blocs.json`, hors carte et bloc
  dépassé qui grossit. Écarté : « Deux paliers » (appel seulement si l'ajout fait dépasser le
  budget). Lu par la session : la même règle vaut pour un fichier face au plafond par fichier.
- 2026-12-09, l'utilisateur : la spec de 0043 et celle de 0044 validées « tel quel » (voir leurs
  fiches).
