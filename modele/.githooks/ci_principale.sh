# Modèle vibe-coding 4.4
# Lu par pre-commit, pre-merge-commit et pre-push (source) : la branche principale, la lecture
# de sa dernière CI terminée, et la reconnaissance d'une fusion de réparation. Rien ne s'y lance
# à la lecture.
# La CI se lit par gh, donc sur GitHub seulement : ailleurs (GitLab, par exemple), avertit à chaque fusion.

PRINCIPALE=main                 # branche dont la CI doit être verte avant une fusion
MOT_REPARATION=reparation       # branche dont le nom le contient : répare un rouge, fusion permise
WORKFLOW_CI=verifier.yml        # la CI qui compte

# Dernière CI terminée de la principale. Rouge : refus, code 1. Sans gh, sans réseau ou sans CI
# lisible : avertit, code 0.
ci_principale() {
  local etat
  if ! command -v gh >/dev/null; then
    echo "AVERT : gh absent, CI de $PRINCIPALE non lue. Vérifier à la main qu'elle est verte."
  elif ! etat=$(gh run list --branch "$PRINCIPALE" --workflow "$WORKFLOW_CI" --status completed \
      --limit 1 --json conclusion,databaseId -q '.[] | "\(.conclusion) \(.databaseId)"' 2>&1); then
    echo "AVERT : CI de $PRINCIPALE non lue (réseau, droits ou dépôt sans CI). Vérifier à la main."
    echo "  $etat" | head -2
  else
    case "$etat" in
      failure*|timed_out*|startup_failure*)
        echo "REFUS : la dernière CI de $PRINCIPALE est rouge ($etat, gh run view ${etat#* })."
        echo "  Réparer d'abord, sur une branche dont le nom contient « $MOT_REPARATION », seule fusion permise."
        return 1 ;;
      "") echo "  CI de $PRINCIPALE : aucune exécution terminée" ;;
      *) echo "  CI de $PRINCIPALE : $etat" ;;
    esac
  fi
  return 0
}

# Nom de branche $1 (refs/heads/, refs/remotes/ et nom du distant retirés) qui contient MOT_REPARATION.
nom_de_reparation() {
  local nom=${1#refs/heads/} r
  nom=${nom#refs/remotes/}
  for r in $(git remote); do nom=${nom#"$r"/}; done
  case $nom in *"$MOT_REPARATION"*) return 0 ;; esac
  return 1
}

# Commit $1 sur lequel pointe une branche de réparation, locale ou distante.
commit_de_reparation() {
  local c r
  c=$(git rev-parse -q --verify "$1^{commit}" 2>/dev/null) || return 1
  for r in $(git for-each-ref --points-at "$c" --format='%(refname)' refs/heads refs/remotes); do
    nom_de_reparation "$r" && return 0
  done
  return 1
}

# Fusion de réparation : l'un des arguments (branche fusionnée, nom ou commit) est une branche de
# réparation, ou une branche de réparation pointe sur son commit.
fusion_de_reparation() {
  local x
  for x in "$@"; do
    nom_de_reparation "$x" && return 0
    commit_de_reparation "$x" && return 0
  done
  return 1
}
