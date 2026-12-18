#!/usr/bin/env bash
# Teste modele/verifier (registre/0068, points 2 et 3) dans un projet jetable tiré de modele/, en CI
# simulée (CI=true). Suite de outils/tester_verifier.sh, qui dépasserait 500 lignes.
#   outils/tester_verifier_modules.sh [bash à tester] [--critere ID]...
#   (bash par défaut ; --critere I1 : mise en place et I1 seuls ; identifiant inconnu : code 2)
# Chaque critère remet le projet en état avant chaque cas (retour sur main, reset, clean).
# Le faux node note les tests reçus dans node.log : ce qui est testé, c'est le tri par ./verifier.
# I1 (critères 12 à 14), en --rapide puis en --plage : le test qui importe un module sans test à
#    son nom est joué, une fois, sans avertissement pour ce module (nom accentué compris) ; un module
#    sans rien : l'avertissement du critère 13, mot pour mot ; un test lent importeur est annoncé
#    sauté ; tests_modules.py absent, puis en erreur : échec qui nomme le fichier, jamais « aucun
#    test à lancer », sur main comme sur une branche de chantier ; Python absent hors CI :
#    avertissement outil_absent, une seule fois ; seul un .md touché : tests_modules.py n'est pas lancé.
# F1 (critère 6) : en complet, fonctions_longues.py absent ou en erreur : échec qui le nomme ; présent :
#    l'avertissement d'une fonction de plus de 80 lignes.
# S1 (critère 22) : une ligne « Prochain sujet dû » fausse : avertissement et code 0, en --fusion et en
#    complet ; en --rapide et --plage, seulement si SUJETS.md ou PASSATION.md est dans le lot ; script
#    en erreur, ou Python absent : avertissement « non contrôlé », code 0 ; les signalements du
#    script ne sont pas affichés ; gabarit sans ligne : rien. Faux script : il note ses appels.
# Code 0 si tout passe, 1 sinon. Compatible avec le bash 3.2 de macOS.
set -u
CRITERES="I1 F1 S1"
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
critere_actif() { # vrai sans --critere, ou si l'identifiant $1 est demandé
  [ -z "$criteres" ] && return 0
  case " $criteres " in *" $1 "*) return 0 ;; esac
  return 1
}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
projet=$tmp/projet
cp -R "$depot/modele" "$projet"
cd "$projet" || exit 2
mkdir -p "$tmp/bin" "$tmp/places" tests src
printf '#!/bin/sh\necho "$*" >> "%s/node.log"\n' "$tmp" > "$tmp/bin/node"
chmod +x "$tmp/bin/node"
: > "$tmp/node.log"
export PATH="$tmp/bin:$PATH" CI=true VIBE_PLACES="$tmp/places"
unset VERROU_POSTE_PLACE VERROU_POSTE_ATTENTE FAUX_PS_CODE
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) PY=python ;; *) PY=python3 ;; esac
git init -q -b main
git add -A
git -c user.name=essai -c user.email=essai -c commit.gpgsign=false commit -qm essai
"$bash_teste" -c 'echo "bash testé : $BASH_VERSION"'

echecs=0
verifie() { # message, puis la commande
  local msg=$1; shift
  if "$@"; then echo "  OK     $msg"; else echo "  ÉCHEC  $msg"; echecs=$((echecs + 1)); fi
}
commit_essai() { git -c user.name=essai -c user.email=essai -c commit.gpgsign=false commit -qm "$1"; }
code_brut=
lancer_brut() { # nom, puis les arguments de ./verifier : sortie dans $tmp/nom.txt, code dans code_brut
  local nom=$1; shift
  "$bash_teste" ./verifier "$@" > "$tmp/$nom.txt" 2>&1
  code_brut=$?
}
contient() { grep -qF -- "$2" "$tmp/$1.txt"; }
absent() { ! grep -qF -- "$2" "$tmp/$1.txt"; }
ligne_avec() { grep -F -- "$2" "$tmp/$1.txt" | grep -qF -- "$3"; }   # une même ligne porte les deux textes
recus() { grep -cF -- "$1" "$tmp/node.log" || true; }
remettre() { # projet en l'état du dernier commit, sur main
  git checkout -q -f main 2>/dev/null
  git branch -q -D chantier/essai 2>/dev/null
  git reset -q --hard HEAD
  git clean -fdq
  mkdir -p src tests   # git clean retire les dossiers vides
}
appele_avec_controle() { [ -f ps-appels ] && grep -qF -- --controle ps-appels; }
sabote() { :; }   # défini par un cas : abîme le projet juste avant ./verifier
cas() { # nom, mode (rapide | plage | fusion | complet), puis les fichiers touchés (une ligne ajoutée)
  local nom=$1 mode=$2 base f; shift 2
  remettre
  base=$(git rev-parse HEAD)
  for f in "$@"; do echo "// touché" >> "$f"; done
  [ $# -eq 0 ] || git add -- "$@"
  case $mode in
    plage) commit_essai "$nom"; sabote; lancer_brut "$nom" --plage "$base" HEAD ;;
    rapide) sabote; lancer_brut "$nom" --rapide ;;
    fusion) sabote; lancer_brut "$nom" --fusion ;;
    *) sabote; lancer_brut "$nom" ;;
  esac
}
# Python absent, comme l'alias du Microsoft Store : trouvé par command -v, il échoue à --version.
mkdir -p "$tmp/faux-python"
for n in python python3; do
  printf '#!/bin/sh\necho "Python est introuvable (alias)" >&2\nexit 49\n' > "$tmp/faux-python/$n"
  chmod +x "$tmp/faux-python/$n"
done
sans_liste_interdits() { # hors CI, la liste des termes interdits est absente : le contrôle est coupé
  sed 's|^LISTE_INTERDITS=.*|LISTE_INTERDITS=""|' verifier > "$tmp/verifier.coupe" && cp "$tmp/verifier.coupe" verifier
}
hors_ci_sans_python() { # nom, puis les arguments de ./verifier
  local nom=$1; shift
  env CI= PATH="$tmp/faux-python:$PATH" "$bash_teste" ./verifier "$@" > "$tmp/$nom.txt" 2>&1
  code_brut=$?
}

if critere_actif I1; then
echo "== I1 : tests des modules touchés, par ceux qui les importent (registre/0068, critères 12 à 14)"
printf "import test from 'node:test';\ntest('x', () => {});\nimport '../src/seul.mjs';\n" > tests/importeur.test.mjs
printf "import test from 'node:test';\ntest('x', () => {});\nimport '../src/lent.mjs';\n" > tests/importeur-lent.test.mjs
printf "import test from 'node:test';\ntest('x', () => {});\nimport '../src/café.mjs';\n" > tests/café.test.mjs
printf 'tests/importeur-lent.test.mjs\n' > tests/lents.txt
for m in seul lent rien café; do echo "export const m = 1;" > "src/$m.mjs"; done
git add -A && commit_essai "i1 : fixtures"
for mode in rapide plage; do
  avant=$(recus tests/importeur.test.mjs)
  cas "i1-importeur-$mode" $mode src/seul.mjs
  verifie "I1 --$mode, module importé : code 0" test "$code_brut" = 0
  verifie "I1 --$mode, module importé : 1 fichier de test" contient "i1-importeur-$mode" "1 fichier(s) de test"
  verifie "I1 --$mode, module importé : importeur.test.mjs reçu une fois" test "$(recus tests/importeur.test.mjs)" = "$((avant + 1))"
  verifie "I1 --$mode, module importé : aucun avertissement pour lui" absent "i1-importeur-$mode" "src/seul.mjs : aucun test"

  avant=$(recus 'café.test.mjs')
  cas "i1-accent-$mode" $mode src/café.mjs
  verifie "I1 --$mode, nom accentué : café.test.mjs reçu une fois" test "$(recus 'café.test.mjs')" = "$((avant + 1))"
  verifie "I1 --$mode, nom accentué : aucun avertissement" absent "i1-accent-$mode" "aucun test à son nom"

  cas "i1-rien-$mode" $mode src/rien.mjs
  verifie "I1 --$mode, module sans rien : code 0" test "$code_brut" = 0
  verifie "I1 --$mode, module sans rien : l'avertissement du critère 13" contient "i1-rien-$mode" \
    "  AVERT  src/rien.mjs : aucun test à son nom, ni aucun qui l'importe : rien ne le teste avant la fusion"

  avant=$(recus tests/importeur-lent.test.mjs)
  cas "i1-lent-$mode" $mode src/lent.mjs
  verifie "I1 --$mode, importeur lent : non reçu" test "$(recus tests/importeur-lent.test.mjs)" = "$avant"
  verifie "I1 --$mode, importeur lent : annoncé sauté" contient "i1-lent-$mode" "sautés : tests/lents.txt"
  verifie "I1 --$mode, importeur lent : aucun avertissement pour le module" absent "i1-lent-$mode" "src/lent.mjs : aucun test"

  for etat in absent erreur; do
    if [ $etat = absent ]; then sabote() { rm -f .githooks/tests_modules.py; }
    else sabote() { printf 'import sys\nsys.exit(3)\n' > .githooks/tests_modules.py; }; fi
    cas "i1-$etat-$mode" $mode src/rien.mjs
    verifie "I1 --$mode, tests_modules.py $etat : code 1" test "$code_brut" = 1
    verifie "I1 --$mode, tests_modules.py $etat : l'échec nomme le fichier" ligne_avec "i1-$etat-$mode" "ÉCHEC" tests_modules.py
    verifie "I1 --$mode, tests_modules.py $etat : jamais « aucun test à lancer »" absent "i1-$etat-$mode" "aucun test à lancer"
  done

  sabote() { printf 'open("tm-lance", "a").close()\n' > .githooks/tests_modules.py; }
  cas "i1-md-$mode" $mode SPEC.md
  verifie "I1 --$mode, seul un .md touché : tests_modules.py non lancé" test ! -e tm-lance
  cas "i1-source-$mode" $mode src/rien.mjs
  verifie "I1 --$mode, un module touché : tests_modules.py lancé" test -e tm-lance
  sabote() { :; }
done
for etat in absent erreur; do   # sur une branche de chantier, les tests ne bloquent pas : l'outil cassé, si
  if [ $etat = absent ]; then sabote() { rm -f .githooks/tests_modules.py; }
  else sabote() { printf 'import sys\nsys.exit(3)\n' > .githooks/tests_modules.py; }; fi
  remettre; git checkout -q -b chantier/essai
  cas "i1-chantier-$etat" rapide src/rien.mjs
  verifie "I1 branche de chantier, tests_modules.py $etat : code 1" test "$code_brut" = 1
  verifie "I1 branche de chantier, tests_modules.py $etat : l'échec nomme le fichier" ligne_avec "i1-chantier-$etat" "ÉCHEC" tests_modules.py
  verifie "I1 branche de chantier, tests_modules.py $etat : jamais « aucun test à lancer »" absent "i1-chantier-$etat" "aucun test à lancer"
done
sabote() { :; }
remettre; sans_liste_interdits
echo "// touché" >> src/seul.mjs; git add src/seul.mjs
hors_ci_sans_python i1-python-absent --rapide
verifie "I1 Python absent hors CI : code 0" test "$code_brut" = 0
verifie "I1 Python absent hors CI : un seul avertissement outil_absent" \
  test "$(grep -c 'AVERT  .*absent' "$tmp/i1-python-absent.txt" || true)" = 1
remettre
fi

if critere_actif F1; then
echo "== F1 : contrôle des fonctions Python, en complet (registre/0068, critère 6)"
sabote() { rm -f .githooks/fonctions_longues.py; }
cas f1-absent complet
verifie "F1 fonctions_longues.py absent : code 1" test "$code_brut" = 1
verifie "F1 fonctions_longues.py absent : l'échec le nomme" ligne_avec f1-absent "ÉCHEC" fonctions_longues.py
sabote() { printf 'import sys\nsys.exit(3)\n' > .githooks/fonctions_longues.py; }
cas f1-erreur complet
verifie "F1 fonctions_longues.py en erreur : code 1" test "$code_brut" = 1
verifie "F1 fonctions_longues.py en erreur : l'échec le nomme" ligne_avec f1-erreur "ÉCHEC" fonctions_longues.py
sabote() { { echo "def f():"; i=1; while [ $i -lt 90 ]; do echo "    x = $i"; i=$((i + 1)); done; } > src/long.py; git add src/long.py; }
cas f1-present complet
verifie "F1 fonctions_longues.py présent : code 0" test "$code_brut" = 0
verifie "F1 fonctions_longues.py présent : l'avertissement de la fonction de 90 lignes" \
  ligne_avec f1-present "AVERT" "src/long.py:1 f : 90 lignes"
sabote() { :; }
remettre
fi

if critere_actif S1; then
echo "== S1 : ligne « Prochain sujet dû » de PASSATION.md (registre/0068, critère 22)"
cas s1-gabarit fusion
verifie "S1 gabarit sans ligne : code 0" test "$code_brut" = 0
verifie "S1 gabarit sans ligne : aucun AVERT sur les sujets" eval '! ligne_avec s1-gabarit AVERT sujet'
verifie "S1 gabarit sans ligne : aucun « non contrôlé »" absent s1-gabarit "non contrôlé"
# Faux script : il note ses appels, parle sur la sortie d'erreur, rend le code de FAUX_PS_CODE ;
# avec FAUX_PS_MUET, il n'écrit pas sa phrase.
cat > outils/prochain_sujet.py <<'E'
import os, sys
open("ps-appels", "a").write(" ".join(sys.argv[1:]) + "\n")
sys.stderr.write("signalement du critère 20\n")
code = int(os.environ.get("FAUX_PS_CODE", "0"))
sys.stdout.reconfigure(encoding="utf-8")   # lancé par python -I, qui ignore PYTHONIOENCODING
if code == 1 and not os.environ.get("FAUX_PS_MUET"):
    print("La ligne de PASSATION.md est fausse : elle dit « besoin », SUJETS.md donne « juste »")
sys.exit(code)
E
printf '# Passation\n\nProchain sujet dû : besoin, butoir SPEC validée\n' > PASSATION.md
mkdir -p src; echo "export const x = 1;" > src/x.mjs
git add -A && commit_essai "s1 : faux script, ligne fausse"
for mode in fusion complet; do
  export FAUX_PS_CODE=1
  cas "s1-$mode" $mode
  verifie "S1 $mode, ligne fausse : code 0" test "$code_brut" = 0
  verifie "S1 $mode, ligne fausse : AVERT avec la phrase" ligne_avec "s1-$mode" "AVERT" "SUJETS.md donne « juste »"
  verifie "S1 $mode, ligne fausse : jamais un échec" absent "s1-$mode" "ÉCHEC"
  verifie "S1 $mode, ligne fausse : appelé avec --controle" appele_avec_controle
  verifie "S1 $mode, ligne fausse : signalements du script non affichés" absent "s1-$mode" "signalement du critère 20"
done
export FAUX_PS_CODE=2
cas s1-erreur fusion
verifie "S1 script en erreur : code 0" test "$code_brut" = 0
verifie "S1 script en erreur : AVERT « non contrôlé »" ligne_avec s1-erreur "AVERT" "non contrôlé"
verifie "S1 script en erreur : jamais un échec" absent s1-erreur "ÉCHEC"
export FAUX_PS_CODE=1 FAUX_PS_MUET=1   # plantage : code 1, rien sur la sortie
cas s1-muet fusion
verifie "S1 script qui plante, code 1 sans phrase : AVERT « non contrôlé »" ligne_avec s1-muet "AVERT" "non contrôlé"
unset FAUX_PS_MUET
cas s1-rapide-passation rapide PASSATION.md
verifie "S1 --rapide, PASSATION.md indexé : AVERT avec la phrase" ligne_avec s1-rapide-passation "AVERT" "SUJETS.md donne « juste »"
cas s1-rapide-sujets rapide SUJETS.md
verifie "S1 --rapide, SUJETS.md indexé : AVERT avec la phrase" ligne_avec s1-rapide-sujets "AVERT" "SUJETS.md donne « juste »"
cas s1-rapide-source rapide src/x.mjs
verifie "S1 --rapide, ni l'un ni l'autre indexé : script non appelé" test ! -e ps-appels
verifie "S1 --rapide, ni l'un ni l'autre indexé : aucun AVERT sur les sujets" absent s1-rapide-source "donne « juste »"
cas s1-rapide-rien rapide
verifie "S1 --rapide, rien d'indexé : script non appelé" test ! -e ps-appels
cas s1-plage-passation plage PASSATION.md
verifie "S1 --plage, PASSATION.md dans le lot : AVERT avec la phrase" ligne_avec s1-plage-passation "AVERT" "SUJETS.md donne « juste »"
cas s1-plage-source plage src/x.mjs
verifie "S1 --plage, ni l'un ni l'autre dans le lot : script non appelé" test ! -e ps-appels
remettre; export FAUX_PS_CODE=1; sans_liste_interdits
echo "// touché" >> PASSATION.md; git add PASSATION.md
hors_ci_sans_python s1-python-absent --rapide
verifie "S1 Python absent : code 0" test "$code_brut" = 0
verifie "S1 Python absent : AVERT « non contrôlé »" ligne_avec s1-python-absent "AVERT" "non contrôlé"
verifie "S1 Python absent : script non appelé" test ! -e ps-appels
remettre; unset FAUX_PS_CODE
fi

echo "== Résultat : $echecs échec(s)"
[ "$echecs" -eq 0 ]
