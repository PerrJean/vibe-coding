"""Imports d'un fichier texte, résolus en fichiers du projet. Module de carte.py.

    from imports import analyser
    analyser("app/a.js", texte, ensemble)  ->  [(ligne, "app/b.js"), ...]

ensemble : les chemins des fichiers du projet, relatifs à la racine, en « / ». Seules les
cibles présentes dans l'ensemble sont rendues, jamais un chemin hors de la racine ; ligne :
numéro, à partir de 1, du début de l'instruction d'import.
- JS et TS (.js .mjs .cjs .jsx .ts .tsx .mts .cts .vue .svelte) : chemins relatifs (« ./ »,
  « ../ ») de « import … from », « import "x" », « import(…) », « require(…) »,
  « export … from » ; sans extension, essaie les extensions courantes puis « /index » ; un
  « .js » visé peut être un « .ts ».
- HTML (.html .htm) : « src » et « href » locaux, sans schéma ni « // » ; « /x » part de la
  racine, « x » du dossier du fichier ; un dossier vise son « index.html ».
- Python (.py .pyw) : « import a.b », « from a.b import c », relatifs compris. Un import
  absolu se cherche depuis la racine, puis depuis le dossier du fichier ; « from a import b »
  rend un seul fichier par nom : le premier trouvé de a/b.py, a/b/__init__.py, a.py,
  a/__init__.py.
"""
import bisect
import posixpath
import re

EXT_JS = (".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".mts", ".cts", ".vue", ".svelte")
EXT_HTML, EXT_PY = (".html", ".htm"), (".py", ".pyw")
EXT_CIBLES = (".js", ".ts", ".tsx", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".json", ".vue",
              ".svelte", ".css")
SUFFIXES_JS = ("",) + EXT_CIBLES + tuple("/index" + e for e in EXT_CIBLES[:5])
JS_IMPORTS = [
    re.compile(r"\b(?:import|export)\b[\w\s{},*$]*?\bfrom\s*(['\"])([^'\"\n]+)\1"),
    re.compile(r"\bimport\s*(['\"])([^'\"\n]+)\1"),
    re.compile(r"\b(?:import|require)\s*\(\s*(['\"])([^'\"\n]+)\1"),
]
HTML_LIENS = re.compile(r"\b(?:src|href)\s*=\s*(['\"])([^'\"]*)\1", re.IGNORECASE)
SCHEMA = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
PY_IMPORT = re.compile(r"^\s*import\s+([\w.]+(?:\s+as\s+\w+)?(?:\s*,\s*[\w.]+(?:\s+as\s+\w+)?)*)")
PY_FROM = re.compile(r"^\s*from\s+(\.*)([\w.]*)\s+import\s+\(?\s*([\w\s,]*)")


def premier(candidats, ensemble):
    return next((c for c in candidats if c in ensemble), None)


def numeroteur(texte):
    """Rend une fonction : position dans le texte -> numéro de ligne, à partir de 1."""
    debuts = [0] + [m.end() for m in re.finditer("\n", texte)]
    return lambda position: bisect.bisect_right(debuts, position)


def resoudre_chemin(base, cible, ensemble, suffixes):
    p = posixpath.normpath(posixpath.join(base, cible))
    if p == ".." or p.startswith("../") or p.startswith("/"):
        return None
    candidats = [p + s for s in suffixes]
    sans_ext, ext = posixpath.splitext(p)
    if ext in (".js", ".jsx", ".mjs", ".cjs"):
        candidats += [sans_ext + e for e in (".ts", ".tsx", ".mts", ".cts")]
    return premier(candidats, ensemble)


def imports_js(rel, texte, ensemble):
    ligne_de, vus, rendus = numeroteur(texte), set(), []
    for motif in JS_IMPORTS:
        for m in motif.finditer(texte):
            if m.start() in vus or not m.group(2).startswith("."):
                continue
            vus.add(m.start())
            trouve = resoudre_chemin(posixpath.dirname(rel), m.group(2), ensemble, SUFFIXES_JS)
            if trouve:
                rendus.append((ligne_de(m.start()), trouve))
    return rendus


def imports_html(rel, texte, ensemble):
    ligne_de, rendus = numeroteur(texte), []
    for m in HTML_LIENS.finditer(texte):
        cible = re.split(r"[?#]", m.group(2).strip(), maxsplit=1)[0]
        if not cible or cible.startswith("//") or SCHEMA.match(cible) or "{" in cible:
            continue
        base = "" if cible.startswith("/") else posixpath.dirname(rel)
        trouve = resoudre_chemin(base, cible.lstrip("/"), ensemble, ("", "/index.html"))
        if trouve:
            rendus.append((ligne_de(m.start()), trouve))
    return rendus


def resoudre_py(rel, points, module, noms, ensemble):
    """Fichiers visés par un import Python ; points : les points d'un import relatif."""
    parties = rel.split("/")[:-1]
    monte = len(points) - 1
    if monte > len(parties):
        return []
    bases = ["/".join(parties[:len(parties) - monte])] if points else ["", "/".join(parties)]
    for base in bases:
        chemin = posixpath.join(base, module.replace(".", "/")) if module else base
        du_module = fichiers_py(chemin) if module else []
        trouves = ([premier(fichiers_py(posixpath.join(chemin, n)) + du_module, ensemble)
                    for n in noms] if noms else [premier(du_module, ensemble)])
        trouves = list(dict.fromkeys(t for t in trouves if t))
        if trouves:
            return trouves
    return []


def fichiers_py(chemin):
    return [posixpath.normpath(chemin + s) for s in (".py", "/__init__.py")]


def imports_py(rel, texte, ensemble):
    rendus = []
    for numero, ligne in enumerate(texte.split("\n"), 1):
        m = PY_FROM.match(ligne)
        if m:
            noms = [n.split()[0] for n in m.group(3).split(",") if n.split()]
            cibles = resoudre_py(rel, m.group(1), m.group(2), noms, ensemble)
        else:
            m = PY_IMPORT.match(ligne)
            morceaux = m.group(1).split(",") if m else []
            cibles = [c for x in morceaux for c in resoudre_py(rel, "", x.split()[0], [], ensemble)]
        rendus.extend((numero, c) for c in cibles)
    return rendus


ANALYSEURS = dict([(e, imports_js) for e in EXT_JS] + [(e, imports_html) for e in EXT_HTML]
                  + [(e, imports_py) for e in EXT_PY])


def analyser(rel, texte, ensemble):
    """Rend [(ligne, fichier visé)] pour un fichier dont l'extension est connue, sinon []."""
    fonction = ANALYSEURS.get(posixpath.splitext(rel)[1].lower())
    return fonction(rel, texte, ensemble) if fonction else []
