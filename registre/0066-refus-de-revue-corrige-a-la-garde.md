# 0066 — Un refus de revue se corrige à la garde, et le contrôle au hasard vient dès le premier tour

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `global` | `clos 2026-12-26` | | | `claude-opus-5-6, claude-opus-5-5` |

Menée avec registre/0054, en un chantier : spec, coût (en entier dans 0054), revue et clôture y sont.

Réservée le 2026-12-17 à la clôture de 0060 (« Clôture » : la convention demande une fiche `defaut`) ;
écrite le 2026-12-20 par la session maître, non lancée. Elle sert aussi de fiche `defaut` à 0068,
dont la clôture demandait un numéro pour la même cause. Liens : registre/0060, registre/0068,
registre/0054, E-102.

## Constat

Deux chantiers, cause notée par leur clôture : `défaut évitable par le processus`.

| Chantier | Écart | Revue | Ce qui s'est passé |
|---|---|---|---|
| 0060 | ×1,20 (1169 pour 978) | 429 pour 80 estimés brut, trois tours | Au tour 1, la session corrige le cas signalé (la suite d'un préfixe), pas la garde (le chemin final) : le tour 2 trouve deux autres chemins du même défaut. Un contrôle au hasard de la garde, écrit seulement après le tour 2, l'aurait vu dès le premier. |
| 0068 | ×3,24 (2271 pour 702) | 662 pour 120 estimés brut, trois tours | Les corrections du tour 1 apportent deux régressions (un second tableau lu comme la carte, une division après `++`) que les contrôles au hasard de la session ne tiraient pas ; le tour 3 en trouve une troisième, de la même famille qu'un critère de la spec. |

Chiffres : sections « Clôture » de registre/0060 et registre/0068, relevés par
`modele/outils/cout_chantier.py --branche`.

Deux causes, communes aux deux chantiers :
1. **La correction vise le cas, pas la garde.** Un refus de revue nomme un exemple ; la session
   répare l'exemple, et les autres chemins vers le même défaut restent ouverts jusqu'au tour suivant.
2. **Le contrôle au hasard arrive tard, ou ne tire pas les corrections.** Écrit après un refus (0060),
   ou tirant les cas d'origine sans les cas que la correction touche (0068).

## À faire

Skill chantier, étape 7 (« NE PASSE PAS : retour au codeur ») ; à trancher au questionnaire du
chantier, mené avec 0054.

- **A. Corriger à la garde** (recommandé). Pour chaque problème de la liste, nommer d'abord la garde ou
  la règle en défaut, chercher les autres chemins qui y mènent, et corriger la garde ; un test par
  chemin trouvé, pas seulement pour l'exemple du relecteur.
- **B. Contrôle au hasard dès le premier tour** (recommandé). Pour un calcul ou une analyse de texte
  (garde, parseur, calcul pur), le contrôle au hasard s'écrit avant la première revue, et se rejoue
  après chaque correction en tirant aussi les entrées que la correction touche.
- A et B changent l'étape 7 comme 0054 (verdict qui sépare défaut et test manquant ; cassures par
  famille) : un seul chantier, une seule mesure.
- Passer par `DISCIPLINE-DES-REGLES.md` : entrée « à l'essai ».

- Complété par registre/0070 (E-106) : pour une règle de dates ou de périodes, le contrôle balaie les cas
  de bord par la vraie tâche, avant la première revue puis après chaque correctif ; une suite de passages
  d'une chaîne quotidienne traverse un changement de mois et toute bascule prévue.
- Référence de la mesure : celle de registre/0070, comme 0054.

## Mesure

Avec registre/0054, « Mesure », et propre à cette fiche : les problèmes d'un tour de la même famille qu'un
problème du tour d'avant, ou nés de sa correction (0060 : 2 autres chemins au tour 2 ; 0068 : 2 régressions
au tour 2 ; au projet A, un double compte aux deux premiers tours de 0128, une perte de donnée créée au
tour 3 de 0116). Attendu : 0. Relevés par la ligne par tour que demande la skill chantier 1.15.

## Quand la lancer

Avec 0054, en un chantier, après la fusion de 0061 (faite, 31156a1) et quand le projet A aura clos un
cinquième chantier commencé sous son `CLAUDE.md` de 400 mots. La skill étant reliée à `~/.claude`,
fusionner entre deux vagues.

## Tranché

- 2026-12-26, l'auteur, au questionnaire de registre/0054 : option A, « À la garde » ; option B, « Avant,
  dans 3 cas » (calcul pur, analyse de texte, règle de dates).
- 2026-12-18, l'auteur : 0061 et 0054 ensemble, mesure du lot entier ; deux chantiers à la suite,
  0061 d'abord, puis 0054 avec 0066 (registre/0061, « Tranché »).
- 2026-12-20, l'auteur, au questionnaire de la passation de vague : « 0066 écrite, lot après A » :
  fiche écrite maintenant, lot lancé quand le projet A aura clos son cinquième chantier.
