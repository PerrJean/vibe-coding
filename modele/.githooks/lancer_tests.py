# Modèle vibe-coding 4.6
"""Tests de ./verifier : délai par fichier, rejeu unique, budgets, journal des mesures.

Sous-commandes :
    <python> .githooks/lancer_tests.py tests --budget-fichier S --facteur F
        --sortie-mesures FICHIER [--sans-budget LISTE] -- commande [arguments]
        Lit les fichiers de test sur stdin (un par ligne), lance « commande... <fichier> » pour
        chacun, avec un délai de S × F secondes ; LISTE : fichier qui nomme les tests sans budget
        par fichier (tests/lents.txt). Ajoute à FICHIER (TSV) une ligne par fichier (chemin,
        durée, statut, rejeu 0/1), puis « #compteurs<TAB>délais<TAB>rejeux<TAB>avertissements ».
        Code 0 si tout passe, 1 sinon. POSIX : SIGTERM ou SIGHUP tue l'arbre du test en cours,
        puis sort (code 143 ou 129).
    <python> .githooks/lancer_tests.py bilan --niveau NOM --budget-niveau S --duree S
        --attente S --mode M --branche B --journal J --mesures-fichiers FICHIER [--pyramide C,CI,L]
        Avertit si la durée dépasse le budget du niveau ; ajoute une ligne au journal J. Code 0.
    <python> .githooks/lancer_tests.py mesures --journal J
        Une ligne par mode : « <mode> : <n> passage(s), médiane <x> s, maximum <y> s, ... ».
        Journal absent : « aucune mesure : <J> absent », code 0.

API (horloge et exécuteur injectables) :
    demarrer(argv) -> subprocess.Popen
        Lance argv dans son propre arbre (POSIX : nouvelle session ; Windows : nouveau groupe),
        stdout et stderr hérités, stdin vide ; POSIX : descripteurs hérités (close_fds=False),
        dont le verrou du poste : le test tient la place tant qu'il vit.
    tuer_arbre(processus, attendre=True)
        Tue le processus et tous ses descendants (POSIX : os.killpg SIGKILL ; Windows :
        taskkill /T /F /PID), puis attend sa fin si attendre.
    executer_fichier(commande, fichier, delai) -> (code, en_delai)
        demarrer(commande + [fichier]) ; au délai, tuer_arbre : code vaut alors None et
        en_delai True.
    lancer_fichiers(fichiers, commande, *, budget_fichier, facteur, sans_budget=(),
                    horloge=time.monotonic, executer=executer_fichier, sortie=None) -> Resultat
        Délai d'un fichier : budget_fichier × facteur ; DELAI_SANS_BUDGET pour un fichier de
        sans_budget, qui n'a pas non plus d'avertissement de budget. Un fichier en délai est
        rejoué une fois, après les autres ; un échec ordinaire ne l'est jamais. Durée mesurée par
        horloge : celle du passage, ou celle du rejeu pour un fichier rejoué (le passage en délai
        ne compte pas) ; au-delà de budget_fichier : avertissement qui nomme le fichier et
        propose tests/lents.txt.
    Resultat : .code (0 ou 1) ; .fichiers, liste dans l'ordre reçu de
        (chemin, duree, statut, rejeu), statut STATUT_OK, STATUT_ECHEC ou STATUT_DELAI (final,
        après rejeu), duree comme ci-dessus, rejeu booléen ; .delais : fichiers arrêtés au délai
        au premier passage ;
        .rejeux : rejeux lancés ; .avertissements : textes des avertissements.
    bilan(*, niveau, budget_niveau, duree, attente, mode, branche, journal, fichiers, delais,
          rejeux, pyramide=None, horloge_murale=datetime.now, sortie=None) -> nombre d'avertissements
        fichiers : comme Resultat.fichiers. Durée au-delà du budget du niveau : avertissement qui
        nomme les trois fichiers les plus lents. Ajoute au journal (TSV, en-tête ENTETE_JOURNAL
        si nouveau) : date ISO de horloge_murale(), mode, branche, duree, attente, delais, rejeux.
        pyramide (commit, ci, lents) : imprime « pyramide : commit C, CI N, lents L ».
    resumer_journal(journal) -> {mode: (nombre, mediane, maximum)} des durées ; absent : {}.
    main(argv) -> code de sortie.
Avertissements imprimés sur sortie (défaut : stdout), préfixés de PREFIXE_AVERT.
"""
import argparse
import datetime
import os
import signal
import statistics
import subprocess
import sys
import time

BUDGET_FICHIER = 10           # secondes, budget d'un fichier de test
FACTEUR_DELAI = 5             # délai d'un fichier : budget × facteur
DELAI_SANS_BUDGET = 1800      # délai d'un fichier de tests/lents.txt : budget du niveau lents
LISTE_LENTS = "tests/lents.txt"

STATUT_OK = "ok"
STATUT_ECHEC = "echec"
STATUT_DELAI = "delai"

ENTETE_JOURNAL = ("date", "mode", "branche", "duree", "attente", "delais", "rejeux")
PREFIXE_AVERT = "  AVERT  "
MARQUE_COMPTEURS = "#compteurs"
CODE_COMMANDE_INTROUVABLE = 127


class Resultat:
    """Résultat de lancer_fichiers."""

    def __init__(self, code, fichiers, delais, rejeux, avertissements):
        self.code = code
        self.fichiers = fichiers
        self.delais = delais
        self.rejeux = rejeux
        self.avertissements = avertissements


def _ecrire(sortie, texte):
    sortie.write(texte + "\n")
    sortie.flush()


def _nombre(valeur, decimales=1):
    """Entier sans décimale, sinon arrondi à decimales."""
    valeur = float(valeur)
    if valeur.is_integer():
        return str(int(valeur))
    return ("%." + str(decimales) + "f") % valeur


def demarrer(argv):
    """Lance argv dans son propre arbre de processus ; rend le Popen."""
    if os.name == "nt":
        return subprocess.Popen(argv, stdin=subprocess.DEVNULL,
                                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    # close_fds=False : le test hérite du descripteur du verrou du poste, et tient la place
    # tant qu'il vit, même si son lanceur meurt.
    return subprocess.Popen(argv, stdin=subprocess.DEVNULL, start_new_session=True,
                            close_fds=False)


def tuer_arbre(processus, attendre=True):
    """Tue le processus et ses descendants, puis attend sa fin (si attendre)."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(processus.pid)],
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        if processus.poll() is None:
            processus.kill()
    else:
        try:
            os.killpg(processus.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass  # groupe déjà vide
    if attendre:
        processus.wait()


_test_en_cours = None   # Popen du fichier de test qui tourne, tué par _arreter


def _arreter(numero, _cadre):
    """SIGTERM, SIGHUP : tue l'arbre du test en cours, sans l'attendre (executer_fichier
    l'attend), puis sort (code 128 + numéro)."""
    if _test_en_cours is not None:
        tuer_arbre(_test_en_cours, attendre=False)
    raise SystemExit(128 + numero)


def executer_fichier(commande, fichier, delai):
    """Lance commande + [fichier] ; au délai, tue l'arbre. Rend (code, en_delai)."""
    global _test_en_cours
    try:
        processus = demarrer(list(commande) + [fichier])
    except OSError as erreur:
        _ecrire(sys.stderr, "  commande de test impossible à lancer : %s" % erreur)
        return CODE_COMMANDE_INTROUVABLE, False
    _test_en_cours = processus
    try:
        return processus.wait(timeout=delai), False
    except subprocess.TimeoutExpired:
        tuer_arbre(processus)
        return None, True
    except BaseException:  # Ctrl+C, SIGTERM, SIGHUP : l'arbre, hors du groupe, ne les reçoit pas
        tuer_arbre(processus)
        raise
    finally:
        _test_en_cours = None


def lancer_fichiers(fichiers, commande, *, budget_fichier, facteur, sans_budget=(),
                    horloge=time.monotonic, executer=executer_fichier, sortie=None):
    """Lance chaque fichier avec son délai, rejoue une fois ceux en délai ; rend un Resultat."""
    sortie = sys.stdout if sortie is None else sortie
    sans_budget = set(sans_budget)
    ordre = list(dict.fromkeys(fichiers))
    avertissements = []

    def avertir(texte):
        avertissements.append(texte)
        _ecrire(sortie, PREFIXE_AVERT + texte)

    def passer(fichier):
        delai = DELAI_SANS_BUDGET if fichier in sans_budget else budget_fichier * facteur
        debut = horloge()
        code, en_delai = executer(commande, fichier, delai)
        return code, en_delai, horloge() - debut, delai

    issues = {}
    en_delai = []
    for fichier in ordre:
        code, arrete, duree, delai = passer(fichier)
        if arrete:
            en_delai.append(fichier)
            statut = STATUT_DELAI
            _ecrire(sortie, "  délai  %s : arrêté à %s s, rejoué après les autres"
                    % (fichier, _nombre(delai)))
        else:
            statut = STATUT_OK if code == 0 else STATUT_ECHEC
            if code != 0:
                _ecrire(sortie, "  échec  %s (code %s)" % (fichier, code))
        issues[fichier] = (duree, statut, False)
    for fichier in en_delai:
        _ecrire(sortie, "  rejeu  %s (1 sur 1)" % fichier)
        code, arrete, duree, delai = passer(fichier)
        if arrete:
            statut = STATUT_DELAI
            _ecrire(sortie, "  délai  %s : de nouveau arrêté à %s s au rejeu, échec « délai »"
                    % (fichier, _nombre(delai)))
        elif code == 0:
            statut = STATUT_OK
            avertir("%s : arrêté au délai, vert au rejeu. Test instable, ou poste chargé ?"
                    % fichier)
        else:
            statut = STATUT_ECHEC
            _ecrire(sortie, "  échec  %s au rejeu (code %s)" % (fichier, code))
        issues[fichier] = (duree, statut, True)
    for fichier in ordre:
        duree, statut, _ = issues[fichier]
        if fichier not in sans_budget and statut != STATUT_DELAI and duree > budget_fichier:
            avertir("%s : %s s, au-delà du budget de %s s par fichier. Le nommer dans %s ?"
                    % (fichier, _nombre(duree), _nombre(budget_fichier), LISTE_LENTS))
    resultats = [(f,) + issues[f] for f in ordre]
    code = 0 if all(statut == STATUT_OK for _, _, statut, _ in resultats) else 1
    return Resultat(code, resultats, len(en_delai), len(en_delai), avertissements)


def _assainir(texte):
    return str(texte).replace("\t", " ").replace("\r", " ").replace("\n", " ")


def bilan(*, niveau, budget_niveau, duree, attente, mode, branche, journal, fichiers, delais,
          rejeux, pyramide=None, horloge_murale=datetime.datetime.now, sortie=None):
    """Avertit au-delà du budget du niveau, ajoute la ligne du journal ; rend le nombre
    d'avertissements."""
    sortie = sys.stdout if sortie is None else sortie
    nombre = 0
    _ecrire(sortie, "== Mesures, niveau %s : %s s, budget %s s" % (niveau, _nombre(duree),
                                                                    _nombre(budget_niveau)))
    if duree > budget_niveau:
        lents = sorted(fichiers, key=lambda f: f[1], reverse=True)[:3]
        noms = ", ".join("%s (%s s)" % (f[0], _nombre(f[1])) for f in lents)
        _ecrire(sortie, PREFIXE_AVERT + "niveau %s au-delà de son budget (%s s pour %s s). "
                "Plus lents : %s" % (niveau, _nombre(duree), _nombre(budget_niveau),
                                     noms or "aucun fichier de test mesuré"))
        nombre += 1
    if pyramide is not None:
        _ecrire(sortie, "  pyramide : commit %d, CI %d, lents %d" % tuple(pyramide))
    ligne = (horloge_murale().isoformat(timespec="seconds"), _assainir(mode),
             _assainir(branche), _nombre(duree), _nombre(attente), str(int(delais)),
             str(int(rejeux)))
    try:
        nouveau = not os.path.exists(journal) or os.path.getsize(journal) == 0
        with open(journal, "a", encoding="utf-8", newline="\n") as f:
            if nouveau:
                f.write("\t".join(ENTETE_JOURNAL) + "\n")
            f.write("\t".join(ligne) + "\n")
    except OSError as erreur:
        _ecrire(sortie, PREFIXE_AVERT + "journal des mesures non écrit : %s" % erreur)
        nombre += 1
    return nombre


def _lire_journal(journal):
    """Lignes du journal en dictionnaires ; en-tête et lignes illisibles sautés."""
    try:
        with open(journal, encoding="utf-8", errors="replace") as f:
            lignes = f.read().splitlines()
    except FileNotFoundError:
        return []
    passages = []
    for ligne in lignes:
        champs = ligne.split("\t")
        if len(champs) != len(ENTETE_JOURNAL) or champs[0] == ENTETE_JOURNAL[0]:
            continue
        passage = dict(zip(ENTETE_JOURNAL, champs))
        try:
            for cle in ("duree", "attente", "delais", "rejeux"):
                passage[cle] = float(passage[cle])
        except ValueError:
            continue
        passages.append(passage)
    return passages


def resumer_journal(journal):
    """{mode: (nombre, médiane, maximum)} des durées du journal ; absent : {}."""
    durees = {}
    for passage in _lire_journal(journal):
        durees.setdefault(passage["mode"], []).append(passage["duree"])
    return {mode: (len(d), statistics.median(d), max(d)) for mode, d in durees.items()}


def _lire_liste(chemin):
    """Chemins nommés par une liste (un par ligne, # pour un commentaire) ; absente : vide."""
    if not chemin:
        return []
    try:
        with open(chemin, encoding="utf-8-sig") as f:
            lignes = [ligne.strip() for ligne in f]
    except FileNotFoundError:
        return []
    return [ligne for ligne in lignes if ligne and not ligne.startswith("#")]


def _lire_mesures(chemin):
    """(fichiers, délais, rejeux) d'un fichier écrit par la sous-commande tests."""
    fichiers, delais, rejeux = [], 0, 0
    try:
        with open(chemin, encoding="utf-8") as f:
            lignes = f.read().splitlines()
    except FileNotFoundError:
        return fichiers, delais, rejeux
    for ligne in lignes:
        champs = ligne.split("\t")
        try:
            if champs[0] == MARQUE_COMPTEURS and len(champs) >= 3:
                delais += int(champs[1])
                rejeux += int(champs[2])
            elif len(champs) == 4:
                fichiers.append((champs[0], float(champs[1]), champs[2], champs[3] == "1"))
        except ValueError:
            continue
    return fichiers, delais, rejeux


def _commande_tests(arguments, commande):
    fichiers = [ligne.strip() for ligne in sys.stdin.read().splitlines() if ligne.strip()]
    anciens = {}
    if os.name != "nt":  # Windows : le job object du verrou tue l'arbre avec le lanceur
        for numero in (signal.SIGTERM, signal.SIGHUP):
            anciens[numero] = signal.signal(numero, _arreter)
    try:
        resultat = lancer_fichiers(fichiers, commande, budget_fichier=arguments.budget_fichier,
                                   facteur=arguments.facteur,
                                   sans_budget=_lire_liste(arguments.sans_budget))
    finally:
        for numero, ancien in anciens.items():
            signal.signal(numero, ancien)
    with open(arguments.sortie_mesures, "a", encoding="utf-8", newline="\n") as f:
        for chemin, duree, statut, rejeu in resultat.fichiers:
            f.write("%s\t%s\t%s\t%d\n" % (chemin, _nombre(duree, 2), statut, rejeu))
        f.write("%s\t%d\t%d\t%d\n" % (MARQUE_COMPTEURS, resultat.delais, resultat.rejeux,
                                      len(resultat.avertissements)))
    return resultat.code


def _commande_bilan(arguments):
    fichiers, delais, rejeux = _lire_mesures(arguments.mesures_fichiers)
    pyramide = None
    if arguments.pyramide:
        pyramide = tuple(int(n) for n in arguments.pyramide.split(","))
    bilan(niveau=arguments.niveau, budget_niveau=arguments.budget_niveau,
          duree=arguments.duree, attente=arguments.attente, mode=arguments.mode,
          branche=arguments.branche, journal=arguments.journal, fichiers=fichiers,
          delais=delais, rejeux=rejeux, pyramide=pyramide)
    return 0


def _commande_mesures(arguments):
    passages = _lire_journal(arguments.journal)
    if not passages:
        print("  aucune mesure : %s absent ou vide" % arguments.journal)
        return 0
    resume = resumer_journal(arguments.journal)
    for mode in sorted(resume):
        siens = [p for p in passages if p["mode"] == mode]
        nombre, mediane, maximum = resume[mode]
        print("  %s : %d passage(s), médiane %s s, maximum %s s, attente max %s s, "
              "délais %d, rejeux %d"
              % (mode, nombre, _nombre(mediane), _nombre(maximum),
                 _nombre(max(p["attente"] for p in siens)),
                 sum(p["delais"] for p in siens), sum(p["rejeux"] for p in siens)))
    return 0


def _parseur():
    parseur = argparse.ArgumentParser(prog="lancer_tests.py")
    sous = parseur.add_subparsers(dest="commande", required=True)
    tests = sous.add_parser("tests")
    tests.add_argument("--budget-fichier", type=float, default=BUDGET_FICHIER)
    tests.add_argument("--facteur", type=float, default=FACTEUR_DELAI)
    tests.add_argument("--sortie-mesures", required=True)
    tests.add_argument("--sans-budget")
    bil = sous.add_parser("bilan")
    for option in ("--niveau", "--mode", "--branche", "--journal", "--mesures-fichiers"):
        bil.add_argument(option, required=True)
    for option in ("--budget-niveau", "--duree", "--attente"):
        bil.add_argument(option, type=float, required=True)
    bil.add_argument("--pyramide")
    sous.add_parser("mesures").add_argument("--journal", required=True)
    return parseur


def main(argv):
    """Sous-commandes tests, bilan, mesures ; rend le code de sortie."""
    argv = list(argv)
    commande = []
    if "--" in argv:
        separation = argv.index("--")
        argv, commande = argv[:separation], argv[separation + 1:]
    parseur = _parseur()
    arguments = parseur.parse_args(argv)
    if arguments.commande == "tests":
        if not commande:
            parseur.error("tests : commande manquante après --")
        return _commande_tests(arguments, commande)
    if arguments.commande == "bilan":
        return _commande_bilan(arguments)
    return _commande_mesures(arguments)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
