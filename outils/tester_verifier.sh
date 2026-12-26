#!/usr/bin/env bash
# Teste modele/verifier dans un projet jetable tiré de modele/, en CI simulée (CI=true).
#   outils/tester_verifier.sh [bash à tester] [--critere ID]...
#   (bash par défaut ; sous macOS, /bin/bash est le 3.2 ; --critere V5 : mise en place et V5 seuls,
#   les sections sans identifiant ne tournent qu'au banc entier ; identifiant inconnu : code 2)
# Contrôles, pour chaque mode (complet, fusion, rapide, rapide sans fichier indexé) : code 0 ;
# le test ordinaire tourne ; le test nommé dans tests/locaux.txt, qui échouerait, est sauté ;
# celui de tests/pixels.txt, qui échoue, avertit en CI et échoue hors CI. Puis des défauts posés
# exprès, que ./verifier doit refuser. Enfin --plage BASE TIP : code 0, seuls les tests des
# modules touchés entre BASE et TIP. Verrou du poste (V5, registre/0033), dossier des places
# jetable (VIBE_PLACES) : la seule place tenue par un témoin, ./verifier complet hors CI attend,
# --rapide, --plage et CI=1 --fusion finissent sans attendre ; --rapide pendant une fusion en
# conflit (MERGE_HEAD) attend, comme --fusion. Journal : --mesures après deux
# passages en fusion rend 2 pour ce mode. K4 : le gabarit verifier.yml porte un job d'envoi
# (./verifier --fusion) et un job de nuit et à la main (./verifier complet) ; un test nommé dans
# tests/lents.txt ne tourne pas en --fusion, il tourne en complet. K4 (registre/0068, critère 5) : plus de
# hashFiles ; dans chaque job, après setup-python, une étape id: node lance .githooks/version_node.py vers
# $GITHUB_OUTPUT, puis setup-node ne joue que si steps.node.outputs.version est non vide, avec cette
# version ; les étapes des deux jobs sont identiques jusqu'à ./verifier. L1 : touché, il ne tourne ni
# en --rapide ni en --plage, et y est annoncé sauté. P1 (registre/0040) : un python en tête du PATH
# qui répond à command -v et échoue à --version est absent : en CI, --fusion le dit pour le contrôle
# des fonctions Python et pour le lancement des tests. E1 (registre/0045) : --rapide au-delà de son
# budget (abaissé à 1 s, faux contrôle des termes interdits qui dort 2 s) nomme, sur son unique
# ligne AVERT, les étapes hors tests les plus lentes, Termes interdits en tête ; --mesures lit une
# ligne ancienne du journal (sept colonnes) et donne une ligne par étape.
# I1, F1 et S1 (registre/0068) : outils/tester_verifier_modules.sh.
# Lancé en entier hors CI et sans place tenue, le banc se relance sous le verrou du poste.
# Code 0 si tout passe, 1 sinon. Compatible avec le bash 3.2 de macOS.
set -u
CRITERES="V5 K4 L1 P1 E1"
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
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) PY=python ;; *) PY=python3 ;; esac
if tout_joue && [ -z "${CI:-}${VERROU_POSTE_PLACE:-}" ]; then
  exec "$PY" "$depot/modele/.githooks/verrou_poste.py" --mode banc -- "$BASH" "$0" ${1+"$@"}
fi
tmp=$(mktemp -d)
a_arreter=""   # numéros des processus lancés en arrière-plan, arrêtés à la sortie
trap 'for p in $a_arreter; do kill "$p" 2>/dev/null; done; rm -rf "$tmp"' EXIT
projet=$tmp/projet
cp -R "$depot/modele" "$projet"
cd "$projet" || exit 2
# Faux node, en tête du PATH : il note les tests reçus et échoue si on lui passe le test local.
# Ce qui est testé, c'est le tri des tests par ./verifier, pas node.
mkdir -p "$tmp/bin"
printf '#!/bin/sh\necho "$*" >> "%s/node.log"\ncase "$*" in *local.test.mjs*|*pixels.test.mjs*) exit 1 ;; esac\n' "$tmp" > "$tmp/bin/node"
chmod +x "$tmp/bin/node"
export PATH="$tmp/bin:$PATH"
mkdir -p tests
printf "import test from 'node:test';\ntest('ordinaire', () => {});\n" > tests/ordinaire.test.mjs
printf "import test from 'node:test';\ntest('local', () => { throw new Error('lancé en CI'); });\n" > tests/local.test.mjs
printf '# données locales\ntests/local.test.mjs\n' > tests/locaux.txt
printf "import test from 'node:test';\ntest('pixels', () => { throw new Error('police'); });\n" > tests/pixels.test.mjs
printf 'tests/pixels.test.mjs\n' > tests/pixels.txt
git init -q -b main
git add -A
git -c user.name=essai -c user.email=essai -c commit.gpgsign=false commit -qm essai
export CI=true
# Places jetables : aucun ./verifier de ce banc ne touche aux places du poste.
mkdir -p "$tmp/places"
export VIBE_PLACES="$tmp/places"
unset VERROU_POSTE_PLACE VERROU_POSTE_ATTENTE
"$bash_teste" -c 'echo "bash testé : $BASH_VERSION"'

echecs=0
verifie() { # message, puis la commande
  local msg=$1; shift
  if "$@"; then echo "  OK     $msg"; else echo "  ÉCHEC  $msg"; echecs=$((echecs + 1)); fi
}
lancer() { # nom du mode, puis les arguments de ./verifier
  local nom=$1; shift
  "$bash_teste" ./verifier "$@" > "$tmp/$nom.txt" 2>&1
  local code=$?
  verifie "$nom : code 0" test "$code" = 0
  [ "$code" = 0 ] || sed 's/^/         /' "$tmp/$nom.txt"
}
contient() { grep -qF -- "$2" "$tmp/$1.txt"; }
commit_essai() { git -c user.name=essai -c user.email=essai -c commit.gpgsign=false commit -qm "$1"; }

if tout_joue; then
echo "== Complet"
lancer complet
verifie "complet : 1 test lancé" contient complet "1 fichier(s) de test"
verifie "complet : test local sauté" contient complet "sautés en CI (tests/locaux.txt) : 1"
verifie "complet : pixels non bloquants en CI" contient complet "NON bloquant : mesure en pixels"

echo "== Fusion"
lancer fusion --fusion
verifie "fusion : 1 test lancé" contient fusion "1 fichier(s) de test"

echo "== Rapide, un test modifié"
echo "// modifié" >> tests/ordinaire.test.mjs
git add tests/ordinaire.test.mjs
lancer rapide --rapide
verifie "rapide : 1 test lancé" contient rapide "1 fichier(s) de test"

echo "== Rapide, rien d'indexé"
git reset -q
lancer rapide-vide --rapide
verifie "rapide-vide : aucun test" contient rapide-vide "aucun test à lancer"

echo "== Hors CI, les pixels bloquent"
(unset CI; "$bash_teste" ./verifier --fusion > "$tmp/poste.txt" 2>&1)
verifie "poste : pixels bloquants" contient poste "ÉCHEC  tests en échec"

echo "== Défauts, en CI"
cp PASSATION.md "$tmp/passation.md"
printf '\n## À décider\n- Question recopiée par une fusion en union\n' >> PASSATION.md
fiche=registre/0001-essai.md
printf '# 0001 — Essai\n\n| nature | etape | statut | cout_estime | cout_reel | modele |\n|---|---|---|---|---|---|\n| `chantier` | `x` | `clos 2026-12-07` | 10 | | `m` |\n' > "$fiche"
git add "$fiche"
i=0; while [ $i -lt 300 ]; do echo "- ligne de remplissage, cent octets environ, pour dépasser la limite de taille de la passation"; i=$((i + 1)); done >> PASSATION.md
"$bash_teste" ./verifier > "$tmp/defauts.txt" 2>&1
verifie "défauts : code 1" test $? = 1
verifie "défauts : titre en double dans PASSATION.md" contient defauts "## À décider : titre en double"
verifie "défauts : chantier clos sans coût" contient defauts "$fiche : chantier clos sans cout_reel"
verifie "défauts : PASSATION.md au-delà de sa limite" contient defauts "ÉCHEC  PASSATION.md : "
git rm -q --cached "$fiche"; rm "$fiche"
cp "$tmp/passation.md" PASSATION.md

echo "== Plage, un module touché entre BASE et TIP"
base=$(git rev-parse HEAD)
mkdir -p src
echo "export const ordinaire = 1;" > src/ordinaire.mjs
git add src/ordinaire.mjs
git -c user.name=essai -c user.email=essai -c commit.gpgsign=false commit -qm plage
avant=$(wc -l < "$tmp/node.log" | tr -d ' ')
lancer plage --plage "$base" HEAD
verifie "plage : 1 test lancé" contient plage "1 fichier(s) de test"
tail -n +"$((avant + 1))" "$tmp/node.log" > "$tmp/plage-node.txt"
verifie "plage : seul ordinaire.test.mjs reçu" \
  eval 'grep -qF ordinaire.test.mjs "$tmp/plage-node.txt" && ! grep -qE "pixels\.test|local\.test" "$tmp/plage-node.txt"'

echo "== Tests reçus par node"
verifie "pixels.test.mjs reçu 4 fois (complet, fusion, poste, défauts)" test "$(grep -c 'pixels.test.mjs' "$tmp/node.log")" = 4
verifie "ordinaire.test.mjs reçu 6 fois (dont la plage)" test "$(grep -c 'ordinaire.test.mjs' "$tmp/node.log")" = 6
verifie "local.test.mjs reçu hors CI seulement" test "$(grep -c 'local.test.mjs' "$tmp/node.log")" = 1
fi

# Vrai dès que le fichier $1 contient le texte $2 ; faux si le processus $3 finit sans l'écrire,
# ou après 10 s.
attendre_texte() {
  local i=0
  while [ $i -lt 200 ]; do
    grep -qF -- "$2" "$1" 2>/dev/null && return 0
    if ! kill -0 "$3" 2>/dev/null; then grep -qF -- "$2" "$1" 2>/dev/null; return; fi
    sleep 0.05; i=$((i + 1))
  done
  return 1
}
# Lance la commande ($2...) en arrière-plan, sortie dans $tmp/$1.txt : vrai si elle finit sans
# attendre de place. Arrêtée par son numéro dès qu'elle attend, ou après 30 s. Code dans code_fin.
code_fin=
fini_sans_attendre() {
  local nom=$1 pid i=0; shift
  "$@" > "$tmp/$nom.txt" 2>&1 &
  pid=$!
  code_fin=
  while kill -0 "$pid" 2>/dev/null; do
    if grep -qF "en attente d'une place" "$tmp/$nom.txt" || [ $i -ge 600 ]; then
      kill "$pid" 2>/dev/null; { wait "$pid"; } 2>/dev/null
      return 1
    fi
    sleep 0.05; i=$((i + 1))
  done
  wait "$pid"; code_fin=$?
  ! grep -qF "en attente d'une place" "$tmp/$nom.txt"
}

if critere_actif V5; then
echo "== Verrou du poste (V5), la seule place tenue par un témoin"
[ -n "${base:-}" ] || base=$(git rev-parse HEAD)   # posée par la section Plage au banc entier
"$PY" .githooks/verrou_poste.py --depot temoin --mode temoin -- "$PY" -c '
import os, sys, time
limite = time.monotonic() + 600   # filet : le banc l arrête bien avant, un poste lent dépasse 60 s
while not os.path.exists(sys.argv[1]) and time.monotonic() < limite:
    time.sleep(0.05)
' "$tmp/fin-temoin" > "$tmp/temoin.txt" 2>&1 &
temoin=$!
a_arreter="$a_arreter $temoin"
verifie "V5 témoin : place 1/1 obtenue" attendre_texte "$tmp/temoin.txt" "place 1/1 obtenue" "$temoin"
CI= "$bash_teste" ./verifier > "$tmp/complet-poste.txt" 2>&1 &
attend=$!
a_arreter="$a_arreter $attend"
verifie "V5 complet hors CI : en attente d'une place" \
  attendre_texte "$tmp/complet-poste.txt" "en attente d'une place" "$attend"
kill "$attend" 2>/dev/null; { wait "$attend"; } 2>/dev/null
verifie "V5 --rapide hors CI : fini sans place" fini_sans_attendre rapide-poste env CI= "$bash_teste" ./verifier --rapide
verifie "V5 --plage hors CI : fini sans place" fini_sans_attendre plage-poste env CI= "$bash_teste" ./verifier --plage "$base" HEAD
verifie "V5 CI=1 --fusion : fini sans place" fini_sans_attendre fusion-ci env CI=1 "$bash_teste" ./verifier --fusion
verifie "V5 CI=1 --fusion : code 0" test "$code_fin" = 0
[ "$code_fin" = 0 ] || sed 's/^/         /' "$tmp/fusion-ci.txt"
# Fusion en conflit en cours : pre-commit la conclut par --rapide, qui joue les tests de la fusion.
# Commits de préparation sans crochets : la section « Défauts » laisse sur le disque un
# PASSATION.md au-delà de sa limite, que pre-commit refuserait. La fusion veut une identité,
# absente en CI.
retour=$(git symbolic-ref -q --short HEAD || git rev-parse HEAD)
depart=$(git rev-parse HEAD)
mkdir -p "$tmp/sans-crochets"
prepa() { git -c core.hooksPath="$tmp/sans-crochets" -c user.name=essai -c user.email=essai -c commit.gpgsign=false commit -qm "$1"; }
git checkout -q -b essai-conflit-a "$depart" && echo a > conflit.txt && git add conflit.txt && prepa a
git checkout -q -b essai-conflit-b "$depart" && echo b > conflit.txt && git add conflit.txt && prepa b
git -c user.name=essai -c user.email=essai merge -q essai-conflit-a > "$tmp/fusion-conflit.txt" 2>&1
verifie "V5 fusion en conflit : MERGE_HEAD posé" eval 'git rev-parse -q --verify MERGE_HEAD > /dev/null'
git rev-parse -q --verify MERGE_HEAD > /dev/null ||
  { git log --oneline -3 --all; git status --short; cat "$tmp/fusion-conflit.txt"; } 2>&1 | sed 's/^/         /'
CI= "$bash_teste" ./verifier --rapide > "$tmp/rapide-fusion.txt" 2>&1 &
attend=$!
a_arreter="$a_arreter $attend"
verifie "V5 --rapide hors CI, fusion en conflit : en attente d'une place" \
  attendre_texte "$tmp/rapide-fusion.txt" "en attente d'une place" "$attend"
kill "$attend" 2>/dev/null; { wait "$attend"; } 2>/dev/null
git merge --abort; git checkout -q "$retour"; git branch -q -D essai-conflit-a essai-conflit-b
: > "$tmp/fin-temoin"
{ wait "$temoin"; } 2>/dev/null
fi

if tout_joue; then
echo "== Journal des mesures (--mesures)"
journal="$(git rev-parse --path-format=absolute --git-common-dir)/vibe-mesures.tsv"
rm -f "$journal"
"$bash_teste" ./verifier --mesures > "$tmp/mesures-vide.txt" 2>&1
verifie "--mesures sans journal : code 0" test $? = 0
lancer mesures-1 --fusion
lancer mesures-2 --fusion
verifie "journal dans le dossier commun git" test -f "$journal"
"$bash_teste" ./verifier --mesures > "$tmp/mesures.txt" 2>&1
verifie "--mesures : code 0" test $? = 0
verifie "--mesures : 2 passages en fusion" grep -qE '^[[:space:]]*fusion : 2 passage' "$tmp/mesures.txt"
"$bash_teste" ./verifier --mesures > "$tmp/mesures-bis.txt" 2>&1
verifie "--mesures n'ajoute aucun passage" grep -qE '^[[:space:]]*fusion : 2 passage' "$tmp/mesures-bis.txt"
fi

if critere_actif K4; then
echo "== K4 : gabarit de CI, job d'envoi et job de nuit (registre/0033, point 5.3)"
wf="$depot/modele/.github/workflows/verifier.yml"
# Champs des jobs (indentation de deux espaces) : « job<TAB>clé<TAB>valeur » pour le if et le
# timeout-minutes du job, et chaque « run: ./verifier... » d'une ligne (« - run: » compris).
champs=$(awk '
  /^jobs:/ { dans = 1; next }
  dans && /^[^ \t#]/ { dans = 0 }
  !dans { next }
  /^  [A-Za-z0-9_-]+:[ \t]*$/ { job = $1; sub(/:$/, "", job); next }
  /^    if:/ { v = $0; sub(/^    if:[ \t]*/, "", v); print job "\tif\t" v; next }
  /^    timeout-minutes:/ { v = $0; sub(/^    timeout-minutes:[ \t]*/, "", v); print job "\ttimeout\t" v; next }
  /^[ \t]+(- )?run:[ \t]*\.\/verifier/ { v = $0; sub(/^[ \t]+(- )?run:[ \t]*/, "", v); sub(/[ \t]+$/, "", v); print job "\trun\t" v }
' "$wf")
job_de() { printf '%s\n' "$champs" | awk -F'\t' -v r="$1" '$2 == "run" && $3 == r { print $1; exit }'; }
champ() { printf '%s\n' "$champs" | awk -F'\t' -v j="$1" -v k="$2" '$1 == j && $2 == k { print $3; exit }'; }
job_envoi=$(job_de "./verifier --fusion")
job_nuit=$(job_de "./verifier")
verifie "K4 : déclencheurs push, schedule (cron) et workflow_dispatch" eval \
  'grep -qE "^  push:" "$wf" && grep -qE "^  schedule:" "$wf" && grep -qE "^    - cron:" "$wf" && grep -qE "^  workflow_dispatch:" "$wf"'
verifie "K4 : un job joue ./verifier --fusion (envoi)" test -n "$job_envoi"
verifie "K4 : un autre job joue ./verifier complet (nuit)" eval '[ -n "$job_nuit" ] && [ "$job_nuit" != "$job_envoi" ]'
verifie "K4 : job d'envoi, timeout-minutes 10" test "$(champ "$job_envoi" timeout)" = 10
verifie "K4 : job de nuit, timeout-minutes 30" test "$(champ "$job_nuit" timeout)" = 30
verifie "K4 : job d'envoi réservé à push (if)" eval 'case "$(champ "$job_envoi" if)" in *event_name*push*) true ;; *) false ;; esac'
verifie "K4 : job de nuit réservé à schedule et workflow_dispatch (if)" eval \
  'case "$(champ "$job_nuit" if)" in *event_name*schedule*workflow_dispatch*|*event_name*workflow_dispatch*schedule*) true ;; *) false ;; esac'

# Étapes d'un job (« - » à six espaces), une par ligne, leurs lignes jointes par « @@ » ; la
# dernière, celle de ./verifier, n'est pas rendue.
etapes_job() {
  awk -v j="$1" '
    /^jobs:/ { dans = 1; next }
    dans && /^[^ \t#]/ { dans = 0 }
    !dans { next }
    /^  [A-Za-z0-9_-]+:[ \t]*$/ { c = $1; sub(/:$/, "", c); mon = (c == j); st = 0; next }
    mon && /^    steps:/ { st = 1; next }
    mon && st && /^      - / { if (n) print cur; cur = $0; n = 1; next }
    mon && st && n { cur = cur "@@" $0 }
  ' "$wf"
}
numero() { grep -nE "$2" <<EOF | head -1 | cut -d: -f1
$1
EOF
}
etape_node_ok() { # $1 : job ; setup-python, puis id: node qui lance le script, puis setup-node conditionnel
  local e py nd sn
  e=$(etapes_job "$1")
  py=$(numero "$e" 'actions/setup-python'); sn=$(numero "$e" 'actions/setup-node')
  nd=$(numero "$e" '(^|@@)[ ]*(- )?id:[ ]*node[ ]*(@@|$)')
  [ -n "$py" ] && [ -n "$nd" ] && [ -n "$sn" ] && [ "$py" -lt "$nd" ] && [ "$nd" -lt "$sn" ] || return 1
  sed -n "${nd}p" <<EOF | grep -q 'version_node\.py.*GITHUB_OUTPUT\|GITHUB_OUTPUT.*version_node\.py'
$e
EOF
}
setup_node_ok() { # $1 : job ; if et node-version lisent steps.node.outputs.version
  local e sn
  e=$(etapes_job "$1"); sn=$(numero "$e" 'actions/setup-node')
  [ -n "$sn" ] && sed -n "${sn}p" <<EOF | grep -q '@@[ ]*if:[^@]*steps\.node\.outputs\.version[^@]*!=.*@@[ ]*node-version:[^@]*steps\.node\.outputs\.version'
$e
EOF
}
verifie "K4 : plus aucun hashFiles('package.json')" eval '! grep -qF "hashFiles(" "$wf"'
verifie "K4 : job d'envoi, id: node lance version_node.py vers GITHUB_OUTPUT après setup-python" etape_node_ok "$job_envoi"
verifie "K4 : job de nuit, id: node lance version_node.py vers GITHUB_OUTPUT après setup-python" etape_node_ok "$job_nuit"
verifie "K4 : job d'envoi, setup-node sur steps.node.outputs.version non vide, avec cette version" setup_node_ok "$job_envoi"
verifie "K4 : job de nuit, setup-node sur steps.node.outputs.version non vide, avec cette version" setup_node_ok "$job_nuit"
verifie "K4 : les étapes des deux jobs sont identiques jusqu'à ./verifier" \
  eval '[ -n "$(etapes_job "$job_envoi")" ] && [ "$(etapes_job "$job_envoi")" = "$(etapes_job "$job_nuit")" ]'

echo "== K4 : un test de tests/lents.txt ne tourne pas au niveau CI (--fusion)"
printf "import test from 'node:test';\ntest('lent', () => {});\n" > tests/lent.test.mjs
printf 'tests/lent.test.mjs\n' > tests/lents.txt
git add tests/lent.test.mjs tests/lents.txt
lancer lents-fusion --fusion
verifie "K4 : --fusion, lent.test.mjs non reçu" test "$(grep -c 'tests/lent\.test\.mjs' "$tmp/node.log")" = 0
lancer lents-complet
verifie "K4 : complet, lent.test.mjs reçu une fois" test "$(grep -c 'tests/lent\.test\.mjs' "$tmp/node.log")" = 1
fi

if critere_actif L1; then
echo "== L1 : un test de tests/lents.txt touché ne tourne ni en --rapide ni en --plage"
recus_lent() { cat "$tmp/node.log" 2>/dev/null | grep -c 'tests/lent\.test\.mjs'; }
printf "import test from 'node:test';\ntest('lent', () => {});\n" > tests/lent.test.mjs
printf 'tests/lent.test.mjs\n' > tests/lents.txt
git add tests/lent.test.mjs tests/lents.txt && commit_essai lents
base_lents=$(git rev-parse HEAD)
avant=$(recus_lent)
echo "// touché" >> tests/lent.test.mjs
git add tests/lent.test.mjs
lancer lents-rapide --rapide
verifie "L1 --rapide : lent.test.mjs non reçu" test "$(recus_lent)" = "$avant"
verifie "L1 --rapide : annoncé sauté" contient lents-rapide "sautés : tests/lents.txt"
commit_essai lent-touche
lancer lents-plage --plage "$base_lents" HEAD
verifie "L1 --plage : lent.test.mjs non reçu" test "$(recus_lent)" = "$avant"
verifie "L1 --plage : annoncé sauté" contient lents-plage "sautés : tests/lents.txt"
fi

if critere_actif P1; then
echo "== P1 : un python qui répond à command -v mais échoue à --version est absent (registre/0040)"
# Comme l'alias du Microsoft Store : un exécutable trouvé par command -v, qui n'est pas Python.
mkdir -p "$tmp/faux-python"
for n in python python3; do
  printf '#!/bin/sh\necho "Python est introuvable (alias)" >&2\nexit 49\n' > "$tmp/faux-python/$n"
  chmod +x "$tmp/faux-python/$n"
done
verifie "P1 : le faux python répond à command -v" \
  env PATH="$tmp/faux-python:$PATH" sh -c 'command -v python >/dev/null && command -v python3 >/dev/null'
PATH="$tmp/faux-python:$PATH" "$bash_teste" ./verifier --fusion > "$tmp/faux-python.txt" 2>&1
verifie "P1 : code 1 (outil absent en CI)" test $? = 1
verifie "P1 : contrôle des fonctions Python dit absent" contient faux-python "absent en CI : contrôle des fonctions Python impossible"
verifie "P1 : lancement des tests dit absent" contient faux-python "absent en CI : lancement des tests impossible"
verifie "P1 : pas de « tests en échec »" eval '! contient faux-python "tests en échec"'
fi

if critere_actif E1; then
echo "== E1 : au-delà du budget, les étapes hors tests les plus lentes ; --mesures par étape (registre/0045)"
avant_e1=$echecs
journal="$(git rev-parse --path-format=absolute --git-common-dir)/vibe-mesures.tsv"
printf 'date\tmode\tbranche\tduree\tattente\tdelais\trejeux\n2026-12-01T10:00:00\trapide\tmain\t3\t0\t0\t0\n' > "$journal"
cp verifier "$tmp/verifier.orig"; cp .githooks/termes_interdits.py "$tmp/termes_interdits.orig"
printf 'terme-jetable\n' > "$tmp/interdits.txt"   # présente : en CI simulée, l'étape joue
sed -e 's/^BUDGET_COMMIT=[0-9]* /BUDGET_COMMIT=1 /' \
  -e "s|^LISTE_INTERDITS=.*|LISTE_INTERDITS=\"$tmp/interdits.txt\"|" "$tmp/verifier.orig" > verifier
printf 'import time\ntime.sleep(3)\n' > .githooks/termes_interdits.py   # 3 s : en tête même à la seconde près (bash 3.2)
verifie "E1 : copie de verifier, budget du commit à 1 s et liste jetable" eval \
  'grep -q "^BUDGET_COMMIT=1 " verifier && grep -qF "LISTE_INTERDITS=\"$tmp/interdits.txt\"" verifier'
git reset -q
lancer e1-lent --rapide
verifie "E1 : une seule ligne « au-delà de son budget »" test "$(grep -c 'au-delà de son budget' "$tmp/e1-lent.txt")" = 1
verifie "E1 : Termes interdits en tête des étapes hors tests les plus lentes" \
  grep -qE 'Étapes hors tests les plus lentes : Termes interdits \([0-9.]+ s\)' "$tmp/e1-lent.txt"
"$bash_teste" ./verifier --mesures > "$tmp/e1-mesures.txt" 2>&1
verifie "E1 --mesures : code 0" test $? = 0
verifie "E1 --mesures : ligne ancienne lue, 2 passages en rapide" grep -qE '^[[:space:]]*rapide : 2 passage' "$tmp/e1-mesures.txt"
verifie "E1 --mesures : ligne de l'étape Termes interdits" \
  grep -qE '^[[:space:]]+Termes interdits : 1 mesure\(s\), médiane [0-9.]+ s, maximum [0-9.]+ s' "$tmp/e1-mesures.txt"
verifie "E1 --mesures : préparation et fin mesurées" eval \
  'grep -qE "^[[:space:]]+Préparation : appels git, liste des fichiers : 1 mesure" "$tmp/e1-mesures.txt" &&
   grep -qE "^[[:space:]]+Fin : hooks actifs, pyramide : 1 mesure" "$tmp/e1-mesures.txt"'
[ "$echecs" = "$avant_e1" ] || { grep -F 'AVERT' "$tmp/e1-lent.txt"; cat "$tmp/e1-mesures.txt"; } | sed 's/^/         /'
cp "$tmp/verifier.orig" verifier; cp "$tmp/termes_interdits.orig" .githooks/termes_interdits.py
fi

echo "== Résultat : $echecs échec(s)"
[ "$echecs" -eq 0 ]
