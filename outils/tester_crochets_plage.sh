#!/usr/bin/env bash
# Teste les crochets de modele/.githooks/ sur les critères de plage du second au quatrième
# tour de registre/0018 : C10 à C14 et C16 à C28, dans un projet jetable tiré de modele/,
# crochets actifs, avec un dépôt distant nu local (origin). Les autres critères sont dans
# outils/tester_crochets.sh ; l'outillage commun (faux node, faux gh, projet jetable, aides) dans
# outils/crochets_commun.sh.
#   outils/tester_crochets_plage.sh [bash à tester] [--critere ID]...
#   (bash par défaut ; sous macOS, /bin/bash est le 3.2 ; --critere C12 : mise en place et C12 seuls)
# Commits et envois passent par git, qui appelle les crochets. S'en passent seulement
# l'historique de départ et ce qui vient « d'un poste sans crochets » (sans_crochets) : secrets,
# terme, contrat trop long, fichier interdit ou trop lourd. La branche principale reste propre :
# un refus n'y vient jamais d'un défaut ancien.
# Code 0 si tout passe, 1 sinon. Compatible avec le bash 3.2 de macOS.
set -u
CRITERES="C10 C11 C12 C13 C14 C16 C17 C18 C19 C20 C21 C23 C24 C25 C28 C26 C27 C22"
. "$(dirname "$0")/crochets_commun.sh"

mise_en_place
brancher_distant main
verifie "préalable : main sur le distant" sur_distant main

if critere_actif C10; then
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
fi

if critere_actif C11; then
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
fi

if critere_actif C12; then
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
fi

if critere_actif C13; then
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
fi

# Envoi de travail/c14 : critère C14, et préalable de C16.
if critere_actif C14 C16; then
critere_actif C14 && echo "== C14 : poussée d'une branche non sortie, test rouge dans la plage"
git checkout -q -b travail/c14 origin/main; modifier src/beta.mjs "// c14"
git checkout -q main
operation c14 env FAUX_NODE_ECHEC=beta.test.mjs git push origin travail/c14
fi
if critere_actif C14; then
accepte "C14 : poussée acceptée" c14
verifie "C14 : avertissement « tests non joués »" dit c14 "tests non joués"
journal "C14 : beta.test.mjs non lancé sur le poste" c14 non_recu c14 beta.test.mjs
fi

if critere_actif C16; then
echo "== C16 : envoi déjà à jour (Git passe un tube vide)"
operation c16 git push origin travail/c14
accepte "C16 : envoi déjà à jour accepté" c16
journal "C16 : aucun test lancé" c16 eval '[ ! -s "$tmp/c16.node" ]'
verifie "C16 : aucune vérification jouée" tait c16 "ÉCHEC"
fi

if critere_actif C17; then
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
fi

if critere_actif C18; then
echo "== C18 : terme ajouté puis retiré dans la plage"
git checkout -q -b travail/c18 origin/main
echo "// $TERME" >> src/beta.mjs; git add src/beta.mjs
sans_crochets commit -qm "terme ajouté, poste sans crochets"
git show HEAD~1:src/beta.mjs > src/beta.mjs; git add src/beta.mjs
committer "terme retiré"
operation c18 git push origin travail/c18
refuse "C18 : poussée refusée" c18
verifie "C18 : le refus nomme un terme interdit" dit c18 "terme interdit"
fi

if critere_actif C19; then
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
fi

if critere_actif C20; then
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
fi

if critere_actif C21; then
echo "== C21 : branche orpheline portant un secret, poussée sans être sortie"
git checkout -q main
git checkout -q --orphan travail/c21
echo "$SECRET_LIGNE" >> src/gamma.mjs; git add src/gamma.mjs
sans_crochets commit -qm "orpheline avec un secret, poste sans crochets"
git checkout -q main
verifie "préalable : travail/c21 sans base commune avec main" eval '! git merge-base main travail/c21 >/dev/null'
operation c21 git push origin travail/c21
refuse "C21 : poussée refusée" c21
verifie "C21 : le refus nomme un secret" dit c21 "secret probable"
verifie "C21 : travail/c21 absente du distant" absent_distant travail/c21
fi

# Contenus de C23 et de C26 : un .env, un fichier au-delà de PLAFOND_OCTETS (500000) de ./verifier.
echo "CLE=valeur-de-test" > "$tmp/env"
head -c 600000 /dev/zero | tr '\0' a > "$tmp/lourd"
if critere_actif C23; then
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
ajoute_retire travail/c23-env .env "$tmp/env"
operation c23-env git push origin travail/c23-env
refuse "C23 : .env ajouté puis retiré : poussée refusée" c23-env
verifie "C23 : le refus nomme .env" dit c23-env ".env"
ajoute_retire travail/c23-lourd lourd.txt "$tmp/lourd"
operation c23-lourd git push origin travail/c23-lourd
refuse "C23 : fichier de 600000 octets ajouté puis retiré : poussée refusée" c23-lourd
verifie "C23 : le refus nomme lourd.txt" dit c23-lourd "lourd.txt"
fi

if critere_actif C24; then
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
fi

# La ligne $1 correspond à SECRETS de ./verifier (C25, C28).
selon_secrets() { ( eval "$(grep '^SECRETS=' verifier)"; printf '%s\n' "$1" | grep -qE "$SECRETS" ); }
if critere_actif C25; then
echo "== C25 : ligne ajoutée dont le contenu commence par « + », avec un secret"
# Valeurs fictives, construites ici : le littéral n'entre pas dans le dépôt.
MDP_PLUS=$(printf '+ %s%s = "%s"' pass word abcdefgh12345678)
GHP_PLUS=$(printf '+%s%s_%s' g hp ABCDEFGHIJabcdefghij0123456789KLMNOP)
ajout_double_plus() { git diff --cached -U0 --no-color | grep -qxF -- "+$1"; }
# $2 tenant la ligne $3 : envoi de travail/$1 (commit sans crochets), puis commit crochets actifs.
secret_plus() {
  git checkout -q -b "travail/$1" origin/main
  printf '%s\n' "$3" > "$2"; git add "$2"
  verifie "préalable : $2, la ligne correspond à SECRETS de ./verifier" selon_secrets "$3"
  verifie "préalable : $2, ligne ajoutée « ++… » dans le diff" ajout_double_plus "$3"
  sans_crochets commit -qm "$2 avec une ligne « + », poste sans crochets"
  operation "$1" git push origin "travail/$1"
  refuse "C25 : $2 : poussée refusée" "$1"
  verifie "C25 : $2 : le refus nomme un secret" dit "$1" "secret probable"
  git checkout -q -b "travail/$1-commit" origin/main
  printf '%s\n' "$3" > "$2"; git add "$2"
  operation "$1-commit" git commit -qm "$2 avec une ligne « + »"
  refuse "C25 : $2 : commit refusé (--rapide)" "$1-commit"
  verifie "C25 : $2 : le refus du commit nomme un secret" dit "$1-commit" "secret probable"
  git reset -q --hard
}
secret_plus c25-notes notes.md "$MDP_PLUS"
secret_plus c25-patch correctif.patch "$GHP_PLUS"
git checkout -q main
fi

if critere_actif C28; then
echo "== C28 : un nom de fichier qui ressemble à un secret, sans secret dans le contenu"
NOM_C28=docs/task-runner-configuration.md
verifie "préalable : $NOM_C28, le chemin correspond à SECRETS de ./verifier" selon_secrets "$NOM_C28"
git checkout -q -b travail/c28 origin/main
mkdir -p docs; printf 'Notes.\n' > "$NOM_C28"; git add "$NOM_C28"
operation c28-commit git commit -qm "notes au nom en « sk- »"
accepte "C28 : commit accepté (--rapide)" c28-commit
commit_c28() { git cat-file -e "HEAD:$NOM_C28" 2>/dev/null; }
verifie "préalable : $NOM_C28 dans le commit poussé" commit_c28
operation c28 git push origin travail/c28
accepte "C28 : poussée acceptée" c28
git reset -q --hard
git checkout -q main
fi

if critere_actif C26; then
echo "== C26 : .env et fichier trop lourd introduits par la résolution d'une fusion, retirés ensuite"
dans_fusion_seule_f() { # fichier présent dans la fusion HEAD, absent de ses deux parents
  est_fusion && git cat-file -e "HEAD:$1" 2>/dev/null &&
    ! git cat-file -e "HEAD^1:$1" 2>/dev/null && ! git cat-file -e "HEAD^2:$1" 2>/dev/null
}
git checkout -q -b travail/c26-cote origin/main; modifier cote.txt c26
git checkout -q -b travail/c26 origin/main; modifier src/alpha.mjs "// c26"
sans_crochets merge --no-ff --no-commit travail/c26-cote
cp "$tmp/env" .env; cp "$tmp/lourd" lourd.txt; git add -f .env lourd.txt
sans_crochets commit -qm "fusion de travail/c26-cote, résolution fautive, poste sans crochets"
verifie "préalable : .env dans la fusion seule" dans_fusion_seule_f .env
verifie "préalable : lourd.txt dans la fusion seule" dans_fusion_seule_f lourd.txt
fusion_c26=$(git rev-parse HEAD | cut -c1-7)
git rm -q .env lourd.txt
committer ".env et lourd.txt retirés"
verifie "préalable : .env et lourd.txt absents de TIP" \
  eval '! git cat-file -e HEAD:.env 2>/dev/null && ! git cat-file -e HEAD:lourd.txt 2>/dev/null'
operation c26 git push origin travail/c26
refuse "C26 : poussée refusée" c26
verifie "C26 : le refus nomme .env (commit $fusion_c26)" dit c26 ".env (commit $fusion_c26)"
verifie "C26 : le refus nomme lourd.txt (commit $fusion_c26)" dit c26 "lourd.txt (commit $fusion_c26)"
git checkout -q main
fi

if critere_actif C27; then
echo "== C27 : envoi vers main d'une réf. locale tapée avec des espaces (HEAD@{1 minute ago})"
# Pre-push appelé comme par Git : la ligne $1 passée par un tube. main passe par la plage
# (registre/0033, point 5.1) : un commit non envoyé, sur alpha.
git checkout -q main
modifier src/alpha.mjs "// c27, main a un commit à envoyer"
pre_push_tube() { printf '%s\n' "$1" | bash .githooks/pre-push origin "$tmp/distant.git"; }
plage_de_main() { # opération : plage de main jouée, alpha.test.mjs seul lancé
  dit "$1" "== Envoi de main : plage" && recu "$1" alpha.test.mjs &&
    non_recu "$1" beta.test.mjs && non_recu "$1" gamma.test.mjs
}
operation c27-temoin pre_push_tube "refs/heads/main $(git rev-parse main) refs/heads/main $(distant main)"
accepte "préalable : ligne ordinaire vers main, par un tube : envoi accepté" c27-temoin
journal "préalable : ligne ordinaire vers main : plage jouée, alpha.test.mjs seul lancé" c27-temoin plage_de_main c27-temoin
operation c27 pre_push_tube "HEAD@{1 minute ago} $(git rev-parse main) refs/heads/main $(distant main)"
accepte "C27 : envoi accepté" c27
journal "C27 : plage de main jouée, alpha.test.mjs seul lancé" c27 plage_de_main c27
verifie "C27 : la réf. tapée n'entre pas dans la plage (« minute » absent)" tait c27 "minute"
verifie "C27 : aucune vérification complète" tait c27 "== Résultat (complet"
fi

if critere_actif C22; then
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
fi

echo "== Résultat : $echecs échec(s)"
[ "$echecs" -eq 0 ]
