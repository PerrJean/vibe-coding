#!/usr/bin/env bash
# Teste modele/verifier dans un projet jetable tiré de modele/, en CI simulée (CI=true).
#   outils/tester_verifier.sh [bash à tester]   (défaut : bash ; sous macOS, /bin/bash est le 3.2)
# Contrôles, pour chaque mode (complet, fusion, rapide, rapide sans fichier indexé) : code 0 ;
# le test ordinaire tourne ; le test nommé dans tests/locaux.txt, qui échouerait, est sauté ;
# celui de tests/pixels.txt, qui échoue, avertit en CI et échoue hors CI. Puis des défauts posés
# exprès, que ./verifier doit refuser. Enfin --plage BASE TIP : code 0, seuls les tests des
# modules touchés entre BASE et TIP.
# Code 0 si tout passe, 1 sinon. Compatible avec le bash 3.2 de macOS.
set -u
bash_teste=${1:-bash}
depot=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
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

echo "== Résultat : $echecs échec(s)"
[ "$echecs" -eq 0 ]
