# Modèle vibe-coding 4.8
"""La ligne « Prochain sujet dû » de PASSATION.md, calculée depuis SUJETS.md.

    python outils/prochain_sujet.py [SUJETS.md]
        Écrit la ligne et elle seule. Sortie d'erreur : ce que le fichier a d'inattendu
        (événement hors liste, puce sans date, état inconnu). Code 2 : fichier, carte ou liste
        des événements introuvable.
    python outils/prochain_sujet.py [SUJETS.md] --controle PASSATION.md
        Rien et code 0 si la ligne est juste ou absente ; code 1 et une phrase si elle est fausse
        ou en double.
"""
import datetime
import os
import re
import sys
import unicodedata

DEFAUT = "SUJETS.md"
PREFIXE = "Prochain sujet dû : "
COLONNES = ("sujet", "déclencheur", "butoir", "état")
PAREN_FINALE = re.compile(r"\s*\([^()]*\)\s*$")
PAREN = re.compile(r"\s*\([^()]*\)")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}(?!\d)")
LIGNE_PASSATION = re.compile(r"[\s>#_-]*prochain sujet dû[\s_]*:(.*)", re.I)
SEPARATEUR = re.compile(r"\s*\|?[\s|:]*-[\s|:-]*")
CLOTURE = ("```", "~~~")
ETAT = re.compile(r"(ouvert|tranché|sans objet|reporté jusqu'à)\b")


class Introuvable(Exception):
    """Fichier, carte ou liste des événements introuvable : code 2."""


# --- Comparaison : casse, mise en forme Markdown, accents, apostrophes, espaces ---

def propre(texte):
    """Texte sans mise en forme Markdown (* et `), espaces réduits."""
    texte = unicodedata.normalize("NFC", texte).replace("\u2019", "'")
    return re.sub(r"\s+", " ", texte.replace("*", "").replace("`", "")).strip()


def norme(texte):
    """Clé de comparaison d'un événement : sans parenthèse finale, casse et forme ignorées."""
    return PAREN_FINALE.sub("", propre(texte)).casefold()


def norme_ligne(texte):
    """Clé de comparaison d'une ligne entière : parenthèses et point final retirés."""
    texte = propre(texte)
    while PAREN.search(texte):
        texte = PAREN.sub("", texte)
    texte = re.sub(r"\s+([,.;])", r"\1", texte).rstrip(" .")
    return texte.casefold()


# --- Lecture de SUJETS.md ---

def sections(lignes):
    """Dictionnaire : titre « ## » en clé normalisée -> lignes qui suivent jusqu'au titre suivant."""
    sortie, courant = {}, None
    for ligne in lignes:
        if ligne.startswith("## "):
            courant = norme(ligne[3:])
            sortie[courant] = []
        elif courant is not None:
            sortie[courant].append(ligne)
    return sortie


def lire_atteints(lignes, signaux):
    """Événements atteints : clé normalisée -> nom ; une puce sans date valide est signalée."""
    atteints = {}
    for ligne in lignes:
        if not ligne.startswith(("- ", "* ")):
            continue
        nom, _, reste = ligne[2:].partition(":")
        if date_valide(reste):
            atteints[norme(nom)] = PAREN_FINALE.sub("", propre(nom))
        else:
            signaux.append("puce « %s » sans date valide (AAAA-MM-JJ)" % propre(nom))
    return atteints


def date_valide(texte):
    texte = texte.strip().lstrip("*` ")
    if not DATE.match(texte):
        return False
    try:
        datetime.date(int(texte[:4]), int(texte[5:7]), int(texte[8:10]))
    except ValueError:
        return False
    return True


def lire_reconnus(lignes):
    """Événements reconnus, dans leur ordre : le paragraphe « Événements reconnus … : a, b, c. »."""
    for i, ligne in enumerate(lignes):
        if propre(ligne).casefold().startswith("événements reconnus"):
            fin = next((j for j in range(i, len(lignes)) if not lignes[j].strip()), len(lignes))
            liste = " ".join(lignes[i:fin]).partition(":")[2].strip().rstrip(".")
            return [propre(e) for e in liste.split(",") if e.strip()]
    raise Introuvable("liste « Événements reconnus » introuvable")


def tableaux(lignes):
    """Tableaux Markdown hors blocs de code : chacun, son en-tête (ligne suivie d'un séparateur)
    puis ses lignes ; une ligne vide ne ferme pas un tableau, un nouvel en-tête si."""
    trouves, code = [], False
    for i, ligne in enumerate(lignes):
        if ligne.lstrip().startswith(CLOTURE):
            code = not code
        if code or not ligne.lstrip().startswith("|") or SEPARATEUR.fullmatch(ligne):
            continue
        cellules = [c.strip() for c in re.split(r"(?<!\\)\|", ligne.strip())[1:]]
        if not any(cellules):   # ligne vide de tableau
            continue
        suivante = lignes[i + 1] if i + 1 < len(lignes) else ""
        if "|" in suivante and SEPARATEUR.fullmatch(suivante):
            trouves.append([cellules])
        elif trouves:
            trouves[-1].append(cellules)
    return trouves


def lire_carte(lignes, signaux):
    """Sujets des tableaux qui ont les colonnes sujet, déclencheur, butoir, état, chacun lu par les
    noms de ses colonnes ; les autres tableaux de la section sont ignorés."""
    sujets, trouve = [], False
    for tableau in tableaux(lignes):
        noms = [norme(c) for c in tableau[0]]
        if any(c not in noms for c in COLONNES):
            continue
        trouve, rangs = True, [noms.index(c) for c in COLONNES]
        for r in tableau[1:]:
            if len(r) <= max(rangs):
                signaux.append("ligne de la carte incomplète, ignorée : « %s »" % r[0])
            else:
                sujets.append(dict(zip(("sujet", "declencheur", "butoir", "etat"), (r[i] for i in rangs))))
    if not trouve:
        raise Introuvable("carte des sujets introuvable")
    return sujets


def lire(chemin):
    """(carte, reconnus, atteints, signaux) de SUJETS.md."""
    try:
        with open(chemin, "rb") as f:
            lignes = f.read().decode("utf-8-sig", "replace").splitlines()
    except OSError:
        raise Introuvable(chemin + " : fichier absent")
    signaux = []
    parties = sections(lignes)
    atteints = lire_atteints(parties.get("événements atteints", []), signaux)
    carte = lire_carte(parties.get("carte", []), signaux)
    return carte, lire_reconnus(lignes), atteints, signaux


# --- Décision ---

def classer_etat(texte, signaux):
    """(état, texte de l'événement de report ou None) ; un état inconnu compte « ouvert »."""
    clair = propre(texte)
    m = ETAT.match(clair.casefold())
    if m is None:
        signaux.append("état « %s » inconnu, compté ouvert" % clair)
        return "ouvert", None
    if m.group(1) == "reporté jusqu'à":
        return "reporté", clair[m.end():]
    return m.group(1), None


class Cartographie:
    """Les sujets ouverts ou reportés : (rang dans la carte, ligne, état, texte du report)."""

    def __init__(self, carte, reconnus, atteints, signaux):
        self.rangs = {}
        for i, nom in enumerate(reconnus):
            self.rangs.setdefault(norme(nom), i)
        self.noms = dict((norme(n), n) for n in reversed(reconnus))
        self.atteints = atteints
        self.sujets = []
        vus = set()
        for rang, ligne in enumerate(carte):
            etat, report = classer_etat(ligne["etat"], signaux)
            if etat not in ("ouvert", "reporté"):
                continue
            self.sujets.append((rang, ligne, etat, report))
            for role, valeur in (("déclencheur", ligne["declencheur"]), ("butoir", ligne["butoir"]),
                                 ("report", report)):
                self.verifier(role, valeur, vus, signaux)

    def verifier(self, role, valeur, vus, signaux):
        """Signale un événement ni reconnu ni atteint, une fois."""
        if valeur is None:
            return
        cle = norme(valeur)
        if cle not in self.rangs and cle not in self.atteints and cle not in vus:
            vus.add(cle)
            signaux.append("%s « %s » ni reconnu ni atteint" % (role, propre(valeur)))

    def rang(self, cle):
        return self.rangs.get(cle, len(self.rangs))

    def nom(self, texte):
        """Écriture de l'événement : celle de la liste des reconnus, sinon celle de la carte."""
        cle = norme(texte)
        return self.noms.get(cle) or self.atteints.get(cle) or PAREN_FINALE.sub("", propre(texte))

    def en_attente(self, sujet):
        """(clé, texte) des événements du sujet pas encore atteints : déclencheur, report."""
        _, ligne, _, report = sujet
        evenements = [ligne["declencheur"]] + ([report] if report is not None else [])
        return [(norme(e), e) for e in evenements if norme(e) not in self.atteints]

    def premier(self, sujets):
        """Le sujet au butoir le premier de la liste, puis le premier de la carte."""
        return min(sujets, key=lambda s: (self.rang(norme(s[1]["butoir"])), s[0]))

    def ligne(self):
        dus = [s for s in self.sujets if not self.en_attente(s)]
        if dus:
            ligne = self.premier(dus)[1]
            return "%s%s, butoir %s" % (PREFIXE, PAREN_FINALE.sub("", propre(ligne["sujet"])),
                                        self.nom(ligne["butoir"]))
        if not self.sujets:
            return PREFIXE + "aucun"
        rang = lambda e: self.rang(e[0])
        derniers = [max(self.en_attente(s), key=rang) for s in self.sujets]   # ce qui rend chacun dû
        return "%saucun, prochain déclencheur %s" % (PREFIXE, self.nom(min(derniers, key=rang)[1]))


# --- Contrôle de PASSATION.md ---

def lignes_passation(texte):
    """Textes qui suivent « Prochain sujet dû : », hors blocs de code."""
    trouvees, code = [], False
    for ligne in texte.splitlines():
        if ligne.lstrip().startswith(CLOTURE):
            code = not code
        elif not code:
            m = LIGNE_PASSATION.fullmatch(propre(ligne))
            if m:
                trouvees.append(m.group(1))
    return trouvees


def controler(sujets, passation):
    """(code, phrase) du contrôle de la ligne de PASSATION.md."""
    try:
        with open(passation, "rb") as f:
            trouvees = lignes_passation(f.read().decode("utf-8-sig", "replace"))
    except OSError:
        return 0, ""
    if not trouvees:
        return 0, ""
    if len(trouvees) > 1:
        return 1, "%s : %d lignes « Prochain sujet dû » (une seule attendue)" % (
            os.path.basename(passation), len(trouvees))
    juste = calculer(sujets)[0][len(PREFIXE):]
    if norme_ligne(trouvees[0]) == norme_ligne(juste):
        return 0, ""
    return 1, "%s dit « %s », %s donne « %s »" % (
        os.path.basename(passation), propre(trouvees[0]), os.path.basename(sujets), juste)


def calculer(sujets):
    """(ligne, signaux) pour le fichier `sujets`."""
    carte, reconnus, atteints, signaux = lire(sujets)
    return Cartographie(carte, reconnus, atteints, signaux).ligne(), signaux


def ecrire(flux, texte):
    flux.buffer.write(texte.encode("utf-8"))
    flux.buffer.flush()


def principal(argv):
    controle = None
    if "--controle" in argv:
        i = argv.index("--controle")
        if i + 1 == len(argv):
            ecrire(sys.stderr, "--controle attend un fichier\n")
            return 2
        controle = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    sujets = argv[0] if argv else DEFAUT
    try:
        if controle is not None:
            code, phrase = controler(sujets, controle)
            if phrase:
                ecrire(sys.stdout, phrase + "\n")
            return code
        ligne, signaux = calculer(sujets)
    except Introuvable as erreur:
        ecrire(sys.stderr, str(erreur) + "\n")
        return 2
    ecrire(sys.stdout, ligne + "\n")
    for signal in signaux:
        ecrire(sys.stderr, sujets + " : " + signal + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
