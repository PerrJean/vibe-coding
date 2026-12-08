#!/usr/bin/env bash
# Teste les crochets de modele/.githooks/ (critères C1 à C6 et C8 à C20 de registre/0018) dans un
# projet jetable tiré de modele/, crochets actifs, avec un dépôt distant nu local (origin).
#   outils/tester_crochets.sh [bash à tester]   (défaut : bash ; sous macOS, /bin/bash est le 3.2)
# Un faux node, en tête du PATH, note les tests reçus, un journal par opération, et échoue sur le
# test nommé dans FAUX_NODE_ECHEC ; un faux gh rend la conclusion de CI posée dans FAUX_GH_ETAT
# (« failure 123 », comme la requête -q de ci_principale). Un PATH sans gh couvre le cas gh
# absent. HOME pointe sur un dossier jetable dont la liste des termes interdits tient un terme
# introuvable et un mot inventé ($TERME) : le contrôle tourne. CI n'est pas posée.
# Commits et envois passent par git, qui appelle les crochets. S'en passent seulement
# l'historique de départ (un défaut ancien, src/vieux.mjs, au-delà de la limite dure) et ce qui
# vient « d'un poste sans crochets » (sans_crochets) : secrets, terme, contrat trop long.
# Code 0 si tout passe, 1 sinon. Compatible avec le bash 3.2 de macOS.
set -u
bash_teste=${1:-bash}
bash_chemin=$(command -v "$bash_teste") || { echo "bash introuvable : $bash_teste"; exit 2; }
depot=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
projet=$tmp/projet
cp -R "$depot/modele" "$projet"
unset CI GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE XDG_CONFIG_HOME FAUX_NODE_ECHEC FAUX_GH_ETAT
export GIT_EDITOR=true

# Faux outils. bin : node, et bash qui mène au bash testé (les crochets appellent « bash »).
mkdir -p "$tmp/bin" "$tmp/gh" "$tmp/aucun" "$tmp/maison/.config"
cat > "$tmp/bin/node" <<FIN
#!/bin/sh
echo "\$*" >> "\${FAUX_NODE_JOURNAL:-$tmp/node.log}"
if [ -n "\${FAUX_NODE_ECHEC:-}" ]; then case "\$*" in *"\$FAUX_NODE_ECHEC"*) exit 1 ;; esac; fi
exit 0
FIN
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
TERME=zorglubique
printf 'terme-introuvable-0018\n%s\n' "$TERME" > "$HOME/.config/termes-interdits.txt"
SECRET_LIGNE=$(printf 'const %s%s = "%s";' tok en abcdefgh12345678)
"$bash_teste" -c 'echo "bash testé : $BASH_VERSION"'

echecs=0
ok() { echo "  OK     $1"; }
ko() { echo "  ÉCHEC  $1"; echecs=$((echecs + 1)); }
verifie() { # message, puis la commande
  local msg=$1; shift
  if "$@"; then ok "$msg"; else ko "$msg"; fi
}
# Opération sous crochets, entrée vide : sortie dans <nom>.txt, code dans <nom>.code, tests reçus
# par node pendant cette seule opération dans <nom>.node.
operation() {
  local nom=$1; shift
  : > "$tmp/$nom.node"
  FAUX_NODE_JOURNAL="$tmp/$nom.node" "$@" < /dev/null > "$tmp/$nom.txt" 2>&1
  echo $? > "$tmp/$nom.code"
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
tous_recus() { recu "$1" alpha.test.mjs && recu "$1" beta.test.mjs && recu "$1" gamma.test.mjs; }
dit() { grep -qF -- "$2" "$tmp/$1.txt"; }
tait() { ! dit "$1" "$2"; }
# Le refus vient du seul défaut cité : c'est le seul ÉCHEC de la sortie.
seul_echec() { dit "$1" "$2" && [ "$(grep -c 'ÉCHEC' "$tmp/$1.txt")" = 1 ]; }
cause_vieux() { seul_echec "$1" "src/vieux.mjs : 900 lignes"; }
distant() { git --git-dir="$tmp/distant.git" rev-parse -q --verify "refs/heads/$1"; }
sur_distant() { [ "$(distant "$1")" = "$(git rev-parse "$1")" ]; }
absent_distant() { ! distant "$1" >/dev/null; }
en_fusion() { git rev-parse -q --verify MERGE_HEAD >/dev/null; }
est_fusion() { git rev-parse -q --verify HEAD^2 >/dev/null; }
gros() { local i=0; while [ $i -lt 900 ]; do echo "export const v$i = $i;"; i=$((i + 1)); done; }
# Commit crochets actifs. Un refus ici est un préalable manqué.
committer() {
  git commit -qm "$1" > "$tmp/commit.txt" 2>&1 || { ko "préalable : commit « $1 » refusé"; montrer commit; }
}
modifier() { echo "$2" >> "$1"; git add "$1"; committer "$2"; }  # ajoute une ligne et committe
# Commit ou envoi venu d'un poste sans crochets.
sans_crochets() { git -c core.hooksPath="$tmp/aucun" "$@" > /dev/null 2>&1; }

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
# Lien symbolique, posé dans l'index : ne dépend pas de core.symlinks (C10).
git update-index --add --cacheinfo "120000,$(printf 'src/alpha.mjs' | git hash-object -w --stdin),lien"
git commit -qm départ
git checkout -q -- lien 2>/dev/null
gros > src/vieux.mjs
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
