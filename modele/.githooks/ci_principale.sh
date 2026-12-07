# Modèle vibe-coding 4.4
# Lu par pre-commit, pre-merge-commit et pre-push (source) : la branche principale, et la lecture
# de sa dernière CI terminée. Rien ne s'y lance à la lecture.
# La CI se lit par gh, donc sur GitHub seulement : ailleurs (GitLab, par exemple), avertit à chaque fusion.

PRINCIPALE=main                 # branche dont la CI doit être verte avant une fusion
PREFIXE_REPARATION=reparation/  # branches qui réparent un rouge : fusion permise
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
        echo "  Réparer d'abord, sur une branche ${PREFIXE_REPARATION}<nom>, seule fusion permise."
        return 1 ;;
      "") echo "  CI de $PRINCIPALE : aucune exécution terminée" ;;
      *) echo "  CI de $PRINCIPALE : $etat" ;;
    esac
  fi
  return 0
}
