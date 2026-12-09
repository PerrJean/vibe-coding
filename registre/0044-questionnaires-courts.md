# 0044 — Questionnaires courts : l'enjeu d'abord, « tout tel quel » en premier

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-09` | 60 | 131 | `claude-opus-5-5` |

Ouvert le 2026-12-09, réservé par registre/0041 (tri, point 3). Échec : E-83. Règles : CH-13
(étape 3 de la skill chantier) et PA-17 (questionnaire de vague de la skill passation), inventaire
de registre/0032.

Texte seul (skill chantier 1.7, « Texte seul (à l'essai) ») : deux skills sans script et le
CHANGELOG. Estimation brute, sans l'écart médian : 60 (une phrase dans deux skills, le CHANGELOG,
une revue). Étapes 5 et 6 sautées ; à leur place, la garde et le contrôle des versions des skills.

Branche `chantier/0044`, partie de la tête de `chantier/0043` (même session, même worktree). Un
seul mécanisme, le questionnaire : pas de découpe. Idées du backlog : ce dépôt n'en tient pas.

État de référence : `python .githooks/garde_publication.py --disque` sort en 0 sans message.

## Constat

Au projet A, dix-sept notes à valider sans enjeu dit : l'auteur ne les a pas lues (« c'est trop,
quel enjeu ? ») ; l'enjeu dit, tout a été validé d'un coup.

## Discipline (entrer)

1. **Échec** : E-83, vécu, une seule occurrence : les consignes entrent « à l'essai ».
2. **Plus léger** : aucun script ne rédige une question ; une phrase dans chaque skill qui pose un
   questionnaire.
3. **Pour qui** : tout utilisateur qui valide un questionnaire ; sessions maîtres en fin de vague.
   Lieu : les deux skills.
4. **Un seul endroit** : CH-13 et PA-17, les deux seuls questionnaires de validation des skills
   communes ; la même phrase dans les deux, faute d'un `CLAUDE.md` à compléter (budget de
   `global/CLAUDE.md` à 396 mots sur 400, et consigne de ne toucher à aucun `CLAUDE.md`).
5. **Forme** : impératif.

## Spec

Écrite par la session à partir de la consigne de la session maître, sans sous-agent de spec.

1. **Skill chantier, étape 3** : le questionnaire s'ouvre sur l'enjeu (ce qui change si l'on
   valide ou non, ce qui se corrigera plus tard) ; il ne détaille que ce qui décide ; sa première
   option est « tout tel quel », qui retient chaque recommandation.
2. **Skill passation, passation de vague, temps 1** : la même forme pour le questionnaire des
   questions « À décider ».
3. **Versions** : chantier 1.10, passation 4.10 ; leur ligne dans la section « À paraître » du
   CHANGELOG.

### Critères

- C1 : les deux questionnaires disent l'enjeu avant le détail, et proposent « tout tel quel » en
  premier.
- C2 : « ne détailler que ce qui décide » ne retire aucune question ouverte : une question reste
  posée, son détail seul se réduit.
- C3 : `python outils/controler_versions_skills.py` accepte ; `python .githooks/garde_publication.py
  --disque` sort en 0.

Revue (sous-agent neuf, diff contre la spec), premier tour : NE PASSE PAS. Bloquant : la place de
« tout tel quel » avec un outil de questions à choix (options par question, quatre questions par
appel) n'était pas dite. Corrigé : à plus d'une question, la première du premier appel est
« Tout tel quel ? », qui vaut pour les appels suivants. Remarques reprises : l'enjeu en deux lignes
avant le premier appel ; une option recommandée par question, celle de la session maître pour une
question de « À décider » qui n'en a pas ; « ce qui distingue ses options » au lieu de « ce qui
décide ».

Second tour, sous-agent neuf : PASSE. Remarques reprises : « tout tel quel » vaut pour les appels
suivants, qui ne se font pas ; une réponse donnée à une autre question du même appel prime sur lui.

Après : `python outils/controler_versions_skills.py --base chantier/0043` : « `chantier` : 1.9 →
1.10, mineure ; `passation` : 4.9 → 4.10, mineure ; accepté » ; `python
.githooks/garde_publication.py --disque` sort en 0. Contre main, le contrôle refuse le double pas
tant que 0042 et 0043 n'y sont pas fusionnées (voir le « Reste » de 0043).

Mesure : partielle (trois chantiers dans une session).

Clôture, `python -I modele/outils/cout_chantier.py --branche chantier/0044 --depuis
2026-12-09T08:40:24Z --jusqua 2026-12-09T08:42:45Z`, relevé avant le commit de clôture :

```
total : 131 (130608 tokens : entrée, création de cache, sortie)
cache : 2219 (2218766 tokens lus en cache, hors total)
contexte le plus long : 236 (235995 tokens), session
rôles :
  session : 20 (20044)
  revue : 111 (110564)
reprise : 50 % après la coupure du 2026-12-09T08:41:41Z, premier rendu NE PASSE PAS d'une revue : revue du diff 0044 contre la spec
```

Au-dessus de l'estimation (×2,18). Cause de l'écart : `défaut évitable par le processus` : la
spec, écrite sans sous-agent de spec, ne disait pas comment la forme voulue tient dans l'outil de
questions à choix ; trouvé à la revue. Même cause que 0042 : une seule fiche `defaut` de méthode
pour les deux, à ouvrir par la session maître. Écart médian recalculé : ×0,64, inchangé ; 0044 en
est écartée (mesure partielle).

## Reste

- Étape 3 de la skill chantier, question groupée des idées (hors diff) : au-delà d'une idée, les
  trois choix par idée ne tiennent pas dans les quatre options d'une question ; « tout tel quel »
  la contourne, la réponse question par question non. Remarque de la revue de 0044.

## Tranché

- 2026-12-09, l'utilisateur, au questionnaire de l'étape 3 : spec validée « tel quel », pour
  l'étape 3 de la skill chantier et le questionnaire de vague de la skill passation ; écarté :
  la même forme à la validation de la spec (étape 4).
