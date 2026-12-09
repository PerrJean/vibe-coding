"""Actions de migration d'un projet du modèle vibe-coding, lues sur du texte (registre/0052).

Fonctions pures : aucune lecture de fichier, aucune écriture. Fins de ligne CRLF tolérées.
"""
import re

NUMERO = r"\d+\.\d+(?:\.\d+)?"
IDENTIFIANT = re.compile(r"M\d+-\d+")
BARRE = re.compile(r"(?<!\\)\|")
TAMPON = re.compile(rf"^(?:#\s+)?Modèle vibe-coding ({NUMERO})(?!\d)")
TITRE_VERSION = re.compile(rf"^##\s+({NUMERO})(?!\.?\d)")
TITRE_SECTION = re.compile(r"^##\s+(.*)$")
DE_X_A_Y = re.compile(rf"^De\s+\S+\s+à\s+({NUMERO})(?!\d)")
PUCE_APPLIQUEES = re.compile(r"^\s*[-*]\s+[`*]*\s*migrations appliqu[eé]es\s*[`*]*\s*:",
                             re.IGNORECASE)
RETIREE = re.compile(r"^`?\(retir[eé]e\)", re.IGNORECASE)
ID_EN_TETE = re.compile(r"^`?(M\d+-\d+)`?(?![\w-])")
SEPARATEURS = " \t`*:—–-,;"
PUCE = re.compile(r"^(\s*)[-*]\s+(.*)$")
COMPRISES = re.compile(r"^\s*(?:[-*]\s+)?Migrations comprises à la copie\s*:(.*)$")
ACCENTS = {"appliquee": "appliquée", "ecartee": "écartée", "adaptee": "adaptée"}
GUIDE = "guide/migration.md du dépôt du modèle"


def version(texte):
    """Tuple d'entiers de « X.Y[.Z] », ou None."""
    m = re.fullmatch(NUMERO, (texte or "").strip())
    return tuple(int(n) for n in m.group(0).split(".")) if m else None


def version_modele(changelog):
    """Le premier titre « ## X.Y » du CHANGELOG (« À paraître » sauté), ou None."""
    for ligne in changelog.splitlines():
        m = TITRE_VERSION.match(ligne)
        if m:
            return m.group(1)
    return None


def version_projet(journal):
    """Le tampon « Modèle vibe-coding X.Y » des cinq premières lignes du journal, ou None."""
    for ligne in journal.splitlines()[:5]:
        m = TAMPON.match(ligne.strip())
        if m:
            return m.group(1)
    return None


def cellules(ligne):
    """Les cellules d'une ligne de table, barres échappées rendues telles quelles."""
    parts = BARRE.split(ligne.strip())
    if parts and not parts[0].strip():
        parts = parts[1:]
    if parts and not parts[-1].strip():
        parts = parts[:-1]
    return [p.replace("\\|", "|") for p in parts]


def cible_de(titre):
    """La version cible d'un titre de section, None si elle est à paraître."""
    bas = titre.lower()
    if "à paraître" in bas or "version suivante" in bas:
        return None
    m = DE_X_A_Y.match(titre.strip())
    return m.group(1) if m else None


def actions(guide):
    """Les actions du guide de migration : [{"id", "cible", "faire", "mesure"}]."""
    resultat, cible = [], None
    for ligne in guide.splitlines():
        titre = TITRE_SECTION.match(ligne)
        if titre:
            cible = cible_de(titre.group(1))
            continue
        if not ligne.lstrip().startswith("|"):
            continue
        cases = cellules(ligne)
        if len(cases) < 2 or not IDENTIFIANT.fullmatch(cases[0].strip().strip("`")):
            continue
        faire = cases[1]
        if RETIREE.match(faire.strip()):
            continue
        resultat.append({"id": cases[0].strip().strip("`"), "cible": cible, "faire": faire,
                         "mesure": cases[2] if len(cases) > 2 else ""})
    return resultat


def indentation(ligne):
    return len(ligne.expandtabs(4)) - len(ligne.expandtabs(4).lstrip())


def statut_de(texte):
    """Le statut lu en tête du texte : un statut connu normalisé, sinon le texte en minuscules."""
    bas = texte.strip().lower()
    mot = re.match(r"\w+", bas)
    if mot and mot.group(0) in ACCENTS:
        return ACCENTS[mot.group(0)]
    if mot and mot.group(0) in ACCENTS.values():
        return mot.group(0)
    return bas


def note_de(texte):
    """(identifiant, statut) d'une sous-puce de migration, ou None.

    L'identifiant est le premier champ, ou sa tête (« M48-1 — appliquée ») ; le statut suit.
    """
    champs = [c.strip() for c in BARRE.split(texte)]
    tete = ID_EN_TETE.match(champs[0]) if champs else None
    if not tete:
        return None
    reste = champs[0][tete.end():].strip(SEPARATEURS)
    if reste:
        return tete.group(1), statut_de(reste)
    statut = champs[1].strip().strip("`").strip().lower() if len(champs) > 1 else ""
    return tete.group(1), ACCENTS.get(statut, statut)


def notees(journal):
    """{identifiant: statut} des actions notées au journal du projet."""
    resultat, parent = {}, None
    for ligne in journal.splitlines():
        if not ligne.strip():
            continue
        if parent is not None and indentation(ligne) > parent:
            puce = PUCE.match(ligne)
            note = note_de(puce.group(2)) if puce else None
            if note:
                resultat[note[0]] = note[1]
            continue
        parent = None
        tete = PUCE_APPLIQUEES.match(ligne)
        if tete:
            parent = indentation(ligne)
            continue
        comprises = COMPRISES.match(ligne)
        if comprises:
            for ident in IDENTIFIANT.findall(comprises.group(1)):
                resultat[ident] = "appliquée"
    return resultat


def dues(liste, version_projet):
    """Les actions dont la cible est None ou postérieure à la version du projet."""
    v = version(version_projet) if version_projet else None
    if v is None:
        return list(liste)
    return [a for a in liste if a["cible"] is None or (version(a["cible"]) or ()) > v]


def ligne_migration(guide, changelog, journal):
    """La ligne du signal de migration, ou None."""
    v_modele, v_projet = version_modele(changelog), version_projet(journal)
    notes = notees(journal)
    non_notees = []
    for action in dues(actions(guide), v_projet):
        if action["id"] not in notes and action["id"] not in non_notees:
            non_notees.append(action["id"])
    en_retard = v_projet is None or (
        v_modele is not None and version(v_projet) < version(v_modele))
    if not non_notees and not en_retard:
        return None
    projet = f"projet en {v_projet}" if v_projet else \
        "projet en version inconnue (pas de tampon dans JOURNAL_METHODE.md)"
    modele = f"modèle en {v_modele}" if v_modele else "modèle en version inconnue"
    texte = f"vibe-coding : {projet}, {modele}"
    if non_notees:
        n = len(non_notees)
        mots = "action de migration non notée" if n == 1 else "actions de migration non notées"
        texte += f" ; {n} {mots} ({', '.join(non_notees)})"
    return f"{texte} : voir {GUIDE}."
