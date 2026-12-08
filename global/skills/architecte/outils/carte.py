"""Carte de structure d'un projet : ses blocs, mesurés face à leur budget, sur une page.

    python carte.py [--racine DIR] [--blocs FICHIER] [--plafond-lignes N] [--seuil P] [--json]

Fichiers lus, sous la racine (défaut : dossier courant) et jamais au-delà, liens exclus : ceux
de « git ls-files » si un dépôt y suit des fichiers, sinon ceux du disque hors dossiers cachés
et node_modules. Lignes : nombre de « \\n ». Blocs : blocs.json à la racine s'il existe ;
sinon un bloc par dossier de premier niveau, plus « racine » pour ses fichiers, sans budget.
Seuil d'alerte par défaut : 80 (%). --plafond-lignes prime sur plafond_lignes.

Fichier des blocs, JSON ; tout champ est facultatif sauf nom et chemins :
    {"plafond_lignes": 500,
     "blocs": [{"nom": "accueil", "role": "écran d'accueil", "chemins": ["app/accueil/**"],
                "lignes": 1500, "octets": 100000, "compression": "gzip",
                "depend_de": ["commun"]}]}
- plafond_lignes : lignes au plus par fichier. role : une phrase.
- chemins : motifs relatifs à la racine, en « / » : « * » sans « / », « ** » pour tout
  sous-dossier, « ? » pour un caractère, « dossier/ » pour tout le dossier. Un fichier va au
  premier bloc dont un motif le couvre.
- lignes, octets : budgets du bloc, entiers positifs ; compression « gzip » : octets mesurés
  sur le contenu concaténé puis compressé.
- depend_de : blocs que ce bloc peut importer ; tout autre import est « hors du sens déclaré ».

Sortie : une page (blocs du plus fort pourcentage au plus faible, les cinq mesures les plus
proches de leur budget, hors carte, dépendances hors du sens déclaré, doublons de six lignes) ;
--json rend les mêmes données. Codes : 0 carte rendue, quels que soient les pourcentages ;
2 erreur d'usage (racine absente, JSON illisible, bloc mal formé).
"""
import argparse
import bisect
import json
import os
import posixpath
import re
import subprocess
import sys
import zlib

DEPASSE, ALERTE, OK, SANS = "dépassé", "alerte", "ok", "sans budget"
BUDGETS = ("lignes", "octets")
FENETRE, FENETRE_CARACTERES = 6, 120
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
JETONS = {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*", "?": "[^/]"}
VARIABLES_GIT = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR")


class ErreurUsage(Exception):
    """Erreur d'usage : code 2, message sur stderr."""


def lire_arguments(argv):
    p = argparse.ArgumentParser(prog="carte.py", description="Carte de structure d'un projet.")
    p.add_argument("--racine", default=".", help="dossier du projet (défaut : dossier courant)")
    p.add_argument("--blocs", help="fichier des blocs (défaut : blocs.json à la racine)")
    p.add_argument("--plafond-lignes", type=int, help="lignes au plus par fichier")
    p.add_argument("--seuil", type=int, default=80, help="pourcentage d'alerte (défaut : 80)")
    p.add_argument("--json", action="store_true", help="rendre les données en JSON")
    options = p.parse_args(argv)
    if not os.path.isdir(options.racine):
        raise ErreurUsage("racine absente : %s" % options.racine)
    entier_positif(options.plafond_lignes, "--plafond-lignes")
    return options


def entier_positif(valeur, quoi):
    if valeur is not None and (isinstance(valeur, bool) or not isinstance(valeur, int)
                               or valeur <= 0):
        raise ErreurUsage("%s doit être un entier positif" % quoi)
    return valeur


def liste_de_textes(valeur, quoi, vide_permis):
    if (not isinstance(valeur, list) or not all(isinstance(v, str) and v for v in valeur)
            or not (valeur or vide_permis)):
        raise ErreurUsage("%s doit être une liste de textes non vides" % quoi)
    return valeur


def valider_bloc(bloc, rang):
    if not isinstance(bloc, dict) or not isinstance(bloc.get("nom"), str) or not bloc["nom"]:
        raise ErreurUsage("bloc n° %d : un objet avec un « nom » est attendu" % rang)
    nom = bloc["nom"]
    if "chemins" not in bloc:
        raise ErreurUsage("bloc %s : « chemins » manque" % nom)
    if bloc.get("compression") not in (None, "gzip"):
        raise ErreurUsage("bloc %s : seule la compression « gzip » est connue" % nom)
    propre = {"nom": nom, "role": bloc.get("role"), "compression": bloc.get("compression"),
              "chemins": liste_de_textes(bloc["chemins"], "bloc %s : chemins" % nom, False),
              "depend_de": bloc.get("depend_de")}
    if propre["depend_de"] is not None:
        liste_de_textes(propre["depend_de"], "bloc %s : depend_de" % nom, True)
    for cle in BUDGETS:
        propre[cle] = entier_positif(bloc.get(cle), "bloc %s : %s" % (nom, cle))
    propre["motifs"] = [motif_en_regex(m) for m in propre["chemins"]]
    return propre


def charger_blocs(chemin):
    """Rend (plafond_lignes, blocs validés)."""
    try:
        with open(chemin, encoding="utf-8-sig") as f:
            donnees = json.load(f)
    except (OSError, ValueError) as erreur:
        raise ErreurUsage("fichier des blocs illisible (%s) : %s" % (chemin, erreur))
    if not isinstance(donnees, dict) or not isinstance(donnees.get("blocs"), list):
        raise ErreurUsage("fichier des blocs : un objet avec une liste « blocs » est attendu")
    plafond = entier_positif(donnees.get("plafond_lignes"), "plafond_lignes")
    return plafond, [valider_bloc(b, i + 1) for i, b in enumerate(donnees["blocs"])]


def motif_en_regex(motif):
    if motif.endswith("/"):
        motif += "**"
    morceaux = re.findall(r"\*\*/|\*\*|\*|\?|[^*?]+", motif)
    return re.compile("".join(JETONS.get(m) or re.escape(m) for m in morceaux) + r"\Z")


def blocs_par_defaut(fichiers):
    blocs = [{"nom": d, "chemins": [d + "/**"]}
             for d in sorted({f.split("/", 1)[0] for f in fichiers if "/" in f})]
    if any("/" not in f for f in fichiers):
        blocs.append({"nom": "racine", "chemins": ["*"]})
    return [valider_bloc(b, i + 1) for i, b in enumerate(blocs)]


def lister_git(racine):
    env = {k: v for k, v in os.environ.items() if k not in VARIABLES_GIT}
    try:
        r = subprocess.run(["git", "-C", racine, "ls-files", "-z"], capture_output=True, env=env)
    except OSError:
        return []
    return [n for n in r.stdout.decode("utf-8", "replace").split("\0") if n and not r.returncode]


def lister_fichiers(racine):
    """Fichiers réguliers sous la racine, chemins relatifs en « / », triés."""
    fichiers, garde = lister_git(racine), set()
    for dossier, sous, noms in ([] if fichiers else os.walk(racine)):
        sous[:] = [d for d in sous if not d.startswith(".") and d != "node_modules"]
        rel = os.path.relpath(dossier, racine).replace(os.sep, "/")
        fichiers.extend(("" if rel == "." else rel + "/") + n for n in noms)
    for rel in fichiers:
        complet = os.path.join(racine, *rel.split("/"))
        if ".." not in rel.split("/") and not os.path.islink(complet) and os.path.isfile(complet):
            garde.add(rel)
    return sorted(garde)


def lire(racine, rel):
    """Rend (contenu en octets ou None si illisible, taille, texte ou None si non décodable)."""
    complet, contenu, taille, texte = os.path.join(racine, *rel.split("/")), None, 0, None
    try:
        taille = os.path.getsize(complet)
        with open(complet, "rb") as f:
            contenu = f.read()
        taille = len(contenu)
        texte = None if b"\0" in contenu else contenu.decode("utf-8-sig")
    except (OSError, UnicodeDecodeError):
        pass
    return contenu, taille, texte


def premier(candidats, ensemble):
    return next((c for c in candidats if c in ensemble), None)


def numeroteur(texte):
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
    """Fichiers du projet visés par un import Python : depuis la racine, puis le dossier du
    fichier ; un import relatif part du dossier du fichier."""
    parties = rel.split("/")[:-1]
    monte = len(points) - 1
    if monte > len(parties):
        return []
    bases = ["/".join(parties[:len(parties) - monte])] if points else ["", "/".join(parties)]
    for base in bases:
        chemin = posixpath.join(base, module.replace(".", "/")) if module else base
        candidats = [posixpath.join(chemin, n) for n in noms] + ([chemin] if module else [])
        trouves = [premier([posixpath.normpath(c + s) for s in (".py", "/__init__.py")],
                           ensemble) for c in candidats]
        if any(trouves):
            return [t for t in trouves if t]
    return []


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


def fenetres(texte):
    """Empreinte de chaque fenêtre de six lignes non vides -> numéro de sa première ligne."""
    utiles = [(n, l.strip()) for n, l in enumerate(texte.split("\n"), 1) if l.strip()]
    rendu = {}
    for k in range(len(utiles) - FENETRE + 1):
        morceau = utiles[k:k + FENETRE]
        if sum(len(l) for _, l in morceau) >= FENETRE_CARACTERES:
            rendu.setdefault(hash("\n".join(l for _, l in morceau)), morceau[0][0])
    return rendu


def doublons(empreintes):
    """empreintes : chemin -> {empreinte: ligne}. Rend les cinq paires les plus partagées."""
    par_empreinte = {}
    for chemin in sorted(empreintes):
        for h, ligne in empreintes[chemin].items():
            par_empreinte.setdefault(h, []).append((chemin, ligne))
    paires = {}
    for occurrences in par_empreinte.values():
        for i, (a, la) in enumerate(occurrences):
            for b, lb in occurrences[i + 1:]:
                compte = paires.setdefault((a, b), [0, la, lb])
                compte[0] += 1
                if la < compte[1]:
                    compte[1:] = [la, lb]
    tri = sorted(paires.items(), key=lambda e: (-e[1][0], e[0]))[:5]
    return [{"a": a, "b": b, "fenetres": n, "ligne_a": la, "ligne_b": lb}
            for (a, b), (n, la, lb) in tri]


def parcourir(racine, fichiers, blocs):
    """Lit chaque fichier une fois. Rend (mesures, tailles gzip par bloc, imports, empreintes)."""
    ensemble, mesures, imports_par_fichier, empreintes = set(fichiers), {}, {}, {}
    compresseurs = {i: zlib.compressobj(9, zlib.DEFLATED, 31) for i, b in enumerate(blocs)
                    if b["compression"] == "gzip"}
    tailles_gz = dict.fromkeys(compresseurs, 0)
    for rel in fichiers:
        contenu, taille, texte = lire(racine, rel)
        rang = next((i for i, b in enumerate(blocs) if any(m.match(rel) for m in b["motifs"])),
                    None)
        mesures[rel] = {"bloc": rang, "octets": taille,
                        "lignes": contenu.count(b"\n") if contenu else 0}
        if rang in compresseurs and contenu:
            tailles_gz[rang] += len(compresseurs[rang].compress(contenu))
        if texte is not None:
            analyseur = ANALYSEURS.get(posixpath.splitext(rel)[1].lower())
            imports_par_fichier[rel] = analyseur(rel, texte, ensemble) if analyseur else []
            empreintes[rel] = fenetres(texte)
    for rang, compresseur in compresseurs.items():
        tailles_gz[rang] += len(compresseur.flush())
    return mesures, tailles_gz, imports_par_fichier, empreintes


def pct(mesure, budget):
    return mesure * 100 // budget


def plus_gros(fichiers, mesures):
    return sorted(fichiers, key=lambda f: (-mesures[f]["lignes"], -mesures[f]["octets"], f))


def mesurer_bloc(rang, bloc, mesures, tailles_gz, plafond, seuil):
    fichiers = [f for f, m in mesures.items() if m["bloc"] == rang]
    lignes = sum(mesures[f]["lignes"] for f in fichiers)
    bruts = sum(mesures[f]["octets"] for f in fichiers)
    octets = tailles_gz[rang] if rang in tailles_gz and fichiers else bruts
    budgets = {cle: {"budget": bloc[cle], "mesure": mesure, "pct": pct(mesure, bloc[cle])}
               for cle, mesure in (("lignes", lignes), ("octets", octets)) if bloc[cle]}
    haut = max(b["pct"] for b in budgets.values()) if budgets else None
    etat = SANS if haut is None else DEPASSE if haut >= 100 else ALERTE if haut >= seuil else OK
    gros = None
    if fichiers:
        f = plus_gros(fichiers, mesures)[0]
        n = mesures[f]["lignes"]
        gros = {"chemin": f, "lignes": n, "pct": pct(n, plafond) if plafond else None}
    return {"nom": bloc["nom"], "role": bloc["role"], "chemins": bloc["chemins"],
            "depend_de": bloc["depend_de"], "compression": bloc["compression"],
            "fichiers": len(fichiers), "lignes": lignes, "octets": octets,
            "octets_bruts": bruts, "budgets": budgets, "etat": etat, "pct_max": haut,
            "plus_gros": gros, "hors_sens": []}


def plus_proches(blocs_mesures, mesures, plafond):
    candidats = [dict(budget, quoi="bloc %s, %s" % (b["nom"], cle))
                 for b in blocs_mesures for cle, budget in sorted(b["budgets"].items())]
    if plafond:
        candidats += [{"quoi": "fichier %s, lignes" % f, "budget": plafond,
                       "mesure": m["lignes"], "pct": pct(m["lignes"], plafond)}
                      for f, m in mesures.items()]
    candidats.sort(key=lambda c: (-c["pct"], -c["mesure"], c["quoi"]))
    return [{"quoi": c["quoi"], "mesure": c["mesure"], "budget": c["budget"], "pct": c["pct"]}
            for c in candidats[:5]]


def hors_carte(mesures):
    dehors = [f for f, m in mesures.items() if m["bloc"] is None]
    return {"nombre": len(dehors),
            "plus_gros": [{"chemin": f, "lignes": mesures[f]["lignes"],
                           "octets": mesures[f]["octets"]}
                          for f in plus_gros(dehors, mesures)[:5]]}


def dependances(blocs_mesures, mesures, imports_par_fichier):
    """Une dépendance par couple de blocs distincts, avec son premier exemple ; remplit
    « hors_sens » des blocs qui déclarent depend_de."""
    vues = {}
    for f in sorted(imports_par_fichier):
        de = mesures[f]["bloc"]
        for ligne, cible in sorted(imports_par_fichier[f]):
            vers = mesures[cible]["bloc"]
            if de is None or vers is None or vers == de or (de, vers) in vues:
                continue
            vues[(de, vers)] = {"de": blocs_mesures[de]["nom"],
                                "vers": blocs_mesures[vers]["nom"], "fichier": f, "ligne": ligne}
    for (de, vers), d in sorted(vues.items()):
        permis = blocs_mesures[de]["depend_de"]
        if permis is not None and d["vers"] not in permis:
            blocs_mesures[de]["hors_sens"].append(d["vers"])
    return sorted(vues.values(), key=lambda d: (d["de"], d["vers"]))


def construire_carte(options):
    racine = os.path.abspath(options.racine)
    chemin_blocs = options.blocs or os.path.join(racine, "blocs.json")
    if options.blocs and not os.path.isfile(chemin_blocs):
        raise ErreurUsage("fichier des blocs absent : %s" % chemin_blocs)
    fichiers = lister_fichiers(racine)
    sans_blocs = not os.path.isfile(chemin_blocs)
    plafond, blocs = ((None, blocs_par_defaut(fichiers)) if sans_blocs
                      else charger_blocs(chemin_blocs))
    plafond = options.plafond_lignes or plafond
    mesures, tailles_gz, imports_par_fichier, empreintes = parcourir(racine, fichiers, blocs)
    blocs_mesures = [mesurer_bloc(i, b, mesures, tailles_gz, plafond, options.seuil)
                     for i, b in enumerate(blocs)]
    carte = {"blocs": blocs_mesures,
             "plus_proches": plus_proches(blocs_mesures, mesures, plafond),
             "hors_carte": hors_carte(mesures),
             "dependances": dependances(blocs_mesures, mesures, imports_par_fichier),
             "doublons": doublons(empreintes), "sans_blocs": sans_blocs}
    return carte, {"fichiers": len(fichiers), "plafond": plafond, "seuil": options.seuil}


def avec_budget(b, cle):
    valeur = "%d" % b[cle]
    if cle in b["budgets"]:
        valeur += "/%d" % b["budgets"][cle]["budget"]
    return valeur + (" gz" if cle == "octets" and b["compression"] == "gzip" else "")


def section_blocs(blocs):
    tri = sorted(blocs, key=lambda b: (-(b["pct_max"] if b["pct_max"] is not None else -1),
                                       -b["lignes"], b["nom"]))
    largeur = min(max([len(b["nom"]) for b in blocs] + [4]), 30)
    gabarit = "  %-*s  %-11s %5s %8s %14s %18s  %s"
    lignes = ["Blocs, du plus fort pourcentage au plus faible :",
              gabarit % (largeur, "bloc", "état", "%", "fichiers", "lignes", "octets",
                         "plus gros fichier")]
    for b in tri:
        g, gros = b["plus_gros"], "-"
        if g:
            gros = "%s (%d l.%s)" % (g["chemin"], g["lignes"],
                                     "" if g["pct"] is None else ", %d %%" % g["pct"])
        lignes.append(gabarit % (largeur, b["nom"][:largeur], b["etat"],
                                 "-" if b["pct_max"] is None else b["pct_max"], b["fichiers"],
                                 avec_budget(b, "lignes"), avec_budget(b, "octets"), gros))
    return lignes


def sections_courtes(carte):
    """Les cinq plus proches, hors carte."""
    proches, hors = carte["plus_proches"], carte["hors_carte"]
    lignes = ["Les cinq plus proches de leur budget :" if proches
              else "Les cinq plus proches : aucun budget ni plafond déclaré."]
    lignes += ["  %4d %%  %s : %d / %d" % (p["pct"], p["quoi"], p["mesure"], p["budget"])
               for p in proches]
    gros = ", ".join("%s (%d l.)" % (f["chemin"], f["lignes"]) for f in hors["plus_gros"])
    return lignes + ["", "Hors carte : %d fichier(s) ; les plus gros : %s"
                     % (hors["nombre"], gros) if hors["nombre"] else "Hors carte : aucun fichier."]


def section_doublons(paires):
    return ["Doublons (six lignes non vides identiques)"
            + (", paires les plus partagées :" if paires else " : aucun.")] + [
        "  %s:%d et %s:%d : %d fenêtre(s)"
        % (d["a"], d["ligne_a"], d["b"], d["ligne_b"], d["fenetres"]) for d in paires]


def section_dependances(carte):
    deps = carte["dependances"]
    fautes = [(b["nom"], v) for b in carte["blocs"] for v in b["hors_sens"]]
    lignes = ["Dépendances entre blocs : %d couple(s) (--json pour le détail)." % len(deps)]
    if fautes:
        lignes.append("Dépendances hors du sens déclaré (%d) :" % len(fautes))
        exemples = {(d["de"], d["vers"]): d for d in deps}
        for de, vers in fautes[:5]:
            d = exemples[(de, vers)]
            lignes.append("  %s -> %s, par exemple %s:%d" % (de, vers, d["fichier"], d["ligne"]))
        if len(fautes) > 5:
            lignes.append("  ... et %d autre(s)" % (len(fautes) - 5))
    return lignes


def rendre_texte(carte, contexte):
    plafond = contexte["plafond"]
    lignes = ["Carte de structure : %d fichier(s), %d bloc(s), plafond par fichier : %s, "
              "seuil d'alerte : %d %%."
              % (contexte["fichiers"], len(carte["blocs"]),
                 "%d lignes" % plafond if plafond else "aucun", contexte["seuil"])]
    if carte["sans_blocs"]:
        lignes.append("Aucun fichier de blocs : un bloc par dossier de premier niveau. "
                      "Déclarez les blocs et leurs budgets dans blocs.json (format : en-tête "
                      "de carte.py).")
    for section in (section_blocs(carte["blocs"]), sections_courtes(carte),
                    section_dependances(carte), section_doublons(carte["doublons"])):
        lignes += [""] + section
    return "\n".join(lignes)


def main(argv=None):
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError, OSError):
            pass
    try:
        options = lire_arguments(argv)
        carte, contexte = construire_carte(options)
    except ErreurUsage as erreur:
        print("carte.py : erreur : %s" % erreur, file=sys.stderr)
        return 2
    if options.json:
        print(json.dumps(carte, ensure_ascii=False, indent=2))
    else:
        print(rendre_texte(carte, contexte))
    return 0


if __name__ == "__main__":
    sys.exit(main())
