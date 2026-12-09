"""Poids servi d'un écran : son entrée et tout ce qu'elle importe. Module de carte.py.

    from poids import taille_gz, taille_servie, poids_servi
    taille_gz(contenu)  ->  octets compressés d'un fichier seul (0 pour un fichier vide)
    taille_servie(racine, mesures, compresse)  ->  fonction chemin -> octets comptés
    poids_servi(entree, rang, mesures, imports_par_fichier, taille)
        ->  {"octets", "fichiers", "socle_pct", "lourds": [{"chemin", "octets", "pct"}]}

Compression fichier par fichier, comme size-limit : gzip niveau 9, mtime 0, puis somme.
Ensemble servi : l'entrée, puis de proche en proche chaque cible d'import d'un fichier déjà
dedans, quel que soit son bloc, hors carte compris ; chaque fichier une fois, cycles compris.
Un HTML atteint par un import n'est ni compté ni suivi (lien vers une autre page). « import() »
compte comme un import statique. Socle : les fichiers servis hors du bloc de l'entrée.
Pourcentages entiers arrondis vers le bas ; poids servi nul : 0 %.
"""
import gzip

from fichiers import lire

PAGES = (".html", ".htm")


def taille_gz(contenu):
    return len(gzip.compress(contenu, compresslevel=9, mtime=0)) if contenu else 0


def ensemble_servi(entree, imports_par_fichier):
    servis, a_suivre = {entree}, [entree]
    while a_suivre:
        for _, cible in imports_par_fichier.get(a_suivre.pop(), ()):
            if cible not in servis and not cible.lower().endswith(PAGES):
                servis.add(cible)
                a_suivre.append(cible)
    return servis


def part(mesure, total):
    return mesure * 100 // total if total else 0


def poids_servi(entree, rang, mesures, imports_par_fichier, taille):
    """rang : bloc de l'entrée ; taille : fonction chemin -> octets comptés."""
    tailles = {f: taille(f) for f in ensemble_servi(entree, imports_par_fichier)}
    total = sum(tailles.values())
    socle = sum(t for f, t in tailles.items() if mesures[f]["bloc"] != rang)
    lourds = sorted(tailles, key=lambda f: (-tailles[f], f))[:3]
    return {"octets": total, "fichiers": len(tailles), "socle_pct": part(socle, total),
            "lourds": [{"chemin": f, "octets": tailles[f], "pct": part(tailles[f], total)}
                       for f in lourds]}


def taille_servie(racine, mesures, compresse):
    """Fonction chemin -> octets comptés : bruts, ou compressés seuls (lus à la demande)."""
    def taille(rel):
        m = mesures[rel]
        if not compresse:
            return m["octets"]
        if "gz" not in m:
            m["gz"] = taille_gz(lire(racine, rel)[0])
        return m["gz"]
    return taille
