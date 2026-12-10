# 0055 — « prêt » seulement sur une CI terminée

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `chantier` | `global` | `clos 2026-12-10` | 60 | 189 | `claude-opus-5-5` |

Ouverte le 2026-12-10, non lancée. Origine : le rapport d'usage de Claude Code (Insights) sur les
sessions du 2026-12-04 au 2026-12-10 ; ses comptes sont estimés par un modèle.

## Constat

- La section « Session à part (à l'essai) » de la skill chantier demande, à la fin, de dire
  « prêt » avec le numéro de la CI de la branche, pas avec son résultat.
- Le rapport relève des chantiers terminés sur une CI encore « en attente » ou « en file » (il cite
  0037, 0039, 0040 et 0045) et un envoi parti avant une CI verte.
- Côté session maître, la règle dit de ne pas attendre une CI en cours : le « prêt » revient donc
  plus tard, à la main.
- Le même rapport voit des fusions propres une à une, qui se contredisent une fois sur la branche
  principale (projet A : deux branches, attentes de tests opposées, une branche de réparation).

Lancée le 2026-12-10 à 14:26, dans la session maître : texte seul (skill chantier 1.11, « Texte
seul (à l'essai) ») ; une skill sans script, `ECHECS.md` et le CHANGELOG. Estimation brute, sans
l'écart médian : 60 (comparable : registre/0043, deux phrases d'une skill et le CHANGELOG, 69).
Étapes 5 et 6 sautées ; à leur place, la garde et le contrôle des versions des skills. Mesure :
partielle (session maître).

Branche `chantier/0055`. Un seul mécanisme, la fin d'une session à part : pas de découpe. Idées du
backlog : ce dépôt n'en tient pas. État de référence : `python .githooks/garde_publication.py
--disque` sort en 0 sans message.

## À faire

- Skill chantier, « Session à part » : après l'envoi, attendre la fin de la CI de la branche
  (`gh run watch <numéro> --exit-status`, en arrière-plan, sortie dans un fichier), puis dire
  « prêt » avec son résultat. Rouge : retour à l'étape 6, sans « prêt ».
- Après une fusion dans la branche principale, la session maître dit aux sessions encore ouvertes
  qui touchent les mêmes fichiers d'intégrer la branche principale avant leur « prêt ». Vérifier
  que la règle du `CLAUDE.md` de ce dépôt (« Exception : une autre branche ouverte touche les mêmes
  fichiers ») existe aussi dans le modèle ; sinon, la question va au questionnaire du chantier.
- Passer par `DISCIPLINE-DES-REGLES.md`.

## Discipline (entrer)

1. **Échec** : E-91, vécu, relevé par le rapport Insights (comptes estimés par un modèle) : la règle
   entre « à l'essai », comme le reste de la section.
2. **Plus léger** : un crochet `Stop` qui refuserait de finir tant qu'une CI tourne ne sait pas
   qu'une session est à part ni qu'elle va dire « prêt », et bloquerait la session maître, qui
   n'attend pas sa CI pour finir (registre/0009, Ag). La partie mécanique est déjà une commande :
   `gh run watch --exit-status`.
3. **Pour qui** : sessions parallèles, session à part menée par la skill chantier. Lieu : la skill.
4. **Un seul endroit** : la puce de fin de la section « Session à part » (CH-40 de l'inventaire
   de registre/0032), complétée ; l'attente elle-même renvoie à l'étape 7, sans la répéter.
5. **Forme** : impératif.

## Spec

Écrite par la session à partir de la fiche. Spec relue par un sous-agent neuf : 8 points, 8 repris
(renvoi à l'étape 7 au lieu de la recopier, rouge porté par la principale, sans CI ou envoi refusé,
CI absente bornée, fiche rouverte sur un rouge, point 2 posé au questionnaire, deux tournures,
commande du contrôle des versions).

Changements :

1. Skill chantier, section « Session à part (à l'essai) », la puce « À la fin » devient :
   « À la fin : intégrer la branche principale (`git merge --no-ff <principale>`), pousser la
   branche selon la règle du projet, puis attendre la fin de la CI qui compte sur le commit
   poussé, comme à l'étape 7 ; aucune CI lancée sur ce commit après dix minutes : le dire à la
   session maître, sans « prêt ». Verte : dire « prêt » à la session maître avec le hash, fait,
   reste, décisions, le numéro de la CI et son résultat (sans CI ou envoi refusé : la commande et
   la sortie de la vérification complète). Rouge : pas de « prêt » ; la fiche repasse « en
   cours », la conduite de l'étape 7 s'applique (un rouge que porte déjà la principale se dit à
   la session maître), puis la fiche se reclôt et son `cout_reel` se relève de nouveau. »
2. Selon le questionnaire (point 2 de la fiche) : la puce côté session maître (CH-41) gagne
   « Après une fusion, dire aux sessions ouvertes dont la branche touche les mêmes fichiers
   d'intégrer la branche principale avant leur « prêt ». »
3. Skill chantier : version 1.11 → 1.12.
4. `CHANGELOG.md` : une section « À paraître » en tête, une entrée.
5. `ECHECS.md` : la ligne E-91, règles liées CH-40 et CH-41.

Hors du changement : l'étape 7 et l'étape 9 restent telles quelles ; la règle des branches qui
touchent les mêmes fichiers reste dans `modele/SESSIONS_PARALLELES.md`, qui dit déjà « puis
l'autre intègre la branche principale et redit « prêt » ».

Critères d'acceptation :

- C1. La puce de fin dit d'attendre la fin de la CI sur le commit poussé avant « prêt », et
  « prêt » porte le résultat de la CI, ou, sans CI ou envoi refusé, la commande et la sortie de
  la vérification complète.
- C2. Une CI rouge ne donne pas de « prêt » ; la puce renvoie à la conduite de l'étape 7 sans la
  recopier, nomme le rouge porté par la principale, et rouvre la fiche avant de la reclore.
- C3. Une CI absente après dix minutes se dit à la session maître, sans « prêt ».
- C4. Hors les puces de fin et côté session maître et la version, aucune ligne de la skill ne
  change (`git diff -U0` sur la skill).
- C5. `python outils/controler_versions_skills.py` accepte le changement (code 0).
- C6. Le CHANGELOG porte l'entrée, avec registre/0055 et E-91.
- C7. `ECHECS.md` porte E-91, au format des lignes voisines (sept colonnes).
- C8. `python .githooks/garde_publication.py --disque` sort en 0.

## Revue

Tour 1, après la CI de la branche verte (48557264477) : PASSE, huit critères tenus, six remarques
sans blocage. Reprises dans la skill et le CHANGELOG, sans changer la décision : le cas sans CI
sorti de « Verte » et dit sans attente (1) ; « ou de le redire s'il est déjà donné » côté session
maître, comme `modele/SESSIONS_PARALLELES.md` (2) ; « qui décide » pour le rouge porté par la
principale (3) ; « cette puce se rejoue » après la reclôture (4) ; le CHANGELOG complété (5). Non
reprise : l'en-tête « non lancée » de la fiche, gardé comme historique, comme registre/0043 (6).

## Mesure

Sur la vague suivante : le nombre de « prêt » reçus avec une CI non terminée (cible 0) et le nombre
de fusions qui rougissent la branche principale.

## Clôture

Mesure : partielle (session maître).

Clôture, `python -I modele/outils/cout_chantier.py <transcription de la session maître> --depuis
2026-12-10T13:26:48Z --jusqua 2026-12-10T13:34:24Z`, relevé avant le commit de clôture :

```
total : 189 (188813 tokens : entrée, création de cache, sortie)
cache : 5889 (5889155 tokens lus en cache, hors total)
contexte le plus long : 210 (209976 tokens), session
rôles :
  session : 78 (77530)
  spec : 54 (54307)
  revue : 57 (56976)
reprise : 0 %, aucune revue NE PASSE PAS
```

Au-dessus de l'estimation (×3,15). Cause de l'écart : aucune des quatre valeurs de la convention
ne convient : l'estimation brute, prise sur registre/0043, omettait la relecture de la spec par un
sous-agent, ajoutée au texte seul par la skill 1.11 après 0043 (54 à elle seule), et la session
porte un contexte de 210 milliers, celui d'une session maître longue. Écart médian recalculé,
`python -I modele/outils/cout_chantier.py --ecart registre` : ×1,21, inchangé ; 0055 en est
écartée (mesure partielle). Tests : aucun (texte seul) ; contrôles : garde `--disque` code 0,
`outils/controler_versions_skills.py` accepté (1.11 → 1.12). Tours de revue : 1, PASSE.
Remontées : 0, un seul modèle.

## Reste

- Mesure de la fiche à relever sur la vague suivante : « prêt » reçus avec une CI non terminée,
  fusions qui rougissent la branche principale.
- 0054 modifie aussi la skill chantier : elle part de cette version 1.12.

## Tranché

- 2026-12-10, l'auteur du dépôt : ouvrir la fiche.
- 2026-12-10, l'auteur du dépôt : « Tout tel quel » ; spec validée ; la session maître prévient, après une fusion, les sessions ouvertes sur les mêmes fichiers (ligne ajoutée à la puce côté session maître).
