#!/usr/bin/env bash
# Teste les crochets de modele/.githooks/ (critères C1 à C6, C8, C9 et C15 de registre/0018, avec
# les points 2 et 7 de sa spec ; K1 et K2 de registre/0033 : envoi de main par plage, fusion sur
# main jugée par la CI du commit fusionné ; K3 de registre/0071 : CI verte mais arbre de l'index
# différent de ceux des commits fusionnés, ./verifier --fusion sur le poste ; disque différent de
# l'index, refus) dans un projet jetable tiré de modele/, crochets actifs, avec un dépôt distant
# nu local (origin). Les critères de plage du second et du troisième tour (C10 à
# C14, C16 à C24) sont dans outils/tester_crochets_plage.sh ; l'outillage commun (faux node, faux
# gh, projet jetable, aides) dans outils/crochets_commun.sh.
#   outils/tester_crochets.sh [bash à tester] [--critere ID]...
#   (bash par défaut ; sous macOS, /bin/bash est le 3.2 ; --critere C5 : mise en place et C5 seuls)
# Commits et envois passent par git, qui appelle les crochets. S'en passent seulement
# l'historique de départ (un défaut ancien, src/vieux.mjs, au-delà de la limite dure) et ce qui
# vient « d'un poste sans crochets » (sans_crochets).
# Code 0 si tout passe, 1 sinon. Compatible avec le bash 3.2 de macOS.
set -u
CRITERES="C1 C2 C3 C9 C4 K1 C15 C5 C6 C8 K2 K3"
. "$(dirname "$0")/crochets_commun.sh"
cause_vieux() { seul_echec "$1" "src/vieux.mjs : 900 lignes"; }

mise_en_place
gros > src/vieux.mjs
git add src/vieux.mjs
git commit -qm "défaut ancien : src/vieux.mjs au-delà de la limite dure"
git branch travail/c1
git branch travail/a-supprimer
brancher_distant main travail/c1 travail/a-supprimer
verifie "préalable : travail/c1 et travail/a-supprimer sur le distant" \
  eval 'sur_distant travail/c1 && sur_distant travail/a-supprimer'
verifie "préalable : gh introuvable dans le PATH sans gh" \
  test -z "$(env PATH="$PATH_SANS_GH" "$bash_chemin" -c 'command -v gh')"

if critere_actif C1; then
echo "== C1 : poussée d'une branche déjà sur le distant"
git checkout -q travail/c1
modifier src/alpha.mjs "// c1"
operation c1 git push origin travail/c1
accepte "C1 : poussée acceptée, le défaut ancien de main est hors de la plage" c1
verifie "C1 : travail/c1 à jour sur le distant" sur_distant travail/c1
journal "C1 : alpha.test.mjs lancé (module de la plage)" c1 recu c1 alpha.test.mjs
journal "C1 : beta.test.mjs non lancé (hors plage)" c1 non_recu c1 beta.test.mjs
journal "C1 : gamma.test.mjs non lancé (hors plage)" c1 non_recu c1 gamma.test.mjs
verifie "préalable : les crochets tournent sous le bash testé" test -s "$tmp/bash.log"

echo "== C1 : deux branches dans un envoi, une vérification par réf."
# travail/m2 est sortie : ses tests tournent ; ceux de travail/m1, non sortie, non (spec 11).
git checkout -q -b travail/m1 origin/main; modifier src/alpha.mjs "// m1"
git checkout -q -b travail/m2 origin/main; modifier src/beta.mjs "// m2"
operation c1-deux git push origin travail/m1 travail/m2
accepte "C1 : envoi de deux branches accepté" c1-deux
verifie "C1 : travail/m1 et travail/m2 sur le distant" eval 'sur_distant travail/m1 && sur_distant travail/m2'
journal "C1 : beta.test.mjs lancé (travail/m2, sortie)" c1-deux recu c1-deux beta.test.mjs
journal "C1 : alpha.test.mjs non lancé (travail/m1, non sortie)" c1-deux non_recu c1-deux alpha.test.mjs
verifie "C1 : travail/m1 annonce « tests non joués »" dit c1-deux "tests non joués"
journal "C1 : gamma.test.mjs non lancé" c1-deux non_recu c1-deux gamma.test.mjs

echo "== C1 : suppression d'une branche distante, rien à vérifier"
operation c1-suppr git push origin --delete travail/a-supprimer
accepte "C1 : suppression acceptée" c1-suppr
verifie "C1 : travail/a-supprimer retirée du distant" absent_distant travail/a-supprimer
journal "C1 : aucun test lancé" c1-suppr test ! -s "$tmp/c1-suppr.node"
fi

# main local a un commit non envoyé (alpha) : il fait partie de la plage de C2, car la base est
# la base commune avec origin/main, pas avec main ; C4 et K1 l'envoient.
if critere_actif C2 C4 K1; then
  git checkout -q main
  modifier src/alpha.mjs "// main, pas encore envoyé"
fi
if critere_actif C2; then
echo "== C2 : première poussée, base sur origin/main"
git checkout -q -b travail/c2
modifier src/beta.mjs "// c2"
operation c2 git push -u origin travail/c2
accepte "C2 : première poussée acceptée, le défaut ancien est hors de la plage" c2
verifie "C2 : travail/c2 sur le distant" sur_distant travail/c2
journal "C2 : beta.test.mjs lancé (commit de la branche)" c2 recu c2 beta.test.mjs
journal "C2 : alpha.test.mjs lancé (commit de main absent d'origin/main)" c2 recu c2 alpha.test.mjs
journal "C2 : gamma.test.mjs non lancé (hors plage)" c2 non_recu c2 gamma.test.mjs
fi

if critere_actif C3; then
echo "== C3 : secret ajouté dans la plage"
git checkout -q -b travail/c3 origin/main
echo "$SECRET_LIGNE" >> src/gamma.mjs; git add src/gamma.mjs
sans_crochets commit -qm "secret venu d'un poste sans crochets"
operation c3 git push -u origin travail/c3
refuse "C3 : poussée refusée" c3
verifie "C3 : travail/c3 absente du distant" absent_distant travail/c3
verifie "C3 : le refus nomme un secret" dit c3 "secret probable"
verifie "C3 : le refus ne vient pas du défaut ancien (src/vieux.mjs non cité)" tait c3 vieux.mjs
fi

if critere_actif C9; then
echo "== C9 : branche dont le nom contient « chantier », test de la plage en échec"
git checkout -q -b claude/chantier-x origin/main; modifier src/beta.mjs "// c9 x"
operation c9-chantier env FAUX_NODE_ECHEC=beta.test.mjs git push origin claude/chantier-x
accepte "C9 : claude/chantier-x, poussée acceptée" c9-chantier
verifie "C9 : claude/chantier-x, échec annoncé NON bloquant" dit c9-chantier "NON bloquant"
journal "C9 : beta.test.mjs lancé" c9-chantier recu c9-chantier beta.test.mjs
# HEAD détachée sur le même commit : c'est le nom de la branche poussée qui décide.
git checkout -q -b claude/chantier-y origin/main; modifier src/beta.mjs "// c9 y"
git checkout -q --detach
operation c9-detache env FAUX_NODE_ECHEC=beta.test.mjs git push origin claude/chantier-y
accepte "C9 : HEAD détachée, claude/chantier-y poussée : acceptée" c9-detache
verifie "C9 : HEAD détachée, échec annoncé NON bloquant" dit c9-detache "NON bloquant"
git checkout -q -b claude/autre-c9 origin/main; modifier src/beta.mjs "// c9 autre"
operation c9-autre env FAUX_NODE_ECHEC=beta.test.mjs git push origin claude/autre-c9
refuse "C9 : claude/autre-c9, poussée refusée" c9-autre
verifie "C9 : claude/autre-c9, refus dû aux tests" dit c9-autre "tests en échec"
verifie "C9 : claude/autre-c9 absente du distant" absent_distant claude/autre-c9
fi

if tout_joue; then
echo "== Spec 7 : commit sur claude/chantier-rapide, test en échec"
git checkout -q -b claude/chantier-rapide origin/main
echo "// rapide" >> src/beta.mjs; git add src/beta.mjs
operation s7-rapide env FAUX_NODE_ECHEC=beta.test.mjs git commit -qm rapide
accepte "Spec 7 : commit accepté" s7-rapide
verifie "Spec 7 : échec annoncé NON bloquant" dit s7-rapide "NON bloquant"
git reset -q --hard

echo "== Spec 2 : fichiers de la plage lus dans TIP, pas sur le disque"
git checkout -q -b travail/tip-gros origin/main
gros >> src/alpha.mjs; git add src/alpha.mjs
sans_crochets commit -qm "alpha au-delà de la limite dure, poste sans crochets"
git show HEAD~1:src/alpha.mjs > src/alpha.mjs   # disque court, TIP trop long
operation s2-tip git push origin travail/tip-gros
refuse "Spec 2 : src/alpha.mjs trop long dans TIP, court sur le disque : refusée" s2-tip
verifie "Spec 2 : le refus nomme src/alpha.mjs (901 lignes)" dit s2-tip "src/alpha.mjs : 901 lignes"
git checkout -q -- src/alpha.mjs
git checkout -q -b travail/disque-gros origin/main
modifier src/alpha.mjs "// court dans TIP"
gros >> src/alpha.mjs                           # disque trop long, TIP court
operation s2-disque git push origin travail/disque-gros
accepte "Spec 2 : src/alpha.mjs trop long sur le disque seulement : acceptée" s2-disque
git checkout -q -- src/alpha.mjs
fi

if critere_actif C4 K1; then
echo "== C4, K1 : poussée de main, plage sur le sha envoyé (registre/0033, point 5.1)"
# main porte un commit non envoyé (alpha, C2) ; le défaut ancien est déjà sur origin/main.
git checkout -q main
operation c4 env FAUX_NODE_ECHEC=gamma.test.mjs git push origin main
accepte "K1 : poussée de main acceptée, test rouge (gamma) et défaut ancien hors de la plage" c4
verifie "K1 : main à jour sur le distant" sur_distant main
verifie "C4 : plage de main annoncée" dit c4 "== Envoi de main : plage"
verifie "C4 : défaut ancien non cité (src/vieux.mjs hors de la plage)" tait c4 vieux.mjs
journal "C4 : alpha.test.mjs lancé (module de la plage)" c4 recu c4 alpha.test.mjs
journal "K1 : aucun test hors de la plage lancé (un seul appel de node)" c4 \
  eval '[ "$(appels c4)" = 1 ] && non_recu c4 beta.test.mjs && non_recu c4 gamma.test.mjs'
git checkout -q -b travail/c4 origin/main; modifier src/gamma.mjs "// c4"
git checkout -q main; modifier src/beta.mjs "// c4, main"
operation c4-deux git push origin main travail/c4
accepte "C4 : main et une branche dans un envoi : accepté" c4-deux
verifie "C4 : main et travail/c4 sur le distant" eval 'sur_distant main && sur_distant travail/c4'
verifie "C4 : une plage par réf., main comprise" \
  eval 'dit c4-deux "== Envoi de main : plage" && dit c4-deux "== Envoi de travail/c4 : plage"'
verifie "C4 : aucune vérification complète" tait c4-deux "== Résultat (complet"
journal "C4 : beta.test.mjs lancé (main, sortie)" c4-deux recu c4-deux beta.test.mjs
journal "C4 : gamma.test.mjs (travail/c4, non sortie) et alpha.test.mjs non lancés" c4-deux \
  eval 'non_recu c4-deux gamma.test.mjs && non_recu c4-deux alpha.test.mjs'

echo "== K1 : secret dans la plage de main"
echo "$SECRET_LIGNE" >> src/gamma.mjs; git add src/gamma.mjs
sans_crochets commit -qm "secret sur main, poste sans crochets"
operation k1-secret git push origin main
refuse "K1 : poussée de main refusée" k1-secret
verifie "K1 : le refus nomme un secret" dit k1-secret "secret probable"
verifie "K1 : main inchangée sur le distant" test "$(distant main)" = "$(git rev-parse main~1)"
git reset -q --hard HEAD~1
fi

if critere_actif C15; then
git checkout -q main
echo "== C15 : pre-push lancé à la main, sans entrée de Git"
operation c15 bash .githooks/pre-push origin "$tmp/distant.git"
refuse "C15 : vérification complète : refus" c15
verifie "C15 : refus dû au seul défaut ancien (src/vieux.mjs, seul ÉCHEC)" cause_vieux c15
journal "C15 : tous les tests lancés" c15 tous_recus c15
journal "C15 : un appel de node par fichier de test (trois appels)" c15 \
  eval '[ "$(appels c15)" = 3 ] && un_par_appel c15'
fi

git checkout -q main

if critere_actif C5 C6 C8 K2 K3; then
echo "== Défaut ancien retiré de main (les fusions jouent ./verifier --fusion)"
git rm -q src/vieux.mjs
committer "retrait du défaut ancien"
git branch travail/cible main
fi

if critere_actif C5; then
echo "== C5 : fusion en conflit conclue sur main, CI rouge"
conflit travail/c5a main 1
operation c5-rouge env FAUX_GH_ETAT="failure 123" git commit --no-edit
refuse "C5 : CI rouge, commit refusé" c5-rouge
verifie "C5 : la fusion reste à conclure (MERGE_HEAD présent)" en_fusion
verifie "C5 : le refus cite le run (gh run view 123)" dit c5-rouge "gh run view 123"
git merge --abort 2>/dev/null

echo "== C5 : CI verte"
conflit travail/c5b main 2
operation c5-verte env FAUX_GH_ETAT="success 124" git commit --no-edit
accepte "C5 : CI verte, commit accepté" c5-verte
verifie "C5 : commit de fusion créé" est_fusion
verifie "C5 : CI lue et annoncée (success 124)" dit c5-verte "success 124"

echo "== C5 : depuis reparation/c5, CI rouge"
conflit reparation/c5 main 3
operation c5-reparation env FAUX_GH_ETAT="failure 123" git commit --no-edit
accepte "C5 : réparation, commit accepté" c5-reparation
verifie "C5 : commit de fusion créé" est_fusion

echo "== C5 : sur une autre branche, CI rouge"
conflit travail/c5d travail/cible 4
operation c5-autre env FAUX_GH_ETAT="failure 123" git commit --no-edit
accepte "C5 : autre branche, commit accepté" c5-autre
verifie "C5 : commit de fusion créé" est_fusion

echo "== C5 : gh absent"
conflit travail/c5e main 5
operation c5-sans-gh env PATH="$PATH_SANS_GH" FAUX_GH_ETAT="failure 123" git commit --no-edit
accepte "C5 : gh absent, commit accepté" c5-sans-gh
verifie "C5 : gh absent, averti" dit c5-sans-gh "gh absent"
verifie "C5 : commit de fusion créé" est_fusion
fi

# Fusion de travail/c6 refusée : critère C6, et préalable du C5 qui suit.
if critere_actif C5 C6; then
critere_actif C6 && echo "== C6 : fusion sans conflit sur main, CI rouge"
git checkout -q main
branche_fichier travail/c6 c6.txt
avant=$(git rev-parse HEAD)
operation c6-rouge env FAUX_GH_ETAT="failure 123" git merge --no-ff --no-edit travail/c6
fi
if critere_actif C6; then
refuse "C6 : CI rouge, fusion refusée" c6-rouge
verifie "C6 : main inchangée" test "$(git rev-parse HEAD)" = "$avant"
verifie "C6 : le refus cite le run (gh run view 123)" dit c6-rouge "gh run view 123"
verifie "C6 : M-34 d'abord, CI du commit fusionné non demandée" eval '! grep -qF -- --commit "$tmp/c6-rouge.gh"'
fi
if critere_actif C5; then
echo "== C5 : la fusion refusée par pre-merge-commit, conclue par git commit, CI rouge"
if en_fusion; then
  operation c5-apres-refus env FAUX_GH_ETAT="failure 123" git commit --no-edit
  refuse "C5 : commit refusé" c5-apres-refus
else
  ko "préalable : pas de MERGE_HEAD après le refus de pre-merge-commit"
fi
fi
git merge --abort 2>/dev/null

if critere_actif C6; then
echo "== C6 : depuis reparation/c6, CI rouge"
branche_fichier reparation/c6 c6b.txt
operation c6-reparation env FAUX_GH_ETAT="failure 123" git merge --no-ff --no-edit reparation/c6
accepte "C6 : réparation, fusion acceptée" c6-reparation
verifie "C6 : reparation/c6 fusionnée dans main" test "$(git rev-parse -q --verify HEAD^2)" = "$(git rev-parse reparation/c6)"
fi

if critere_actif C8; then
echo "== C8 : réparation reconnue au mot « reparation », CI rouge"
branche_fichier claude/reparation-x c8x.txt
operation c8-x env FAUX_GH_ETAT="failure 123" git merge --no-ff --no-edit claude/reparation-x
accepte "C8 : claude/reparation-x, fusion sans conflit acceptée" c8-x
verifie "C8 : claude/reparation-x fusionnée" test "$(git rev-parse -q --verify HEAD^2)" = "$(git rev-parse claude/reparation-x)"
git merge --abort 2>/dev/null
conflit claude/reparation-y main 6
operation c8-y env FAUX_GH_ETAT="failure 123" git commit --no-edit
accepte "C8 : claude/reparation-y, fusion en conflit conclue : acceptée" c8-y
git merge --abort 2>/dev/null
git checkout -q main
branche_fichier claude/reparation-z c8z.txt
operation c8-sha env FAUX_GH_ETAT="failure 123" git merge --no-ff --no-edit "$(git rev-parse claude/reparation-z)"
accepte "C8 : commit de claude/reparation-z fusionné par son sha : accepté" c8-sha
git merge --abort 2>/dev/null
git checkout -q main
branche_fichier claude/autre-c8 c8a.txt
avant=$(git rev-parse HEAD)
operation c8-autre env FAUX_GH_ETAT="failure 123" git merge --no-ff --no-edit claude/autre-c8
refuse "C8 : claude/autre-c8, fusion sans conflit refusée" c8-autre
verifie "C8 : main inchangée" test "$(git rev-parse HEAD)" = "$avant"
git merge --abort 2>/dev/null
conflit claude/autre-c8b main 7
operation c8-autre-conflit env FAUX_GH_ETAT="failure 123" git commit --no-edit
refuse "C8 : claude/autre-c8b, fusion en conflit conclue : refusée" c8-autre-conflit
git merge --abort 2>/dev/null
fi
git checkout -q main

if critere_actif K2; then
echo "== K2 : fusion sans conflit sur main, CI du commit fusionné (registre/0033, point 5.2)"
# CI de main verte (M-34 passe) ; $1 : nom, puis les variables du faux gh. Fusion de travail/$1,
# tirée de main avec un fichier à elle : son commit dans $fusionne, main d'avant dans $avant.
k2_sans_conflit() {
  local nom=$1; shift
  branche_fichier "travail/$nom" "$nom.txt"
  avant=$(git rev-parse HEAD); fusionne=$(git rev-parse "travail/$nom")
  operation "$nom" env FAUX_GH_ETAT="success 124" "$@" git merge --no-ff --no-edit "travail/$nom"
}
k2_sans_conflit k2-verte FAUX_GH_COMMIT="completed success 130"
accepte "K2 : CI du commit fusionné verte, fusion acceptée" k2-verte
verifie "K2 : travail/k2-verte fusionnée" test "$(git rev-parse -q --verify HEAD^2)" = "$fusionne"
journal "K2 : CI verte, aucun test lancé" k2-verte test ! -s "$tmp/k2-verte.node"
verifie "K2 : gh interrogé sur la CI (verifier.yml) du commit fusionné" ci_du_commit k2-verte "$fusionne"
verifie "K2 : M-34 d'abord (première demande à gh : --branch main)" \
  eval 'head -n 1 "$tmp/k2-verte.gh" | grep -qF -- "--branch main"'
verifie "K2 : CI du commit annoncée (success 130)" dit k2-verte "success 130"
k2_sans_conflit k2-rouge FAUX_GH_COMMIT="completed failure 131"
refuse "K2 : CI du commit fusionné rouge, fusion refusée" k2-rouge
verifie "K2 : rouge, main inchangée" test "$(git rev-parse HEAD)" = "$avant"
verifie "K2 : le refus cite le run (gh run view 131)" dit k2-rouge "gh run view 131"
verifie "K2 : refus distinct de M-34 (CI de main non dite rouge)" tait k2-rouge "CI de main est rouge"
git merge --abort 2>/dev/null
k2_sans_conflit k2-en-cours FAUX_GH_COMMIT="in_progress  132"
refuse "K2 : CI du commit en cours, fusion refusée" k2-en-cours
verifie "K2 : en cours, main inchangée" test "$(git rev-parse HEAD)" = "$avant"
verifie "K2 : en cours, le refus dit « attendre »" dit k2-en-cours "attendre"
git merge --abort 2>/dev/null
k2_sans_conflit k2-absente FAUX_GH_COMMIT=
refuse "K2 : aucune CI du commit, fusion refusée" k2-absente
verifie "K2 : aucune CI, le refus dit « attendre »" dit k2-absente "attendre"
git merge --abort 2>/dev/null
k2_sans_conflit k2-sans-gh PATH="$PATH_SANS_GH"
accepte "K2 : gh absent, fusion acceptée (./verifier --fusion local)" k2-sans-gh
verifie "K2 : gh absent, travail/k2-sans-gh fusionnée" test "$(git rev-parse -q --verify HEAD^2)" = "$fusionne"
journal "K2 : gh absent, tous les tests lancés" k2-sans-gh tous_recus k2-sans-gh
verifie "K2 : gh absent, sous le verrou (place 1/1 obtenue)" dit k2-sans-gh "place 1/1 obtenue"
echo "== K2 : secret dans la plage fusionnée, CI verte"
git checkout -q -b travail/k2-secret main
echo "$SECRET_LIGNE" >> src/gamma.mjs; git add src/gamma.mjs
sans_crochets commit -qm "secret, poste sans crochets"
git checkout -q main
avant=$(git rev-parse HEAD)
operation k2-secret env FAUX_GH_ETAT="success 124" FAUX_GH_COMMIT="completed success 133" \
  git merge --no-ff --no-edit travail/k2-secret
refuse "K2 : secret dans la plage fusionnée, CI verte : fusion refusée" k2-secret
verifie "K2 : secret, main inchangée" test "$(git rev-parse HEAD)" = "$avant"
verifie "K2 : le refus nomme un secret" dit k2-secret "secret probable"
git merge --abort 2>/dev/null
git checkout -q main

echo "== K2 : fusion en conflit conclue sur main (pre-commit) : mêmes effets"
k2_conflit k2c-verte 8 FAUX_GH_COMMIT="completed success 140"
accepte "K2 conflit : CI verte, commit accepté" k2c-verte
verifie "K2 conflit : commit de fusion créé" est_fusion
journal "K2 conflit : CI verte, résolution différente des deux côtés : tous les tests lancés" \
  k2c-verte tous_recus k2c-verte
verifie "K2 conflit : gh interrogé sur la CI du commit fusionné" ci_du_commit k2c-verte "$fusionne"
k2_conflit k2c-rouge 9 FAUX_GH_COMMIT="completed failure 141"
refuse "K2 conflit : CI rouge, commit refusé" k2c-rouge
verifie "K2 conflit : rouge, la fusion reste à conclure" en_fusion
verifie "K2 conflit : le refus cite le run (gh run view 141)" dit k2c-rouge "gh run view 141"
git merge --abort 2>/dev/null
k2_conflit k2c-en-cours 10 FAUX_GH_COMMIT="in_progress  142"
refuse "K2 conflit : CI en cours, commit refusé" k2c-en-cours
verifie "K2 conflit : en cours, le refus dit « attendre »" dit k2c-en-cours "attendre"
git merge --abort 2>/dev/null
k2_conflit k2c-sans-gh 11 PATH="$PATH_SANS_GH"
accepte "K2 conflit : gh absent, commit accepté" k2c-sans-gh
verifie "K2 conflit : gh absent, commit de fusion créé" est_fusion
journal "K2 conflit : gh absent, tous les tests lancés" k2c-sans-gh tous_recus k2c-sans-gh
verifie "K2 conflit : gh absent, sous le verrou (place 1/1 obtenue)" dit k2c-sans-gh "place 1/1 obtenue"
fi

if critere_actif K3; then
echo "== K3 : CI verte et arbre de la fusion (registre/0071)"
# Fusion de travail/$1 (tirée de main par branche_fichier) dans main, CI de main et du commit
# fusionné vertes ; puis des variables pour env. main d'avant dans $avant.
k3_fusion() {
  local nom=$1; shift
  avant=$(git rev-parse HEAD)
  operation "$nom" env FAUX_GH_ETAT="success 124" FAUX_GH_COMMIT="completed success 150" ${1+"$@"} \
    git merge --no-ff --no-edit "travail/$nom"
}
# Branche travail/$1, puis main avance d'un autre fichier.
k3_avancee() {
  branche_fichier "travail/$1" "$1.txt"
  echo "$1" > "avance-$1.txt"; git add "avance-$1.txt"; committer "main avance ($1)"
}
sans_test() { test ! -s "$tmp/$1.node"; }; main_inchangee() { test "$(git rev-parse HEAD)" = "$avant"; }

branche_fichier travail/k3a k3a.txt
k3_fusion k3a
accepte "K3 a : CI verte, main non avancée : fusion acceptée" k3a
verifie "K3 a : commit de fusion créé" est_fusion
journal "K3 a : aucun test lancé" k3a sans_test k3a
verifie "K3 a : « arbre différent » non dit" tait k3a "arbre différent"
git merge --abort 2>/dev/null

k3_avancee k3b
k3_fusion k3b
accepte "K3 b : CI verte, main avancée d'un autre fichier : fusion acceptée" k3b
verifie "K3 b : commit de fusion créé" est_fusion
journal "K3 b : tous les tests lancés" k3b tous_recus k3b
verifie "K3 b : sous le verrou (place 1/1 obtenue)" dit k3b "place 1/1 obtenue"
verifie "K3 b : « arbre différent » dit" dit k3b "arbre différent"
git merge --abort 2>/dev/null

k3_avancee k3c
k3_fusion k3c FAUX_NODE_ECHEC=beta.test.mjs
refuse "K3 c : arbre différent, test rouge : fusion refusée" k3c
verifie "K3 c : main inchangée" main_inchangee
journal "K3 c : beta.test.mjs lancé" k3c recu k3c beta.test.mjs
git merge --abort 2>/dev/null

echo "== K3 : fusion en conflit conclue sur main (pre-commit)"
k2_conflit k3d 12 FAUX_GH_COMMIT="completed success 151"
accepte "K3 d : conflit, CI verte, tests verts : commit accepté" k3d
verifie "K3 d : commit de fusion créé" est_fusion
journal "K3 d : tous les tests lancés" k3d tous_recus k3d
verifie "K3 d : « arbre différent » dit" dit k3d "arbre différent"
git merge --abort 2>/dev/null
k2_conflit k3d-rouge 13 FAUX_GH_COMMIT="completed success 152" FAUX_NODE_ECHEC=beta.test.mjs
refuse "K3 d : conflit, CI verte, test rouge : commit refusé" k3d-rouge
verifie "K3 d : la fusion reste à conclure" en_fusion
journal "K3 d : beta.test.mjs lancé" k3d-rouge recu k3d-rouge beta.test.mjs
git merge --abort 2>/dev/null

echo "== K3 : CI rouge, puis arbre identique"
k3_avancee k3e
k3_fusion k3e FAUX_GH_COMMIT="completed failure 153"
refuse "K3 e : CI du commit rouge, main avancée : fusion refusée" k3e
verifie "K3 e : main inchangée" main_inchangee
verifie "K3 e : refus de la CI (gh run view 153)" dit k3e "gh run view 153"
verifie "K3 e : le refus dit de garder les fichiers étrangers" dit k3e "git restore --staged"
journal "K3 e : aucun test lancé" k3e sans_test k3e
git merge --abort 2>/dev/null
branche_fichier travail/k3f k3f.txt
git commit -q --allow-empty -m "main avance d'un commit vide" > "$tmp/commit.txt" 2>&1 || { ko "préalable : commit vide refusé"; montrer commit; }
k3_fusion k3f
accepte "K3 f : main avancée d'un commit vide, arbre identique : fusion acceptée" k3f
verifie "K3 f : commit de fusion créé" est_fusion
journal "K3 f : aucun test lancé" k3f sans_test k3f
git merge --abort 2>/dev/null

echo "== K3 : fichier suivi du disque différent de l'index"
# conflit.txt, suivi et étranger à la fusion, modifié sans être indexé. $1 : nom, $2 : lettre du
# cas, puis des variables pour env. Le fichier est remis en état ensuite.
k3_disque() {
  local nom=$1 cas=$2; shift 2
  k3_avancee "$nom"
  verifie "préalable : disque conforme à l'index ($nom)" git diff --quiet
  if [ "$nom" = k3s ]; then rm conflit.txt; else echo "modifié sur le disque" >> conflit.txt; fi
  k3_fusion "$nom" ${1+"$@"}
  refuse "K3 $cas : fusion refusée" "$nom"
  verifie "K3 $cas : main inchangée" main_inchangee
  verifie "K3 $cas : « diffère de l'index » dit" dit "$nom" "diffère de l'index"
  verifie "K3 $cas : conflit.txt nommé" dit "$nom" conflit.txt
  verifie "K3 $cas : le refus dit de garder les fichiers étrangers" dit "$nom" "git restore --staged"
  journal "K3 $cas : aucun test lancé" "$nom" sans_test "$nom"
  git merge --abort 2>/dev/null; git checkout -q -- conflit.txt
}
k3_disque k3g g
k3_disque k3s "g (fichier supprimé)"
k3_disque k3h "h (gh absent)" PATH="$PATH_SANS_GH"
echo "== K3 : octopus, index illisible, commit introuvable, non suivi, arbre identique"
k3_octo() { operation "$1" git merge --no-ff --no-edit "travail/$2" "travail/$3"; accepte "K3 : octopus $1 accepté" "$1"; }
branche_fichier travail/k3i k3i.txt; branche_fichier travail/k3j k3j.txt; k3_octo k3ij k3i k3j
journal "K3 i : octopus, aucun commit n'a l'arbre : tous les tests lancés" k3ij tous_recus k3ij
branche_fichier travail/k3k k3k.txt; git checkout -q -b travail/k3l main; echo travail/k3k > k3k.txt
git add k3k.txt; modifier k3l.txt l; git checkout -q main; k3_octo k3kl k3k k3l   # k3l contient k3k.txt
journal "K3 j : octopus, le second commit a l'arbre : aucun test" k3kl sans_test k3kl
echo illisible > "$tmp/index-casse"; for f in arbre_deja_juge disque_a_jour; do
  operation "$f" env GIT_INDEX_FILE="$tmp/index-casse" "$bash_chemin" -c ". .githooks/ci_principale.sh && $f HEAD"
  refuse "K3 k : index illisible, $f refuse" "$f"; done
operation k3p "$bash_chemin" .githooks/pre-merge-commit
journal "K3 l : commit fusionné introuvable : tous les tests lancés" k3p tous_recus k3p
k3_avancee k3n; echo x > neuf.txt; k3_fusion k3n; rm neuf.txt
accepte "K3 m : fichier non suivi, arbre différent : fusion acceptée" k3n
verifie "K3 m : neuf.txt averti" dit k3n neuf.txt
branche_fichier travail/k3q k3q.txt; echo x >> conflit.txt; k3_fusion k3q; git checkout -q -- conflit.txt
accepte "K3 n : arbre identique, fichier suivi modifié : fusion acceptée" k3q

echo "== K3 : contenu changé pendant la vérification (premier tour de revue)"
# $1 : nom, $2 : geste joué par le faux node pendant ./verifier --fusion, $3 : texte attendu du refus.
k3_pendant() {
  k3_avancee "$1"
  k3_fusion "$1" FAUX_NODE_GESTE="cd '$projet' && $2"
  refuse "K3 $1 : changement pendant la vérification, fusion refusée" "$1"
  verifie "K3 $1 : main inchangée" main_inchangee
  journal "K3 $1 : tous les tests lancés, verts" "$1" tous_recus "$1"
  verifie "K3 $1 : le refus dit pourquoi" dit "$1" "$3"
  verifie "K3 $1 : le refus dit de garder les fichiers étrangers" dit "$1" "git restore --staged"
  git merge --abort 2>/dev/null; git reset -q --hard
}
k3_pendant k3-index "echo x > intrus.txt && git add intrus.txt" "l'index a changé"
k3_pendant k3-pendant "echo x >> conflit.txt" "diffère de l'index"
k3_pendant k3-deux "echo x > intrus.txt && git add intrus.txt && echo x >> conflit.txt" "diffère de l'index"
fi

echo "== Résultat : $echecs échec(s)"
[ "$echecs" -eq 0 ]
