# 0036 — Liste d'équivalence et découpe d'un chantier (skill chantier, à l'essai)

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `global` | `en cours` | 5 | | `claude-opus-5-5` |

Deux hypothèses entrées dans la skill chantier 1.4, nées du retour de registre/0018 (échec
E-78). En cours jusqu'à un essai mesuré dans un projet.

## Constat

Registre/0018, partie (a) : la spec remplaçait la vérification complète de l'envoi par une
vérification de la plage, sans dire ce que la complète garantissait. Quatre revues NE PASSE PAS,
chacune trouvant une garantie perdue (historique de la plage, fusions, auteurs des commits
intermédiaires, fichiers marqués binaires, branche orpheline) ; dix-huit points de spec au lieu
de six ; coût ×18,46 sur l'estimation, sous-agents seuls. Le chantier touchait trois mécanismes
d'un bloc (crochets, vérifieur, CI) : chaque correction rejouait tous les bancs.

## Les cinq réponses (DISCIPLINE-DES-REGLES.md)

1. **Échec évité** : E-78, vécu, un seul cas. Les deux lignes entrent donc comme hypothèses,
   marquées « à l'essai » dans la skill.
2. **Pourquoi pas plus léger** : aucun script ne sait dire qu'un contrôle est remplacé ou allégé,
   ni ce que le remplacé garantissait ; c'est une lecture de la demande. La découpe pourrait se
   compter (fichiers touchés par famille), mais le nombre de fichiers ne dit pas le nombre de
   mécanismes. Pas de simplification qui rende l'échec impossible. Reste une consigne écrite.
3. **Pour qui, où** : une session qui mène un chantier, avancée ou sans surveillance ; la skill
   chantier, lue à la demande, pas un `CLAUDE.md`.
4. **Un seul endroit** : complète CH-06 (étape 1, estimer) et CH-14 (étape 4, spec) de
   l'inventaire de registre/0032 ; aucune règle proche ailleurs.
5. **Forme** : à l'impératif, en consigne positive.

## Texte entré

- Étape 1 : un chantier qui touche plus de deux mécanismes se propose en une fiche par
  mécanisme, au questionnaire de l'étape 3 ; le garder entier se note au tranché.
- Étape 4 : un chantier qui remplace ou allège un contrôle commence sa spec par une liste
  d'équivalence (garanti avant, garanti après, écart accepté) ; chaque ligne donne un critère.

## À tester

- Attendu : un chantier qui remplace ou allège un contrôle passe sa première revue sans garantie
  perdue trouvée après coup ; un chantier découpé reste sous le double de son estimation par
  fiche.
- Mesure : à la clôture des deux prochains chantiers concernés, le nombre de revues NE PASSE PAS
  dont un point est une garantie absente de la liste d'équivalence, et l'écart par fiche, relevé
  par `outils/cout_chantier.py`.
- Essai : le prochain chantier de ce dépôt ou du projet A qui remplace un contrôle (registre/0033
  en est un s'il n'a pas déjà écrit sa spec).

## Tranché

- 2026-12-08, l'auteur du dépôt : « Oui, après 0034 » — les deux lignes entrent dans la skill
  chantier, après la fusion de registre/0034, comme hypothèses rattachées à E-78.
