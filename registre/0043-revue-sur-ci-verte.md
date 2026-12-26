# 0043 — Revue sur CI verte, un test par garde de la spec

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-09` | 60 | 69 | `claude-opus-5-5` |

Règle remplacée le 2026-12-26 par registre/0071 : la revue ne part plus sur une CI verte, mais sur la
vérification de la branche, verte sur le poste. Le test par garde reste.

Ouvert le 2026-12-09, réservé par registre/0041 (tri, point 2). Échec : E-82. Règles : CH-15
(étape 5) et l'étape 7 de la skill chantier (inventaire de registre/0032).

Texte seul (skill chantier 1.7, « Texte seul (à l'essai) ») : une skill sans script et le
CHANGELOG. Estimation brute, sans l'écart médian : 60 (deux phrases d'une skill, le CHANGELOG, une
revue). Étapes 5 et 6 sautées ; à leur place, la garde et le contrôle des versions des skills.

Branche `chantier/0043`, partie de la tête de `chantier/0042` (même session, même worktree). Un
seul mécanisme : pas de découpe. Idées du backlog : ce dépôt n'en tient pas.

État de référence : `python .githooks/garde_publication.py --disque` sort en 0 sans message.

## Constat

Au projet A, la revue est partie sur une suite rouge : le relecteur a trouvé un test rouge, et deux
gardes de la spec n'avaient aucun test qui casse. Trois tours de revue, chantier à ×1,83, reprise
32 %.

## Discipline (entrer)

1. **Échec** : E-82, vécu, une seule occurrence : les consignes entrent « à l'essai ».
2. **Plus léger** : la CI existe ; la consigne dit de l'attendre. Aucun script ne sait qu'une revue
   va partir.
3. **Pour qui** : chantier de code mené par la skill chantier, session à part ou non. Lieu : la
   skill.
4. **Un seul endroit** : l'étape 5 (tests) et l'étape 7 (revue) de la skill chantier, nulle part
   ailleurs.
5. **Forme** : impératif.

## Spec

Écrite par la session à partir de la consigne de la session maître et du Tranché de 0041, sans
sous-agent de spec.

1. **Étape 5** : chaque garde que nomme la spec (« pas de X si … », « jamais X quand … ») a son
   test, qui échoue quand la garde manque.
2. **Étape 7** : la revue ne se confie qu'après la CI de la branche verte : committer, pousser la
   branche selon la règle du projet, lire le résultat de la CI. Rouge : retour à l'étape 6. Projet
   sans CI : sa vérification complète, verte, en tient lieu.
3. **Version** : chantier 1.9, sa ligne dans la section « À paraître » du CHANGELOG.

### Critères

- B1 : l'étape 7 ne peut pas se lire comme « revue sur la suite locale » quand le projet a une CI.
- B2 : l'étape 5 demande un test par garde nommée, en plus d'un test par critère.
- B3 : `python outils/controler_versions_skills.py` accepte ; `python .githooks/garde_publication.py
  --disque` sort en 0.

Après : `python outils/controler_versions_skills.py --base chantier/0042` : « `chantier` : 1.8 →
1.9, mineure ; accepté » ; `python .githooks/garde_publication.py --disque` sort en 0. Contre
main (base 7d5084b), le même contrôle refuse « 1.7 → 1.9 : un seul pas » : la CI de cette branche
rougit tant que `chantier/0042` n'est pas fusionnée dans main (voir « Reste »).

Revue (sous-agent neuf, diff contre la spec) : un tour, PASSE. Remarques reprises : la voie du
texte seul attend aussi la CI verte (rouge : corriger le texte) ; « la CI qui compte » quand
plusieurs tournent ; la liste relue tant que la CI n'apparaît pas ; le rouge de la principale lu
sur sa dernière CI ; l'envoi en arrière-plan, et la vérification complète si l'utilisateur refuse
l'envoi.

Mesure : partielle (trois chantiers dans une session).

Clôture, `python -I modele/outils/cout_chantier.py --branche chantier/0043 --depuis
2026-12-09T08:38:20Z --jusqua 2026-12-09T08:40:23Z`, relevé avant le commit de clôture :

```
total : 69 (68923 tokens : entrée, création de cache, sortie)
cache : 2379 (2379121 tokens lus en cache, hors total)
contexte le plus long : 223 (223155 tokens), session
rôles :
  session : 22 (21597)
  revue : 47 (47326)
reprise : 0 %, aucune revue NE PASSE PAS
```

Au-dessus de l'estimation (×1,15). Cause de l'écart : aucune des quatre valeurs de la convention
ne convient : l'estimation brute sous-comptait la revue, 47 à elle seule. Écart médian recalculé :
×0,64, inchangé ; 0043 en est écartée (mesure partielle).

## Reste

- Aucune borne aux rouges successifs de CI avant la revue : un rouge compte-t-il comme un tour ?
  Question pour l'utilisateur, au premier cas réel.
- Versions empilées : la CI de `chantier/0043` refuse 1.7 → 1.9 tant que `chantier/0042` n'est
  pas dans main ; une fois 0042 fusionnée, relancer la CI de cette branche (la base devient la
  tête de 0042, 1.8 → 1.9).

## Tranché

- 2026-12-09, l'auteur du dépôt, au tri de 0041 : « CI de la branche » verte avant la revue, pas
  la suite complète locale.
- 2026-12-09, l'utilisateur, au questionnaire de l'étape 3 : spec validée « tel quel » ; projet
  sans CI : sa vérification complète locale, verte, avant la revue.
