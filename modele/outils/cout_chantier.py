#!/usr/bin/env python3
# Modèle vibe-coding 4.7
"""Relève le coût d'un chantier dans les transcriptions de Claude Code.

Total : entrée + création de cache + sortie, chaque réponse (message.id) comptée une fois, sur la
session et ses sous-agents ; lectures de cache à part. Rôles, part de reprise ; --ecart : écart
médian des cinq derniers chantiers clos du registre.
"""
import argparse
import datetime
import fractions
import json
import math
import os
import re
import sys
import unicodedata

USAGE = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
ROLES = ("session", "spec", "tests", "code", "revue", "corrections", "autre")
MOTS_CLES = (("revue", "revue"), ("relecture", "revue"), ("corrig", "corrections"),
             ("correct", "corrections"), ("spec", "spec"), ("test", "tests"), ("cod", "code"))
VERDICT = "NE PASSE PAS"
FORMES = ("%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M%z")
JOUR = re.compile(r"(\d{4})-(\d\d)-(\d\d)$")
FICHE = re.compile(r"\d{4}-.+\.md$")
CLOS = re.compile(r"clos\s+(\d{4}-\d\d-\d\d)$")
UTC = datetime.timezone.utc

class ErreurUsage(Exception):
    """Erreur d'usage : code 2 et un message."""

def lire_instant(texte):
    """Instant ISO 8601 (suffixe Z ou décalage) ramené en UTC, sinon None."""
    if not isinstance(texte, str):
        return None
    norme = re.sub(r"(\.\d{6})\d+", r"\1", texte.strip())
    for forme in FORMES:
        try:
            return datetime.datetime.strptime(norme, forme).astimezone(UTC)
        except ValueError:
            pass
    return None

def lire_borne(texte, option, fin=False):
    """Date AAAA-MM-JJ (jour entier en UTC) ou instant ISO 8601."""
    jour = JOUR.match(texte.strip())
    if jour:
        try:
            debut = datetime.datetime(*[int(x) for x in jour.groups()], tzinfo=UTC)
        except ValueError:
            raise ErreurUsage("%s : date impossible « %s »" % (option, texte))
        return debut + datetime.timedelta(days=1, microseconds=-1) if fin else debut
    instant = lire_instant(texte)
    if instant is None:
        raise ErreurUsage("%s : borne illisible « %s » (AAAA-MM-JJ ou instant ISO 8601)"
                          % (option, texte))
    return instant

def dans_bornes(instant, bornes):
    depuis, jusqua = bornes
    if instant is None:
        return depuis is None and jusqua is None
    return (depuis is None or instant >= depuis) and (jusqua is None or instant <= jusqua)

def elargir(intervalle, instant):
    if instant is not None:
        intervalle[0] = instant if intervalle[0] is None else min(intervalle[0], instant)
        intervalle[1] = instant if intervalle[1] is None else max(intervalle[1], instant)

def montrer(instant):
    return instant.strftime("%Y-%m-%dT%H:%M:%SZ")

def nom_fichier(chemin):
    return re.sub(r"\.jsonl$", "", os.path.basename(chemin))

def role_de(description):
    """Premier mot de la description qui commence par un radical connu, sinon « autre »."""
    decompose = unicodedata.normalize("NFD", (description or "").lower())
    norme = "".join(c for c in decompose if not unicodedata.combining(c))
    for mot in re.findall(r"\w+", norme):
        for radical, role in MOTS_CLES:
            if mot.startswith(radical):
                return role
    return "autre"

def lire_description(chemin, reelle):
    meta = os.path.join(os.path.dirname(chemin), nom_fichier(chemin) + ".meta.json")
    if not dans_racine(meta, reelle):
        return None
    try:
        with open(meta, encoding="utf-8", errors="replace") as flux:
            donnees = json.load(flux)
    except (OSError, ValueError, RecursionError):
        return None
    description = donnees.get("description") if isinstance(donnees, dict) else None
    return description if isinstance(description, str) and description.strip() else None

def fiche_fichier(chemin, session, groupe, reelle):
    description = None if session else lire_description(chemin, reelle)
    return {"chemin": chemin, "session": session, "groupe": groupe,
            "nom": "session" if session else description or nom_fichier(chemin),
            "role": "session" if session else role_de(description),
            "rendus": {"handback": [], "texte": []}, "attente": None}

def sous_agents_de(chemin, reelle):
    dossier = os.path.join(os.path.dirname(chemin), nom_fichier(chemin), "subagents")
    chemins = [os.path.join(dossier, n) for n in lister(dossier) if n.endswith(".jsonl")]
    return [c for c in chemins if os.path.isfile(c) and dans_racine(c, reelle)]

def rassembler(chemins, reelle):
    """Ordre de lecture : chaque session suivie de ses sous-agents ; chaque fichier une fois."""
    fichiers, groupes, vus = [], [], set()
    for chemin in chemins:
        cle = os.path.normcase(os.path.abspath(chemin))
        if cle in vus:
            continue
        session = os.path.basename(os.path.dirname(os.path.abspath(chemin))) != "subagents"
        groupes.append({"id": nom_fichier(chemin), "span": [None, None], "branches": [], "cout": 0})
        agents = sous_agents_de(chemin, reelle) if session else []
        lot = [(chemin, session)] + [(a, False) for a in agents]
        for fichier, est_session in lot:
            cle = os.path.normcase(os.path.abspath(fichier))
            if cle not in vus:
                vus.add(cle)
                fichiers.append(fiche_fichier(fichier, est_session, len(groupes) - 1, reelle))
    return fichiers, groupes

def entier(valeur):
    return valeur if isinstance(valeur, int) and not isinstance(valeur, bool) and valeur > 0 else 0

def porte_texte(message):
    """Contenu chaîne, ou au moins un bloc text (pas seulement des tool_result)."""
    contenu = message.get("content")
    return isinstance(contenu, str) or isinstance(contenu, list) and any(
        isinstance(b, dict) and b.get("type") == "text" for b in contenu)

def cle_reponse(etat, objet, message):
    """message.id, sinon l'uuid de la ligne, sinon la ligne seule."""
    for genre, valeur in (("id", message.get("id")), ("uuid", objet.get("uuid"))):
        if isinstance(valeur, str) and valeur:
            return (genre, valeur)
    etat["anonymes"] += 1
    return ("ligne", etat["anonymes"])

def compter(etat, idx, objet, message, usage, instant):
    """Une réponse comptée une fois : chaque compteur au plus grand de ses lignes."""
    cle = cle_reponse(etat, objet, message)
    valeurs = [entier(usage.get(k)) for k in USAGE]
    reponse = etat["reponses"].get(cle)
    if reponse is None:
        etat["reponses"][cle] = {"n": valeurs, "t": instant, "f": idx}
    else:
        reponse["n"] = [max(a, b) for a, b in zip(reponse["n"], valeurs)]
    elargir(etat["periode"], instant)

def noter_rendu(fichier, genre, instant, texte):
    """Un rendu, NE PASSE PAS si sa première ligne qui contient PASSE le dit."""
    lignes = [l for l in texte.splitlines() if "PASSE" in l] if isinstance(texte, str) else []
    fichier["rendus"][genre].append((instant, bool(lignes) and VERDICT in lignes[0]))

def clore_tour(fichier):
    if fichier["attente"]:
        noter_rendu(fichier, "texte", *fichier["attente"])
        fichier["attente"] = None

def lire_rendus(fichier, message, instant):
    """Chaque SubagentHandback est un rendu ; le dernier bloc text du tour attend sa fin."""
    contenu = message.get("content")
    blocs = contenu if isinstance(contenu, list) else [{"type": "text", "text": contenu}]
    for bloc in (b for b in blocs if isinstance(b, dict)):
        if bloc.get("type") == "tool_use" and bloc.get("name") == "SubagentHandback":
            entree = bloc.get("input") if isinstance(bloc.get("input"), dict) else {}
            noter_rendu(fichier, "handback", instant, entree.get("message"))
        elif bloc.get("type") == "text" and isinstance(bloc.get("text"), str):
            fichier["attente"] = (instant, bloc["text"])

def traiter_ligne(etat, idx, objet):
    instant = lire_instant(objet.get("timestamp"))
    if not dans_bornes(instant, etat["bornes"]):
        return
    fichier = etat["fichiers"][idx]
    groupe = etat["groupes"][fichier["groupe"]]
    elargir(groupe["span"], instant)
    branche = objet.get("gitBranch")
    if isinstance(branche, str) and branche and branche not in groupe["branches"]:
        groupe["branches"].append(branche)
    message = objet.get("message")
    if not isinstance(message, dict):
        return
    if objet.get("type") == "user" and porte_texte(message):
        clore_tour(fichier)
    if objet.get("type") != "assistant":
        return
    lire_rendus(fichier, message, instant)
    usage = message.get("usage")
    if isinstance(usage, dict):
        compter(etat, idx, objet, message, usage, instant)

def lire_transcription(etat, idx):
    chemin = etat["fichiers"][idx]["chemin"]
    try:
        with open(chemin, encoding="utf-8", errors="replace") as flux:
            for brut in flux:
                if not brut.strip():
                    continue
                try:
                    objet = json.loads(brut)
                except (ValueError, RecursionError):
                    objet = None
                if isinstance(objet, dict):
                    traiter_ligne(etat, idx, objet)
                else:
                    etat["illisibles"] += 1
    except OSError as erreur:
        raise ErreurUsage("lecture impossible de %s : %s" % (chemin, erreur))
    clore_tour(etat["fichiers"][idx])

def trouver_coupure(etat, forcee):
    """Premier rendu NE PASSE PAS d'une revue (handbacks, sinon fins de tour), ou coupure forcée."""
    if forcee is not None:
        return forcee, None
    revues = [(instant, i, f["nom"]) for i, f in enumerate(etat["fichiers"]) if f["role"] == "revue"
              for instant, refus in f["rendus"]["handback"] or f["rendus"]["texte"]
              if refus and instant is not None]
    return (min(revues)[0], min(revues)[2]) if revues else (None, None)

def agreger(etat, coupure):
    bilan = dict(total=0, cache=0, reprise=0, contexte=None, roles=dict.fromkeys(ROLES, 0))
    for reponse in etat["reponses"].values():
        entree, creation, lecture, sortie = reponse["n"]
        cout = entree + creation + sortie
        fichier = etat["fichiers"][reponse["f"]]
        apres = None not in (coupure, reponse["t"]) and reponse["t"] > coupure
        role = "corrections" if apres and fichier["role"] in ("tests", "code") else fichier["role"]
        bilan["total"] += cout
        bilan["cache"] += lecture
        bilan["roles"][role] += cout
        etat["groupes"][fichier["groupe"]]["cout"] += cout
        if apres:
            bilan["reprise"] += cout
        contexte = entree + creation + lecture
        if bilan["contexte"] is None or contexte > bilan["contexte"][0]:
            bilan["contexte"] = (contexte, fichier["nom"])
    return bilan

def milliers(n):
    return (n + 500) // 1000

def pourcent(part, total):
    return (200 * part + total) // (2 * total) if total else 0

def compte(n, singulier, pluriel):
    return "%d %s" % (n, pluriel if n > 1 else singulier)

def lignes_fichiers(etat):
    sessions = sum(1 for f in etat["fichiers"] if f["session"])
    agents = len(etat["fichiers"]) - sessions
    debut, fin = etat["periode"]
    return ["fichiers lus : %s, %s, %s" % (
                compte(sessions, "session", "sessions"),
                compte(agents, "sous-agent", "sous-agents"),
                compte(etat["illisibles"], "ligne illisible", "lignes illisibles")),
            "période : du %s au %s" % (montrer(debut), montrer(fin)) if debut
            else "période : aucune réponse datée comptée"]

def ligne_reprise(bilan, coupure, auteur, forcee):
    part = pourcent(bilan["reprise"], bilan["total"])
    if forcee is not None:
        return "reprise : %d %% après la coupure forcée par --reprise-depuis au %s" % (
            part, montrer(forcee))
    if coupure is None:
        return "reprise : 0 %, aucune revue NE PASSE PAS"
    return "reprise : %d %% après la coupure du %s, premier rendu NE PASSE PAS d'une revue : %s" % (
        part, montrer(coupure), auteur)

def lignes_releve(etat, bilan, coupure, auteur, forcee):
    lignes = lignes_fichiers(etat)
    total, cache = bilan["total"], bilan["cache"]
    lignes.append("total : %d (%d tokens : entrée, création de cache, sortie)"
                  % (milliers(total), total))
    lignes.append("cache : %d (%d tokens lus en cache, hors total)" % (milliers(cache), cache))
    taille, nom = bilan["contexte"] or (None, None)
    lignes.append("contexte le plus long : aucune réponse comptée" if taille is None else
                  "contexte le plus long : %d (%d tokens), %s" % (milliers(taille), taille, nom))
    lignes.append("rôles :")
    lignes += ["  %s : %d (%d)" % (role, milliers(n), n)
               for role, n in ((r, bilan["roles"][r]) for r in ROLES) if n]
    lignes.append(ligne_reprise(bilan, coupure, auteur, forcee))
    return lignes

def lignes_branche(branche, groupes):
    lignes = ["sessions de la branche %s : %d" % (branche, len(groupes))]
    for groupe in groupes:
        debut, fin = groupe["span"]
        periode = "%s → %s" % (montrer(debut), montrer(fin)) if debut else "aucune ligne datée"
        lignes.append("  %s : %s, branches %s ; coût %d (%d)" % (
            groupe["id"], periode, ", ".join(groupe["branches"]) or "aucune",
            milliers(groupe["cout"]), groupe["cout"]))
    return lignes

def releve(chemins, bornes, forcee, branche=None, reelle=None):
    fichiers, groupes = rassembler(chemins, reelle)
    etat = {"fichiers": fichiers, "groupes": groupes, "bornes": bornes, "reponses": {},
            "illisibles": 0, "anonymes": 0, "periode": [None, None]}
    for idx in range(len(fichiers)):
        lire_transcription(etat, idx)
    coupure, auteur = trouver_coupure(etat, forcee)
    bilan = agreger(etat, coupure)
    lignes = lignes_branche(branche, groupes) if branche is not None else []
    return lignes + lignes_releve(etat, bilan, coupure, auteur, forcee)

def dans_racine(chemin, reelle):
    try:
        cible = os.path.normcase(os.path.realpath(chemin)) if reelle else None
        return reelle is None or os.path.commonpath([cible, reelle]) == reelle
    except ValueError:
        return False

def porte_branche(chemin, branche):
    """Vrai dès qu'une ligne porte gitBranch égal à la branche ; rien n'est gardé en mémoire."""
    echappee = json.dumps(branche)[1:-1]
    try:
        with open(chemin, encoding="utf-8", errors="replace") as flux:
            for brut in flux:
                if branche not in brut and echappee not in brut:
                    continue
                try:
                    objet = json.loads(brut)
                except (ValueError, RecursionError):
                    continue
                if isinstance(objet, dict) and objet.get("gitBranch") == branche:
                    return True
    except OSError:
        return False
    return False

def lister(dossier):
    try:
        return sorted(os.listdir(dossier))
    except OSError:
        return []

def sessions_de_branche(racine, branche):
    """Sessions de premier niveau de chaque dossier immédiat de la racine, liens sortants exclus."""
    if not os.path.isdir(racine):
        raise ErreurUsage("--racine : dossier absent : %s" % racine)
    reelle = os.path.normcase(os.path.realpath(racine))
    trouvees = []
    for projet in (os.path.join(racine, n) for n in lister(racine)):
        if os.path.isdir(projet) and dans_racine(projet, reelle):
            chemins = [os.path.join(projet, n) for n in lister(projet) if n.endswith(".jsonl")]
            trouvees += [c for c in chemins if os.path.isfile(c) and dans_racine(c, reelle)
                         and porte_branche(c, branche)]
    if not trouvees:
        raise ErreurUsage("aucune session de la branche %s sous %s" % (branche, racine))
    return trouvees, reelle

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
    if not os.path.isdir(dossier):
        raise ErreurUsage("--ecart : dossier absent : %s" % dossier)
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

def lire_arguments(argv):
    parseur = argparse.ArgumentParser(prog="cout_chantier.py", description=__doc__.splitlines()[0])
    parseur.add_argument("transcriptions", nargs="*", metavar="TRANSCRIPTION",
                         help=".jsonl de session (ses sous-agents suivent) ou de sous-agent")
    parseur.add_argument("--depuis", help="borne basse : AAAA-MM-JJ (UTC) ou instant ISO 8601")
    parseur.add_argument("--jusqua", help="borne haute, incluse : AAAA-MM-JJ ou instant")
    parseur.add_argument("--reprise-depuis", metavar="INSTANT", help="force la coupure de reprise")
    parseur.add_argument("--branche", help="sessions dont une ligne porte cette branche git")
    parseur.add_argument("--racine", help="dossier des projets (défaut : ~/.claude/projects)")
    parseur.add_argument("--ecart", metavar="REGISTRE", help="écart médian des chantiers clos")
    return parseur.parse_args(argv)

def verifier_releve(args):
    """Bornes et coupure forcée lues ; toute incohérence d'usage lève ErreurUsage."""
    if args.branche is not None and args.transcriptions:
        raise ErreurUsage("chemins et --branche s'excluent")
    if args.racine is not None and args.branche is None:
        raise ErreurUsage("--racine ne s'emploie qu'avec --branche")
    if args.branche is None and not args.transcriptions:
        raise ErreurUsage("aucune transcription donnée (chemins .jsonl ou --branche)")
    depuis = lire_borne(args.depuis, "--depuis") if args.depuis is not None else None
    jusqua = lire_borne(args.jusqua, "--jusqua", fin=True) if args.jusqua is not None else None
    if depuis is not None and jusqua is not None and depuis > jusqua:
        raise ErreurUsage("bornes inversées : --depuis après --jusqua")
    forcee = lire_instant(args.reprise_depuis)
    if args.reprise_depuis is not None and forcee is None:
        raise ErreurUsage("--reprise-depuis : instant illisible « %s »" % args.reprise_depuis)
    for chemin in args.transcriptions:
        if not os.path.isfile(chemin):
            raise ErreurUsage("fichier absent : %s" % chemin)
    return (depuis, jusqua), forcee

def executer(args):
    if args.ecart is not None:
        autres = (args.depuis, args.jusqua, args.reprise_depuis, args.branche, args.racine)
        if args.transcriptions or any(o is not None for o in autres):
            raise ErreurUsage("--ecart s'emploie seul")
        return mode_ecart(args.ecart)
    bornes, forcee = verifier_releve(args)
    if args.branche is None:
        return releve(args.transcriptions, bornes, forcee)
    racine = args.racine or os.path.join(os.path.expanduser("~"), ".claude", "projects")
    sessions, reelle = sessions_de_branche(racine, args.branche)
    return releve(sessions, bornes, forcee, args.branche, reelle)

def main(argv=None):
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8", errors="replace")
    args = lire_arguments(argv)
    try:
        lignes = executer(args)
    except ErreurUsage as erreur:
        print("cout_chantier : %s" % erreur, file=sys.stderr)
        return 2
    print("\n".join(lignes))
    return 0

if __name__ == "__main__":
    sys.exit(main())
