#!/usr/bin/env python3
"""Lit, en lecture seule, ce qui a changé dans chaque projet depuis le dernier commit lu.

Liste locale (ignorée par git) : outils/projets-lus.json du dossier principal du dépôt, créée par
outils/inscrire_projet.py ; modèle suivi : outils/projets-lus.exemple.json. Pour chaque projet :
dossier, branche, fichiers lisibles par sorte (journal, registre, passation, idees), dernier commit
lu, et les sources d'interdits hors de vue confirmées (sources_vues).

Lecture seule stricte :
- tout se lit dans les objets git du projet (git log, git diff entre deux commits, git show) ;
  aucune commande qui écrit : ni status, ni fetch, ni checkout ; GIT_OPTIONAL_LOCKS=0 ;
- seuls les fichiers de la liste, plus les sources d'interdits du projet : CLAUDE.md (racine ou .claude/),
  .claude/rules/**/*.md et .claude/settings.json, lus à la même révision ;
- refus d'un chemin absolu, d'un « .. », d'un chemin hors du dossier, d'un chemin qu'une règle
  « Read(...) » refuse dans .claude/settings.json, d'un chemin cité dans une phrase d'interdiction
  du CLAUDE.md ou d'une règle (prudent : refuse plus que nécessaire) ; détail dans outils/lecture_projet.py.
- --marquer et --sources-vues écrivent dans la liste locale, et nulle part ailleurs.

Sources d'interdits hors de vue (registre/0080 ; détail dans outils/lecture_projet.py) : une source
non confirmée, à la tête ou au commit lu, arrête la commande avant toute sortie sur le projet.
--sources-vues COMMIT, avec un seul --projet, confirme celles de ce commit (ancêtre de la branche,
ou sa tête), affiche les interdits reconnus à la tête et ne lit rien d'autre.

--jusqua REV lit jusqu'à ce commit au lieu de la tête de la branche ; REV doit en être un
ancêtre et suivre le commit de départ, un seul --projet est lu, et les interdits de la tête
s'ajoutent à ceux de REV.

Section « Migrations » (avant « Blocs de vague ajoutés ») : actions dues au commit lu, d'après
les seules entrées journal de la liste et le guide et le CHANGELOG du disque de ce dépôt.

Usage : python outils/lire_projets.py [--liste F] [--projet A] [--depuis REV | --depuis-date D]
                                      [--jusqua REV] [--max-lignes N] [--marquer]
        python outils/lire_projets.py [--liste F] --projet A --sources-vues COMMIT
Sortie 0 : lu, ou sources confirmées ; 1 : erreur de liste ou de dépôt, ou source hors de vue ;
2 : au moins un chemin refusé.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

import migrations
from lecture_projet import (Erreur, Refus, controler, dossier_du_projet, dossier_normalise,
                            est_ancetre, git, interdits, interdits_ecrits, lignes_ajoutees, montrer,
                            normaliser, sources_hors_de_vue)

SORTES = ("journal", "registre", "passation", "idees")
TITRE_BLOC = r"^#+\s*bloc de vague"
DEPOT = Path(__file__).resolve().parent.parent


# --- Ce qui a changé ------------------------------------------------------------------------


def avec_titres(contenu, ajouts):
    """Les ajouts, précédés du titre Markdown qui les contient quand il n'est pas ajouté."""
    lignes = contenu.split("\n")
    sortie, dernier = [], None
    for n, texte in ajouts:
        titre = next((i for i in range(n - 1, -1, -1)
                      if i < len(lignes) and lignes[i].startswith("#")), None)
        if titre is not None and titre != dernier and titre + 1 != n:
            sortie.append(f"  (sous « {lignes[titre].strip()} »)")
        if texte.startswith("#"):
            titre = n - 1
        dernier = titre
        sortie.append(texte)
    return sortie


def a_savoir(contenu, ajouts):
    """Les items « À savoir » de la passation qui contiennent au moins une ligne ajoutée."""
    numeros = {n for n, _ in ajouts}
    lignes, items, i = contenu.split("\n"), [], 0
    while i < len(lignes):
        m = re.match(r"^(\s*)- À savoir", lignes[i])
        if not m:
            i += 1
            continue
        retrait, j = len(m.group(1)), i + 1
        while j < len(lignes) and lignes[j].strip() and not lignes[j].startswith("#") \
                and len(lignes[j]) - len(lignes[j].lstrip()) > retrait:
            j += 1
        if numeros & set(range(i + 1, j + 1)):
            items.append("\n".join(lignes[i:j]))
        i = j
    return items


def champs_fiche(contenu):
    """Les champs du tableau d'en-tête d'une fiche, et son titre."""
    if contenu is None:
        return None, ""
    lignes = contenu.split("\n")
    titre = next((l.lstrip("# ").strip() for l in lignes if l.startswith("# ")), "")
    for i, l in enumerate(lignes[:-2]):
        cellules = [c.strip(" `") for c in l.strip().strip("|").split("|")]
        if "statut" in cellules and lignes[i + 1].lstrip().startswith("|-"):
            valeurs = [c.strip(" `") for c in lignes[i + 2].strip().strip("|").split("|")]
            return dict(zip(cellules, valeurs)), titre
    return {}, titre


def ecart(estime, reel):
    try:
        return f" (×{float(reel) / float(estime):.2f})".replace(".", ",")
    except (ValueError, ZeroDivisionError):
        return ""


def fiche_changee(dossier, depuis, jusqu, nom):
    """Une ligne si la fiche est nouvelle, retirée, ou si son statut ou cout_reel a changé."""
    avant, _ = champs_fiche(montrer(dossier, depuis, nom))
    apres, titre = champs_fiche(montrer(dossier, jusqu, nom))
    if apres is None:
        return [f"- {nom} : retirée"]
    est, reel = apres.get("cout_estime", ""), apres.get("cout_reel", "")
    statut = f"`{apres.get('statut', '?')}`"
    if avant is None:
        return [f"- {titre} : nouvelle, statut {statut}, estimé {est or '—'}, "
                f"réel {reel or '—'}{ecart(est, reel)}"]
    if (avant.get("statut"), avant.get("cout_reel")) == (apres.get("statut"), reel):
        return []
    if avant.get("statut") != apres.get("statut"):
        statut = f"`{avant.get('statut', '?')}` → {statut}"
    reel_avant = avant.get("cout_reel", "")
    reel = f"{reel_avant or '—'} → {reel or '—'}" if reel_avant != reel else (reel or "—")
    return [f"- {titre} : statut {statut}, estimé {est or '—'}, "
            f"réel {reel}{ecart(est, apres.get('cout_reel', ''))}"]


def compter_blocs(lignes):
    """Blocs de vague ajoutés, constats par niveau et mesures pour le modèle."""
    blocs, niveaux, mesures, liste = 0, {}, 0, None
    for texte in lignes:
        bas = texte.strip().lower()
        if re.match(TITRE_BLOC, bas):
            blocs += 1
        if re.match(r"^-\s*constats\s*:", bas):
            liste = "constats"
            continue
        if re.match(r"^-\s*mesures pour le mod[eè]le\s*:", bas):
            liste = "mesures"
            continue
        if liste and re.match(r"^(\t| {1,3})-\s", texte):
            if bas.lstrip("- ").strip(" .") in ("aucun", "aucune"):
                continue
            if liste == "mesures":
                mesures += 1
                continue
            niveau = bas.lstrip("- ").split("|")[0].strip() or "?"
            niveaux[niveau] = niveaux.get(niveau, 0) + 1
        elif not texte[:1].isspace():
            liste = None
    return blocs, niveaux, mesures


# --- Rendu d'un projet ----------------------------------------------------------------------


def tronquer(lignes, maximum):
    if len(lignes) <= maximum:
        return lignes
    return lignes[:maximum] + [f"  … {len(lignes) - maximum} lignes de plus (--max-lignes)"]


def rendre_fichier(ctx, sorte, nom):
    d, depuis, jusqu = ctx["dossier"], ctx["depuis"], ctx["jusqu"]
    if sorte == "registre":
        return fiche_changee(d, depuis, jusqu, nom) if nom.endswith(".md") else []
    ajouts = lignes_ajoutees(d, depuis, jusqu, nom)
    contenu = montrer(d, jusqu, nom) or ""
    if sorte == "passation":
        items = a_savoir(contenu, ajouts)
        return [f"{nom} : {len(items)} « À savoir » nouveaux ou modifiés", *items]
    if sorte == "journal":
        blocs, niveaux, mesures = compter_blocs([t for _, t in ajouts])
        ctx["blocs"] += blocs
        ctx["mesures"] += mesures
        for niveau, n in niveaux.items():
            ctx["constats"][niveau] = ctx["constats"].get(niveau, 0) + n
    corps = tronquer(avec_titres(contenu, ajouts), ctx["max"])
    return [f"{nom} : {len(ajouts)} lignes ajoutées", *corps]


def lire_entree(ctx, sorte, entree):
    """Ce qui a changé sous une entrée de la liste, et les chemins refusés."""
    d = ctx["dossier"]
    try:
        controler(d, entree, ctx["regles"])
    except Refus as e:
        return [], [f"{entree} : {e}"]
    noms = git(d, "diff", "--no-ext-diff", "--name-only", ctx["depuis"], ctx["jusqu"],
               "--", entree)
    sortie, refus = [], []
    for nom in sorted(n for n in noms.split("\n") if n):
        try:
            controler(d, nom, ctx["regles"])
        except Refus as e:
            refus.append(f"{nom} : {e}")
            continue
        sortie += rendre_fichier(ctx, sorte, nom)
    return sortie, refus


def journal_au_commit(ctx, entree):
    """(texte, None) d'une entrée journal au commit lu, ou (None, raison) si elle n'est pas lue :
    refusée (le refus est déjà compté par lire_entree), absente ou dossier."""
    d, jusqu = ctx["dossier"], ctx["jusqu"]
    try:
        controler(d, entree, ctx["regles"])
    except Refus:
        return None, "journal refusé"
    try:
        sorte = git(d, "cat-file", "-t", f"{jusqu}:{entree}").strip()
    except Erreur:
        return None, "absente au commit lu"
    if sorte != "blob":
        return None, "dossier, non lu"
    texte = montrer(d, jusqu, entree)
    return (texte, None) if texte is not None else (None, "absente au commit lu")


def section_migrations(ctx, projet):
    """Les lignes de la section « Migrations » (registre/0053)."""
    entrees = projet["fichiers"].get("journal") or []
    if not entrees:
        return ["## Migrations : pas de journal dans la liste"]
    textes = []
    for nom in ("guide/migration.md", "CHANGELOG.md"):
        try:
            textes.append((DEPOT / nom).read_text(encoding="utf-8"))
        except FileNotFoundError:
            return [f"## Migrations : illisibles ({nom} absent)"]
        except (OSError, UnicodeDecodeError) as e:
            return [f"## Migrations : illisibles ({nom} : {type(e).__name__})"]
    journaux, non_lues = [], []
    for entree in entrees:
        texte, raison = journal_au_commit(ctx, entree)
        if raison:
            non_lues.append(f"- `{entree}` : {raison}")
        else:
            journaux.append((entree, texte))
    if not journaux:
        return ["## Migrations : aucun journal lisible au commit lu", *non_lues]
    return [*migrations.lignes_migrations(*textes, journaux), *non_lues]


def resoudre_depuis(dossier, jusqu, tete, projet, args):
    if args.depuis:
        rev = args.depuis
    elif args.depuis_date:
        rev = git(dossier, "rev-list", "-1", f"--before={args.depuis_date}", jusqu).strip()
        if not rev:
            rev = git(dossier, "rev-list", "--first-parent", "--max-parents=0", jusqu).strip()
            print(f"Attention : aucun commit avant le {args.depuis_date} ; lecture depuis le premier "
                  f"commit {rev[:7]}, dont le contenu n'est pas relu")
    elif projet.get("dernier_commit"):
        rev = projet["dernier_commit"]
    else:
        raise Erreur("pas de dernier commit lu : donne --depuis REV ou --depuis-date AAAA-MM-JJ")
    try:
        rev = git(dossier, "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}").strip()
    except Erreur:
        raise Erreur(f"commit de départ introuvable : {rev}")
    if not est_ancetre(dossier, rev, jusqu):
        if args.jusqua and est_ancetre(dossier, rev, tete):
            raise Erreur(f"--jusqua {args.jusqua} ne suit pas le commit de départ {rev[:7]} : "
                         "rien à lire, rien n'est marqué")
        base = git(dossier, "merge-base", rev, jusqu).strip()
        print(f"Attention : {rev[:7]} n'est pas un ancêtre de la branche lue ; "
              f"lecture depuis leur base commune {base[:7]}")
        rev = base
    return rev


def resoudre_jusqua(dossier, branche, jusqua):
    """(tête de la branche, commit lu) : le commit lu est la tête, ou REV s'il en est un
    ancêtre (ou elle-même)."""
    tete = git(dossier, "rev-parse", "--verify", f"{branche}^{{commit}}").strip()
    if not jusqua:
        return tete, tete
    try:
        rev = git(dossier, "rev-parse", "--verify", "--quiet", f"{jusqua}^{{commit}}").strip()
    except Erreur:
        raise Erreur(f"commit d'arrivée introuvable : {jusqua}")
    if not est_ancetre(dossier, rev, tete):
        raise Erreur(f"{jusqua} n'est pas un ancêtre de la branche lue {branche}")
    return tete, rev


def nommer(sources):
    """Une ligne par chemin des entrées « empreinte chemin »."""
    return [f"- {c}" for c in sorted({s.partition(" ")[2] for s in sources})]


def arreter_si_hors_de_vue(lettre, projet, dossier, revs, args):
    """Erreur à la première révision qui porte une source hors de vue non confirmée."""
    vues = set(projet.get("sources_vues", []))
    for rev in revs:
        nouvelles = [s for s in sources_hors_de_vue(dossier, rev) if s not in vues]
        if not nouvelles:
            continue
        liste = f' --liste "{args.liste}"' if args.liste else ""
        raise Erreur("\n".join([
            f"projet {lettre}, commit {rev[:7]} : sources d'interdits hors de vue, non confirmées :",
            *nommer(nouvelles),
            "Regarde-les ; recopie leurs interdits dans le CLAUDE.md du projet, sous la forme "
            "« Ne lis jamais `chemin/depuis/la/racine` », sans joker, un dossier fini par « / » ; puis confirme :",
            f"python outils/lire_projets.py{liste} --projet {lettre} --sources-vues {rev[:12]}"]))


def lire_projet(lettre, projet, args):
    """Rend le texte de ce qui a changé, le commit lu et le nombre de refus."""
    dossier = dossier_du_projet(projet)
    branche = projet.get("branche", "main")
    tete, jusqu = resoudre_jusqua(dossier, branche, args.jusqua)
    revs = [tete] if jusqu == tete else [tete, jusqu]
    prefixes, motifs = [], []
    for rev in revs:
        regles = interdits(dossier, rev)
        prefixes, motifs = prefixes + regles[0], motifs + regles[1]
    arreter_si_hors_de_vue(lettre, projet, dossier, revs, args)
    depuis = resoudre_depuis(dossier, jusqu, tete, projet, args)
    ctx = {"dossier": dossier, "depuis": depuis, "jusqu": jusqu, "max": args.max_lignes,
           "regles": (prefixes, motifs), "blocs": 0, "constats": {}, "mesures": 0}
    log = git(dossier, "log", "--no-decorate", "--no-color", "--format=%h %as %s",
              f"{depuis}..{jusqu}")
    log = [l for l in log.split("\n") if l]
    lignes = [f"# Projet {lettre} : {depuis[:7]}..{jusqu[:7]}, branche {branche}, "
              f"{len(log)} commits", "", "## git log", *tronquer(log, args.max_lignes)]
    refus = []
    for sorte in SORTES:
        for entree in projet["fichiers"].get(sorte, []):
            sortie, r = lire_entree(ctx, sorte, entree)
            refus += r
            if sortie:
                lignes += ["", f"## {sorte}", *sortie]
    constats = ", ".join(f"{k} {v}" for k, v in sorted(ctx["constats"].items())) or "aucun"
    lignes += ["", *section_migrations(ctx, projet)]
    lignes += ["", f"## Blocs de vague ajoutés : {ctx['blocs']} ; constats : {constats} ; "
                   f"mesures pour le modèle : {ctx['mesures']}"]
    if refus:
        lignes += ["", "## Refusés (non lus)", *(f"- {r}" for r in refus)]
    return "\n".join(lignes), jusqu, len(refus)


# --- Liste locale ---------------------------------------------------------------------------


def chemin_liste_defaut():
    ici = Path(__file__).resolve().parent
    commun = git(ici, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
    return Path(commun).parent / "outils" / "projets-lus.json"


def est_liste_de_textes(valeur):
    return isinstance(valeur, list) and all(isinstance(v, str) for v in valeur)


def controler_forme(liste):
    """Erreur pour une liste locale à la forme inattendue."""
    projets = liste.get("projets", {}) if isinstance(liste, dict) else None
    if not isinstance(projets, dict):
        raise Erreur("liste mal formée : il faut un objet, et dedans un objet « projets »")
    for lettre, projet in projets.items():
        if not (isinstance(projet, dict) and isinstance(projet.get("dossier"), str)
                and isinstance(projet.get("fichiers"), dict)):
            raise Erreur(f"projet {lettre} : il faut un objet avec dossier (texte) et fichiers (objet)")
        inconnues = set(projet["fichiers"]) - set(SORTES)
        if inconnues or not all(map(est_liste_de_textes, projet["fichiers"].values())):
            suite = f" (inconnues : {', '.join(sorted(inconnues))})" if inconnues else ""
            raise Erreur(f"projet {lettre} : fichiers donne une liste de chemins par sorte, sortes "
                         f"{', '.join(SORTES)}{suite}")
        if not est_liste_de_textes(projet.get("sources_vues", [])):
            raise Erreur(f"projet {lettre} : sources_vues n'est pas une liste de textes")


def charger_liste(chemin):
    if not chemin.is_file():
        raise Erreur(f"liste absente : {chemin} ; elle se crée en inscrivant un projet : "
                     "python outils/inscrire_projet.py DOSSIER --depuis REV")
    try:
        liste = json.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Erreur(f"liste illisible ({chemin}) : {e}")
    controler_forme(liste)
    return liste


def ecrire_liste(chemin, liste):
    """Seule écriture de la liste locale : jamais dans le dossier d'un projet."""
    for lettre, projet in liste.get("projets", {}).items():
        if normaliser(str(chemin.resolve())).startswith(dossier_normalise(projet) + "/"):
            raise Erreur(f"la liste est dans le dossier du projet {lettre} : rien n'est écrit")
    chemin.write_text(json.dumps(liste, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def marquer(chemin, liste, lus):
    for lettre, commit in lus.items():
        liste["projets"][lettre]["dernier_commit"] = commit
    ecrire_liste(chemin, liste)


def projet_de(liste, lettre):
    if lettre not in liste.get("projets", {}):
        raise Erreur(f"projet {lettre} absent de la liste")
    return liste["projets"][lettre]


def confirmer_sources(chemin, liste, args):
    """--sources-vues : note les sources hors de vue du commit, et montre les interdits reconnus."""
    if len(args.projet or []) != 1:
        raise Erreur("--sources-vues demande un seul --projet")
    if args.marquer or any(v is not None for v in (args.jusqua, args.depuis, args.depuis_date)):
        raise Erreur("--sources-vues ne se combine ni avec --marquer, ni avec --jusqua, --depuis "
                     "ou --depuis-date")
    if not args.sources_vues:
        raise Erreur("--sources-vues demande un commit")
    lettre = args.projet[0]
    projet = projet_de(liste, lettre)
    dossier = dossier_du_projet(projet)
    tete, rev = resoudre_jusqua(dossier, projet.get("branche", "main"), args.sources_vues)
    sources = sources_hors_de_vue(dossier, rev)
    ecrits = interdits_ecrits(dossier, tete)
    projet["sources_vues"] = sorted(set(projet.get("sources_vues", [])) | set(sources))
    ecrire_liste(chemin, liste)
    print("\n".join([f"Projet {lettre}, sources confirmées au commit {rev[:7]} :",
                     *(nommer(sources) or ["- aucune"]),
                     f"Interdits reconnus à la tête {tete[:7]} :",
                     *([f"- {i}" for i in ecrits] or ["- aucun"])]))


def principal(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--liste", type=Path, help="liste locale (défaut : outils/projets-lus.json "
                   "du dossier principal du dépôt)")
    p.add_argument("--projet", action="append", help="lettre du projet (répétable ; défaut : tous)")
    depuis = p.add_mutually_exclusive_group()
    depuis.add_argument("--depuis", help="commit de départ, à la place du dernier commit lu")
    depuis.add_argument("--depuis-date", help="départ : dernier commit avant cette date")
    p.add_argument("--jusqua", help="commit d'arrivée, ancêtre de la branche lue, à la place "
                   "de sa tête (un seul --projet)")
    p.add_argument("--max-lignes", type=int, default=400, help="lignes au plus par fichier")
    p.add_argument("--marquer", action="store_true",
                   help="écrire le commit lu comme dernier commit lu, dans la liste locale")
    p.add_argument("--sources-vues", metavar="COMMIT", help="noter comme vues, dans la liste locale, "
                   "les sources d'interdits hors de vue de ce commit (un seul --projet)")
    args = p.parse_args(argv)
    try:
        chemin = args.liste or chemin_liste_defaut()
        liste = charger_liste(chemin)
        if args.sources_vues is not None:
            confirmer_sources(chemin, liste, args)
            return 0
        lettres = args.projet or sorted(liste.get("projets", {}))
        if args.jusqua and len(args.projet or []) != 1:
            raise Erreur("--jusqua demande un seul --projet")
        lus, refus = {}, 0
        for lettre in lettres:
            texte, lus[lettre], n = lire_projet(lettre, projet_de(liste, lettre), args)
            refus += n
            print(texte + "\n")
        if args.marquer and refus:
            raise Erreur("des chemins sont refusés : rien n'est marqué, corrige la liste")
        if args.marquer:
            marquer(chemin, liste, lus)
            print("Dernier commit lu mis à jour : " +
                  ", ".join(f"{k} {v[:7]}" for k, v in lus.items()))
    except (Erreur, OSError, ValueError, KeyError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return 2 if refus else 0


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):
        flux.reconfigure(encoding="utf-8")
    sys.exit(principal())
