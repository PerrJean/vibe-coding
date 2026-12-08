# Modèle vibe-coding 4.5
"""Refuse les termes interdits, lus dans une liste hors du dépôt.

    <python> .githooks/termes_interdits.py <liste> --index [--auteur]
    <python> .githooks/termes_interdits.py <liste> --disque
    <python> .githooks/termes_interdits.py <liste> --plage BASE TIP [--auteur]

La liste est hors du dépôt : la publier publierait ce qu'elle protège. Un terme
par ligne (nom d'employeur, de client, de projet interne...), # pour un
commentaire, comparé sans casse et en mot entier. Liste absente ou vide : refus,
le contrôle ne se tait jamais. Les messages nomment les fichiers, jamais les termes.

--index : le contenu indexé, celui qui entre dans le dépôt (pre-commit).
--disque : les fichiers suivis, tels qu'ils sont sur le disque.
--plage BASE TIP : les fichiers ajoutés, modifiés ou changés de type entre BASE et TIP, lus dans
TIP, et ceux de chaque commit de BASE..TIP, lus à ce commit, une fusion contre son premier parent
(pre-push). TIP est un commit ; BASE, un commit ou un arbre : avec l'arbre vide (branche sans base
commune), les commits de la plage sont tous ceux de TIP. git les reçoit après --end-of-options
(git 2.24 et suivants).
--auteur : refuse aussi une identité dont le nom ou l'adresse contient un terme : l'auteur du
commit à venir, ou l'auteur et le validateur de chaque commit de la plage (--plage).
Les chemins sont lus dans git, jamais reçus en argument. Un échec de git refuse :
aucun fichier n'est sauté en silence.
"""
import re
import subprocess
import sys
from pathlib import Path


def git(*args):
    fini = subprocess.run(["git", *args], capture_output=True)
    if fini.returncode != 0:
        raise RuntimeError(f"git {args[0]} en échec (code {fini.returncode})")
    return fini.stdout


def fin_options():
    """--end-of-options si git le connaît (2.24 et suivants), sinon rien."""
    version = re.search(rb"(\d+)\.(\d+)", git("version"))
    if version and (int(version[1]), int(version[2])) >= (2, 24):
        return ["--end-of-options"]
    return []


def objet(nom, genre):
    """Sha de l'objet nommé, du genre donné (commit, tree), ou RuntimeError.
    Un nom d'option n'est jamais passé à git."""
    if nom.startswith("-"):
        raise RuntimeError(f"{genre} invalide : {nom}")
    return git("rev-parse", "-q", "--verify", f"{nom}^{{{genre}}}").decode().strip()


def plage_git(base, tip):
    """(base, tip, révisions de la plage) : base commit, ou arbre (tous les commits de TIP)."""
    tip = objet(tip, "commit")
    try:
        base = objet(base, "commit")
    except RuntimeError:
        return objet(base, "tree"), tip, tip
    return base, tip, f"{base}..{tip}"


def blobs(sortie, quand):
    """(chemin, sha, quand) de chaque fichier d'une sortie --raw -z de git."""
    champs = sortie.split(b"\0")
    for meta, brut in zip(champs[0::2], champs[1::2]):
        if meta.startswith(b":"):
            yield brut.decode("utf-8", "replace"), meta.split()[3].decode(), quand


def fichiers_plage(base, tip, revs):
    """(chemin, sha, quand) des fichiers de la plage lus dans TIP, puis de chaque commit, une
    fusion contre son premier parent."""
    fin, raw = fin_options(), ["--raw", "-z", "--no-abbrev", "--no-renames", "--diff-filter=ACMRT"]
    yield from blobs(git("diff", *raw, *fin, base, tip), "")
    for ligne in git("rev-list", "--parents", *fin, revs).decode().splitlines():
        c, *parents = ligne.split()
        if parents:
            sortie = git("diff-tree", "-r", *raw, parents[0], c)
        else:
            sortie = git("diff-tree", "-r", "--root", "--no-commit-id", *raw, c)
        yield from blobs(sortie, f" (commit {c[:7]})")


def lire_liste(chemin):
    if not chemin.is_file():
        return []
    lignes = (l.strip() for l in chemin.read_text(encoding="utf-8-sig").splitlines())
    return [l for l in lignes if l and not l.startswith("#")]


def motif(termes):
    alternance = "|".join(re.escape(t) for t in termes)
    return re.compile(rf"(?<!\w)(?:{alternance})(?!\w)", re.IGNORECASE)


def contenus(mode, plage):
    """(chemin, texte) de chaque fichier à contrôler."""
    if mode == "--plage":
        vus = set()
        for chemin, sha, quand in fichiers_plage(*plage):
            if sha not in vus:
                vus.add(sha)
                yield chemin + quand, git("cat-file", "blob", sha).decode("utf-8", "ignore")
        return
    if mode == "--index":
        sortie = git("diff", "--cached", "--name-only", "-z", "--no-renames", "--diff-filter=ACMRT")
    else:
        sortie = git("ls-files", "-z")
    for brut in (c for c in sortie.split(b"\0") if c):
        chemin = brut.decode("utf-8", "replace")
        if mode == "--index":
            octets = git("show", f":{chemin}")
        elif Path(chemin).is_file():
            octets = Path(chemin).read_bytes()
        else:
            continue  # suivi mais supprimé du disque
        yield chemin, octets.decode("utf-8", "ignore")


def identites(mode, plage):
    """(qui, identité) de chaque auteur ou validateur à contrôler."""
    if mode != "--plage":
        yield "auteur du commit (git config user.name / user.email)", git("var", "GIT_AUTHOR_IDENT")
        return
    sortie = git("log", "-z", "--format=%h%n%an <%ae>%n%cn <%ce>", *fin_options(), plage[2])
    for bloc in (b for b in sortie.split(b"\0") if b):
        sha, auteur, validateur = (bloc.split(b"\n", 2) + [b"", b""])[:3]
        yield f"auteur du commit {sha.decode()}", auteur
        yield f"validateur du commit {sha.decode()}", validateur


def lire_arguments(argv):
    """(mode, plage, avec_auteur), ou None si l'usage n'est pas respecté."""
    if len(argv) < 2 or argv[1] not in ("--index", "--disque", "--plage"):
        return None
    mode, plage, reste = argv[1], [], argv[2:]
    if mode == "--plage":
        plage, reste = argv[2:4], argv[4:]
        if len(plage) != 2:
            return None
    if reste not in ([], ["--auteur"]):
        return None
    return mode, plage, bool(reste)


def main(argv):
    arguments = lire_arguments(argv)
    if arguments is None:
        print(__doc__)
        return 2
    mode, plage, avec_auteur = arguments
    liste = Path(argv[0]).expanduser()
    termes = lire_liste(liste)
    if not termes:
        print(f"REFUS : liste des termes interdits absente ou vide : {liste}")
        print("        Crée-la (un terme par ligne), ou vide LISTE_INTERDITS dans ./verifier pour désactiver ce contrôle.")
        return 1
    m = motif(termes)
    fautes = []
    try:
        if mode == "--plage":
            plage = plage_git(*plage)
        for chemin, texte in contenus(mode, plage):
            if m.search(texte):
                fautes.append(chemin)
        if avec_auteur:
            for qui, identite in identites(mode, plage):
                if m.search(identite.decode("utf-8", "replace")):
                    fautes.append(qui)
    except (OSError, RuntimeError) as e:
        print(f"REFUS : lecture impossible, rien n'a été vérifié : {e}")
        return 1
    for chemin in fautes:
        print(f"REFUS : terme interdit dans {chemin}")
    if fautes:
        print(f"        Termes : voir {liste}, jamais affichés ici.")
    return 1 if fautes else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
