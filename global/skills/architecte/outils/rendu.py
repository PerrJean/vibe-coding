"""Sortie texte de la carte de structure, sur une page. Module de carte.py.

    from rendu import rendre_texte
    rendre_texte(carte, erreur_git)  ->  texte

carte : le dictionnaire rendu par --json. Sections : en-tête, blocs (du plus fort pourcentage au
plus faible), poids servi par entrée, les cinq plus proches, hors carte, dépendances,
doublons, hotspots de --depuis.
"""

NON_COMPTE = ("Racine servie : %s. Non compté : fichiers ajoutés par un script "
              "d'enregistrement (manifeste, icônes, service worker) ; le contrôle de poids du "
              "projet fait foi.")
SANS_GIT = "--depuis : aucun dépôt git lu, modifications non comptées."


def colonne(b, cle):
    servi = b.get("servi") if cle == "octets" else None
    valeur = "%d" % (servi["octets"] if servi else b[cle])
    if cle in b["budgets"]:
        valeur += "/%d" % b["budgets"][cle]["budget"]
    if cle == "octets" and b["compression"] == "gzip":
        valeur += " gz"
    return valeur + (" servi" if servi else "")


def section_blocs(blocs):
    tri = sorted(blocs, key=lambda b: (-(b["pct_max"] if b["pct_max"] is not None else -1),
                                       -b["lignes"], b["nom"]))
    largeur = min(max([len(b["nom"]) for b in blocs] + [4]), 40)
    commits = any("commits" in b for b in blocs)
    gabarit = "  %-*s  %-11s %5s %8s %14s %18s" + (" %7s" if commits else "") + "  %s"
    titres = ("bloc", "état", "%", "fichiers", "lignes", "octets") \
        + (("commits",) if commits else ()) + ("plus gros fichier",)
    lignes = ["Blocs, du plus fort pourcentage au plus faible :", gabarit % ((largeur,) + titres)]
    for b in tri:
        g, gros = b["plus_gros"], "-"
        if g:
            gros = "%s (%d l.%s)" % (g["chemin"], g["lignes"],
                                     "" if g["pct"] is None else ", %d %%" % g["pct"])
        valeurs = (b["nom"], b["etat"], "-" if b["pct_max"] is None else b["pct_max"],
                   b["fichiers"], colonne(b, "lignes"), colonne(b, "octets")) \
            + ((b.get("commits", "-"),) if commits else ()) + (gros,)
        lignes.append(gabarit % ((largeur,) + valeurs))
    return lignes


def section_servi(blocs, servie=None):
    servis = [b for b in blocs if b.get("servi")]
    if not servis:
        return []
    lignes = ["Poids servi, par entrée :"]
    for b in servis:
        s = b["servi"]
        lourds = ", ".join("%s %d (%d %%)" % (l["chemin"], l["octets"], l["pct"])
                           for l in s["lourds"])
        lignes.append("  %s : %d%s, %d fichier(s), socle %d %%, plus lourds : %s"
                      % (b["nom"], s["octets"], " gz" if b["compression"] == "gzip" else "",
                         s["fichiers"], s["socle_pct"], lourds))
    if servie:
        lignes.append(NON_COMPTE % (". (racine du dépôt)" if servie == "." else servie))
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
    if paires is None:
        return ["Doublons : non calculés (--paires 0)."]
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


def section_depuis(depuis):
    if not depuis["git"]:
        return [SANS_GIT]
    hotspots = depuis["hotspots"]
    titre = "Hotspots depuis le %s, commits × lignes actuelles" % depuis["date"]
    return [titre + (" :" if hotspots else " : aucun.")] + [
        "  %s : %d commit(s) × %d l. = %d" % (h["chemin"], h["commits"], h["lignes"],
                                              h["produit"]) for h in hotspots]


def plafond_en_texte(plafond):
    if isinstance(plafond, dict):
        return ", ".join("%s %s" % (cle, "aucun" if plafond[cle] is None else plafond[cle])
                         for cle in sorted(plafond)) or "aucun"
    return "%d lignes" % plafond if plafond else "aucun"


def rendre_texte(carte, erreur_git=None):
    source = ("lus par git ls-files" if carte["source"] == "git" else
              "lus sur le disque, hors dossiers cachés et node_modules (aucun suivi par git)")
    if erreur_git:
        source = "(git en erreur : %s ; lus sur le disque, hors dossiers cachés et " \
                 "node_modules)" % erreur_git
    lignes = ["Carte de structure : %d fichier(s) %s." % (carte["fichiers"], source),
              "%d bloc(s), plafond par fichier : %s, seuil d'alerte : %d %%."
              % (len(carte["blocs"]), plafond_en_texte(carte["plafond_lignes"]),
                 carte["seuil"])]
    if carte["sans_blocs"]:
        lignes.append("Aucun fichier de blocs : un bloc par dossier de premier niveau. "
                      "Déclarez les blocs et leurs budgets dans blocs.json (format : en-tête "
                      "de carte.py).")
    sections = [section_blocs(carte["blocs"]),
                section_servi(carte["blocs"], carte.get("racine_servie")),
                sections_courtes(carte), section_dependances(carte),
                section_doublons(carte["doublons"])]
    if "depuis" in carte:
        sections.append(section_depuis(carte["depuis"]))
    for section in sections:
        if section:
            lignes += [""] + section
    return "\n".join(lignes)
