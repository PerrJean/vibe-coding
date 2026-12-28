# Modèle vibe-coding 4.8
"""Mode --ecart de cout_chantier.py : écart médian, coût par rôle et revue par tour, par méthode."""
import fractions
import math
import os
import re

FICHE = re.compile(r"\d{4}-.+\.md$")
CLOS = re.compile(r"clos\s+(\d{4}-\d\d-\d\d)$")
METHODES = ("skill complète", "texte seul", "session seule")
NON_NOTEE = "non notée"
LIGNE_ROLE = re.compile(r"\s+(\S+) : (\d+) \(\d+\)\s*$")

def lister(dossier):
    try:
        return sorted(os.listdir(dossier))
    except OSError:
        return []

def cellules(ligne):
    return [c.strip().strip("`").strip() for c in ligne.strip().strip("|").split("|")]

def premiere_rangee(lignes):
    """Première ligne de données du premier tableau, par nom de colonne."""
    tableau = []
    for ligne in lignes:
        if ligne.strip().startswith("|"):
            tableau.append(cellules(ligne))
            if len(tableau) == 3:
                return dict(zip([c.lower() for c in tableau[0]], tableau[2]))
        elif tableau:
            return None
    return None

def entier_positif(texte):
    return int(texte) if texte and re.fullmatch(r"\d+", texte) and int(texte) > 0 else None

def raison_ecart(lignes, estime, reel):
    """Première raison qui s'applique, sinon None (fiche retenue)."""
    for raison in ("non recomptée", "partielle"):
        if any(l.startswith("Mesure : " + raison) for l in lignes):
            return raison
    return "sans cout_reel" if reel is None else "sans cout_estime" if estime is None else None

def methode_de(lignes):
    """Dernière ligne « Méthode : » hors bloc de code ; absente ou inconnue : non notée."""
    valeur, en_code = "", False
    for ligne in lignes:
        if ligne.lstrip().startswith("```"):
            en_code = not en_code
        elif not en_code and ligne.startswith("Méthode :"):
            valeur = ligne[len("Méthode :"):]
    valeur = valeur.replace("`", "").strip().rstrip(". ")
    valeur = re.sub(r"\(.*\)$", "", valeur).rstrip(". ").casefold()
    return valeur if valeur in METHODES else NON_NOTEE

def roles_de(lignes, roles):
    """Dernier bloc « rôles : » non vide : {rôle: milliers}."""
    dernier, bloc = {}, None
    for ligne in lignes:
        if ligne.rstrip() == "rôles :":
            bloc = {}
            continue
        trouve = LIGNE_ROLE.match(ligne) if bloc is not None else None
        if trouve and trouve.group(1) in roles:
            bloc[trouve.group(1)] = int(trouve.group(2))
            dernier = bloc
        else:
            bloc = None
    return dernier

def tours_de(lignes):
    """Lignes numérotées du dernier tableau « Tour | Verdict » qui en a, hors bloc de code ; sinon 0."""
    tours, compte, en_code = 0, None, False
    for ligne in lignes:
        if ligne.lstrip().startswith("```"):
            en_code = not en_code
        if en_code or not ligne.lstrip().startswith("|"):
            compte = None
            continue
        rangee = cellules(ligne)
        if [c.casefold() for c in rangee[:2]] == ["tour", "verdict"]:
            compte = 0
        elif compte is not None and entier_positif(rangee[0]):
            compte += 1
            tours = compte
    return tours

def classer_fiche(chemin, numero, roles):
    """Chantier clos : ses chiffres et sa raison d'écart ; toute autre fiche : None."""
    try:
        with open(chemin, encoding="utf-8", errors="replace") as flux:
            lignes = flux.read().splitlines()
    except OSError:
        return None
    rangee = premiere_rangee(lignes) or {}
    clos = CLOS.match(rangee.get("statut", "")) if rangee.get("nature") == "chantier" else None
    if not clos:
        return None
    estime = entier_positif(rangee.get("cout_estime"))
    reel = entier_positif(rangee.get("cout_reel"))
    return {"numero": numero, "date": clos.group(1), "estime": estime, "reel": reel,
            "raison": raison_ecart(lignes, estime, reel),
            "methode": methode_de(lignes), "roles": roles_de(lignes, roles),
            "tours": tours_de(lignes)}

def format_ratio(ratio):
    centiemes = math.floor(ratio * 100 + fractions.Fraction(1, 2))
    return "×%d,%02d" % divmod(centiemes, 100)

def mediane(valeurs):
    valeurs = sorted(valeurs)
    milieu = len(valeurs) // 2
    return valeurs[milieu] if len(valeurs) % 2 else (valeurs[milieu - 1] + valeurs[milieu]) / 2

def pluriel(nombre):
    return "%d %s" % (nombre, "fiches" if nombre > 1 else "fiche")

def ligne_par_tour(fiches, total):
    """Revue par tour et nombre de tours, médianes des fiches qui ont les deux ; aucune : rien."""
    lues = [f for f in fiches if f["tours"] and "revue" in f["roles"]]
    if not lues:
        return []
    cout = mediane([fractions.Fraction(f["roles"]["revue"], f["tours"]) for f in lues])
    demis = int(2 * mediane([f["tours"] for f in lues]))
    return ["  revue par tour : %d, tours : %d%s (%s sur %d)" % (
        math.floor(cout + fractions.Fraction(1, 2)), demis // 2, ",5" if demis % 2 else "",
        pluriel(len(lues)), total)]

def lignes_roles(fiches, roles):
    """Médiane par rôle, en milliers, des fiches affichées qui ont un bloc."""
    avec_bloc = [f["roles"] for f in fiches if f["roles"]]
    if not avec_bloc:
        return ["rôles : aucun relevé"]
    lignes = ["rôles, médiane des fiches qui le portent :"]
    for role in roles:
        valeurs = [fractions.Fraction(b[role]) for b in avec_bloc if role in b]
        if valeurs:
            lignes.append("  %s : %d (%s sur %d)" % (
                role, math.floor(mediane(valeurs) + fractions.Fraction(1, 2)),
                pluriel(len(valeurs)), len(avec_bloc)))
        if role == "revue":
            lignes += ligne_par_tour(fiches, len(avec_bloc))
    return lignes

def lignes_groupe(methode, fiches, roles):
    lignes = ["méthode %s :" % methode]
    ratios = []
    for f in fiches:
        ratio = fractions.Fraction(f["reel"], f["estime"])
        ratios.append(ratio)
        lignes.append("  %s, clos %s : cout_estime %d, cout_reel %d, %s" % (
            f["numero"], f["date"], f["estime"], f["reel"], format_ratio(ratio)))
    lignes.append("médiane : %s" % format_ratio(mediane(ratios)))
    if len(ratios) < 5:
        lignes.append("moins de cinq chantiers retenus : %d" % len(ratios))
    return lignes + lignes_roles(fiches, roles)

def lignes_ecart(retenues, ecartees, roles):
    """Un groupe par méthode (cinq dernières fiches retenues), puis les écartées."""
    lignes = ["chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :"]
    for methode in METHODES + (NON_NOTEE,):
        fiches = [f for f in retenues if f["methode"] == methode][-5:]
        if fiches:
            lignes += lignes_groupe(methode, fiches, roles)
    if not retenues:
        lignes.append("  aucune fiche retenue : pas d'écart médian")
    lignes.append("chantiers clos écartés :" if ecartees else "chantiers clos écartés : aucun")
    lignes.extend("  %s, clos %s : %s" % (f["numero"], f["date"], f["raison"]) for f in ecartees)
    return lignes

def mode_ecart(dossier, roles):
    retenues, ecartees = [], []
    for nom in lister(dossier):
        chemin = os.path.join(dossier, nom)
        if not FICHE.match(nom) or nom == "0000-convention.md" or not os.path.isfile(chemin):
            continue
        fiche = classer_fiche(chemin, nom[:4], roles)
        if fiche is not None:
            (ecartees if fiche["raison"] else retenues).append(fiche)
    retenues.sort(key=lambda f: (f["date"], f["numero"]))
    return lignes_ecart(retenues, ecartees, roles)
