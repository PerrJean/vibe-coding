# Outillage commun des bancs des crochets du modèle (outils/tester_crochets.sh,
# outils/tester_crochets_plage.sh), sourcé sans argument après « CRITERES="..." » (identifiants
# des critères du banc). Arguments du banc : [bash à tester] [--critere ID]... (registre/0033,
# point 6) : avec --critere, seuls la mise en place commune et les critères nommés tournent
# (critere_actif ; tout_joue, vrai sans --critere) ; identifiant inconnu : code 2. Lancé en
# entier hors CI et sans place tenue, le banc se relance sous le verrou du poste.
# Pose un projet jetable tiré de modele/ ($projet), un faux node, en tête du PATH, qui note les
# tests reçus, un journal par opération, joue le geste posé dans FAUX_NODE_GESTE (un changement
# pendant la vérification), et échoue sur le test nommé dans FAUX_NODE_ECHEC ; un
# faux gh, qui note ses appels par opération : à une demande « --commit <sha> » (CI du commit
# fusionné, registre/0033 point 5.2), il rend FAUX_GH_COMMIT (« status conclusion id », comme la
# requête -q attendue ; « completed success 1 » si elle n'est pas posée) ; à toute autre, la
# conclusion posée dans FAUX_GH_ETAT (« failure 123 », comme la requête -q de ci_principale).
# PATH_SANS_GH couvre le cas gh absent. HOME pointe sur un dossier jetable dont la liste des
# termes interdits tient un terme introuvable et un mot inventé ($TERME) : le contrôle tourne.
# Places du verrou du poste jetables (VIBE_PLACES), aucune place héritée. CI n'est pas posée.
# Compatible avec le bash 3.2 de macOS.
depot=$(cd "$(dirname "$0")/.." && pwd)
bash_teste=bash; criteres=; attendu=
for a in ${1+"$@"}; do   # ${1+...} : "$@" vide sous set -u, bash 3.2
  if [ -n "$attendu" ]; then
    case " $CRITERES " in
      *" $a "*) criteres="$criteres $a" ;;
      *) echo "critère inconnu : $a (connus : $CRITERES)"; exit 2 ;;
    esac
    attendu=
  elif [ "$a" = --critere ]; then attendu=1
  else bash_teste=$a; fi
done
[ -z "$attendu" ] || { echo "--critere attend un identifiant (connus : $CRITERES)"; exit 2; }
critere_actif() { # vrai sans --critere, ou si l'un des identifiants donnés est demandé
  local c
  [ -z "$criteres" ] && return 0
  for c in "$@"; do case " $criteres " in *" $c "*) return 0 ;; esac; done
  return 1
}
tout_joue() { [ -z "$criteres" ]; }  # sections sans identifiant : banc entier seulement
if tout_joue && [ -z "${CI:-}${VERROU_POSTE_PLACE:-}" ]; then
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) py=python ;; *) py=python3 ;; esac
  exec "$py" "$depot/modele/.githooks/verrou_poste.py" --mode banc -- "$BASH" "$0" ${1+"$@"}
fi
bash_chemin=$(command -v "$bash_teste") || { echo "bash introuvable : $bash_teste"; exit 2; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
projet=$tmp/projet
cp -R "$depot/modele" "$projet"
unset CI GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE XDG_CONFIG_HOME FAUX_NODE_ECHEC FAUX_NODE_GESTE FAUX_GH_ETAT FAUX_GH_COMMIT
unset VERROU_POSTE_PLACE VERROU_POSTE_ATTENTE
export GIT_EDITOR=true

# Faux outils. bin : node, et bash qui mène au bash testé (les crochets appellent « bash »).
mkdir -p "$tmp/bin" "$tmp/gh" "$tmp/aucun" "$tmp/maison/.config" "$tmp/places"
export VIBE_PLACES="$tmp/places"
cat > "$tmp/bin/node" <<FIN
#!/bin/sh
echo "\$*" >> "\${FAUX_NODE_JOURNAL:-$tmp/node.log}"
if [ -n "\${FAUX_NODE_GESTE:-}" ]; then (eval "\$FAUX_NODE_GESTE"); fi
if [ -n "\${FAUX_NODE_ECHEC:-}" ]; then case "\$*" in *"\$FAUX_NODE_ECHEC"*) exit 1 ;; esac; fi
exit 0
FIN
printf '#!/bin/sh\necho "$*" >> "%s/bash.log"\nexec "%s" "$@"\n' "$tmp" "$bash_chemin" > "$tmp/bin/bash"
cat > "$tmp/gh/gh" <<FIN
#!/bin/sh
echo "\$*" >> "\${FAUX_GH_JOURNAL:-$tmp/gh.log}"
case "\$*" in
  *--commit*) echo "\${FAUX_GH_COMMIT-completed success 1}" ;;
  *) echo "\${FAUX_GH_ETAT:-}" ;;
esac
FIN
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
# par node pendant cette seule opération dans <nom>.node, appels de gh dans <nom>.gh.
operation() {
  local nom=$1; shift
  : > "$tmp/$nom.node"; : > "$tmp/$nom.gh"
  FAUX_NODE_JOURNAL="$tmp/$nom.node" FAUX_GH_JOURNAL="$tmp/$nom.gh" "$@" < /dev/null > "$tmp/$nom.txt" 2>&1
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
# Chaque appel de node de l'opération reçoit un seul fichier de test (registre/0033, point 2).
un_par_appel() { awk '{ if (gsub(/\.test\.mjs/, "&") != 1) k = 1 } END { exit k }' "$tmp/$1.node"; }
# gh interrogé, dans l'opération $1, sur la CI (workflow verifier.yml) du commit $2.
ci_du_commit() { grep -F -- "--commit $2" "$tmp/$1.gh" | grep -qF -- "--workflow verifier.yml"; }
dit() { grep -qF -- "$2" "$tmp/$1.txt"; }
tait() { ! dit "$1" "$2"; }
# Le refus vient du seul défaut cité : c'est le seul ÉCHEC de la sortie.
seul_echec() { dit "$1" "$2" && [ "$(grep -c 'ÉCHEC' "$tmp/$1.txt")" = 1 ]; }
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

# Projet de départ committé sur main, crochets inactifs : trois modules et leurs tests,
# conflit.txt, et un lien symbolique posé dans l'index (ne dépend pas de core.symlinks).
mise_en_place() {
  echo "== Mise en place, crochets inactifs"
  cd "$projet" || exit 2
  mkdir -p src tests
  local m h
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
  git update-index --add --cacheinfo "120000,$(printf 'src/alpha.mjs' | git hash-object -w --stdin),lien"
  git commit -qm départ
  git checkout -q -- lien 2>/dev/null
}
# Dépôt distant nu (origin) qui reçoit, sans crochets, les branches données ; puis crochets actifs.
brancher_distant() {
  git init -q --bare -b main "$tmp/distant.git"
  git remote add origin "$tmp/distant.git"
  git push -q -u origin "$@" 2>/dev/null
  git config core.hooksPath .githooks
}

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
# Fusion en conflit sur main, conclue par git commit (K2 et K3).
# $1 : nom, $2 : numéro du conflit, puis les variables du faux gh ; MERGE_HEAD dans $fusionne.
k2_conflit() {
  local nom=$1 n=$2; shift 2
  conflit "travail/$nom" main "$n"
  fusionne=$(git rev-parse -q --verify MERGE_HEAD)
  operation "$nom" env FAUX_GH_ETAT="success 124" "$@" git commit --no-edit
}
