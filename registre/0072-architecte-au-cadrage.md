# 0072 — L'architecte au cadrage, pas au dépassement

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `en cours` | 400 | | `claude-opus-5-6` |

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
   architecte. construire-ecran renvoie déjà aux cas de la skill chantier : inchangée.
5. **Forme** : impératif. Tout entre « à l'essai » (un seul projet).

## Spec

Fichiers : `global/skills/chantier/SKILL.md` (1.18), `global/skills/architecte/SKILL.md` (1.3), `CHANGELOG.md`,
`guide/migration.md` (`M72-1`), `ECHECS.md` (E-104), cette fiche. Aucun script.

1. **Mesure et plafond qui font foi.** Chantier, étape 1, « Architecte » : la mesure d'un bloc est celle du contrôle du
   projet quand il en a un, sinon celle de la carte ; son plafond est le plus bas de ceux qui s'appliquent (budget de
   `blocs.json`, contrôle ou test du projet, décision du registre). La marge s'en déduit, pour les quatre cas.
2. **Cas de l'alerte.** Le troisième cas (« un bloc touché déjà « dépassé » grossit ») devient : la mesure d'un bloc
   touché qui grossit, ajout estimé compris, atteint l'alerte (80 % de ce plafond, lignes ou octets). Il couvre le bloc déjà dépassé, le bloc déjà en alerte et celui que le chantier y fait entrer. Les trois
   autres cas ne changent pas.
3. **Avis déjà rendu.** Dans ce seul troisième cas, un avis d'une fiche close vaut encore si l'option qu'il a retenue
   est en place et si l'ajout de ce chantier, plus ceux faits depuis, tient dans l'ajout qu'il prévoyait : la fiche le
   cite avec ces chiffres, sans nouvel appel.
4. **Avant le questionnaire, et vérifiable.** L'avis s'écrit dans une section `## Avis d'architecte` de la fiche,
   committée avant le premier appel du questionnaire de l'étape 3.
5. **La spec chiffre.** Chantier, étape 4 : pour chaque bloc touché qui a un budget, la spec donne la mesure de départ,
   l'ajout prévu, le plafond à tenir et l'option de structure retenue.
6. **Dépassement en cours de chantier.** Section nouvelle de la skill chantier, « Dépassement d'un plafond ». Code vert,
   puis après chaque correction : remesurer les blocs touchés. Un plafond dépassé (budget du bloc, plafond de la spec
   ou d'un contrôle du projet) : arrêter le code, revenir à l'étape 4 ; avis de l'architecte sur la mesure réelle, spec
   complétée, question à l'utilisateur. Avant sa réponse : ne relever aucun plafond, ne raccourcir ni commentaire ni nom
   pour tenir. Alerte franchie sans plafond dépassé ni avis : une ligne au « Reste » de la fiche, le chantier continue.
7. **Refactos en attente** (reste de registre/0060). Skill architecte, « Prévoir » : quand un bloc atteint l'alerte,
   l'avis passe par « Arbitrer » les lignes de refacto en attente qui touchent ses fichiers ; celles qui sortent
   « maintenant » entrent parmi les options chiffrées. Section 7 et table « Quand » : ce moment s'ajoute à la passation
   de vague.
8. **Options de structure.** Skill architecte, « Décider » : un bloc en alerte reçoit au moins une option qui ne relève
   aucun budget (chargement différé, mise en commun, découpe, réduction) ; « budget relevé » n'est jamais seule.
9. **Écarté de la proposition du 2026-12-18** : l'avis dû au deuxième cas réel d'une même logique (la section « Mise en
   commun » de la skill chantier le traite déjà) ; changer la carte, qui n'écrit jamais « non requis ».
10. **Migration `M72-1`** : rien à copier ; déclarer d'abord `racine_servie` si `M60-1` est due. Mesure : sur cinq
    chantiers d'écran, plafonds relevés en cours de route, avis committés avant le questionnaire, blocs entrés dans
    l'alerte sans avis. Référence : 1, 0 sur 5, 1. Attendu : 0, tous ceux qui étaient dus, 0.

### Critères

- A1 : la référence, rejouée sur le texte : 0107, 0125 et 0130 donnent « appelée » ; 0122 non, le bloc ne grossit pas ;
  0119 non, à 79,8 % prévus, puis une ligne au « Reste », l'alerte étant franchie à la fin.
- A2 : un bloc en alerte que le chantier ne fait pas grossir n'appelle rien.
- A3 : aucun texte de `global/`, `modele/` ou `guide/` ne garde l'ancien troisième cas comme règle en vigueur.
- A4 : `controler_versions_skills.py` accepte ; garde `--disque` à 0.

## Tranché
