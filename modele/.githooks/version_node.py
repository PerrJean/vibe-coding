# Modèle vibe-coding 4.8
"""Version de Node à installer en CI, pour .github/workflows/verifier.yml.

    python -I .githooks/version_node.py >> "$GITHUB_OUTPUT"

Lancé à la racine du projet. Écrit une seule ligne, « version=<texte> » ; sortie d'erreur : d'où
vient cette version. Vide si git ne suit ni fichier .js, .mjs ou .cjs, ni package.json à la
racine : rien à installer. Sinon la première déclarée à la racine : .nvmrc, .node-version,
engines.node de package.json ; aucune : lts/*.
Fichier illisible ou version aux caractères inattendus : code 1, rien sur la sortie, « ::error:: »
et le nom du fichier sur la sortie d'erreur.
"""
import json
import os
import re
import subprocess
import sys

EXTENSIONS = (".js", ".mjs", ".cjs")
FICHIERS_VERSION = (".nvmrc", ".node-version")
PAR_DEFAUT = "lts/*"
VERSION_SURE = re.compile(r"[A-Za-z0-9.*/<>=^~| _-]+")


class Refus(Exception):
    """Fichier illisible ou version suspecte ; le message nomme le fichier."""


def fichiers_suivis():
    """Chemins indexés par git (-z : noms bruts)."""
    sortie = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout
    return set(sortie.decode("utf-8", "surrogateescape").split("\0")) - {""}


def a_du_javascript(suivis):
    return "package.json" in suivis or any(f.endswith(EXTENSIONS) for f in suivis)


def lire_texte(chemin):
    """Contenu UTF-8 d'un fichier (BOM accepté), ou Refus."""
    try:
        with open(chemin, "rb") as f:
            return f.read().decode("utf-8-sig")
    except (OSError, UnicodeDecodeError):
        raise Refus(chemin + " : fichier illisible")


def version_du_fichier(texte):
    """Première ligne qui porte une version, commentaires # et « v » initial retirés ; ou None."""
    for ligne in texte.splitlines():
        ligne = ligne.split("#", 1)[0].strip()
        if ligne:
            return re.sub(r"^v(?=[0-9])", "", ligne)
    return None


def version_engines(texte):
    """engines.node de package.json si c'est un texte non vide ; sinon None."""
    try:
        donnees = json.loads(texte)
    except (ValueError, RecursionError):
        raise Refus("package.json : JSON invalide")
    engines = donnees.get("engines") if isinstance(donnees, dict) else None
    valeur = engines.get("node") if isinstance(engines, dict) else None
    if isinstance(valeur, str) and valeur.strip():
        return valeur.strip()
    return None


def declaree(suivis):
    """(version, origine) : la première déclarée à la racine, lue dans cet ordre, ou None."""
    for nom in FICHIERS_VERSION:
        if nom in suivis and os.path.isfile(nom):
            version = version_du_fichier(lire_texte(nom))
            if version is not None:
                return version, nom
    if "package.json" in suivis and os.path.isfile("package.json"):
        version = version_engines(lire_texte("package.json"))
        if version is not None:
            return version, "engines.node de package.json"
    return None


def choisir(suivis):
    """(version, origine) à installer ; version vide s'il n'y a pas de JavaScript."""
    if not a_du_javascript(suivis):
        return "", "aucun JavaScript suivi : rien à installer"
    trouvee = declaree(suivis)
    if trouvee is None:
        return PAR_DEFAUT, "aucune version déclarée : " + PAR_DEFAUT
    version, origine = trouvee
    if not VERSION_SURE.fullmatch(version):
        raise Refus(origine + " : caractère inattendu dans la version")
    return version, origine


def ecrire(flux, texte):
    """UTF-8 et « \\n », Windows compris."""
    flux.buffer.write((texte + "\n").encode("utf-8", "replace"))
    flux.buffer.flush()


def principal():
    try:
        version, origine = choisir(fichiers_suivis())
    except Refus as erreur:
        ecrire(sys.stderr, "::error::" + str(erreur))
        return 1
    except (OSError, subprocess.CalledProcessError) as erreur:
        ecrire(sys.stderr, "::error::git ls-files : " + str(erreur))
        return 1
    ecrire(sys.stderr, "version de Node : %r (%s)" % (version, origine))
    ecrire(sys.stdout, "version=" + version)
    return 0


if __name__ == "__main__":
    sys.exit(principal())
