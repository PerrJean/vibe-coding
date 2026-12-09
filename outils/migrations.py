"""Actions de migration d'un projet du modèle vibe-coding, lues sur du texte (registre/0052).

Bouchon du rôle tests : les signatures seules, chaque fonction rend une valeur vide.
"""


def version(texte):
    """Tuple d'entiers de « X.Y[.Z] », ou None."""
    return None


def version_modele(changelog):
    """Le premier titre « ## X.Y » du CHANGELOG (« À paraître » sauté), ou None."""
    return None


def version_projet(journal):
    """Le tampon « Modèle vibe-coding X.Y » des cinq premières lignes du journal, ou None."""
    return None


def actions(guide):
    """Les actions du guide de migration : [{"id", "cible", "faire", "mesure"}]."""
    return []


def notees(journal):
    """{identifiant: statut} des actions notées au journal du projet."""
    return {}


def dues(liste, version_projet):
    """Les actions dont la cible est None ou postérieure à la version du projet."""
    return []


def ligne_migration(guide, changelog, journal):
    """La ligne du signal de migration, ou None."""
    return None
