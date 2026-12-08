# 0035 — Installation proportionnée : essai commandé au projet A

| nature | etape | statut | cout_estime | cout_reel | modele |
|---|---|---|---|---|---|
| `arbitrage` | `modele` | `en cours` | 5 | | `claude-opus-5-5` |

Commande d'essai de ce dépôt au projet A, sur son constat majeur du 2026-12-08 (échec E-77).
L'essai d'Ak (registre/0028) a sorti la suite complète de l'envoi de la principale et de la
fusion ; l'installation sur le poste qui sert l'app la jouait encore. Registre/0033 fixe les
niveaux de vérification du commit à la CI ; l'installation est un niveau de plus, propre aux
projets qui s'installent quelque part.

## Constat

Chiffres relevés par le projet A, sortie de son installateur.

- L'installateur du projet copie la branche (`git clone --depth 1`), lance `npm ci`, puis
  `./verifier` complet ; s'il passe, il arrête l'app, échange les dossiers et relance la tâche
  planifiée. La mise à jour au démarrage du poste suit le même chemin.
- 2026-12-08 : mise à jour refusée, version en place gardée. « 1 échec(s), 1 avertissement(s),
  602,7 s » ; seul échec : un auto-test du vérifieur coupé à 480 000 ms. La CI de la principale
  était verte pour ce commit.
- Rien ne vérifiait, après l'échange, que l'app relancée répondait : le seul risque propre à
  l'installation (dépendances, chemins, port, tâche planifiée).

## Principe

L'installation répond à « cette version marche-t-elle sur ce poste ? », pas à « le code est-il
juste ? », que la CI a tranché pour le commit.

## Commande

Au projet A, tout de suite, dans son installateur :

1. Avant la copie : la dernière CI du commit à installer est verte (`gh run list --commit`).
   Rouge ou en cours : rien n'est installé. Sans réseau ou sans `gh` : la mise à jour
   automatique n'installe rien et l'écrit au journal ; l'humain peut forcer à la main par une
   option explicite, qui joue alors `./verifier --fusion` sur la copie.
2. Sur la copie : `npm ci`, puis les seuls contrôles du poste (version de Node, bash de Git,
   outils présents). Ni suite complète, ni auto-tests du vérifieur.
3. Après l'échange : un contrôle de santé de l'app relancée, par une requête locale qui ne lit
   aucune donnée réelle, avec un délai. En échec : retour automatique à la version précédente,
   ligne `refusee` au journal, bandeau d'accueil comme aujourd'hui.
4. Durée de l'installation mesurée à chaque passage, par étape ; le budget s'écrit d'après les
   mesures de l'essai, pas avant.
5. Le projet A note l'écart dans une fiche d'essai et ne change rien d'autre à ses crochets.

En attendant cet essai : ne pas retenter l'installation actuelle, même poste au calme ; l'app
reste sur sa version précédente, qui tourne.

## À tester

- Attendu : aucune installation refusée sans défaut réel ; toute version qui ne démarre pas
  revient seule à la précédente.
- Mesure, relevée par le projet A : installations tentées, acceptées, refusées (et par quel
  contrôle), retours arrière ; durée par étape. Avant : 602,7 s, refusée sans défaut.
- Le résultat revient ici : s'il est bon, le principe et les quatre contrôles entrent au guide,
  en hypothèse, pour tout projet du modèle qui s'installe ; règle commune au deuxième projet.

## Tranché

- 2026-12-08, l'auteur du dépôt : « Essai commandé tout de suite », plutôt qu'à la prochaine
  migration.
- 2026-12-08, l'auteur du dépôt, sans réseau ni `gh` : « Attend, forçage humain » ; l'option
  forcée joue `./verifier --fusion` en local.
