# Modèle vibe-coding 4.8
"""Mode --ecart de cout_chantier.py : écart médian des chantiers clos du registre."""
import fractions
import math
import os
import re

FICHE = re.compile(r"\d{4}-.+\.md$")
CLOS = re.compile(r"clos\s+(\d{4}-\d\d-\d\d)$")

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

def classer_fiche(chemin, numero):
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
            "raison": raison_ecart(lignes, estime, reel)}

def format_ratio(ratio):
    centiemes = math.floor(ratio * 100 + fractions.Fraction(1, 2))
    return "×%d,%02d" % divmod(centiemes, 100)

def mediane(valeurs):
    valeurs = sorted(valeurs)
    milieu = len(valeurs) // 2
    return valeurs[milieu] if len(valeurs) % 2 else (valeurs[milieu - 1] + valeurs[milieu]) / 2

def lignes_ecart(retenues, ecartees):
    lignes = ["chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :"]
    ratios = []
    for f in retenues:
        ratio = fractions.Fraction(f["reel"], f["estime"])
        ratios.append(ratio)
        lignes.append("  %s, clos %s : cout_estime %d, cout_reel %d, %s" % (
            f["numero"], f["date"], f["estime"], f["reel"], format_ratio(ratio)))
    if ratios:
        lignes.append("médiane : %s" % format_ratio(mediane(ratios)))
        if len(ratios) < 5:
            lignes.append("moins de cinq chantiers retenus : %d" % len(ratios))
    else:
        lignes.append("  aucune fiche retenue : pas d'écart médian")
    lignes.append("chantiers clos écartés :" if ecartees else "chantiers clos écartés : aucun")
    lignes.extend("  %s, clos %s : %s" % (f["numero"], f["date"], f["raison"]) for f in ecartees)
    return lignes

def mode_ecart(dossier):
    retenues, ecartees = [], []
    for nom in lister(dossier):
        chemin = os.path.join(dossier, nom)
        if not FICHE.match(nom) or nom == "0000-convention.md" or not os.path.isfile(chemin):
            continue
        fiche = classer_fiche(chemin, nom[:4])
        if fiche is not None:
            (ecartees if fiche["raison"] else retenues).append(fiche)
    retenues.sort(key=lambda f: (f["date"], f["numero"]))
    return lignes_ecart(retenues[-5:], ecartees)
