#!/usr/bin/env bash
# Teste global/installer.sh (macOS, Linux, WSL) dans un HOME jetable, jamais dans le vrai ~/.claude.
#   outils/tester_installateur.sh [--critere ID]...
#   (aucune section ne porte d'identifiant de critère : tout --critere est inconnu, code 2)
# Contrôles : bit exécutable sur le disque ; la simulation n'écrit rien ; skills et hooks sont des
# liens vers le dépôt ; les hooks sont déclarés avec python3 et se lancent ; un deuxième passage
# ne change rien ; le contrôle de dérive (skill verification-prealable) retrouve le dépôt depuis le
# lien de la skill, et chaque fichier de modele/ porte la version du CHANGELOG ; un CLAUDE.md
# existant auquel manque une règle commune : l'installateur la nomme sans toucher au fichier.
# Lancé en entier hors CI et sans place tenue, le banc se relance sous le verrou du poste.
# Code 0 si tout passe, 1 sinon. Compatible avec le bash 3.2 de macOS.
set -u
depot=$(cd "$(dirname "$0")/.." && pwd)
for a in ${1+"$@"}; do   # ${1+...} : "$@" vide sous set -u, bash 3.2
  case $a in
    --critere) ;;
    *) echo "critère inconnu : $a (ce banc n'en nomme aucun)"; exit 2 ;;
  esac
done
[ $# = 0 ] || { echo "--critere attend un identifiant (ce banc n'en nomme aucun)"; exit 2; }
if [ -z "${CI:-}${VERROU_POSTE_PLACE:-}" ]; then
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) py=python ;; *) py=python3 ;; esac
  exec "$py" "$depot/modele/.githooks/verrou_poste.py" --mode banc -- "$BASH" "$0"
fi
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp/home"
mkdir -p "$HOME"
claude=$HOME/.claude
echecs=0
verifie() { # message, puis la commande
  local msg=$1; shift
  if "$@"; then echo "  OK     $msg"; else echo "  ÉCHEC  $msg"; echecs=$((echecs + 1)); fi
}
installer() { "$depot/global/installer.sh" "$@" > "$tmp/sortie.txt" 2>&1; }

echo "== Bit exécutable"
executables_sans_x() { # fichiers en 100755 dans l'index, sans bit x sur le disque
  git -C "$depot" ls-files -s | awk '$1 == "100755" { sub(/^[^\t]*\t/, ""); print }' |
    while IFS= read -r f; do [ -x "$depot/$f" ] || echo "$f"; done
}
verifie "installer.sh en 100755" test "$(git -C "$depot" ls-files -s global/installer.sh | cut -c1-6)" = 100755
verifie "fichiers 100755 exécutables sur le disque" test -z "$(executables_sans_x)"

echo "== Simulation"
verifie "code 0" installer --simulation
verifie "rien d'écrit dans HOME" test ! -e "$claude"

echo "== Installation"
verifie "code 0" installer
lien_vers() { [ -L "$1" ] && [ "$(readlink "$1")" = "$2" ]; }
for s in "$depot"/global/skills/*/; do
  nom=$(basename "$s")
  verifie "lien skills/$nom" lien_vers "$claude/skills/$nom" "$depot/global/skills/$nom"
done
verifie "lien hooks" lien_vers "$claude/hooks" "$depot/global/hooks"
verifie "CLAUDE.md copié" test -f "$claude/CLAUDE.md"
verifie "3 hooks déclarés avec python3" test "$(grep -c '"python3 -I -S ' "$claude/settings.json")" = 3
verifie "aucun hook déclaré avec python" test "$(grep -c '"python -I' "$claude/settings.json")" = 0

echo "== Hooks garde-diff, lancés comme l'agent les lance"
cache=$HOME/.cache/garde-diff
echo bonjour > "$tmp/essai.txt"
appel="{\"tool_name\":\"Write\",\"tool_use_id\":\"essai1\",\"tool_input\":{\"file_path\":\"$tmp/essai.txt\"}}"
printf '%s' "$appel" | python3 -I -S "$claude/hooks/garde-diff-avant.py"
verifie "avant : copie posée" test -f "$cache/essai1_essai.txt.orig"
echo bonsoir >> "$tmp/essai.txt"
printf '%s' "$appel" | python3 -I -S "$claude/hooks/garde-diff-apres.py"
verifie "après : copie retirée" test ! -e "$cache/essai1_essai.txt.orig"
verifie "aucune erreur journalisée" test ! -e "$cache/erreurs.log"

echo "== Deuxième passage"
verifie "code 0" installer
verifie "rien de relié, sauvegardé ni installé" test -z "$(grep -E '^(Lien|Sauvegarde|CLAUDE.md installé)' "$tmp/sortie.txt")"
verifie "hooks déjà déclarés" grep -q 'Hooks déjà déclarés' "$tmp/sortie.txt"

echo "== Contrôle de dérive"
lien=$(readlink "$claude/skills/verification-prealable")
verifie "dépôt trois niveaux au-dessus du lien de la skill" test "$(cd "$lien/../../.." && pwd)" = "$depot"
version=$(grep -m1 -E '^## [0-9]' "$depot/CHANGELOG.md" | sed -E 's/^## ([0-9.]+).*/\1/')
sans_tampon=$(git -C "$depot" ls-files modele/ | while IFS= read -r f; do
  case $f in (*.json) continue ;; esac  # un .json n'admet aucun commentaire : jamais estampillé
  head -5 "$depot/$f" | grep -qE "^(# )?Modèle vibe-coding $version\$" || echo "$f"
done)
verifie "fichiers de modele/ estampillés $version" test -z "$sans_tampon"
[ -z "$sans_tampon" ] || printf '         %s\n' $sans_tampon

echo "== Règles du poste"
debut_regle='- Tout refus de hook se corrige'
fin_regle='même sur demande'
grep -v -e "^$debut_regle" "$depot/global/CLAUDE.md" > "$claude/CLAUDE.md"
cp "$claude/CLAUDE.md" "$tmp/poste.md"
nommee() { grep -qF -e "$fin_regle" "$tmp/sortie.txt"; }
intact() { cmp -s "$claude/CLAUDE.md" "$tmp/poste.md"; }
verifie "simulation : code 0" installer --simulation
verifie "simulation : la règle retirée est nommée" nommee
verifie "simulation : CLAUDE.md intact" intact
verifie "simulation : aucune note écrite" test ! -e "$claude/regles-communes.json"
verifie "code 0" installer
verifie "la règle retirée est nommée" nommee
verifie "une absente comptée" grep -qF '1 absente(s).' "$tmp/sortie.txt"
verifie "CLAUDE.md intact" intact
# L'identifiant : début de l'empreinte de la règle retirée.
ident=$(python3 -B -c 'import sys
sys.path.insert(0, sys.argv[1])
import regles_poste as r
texte = open(sys.argv[1] + "/CLAUDE.md", encoding="utf-8-sig").read()
for _, t in r.lire_regles(texte, exclues=("Environnement",)):
    if "Tout refus de hook" in t:
        print(r.empreinte(t)[:6])' "$depot/global")
verifie "identifiant de la règle retirée trouvé" test -n "$ident"
ecarter() { python3 -B "$depot/global/regles_poste.py" --poste "$claude" --ecartee "$ident" > "$tmp/sortie.txt" 2>&1; }
verifie "--ecartee : code 0" ecarter
verifie "CLAUDE.md intact après le tri" intact
verifie "après le tri : code 0" installer
verifie "après le tri : une écartée, aucune absente" grep -qF '1 écartée(s), 0 absente(s).' "$tmp/sortie.txt"
pas_nommee() { ! nommee; }
verifie "après le tri : la règle n'est plus listée" pas_nommee
echo 'pas du json' > "$claude/regles-communes.json"
cp "$claude/regles-communes.json" "$tmp/notes.json"
skill=$(basename "$(ls -d "$depot"/global/skills/*/ | head -1)")
rm "$claude/skills/$skill" "$claude/hooks"
verifie "notes cassées : code 0" installer
verifie "notes cassées : l'échec s'affiche" grep -qF 'regles-communes.json' "$tmp/sortie.txt"
verifie "notes cassées : lien skills/$skill posé" lien_vers "$claude/skills/$skill" "$depot/global/skills/$skill"
verifie "notes cassées : lien hooks posé" lien_vers "$claude/hooks" "$depot/global/hooks"
verifie "notes cassées : fichier non écrasé" cmp -s "$claude/regles-communes.json" "$tmp/notes.json"
verifie "notes cassées : CLAUDE.md intact" intact

echo "== Résultat : $echecs échec(s)"
[ "$echecs" -eq 0 ]
