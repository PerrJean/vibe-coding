"""maj-main : hook SessionStart (startup|resume) de Claude Code.

Deux dépôts au plus : celui qui porte ce hook (chemin réel du fichier, jonction ou
lien suivi) et celui du dossier de la session. Pour chacun, le dossier principal
(premier de git worktree list), jamais un worktree :
- git fetch de la branche principale sur origin, délai court ;
- en retard, sur la branche principale, sans modification suivie, sans opération
  en cours, sans commit local d'avance, et vibe.majauto différent de false :
  git merge --ff-only, puis une ligne au contexte et à l'écran ;
- en retard sinon : une ligne au contexte, « main local en retard de N commits ».
Hors ligne ou en erreur : rien de bloquant. Sort toujours en 0.
"""
import concurrent.futures
import datetime
import json
import os
import subprocess
import sys

DELAI_FETCH = 6  # secondes ; les fetchs des deux dépôts tournent en parallèle
DELAI_GIT = 20  # secondes, pour la fusion en avance rapide
JOURNAL = os.path.join(os.path.expanduser("~"), ".cache", "maj-main", "erreurs.log")
EN_COURS = ("MERGE_HEAD", "rebase-merge", "rebase-apply", "CHERRY_PICK_HEAD",
            "REVERT_HEAD", "BISECT_LOG")
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never", LC_ALL="C")
SANS_FENETRE = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def journaliser(erreur):
    try:
        os.makedirs(os.path.dirname(JOURNAL), exist_ok=True)
        with open(JOURNAL, "a", encoding="utf-8", newline="\r\n") as f:
            f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {erreur}\n")
    except Exception:
        pass


def git(dossier, *args, delai=DELAI_GIT):
    """Rend (code, sortie). Code None si git manque ou dépasse le délai."""
    try:
        r = subprocess.run(["git", "-C", dossier, *args], capture_output=True, env=ENV,
                           timeout=delai, stdin=subprocess.DEVNULL, creationflags=SANS_FENETRE)
    except (OSError, subprocess.TimeoutExpired):
        return None, ""
    return r.returncode, r.stdout.decode("utf-8", "replace").strip()


def dossier_principal(dossier):
    """Le dossier principal du dépôt qui contient dossier, ou None."""
    if not dossier or not os.path.isdir(dossier):
        return None
    code, sortie = git(dossier, "worktree", "list", "--porcelain")
    if code != 0 or not sortie:
        return None
    bloc = sortie.split("\n\n")[0].splitlines()
    if "bare" in bloc or not bloc[0].startswith("worktree "):
        return None
    return os.path.normcase(os.path.realpath(bloc[0][len("worktree "):]))


def branche_principale(depot):
    code, sortie = git(depot, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if code == 0 and sortie.startswith("origin/"):
        return sortie[len("origin/"):]
    for nom in ("main", "master"):
        if git(depot, "rev-parse", "--verify", "--quiet", f"refs/heads/{nom}")[0] == 0:
            return nom
    return None


def compter(depot, plage):
    code, sortie = git(depot, "rev-list", "--count", plage)
    return int(sortie) if code == 0 and sortie.isdigit() else None


def obstacle(depot, branche, avance):
    """Ce qui empêche l'avance rapide, ou None."""
    if git(depot, "config", "--type=bool", "--get", "vibe.majauto")[1] == "false":
        return "vibe.majauto à false"
    code, courante = git(depot, "symbolic-ref", "--quiet", "--short", "HEAD")
    if code != 0 or courante != branche:
        return f"dossier principal sur {courante or 'une tête détachée'}"
    code, dossier_git = git(depot, "rev-parse", "--absolute-git-dir")
    if code != 0 or any(os.path.exists(os.path.join(dossier_git, n)) for n in EN_COURS):
        return "opération git en cours"
    code, modifs = git(depot, "status", "--porcelain", "--untracked-files=no")
    if code != 0 or modifs:
        return "modifications non committées"
    if avance:
        return f"{avance} commit(s) local(aux) non envoyé(s)"
    return None


def examiner(depot, fetch_ok):
    """Rend (ligne de contexte, ligne d'écran), ou (None, None) si rien à dire."""
    branche = branche_principale(depot)
    if not branche or git(depot, "rev-parse", "--verify", "--quiet",
                          f"refs/remotes/origin/{branche}")[0] != 0:
        return None, None
    retard = compter(depot, f"{branche}..origin/{branche}")
    avance = compter(depot, f"origin/{branche}..{branche}") or 0
    if not retard:
        return None, None
    hors_ligne = "" if fetch_ok else " (fetch impossible : état d'origin au dernier fetch)"
    raison = obstacle(depot, branche, avance)
    if raison is None:
        code, _ = git(depot, "merge", "--ff-only", "--quiet", f"origin/{branche}")
        if code == 0:
            ligne = (f"maj-main : {depot}, {branche} avancé de {retard} commit(s) "
                     f"jusqu'à origin/{branche}{hors_ligne}.")
            return ligne, ligne
        raison = "avance rapide refusée par git"
    ligne = (f"maj-main : {depot}, {branche} local en retard de {retard} commit(s) sur "
             f"origin/{branche}{hors_ligne}, non mis à jour ({raison}). Son dernier commit "
             f"n'est pas l'état du dépôt : lire origin/{branche}, et un worktree se crée "
             f"depuis origin/{branche}.")
    return ligne, ligne


def fetch(depot):
    branche = branche_principale(depot)
    if not branche:
        return False
    # Sans tube : à l'arrêt de git sur délai, git-remote-* garderait le tube ouvert et ferait attendre.
    try:
        r = subprocess.run(["git", "-C", depot, "fetch", "--quiet", "--no-tags", "origin", branche],
                           stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, env=ENV, timeout=DELAI_FETCH,
                           creationflags=SANS_FENETRE)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return r.returncode == 0


def main():
    try:
        entree = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    except ValueError:
        entree = {}
    candidats = (os.path.dirname(os.path.realpath(__file__)), str(entree.get("cwd") or ""))
    depots = []
    for c in candidats:
        d = dossier_principal(c)
        if d and d not in depots and git(d, "remote", "get-url", "origin")[0] == 0:
            depots.append(d)
    if not depots:
        return
    with concurrent.futures.ThreadPoolExecutor(len(depots)) as pool:
        fetchs = list(pool.map(fetch, depots))
    contexte, ecran = [], []
    for depot, fetch_ok in zip(depots, fetchs):
        ligne, message = examiner(depot, fetch_ok)
        if ligne:
            contexte.append(ligne)
            ecran.append(message)
    if contexte:
        sortie = {"hookSpecificOutput": {"hookEventName": "SessionStart",
                                         "additionalContext": "\n".join(contexte)},
                  "systemMessage": "\n".join(ecran)}
        sys.stdout.buffer.write(json.dumps(sortie, ensure_ascii=False).encode("utf-8"))


if __name__ == "__main__":
    try:
        main()
    except Exception as erreur:
        journaliser(erreur)
    sys.exit(0)
