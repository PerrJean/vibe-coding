#!/usr/bin/env bash
# Teste les crochets de modele/.githooks/ sur les critères de plage du second et du troisième
# tour de registre/0018 : C10 à C14 et C16 à C24, dans un projet jetable tiré de modele/,
# crochets actifs, avec un dépôt distant nu local (origin). Les autres critères sont dans
# outils/tester_crochets.sh ; l'outillage commun (faux node, faux gh, projet jetable, aides) dans
# outils/crochets_commun.sh.
#   outils/tester_crochets_plage.sh [bash à tester]   (défaut : bash ; sous macOS, /bin/bash est le 3.2)
# Commits et envois passent par git, qui appelle les crochets. S'en passent seulement
# l'historique de départ et ce qui vient « d'un poste sans crochets » (sans_crochets) : secrets,
# terme, contrat trop long, fichier interdit ou trop lourd. La branche principale reste propre :
# un refus n'y vient jamais d'un défaut ancien.
# Code 0 si tout passe, 1 sinon. Compatible avec le bash 3.2 de macOS.
set -u
bash_teste=${1:-bash}
. "$(dirname "$0")/crochets_commun.sh"

mise_en_place
brancher_distant main
verifie "préalable : main sur le distant" sur_distant main

echo "== C10 : lien symbolique devenu fichier, avec un secret"
git checkout -q -b travail/c10 origin/main
git update-index --cacheinfo "100644,$(echo "$SECRET_LIGNE" | git hash-object -w --stdin),lien"
sans_crochets commit -qm "lien devenu fichier, poste sans crochets"
git checkout -q -- lien 2>/dev/null
verifie "préalable : lien changé de type (T) dans la plage" \
  test "$(git diff --name-only --diff-filter=T origin/main HEAD)" = lien
operation c10 git push origin travail/c10
refuse "C10 : poussée refusée" c10
verifie "C10 : travail/c10 absente du distant" absent_distant travail/c10
verifie "C10 : le refus nomme un secret" dit c10 "secret probable"

echo "== C11 : secret ajouté puis retiré dans la plage"
git checkout -q -b travail/c11 origin/main
echo "$SECRET_LIGNE" >> src/alpha.mjs; git add src/alpha.mjs
sans_crochets commit -qm "secret ajouté, poste sans crochets"
git show HEAD~1:src/alpha.mjs > src/alpha.mjs; git add src/alpha.mjs
committer "secret retiré"
operation c11 git push origin travail/c11
refuse "C11 : poussée refusée" c11
verifie "C11 : travail/c11 absente du distant" absent_distant travail/c11
verifie "C11 : le refus nomme un secret" dit c11 "secret probable"

echo "== C12 : terme interdit dans TIP, puis sur le disque seulement"
git checkout -q -b travail/c12 origin/main
echo "// $TERME" >> src/gamma.mjs; git add src/gamma.mjs
sans_crochets commit -qm "terme, poste sans crochets"
git show HEAD~1:src/gamma.mjs > src/gamma.mjs   # disque propre, TIP fautif
operation c12 git push origin travail/c12
refuse "C12 : terme dans TIP, disque propre : poussée refusée" c12
verifie "C12 : le refus nomme un terme interdit" dit c12 "terme interdit"
git checkout -q -- src/gamma.mjs
git checkout -q -b travail/c12-disque origin/main
modifier src/gamma.mjs "// c12 propre"
echo "// $TERME" >> src/gamma.mjs               # disque fautif, TIP propre
operation c12-disque git push origin travail/c12-disque
accepte "C12 : terme sur le disque seulement : poussée acceptée" c12-disque
git checkout -q -- src/gamma.mjs

echo "== C13 : CONTRAT.md trop long dans BASE, plage qui ne le touche pas"
git checkout -q -b travail/c13 origin/main
i=0; while [ $i -lt 120 ]; do echo "- clause $i"; i=$((i + 1)); done >> CONTRAT.md
git add CONTRAT.md
sans_crochets commit -qm "contrat trop long, poste sans crochets"
sans_crochets push -q origin travail/c13
verifie "préalable : travail/c13 sur le distant" sur_distant travail/c13
echo "// c13" >> src/alpha.mjs; git add src/alpha.mjs
sans_crochets commit -qm "c13"   # pre-commit lit CONTRAT.md dans l'index : il refuserait
operation c13 git push origin travail/c13
accepte "C13 : poussée acceptée" c13

echo "== C14 : poussée d'une branche non sortie, test rouge dans la plage"
git checkout -q -b travail/c14 origin/main; modifier src/beta.mjs "// c14"
git checkout -q main
operation c14 env FAUX_NODE_ECHEC=beta.test.mjs git push origin travail/c14
accepte "C14 : poussée acceptée" c14
verifie "C14 : avertissement « tests non joués »" dit c14 "tests non joués"
journal "C14 : beta.test.mjs non lancé sur le poste" c14 non_recu c14 beta.test.mjs

echo "== C16 : envoi déjà à jour (Git passe un tube vide)"
operation c16 git push origin travail/c14
accepte "C16 : envoi déjà à jour accepté" c16
journal "C16 : aucun test lancé" c16 eval '[ ! -s "$tmp/c16.node" ]'
verifie "C16 : aucune vérification jouée" tait c16 "ÉCHEC"

echo "== C17 : fusion de la plage dont la résolution ajoute une ligne, retirée au commit suivant"
porte() { git show "$1:src/gamma.mjs" | grep -qF -- "$2"; }  # commit, ligne
dans_fusion_seule() { est_fusion && porte HEAD "$1" && ! porte HEAD^1 "$1" && ! porte HEAD^2 "$1"; }
# Branche $1 : fusion conclue sans crochets, $2 ajoutée à src/gamma.mjs, puis retirée.
fusion_fautive() {
  git checkout -q -b "$1-cote" origin/main; modifier cote.txt "$1"
  git checkout -q -b "$1" origin/main; modifier src/alpha.mjs "// $1"
  sans_crochets merge --no-ff --no-commit "$1-cote"
  echo "$2" >> src/gamma.mjs; git add src/gamma.mjs
  sans_crochets commit -qm "fusion de $1-cote, résolution fautive, poste sans crochets"
  verifie "préalable : $1, la ligne est dans la fusion seule" dans_fusion_seule "$2"
  git show HEAD^1:src/gamma.mjs > src/gamma.mjs; git add src/gamma.mjs
  committer "ligne retirée"
}
fusion_fautive travail/c17-secret "$SECRET_LIGNE"
operation c17-secret git push origin travail/c17-secret
refuse "C17 : secret dans la fusion, retiré ensuite : poussée refusée" c17-secret
verifie "C17 : le refus nomme un secret" dit c17-secret "secret probable"
fusion_fautive travail/c17-terme "// $TERME"
operation c17-terme git push origin travail/c17-terme
refuse "C17 : terme dans la fusion, retiré ensuite : poussée refusée" c17-terme
verifie "C17 : le refus nomme un terme interdit" dit c17-terme "terme interdit"

echo "== C18 : terme ajouté puis retiré dans la plage"
git checkout -q -b travail/c18 origin/main
echo "// $TERME" >> src/beta.mjs; git add src/beta.mjs
sans_crochets commit -qm "terme ajouté, poste sans crochets"
git show HEAD~1:src/beta.mjs > src/beta.mjs; git add src/beta.mjs
committer "terme retiré"
operation c18 git push origin travail/c18
refuse "C18 : poussée refusée" c18
verifie "C18 : le refus nomme un terme interdit" dit c18 "terme interdit"

echo "== C19 : lien devenu fichier, fautif pour une règle jugée sur la liste des fichiers"
git checkout -q -b travail/c19 origin/main
git update-index --add --cacheinfo "120000,$(printf alpha.mjs | git hash-object -w --stdin),src/lien.mjs"
sans_crochets commit -qm "lien src/lien.mjs, poste sans crochets"
sans_crochets push -q origin travail/c19
git update-index --cacheinfo "100644,$(gros | git hash-object -w --stdin),src/lien.mjs"
sans_crochets commit -qm "lien devenu fichier trop long, poste sans crochets"
git checkout -q -- src/lien.mjs 2>/dev/null
verifie "préalable : src/lien.mjs changé de type (T) entre le distant et HEAD" \
  test "$(git diff --name-only --diff-filter=T "$(distant travail/c19)" HEAD)" = src/lien.mjs
operation c19 git push origin travail/c19
refuse "C19 : lien devenu fichier de 900 lignes (./verifier) : poussée refusée" c19
verifie "C19 : refus dû à src/lien.mjs (900 lignes), seul ÉCHEC" seul_echec c19 "src/lien.mjs : 900 lignes"
git checkout -q -b travail/c19-terme origin/main
git update-index --cacheinfo "100644,$(echo "// $TERME" | git hash-object -w --stdin),lien"
sans_crochets commit -qm "lien devenu fichier avec un terme, poste sans crochets"
git checkout -q -- lien 2>/dev/null
operation c19-terme git push origin travail/c19-terme
refuse "C19 : lien devenu fichier avec un terme (termes_interdits.py) : poussée refusée" c19-terme
verifie "C19 : le refus nomme lien" dit c19-terme "terme interdit dans lien"

echo "== C20 : terme dans l'auteur, puis dans le validateur, d'un commit de la plage"
# Commit sans crochets dont l'identité $1 (variable $2) porte le terme, puis commit propre.
identite_fautive() {
  git checkout -q -b "travail/c20-$1" origin/main
  echo "// c20 $1" >> src/alpha.mjs; git add src/alpha.mjs
  env "$2=$TERME" git -c core.hooksPath="$tmp/aucun" commit -qm "$1 fautif" > /dev/null 2>&1
  modifier src/beta.mjs "// c20 $1, commit propre"
  verifie "préalable : $1 fautif sous TIP, seul" test "$(git log -1 --format=%an/%cn HEAD~1)" = "$3"
  operation "c20-$1" git push origin "travail/c20-$1"
  refuse "C20 : $1 fautif : poussée refusée" "c20-$1"
  verifie "C20 : le refus nomme « $1 du commit »" dit "c20-$1" "terme interdit dans $1 du commit"
}
identite_fautive auteur GIT_AUTHOR_NAME "$TERME/essai"
identite_fautive validateur GIT_COMMITTER_NAME "essai/$TERME"
git checkout -q main

echo "== C21 : branche orpheline portant un secret, poussée sans être sortie"
git checkout -q --orphan travail/c21
echo "$SECRET_LIGNE" >> src/gamma.mjs; git add src/gamma.mjs
sans_crochets commit -qm "orpheline avec un secret, poste sans crochets"
git checkout -q main
verifie "préalable : travail/c21 sans base commune avec main" eval '! git merge-base main travail/c21 >/dev/null'
operation c21 git push origin travail/c21
refuse "C21 : poussée refusée" c21
verifie "C21 : le refus nomme un secret" dit c21 "secret probable"
verifie "C21 : travail/c21 absente du distant" absent_distant travail/c21

echo "== C23 : fichier interdit, puis fichier trop lourd, ajouté puis retiré dans la plage"
# Branche $1 : $2 ajouté sans crochets (contenu copié de $3), puis retiré, crochets actifs.
ajoute_retire() {
  git checkout -q -b "$1" origin/main
  cp "$3" "$2"; git add -f "$2"
  sans_crochets commit -qm "$2 ajouté, poste sans crochets"
  git rm -q "$2"
  committer "$2 retiré"
  verifie "préalable : $1, $2 absent de TIP, présent dans la plage" \
    eval "! git cat-file -e HEAD:$2 2>/dev/null && git cat-file -e HEAD~1:$2"
}
echo "CLE=valeur-de-test" > "$tmp/env"
ajoute_retire travail/c23-env .env "$tmp/env"
operation c23-env git push origin travail/c23-env
refuse "C23 : .env ajouté puis retiré : poussée refusée" c23-env
verifie "C23 : le refus nomme .env" dit c23-env ".env"
# Au-delà de PLAFOND_OCTETS (500000) de ./verifier.
head -c 600000 /dev/zero | tr '\0' a > "$tmp/lourd"
ajoute_retire travail/c23-lourd lourd.txt "$tmp/lourd"
operation c23-lourd git push origin travail/c23-lourd
refuse "C23 : fichier de 600000 octets ajouté puis retiré : poussée refusée" c23-lourd
verifie "C23 : le refus nomme lourd.txt" dit c23-lourd "lourd.txt"

echo "== C24 : secret dans un fichier marqué binary par .gitattributes (*.png)"
git checkout -q -b travail/c24 origin/main
echo "$SECRET_LIGNE" > src/cle.png; git add src/cle.png
verifie "préalable : src/cle.png marqué binary" test "$(git check-attr diff -- src/cle.png | sed 's/.*: //')" = unset
sans_crochets commit -qm "png avec un secret, poste sans crochets"
operation c24 git push origin travail/c24
refuse "C24 : poussée refusée" c24
verifie "C24 : le refus nomme un secret" dit c24 "secret probable"
git checkout -q -b travail/c24-commit origin/main
echo "$SECRET_LIGNE" > src/cle.png; git add src/cle.png
operation c24-commit git commit -qm "png avec un secret"
refuse "C24 : commit refusé (--rapide)" c24-commit
verifie "C24 : le refus du commit nomme un secret" dit c24-commit "secret probable"
git reset -q --hard
git checkout -q main

# En dernier : tant que le comportement manque, l'envoi est accepté et avance origin/main.
echo "== C22 : git push origin main b, b portant un secret absent du disque et de main"
git checkout -q -b travail/c22 origin/main
echo "$SECRET_LIGNE" >> src/beta.mjs; git add src/beta.mjs
sans_crochets commit -qm "secret dans b, poste sans crochets"
git checkout -q main
modifier src/alpha.mjs "// c22, main a un commit à envoyer"
verifie "préalable : le secret est absent de main et du disque" \
  eval '! git grep -qF -- "$SECRET_LIGNE" main && ! grep -rqF -- "$SECRET_LIGNE" src'
operation c22 git push origin main travail/c22
refuse "C22 : envoi refusé" c22
verifie "C22 : le refus nomme un secret (celui de travail/c22)" dit c22 "secret probable"
verifie "C22 : travail/c22 absente du distant" absent_distant travail/c22

echo "== Résultat : $echecs échec(s)"
[ "$echecs" -eq 0 ]
