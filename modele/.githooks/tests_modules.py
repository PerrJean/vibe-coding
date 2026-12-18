# Modèle vibe-coding 4.8
"""Choix des tests des modules touchés, pour ./verifier --rapide et --plage.

    <python> -I .githooks/tests_modules.py < entrée

Lancé à la racine du projet. Entrée (octets) : les fichiers touchés, un par ligne, une ligne vide,
puis les fichiers de test. Sortie, à la fin seulement, un par ligne : chaque test à jouer, une
fois ; « !<module> » pour un module sans aucun test. UTF-8 (surrogateescape : un nom qui ne l'est
pas passe tel quel) et « \\n » partout, Windows compris.

Règle, par module touché :
- un test touché se joue ; un fichier touché de tests/ ou de .githooks/ qui n'est pas un test
  ne donne rien ;
- sinon les tests à son nom (test_x.py, x_test.py, x.test.js, x.test.mjs), et eux seuls : les
  imports ne sont pas lus ;
- sinon les plus proches : les fichiers suivis qui l'importent, puis ceux qui importent
  ceux-là, jusqu'au premier niveau qui contient un test ; tous les tests de ce niveau.
  Les fichiers d'aide de tests/ se traversent. Le graphe des imports (fichiers .js .mjs .cjs
  .py suivis, lus sur le disque) ne se construit que si un module n'a pas de test à son nom.

Imports lus. JavaScript : chemins relatifs de import … from, import "x", import(), require(),
export … from ; sans extension, ou « /index » ; « ?… » et « #… » retirés ; commentaires ignorés.
Python, par ast : import a.b, from a.b import c, relatifs compris ; « c » se cherche comme
module, sinon « a.b » ; un import absolu se cherche depuis la racine, puis le dossier du fichier,
puis parmi les fichiers suivis dont le chemin finit par ce module à une frontière de dossier
(src/, sys.path), sauf pour un module de la bibliothèque standard (Python 3.10 et plus) ; le
« __init__.py » de chaque paquet parent compte aussi, Python l'exécutant.
Une chaîne JavaScript qui a la forme d'un import compte comme un import : un test de trop.

Laissé dehors : un module lancé par une commande, ouvert par une page HTML, ou chargé par un
chemin « / », un gabarit ${}, un alias, new URL(…), le « main » de package.json ou un conftest.py
n'est pas lu comme un import,
et garde l'avertissement. Un fichier d'aide modifié dans tests/ ne joue rien. .ts, .jsx, .vue :
non lus. Un nom de fichier avec un saut de ligne. Un fichier illisible est ignoré. Une expression
régulière en début de ligne ou après « ) », « } », « > », ou un gabarit imbriqué, peut masquer
l'import qui suit, si elle contient « /* » ou un guillemet ; de même une expression régulière de
plus de 400 caractères, ou après « < », et une division après un mot-clé pris comme nom (o.in / 2).
"""
import ast
import posixpath
import re
import subprocess
import sys
import warnings

EXT_GRAPHE = (".js", ".mjs", ".cjs", ".py")
EXT_JS = (".js", ".mjs", ".cjs")
SUFFIXES_JS = ("",) + EXT_JS + tuple("/index" + e for e in EXT_JS)
# Motifs repris de global/skills/architecte/outils/imports.py (les deux copies ne se partagent pas).
JS_IMPORTS = [
    re.compile(r"\b(?:import|export)\b(?:(?!\b(?:import|export)\b)[\w\s{},*$])*?\bfrom\s*"
               r"(['\"])([^'\"\n]+)\1"),
    re.compile(r"\bimport\s*(['\"])([^'\"\n]+)\1"),
    re.compile(r"\b(?:import|require)\s*\(\s*(['\"])([^'\"\n]+)\1"),
]
# Jetons où « // » et « /* » se jugent : commentaires, chaînes, et expressions régulières (un « / »
# après un signe ou un mot qui attend une valeur), pour qu'un « /* » ou un guillemet n'y ouvre rien.
JS_JETONS = re.compile(r"//[^\n]*|/\*.*?(?:\*/|\Z)|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'"
                       r"|`(?:\\.|[^`\\])*`"
                       r"|(?:[(,=:\[!&|?{;*%~^]|(?<!\+)\+|(?<!-)-|=>"
                       r"|\b(?:return|typeof|case|in|of|void|delete|await|yield|else|throw))"
                       r"\s*/(?![*/])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[]){1,400}/", re.S)
# Sans repli par suffixe ; liste absente avant Python 3.10 : le repli vaut alors pour tous.
BIBLIOTHEQUE_STANDARD = getattr(sys, "stdlib_module_names", frozenset())
ERREURS_LECTURE_PY = (SyntaxError, ValueError, RecursionError, MemoryError, OSError)


# --- Noms : le test d'un module ---

def noms_de_test(nom):
    """Noms de fichier (sans dossier) des tests du module `nom`."""
    return {"test_%s.py" % nom, "%s_test.py" % nom, "%s.test.js" % nom, "%s.test.mjs" % nom}


def tests_au_nom(module, tests):
    """Les tests dont le nom de fichier est celui d'un test du module, dans l'ordre de l'entrée."""
    nom = posixpath.splitext(posixpath.basename(module))[0]
    voulus = noms_de_test(nom)
    return [t for t in tests if posixpath.basename(t) in voulus]


# --- Lecture des imports ---

def sans_commentaires_js(texte):
    """Texte sans commentaires (sauts de ligne gardés) ; une chaîne qui contient // ou /* reste."""
    def remplacer(m):
        s = m.group(0)
        return "\n" * s.count("\n") if s.startswith(("//", "/*")) else s
    return JS_JETONS.sub(remplacer, texte)


def imports_js(texte):
    """Spécificateurs relatifs lus dans un texte JavaScript."""
    texte = sans_commentaires_js(texte)
    trouves = []
    for motif in JS_IMPORTS:
        for m in motif.finditer(texte):
            cible = re.split(r"[?#]", m.group(2), maxsplit=1)[0]
            if cible in (".", "..") or cible.startswith(("./", "../")):
                trouves.append(cible)
    return trouves


def cibles_js(chemin, texte, fichiers):
    """Fichiers suivis qu'importe le fichier JavaScript `chemin`."""
    cibles = set()
    base = posixpath.dirname(chemin)
    for specifieur in imports_js(texte):
        p = posixpath.normpath(posixpath.join(base, specifieur))
        if p == ".." or p.startswith("../"):
            continue
        for suffixe in SUFFIXES_JS:
            cible = posixpath.normpath(p + suffixe)   # « ./index.js » quand p est la racine
            if cible in fichiers:
                cibles.add(cible)
                break
    return cibles


def arbre_python(octets):
    """Arbre ast des octets, ou None si Python ne sait pas les lire ; avertissements tus."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return ast.parse(octets)
    except ERREURS_LECTURE_PY:
        return None


def imports_python(arbre):
    """Liste de (niveau, module, noms) : « import a.b » donne (0, "a.b", []), « from . import c »
    donne (1, "", ["c"])."""
    trouves = []
    for n in ast.walk(arbre):
        if isinstance(n, ast.Import):
            trouves += [(0, a.name, []) for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            trouves.append((n.level or 0, n.module or "", [a.name for a in n.names]))
    return trouves


class ResolveurPython:
    """Fichier .py ou paquet qui répond à un nom de module, pour un fichier importeur."""

    def __init__(self, fichiers):
        self.fichiers = fichiers
        self.par_suffixe = {}   # « b/c.py » -> fichiers dont le chemin finit par ce suffixe
        for f in fichiers:
            if not f.endswith(".py"):
                continue
            parties = f.split("/")
            for i in range(len(parties)):
                self.par_suffixe.setdefault("/".join(parties[i:]), []).append(f)

    def depuis(self, dossier, chemin):
        """Fichiers pour le chemin « a/b » sous `dossier` : a/b.py, sinon a/b/__init__.py."""
        base = posixpath.join(dossier, chemin) if dossier else chemin
        for candidat in (base + ".py", base + "/__init__.py"):
            if candidat in self.fichiers:
                return [candidat]
        return []

    def absolu(self, dotted, dossier):
        """Racine, puis dossier du fichier, puis suffixe de chemin (hors bibliothèque standard)."""
        chemin = dotted.replace(".", "/")
        trouves = self.depuis("", chemin) or (self.depuis(dossier, chemin) if dossier else [])
        if trouves or dotted.split(".")[0] in BIBLIOTHEQUE_STANDARD:
            return trouves
        return self.par_suffixe.get(chemin + ".py", []) + self.par_suffixe.get(chemin + "/__init__.py", [])

    def module(self, importeur, niveau, dotted):
        """Fichiers du module `dotted` (« a.b », ou vide pour le paquet lui-même) vu de `importeur`."""
        dossier = posixpath.dirname(importeur)
        if niveau == 0:
            return self.absolu(dotted, dossier) if dotted else []
        for _ in range(niveau - 1):
            if not dossier:
                return []
            dossier = posixpath.dirname(dossier)
        chemin = dotted.replace(".", "/") if dotted else ""
        if chemin:
            return self.depuis(dossier, chemin)
        init = posixpath.join(dossier, "__init__.py") if dossier else ""
        return [init] if init in self.fichiers else []

    def cibles(self, importeur, arbre):
        """Fichiers importés par `importeur` : chaque nom d'un « from » comme module, sinon le
        module du « from » lui-même."""
        cibles = set()
        for niveau, dotted, noms in imports_python(arbre):
            if not noms:
                cibles.update(self.module(importeur, niveau, dotted))
            for nom in noms:
                sous = self.module(importeur, niveau, dotted + "." + nom if dotted else nom)
                cibles.update(sous or self.module(importeur, niveau, dotted))
        for cible in list(cibles):   # importer a.b exécute aussi a/__init__.py, même sans a/b/__init__.py
            dossier = posixpath.dirname(cible)
            while dossier:
                if posixpath.join(dossier, "__init__.py") in self.fichiers:
                    cibles.add(posixpath.join(dossier, "__init__.py"))
                dossier = posixpath.dirname(dossier)
        cibles.discard(importeur)
        return cibles


# --- Graphe des imports ---

def fichiers_suivis():
    """Fichiers .js .mjs .cjs .py suivis par git (-z : noms bruts)."""
    sortie = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout
    noms = sortie.decode("utf-8", "surrogateescape").split("\0")
    return [f for f in noms if f.endswith(EXT_GRAPHE)]


def lire(chemin):
    try:
        with open(chemin, "rb") as f:
            return f.read()
    except OSError:
        return None


def importeurs(suivis):
    """Graphe inverse : fichier importé -> fichiers qui l'importent."""
    fichiers = set(suivis)
    resolveur = ResolveurPython(fichiers)
    inverse = {}
    for chemin in suivis:
        octets = lire(chemin)
        if octets is None:
            continue
        if chemin.endswith(".py"):
            arbre = arbre_python(octets)
            cibles = resolveur.cibles(chemin, arbre) if arbre is not None else ()
        else:
            cibles = cibles_js(chemin, octets.decode("utf-8", "replace"), fichiers)
        for cible in cibles:
            inverse.setdefault(cible, set()).add(chemin)
    return inverse


def plus_proches(module, inverse, tests):
    """Tests du premier niveau d'importeurs qui en contient, parcours en largeur ; [] si aucun."""
    vus, niveau = {module}, {module}
    while niveau:
        suivant = set()
        for f in niveau:
            suivant |= inverse.get(f, set())
        suivant -= vus
        trouves = sorted(suivant & tests)
        if trouves:
            return trouves
        vus |= suivant
        niveau = suivant
    return []


# --- Choix ---

def choisir(touches, tests):
    """Lignes de sortie, sans doublon, dans l'ordre de première apparition."""
    ensemble = set(tests)
    sortie, inverse = [], None
    for f in touches:
        if f in ensemble:
            trouves = [f]
        elif f.startswith(("tests/", ".githooks/")):
            continue
        else:
            trouves = tests_au_nom(f, tests)
            if not trouves:
                if inverse is None:
                    inverse = importeurs(fichiers_suivis())
                trouves = plus_proches(f, inverse, ensemble) or ["!" + f]
        sortie += [t for t in trouves if t not in sortie]
    return sortie


def lire_entree(octets):
    """(touchés, tests) : lignes jusqu'à la première ligne vide, puis les suivantes non vides."""
    lignes = octets.decode("utf-8", "surrogateescape").split("\n")
    if lignes and lignes[-1] == "":
        lignes.pop()
    if "" not in lignes:
        return lignes, []
    coupe = lignes.index("")
    return lignes[:coupe], [l for l in lignes[coupe + 1:] if l]


def principal():
    touches, tests = lire_entree(sys.stdin.buffer.read())
    sortie = choisir(touches, tests)
    texte = "".join(l + "\n" for l in sortie)
    sys.stdout.buffer.write(texte.encode("utf-8", "surrogateescape"))
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    sys.exit(principal())
