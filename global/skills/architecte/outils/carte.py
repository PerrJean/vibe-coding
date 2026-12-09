"""Carte de structure d'un projet : ses blocs, mesurés face à leur budget, sur une page.

    python carte.py [--racine DIR] [--blocs FICHIER] [--plafond-lignes N] [--seuil P]
                    [--paires N] [--doublons-blocs A,B] [--depuis AAAA-MM-JJ] [--json]

Fichiers lus, sous la racine (défaut : dossier courant) : ceux de « git ls-files » (source
« git »), sinon ceux du disque hors dossiers cachés et node_modules (source « disque ») ;
détail dans l'en-tête de fichiers.py. Dépôt présent mais git introuvable ou en échec : disque,
et le texte dit « git en erreur » (stderr avec --json). Lignes : nombre de « \\n ». Un
binaire (octet nul dans ses 8 premiers Ko) compte ses octets, 0 ligne, jamais de plafond.
Blocs : blocs.json à la racine s'il existe ; sinon un bloc par dossier de premier niveau, plus
« racine » pour ses fichiers, sans budget. Seuil d'alerte par défaut : 80 (%). Imports : voir
l'en-tête de imports.py (import maps, commentaires, imports de types compris).

Fichier des blocs, JSON ; tout champ est facultatif sauf nom et chemins ; null vaut absent,
sauf plafond_lignes d'un bloc :
    {"plafond_lignes": {".js": 400, ".css": null},
     "blocs": [{"nom": "accueil", "role": "écran d'accueil", "chemins": ["app/accueil/**"],
                "lignes": 1500, "octets": 60000, "compression": "gzip",
                "entree": "app/accueil/index.html", "plafond_lignes": 300,
                "doublons": false, "depend_de": ["commun"]}]}
- plafond_lignes de tête : entier positif, ou objet extension (« . » suivi d'au moins un
  caractère, comparée en minuscules au dernier suffixe du fichier, ".js") -> entier positif ou
  null. De bloc : entier positif, ou null (fichiers du bloc non confrontés). Plafond d'un
  fichier : celui de son bloc si le champ y est, sinon --plafond-lignes, sinon celui de tête
  (objet : la valeur de son extension ; absente ou null : non confronté). Hors carte :
  --plafond-lignes, puis la tête. Plus gros fichier d'un bloc : le plus fort pourcentage de
  son propre plafond (puis lignes, octets, chemin) ; aucun confronté : le plus de lignes.
- nom : unique. role : une phrase. chemins : motifs relatifs à la racine, en « / » : « * »
  sans « / », « ** » pour tout sous-dossier, « ? » pour un caractère, « dossier/ » pour tout
  le dossier. Un fichier va au premier bloc dont un motif le couvre.
- lignes, octets : budgets du bloc, entiers positifs. compression « gzip » : chaque fichier
  compressé seul (gzip 9, mtime 0, fichier vide : 0), fichier par fichier, puis la somme.
- entree : chemin en « / » d'un fichier lu et rangé dans ce bloc (sa page). Poids servi :
  l'entrée et tout ce qu'elle importe de proche en proche, tout bloc et hors carte compris,
  une fois chacun ; un HTML importé n'est ni compté ni suivi ; « import() » compte. Le budget
  octets se confronte au poids servi, le budget lignes aux fichiers du bloc. Socle : la part
  servie hors du bloc. Détail dans l'en-tête de poids.py.
- "doublons": false : fichiers du bloc écartés des doublons, sauf si --doublons-blocs le nomme.
- depend_de : blocs existants que ce bloc peut importer ; tout autre import est « hors du sens
  déclaré ».
Options : --plafond-lignes N prime sur la tête, pas sur un bloc. --paires N (défaut 5) : paires
de doublons rendues ; 0 : non calculés. --doublons-blocs a,b : seuls les fichiers de ces blocs
entrent dans les doublons, hors carte écartés. --depuis AAAA-MM-JJ : un seul « git log »,
commits depuis ce jour à minuit, heure locale, sans fusions ; par bloc, commits distincts sur
ses fichiers actuels ; hotspots : les cinq fichiers au plus fort commits × lignes actuelles
(produit nul exclu). Un fichier supprimé est ignoré ; renommé, il ne compte que depuis son
renommage. Sans dépôt git lu : une ligne le dit.

Sortie : une page (blocs du plus fort pourcentage au plus faible, poids servi par entrée, les
cinq plus proches de leur budget, hors carte, dépendances hors du sens déclaré, doublons de six
lignes, hotspots). --json rend les mêmes données : blocs (entree et servi pour un bloc à entrée, commits avec --depuis), plus_proches,
hors_carte, dependances, doublons (null avec --paires 0), sans_blocs, fichiers, plafond_lignes,
seuil, source, et depuis (date, git, hotspots) avec --depuis.
Codes : 0 carte rendue, quels que soient les pourcentages ; 2 erreur d'usage (racine absente,
JSON illisible, bloc ou champ mal formé, nom en double, depend_de ou bloc inconnu, entree hors
du bloc, seuil négatif, --paires négatif, date invalide).
"""
import argparse
import datetime
import json
import os
import posixpath
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
from doublons import doublons, fenetres, garde  # noqa: E402
from fichiers import journal_git, lire, lister_fichiers  # noqa: E402
from imports import analysable, analyser, cartes_d_import  # noqa: E402
from poids import poids_servi, taille_gz, taille_servie  # noqa: E402
from rendu import rendre_texte  # noqa: E402

DEPASSE, ALERTE, OK, SANS = "dépassé", "alerte", "ok", "sans budget"
BUDGETS = ("lignes", "octets")
JETONS = {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*", "?": "[^/]"}


class ErreurUsage(Exception):
    """Erreur d'usage : code 2, message sur stderr."""


def lire_arguments(argv):
    p = argparse.ArgumentParser(prog="carte.py", description="Carte de structure d'un projet.")
    p.add_argument("--racine", default=".", help="dossier du projet (défaut : dossier courant)")
    p.add_argument("--blocs", help="fichier des blocs (défaut : blocs.json à la racine)")
    p.add_argument("--plafond-lignes", type=int, help="lignes au plus par fichier")
    p.add_argument("--seuil", type=int, default=80, help="pourcentage d'alerte (défaut : 80)")
    p.add_argument("--paires", type=int, default=5, help="paires de doublons (défaut : 5)")
    p.add_argument("--doublons-blocs", help="blocs gardés pour les doublons, séparés par « , »")
    p.add_argument("--depuis", help="commits et hotspots depuis ce jour (AAAA-MM-JJ)")
    p.add_argument("--json", action="store_true", help="rendre les données en JSON")
    options = p.parse_args(argv)
    if not os.path.isdir(options.racine):
        raise ErreurUsage("racine absente : %s" % options.racine)
    if options.seuil < 0:
        raise ErreurUsage("--seuil doit être positif ou nul")
    if options.paires < 0:
        raise ErreurUsage("--paires doit être positif ou nul")
    entier_positif(options.plafond_lignes, "--plafond-lignes")
    if options.doublons_blocs is not None:
        options.doublons_blocs = [n.strip() for n in options.doublons_blocs.split(",")]
        if not all(options.doublons_blocs):
            raise ErreurUsage("--doublons-blocs : une liste de noms de blocs est attendue")
    if options.depuis is not None:
        try:
            if not re.match(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z", options.depuis):
                raise ValueError
            datetime.date(*[int(x) for x in options.depuis.split("-")])
        except ValueError:
            raise ErreurUsage("--depuis : date AAAA-MM-JJ attendue : %s" % options.depuis)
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


def plafond_de_tete(valeur):
    if not isinstance(valeur, dict):
        return entier_positif(valeur, "plafond_lignes")
    for cle, plafond in valeur.items():
        if not cle.startswith(".") or len(cle) < 2:
            raise ErreurUsage("plafond_lignes : extension « .x » attendue : %s" % cle)
        entier_positif(plafond, "plafond_lignes %s" % cle)
    return valeur


def valider_bloc(bloc, rang):
    if not isinstance(bloc, dict) or not isinstance(bloc.get("nom"), str) or not bloc["nom"]:
        raise ErreurUsage("bloc n° %d : un objet avec un « nom » est attendu" % rang)
    nom = bloc["nom"]
    if "chemins" not in bloc:
        raise ErreurUsage("bloc %s : « chemins » manque" % nom)
    if bloc.get("compression") not in (None, "gzip"):
        raise ErreurUsage("bloc %s : seule la compression « gzip » est connue" % nom)
    entree, sans_doublons = bloc.get("entree"), bloc.get("doublons")
    if entree is not None and (not isinstance(entree, str) or not entree or "\\" in entree
                               or entree.startswith("/")):
        raise ErreurUsage("bloc %s : entree doit être un chemin relatif en « / »" % nom)
    if sans_doublons is not None and not isinstance(sans_doublons, bool):
        raise ErreurUsage("bloc %s : doublons doit être un booléen" % nom)
    propre = {"nom": nom, "role": bloc.get("role"), "compression": bloc.get("compression"),
              "chemins": liste_de_textes(bloc["chemins"], "bloc %s : chemins" % nom, False),
              "depend_de": bloc.get("depend_de"), "entree": entree, "doublons": sans_doublons,
              "a_plafond": "plafond_lignes" in bloc,
              "plafond_lignes": entier_positif(bloc.get("plafond_lignes"),
                                               "bloc %s : plafond_lignes" % nom)}
    if propre["depend_de"] is not None:
        liste_de_textes(propre["depend_de"], "bloc %s : depend_de" % nom, True)
    for cle in BUDGETS:
        propre[cle] = entier_positif(bloc.get(cle), "bloc %s : %s" % (nom, cle))
    propre["motifs"] = [motif_en_regex(m) for m in propre["chemins"]]
    return propre


def charger_blocs(chemin):
    """Rend (plafond_lignes de tête, tel que déclaré ; blocs validés)."""
    try:
        with open(chemin, encoding="utf-8-sig") as f:
            donnees = json.load(f)
    except (OSError, ValueError, RecursionError) as erreur:
        raise ErreurUsage("fichier des blocs illisible (%s) : %s" % (chemin, erreur))
    if not isinstance(donnees, dict) or not isinstance(donnees.get("blocs"), list):
        raise ErreurUsage("fichier des blocs : un objet avec une liste « blocs » est attendu")
    plafond = plafond_de_tete(donnees.get("plafond_lignes"))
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


def verifier_entrees(blocs, mesures):
    for rang, b in enumerate(blocs):
        if b["entree"] is not None and mesures.get(b["entree"], {}).get("bloc", -1) != rang:
            raise ErreurUsage("bloc %s : entree n'est pas un fichier lu rangé dans ce bloc : %s"
                              % (b["nom"], b["entree"]))


def parcourir(racine, fichiers, blocs, garde_doublons):
    """Lit chaque fichier une fois. Rend (mesures, imports, empreintes) ; garde_doublons :
    fonction rang -> fichier gardé pour les doublons, ou None (doublons non calculés)."""
    ensemble, mesures, textes, empreintes = set(fichiers), {}, {}, {}
    for rel in fichiers:
        contenu, taille, texte, binaire = lire(racine, rel)
        rang = next((i for i, b in enumerate(blocs) if any(m.match(rel) for m in b["motifs"])),
                    None)
        mesures[rel] = {"bloc": rang, "octets": taille, "binaire": binaire,
                        "lignes": contenu.count(b"\n") if contenu and not binaire else 0}
        if rang is not None and blocs[rang]["compression"] == "gzip":
            mesures[rel]["gz"] = taille_gz(contenu)
        if texte is None:
            continue
        if analysable(rel):
            textes[rel] = texte
        if garde_doublons and garde_doublons(rang):
            empreintes[rel] = fenetres(texte)
    carte = cartes_d_import(textes)
    imports_par_fichier = {rel: analyser(rel, t, ensemble, carte) for rel, t in textes.items()}
    return mesures, imports_par_fichier, empreintes


def fixer_plafonds(mesures, blocs, option, tete):
    """Pose le plafond de chaque fichier (None : non confronté)."""
    par_ext = dict((k.lower(), v) for k, v in tete.items()) if isinstance(tete, dict) else None
    for rel, m in mesures.items():
        bloc = blocs[m["bloc"]] if m["bloc"] is not None else {"a_plafond": False}
        if m["binaire"] or bloc["a_plafond"]:
            m["plafond"] = None if m["binaire"] else bloc["plafond_lignes"]
        elif option or par_ext is None:
            m["plafond"] = option or tete
        else:
            m["plafond"] = par_ext.get(posixpath.splitext(rel)[1].lower())


def pct(mesure, budget):
    return mesure * 100 // budget


def plus_gros(fichiers, mesures):
    return sorted(fichiers, key=lambda f: (-mesures[f]["lignes"], -mesures[f]["octets"], f))


def plus_gros_du_bloc(fichiers, mesures):
    confrontes = [f for f in fichiers if mesures[f]["plafond"]]
    if not confrontes:
        f = plus_gros(fichiers, mesures)[0]
        return {"chemin": f, "lignes": mesures[f]["lignes"], "pct": None}
    rang = dict((f, pct(mesures[f]["lignes"], mesures[f]["plafond"])) for f in confrontes)
    f = min(confrontes, key=lambda f: (-rang[f], -mesures[f]["lignes"], -mesures[f]["octets"],
                                       f))
    return {"chemin": f, "lignes": mesures[f]["lignes"], "pct": rang[f]}


def mesurer_bloc(rang, bloc, mesures, seuil, servi):
    fichiers = [f for f, m in mesures.items() if m["bloc"] == rang]
    lignes = sum(mesures[f]["lignes"] for f in fichiers)
    bruts = sum(mesures[f]["octets"] for f in fichiers)
    octets = sum(mesures[f]["gz"] for f in fichiers) if bloc["compression"] else bruts
    confrontes = (("lignes", lignes), ("octets", servi["octets"] if servi else octets))
    budgets = {cle: {"budget": bloc[cle], "mesure": mesure, "pct": pct(mesure, bloc[cle])}
               for cle, mesure in confrontes if bloc[cle]}
    haut = max(b["pct"] for b in budgets.values()) if budgets else None
    etat = SANS if haut is None else DEPASSE if haut >= 100 else ALERTE if haut >= seuil else OK
    rendu = {"nom": bloc["nom"], "role": bloc["role"], "chemins": bloc["chemins"],
             "depend_de": bloc["depend_de"], "compression": bloc["compression"],
             "fichiers": len(fichiers), "lignes": lignes, "octets": octets,
             "octets_bruts": bruts, "budgets": budgets, "etat": etat, "pct_max": haut,
             "plus_gros": plus_gros_du_bloc(fichiers, mesures) if fichiers else None,
             "hors_sens": []}
    if servi:
        rendu.update(entree=bloc["entree"], servi=servi)
    return rendu


def plus_proches(blocs_mesures, mesures):
    candidats = [dict(budget, quoi="bloc %s, %s" % (b["nom"], cle))
                 for b in blocs_mesures for cle, budget in sorted(b["budgets"].items())]
    candidats += [{"quoi": "fichier %s, lignes" % f, "budget": m["plafond"],
                   "mesure": m["lignes"], "pct": pct(m["lignes"], m["plafond"])}
                  for f, m in mesures.items() if m["plafond"]]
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


def modifications(racine, date, source, mesures, blocs_mesures):
    """--depuis : remplit « commits » des blocs ; rend {date, git, hotspots}."""
    journal = journal_git(racine, date) if source == "git" else None
    if journal is None:
        return {"date": date, "git": False, "hotspots": []}
    par_fichier = dict((f, journal.get(f, set())) for f in mesures)
    for rang, b in enumerate(blocs_mesures):
        b["commits"] = len(set().union(*[c for f, c in par_fichier.items()
                                         if mesures[f]["bloc"] == rang]))
    produits = [(f, len(c), mesures[f]["lignes"]) for f, c in par_fichier.items()]
    tri = sorted((p for p in produits if p[1] * p[2]), key=lambda p: (-p[1] * p[2], p[0]))
    return {"date": date, "git": True,
            "hotspots": [{"chemin": f, "commits": n, "lignes": l, "produit": n * l}
                         for f, n, l in tri[:5]]}


def construire_carte(options):
    racine = os.path.abspath(options.racine)
    chemin_blocs = options.blocs or os.path.join(racine, "blocs.json")
    if options.blocs and not os.path.isfile(chemin_blocs):
        raise ErreurUsage("fichier des blocs absent : %s" % chemin_blocs)
    sans_blocs = not os.path.isfile(chemin_blocs)
    tete, blocs = (None, None) if sans_blocs else charger_blocs(chemin_blocs)
    fichiers, source, erreur_git = lister_fichiers(racine)
    blocs = blocs_par_defaut(fichiers) if sans_blocs else blocs
    choisis, noms = options.doublons_blocs, [b["nom"] for b in blocs]
    inconnus = [n for n in choisis or [] if n not in noms]
    if inconnus:
        raise ErreurUsage("--doublons-blocs : bloc inconnu : %s" % ", ".join(inconnus))
    garde_doublons = (lambda rang: garde(rang, blocs, choisis)) if options.paires else None
    mesures, imports_par_fichier, empreintes = parcourir(racine, fichiers, blocs, garde_doublons)
    verifier_entrees(blocs, mesures)
    fixer_plafonds(mesures, blocs, options.plafond_lignes, tete)
    blocs_mesures = []
    for rang, b in enumerate(blocs):
        servi = b["entree"] and poids_servi(
            b["entree"], rang, mesures, imports_par_fichier,
            taille_servie(racine, mesures, b["compression"] == "gzip"))
        blocs_mesures.append(mesurer_bloc(rang, b, mesures, options.seuil, servi or None))
    carte = {"blocs": blocs_mesures,
             "plus_proches": plus_proches(blocs_mesures, mesures),
             "hors_carte": hors_carte(mesures),
             "dependances": dependances(blocs_mesures, mesures, imports_par_fichier),
             "doublons": doublons(empreintes, options.paires) if options.paires else None,
             "sans_blocs": sans_blocs, "fichiers": len(fichiers),
             "plafond_lignes": options.plafond_lignes or tete, "seuil": options.seuil,
             "source": source}
    if options.depuis:
        carte["depuis"] = modifications(racine, options.depuis, source, mesures, blocs_mesures)
    return carte, erreur_git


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
