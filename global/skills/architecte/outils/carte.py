"""Carte de structure d'un projet : ses blocs, mesurés face à leur budget, sur une page.

    python carte.py [--racine DIR] [--blocs FICHIER] [--plafond-lignes N] [--seuil P] [--json]

Fichiers lus, sous la racine (défaut : dossier courant) : ceux de « git ls-files » si un dépôt
y suit des fichiers (source « git »), sinon ceux du disque hors dossiers cachés et
node_modules (source « disque »). git est pris dans les seules entrées absolues de PATH, hors
de la racine. Un dépôt présent (« .git » en remontant) mais git introuvable ou en échec :
lecture du disque, et le texte dit « git en erreur » (stderr avec --json). Un fichier n'est gardé que si son chemin réel vaut son chemin attendu sous la racine
résolue : liens et jonctions sont écartés, qu'ils mènent dehors ou dedans. Lignes : nombre de
« \\n ». Un fichier binaire (octet nul dans ses 8 premiers Ko) compte ses octets, 0 ligne, et
n'est pas confronté au plafond.
Blocs : blocs.json à la racine s'il existe ; sinon un bloc par dossier de premier niveau, plus
« racine » pour ses fichiers, sans budget. Seuil d'alerte par défaut : 80 (%).
--plafond-lignes prime sur plafond_lignes. Imports : voir l'en-tête de imports.py, à côté.

Fichier des blocs, JSON ; tout champ est facultatif sauf nom et chemins :
    {"plafond_lignes": 500,
     "blocs": [{"nom": "accueil", "role": "écran d'accueil", "chemins": ["app/accueil/**"],
                "lignes": 1500, "octets": 100000, "compression": "gzip",
                "depend_de": ["commun"]}]}
- plafond_lignes : lignes au plus par fichier. nom : unique. role : une phrase.
- chemins : motifs relatifs à la racine, en « / » : « * » sans « / », « ** » pour tout
  sous-dossier, « ? » pour un caractère, « dossier/ » pour tout le dossier. Un fichier va au
  premier bloc dont un motif le couvre.
- lignes, octets : budgets du bloc, entiers positifs ; compression « gzip » : octets mesurés
  sur le contenu concaténé puis compressé.
- depend_de : blocs existants que ce bloc peut importer ; tout autre import est « hors du sens
  déclaré ».

Sortie : une page (source et nombre de fichiers, blocs du plus fort pourcentage au plus
faible, les cinq mesures les plus proches de leur budget, hors carte, dépendances hors du sens
déclaré, doublons de six lignes ; une fenêtre présente dans plus de 10 fichiers est ignorée).
--json rend les mêmes données : blocs, plus_proches, hors_carte, dependances, doublons,
sans_blocs, fichiers, plafond_lignes, seuil, source.
Codes : 0 carte rendue, quels que soient les pourcentages ; 2 erreur d'usage (racine absente,
JSON illisible, bloc mal formé, nom en double, depend_de inconnu, seuil négatif).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import zlib

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
from imports import analyser  # noqa: E402

DEPASSE, ALERTE, OK, SANS = "dépassé", "alerte", "ok", "sans budget"
BUDGETS = ("lignes", "octets")
FENETRE, FENETRE_CARACTERES, COPIES_MAX = 6, 120, 10
TETE_BINAIRE = 8192
JETONS = {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*", "?": "[^/]"}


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
    if options.seuil < 0:
        raise ErreurUsage("--seuil doit être positif ou nul")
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
    blocs = [valider_bloc(b, i + 1) for i, b in enumerate(donnees["blocs"])]
    noms = [b["nom"] for b in blocs]
    doubles = sorted({n for n in noms if noms.count(n) > 1})
    if doubles:
        raise ErreurUsage("nom de bloc en double : %s" % ", ".join(doubles))
    for b in blocs:
        inconnus = [n for n in b["depend_de"] or [] if n not in noms]
        if inconnus:
            raise ErreurUsage("bloc %s : depend_de vise un bloc inconnu : %s"
                              % (b["nom"], ", ".join(inconnus)))
    return plafond, blocs


def motif_en_regex(motif):
    if motif.endswith("/"):
        motif += "**"
    morceaux = re.findall(r"\*\*/|\*\*|\*|\?|[^*?]+", motif)
    return re.compile("".join(JETONS.get(m) or re.escape(m) for m in morceaux) + r"\Z")


def blocs_par_defaut(fichiers):
    dossiers = sorted({f.split("/", 1)[0] for f in fichiers if "/" in f})
    blocs = [{"nom": d, "chemins": [d + "/**"]} for d in dossiers]
    if any("/" not in f for f in fichiers):
        blocs.append({"nom": "(racine)" if "racine" in dossiers else "racine", "chemins": ["*"]})
    return [valider_bloc(b, i + 1) for i, b in enumerate(blocs)]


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


def lister_git(racine):
    """Rend (fichiers suivis, erreur) ; erreur : None, ou le motif d'un git en échec dans un
    dépôt (git introuvable, code non nul autre que « not a git repository »)."""
    if not dans_un_depot(racine):
        return [], None
    git = trouver_git(os.path.realpath(racine))
    if not git:
        return [], "git introuvable"
    env = dict((k, v) for k, v in os.environ.items() if not k.startswith("GIT_"))
    env.update(LC_ALL="C", LANGUAGE="C")
    try:
        r = subprocess.run([git, "-c", "core.fsmonitor=false", "-C", racine, "ls-files", "-z"],
                           capture_output=True, env=env)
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
    """empreintes : chemin -> {empreinte: ligne}. Rend les cinq paires les plus partagées ;
    une empreinte présente dans plus de COPIES_MAX fichiers est ignorée."""
    par_empreinte = {}
    for chemin in sorted(empreintes):
        for h, ligne in empreintes[chemin].items():
            par_empreinte.setdefault(h, []).append((chemin, ligne))
    paires = {}
    for occurrences in par_empreinte.values():
        if len(occurrences) > COPIES_MAX:
            continue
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
        contenu, taille, texte, binaire = lire(racine, rel)
        rang = next((i for i, b in enumerate(blocs) if any(m.match(rel) for m in b["motifs"])),
                    None)
        mesures[rel] = {"bloc": rang, "octets": taille, "binaire": binaire,
                        "lignes": contenu.count(b"\n") if contenu and not binaire else 0}
        if rang in compresseurs and contenu:
            tailles_gz[rang] += len(compresseurs[rang].compress(contenu))
        if texte is not None:
            imports_par_fichier[rel] = analyser(rel, texte, ensemble)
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
        confronte = plafond and not mesures[f]["binaire"]
        gros = {"chemin": f, "lignes": n, "pct": pct(n, plafond) if confronte else None}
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
                      for f, m in mesures.items() if not m["binaire"]]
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
    sans_blocs = not os.path.isfile(chemin_blocs)
    plafond, blocs = (None, None) if sans_blocs else charger_blocs(chemin_blocs)
    fichiers, source, erreur_git = lister_fichiers(racine)
    blocs = blocs_par_defaut(fichiers) if sans_blocs else blocs
    plafond = options.plafond_lignes or plafond
    mesures, tailles_gz, imports_par_fichier, empreintes = parcourir(racine, fichiers, blocs)
    blocs_mesures = [mesurer_bloc(i, b, mesures, tailles_gz, plafond, options.seuil)
                     for i, b in enumerate(blocs)]
    carte = {"blocs": blocs_mesures,
             "plus_proches": plus_proches(blocs_mesures, mesures, plafond),
             "hors_carte": hors_carte(mesures),
             "dependances": dependances(blocs_mesures, mesures, imports_par_fichier),
             "doublons": doublons(empreintes), "sans_blocs": sans_blocs,
             "fichiers": len(fichiers), "plafond_lignes": plafond, "seuil": options.seuil,
             "source": source}
    return carte, erreur_git


def avec_budget(b, cle):
    valeur = "%d" % b[cle]
    if cle in b["budgets"]:
        valeur += "/%d" % b["budgets"][cle]["budget"]
    return valeur + (" gz" if cle == "octets" and b["compression"] == "gzip" else "")


def section_blocs(blocs):
    tri = sorted(blocs, key=lambda b: (-(b["pct_max"] if b["pct_max"] is not None else -1),
                                       -b["lignes"], b["nom"]))
    largeur = min(max([len(b["nom"]) for b in blocs] + [4]), 40)
    gabarit = "  %-*s  %-11s %5s %8s %14s %18s  %s"
    lignes = ["Blocs, du plus fort pourcentage au plus faible :",
              gabarit % (largeur, "bloc", "état", "%", "fichiers", "lignes", "octets",
                         "plus gros fichier")]
    for b in tri:
        g, gros = b["plus_gros"], "-"
        if g:
            gros = "%s (%d l.%s)" % (g["chemin"], g["lignes"],
                                     "" if g["pct"] is None else ", %d %%" % g["pct"])
        lignes.append(gabarit % (largeur, b["nom"], b["etat"],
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


def rendre_texte(carte, erreur_git=None):
    plafond = carte["plafond_lignes"]
    source = ("lus par git ls-files" if carte["source"] == "git" else
              "lus sur le disque, hors dossiers cachés et node_modules (aucun suivi par git)")
    if erreur_git:
        source = "(git en erreur : %s ; lus sur le disque, hors dossiers cachés et " \
                 "node_modules)" % erreur_git
    lignes = ["Carte de structure : %d fichier(s) %s." % (carte["fichiers"], source),
              "%d bloc(s), plafond par fichier : %s, seuil d'alerte : %d %%."
              % (len(carte["blocs"]), "%d lignes" % plafond if plafond else "aucun",
                 carte["seuil"])]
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
        carte, erreur_git = construire_carte(options)
    except ErreurUsage as erreur:
        print("carte.py : erreur : %s" % erreur, file=sys.stderr)
        return 2
    if erreur_git and options.json:
        print("carte.py : git en erreur : %s ; lus sur le disque" % erreur_git, file=sys.stderr)
    print(json.dumps(carte, ensure_ascii=False, indent=2) if options.json
          else rendre_texte(carte, erreur_git))
    return 0


if __name__ == "__main__":
    sys.exit(main())
