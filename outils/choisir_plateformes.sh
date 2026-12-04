#!/usr/bin/env bash
# Choisit les systèmes de la CI du dépôt : Ubuntu toujours, macOS seulement quand l'envoi
# touche un dossier de scripts. Un texte seul (registre, guide, CHANGELOG) ne peut pas casser
# le bash 3.2 de macOS, et une machine macOS peut attendre longtemps chez GitHub.
# Entrées (variables) : EVENEMENT (push, pull_request, workflow_dispatch), AVANT (commit
# d'avant l'envoi), BASE (base d'une pull request). Sortie : la ligne os=<liste JSON>, ajoutée
# à $GITHUB_OUTPUT s'il existe, et écrite sur la sortie standard.
# Dans le doute (base introuvable, lancement à la main), macOS est joué.

set -u
DOSSIERS_SCRIPTS='^(modele|global|outils|\.github|\.githooks)/'
ZERO=0000000000000000000000000000000000000000

case "${EVENEMENT:-}" in
  pull_request) base="${BASE:-}" ;;
  push) base="${AVANT:-}" ;;
  *) base="" ;;
esac

# Branche nouvelle : AVANT vaut zéro ; on compare au point de départ depuis main.
if [ "$base" = "$ZERO" ] || { [ -n "$base" ] && ! git cat-file -e "$base^{commit}" 2>/dev/null; }; then
  base=$(git merge-base origin/main HEAD 2>/dev/null || true)
  # Sur main elle-même (envoi forcé), ce point de départ est HEAD : rien à comparer.
  if [ "$base" = "$(git rev-parse HEAD)" ]; then base=""; fi
fi

if [ "${EVENEMENT:-}" = workflow_dispatch ] || [ -z "$base" ]; then
  raison="base inconnue ou lancement à la main"
  mac=oui
elif ! fichiers=$(git diff --name-only "$base" HEAD); then
  raison="différence illisible depuis ${base:0:7}"
  mac=oui
elif printf '%s\n' "$fichiers" | grep -qE "$DOSSIERS_SCRIPTS"; then
  raison="scripts modifiés depuis ${base:0:7}"
  mac=oui
else
  raison="aucun script modifié depuis ${base:0:7}"
  mac=non
fi

if [ "$mac" = oui ]; then os='["ubuntu-latest","macos-latest"]'; else os='["ubuntu-latest"]'; fi
echo "macOS : $mac ($raison)" >&2
echo "os=$os"
if [ -n "${GITHUB_OUTPUT:-}" ]; then echo "os=$os" >> "$GITHUB_OUTPUT"; fi
