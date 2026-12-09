"""Doublons de code : fenêtres de six lignes non vides partagées. Module de carte.py.

    from doublons import fenetres, doublons, garde
    garde(rang, blocs, choisis)    ->  vrai si le fichier entre dans le calcul
    fenetres(texte)                ->  {empreinte: première ligne}
    doublons(empreintes, paires)   ->  [{"a", "b", "fenetres", "ligne_a", "ligne_b"}, ...]

Fenêtre : six lignes non vides consécutives, espaces de tête et de fin retirés, 120 caractères
au moins en tout. Une fenêtre présente dans plus de 10 fichiers gardés est ignorée. Fichiers
gardés : avec --doublons-blocs, ceux des blocs nommés seuls (hors carte écartés) ; sinon tous,
sauf ceux d'un bloc à « "doublons": false ».
"""
FENETRE, FENETRE_CARACTERES, COPIES_MAX = 6, 120, 10


def garde(rang, blocs, choisis):
    """rang : bloc du fichier ou None (hors carte) ; choisis : noms de --doublons-blocs ou None."""
    if choisis is not None:
        return rang is not None and blocs[rang]["nom"] in choisis
    return rang is None or blocs[rang]["doublons"] is not False


def fenetres(texte):
    """Empreinte de chaque fenêtre de six lignes non vides -> numéro de sa première ligne."""
    utiles = [(n, l.strip()) for n, l in enumerate(texte.split("\n"), 1) if l.strip()]
    rendu = {}
    for k in range(len(utiles) - FENETRE + 1):
        morceau = utiles[k:k + FENETRE]
        if sum(len(l) for _, l in morceau) >= FENETRE_CARACTERES:
            rendu.setdefault(hash("\n".join(l for _, l in morceau)), morceau[0][0])
    return rendu


def doublons(empreintes, paires=5):
    """empreintes : chemin -> {empreinte: ligne}. Rend les paires les plus partagées, au plus
    paires ; une empreinte présente dans plus de COPIES_MAX fichiers est ignorée."""
    par_empreinte = {}
    for chemin in sorted(empreintes):
        for h, ligne in empreintes[chemin].items():
            par_empreinte.setdefault(h, []).append((chemin, ligne))
    comptes = {}
    for occurrences in par_empreinte.values():
        if len(occurrences) > COPIES_MAX:
            continue
        for i, (a, la) in enumerate(occurrences):
            for b, lb in occurrences[i + 1:]:
                compte = comptes.setdefault((a, b), [0, la, lb])
                compte[0] += 1
                if la < compte[1]:
                    compte[1:] = [la, lb]
    tri = sorted(comptes.items(), key=lambda e: (-e[1][0], e[0]))[:paires]
    return [{"a": a, "b": b, "fenetres": n, "ligne_a": la, "ligne_b": lb}
            for (a, b), (n, la, lb) in tri]
