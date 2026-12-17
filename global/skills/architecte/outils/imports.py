"""Imports d'un fichier texte, résolus en fichiers du projet. Module de carte.py.

    from imports import analysable, analyser, cartes_d_import
    carte = cartes_d_import({"index.html": texte_html, ...})
    analyser("app/a.js", texte, ensemble, carte)  ->  [(ligne, "app/b.js"), ...]
    cartes_d_import(textes, servie) et analyser(..., carte, servie) : racine servie, voir plus bas

ensemble : les chemins des fichiers du projet, relatifs à la racine, en « / ». Seules les
cibles présentes dans l'ensemble sont rendues, jamais un chemin hors de la racine ; ligne :
numéro, à partir de 1, du début de l'instruction d'import.
- JS et TS (.js .mjs .cjs .jsx .ts .tsx .mts .cts .vue .svelte) : chemins relatifs (« ./ »,
  « ../ ») de « import … from », « import "x" », « import(…) », « require(…) »,
  « export … from » ; sans extension, essaie les extensions courantes puis « /index » ; un
  « .js » visé peut être un « .ts ». Un spécificateur nu (ni « ./ », ni « ../ », ni « / »)
  passe par la carte d'import, puis la cible par les mêmes suffixes ; sans clé : ignoré.
  Commentaires : rien d'un « // » à la fin de sa ligne ni d'un « /* … */ » (JSDoc compris :
  « {import('./x.js').T} », « @import ») n'est un import ; « ' », « " » et « ` » délimitent des
  chaînes où « // » et « /* » n'ouvrent rien. Un commentaire retiré garde ses sauts de ligne :
  numéros inchangés. « import type … from » et « export type … from » sont ignorés ;
  « import { type A } from » compte. Limite : une expression régulière littérale n'est pas
  reconnue (un guillemet ou « // » en son sein se lit comme en dehors).
- HTML (.html .htm) : « src » et « href » locaux, sans schéma ni « // » ; « /x » part de la
  racine, « x » du dossier du fichier ; un dossier vise son « index.html ». Un
  « <script type="module"> » sans src s'analyse comme du JS, relatif au dossier du HTML, aux
  numéros de ligne du HTML ; un script classique en ligne ne s'analyse pas. Ce qui est entre
  « <!-- » et « --> » ne compte pas : liens, cartes, scripts.
- Racine servie (servie : dossier relatif à la racine, « . » pour la racine du dépôt ; champ
  racine_servie de blocs.json) : sans elle (None), « / » part de la racine du dépôt pour les
  liens HTML et les cibles de carte, et un import JS « /x » est ignoré. Avec elle, « / » des
  liens HTML, des cibles de carte et des imports JS part d'elle, quelle que soit la page, sans
  repli sur la racine du dépôt ; un chemin qui en sortirait (« /../x »), ou qui sortirait d'une
  cible de préfixe en « / » (« n/../../x »), est ignoré. « //x » reste toujours ignoré. Un
  chemin relatif (« x », « ./x », « ../x ») n'en dépend jamais.
- Cartes d'import : chaque « <script type="importmap"> » se lit en JSON, clé « imports »
  seule (« scopes » ignoré) ; JSON illisible : ignoré. Clé exacte, ou préfixe finissant par
  « / » dont la cible finit par « / » (sinon l'entrée est ignorée) ; l'exacte avant le préfixe,
  le plus long préfixe d'abord. Cible « ./ » ou « ../ » : relative au dossier du HTML ; « / » :
  à la racine ; à schéma, « // » ou autre forme : ignorée. Les cartes de tous les HTML se
  réunissent, par ordre de chemin ; pour une clé, la première l'emporte.
- Python (.py .pyw) : « import a.b », « from a.b import c », relatifs compris. Un import
  absolu se cherche depuis la racine, puis depuis le dossier du fichier ; « from a import b »
  rend un seul fichier par nom : le premier trouvé de a/b.py, a/b/__init__.py, a.py,
  a/__init__.py.
"""
import bisect
import json
import posixpath
import re

EXT_JS = (".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".mts", ".cts", ".vue", ".svelte")
EXT_HTML, EXT_PY = (".html", ".htm"), (".py", ".pyw")
EXT_CIBLES = (".js", ".ts", ".tsx", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".json", ".vue",
              ".svelte", ".css")
SUFFIXES_JS = ("",) + EXT_CIBLES + tuple("/index" + e for e in EXT_CIBLES[:5])
JS_IMPORTS = [
    re.compile(r"\b(?:import|export)\b(?:(?!\b(?:import|export)\b)[\w\s{},*$])*?\bfrom\s*"
               r"(['\"])([^'\"\n]+)\1"),
    re.compile(r"\bimport\s*(['\"])([^'\"\n]+)\1"),
    re.compile(r"\b(?:import|require)\s*\(\s*(['\"])([^'\"\n]+)\1"),
]
TYPE_SEUL = re.compile(r"(?:import|export)\s+type\b(?!\s+from\b)(?=\s*[{*\w])")
JS_JETONS = re.compile(r"//[^\n]*|/\*.*?(?:\*/|\Z)|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'"
                       r"|`(?:\\.|[^`\\])*`", re.S)
HTML_COMMENTAIRE = re.compile(r"<!--.*?(?:-->|\Z)", re.S)
HTML_SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)(?:</script\s*>|\Z)", re.S | re.I)
ATTR_TYPE = re.compile(r"(?:^|\s)type\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+))", re.I)
ATTR_SRC = re.compile(r"(?:^|\s)src\s*=", re.I)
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


def garder_sauts(m):
    return "\n" * m.group(0).count("\n")


def sans_commentaires_js(texte):
    return JS_JETONS.sub(lambda m: m.group(0) if m.group(0)[0] in "\"'`" else garder_sauts(m),
                         texte)


def resoudre_chemin(base, cible, ensemble, suffixes):
    p = posixpath.normpath(posixpath.join(base, cible))
    if p == ".." or p.startswith("../") or p.startswith("/"):
        return None
    candidats = [p + s for s in suffixes]
    sans_ext, ext = posixpath.splitext(p)
    if ext in (".js", ".jsx", ".mjs", ".cjs"):
        candidats += [sans_ext + e for e in (".ts", ".tsx", ".mts", ".cts")]
    return premier(candidats, ensemble)


def sous_racine(chemin, servie):
    """Chemin « / » sans son « / » initial -> chemin relatif à la racine du dépôt (sous la racine
    servie si elle est déclarée), ou None s'il sort de la racine servie."""
    forme = posixpath.normpath(chemin) if chemin else "."
    if forme == ".." or forme.startswith("../"):
        return None
    return posixpath.normpath(posixpath.join(servie, forme)) if servie else forme


def dedans(chemin, dossier):
    """Vrai si chemin, une fois mis en forme, est strictement sous dossier."""
    forme, base = posixpath.normpath(chemin), posixpath.normpath(dossier)
    if base == ".":
        return forme not in (".", "..") and not forme.startswith(("../", "/"))
    return forme.startswith(base + "/")


def par_la_carte(carte, specificateur):
    """Cible d'un spécificateur nu par la carte d'import, relative à la racine, ou None."""
    if not carte:
        return None
    if specificateur in carte["exactes"]:
        return carte["exactes"][specificateur]
    for cle, cible in carte["prefixes"]:
        if specificateur.startswith(cle):
            chemin = cible + specificateur[len(cle):]
            return None if cle in carte["bornes"] and not dedans(chemin, cible) else chemin
    return None


def resoudre_js(rel, specificateur, ensemble, carte, servie=None):
    if specificateur.startswith("."):
        return resoudre_chemin(posixpath.dirname(rel), specificateur, ensemble, SUFFIXES_JS)
    if specificateur.startswith("/"):
        if servie is None or specificateur.startswith("//"):
            return None
        chemin = sous_racine(specificateur[1:], servie)
        return None if chemin in (None, servie) \
            else resoudre_chemin("", chemin, ensemble, SUFFIXES_JS)
    cible = par_la_carte(carte, specificateur)
    return resoudre_chemin("", cible, ensemble, SUFFIXES_JS) if cible else None


def imports_js(rel, texte, ensemble, carte=None, servie=None):
    texte = sans_commentaires_js(texte)
    ligne_de, vus, rendus = numeroteur(texte), set(), []
    for motif in JS_IMPORTS:
        for m in motif.finditer(texte):
            if m.start() in vus:
                continue
            vus.add(m.start())
            if motif is JS_IMPORTS[0] and TYPE_SEUL.match(m.group(0)):
                continue
            trouve = resoudre_js(rel, m.group(2), ensemble, carte, servie)
            if trouve:
                rendus.append((ligne_de(m.start()), trouve))
    return rendus


def scripts(texte):
    """Rend (type en minuscules, a un src, début du contenu, contenu) de chaque <script>."""
    for m in HTML_SCRIPT.finditer(texte):
        t = ATTR_TYPE.search(m.group(1))
        genre = next(g for g in t.groups() if g is not None) if t else ""
        yield genre.strip().lower(), bool(ATTR_SRC.search(m.group(1))), m.start(2), m.group(2)


def imports_html(rel, texte, ensemble, carte=None, servie=None):
    texte = HTML_COMMENTAIRE.sub(garder_sauts, texte)
    ligne_de, rendus = numeroteur(texte), []
    for m in HTML_LIENS.finditer(texte):
        cible = re.split(r"[?#]", m.group(2).strip(), maxsplit=1)[0]
        if not cible or cible.startswith("//") or SCHEMA.match(cible) or "{" in cible:
            continue
        base, chemin = posixpath.dirname(rel), cible
        if cible.startswith("/"):
            base, chemin = "", sous_racine(cible.lstrip("/"), servie)
        trouve = chemin and resoudre_chemin(base, chemin, ensemble, ("", "/index.html"))
        if trouve:
            rendus.append((ligne_de(m.start()), trouve))
    for genre, src, debut, contenu in scripts(texte):
        if genre == "module" and not src:
            decale = "\n" * texte.count("\n", 0, debut) + contenu
            rendus.extend(imports_js(rel, decale, ensemble, carte, servie))
    return rendus


def cible_de_carte(base, cible, servie=None):
    """Cible d'une entrée de carte, relative à la racine (« / » final gardé), ou None."""
    if not isinstance(cible, str):
        return None
    if cible.startswith(("./", "../")):
        chemin = posixpath.join(base, cible)
    elif cible.startswith("/") and not cible.startswith("//"):
        chemin = sous_racine(cible[1:], servie)
        if chemin is None:
            return None
    else:
        return None
    chemin = posixpath.normpath(chemin) if chemin else "."
    if chemin == ".." or chemin.startswith("../"):
        return None
    return chemin + "/" if cible.endswith("/") else chemin


def lire_cartes(texte):
    """Les objets « imports » des <script type="importmap"> lisibles d'un HTML, dans l'ordre."""
    for genre, _, _, contenu in scripts(HTML_COMMENTAIRE.sub(garder_sauts, texte)):
        if genre != "importmap":
            continue
        try:
            donnees = json.loads(contenu)
        except (ValueError, RecursionError):
            continue
        imports = donnees.get("imports") if isinstance(donnees, dict) else None
        if isinstance(imports, dict):
            yield imports


def cartes_d_import(textes, servie=None):
    """textes : chemin -> texte. Réunit les cartes d'import des HTML, par ordre de chemin ;
    bornes : les préfixes à cible « / » sous une racine servie, dont rien ne sort."""
    exactes, prefixes, bornes = {}, {}, set()
    for rel in sorted(r for r in textes if r.lower().endswith(EXT_HTML)):
        for imports in lire_cartes(textes[rel]):
            for cle, cible in imports.items():
                chemin = cible_de_carte(posixpath.dirname(rel), cible, servie)
                if not cle or chemin is None:
                    continue
                servi = servie is not None and cible.startswith("/")
                if not cle.endswith("/"):
                    # La racine servie elle-même n'est pas un module : clé prise, sans cible.
                    seule = servi and not dedans(chemin, servie)
                    exactes.setdefault(cle, None if seule else chemin)
                elif chemin.endswith("/") and cle not in prefixes:
                    prefixes[cle] = chemin
                    if servi:
                        bornes.add(cle)
    return {"exactes": exactes, "bornes": bornes,
            "prefixes": sorted(prefixes.items(), key=lambda e: (-len(e[0]), e[0]))}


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


def imports_py(rel, texte, ensemble, carte=None, servie=None):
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


def analysable(rel):
    return posixpath.splitext(rel)[1].lower() in ANALYSEURS


def analyser(rel, texte, ensemble, carte=None, servie=None):
    """Rend [(ligne, fichier visé)] pour un fichier dont l'extension est connue, sinon [] ;
    carte : celle de cartes_d_import, pour les spécificateurs nus ; servie : racine servie."""
    fonction = ANALYSEURS.get(posixpath.splitext(rel)[1].lower())
    return fonction(rel, texte, ensemble, carte, servie) if fonction else []
