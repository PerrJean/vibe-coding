#!/usr/bin/env python3
"""Dit quelles règles de global/CLAUDE.md manquent au CLAUDE.md d'un poste (registre/0083).

Sans option : l'état des règles communes. --reportee ID… et --ecartee ID… notent une règle dans
regles-communes.json du dossier du poste, puis impriment l'état. Le CLAUDE.md du poste n'est
jamais écrit. Dossier du poste : --poste, sinon CLAUDE_CONFIG_DIR, sinon ~/.claude.
Sort en 0, sauf erreur (2).

Usage : python global/regles_poste.py [--poste D] [--reportee ID…] [--ecartee ID…]
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

MODELE = Path(__file__).resolve().parent / "CLAUDE.md"
NOTES = "regles-communes.json"
ETATS = ("reportée", "écartée")
PUCE = re.compile(r"[-*+][ \t]+")
CLOTURE = re.compile(r"(`{3,}(?=[^`]*$)|~{3,})")


class Erreur(Exception):
    """Une lecture ou un tri impossible, avec sa raison."""


class Lecteur:
    """Lecture ligne par ligne d'un CLAUDE.md : règle ouverte, bloc de code, commentaire."""

    def __init__(self):
        self.regles, self.section, self.lignes = [], "", None
        self.bloc, self.bloc_en_retrait, self.commentaire = "", False, False

    def fermer(self):
        texte = " ".join(unicodedata.normalize("NFC", " ".join(self.lignes or [])).split())
        if texte:
            self.regles.append((self.section, texte))
        self.lignes = None

    def ajouter(self, ligne):
        if self.lignes is not None:
            self.lignes.append(ligne)

    def lire(self, ligne):
        nue = ligne.strip()
        if self.commentaire:
            self.commentaire = "-->" not in ligne
        elif self.bloc and self.dans_le_bloc(ligne):
            if nue.startswith(self.bloc) and not nue.strip(self.bloc[0]):
                self.bloc = ""
        elif nue:
            self.hors_bloc(ligne, nue)

    def dans_le_bloc(self, ligne):
        """Un bloc ouvert dans une règle finit aussi avec elle, à une ligne au bord gauche."""
        if self.bloc_en_retrait and ligne.strip() and ligne[0] not in " \t":
            self.bloc = ""
            return False
        if self.bloc_en_retrait:
            self.ajouter(ligne)
        return True

    def hors_bloc(self, ligne, nue):
        en_retrait = ligne[0] in " \t"
        if nue.startswith("<!--"):
            self.commentaire = "-->" not in nue[4:]
            if not en_retrait:
                self.fermer()
            return
        cloture = CLOTURE.match(nue)
        if cloture:
            self.bloc = cloture.group(1)
            self.bloc_en_retrait = en_retrait and self.lignes is not None
        if en_retrait:
            self.ajouter(ligne)
            return
        self.fermer()
        puce = PUCE.match(ligne)
        if puce:
            self.lignes = [ligne[puce.end():]]
        elif ligne.startswith(("# ", "## ")):
            self.section = ligne.lstrip("#").strip()


def lire_regles(texte, exclues=()):
    """[(section, texte normalisé)] des règles d'un CLAUDE.md, dans l'ordre."""
    lecteur = Lecteur()
    for ligne in re.split(r"\r\n|\r|\n", texte.lstrip("\ufeff")):
        lecteur.lire(ligne)
    lecteur.fermer()
    hors = {s.casefold() for s in exclues}
    return [(s, t) for s, t in lecteur.regles if s.casefold() not in hors]


def empreinte(regle):
    """SHA-256 hexadécimal du texte normalisé d'une règle."""
    return hashlib.sha256(regle.encode("utf-8")).hexdigest()


def lire_texte(chemin):
    """Le texte UTF-8 du fichier, ou None s'il n'existe pas."""
    try:
        return chemin.read_bytes().decode("utf-8-sig")
    except FileNotFoundError:
        return None
    except UnicodeDecodeError:
        raise Erreur(f"{chemin} n'est pas en UTF-8")
    except OSError as e:
        raise Erreur(f"{chemin} illisible : {e.strerror or type(e).__name__}")


def regles_du_modele():
    regles = lire_regles(lire_texte(MODELE) or "", exclues=("Environnement",))
    if not regles:
        raise Erreur(f"aucune règle lue dans {MODELE.parent.name}/{MODELE.name}")
    return regles


def poste_par_defaut():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def lire_notes(poste):
    """Le contenu de regles-communes.json, vérifié ; vide si le fichier n'existe pas."""
    chemin = poste / NOTES
    texte = lire_texte(chemin)
    if texte is None:
        return {"regles": {}}
    try:
        notes = json.loads(texte)
    except (ValueError, RecursionError):
        raise Erreur(f"{chemin} n'est pas du JSON : à corriger à la main")
    regles = notes.get("regles") if isinstance(notes, dict) else None
    if not isinstance(regles, dict) or not all(
            isinstance(n, dict) and n.get("etat") in ETATS for n in regles.values()):
        raise Erreur(f"{chemin} n'a pas la forme attendue : à corriger à la main")
    return notes


def classer(poste):
    """(présentes, notées, absentes), ou None sans CLAUDE.md du poste.

    Une règle : (empreinte, section, texte) ; une notée porte en plus son état.
    """
    modele = regles_du_modele()
    texte = lire_texte(poste / "CLAUDE.md")
    if texte is None:
        return None
    du_poste = {t for _, t in lire_regles(texte)}
    notes = lire_notes(poste)["regles"]
    presentes, notees, absentes = [], [], []
    for section, regle in modele:
        e = empreinte(regle)
        if regle in du_poste:
            presentes.append((e, section, regle))
        elif e in notes:
            notees.append((e, section, regle, notes[e]["etat"]))
        else:
            absentes.append((e, section, regle))
    return presentes, notees, absentes


def debut(texte, maximum=50):
    """Les premiers mots d'une règle, coupés entre deux mots."""
    if len(texte) <= maximum:
        return texte
    tete = texte[:maximum + 1]
    return (tete.rsplit(" ", 1)[0] if " " in tete else texte[:maximum]) + "…"


def etat(poste):
    """Les lignes de l'état des règles communes."""
    classees = classer(poste)
    if classees is None:
        return [f"Aucun CLAUDE.md dans {poste} : lancer l'installateur."]
    presentes, notees, absentes = classees
    reportees = sum(n[3] == "reportée" for n in notees)
    lignes = [f"Règles communes : {len(presentes)} présente(s), {reportees} reportée(s), "
              f"{len(notees) - reportees} écartée(s), {len(absentes)} absente(s)."]
    for e, section, regle in absentes:
        lignes += ["", f"Absente {e[:6]}, {section} :", f"  {regle}"]
    if notees:
        lignes.append("")
    lignes += [f"Notée {e[:6]} {mot}, {section} « {debut(regle)} »"
               for e, section, regle, mot in notees]
    return lignes + commandes(poste) if absentes else lignes


def commandes(poste):
    """Les deux commandes de tri."""
    ici, defaut = (os.path.normcase(os.path.abspath(str(p))) for p in (poste, poste_par_defaut()))
    option = "" if ici == defaut else f' --poste "{os.path.abspath(str(poste))}"'
    base = f"  python global/regles_poste.py{option}"
    return ["", "Pour trier, dans le dépôt du modèle :",
            f"{base} --reportee ID…", f"{base} --ecartee ID…"]


def trouver(identifiant, regles):
    """L'empreinte de la seule règle du modèle qui commence par cet identifiant."""
    cherche = identifiant.lower()
    trouvees = [e for e in regles if len(cherche) >= 6 and e.startswith(cherche)]
    if len(trouvees) != 1:
        raison = "ambigu, en donner plus de caractères" if trouvees else "inconnu"
        raise Erreur(f"identifiant {raison} : {identifiant}")
    return trouvees[0]


def ecrire_notes(poste, notes):
    """Écrit à côté puis remplace : le fichier en place reste entier en cas d'échec."""
    temporaire = None
    try:
        numero, temporaire = tempfile.mkstemp(dir=str(poste), prefix=NOTES, suffix=".tmp")
        with os.fdopen(numero, "w", encoding="utf-8") as f:
            json.dump(notes, f, ensure_ascii=False, indent=2)
        os.replace(temporaire, str(poste / NOTES))
    except OSError as e:
        raise Erreur(f"{poste / NOTES} non écrit : {e.strerror or e}")
    finally:
        if temporaire and os.path.exists(temporaire):
            os.remove(temporaire)


def noter(poste, reportees, ecartees):
    """Note les règles désignées ; tout ou rien."""
    regles = {empreinte(t): t for _, t in regles_du_modele()}
    choix = {}
    for identifiants, mot in zip((reportees, ecartees), ETATS):
        for identifiant in identifiants:
            e = trouver(identifiant, regles)
            if choix.setdefault(e, mot) != mot:
                raise Erreur(f"identifiant donné aux deux options : {identifiant}")
    if lire_texte(poste / "CLAUDE.md") is None:
        raise Erreur(f"aucun CLAUDE.md dans {poste} : lancer l'installateur")
    notes = lire_notes(poste)
    jour = datetime.date.today().isoformat()
    for e, mot in choix.items():
        notes["regles"][e] = {"etat": mot, "regle": regles[e], "date": jour}
    ecrire_notes(poste, notes)


def ligne_signal(poste=None):
    """La ligne du signal au démarrage, ou None ; lève Erreur."""
    classees = classer(Path(poste) if poste else poste_par_defaut())
    if classees is None:
        return "vibe-coding : aucun CLAUDE.md sur ce poste, lancer l'installateur."
    absentes = classees[2]
    if not absentes:
        return None
    mot = "règle commune absente" if len(absentes) == 1 else "règles communes absentes"
    noms = " ; ".join(f"{section} « {debut(regle)} »" for _, section, regle in absentes)
    return (f"vibe-coding : {len(absentes)} {mot} du CLAUDE.md de ce poste ({noms}) : "
            "python global/regles_poste.py, dans le dépôt du modèle.")


def principal(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--poste", help="dossier du poste (défaut : CLAUDE_CONFIG_DIR, sinon ~/.claude)")
    for option in ("--reportee", "--ecartee"):
        p.add_argument(option, nargs="+", action="extend", default=[], metavar="ID")
    args = p.parse_args(argv)
    poste = Path(args.poste) if args.poste else poste_par_defaut()
    try:
        if args.reportee or args.ecartee:
            noter(poste, args.reportee, args.ecartee)
        print("\n".join(etat(poste)))
    except Erreur as e:
        print(f"Règles communes : {e}.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(principal())
