# Modèle vibe-coding 4.8
"""Prix d'un chantier : lit la table de prix, calcule en exact, rend les lignes du relevé.

Pur : reçoit la table et, par réponse, (modèle, rôle, entrée, création 5 min, création 1 h,
lecture, sortie). Aucun flottant : la table se lit en Decimal, les montants s'arrondissent une
seule fois, sur leur valeur exacte, au centime, moitié vers le haut.
"""
import datetime
import decimal
import json
import re
from decimal import Decimal

CENTIME = Decimal("0.01")
MILLION = Decimal(1000000)
CONTEXTE = decimal.Context(prec=200)
DATE = re.compile(r"\d{4}-\d\d-\d\d$")

def refuser(constante):
    raise ValueError("constante refusée : %s" % constante)

def nombre(valeur, nom):
    """Nombre fini positif ou nul (entier ou décimal JSON), jamais un booléen ni une chaîne."""
    if isinstance(valeur, bool) or not isinstance(valeur, (int, Decimal)) or valeur < 0:
        raise ValueError("%s : nombre positif ou nul attendu" % nom)
    if isinstance(valeur, Decimal) and not valeur.is_finite():
        raise ValueError("%s : nombre fini attendu" % nom)
    return Decimal(valeur)

def objet(valeur, nom):
    if not isinstance(valeur, dict):
        raise ValueError("%s : objet attendu" % nom)
    return valeur

def clef(parent, cle, nom):
    if cle not in parent:
        raise ValueError("%s : clé « %s » absente" % (nom, cle))
    return parent[cle]

def verifier_modele(brut, nom):
    brut = objet(brut, nom)
    prix = {c: nombre(clef(brut, c, nom), "%s.%s" % (nom, c)) for c in ("entree", "lecture", "sortie")}
    prix["au_dela"] = None
    if "au_dela" in brut:
        haut = objet(brut["au_dela"], nom + ".au_dela")
        seuil = clef(haut, "prompt_plus_de", nom + ".au_dela")
        if isinstance(seuil, bool) or not isinstance(seuil, int) or seuil <= 0:
            raise ValueError("%s.au_dela.prompt_plus_de : entier positif attendu" % nom)
        prix["au_dela"] = {c: nombre(clef(haut, c, nom + ".au_dela"), "%s.au_dela.%s" % (nom, c))
                           for c in ("entree", "lecture", "sortie")}
        prix["au_dela"]["plus"] = seuil
    return prix

def verifier(brut):
    """Table brute (JSON lu) vérifiée et convertie ; ValueError si elle est mal formée."""
    brut = objet(brut, "table")
    if not isinstance(clef(brut, "source", "table"), str):
        raise ValueError("source : texte attendu")
    releve = clef(brut, "releve", "table")
    if not isinstance(releve, str) or not DATE.match(releve):
        raise ValueError("releve : date AAAA-MM-JJ attendue")
    datetime.date(*[int(x) for x in releve.split("-")])
    cache = objet(clef(brut, "ecriture_cache", "table"), "ecriture_cache")
    modeles = objet(clef(brut, "modeles", "table"), "modeles")
    if not modeles:
        raise ValueError("modeles : au moins un modèle attendu")
    return {"releve": releve,
            "ecriture": {c: nombre(clef(cache, c, "ecriture_cache"), "ecriture_cache." + c)
                         for c in ("5m", "1h")},
            "modeles": {nom: verifier_modele(m, nom) for nom, m in modeles.items()}}

def charger(chemin):
    """Table de prix du fichier. OSError si absent, ValueError si illisible ou mal formée."""
    with open(chemin, encoding="utf-8") as flux:
        try:
            brut = json.load(flux, parse_float=Decimal, parse_constant=refuser)
        except RecursionError:
            raise ValueError("JSON trop profond")
    return verifier(brut)

def prix_reponse(table, modele, entree, cree_5m, cree_1h, lecture, sortie):
    """Prix exact (Decimal) d'une réponse au tarif de `modele`, tranche haute comprise."""
    tarif = table["modeles"][modele]
    haut = tarif["au_dela"]
    if haut is not None and entree + cree_5m + cree_1h + lecture > haut["plus"]:
        tarif = haut
    ecriture = table["ecriture"]
    with decimal.localcontext(CONTEXTE):
        e = tarif["entree"]
        total = (entree * e + cree_5m * ecriture["5m"] * e + cree_1h * ecriture["1h"] * e
                 + lecture * tarif["lecture"] + sortie * tarif["sortie"])
        return total / MILLION

def montrer_prix(valeur):
    """Montant au centime, moitié vers le haut, virgule décimale : « 1,05 $ »."""
    with decimal.localcontext(CONTEXTE):
        arrondi = valeur.quantize(CENTIME, rounding=decimal.ROUND_HALF_UP)
    return "%s $" % format(arrondi, "f").replace(".", ",")

def cumuler(table, reponses, comme):
    """Montants exacts par modèle tarifé, par rôle, total ; réponses par modèle sans prix."""
    par_modele, par_role, sans_prix, total = {}, {}, {}, Decimal(0)
    with decimal.localcontext(CONTEXTE):
        for modele, role, e, c5, c1, l, s in reponses:
            tarif = comme or modele
            if tarif not in table["modeles"]:
                sans_prix[modele] = sans_prix.get(modele, 0) + 1
                continue
            prix = prix_reponse(table, tarif, e, c5, c1, l, s)
            par_modele[modele] = par_modele.get(modele, 0) + prix
            par_role[role] = par_role.get(role, 0) + prix
            total += prix
    return par_modele, par_role, sans_prix, total

def lignes_prix(table, reponses, roles, comme=None):
    """Blocs « prix » et « prix par rôle » ; `comme` : tout au tarif de ce modèle."""
    par_modele, par_role, sans_prix, total = cumuler(table, reponses, comme)
    date = table["releve"]
    titre = ("prix au tarif de %s (table du %s) :" % (comme, date) if comme
             else "prix (table du %s) :" % date)
    lignes = [titre] + ["  %s : %s" % (m, montrer_prix(par_modele[m])) for m in sorted(par_modele)]
    lignes.append("  total : %s%s" % (montrer_prix(total), ", hors modèles sans prix"
                                      if sans_prix else ""))
    for modele in sorted(sans_prix):
        n = sans_prix[modele]
        lignes.append("  sans prix : %s (%d %s)" % (modele, n, "réponses" if n > 1 else "réponse"))
    lignes.append("prix par rôle :")
    lignes += ["  %s : %s" % (r, montrer_prix(par_role[r])) for r in roles if par_role.get(r)]
    return lignes
