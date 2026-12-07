# 0008 — Chantiers en parallèle : contrats de chaque écran, fichiers attribués, budget mesuré

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `defaut` | `guide` | `en cours` | 60 | | `claude-opus-5-5` |

Rien n'est appliqué au modèle : les trois règles sont à tester (voir « Tranché »).

## Constat

2026-12-02, sur un projet d'application mené avec le modèle 4.3. Trois manques
sur l'architecture et le travail en parallèle :

1. **Contrat du premier écran seulement.** Le sujet « structure du code et contrats » de
   `modele/SUJETS.md` (butoir : premier fichier de code) a été traité pour le premier écran. Les
   chantiers suivants inventaient chacun leur contrat d'échanges, donc chacun attendait la fusion
   du précédent : quatre chantiers à la file au lieu de quatre en parallèle.
2. **Fichiers communs à tous les chantiers.** L'architecture en couches (moteur, stockage,
   serveur, écrans) fait traverser toutes les couches à chaque chantier « de bout en bout ». Chacun
   retouchait les mêmes fichiers communs (table des échanges, types) : deux chantiers ouverts
   ensemble se seraient heurtés à la fusion.
3. **Budget mesuré sur autre chose que sa décision.** La décision disait « moins de 100 ko
   téléchargés à la première ouverture ». Le contrôle de `./verifier` additionnait tous les
   fichiers de tous les écrans, non compressés. Le premier écran pesait déjà 94 ko sur 100 : le
   contrôle aurait refusé le deuxième écran sans que la décision soit enfreinte.

## Proposition

Trois règles indépendantes : chacune s'accepte ou s'écarte seule.

### Règle 1 — Contrats de tous les écrans avant le parallélisme

**Où.** `modele/CLAUDE.md`, section « Avant d'agir », après la ligne du premier fichier de code.
`modele/SUJETS.md`, un événement et un sujet. `global/skills/chantier/SKILL.md`, étape 2.

**Texte proposé.**

`modele/CLAUDE.md` :

> - Avant de lancer deux chantiers d'écrans en même temps, écris dans CONTRAT.md, pour chaque écran, ses échanges avec le serveur (requête, réponse, erreurs) et les fichiers qu'il écrit. Un chantier code contre ce contrat, sur des données fictives, sans attendre la fusion d'un autre.

`modele/SUJETS.md`, liste des événements reconnus : « chantiers d'écrans en parallèle » après
« premier écran codé ». Carte, une ligne après « structure du code et contrats » :

> | contrats de chaque écran (échanges, fichiers écrits, données fictives) | premier écran codé | chantiers d'écrans en parallèle | ouvert | |

`global/skills/chantier/SKILL.md`, fin de l'étape 2 :

> Chantier d'écran ouvert pendant qu'un autre l'est aussi : la fiche pointe la section de CONTRAT.md qui décrit ses échanges et ses fichiers écrits. Absente, s'arrêter et la proposer avant toute spec.

**Réversibilité : facile.** Trois ajouts de texte, retirés par un commit. Dans un projet, un
contrat écrit trop tôt se corrige au chantier qui le contredit ; le coût est d'écrire les contrats
avant d'en avoir besoin, quelques dizaines de lignes de CONTRAT.md. Limite : CONTRAT.md plafonne
à cent lignes, et quatre écrans peuvent l'atteindre.

### Règle 2 — Fichiers attribués par chantier

**Où.** `modele/CLAUDE.md`, section « Code », après « Pas d'abstraction avant le deuxième cas
réel ». `global/skills/chantier/SKILL.md`, section « Garde-fous ».

**Texte proposé.**

`modele/CLAUDE.md` :

> - Au deuxième écran, scinde chaque fichier commun aux couches (table des échanges, types) en un fichier par moment du parcours. Un chantier d'écran ajoute ses fichiers et ne modifie pas ceux d'un autre moment.

`global/skills/chantier/SKILL.md`, « Garde-fous » :

> - La fiche nomme les fichiers que le chantier crée ou modifie. Deux chantiers ouverts en même temps n'ont aucun fichier en commun ; sinon, le second attend la fusion du premier.

**Réversibilité : facile.** Dans un projet, regrouper des fichiers scindés revient à les
concaténer, et les tests de comportement ne changent pas. La découpe arrive au deuxième cas réel,
comme le veut déjà la règle « pas d'abstraction avant le deuxième cas ». Dans le modèle, deux
lignes à retirer.

### Règle 3 — Un contrôle mesure ce que sa décision nomme

**Où.** `modele/CLAUDE.md`, section « Preuve ».

**Texte proposé.**

> - Un contrôle de ./verifier mesure ce que nomme sa décision : même objet, même unité, même condition. Un budget de poids « à l'ouverture » se mesure écran par écran, sur ce qui est envoyé (compressé). Le contrôle cite la fiche de sa décision.

**Réversibilité : facile.** Une ligne. Le risque inverse existe : un contrôle trop étroit laisse
passer un vrai dépassement ; citer la fiche de la décision permet de relire l'un contre l'autre.

## Hors de la fiche

- Le texte proposé pour chaque règle reste ici, prêt pour le jour où elle passera dans le modèle.
- Les projets déjà ouverts ont des copies de `CLAUDE.md` et `SUJETS.md` : le modèle ne les met
  pas à jour.
- Une skill modifiée n'est terminée qu'après avoir marché dans un projet, mesure relevée (registre/0023).

## Tranché

- 2026-12-02, l'auteur du dépôt : les trois règles vont dans « À tester » (partie G du guide),
  pas encore dans le modèle. Elles viennent d'un seul projet.
- 2026-12-02, l'auteur du dépôt : règle 1, un sujet et un événement de plus dans `SUJETS.md`, en
  plus des lignes de `CLAUDE.md` et de la skill chantier, quand elle passera dans les règles.
- 2026-12-02, l'auteur du dépôt : règle 2, « moment du parcours », pas « écran ».
- 2026-12-07, l'auteur du dépôt, à l'entretien du registre, pour aligner 0008 sur le tranché 2 de 0009
  (pas de passage par « À tester », on juge à l'ajout si une règle est générale) : la règle 3 est
  générale et entre au modèle ; les règles 1 et 2, propres aux apps dont plusieurs écrans se
  codent en parallèle, restent à essayer au projet A.

## Fait

- `POUR-ALLER-PLUS-LOIN.md`, partie G : deux pratiques à tester, « Lancer des chantiers d'écrans
  en parallèle » (règles 1 et 2) et « Un contrôle mesure ce que sa décision nomme » (règle 3).
- CHANGELOG, « À paraître » : une ligne.

## Reste

- Essayer les trois pratiques dans le projet d'origine, mesure relevée.
- Règles 1 et 2 : après un essai qui a donné sa mesure (registre/0023), appliquer au modèle les
  textes ci-dessus, dans une nouvelle fiche qui renvoie à celle-ci.
- 2026-12-07, fait : règle 3 dans `modele/CLAUDE.md`, section « Preuve », et dans `guide/plus-loin.md`,
  partie C ; pratique retirée de `guide/a-tester.md`. Reste sa mesure dans un projet.
