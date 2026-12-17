"""Lecture et validation de blocs.json : les blocs déclarés, leurs budgets. Module de carte.py.

    from blocs import (ErreurUsage, charger_blocs, blocs_par_defaut, verifier_entrees,
                       verifier_racine_servie)
    charger_blocs(chemin)  ->  (plafond_lignes de tête, blocs validés, racine servie)
    blocs_par_defaut(fichiers)  ->  un bloc par dossier de premier niveau
    verifier_entrees(blocs, mesures)  ->  rien, ou ErreurUsage
    verifier_racine_servie(servie, mesures)  ->  rien, ou ErreurUsage

Racine servie : champ de tête « racine_servie », mis en forme par posixpath.normpath (« . » : la
racine du dépôt), None si absent ou null.

Format du fichier et règles de chaque champ : en-tête de carte.py. Toute déclaration mal formée
lève ErreurUsage, que carte.py rend en code 2.
"""
import json
import posixpath
import re

BUDGETS = ("lignes", "octets")
JETONS = {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*", "?": "[^/]"}


class ErreurUsage(Exception):
    """Erreur d'usage : code 2, message sur stderr."""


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


def racine_servie_valide(valeur):
    if valeur is None:
        return None
    if (not isinstance(valeur, str) or not valeur or "\\" in valeur
            or valeur.startswith("/")):
        raise ErreurUsage("racine_servie doit être un chemin relatif non vide en « / »")
    forme = posixpath.normpath(valeur)
    if forme == ".." or forme.startswith("../"):
        raise ErreurUsage("racine_servie ne doit pas sortir de la racine du dépôt : %s" % valeur)
    return forme


def charger_blocs(chemin):
    """Rend (plafond_lignes de tête, tel que déclaré ; blocs validés ; racine servie)."""
    try:
        with open(chemin, encoding="utf-8-sig") as f:
            donnees = json.load(f)
    except (OSError, ValueError, RecursionError) as erreur:
        raise ErreurUsage("fichier des blocs illisible (%s) : %s" % (chemin, erreur))
    if not isinstance(donnees, dict) or not isinstance(donnees.get("blocs"), list):
        raise ErreurUsage("fichier des blocs : un objet avec une liste « blocs » est attendu")
    plafond = plafond_de_tete(donnees.get("plafond_lignes"))
    servie = racine_servie_valide(donnees.get("racine_servie"))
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
    return plafond, blocs, servie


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


def verifier_racine_servie(servie, mesures):
    if servie is not None and not any(servie == "." or f.startswith(servie + "/")
                                      for f in mesures):
        raise ErreurUsage("racine_servie : aucun fichier lu sous ce dossier : %s" % servie)
