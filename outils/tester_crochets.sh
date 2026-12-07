#!/usr/bin/env bash
# Teste les crochets de modele/.githooks/ (critères C1 à C6 de registre/0018) dans un projet
# jetable tiré de modele/, crochets actifs, avec un dépôt distant nu local (origin).
#   outils/tester_crochets.sh [bash à tester]   (défaut : bash ; sous macOS, /bin/bash est le 3.2)
# Un faux node, en tête du PATH, note les tests reçus ; un faux gh rend la conclusion de CI posée
# dans FAUX_GH_ETAT (« failure 123 », comme la requête -q de pre-merge-commit). Un PATH sans gh
# couvre le cas gh absent. HOME pointe sur un dossier jetable dont la liste des termes interdits
# tient un terme introuvable : le contrôle tourne. CI n'est pas posée.
# Commits et envois passent par git, qui appelle les crochets. Seuls s'en passent l'historique de
# départ (un défaut ancien, src/vieux.mjs, au-delà de la limite dure) et le secret de C3, venu
# d'un poste sans crochets.
# Code 0 si tout passe, 1 sinon. Compatible avec le bash 3.2 de macOS.
set -u
bash_teste=${1:-bash}
bash_chemin=$(command -v "$bash_teste") || { echo "bash introuvable : $bash_teste"; exit 2; }
depot=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
projet=$tmp/projet
cp -R "$depot/modele" "$projet"
unset CI GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE XDG_CONFIG_HOME
export GIT_EDITOR=true

# Faux outils. bin : node, et bash qui mène au bash testé (les crochets appellent « bash »).
mkdir -p "$tmp/bin" "$tmp/gh" "$tmp/aucun" "$tmp/maison/.config"
printf '#!/bin/sh\necho "$*" >> "%s/node.log"\n' "$tmp" > "$tmp/bin/node"
printf '#!/bin/sh\necho "$*" >> "%s/bash.log"\nexec "%s" "$@"\n' "$tmp" "$bash_chemin" > "$tmp/bin/bash"
printf '#!/bin/sh\necho "$*" >> "%s/gh.log"\necho "${FAUX_GH_ETAT:-}"\n' "$tmp" > "$tmp/gh/gh"
chmod +x "$tmp/bin/node" "$tmp/bin/bash" "$tmp/gh/gh"

# PATH d'origine sans gh : un dossier qui tient gh et d'autres outils est remplacé par une ombre
# de liens vers tout, sauf gh.
chemin_sans_gh() {
  local d x n=0 r= IFS=:
  for d in $PATH; do
    [ -n "$d" ] || continue
    if [ -e "$d/gh" ] || [ -e "$d/gh.exe" ]; then
      n=$((n + 1)); mkdir -p "$tmp/ombre$n"
      for x in "$d"/*; do
        case ${x##*/} in gh|gh.exe) ;; *) ln -s "$x" "$tmp/ombre$n/" 2>/dev/null ;; esac
      done
      d=$tmp/ombre$n
    fi
    r=$r${r:+:}$d
  done
  echo "$r"
}
PATH_SANS_GH="$tmp/bin:$(chemin_sans_gh)"
export PATH="$tmp/bin:$tmp/gh:$PATH"
export HOME=$tmp/maison
echo "terme-introuvable-0018" > "$HOME/.config/termes-interdits.txt"
"$bash_teste" -c 'echo "bash testé : $BASH_VERSION"'

echecs=0
ok() { echo "  OK     $1"; }
ko() { echo "  ÉCHEC  $1"; echecs=$((echecs + 1)); }
verifie() { # message, puis la commande
  local msg=$1; shift
  if "$@"; then ok "$msg"; else ko "$msg"; fi
}
# Opération sous crochets : sortie dans <nom>.txt, code dans <nom>.code, tests reçus dans <nom>.node.
operation() {
  local nom=$1; shift
  : > "$tmp/node.log"
  "$@" > "$tmp/$nom.txt" 2>&1
  echo $? > "$tmp/$nom.code"
  cp "$tmp/node.log" "$tmp/$nom.node"
}
montrer() { tail -n 20 "$tmp/$1.txt" | sed 's/^/         /'; }
accepte() { # message, opération
  if [ "$(cat "$tmp/$2.code")" = 0 ]; then ok "$1"; else ko "$1"; montrer "$2"; fi
}
refuse() {
  if [ "$(cat "$tmp/$2.code")" != 0 ]; then ok "$1"; else ko "$1"; montrer "$2"; fi
}
journal() { # message, opération, puis la commande : en cas d'échec, montre les tests reçus
  local msg=$1 nom=$2; shift 2
  if "$@"; then ok "$msg"; else ko "$msg"; sed 's/^/         node /' "$tmp/$nom.node"; fi
}
recu() { grep -qF -- "$2" "$tmp/$1.node"; }      # opération, fichier de test
non_recu() { ! recu "$1" "$2"; }
appels() { grep -c . "$tmp/$1.node"; }
ensemble() { grep -F -- "$2" "$tmp/$1.node" | grep -qF -- "$3"; }  # deux tests dans un même appel
dit() { grep -qF -- "$2" "$tmp/$1.txt"; }
tait() { ! dit "$1" "$2"; }
distant() { git --git-dir="$tmp/distant.git" rev-parse -q --verify "refs/heads/$1"; }
sur_distant() { [ "$(distant "$1")" = "$(git rev-parse "$1")" ]; }
absent_distant() { ! distant "$1" >/dev/null; }
en_fusion() { git rev-parse -q --verify MERGE_HEAD >/dev/null; }
est_fusion() { git rev-parse -q --verify HEAD^2 >/dev/null; }
# Ajoute une ligne à un fichier et committe, crochets actifs. Un refus ici est un préalable manqué.
modifier() {
  echo "$2" >> "$1"; git add "$1"
  git commit -qm "$2" > "$tmp/commit.txt" 2>&1 || { ko "préalable : commit de $1 refusé"; montrer commit; }
}

echo "== Mise en place, crochets inactifs"
cd "$projet" || exit 2
mkdir -p src tests
for m in alpha beta gamma; do
  printf 'export const %s = 1;\n' "$m" > "src/$m.mjs"
  printf "import test from 'node:test';\ntest('%s', () => {});\n" "$m" > "tests/$m.test.mjs"
done
echo "ligne commune" > conflit.txt
git init -q -b main
git config user.name essai; git config user.email essai
git config commit.gpgsign false; git config core.autocrlf false
git add -A
for h in .githooks/*; do case ${h##*/} in *.*) ;; *) git add --chmod=+x "$h" ;; esac; done
git add --chmod=+x verifier
git commit -qm départ
i=0; while [ $i -lt 900 ]; do echo "export const v$i = $i;"; i=$((i + 1)); done > src/vieux.mjs
git add src/vieux.mjs
git commit -qm "défaut ancien : src/vieux.mjs au-delà de la limite dure"
git branch travail/c1
git branch travail/a-supprimer
git init -q --bare -b main "$tmp/distant.git"
git remote add origin "$tmp/distant.git"
git push -q -u origin main travail/c1 travail/a-supprimer 2>/dev/null
git config core.hooksPath .githooks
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
git checkout -q -b travail/m1 origin/main; modifier src/alpha.mjs "// m1"
git checkout -q -b travail/m2 origin/main; modifier src/beta.mjs "// m2"
operation c1-deux git push origin travail/m1 travail/m2
accepte "C1 : envoi de deux branches accepté" c1-deux
verifie "C1 : travail/m1 et travail/m2 sur le distant" eval 'sur_distant travail/m1 && sur_distant travail/m2'
journal "C1 : alpha.test.mjs et beta.test.mjs lancés" c1-deux eval 'recu c1-deux alpha.test.mjs && recu c1-deux beta.test.mjs'
journal "C1 : jamais dans le même appel (une plage par réf.)" c1-deux eval '! ensemble c1-deux alpha.test.mjs beta.test.mjs'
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
cle=$(printf '%s%s' tok en)
printf 'const %s = "%s";\n' "$cle" "abcdefgh12345678" >> src/gamma.mjs
git add src/gamma.mjs
git -c core.hooksPath="$tmp/aucun" commit -qm "secret venu d'un poste sans crochets"
operation c3 git push -u origin travail/c3
refuse "C3 : poussée refusée" c3
verifie "C3 : travail/c3 absente du distant" absent_distant travail/c3
verifie "C3 : le refus nomme un secret" dit c3 secret
verifie "C3 : le refus ne vient pas du défaut ancien (src/vieux.mjs non cité)" tait c3 vieux.mjs

echo "== C4 : poussée de main, vérification complète"
git checkout -q main
operation c4 git push origin main
refuse "C4 : poussée de main refusée : la vérification complète voit le défaut ancien" c4
verifie "C4 : src/vieux.mjs cité" dit c4 vieux.mjs
journal "C4 : tous les tests lancés" c4 eval 'recu c4 alpha.test.mjs && recu c4 beta.test.mjs && recu c4 gamma.test.mjs'
git checkout -q -b travail/c4 origin/main; modifier src/gamma.mjs "// c4"
git checkout -q main
operation c4-deux git push origin main travail/c4
refuse "C4 : main et une branche dans un envoi : refusé (défaut ancien)" c4-deux
journal "C4 : une seule vérification, complète" c4-deux eval '[ "$(appels c4-deux)" = 1 ] && recu c4-deux alpha.test.mjs && recu c4-deux beta.test.mjs && recu c4-deux gamma.test.mjs'
verifie "C4 : travail/c4 absente du distant" absent_distant travail/c4

echo "== Défaut ancien retiré de main (les fusions jouent ./verifier --fusion)"
git rm -q src/vieux.mjs
git commit -qm "retrait du défaut ancien" > "$tmp/commit.txt" 2>&1 || { ko "préalable : retrait refusé"; montrer commit; }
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
git checkout -q -b travail/c6 main
echo c6 > c6.txt; git add c6.txt
git commit -qm c6 > "$tmp/commit.txt" 2>&1 || { ko "préalable : commit c6 refusé"; montrer commit; }
git checkout -q main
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
git checkout -q -b reparation/c6 main
echo r > c6b.txt; git add c6b.txt
git commit -qm r6 > "$tmp/commit.txt" 2>&1 || { ko "préalable : commit r6 refusé"; montrer commit; }
git checkout -q main
operation c6-reparation env FAUX_GH_ETAT="failure 123" git merge --no-ff --no-edit reparation/c6
accepte "C6 : réparation, fusion acceptée" c6-reparation
verifie "C6 : reparation/c6 fusionnée dans main" test "$(git rev-parse -q --verify HEAD^2)" = "$(git rev-parse reparation/c6)"

echo "== Résultat : $echecs échec(s)"
[ "$echecs" -eq 0 ]
