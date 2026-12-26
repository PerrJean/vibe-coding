# 0077 — Une correction se cherche à tous ses endroits avant le tour suivant

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `global` | `clos 2026-12-26` | | | `claude-opus-5-6`, `claude-sonnet-5-6` |

Réservée et écrite le 2026-12-26 par la session maître, à la clôture de registre/0071, dont l'écart de coût
a pour cause `défaut évitable par le processus`. Menée avec registre/0058, en un chantier : spec, coût, revue et clôture y sont. Liens : registre/0071, registre/0066,
registre/0058, registre/0054.

## Constat

0071 a coûté ×2,88 (1 972 pour 684), sa revue 843 pour 110 estimés, en quatre tours (registre/0071,
« Clôture »).

| Tour | Ce qui s'est passé |
|---|---|
| 1 | Quatre défauts, dont un de code. |
| 2 | Un défaut né de la correction du tour 1 : un message de refus conseille d'abandonner la fusion, ce qui efface le fichier d'une autre session. |
| 3 | Le même conseil, dans un second message : la correction du tour 2 ne l'avait pas atteint. |
| 4 | PASSE, une fois le conseil écrit à un seul endroit. |

« Corriger à la garde » (registre/0066, skill chantier 1.15) était active. Elle parle de la garde du code et
des chemins qui y mènent ; un message, un conseil ou une phrase de règle répétés n'y sont pas nommés.

## À faire

Skill chantier, section « Cassures et verdict », puce « Après NE PASSE PAS » ; à trancher au questionnaire du
chantier, mené avec 0058.

- **A. Chercher toutes les occurrences** (recommandé). La correction porte sur un message, un conseil ou une
  règle écrite : relever par une commande tous les endroits qui disent la même chose, coller la commande et sa
  sortie dans la fiche, corriger chacun ou n'en garder qu'un.
- **B. Un geste conseillé se joue avant d'être écrit** (recommandé). Toute commande qu'un message ou une règle
  conseille s'essaie dans un dépôt jetable, dans le cas où une autre session a agi entre-temps.
- **C. La règle tranchée dans registre/0071** : dépôt public, principale avancée, la branche l'intègre et
  repasse en CI. Skill chantier (« Envoi et CI », dont l'exception « Dépôt public » et « Fusion dans la
  principale »), `modele/SESSIONS_PARALLELES.md`, `CLAUDE.md` de ce dépôt, CHANGELOG.
- Passer par `DISCIPLINE-DES-REGLES.md` : entrée « à l'essai ».

## Mesure

Avec 0054 et 0066 (action `M54-1`) : problèmes d'un tour de la même famille qu'un problème du tour d'avant, ou
nés de sa correction (registre/0071 : 1 au tour 2, 1 au tour 3). Attendu : 0.

## Tranché

- 2026-12-26, l'auteur, au questionnaire du chantier : A « Chercher partout », B « Avant de l'écrire »
  (registre/0058, « Tranché »).
- 2026-12-26, l'auteur, au questionnaire de la session maître : « 0077 avec 0058 », prochain chantier de
  méthode ; fusion d'un dépôt public quand la principale a avancé, « En CI ».

## Clôture

Skill chantier 1.17 : section « Texte répété et geste conseillé » (A et B), « Envoi et CI » (C). Coût, revue et
reste : registre/0058. Première application, dans ce chantier même : attendu 0 problème né d'une correction,
relevé 5 en quatre tours (registre/0058, « Revue »). A a tenu, aucun endroit oublié ; B ne disait pas de jouer
tous les états ni deux fois de suite : ajouté.
