# La couche de projet : `ecrans.json`

À la racine du projet, créé depuis `gabarit-ecrans.json` au premier écran. La skill et l'outil le lisent ; ils ne
devinent aucun champ. Un champ vide se demande à l'utilisateur, puis s'écrit dans le fichier.
`node <skill>/outils/budget.mjs --plancher` liste ce qui manque (code 2). Une couche gardée ailleurs (revue sans droit
de modifier le projet) se passe par `--couche <fichier>`.

| Champ | Exemple | Rôle |
|---|---|---|
| `profils` | `{ "telephone": { "mode": "pwa-android", "donnees_tailles": "fr-2026-11" } }` | Appareils servis ; un fichier de référence par profil (`telephone.md`) |
| `profils.<p>.mode` | `"pwa-android"` ou `"navigateur"` | Calcul de la hauteur utile |
| `profils.<p>.donnees_tailles` | `"fr-2026-11"`, `"monde-2026-11"` | Données du plancher (`donnees/`) ; le pays des utilisateurs, sinon le monde |
| `profils.<p>.fenetre` | `{ "largeur": 360, "hauteur": 652, "mesuree_le": "2026-12-07", "appareil": "…" }` | Mode `navigateur` seulement : fenêtre mesurée sur un téléphone |
| `servir` | `{ "commande": "npm run fictif", "adresse": "http://127.0.0.1:4173/" }` | L'app servie **sur données fictives** ; la commande est lancée si l'adresse ne répond pas |
| `ecrans` | `[{ "nom": "Accueil", "chemin": "/", "etats": [{ "nom": "liste dépliée", "clics": ["#voir-plus"] }], "longueur_variable": "dépend du nombre d'opérations" }]` | Quoi mesurer. L'ouverture est toujours mesurée ; un état ajoute ses clics, ou se sert à sa propre adresse (`"chemin": "/?jeu=vide"`) : un état de données (vide, erreur, hors ligne) vient d'un jeu fictif à part. `longueur_variable` : la raison, et F4 ne s'y applique pas |
| `reperes` | `{ "action": ".bouton-plein", "verdict": ".verdict", "barre": ".barre", "contenu": ".ecran", "ignorer": ".toast" }` | Sélecteurs de remplacement quand le code ne porte pas les attributs par défaut |
| `surcharges` | `[{ "regle": "F4", "statut": "déconseillé", "decision": "registre/0045" }]` | Statut ou seuil (`"seuil": 24`) changé par une fiche du registre ; sans `decision`, ignorée |
| `regles_projet` | `[{ "id": "G1", "regle": "…", "statut": "interdit", "decision": "registre/0012" }]` | Règles propres au projet, vérifiées à l'œil ; jamais un identifiant du tronc (F1 à F14) |
| `charte`, `registre`, `inventaire` | `"CHARTE_DESIGN.md"`, `"registre/"`, `"ECRANS.md"` | Ce que la skill lit d'abord ; l'inventaire reçoit les raisons des déconseillés gardés |
| `verification` | `"./verifier"` | Commande lancée en fin de skill |

## Les attributs par défaut

Posés dans le code des écrans, ils évitent toute déduction :

| Attribut | Où |
|---|---|
| `data-ecran-action="principale"` | L'action principale (bouton, lien ou carte-lien), une par écran ou par couche |
| `data-ecran-verdict` | La phrase qui dit où en est l'utilisateur |
| `data-ecran-barre` | La barre fixe du bas de l'app |
| `data-ecran-contenu` | Le conteneur de l'écran (sinon le `main` unique) |
| `data-ecran-ignore` | Ce que la mesure ignore : bandeau, toast |
| `data-ecran-depliant` | Un dépliant qui n'est ni `details` ni un bouton `aria-expanded` |

Sans attribut ni sélecteur, l'outil déduit la barre (élément fixe collé au bas, 90 % de la largeur) et l'action
(bouton d'envoi du formulaire). Chaque déduction s'écrit « déduit, à confirmer » dans la sortie. La phrase-verdict
et une action en carte-lien ne se déduisent jamais : elles se déclarent. La déduction du verdict (premier paragraphe
après le titre) s'est trompée deux fois sur deux à l'essai du 2026-12-07 ; elle est retirée.

## Surcharger une règle

- Durcir (Avis vers interdit) : une fiche du registre qui le décide, citée dans `surcharges`.
- Assouplir une règle de niveau Étude ou Norme : d'abord l'avant / après avec la preuve ; l'utilisateur tranche ; la
  fiche cite sa réponse. L'outil le rappelle à chaque mesure.
- Une remarque de relecture qui contredit une décision du registre est écartée, fiche citée.
