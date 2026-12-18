# 0061 — Sessions parallèles : ce qui coûte (casse entre branches, envoi, plafond, relance)

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `ouvert` | | | |

Réservée le 2026-12-11 dans registre/0059 (« Chantiers »), complétée le 2026-12-18 (E-100, E-101) ;
écrite le 2026-12-18, réduite à ce qui coûte, non lancée. Liens : E-91, E-94, E-100, E-101,
registre/0055, registre/0059, registre/0054.

## Pourquoi la réduire

registre/0059 réservait sous ce numéro tous les points marqués « chantier 0061 » : sept mécanismes,
de la casse entre branches au budget de mots du guide de migration. L'auteur la veut maintenant pour
ce qu'elle coûte (« 0061 me coute beaucoup en ce moment », 2026-12-18) : chaque point gardé ici a
coûté une intervention de l'auteur, une branche de réparation ou des heures d'arrêt. Les autres
attendent une fiche à part (voir « Sorti »).

## Constat

| Point | Ce qui s'est passé | Source |
|---|---|---|
| Casse entre branches | Deux branches vertes chacune cassent 33 cas une fois réunies, sans fichier commun ; arrêtées par le `pre-push` de main, réparées par une branche à part | registre/0059, constat majeur ; E-91 |
| Casse entre branches | `git merge-tree` lancé contre une main locale en retard : un conflit non prévu | registre/0059 |
| Envoi | Deux sessions à part ont refusé d'envoyer leur branche sur l'accord relayé par la session maître, alors que la règle d'envoi du projet le permettait : l'auteur a répondu dans chaque fenêtre | E-94 |
| Envoi | La session maître a fusionné sa propre branche sans l'avoir envoyée : fusion refusée, main laissée en fusion inachevée, un `git merge --abort` | registre/0059 |
| Plafond | Le 2026-12-17, six sessions du projet A ouvertes, dont trois au travail, en même temps que 0068 : 25 minutes d'attente du verrou, puis la limite d'usage ; 367 minutes de CI au projet A dans la journée | E-100 |
| Relance | 0068, arrêtée par la limite d'usage, n'a été relancée par personne : 13 heures d'arrêt, dont environ 10 après la réouverture annoncée | E-101 |

Cause commune : chaque session, maître ou à part, ne voit que son chantier et son projet. Aucune règle
ne dit qui rejoue les tests après une fusion voisine, qui peut envoyer, combien de sessions tournent sur
le poste, ni qui reprend une session arrêtée.

## À faire

Skill chantier (sections « Session à part » et étape 9), `modele/SESSIONS_PARALLELES.md`,
`global/CLAUDE.md` (« Git », « Avant d'agir »), guide de migration, CHANGELOG. Chaque règle nouvelle
entre « à l'essai » selon `DISCIPLINE-DES-REGLES.md`.

1. **Casse entre branches.** Après chaque fusion dans la branche principale, toute branche ouverte
   l'intègre et rejoue sa vérification avant son « prêt », mêmes fichiers ou non (aujourd'hui : mêmes
   fichiers seulement). Un « prêt » déjà donné se redit. L'essai de fusion se fait contre
   `origin/<principale>` à jour. Un test qui compare à une sortie de référence nomme les fichiers qu'il
   lit.
2. **Envoi.** Sous la règle d'envoi du projet, l'envoi de la seule branche d'une session à part vaut
   demande durable : la règle globale « rien n'est envoyé sans ma demande » (G-17) le dit, pour qu'aucun
   relais de l'auteur ne soit plus nécessaire. La session maître envoie sa propre branche et attend sa
   CI avant de la fusionner.
3. **Plafond de sessions sur le poste.** Avant de lancer une session à part, la session maître compte
   les sessions au travail sur le poste, tous projets confondus ; au plafond, elle attend une fin au lieu
   d'en lancer une autre, et le dit. Valeur du plafond et lieu de la règle : au questionnaire.
4. **Relance après la limite d'usage.** Quand une session à part s'arrête sur la limite, la session
   maître note l'heure de réouverture annoncée et la relance à cette heure, par un réveil programmé,
   sans attendre l'auteur. Session maître arrêtée elle aussi : la passation porte l'heure et la commande
   de relance.

Quatre mécanismes, plus de deux : le découpage en fiches se propose au questionnaire du chantier (skill
chantier, étape 1, « Découper »). Recommandé : garder 0061 entière, l'auteur voulant mesurer le lot.

## Mesure

Le lot 0061 puis 0054 (avec 0066) se mesure en entier sur la vague qui suit leurs deux fusions, pas
règle par règle (« À décider » de la passation du 2026-12-18). Pour 0061, relever :
- interventions de l'auteur pour un envoi relayé (2 dans la vague de registre/0059, 0 attendu) ;
- casses révélées par une fusion voisine, et branches de réparation (1 dans registre/0059) ;
- heures d'arrêt d'une session après la réouverture de la limite (environ 10 pour 0068, moins d'une
  attendue) ;
- sessions au travail en même temps sur le poste, au plus, contre le plafond ; minutes d'attente du
  verrou (25 pour 0068).

## Quand la lancer

Après la fusion de 0068 : 0068 touche CHANGELOG.md et `guide/migration.md`, et un seul chantier à la
fois (E-100). Avant 0054 et 0066, jamais en même temps : les deux changent la skill chantier. La skill
étant reliée à `~/.claude`, la fusion s'applique aussitôt aux projets suivis : fusionner entre deux
vagues.

## Sorti

Points de registre/0059 marqués 0061, laissés pour une fiche à part :
- budget de 400 mots pour tout `CLAUDE.md`, sortir du fichier ce qu'un contrôle applique déjà, chercher
  `CLAUDE.md, «` à la migration (guide de migration) ;
- brief d'un agent de code : toute écriture à une pièce commune passe par la session ;
- clôture de la skill chantier : relancer le calcul du backlog du projet ;
- CI raccourcie pour une branche de documents seuls, par un filtre de chemins donné aux projets ;
- `budget.mjs` de construire-ecran : vérifier le dossier servi, ou un port par session ;
- étudier `.claude/rules/` pour le modèle, sections « Code » et « Tests » de `modele/CLAUDE.md`.

## Tranché

- 2026-12-11, l'auteur, à la lecture du retour du projet A : « transmets le prompt et le chantier au
  projet A avec les consignes » ; la refacto du `CLAUDE.md` du projet A est lancée chez lui, en session
  à part, avant 0061 (registre/0059).
- 2026-12-18 : « 0061 me coute beaucoup en ce moment » ; 0061 et 0054 ensemble, la mesure par règle
  abandonnée, le lot mesuré en entier ; lot à mener « Dans une nouvelle discussion maitre qund 68 a
  fini ».
- 2026-12-18, nouvelle discussion maître : 0061 réduite proposée en premier, puis 0054 avec 0066, en
  deux chantiers à la suite ; « Oui, écris-la ».
