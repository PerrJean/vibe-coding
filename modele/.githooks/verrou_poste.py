"""Verrou du poste : une suite lourde à la fois, pour tous les dépôts du poste.

Prend une place dans le dossier des places du compte (verrou du système sur place-<i>.verrou),
lance la commande, rend la place. Le système relâche la place si le processus meurt.
Nombre de places : fichier « places » du dossier (un entier ; absent : 1).
Dossier : variable VIBE_PLACES, sinon ~/.config/vibe-coding/places.

Usage :
    <python> .githooks/verrou_poste.py [--depot NOM] [--mode MODE] -- commande [arguments]
"""
import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

try:
    import fcntl
except ImportError:  # Windows
    fcntl = None
    import msvcrt

ATTENTE_MAX = 1800            # secondes d'attente au plus, puis « place non obtenue »
INTERVALLE_MESSAGE = 30       # secondes entre deux messages d'attente
INTERVALLE_ESSAI = 0.1        # secondes entre deux essais de prise
CODE_PLACE_NON_OBTENUE = 75   # distinct de 1 (échec) et de 2 (usage)
VARIABLE_DOSSIER = "VIBE_PLACES"

CODE_INTERRUPTION = 130
CODE_COMMANDE_INTROUVABLE = 127
PREFIXE = "verrou du poste : "
SEPARATEUR_QUI = "\t"


class PlaceNonObtenue(Exception):
    """Attente maximale dépassée sans place libre."""


class Place:
    """Place tenue : verrou du système sur place-<numero>.verrou, jusqu'à rendre()."""

    def __init__(self, numero, total, descripteur):
        self.numero = numero
        self.total = total
        self._descripteur = descripteur

    def rendre(self):
        """Relâche le verrou et ferme le fichier ; sans effet au deuxième appel."""
        descripteur, self._descripteur = self._descripteur, None
        if descripteur is None:
            return
        try:
            _deverrouiller(descripteur)
        finally:
            os.close(descripteur)


def _ecrire(sortie, texte):
    sortie.write(texte + "\n")
    sortie.flush()


def _verrouiller(descripteur):
    """Essaie sans bloquer ; rend True si le verrou est pris."""
    try:
        if fcntl is not None:
            fcntl.flock(descripteur, fcntl.LOCK_EX | fcntl.LOCK_NB)
        else:
            os.lseek(descripteur, 0, os.SEEK_SET)
            msvcrt.locking(descripteur, msvcrt.LK_NBLCK, 1)
    except OSError:
        return False
    return True


def _deverrouiller(descripteur):
    try:
        if fcntl is not None:
            fcntl.flock(descripteur, fcntl.LOCK_UN)
        else:
            os.lseek(descripteur, 0, os.SEEK_SET)
            msvcrt.locking(descripteur, msvcrt.LK_UNLCK, 1)
    except OSError:
        pass  # la fermeture du descripteur relâche le verrou


def dossier_places(environ=None):
    """Dossier des places : VIBE_PLACES si posée et non vide, sinon celui du compte."""
    environ = os.environ if environ is None else environ
    valeur = environ.get(VARIABLE_DOSSIER)
    if valeur:
        return Path(valeur)
    return Path.home() / ".config" / "vibe-coding" / "places"


def lire_places(dossier, sortie=None):
    """Nombre de places du fichier « places » ; absent : 1 ; invalide : 1 et avertissement."""
    chemin = Path(dossier) / "places"
    try:
        texte = chemin.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return 1
    except (OSError, UnicodeDecodeError):
        texte = None
    if texte is not None and re.fullmatch(r"[0-9]+", texte.strip()):
        nombre = int(texte.strip())
        if nombre >= 1:
            return nombre
    sortie = sys.stderr if sortie is None else sortie
    _ecrire(sortie, PREFIXE + "fichier %s illisible (attendu : un entier >= 1) ; une place."
            % chemin)
    return 1


def _chemin(dossier, numero, extension):
    return Path(dossier) / ("place-%d.%s" % (numero, extension))


def _ecrire_qui(dossier, numero, depot, mode, sortie):
    ligne = SEPARATEUR_QUI.join((depot, mode, time.strftime("%H:%M:%S"), str(os.getpid())))
    try:
        with open(_chemin(dossier, numero, "qui"), "w", encoding="utf-8") as f:
            f.write(ligne + "\n")
    except OSError as erreur:
        _ecrire(sortie, PREFIXE + "place %d prise, occupant non inscrit (%s)" % (numero, erreur))


def _decrire_occupant(dossier, numero):
    """« place i tenue par <depot> (<mode>, depuis HH:MM:SS) », d'après place-<i>.qui."""
    try:
        with open(_chemin(dossier, numero, "qui"), encoding="utf-8", errors="replace") as f:
            champs = f.readline().rstrip("\r\n").split(SEPARATEUR_QUI)
    except OSError:
        champs = []
    if len(champs) >= 3 and champs[0]:
        return "place %d tenue par %s (%s, depuis %s)" % (numero, champs[0], champs[1], champs[2])
    return "place %d tenue par inconnu" % numero


def _message_attente(dossier, total):
    occupants = [_decrire_occupant(dossier, numero) for numero in range(1, total + 1)]
    return PREFIXE + "en attente d'une place ; " + " ; ".join(occupants)


def _essayer(dossier, total, descripteurs):
    """Essaie chaque place sans bloquer ; rend le numéro pris, ou None."""
    for numero in range(1, total + 1):
        if numero not in descripteurs:
            descripteurs[numero] = os.open(str(_chemin(dossier, numero, "verrou")),
                                           os.O_RDWR | os.O_CREAT, 0o666)
        if _verrouiller(descripteurs[numero]):
            return numero
    return None


def prendre_place(dossier, depot, mode, *, horloge=time.monotonic, dormir=time.sleep,
                  attente_max=ATTENTE_MAX, sortie=None):
    """Prend une place libre, en attendant au plus attente_max secondes selon horloge."""
    sortie = sys.stderr if sortie is None else sortie
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    total = lire_places(dossier, sortie)
    descripteurs = {}
    numero = None
    try:
        debut = horloge()
        prochain_message = debut
        while True:
            numero = _essayer(dossier, total, descripteurs)
            if numero is not None:
                break
            maintenant = horloge()
            if maintenant - debut > attente_max:
                raise PlaceNonObtenue("aucune place libre après %d s" % attente_max)
            if maintenant >= prochain_message:
                _ecrire(sortie, _message_attente(dossier, total))
                prochain_message = maintenant + INTERVALLE_MESSAGE
            dormir(INTERVALLE_ESSAI)
    finally:
        for autre, descripteur in descripteurs.items():
            if autre != numero:
                os.close(descripteur)
    _ecrire_qui(dossier, numero, depot, mode, sortie)
    return Place(numero, total, descripteurs[numero])


def _depot_par_defaut():
    """Nom du dossier racine du dépôt git courant, à défaut du répertoire courant."""
    try:
        resultat = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                                  text=True, encoding="utf-8", errors="replace")
    except OSError:
        resultat = None
    if resultat is not None and resultat.returncode == 0 and resultat.stdout.strip():
        return Path(resultat.stdout.strip()).name
    return Path.cwd().name


def _lire_arguments(argv):
    """Sépare les options (avant « -- ») de la commande (après)."""
    parseur = argparse.ArgumentParser(
        prog="verrou_poste.py",
        usage="%(prog)s [--depot NOM] [--mode MODE] -- commande [arguments]",
        description="Une suite lourde à la fois sur le poste.")
    parseur.add_argument("--depot", help="nom affiché aux autres (défaut : dossier du dépôt)")
    parseur.add_argument("--mode", default="commande", help="nature de la suite (défaut : commande)")
    if "--" in argv:
        separation = argv.index("--")
        options, commande = argv[:separation], argv[separation + 1:]
    else:
        options, commande = argv, []
    arguments = parseur.parse_args(options)
    if not commande:
        parseur.error("commande manquante après --")
    return arguments, commande


def _lancer(place, commande):
    try:
        return subprocess.call(commande)
    except OSError as erreur:
        _ecrire(sys.stderr, PREFIXE + "commande impossible à lancer : %s" % erreur)
        return CODE_COMMANDE_INTROUVABLE
    finally:
        place.rendre()


def main(argv=None, *, environ=None, horloge=time.monotonic, dormir=time.sleep):
    """Prend une place, lance la commande, rend la place ; rend le code de la commande."""
    argv = sys.argv[1:] if argv is None else list(argv)
    arguments, commande = _lire_arguments(argv)
    depot = arguments.depot or _depot_par_defaut()
    try:
        try:
            place = prendre_place(dossier_places(environ), depot, arguments.mode,
                                  horloge=horloge, dormir=dormir)
        except PlaceNonObtenue:
            _ecrire(sys.stderr, PREFIXE + "place non obtenue après %d min" % (ATTENTE_MAX // 60))
            return CODE_PLACE_NON_OBTENUE
        _ecrire(sys.stderr, PREFIXE + "place %d/%d obtenue" % (place.numero, place.total))
        return _lancer(place, commande)
    except KeyboardInterrupt:
        _ecrire(sys.stderr, PREFIXE + "interrompu")
        return CODE_INTERRUPTION


if __name__ == "__main__":
    sys.exit(main())
