# Modèle vibe-coding 4.8
# Lu par pre-commit, pre-merge-commit et pre-push (source) : la branche principale, la lecture
# de sa dernière CI terminée, la reconnaissance d'une fusion de réparation, et le jugement d'une
# fusion dans la principale par la CI du commit fusionné. Rien ne s'y lance à la lecture.
# La CI se lit par gh, donc sur GitHub seulement : ailleurs (GitLab, par exemple), chaque fusion
# dans la principale avertit et joue ./verifier --fusion sur le poste.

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

# Dernière CI (WORKFLOW_CI) du commit $1. Code 0 : verte. Code 1 : rouge, en cours ou absente,
# refus. Code 2 : non lue (gh absent, réseau, sortie inattendue), avertit.
ci_commit_fusionne() {
  local etat statut conclusion id court=${1:0:7}
  if ! command -v gh >/dev/null; then
    echo "AVERT : gh absent, CI du commit fusionné ($court) non lue."
    return 2
  fi
  if ! etat=$(gh run list --commit "$1" --workflow "$WORKFLOW_CI" --limit 1 \
      --json status,conclusion,databaseId -q '.[] | "\(.status) \(.conclusion) \(.databaseId)"' 2>&1); then
    echo "AVERT : CI du commit fusionné ($court) non lue (réseau, droits ou dépôt sans CI)."
    echo "  $etat" | head -2
    return 2
  fi
  if [ -z "$etat" ]; then
    echo "REFUS : aucune CI ($WORKFLOW_CI) du commit fusionné ($court)."
    echo "  Pousser la branche, attendre la CI de la branche, puis refaire la fusion."
    return 1
  fi
  # « statut conclusion id » ; conclusion vide tant que la CI tourne (« in_progress  132 »).
  statut=${etat%% *}; conclusion=${etat#"$statut"}; conclusion=${conclusion# }
  id=${conclusion#*' '}; conclusion=${conclusion%%' '*}
  case $id in ""|*[!0-9]*) statut=illisible ;; esac
  case "$statut:$conclusion" in
    completed:success)
      echo "  CI du commit fusionné : success $id"
      return 0 ;;
    completed:failure|completed:timed_out|completed:startup_failure|completed:cancelled)
      echo "REFUS : la CI du commit fusionné ($court) est rouge ($conclusion, gh run view $id)."
      echo "  Réparer sur la branche, attendre sa CI verte, puis refaire la fusion."
      return 1 ;;
    queued:|in_progress:|waiting:|requested:|pending:)
      echo "REFUS : CI du commit fusionné ($court) en cours (gh run view $id) : attendre la CI de la branche,"
      echo "  puis refaire la fusion."
      return 1 ;;
  esac
  echo "AVERT : CI du commit fusionné ($court) illisible : $etat" | head -2
  return 2
}

# L'arbre de l'index, qui sera committé, est celui de l'un des commits $@ : sa CI l'a jugé. Arbre
# illisible : non jugé.
arbre_deja_juge() {
  local arbre c
  arbre=$(git write-tree 2>/dev/null) || return 1
  for c in "$@"; do
    [ "$(git rev-parse -q --verify "$c^{tree}")" = "$arbre" ] && return 0
  done
  return 1
}

# ./verifier --fusion lit le disque, le commit prend l'index : refus si un fichier suivi diffère de
# l'un à l'autre. Un fichier ni suivi ni ignoré avertit : il peut cacher un oubli.
disque_a_jour() {
  local ecarts neufs
  ecarts=$(git diff --name-only 2>/dev/null) || ecarts="(état illisible, voir git status)"
  neufs=$(git ls-files --others --exclude-standard | head -5)
  [ -n "$neufs" ] && echo "AVERT : fichiers ni suivis ni ignorés, lus par les tests, absents du commit :" &&
    printf '%s\n' "$neufs" | sed 's/^/  /'
  [ -z "$ecarts" ] && return 0
  echo "REFUS : le disque diffère de l'index, les tests jugeraient un autre contenu que le commit :"
  printf '%s\n' "$ecarts" | head -5 | sed 's/^/  /'
  return 1
}

# ./verifier --fusion sur le poste, sous le verrou, sur le contenu exact du commit à venir : l'index
# et le disque se relisent après, car git relit l'index quand le crochet rend la main.
juger_sur_le_poste() {
  local arbre
  disque_a_jour && arbre=$(git write-tree) || return 1
  bash ./verifier --fusion </dev/null || return
  disque_a_jour || return 1
  [ "$(git write-tree 2>/dev/null)" = "$arbre" ] && return 0
  echo "REFUS : l'index a changé pendant la vérification, le commit prendrait un contenu non jugé."
  return 1
}

# Dit après tout refus de fusion_principale, seul endroit : la fusion reste ouverte, et l'abandonner
# efface ce qu'une autre session a ajouté à l'index entre-temps.
conseil_abandon() {
  echo "  Avant git merge --abort : lire git status. Tout fichier étranger à la fusion, neuf ou modifié, se"
  echo "  garde par git restore --staged <fichier> ; sinon l'abandon l'efface. Refaire la fusion une fois"
  echo "  les fichiers suivis committés ou mis à l'abri par leur session, sans rien changer ici entre-temps."
}

# Fusion dans la principale des commits nommés en arguments (branche, sha, MERGE_HEAD ; ceux que
# HEAD contient déjà sont ignorés). Pour chacun : fichiers de la plage fusionnée, sans tests
# (./verifier --plage, TIP n'est pas HEAD), puis sa dernière CI. Rouge, en cours ou absente :
# refus. Verte, et la fusion a l'arbre de ce commit : code 0, aucun test. Verte, mais la principale
# a avancé (arbre différent), CI non lue ou commit introuvable : ./verifier --fusion décide, sur le
# poste, sous le verrou (registre/0071 du dépôt du modèle).
fusion_principale() {
  juger_fusion "$@" && return 0
  conseil_abandon
  return 1
}
juger_fusion() {
  local x c base commits= non_lue=0
  for x in "$@"; do
    c=$(git rev-parse -q --verify "$x^{commit}" 2>/dev/null) || continue
    git merge-base --is-ancestor "$c" HEAD 2>/dev/null && continue
    case " $commits " in *" $c "*) continue ;; esac
    commits="$commits $c"
  done
  if [ -z "$commits" ]; then
    echo "AVERT : commit fusionné introuvable, CI non lue."
    non_lue=1
  fi
  for c in $commits; do
    base=$(git merge-base HEAD "$c" 2>/dev/null) || base=$(git hash-object -t tree --stdin </dev/null)
    echo "== Fusion dans $PRINCIPALE : plage ${base:0:7}..${c:0:7}, fichiers sans tests"
    bash ./verifier --plage "$base" "$c" </dev/null || return 1
  done
  for c in $commits; do
    ci_commit_fusionne "$c"
    case $? in 0) ;; 2) non_lue=1 ;; *) return 1 ;; esac
  done
  if [ "$non_lue" = 1 ]; then
    echo "AVERT : ./verifier --fusion sur le poste, à la place de la CI du commit fusionné."
  elif arbre_deja_juge $commits; then
    return 0
  else
    echo "== Le résultat de la fusion n'est pas ce que la CI a jugé (arbre différent) : ./verifier --fusion sur le poste."
  fi
  juger_sur_le_poste
}
