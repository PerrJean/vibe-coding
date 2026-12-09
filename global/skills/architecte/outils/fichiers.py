"""Lecture des fichiers d'un projet, par git ou sur le disque. Module de carte.py.

    from fichiers import lister_fichiers, lire, journal_git
    lister_fichiers(racine)       ->  (fichiers en « / », triés ; "git" ou "disque" ; erreur git)
    lire(racine, "app/a.js")      ->  (contenu, taille, texte ou None, binaire)
    journal_git(racine, "2026-03-01")  ->  {chemin: {commits}} ou None

git est pris dans les seules entrées absolues de PATH, hors de la racine ; il tourne sans les
variables GIT_ héritées, avec LC_ALL=C et core.fsmonitor=false. Un fichier n'est gardé que si
son chemin réel vaut son chemin attendu sous la racine résolue : liens et jonctions écartés.
Binaire : un octet nul dans ses 8 premiers Ko.
journal_git : un seul « git log », commits depuis ce jour à minuit, heure locale, compris, sans
fusions, sans détection des renommages, chemins relatifs à la racine (même sous-dossier du
dépôt) ; None si git manque ou échoue.
"""
import os
import subprocess

TETE_BINAIRE = 8192


def dans_un_depot(racine):
    dossier = os.path.realpath(racine)
    while True:
        if os.path.exists(os.path.join(dossier, ".git")):
            return True
        parent = os.path.dirname(dossier)
        if parent == dossier:
            return False
        dossier = parent


def trouver_git(racine_reelle):
    """Rend le premier git exécutable des entrées absolues de PATH, hors de la racine, ou None :
    jamais le dossier courant, ni un git posé dans le projet."""
    exts = [e for e in os.environ.get("PATHEXT", ".EXE").split(";") if e] if os.name == "nt" \
        else [""]
    racine = os.path.normcase(racine_reelle)
    for entree in os.environ.get("PATH", "").split(os.pathsep):
        if not os.path.isabs(entree):
            continue
        for ext in exts:
            chemin = os.path.join(entree, "git" + ext)
            if not (os.path.isfile(chemin) and os.access(chemin, os.X_OK)):
                continue
            reel = os.path.normcase(os.path.realpath(chemin))
            if os.path.splitdrive(reel)[0] != os.path.splitdrive(racine)[0] \
                    or os.path.commonpath([reel, racine]) != racine:
                return chemin
    return None


def environnement_git():
    env = dict((k, v) for k, v in os.environ.items() if not k.startswith("GIT_"))
    env.update(LC_ALL="C", LANGUAGE="C")
    return env


def lancer_git(git, racine, *args):
    """Rend le résultat de subprocess.run, ou lève OSError."""
    return subprocess.run([git, "-c", "core.fsmonitor=false", "-C", racine] + list(args),
                          capture_output=True, env=environnement_git())


def lister_git(racine):
    """Rend (fichiers suivis, erreur) ; erreur : None, ou le motif d'un git en échec dans un
    dépôt (git introuvable, code non nul autre que « not a git repository »)."""
    if not dans_un_depot(racine):
        return [], None
    git = trouver_git(os.path.realpath(racine))
    if not git:
        return [], "git introuvable"
    try:
        r = lancer_git(git, racine, "ls-files", "-z")
    except OSError as erreur:
        return [], "git ne se lance pas (%s)" % erreur
    if r.returncode:
        message = r.stderr.decode("utf-8", "replace").strip()
        if "not a git repository" in message:
            return [], None
        return [], (message.splitlines() or ["code de sortie %d" % r.returncode])[0][:200]
    return [n for n in r.stdout.decode("utf-8", "replace").split("\0") if n], None


def a_sa_place(complet, attendu):
    """Vrai si le chemin réel vaut le chemin attendu sous la racine résolue : écarte liens et
    jonctions, qu'ils mènent hors de la racine ou ailleurs dedans."""
    try:
        return os.path.normcase(os.path.realpath(complet)) == os.path.normcase(attendu)
    except (OSError, ValueError):
        return False


def lister_fichiers(racine):
    """Rend (fichiers réguliers sous la racine, en « / », triés ; source ; erreur git ou None)."""
    racine_reelle = os.path.realpath(racine)
    fichiers, erreur = lister_git(racine)
    source = "git" if fichiers else "disque"
    for dossier, sous, noms in ([] if fichiers else os.walk(racine)):
        rel = os.path.relpath(dossier, racine)
        reel = racine_reelle if rel == "." else os.path.join(racine_reelle, rel)
        sous[:] = [d for d in sous if not d.startswith(".") and d != "node_modules"
                   and a_sa_place(os.path.join(dossier, d), os.path.join(reel, d))]
        prefixe = "" if rel == "." else rel.replace(os.sep, "/") + "/"
        fichiers.extend(prefixe + n for n in noms)
    garde = set()
    for rel in fichiers:
        parties = rel.split("/")
        complet = os.path.join(racine, *parties)
        if os.path.isfile(complet) and a_sa_place(complet, os.path.join(racine_reelle, *parties)):
            garde.add(rel)
    return sorted(garde), source, erreur


def lire(racine, rel):
    """Rend (contenu ou None si illisible, taille, texte ou None, binaire)."""
    complet, contenu, taille, texte = os.path.join(racine, *rel.split("/")), None, 0, None
    try:
        taille = os.path.getsize(complet)
        with open(complet, "rb") as f:
            contenu = f.read()
        texte = contenu.decode("utf-8-sig")
    except (OSError, UnicodeDecodeError):
        pass
    binaire = contenu is not None and b"\0" in contenu[:TETE_BINAIRE]
    return contenu, taille, None if binaire else texte, binaire


def journal_git(racine, depuis):
    """Rend {chemin relatif à la racine : {commits qui le touchent}} depuis le jour donné
    (AAAA-MM-JJ, minuit, heure locale, compris), ou None si git manque ou échoue."""
    git = trouver_git(os.path.realpath(racine))
    if not git:
        return None
    try:
        r = lancer_git(git, racine, "-c", "log.showSignature=false", "log",
                       "--since=%s 00:00:00" % depuis, "--no-merges", "--no-renames",
                       "--relative", "--name-only", "--format=%x01%H", "-z")
    except OSError:
        return None
    if r.returncode:
        return None
    journal, commit = {}, None
    for morceau in r.stdout.decode("utf-8", "replace").split("\0"):
        morceau = morceau.strip("\n")
        if morceau.startswith("\x01"):
            commit, _, morceau = morceau[1:].partition("\n")
        if morceau and commit:
            journal.setdefault(morceau, set()).add(commit)
    return journal
