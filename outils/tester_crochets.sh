#!/usr/bin/env bash
# Teste les crochets de modele/.githooks/ (critères C1 à C6, C8, C9 et C15 de registre/0018, avec
# les points 2 et 7 de sa spec) dans un projet jetable tiré de modele/, crochets actifs, avec un
# dépôt distant nu local (origin). Les critères de plage du second et du troisième tour (C10 à
# C14, C16 à C24) sont dans outils/tester_crochets_plage.sh ; l'outillage commun (faux node, faux
# gh, projet jetable, aides) dans outils/crochets_commun.sh.
#   outils/tester_crochets.sh [bash à tester]   (défaut : bash ; sous macOS, /bin/bash est le 3.2)
# Commits et envois passent par git, qui appelle les crochets. S'en passent seulement
# l'historique de départ (un défaut ancien, src/vieux.mjs, au-delà de la limite dure) et ce qui
# vient « d'un poste sans crochets » (sans_crochets).
# Code 0 si tout passe, 1 sinon. Compatible avec le bash 3.2 de macOS.
set -u
bash_teste=${1:-bash}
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

echo "== C2 : première poussée, base sur origin/main"
# main local a un commit non envoyé (alpha) : il fait partie de la plage, car la base est la
# base commune avec origin/main, pas avec main.
git checkout -q main
modifier src/alpha.mjs "// main, pas encore envoyé"
git checkout -q -b travail/c2
modifier src/beta.mjs "// c2"
operation c2 git push -u origin travail/c2
accepte "C2 : première poussée acceptée, le défaut ancien est hors de la plage" c2
verifie "C2 : travail/c2 sur le distant" sur_distant travail/c2
journal "C2 : beta.test.mjs lancé (commit de la branche)" c2 recu c2 beta.test.mjs
journal "C2 : alpha.test.mjs lancé (commit de main absent d'origin/main)" c2 recu c2 alpha.test.mjs
journal "C2 : gamma.test.mjs non lancé (hors plage)" c2 non_recu c2 gamma.test.mjs

echo "== C3 : secret ajouté dans la plage"
git checkout -q -b travail/c3 origin/main
echo "$SECRET_LIGNE" >> src/gamma.mjs; git add src/gamma.mjs
sans_crochets commit -qm "secret venu d'un poste sans crochets"
operation c3 git push -u origin travail/c3
refuse "C3 : poussée refusée" c3
verifie "C3 : travail/c3 absente du distant" absent_distant travail/c3
verifie "C3 : le refus nomme un secret" dit c3 "secret probable"
verifie "C3 : le refus ne vient pas du défaut ancien (src/vieux.mjs non cité)" tait c3 vieux.mjs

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

echo "== C4 : poussée de main, vérification complète"
git checkout -q main
operation c4 git push origin main
refuse "C4 : poussée de main refusée" c4
verifie "C4 : refus dû au seul défaut ancien (src/vieux.mjs, seul ÉCHEC)" cause_vieux c4
journal "C4 : tous les tests lancés, en un appel" c4 eval '[ "$(appels c4)" = 1 ] && tous_recus c4'
git checkout -q -b travail/c4 origin/main; modifier src/gamma.mjs "// c4"
git checkout -q main
operation c4-deux git push origin main travail/c4
refuse "C4 : main et une branche dans un envoi : refusé" c4-deux
verifie "C4 : refus dû au seul défaut ancien (src/vieux.mjs, seul ÉCHEC)" cause_vieux c4-deux
journal "C4 : une seule vérification, complète" c4-deux eval '[ "$(appels c4-deux)" = 1 ] && tous_recus c4-deux'
verifie "C4 : travail/c4 absente du distant" absent_distant travail/c4

echo "== C15 : pre-push lancé à la main, sans entrée de Git"
operation c15 bash .githooks/pre-push origin "$tmp/distant.git"
refuse "C15 : vérification complète : refus" c15
verifie "C15 : refus dû au seul défaut ancien (src/vieux.mjs, seul ÉCHEC)" cause_vieux c15
journal "C15 : tous les tests lancés" c15 tous_recus c15

git checkout -q main

echo "== Défaut ancien retiré de main (les fusions jouent ./verifier --fusion)"
git rm -q src/vieux.mjs
committer "retrait du défaut ancien"
git branch travail/cible main

# Fusion de $1 dans $2 arrêtée en conflit sur conflit.txt, puis résolue et indexée : le commit
# qui la conclut reste à faire.
conflit() {
  local source=$1 cible=$2 n=$3
  git checkout -q "$cible" && git checkout -q -b "$source" &&
    echo "source $n" > conflit.txt && git commit -qam "source $n" > /dev/null 2>&1 &&
    git checkout -q "$cible" &&
    echo "cible $n" > conflit.txt && git commit -qam "cible $n" > /dev/null 2>&1
  git merge "$source" > /dev/null 2>&1
  if en_fusion; then echo "résolu $n" > conflit.txt; git add conflit.txt
  else ko "préalable : la fusion de $source dans $cible ne s'arrête pas en conflit"; fi
}
# Branche $1 tirée de main avec un fichier à elle, committé ; retour sur main.
branche_fichier() {
  git checkout -q -b "$1" main; echo "$1" > "$2"; git add "$2"; committer "$1"; git checkout -q main
}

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

echo "== C6 : fusion sans conflit sur main, CI rouge"
git checkout -q main
branche_fichier travail/c6 c6.txt
avant=$(git rev-parse HEAD)
operation c6-rouge env FAUX_GH_ETAT="failure 123" git merge --no-ff --no-edit travail/c6
refuse "C6 : CI rouge, fusion refusée" c6-rouge
verifie "C6 : main inchangée" test "$(git rev-parse HEAD)" = "$avant"
verifie "C6 : le refus cite le run (gh run view 123)" dit c6-rouge "gh run view 123"
echo "== C5 : la fusion refusée par pre-merge-commit, conclue par git commit, CI rouge"
if en_fusion; then
  operation c5-apres-refus env FAUX_GH_ETAT="failure 123" git commit --no-edit
  refuse "C5 : commit refusé" c5-apres-refus
else
  ko "préalable : pas de MERGE_HEAD après le refus de pre-merge-commit"
fi
git merge --abort 2>/dev/null

echo "== C6 : depuis reparation/c6, CI rouge"
branche_fichier reparation/c6 c6b.txt
operation c6-reparation env FAUX_GH_ETAT="failure 123" git merge --no-ff --no-edit reparation/c6
accepte "C6 : réparation, fusion acceptée" c6-reparation
verifie "C6 : reparation/c6 fusionnée dans main" test "$(git rev-parse -q --verify HEAD^2)" = "$(git rev-parse reparation/c6)"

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

echo "== Résultat : $echecs échec(s)"
[ "$echecs" -eq 0 ]
