"""Dit quels groupes de contrôles la CI doit jouer, d'après les fichiers changés (registre/0038).

    python outils/chemins_ci.py --evenement <push|pull_request|schedule|workflow_dispatch>
        --ref <ref> [--avant <sha>] [--base <sha>] [--principale <ref, défaut origin/main>]

Agit sur le dépôt git du dossier courant. Les chemins de chaque groupe suivent la liste
d'équivalence de la fiche registre/0038 : la modifier là d'abord, puis ici.
Sortie standard, pour $GITHUB_OUTPUT : « bancs=true|false » puis « ecrans=true|false ».
Erreur standard : la base retenue, le nombre de fichiers changés, la raison.
Code 0 toujours : toute erreur rend tout, avec un avertissement (le filtre échoue ouvert).
"""
import argparse
import subprocess
import sys

NUL = "0" * 40
PRINCIPALE = "origin/main"

# Liste d'équivalence de registre/0038, partie (a).
BANCS_DOSSIERS = ("modele/", ".githooks/")
BANCS_FICHIERS = (
    "outils/tester_verifier.sh",
    "outils/tester_verifier_modules.sh",
    "outils/tester_crochets.sh",
    "outils/tester_crochets_plage.sh",
    "outils/crochets_commun.sh",
)
ECRANS_DOSSIERS = ("global/skills/construire-ecran/",)
TOUT_DOSSIERS = (".github/",)
TOUT_FICHIERS = ("outils/chemins_ci.py",)


class ErreurGit(Exception):
    """Commande git en échec, git introuvable, ou sortie illisible."""


class ErreurUsage(Exception):
    """Arguments de la ligne de commande invalides."""


class Analyseur(argparse.ArgumentParser):
    """Analyseur qui lève une exception au lieu de sortir en code 2."""

    def error(self, message):
        raise ErreurUsage(message)


def groupes(fichiers):
    """Rend {"bancs": bool, "ecrans": bool} pour une liste de chemins relatifs à la racine."""
    resultat = {"bancs": False, "ecrans": False}
    for chemin in fichiers:
        if chemin.startswith(TOUT_DOSSIERS) or chemin in TOUT_FICHIERS:
            resultat["bancs"] = resultat["ecrans"] = True
        if chemin.startswith(BANCS_DOSSIERS) or chemin in BANCS_FICHIERS:
            resultat["bancs"] = True
        if chemin.startswith(ECRANS_DOSSIERS):
            resultat["ecrans"] = True
    return resultat


def git(*args):
    """Rend la sortie brute (octets) de git ; lève ErreurGit sur un échec."""
    try:
        resultat = subprocess.run(["git"] + list(args), capture_output=True)
    except OSError as erreur:
        raise ErreurGit("git introuvable : %s" % erreur)
    if resultat.returncode != 0:
        message = resultat.stderr.decode("utf-8", "replace").strip()
        message = message or "code %d" % resultat.returncode
        raise ErreurGit("git %s : %s" % (" ".join(args), message))
    return resultat.stdout


def resoudre(reference):
    """Rend le sha du commit désigné, ou None s'il est vide, nul ou introuvable."""
    if not reference or reference == NUL or reference.startswith("-"):
        return None
    try:
        sortie = git("rev-parse", "--verify", "--quiet", reference + "^{commit}")
    except ErreurGit:
        return None
    return sortie.decode("ascii").strip() or None


def merge_base(reference):
    """Rend la base commune de la référence et de HEAD, ou None s'il n'y en a pas."""
    sha = resoudre(reference)
    if sha is None:
        return None
    try:
        sortie = git("merge-base", sha, "HEAD")
    except ErreurGit:
        return None
    return sortie.decode("ascii").strip() or None


def choisir_base(evenement, ref, avant, base, principale):
    """Rend (sha de base ou None pour tout, raison, alerte si la base attendue manque)."""
    if evenement == "schedule":
        return None, "nuit : tout joue", False
    if ref.startswith("refs/tags/"):
        return None, "étiquette %s : tout joue" % ref, False
    if evenement == "workflow_dispatch":
        if not base:
            return None, "à la main sans base : tout joue", False
        sha = resoudre(base)
        if sha is None:
            return None, "à la main, base %s introuvable : tout joue" % base, True
        return sha, "à la main, depuis la base %s" % base, False
    if evenement == "pull_request":
        sha = merge_base(base)
        if sha is None:
            return None, "pull_request, pas de base commune avec %r : tout joue" % base, True
        return sha, "pull_request, depuis la base commune avec %s" % base, False
    if evenement == "push" and ref == "refs/heads/main":
        sha = resoudre(avant)
        if sha is None:
            return None, "envoi sur main, avant nul ou introuvable (%r) : tout joue" % avant, True
        return sha, "envoi sur main, depuis l'avant de l'envoi %s" % avant, False
    if evenement == "push":
        sha = merge_base(principale)
        if sha is None:
            raison = "envoi sur %s, pas de base commune avec %s : tout joue" % (ref, principale)
            return None, raison, True
        return sha, "envoi sur %s, depuis la base commune avec %s" % (ref, principale), False
    return None, "événement %r inconnu : tout joue" % evenement, True


def fichiers_changes(base):
    """Rend les chemins changés entre la base et HEAD, renommages comptés des deux côtés."""
    sortie = git("diff", "--name-only", "--no-renames", "-z", base, "HEAD")
    try:
        texte = sortie.decode("utf-8")
    except UnicodeDecodeError as erreur:
        raise ErreurGit("sortie de git diff illisible : %s" % erreur)
    return [chemin for chemin in texte.split("\0") if chemin]


def lire_arguments(argv):
    analyseur = Analyseur(description=__doc__.splitlines()[0])
    analyseur.add_argument("--evenement", required=True)
    analyseur.add_argument("--ref", required=True)
    analyseur.add_argument("--avant", default="")
    analyseur.add_argument("--base", default="")
    analyseur.add_argument("--principale", default=PRINCIPALE)
    return analyseur.parse_args(argv)


def calculer(argv):
    """Rend (groupes, ligne d'explication) ; lève sur toute erreur."""
    args = lire_arguments(argv)
    base, raison, alerte = choisir_base(args.evenement, args.ref, args.avant.strip(),
                                        args.base.strip(), args.principale)
    if alerte:
        print("::warning::chemins_ci : %s" % raison, file=sys.stderr)
    if base is None:
        return ({"bancs": True, "ecrans": True},
                "base : aucune ; fichiers : non comptés ; raison : %s" % raison)
    fichiers = fichiers_changes(base)
    return groupes(fichiers), "base : %s ; fichiers : %d ; raison : %s" % (
        base, len(fichiers), raison)


def main(argv=None):
    try:
        resultat, explication = calculer(sys.argv[1:] if argv is None else argv)
    except Exception as erreur:  # le filtre échoue ouvert : toute erreur joue tout
        resultat = {"bancs": True, "ecrans": True}
        explication = "base : aucune ; fichiers : non comptés ; raison : erreur, tout joue"
        print("::warning::chemins_ci : %s" % erreur, file=sys.stderr)
    print(explication, file=sys.stderr)
    for nom in ("bancs", "ecrans"):
        print("%s=%s" % (nom, "true" if resultat[nom] else "false"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
