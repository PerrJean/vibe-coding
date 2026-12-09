#!/usr/bin/env python3
"""Lit, en lecture seule, ce qui a changé dans chaque projet depuis le dernier commit lu.

Liste locale (ignorée par git) : outils/projets-lus.json du dossier principal du dépôt ;
modèle suivi : outils/projets-lus.exemple.json. Pour chaque projet : dossier, branche, fichiers
lisibles par sorte (journal, registre, passation, idees), dernier commit lu.

Lecture seule stricte :
- tout se lit dans les objets git du projet (git log, git diff entre deux commits, git show) ;
  aucune commande qui écrit : ni status, ni fetch, ni checkout ; GIT_OPTIONAL_LOCKS=0 ;
- seuls les fichiers de la liste, plus les deux sources d'interdits du projet : CLAUDE.md et
  .claude/settings.json, lus à la même révision ;
- refus d'un chemin absolu, d'un « .. », d'un chemin hors du dossier, d'un chemin qu'une règle
  « Read(...) » refuse dans .claude/settings.json, d'un chemin cité dans une phrase d'interdiction
  du CLAUDE.md (prudent : refuse plus que nécessaire).
- --marquer écrit le commit lu dans la liste locale, et nulle part ailleurs.

--jusqua REV lit jusqu'à ce commit au lieu de la tête de la branche ; REV doit en être un
ancêtre et suivre le commit de départ, un seul --projet est lu, et les interdits de la tête
s'ajoutent à ceux de REV.

Usage : python outils/lire_projets.py [--liste F] [--projet A] [--depuis REV | --depuis-date D]
                                      [--jusqua REV] [--max-lignes N] [--marquer]
Sortie 0 : lu ; 1 : erreur de liste ou de dépôt ; 2 : au moins un chemin refusé.
"""
import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SORTES = ("journal", "registre", "passation", "idees")
MARQUES = ("jamais", "interdi", "ne lis", "n'ouvre", "ne cherche", "ne liste", "ne pas lire")
TITRE_BLOC = r"^#+\s*bloc de vague"


class Refus(Exception):
    pass


class Erreur(Exception):
    pass


def git(dossier, *args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")
    cmd = ["git", "-C", str(dossier), "-c", "core.fsmonitor=false", "-c", "core.quotepath=off",
           *args]
    r = subprocess.run(cmd, capture_output=True, env=env)
    if r.returncode != 0:
        raise Erreur(f"git {' '.join(args)} : {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout.decode("utf-8", "replace").replace("\r\n", "\n")


def montrer(dossier, rev, chemin):
    """Contenu d'un fichier à une révision, ou None s'il n'y existe pas."""
    try:
        return git(dossier, "show", "--no-textconv", f"{rev}:{chemin}")
    except Erreur:
        return None


# --- Interdits du projet -------------------------------------------------------------------


def normaliser(p):
    p = p.replace("\\", "/")
    return p.lower() if os.name == "nt" else p


def absolu(jeton, dossier):
    """Jeton de chemin vers un chemin absolu normalisé, ou None s'il n'en est pas un."""
    j = jeton.strip().replace("\\", "/")
    if j.startswith("~"):
        j = str(Path.home()) + j[1:]
    elif re.match(r"^//[a-zA-Z]/", j):
        j = j[2] + ":" + j[3:]
    elif not (re.match(r"^[a-zA-Z]:/", j) or j.startswith("/")):
        j = str(dossier) + "/" + (j[2:] if j.startswith("./") else j)
    return normaliser(j).rstrip("/")


def ressemble_a_un_chemin(jeton, section_interdite):
    if "://" in jeton or jeton.startswith("-") or not jeton.strip():
        return False
    if "/" in jeton or "\\" in jeton or re.search(r"\.[A-Za-z0-9]{1,5}$", jeton):
        return True
    return section_interdite and re.fullmatch(r"[\w.-]+", jeton) is not None


def jetons_interdits(claude_md):
    """Chemins cités dans une section ou une phrase d'interdiction du CLAUDE.md."""
    jetons, interdite = set(), False
    for bloc in re.split(r"\n(?=#)", claude_md):
        lignes = bloc.split("\n")
        if lignes[0].startswith("#"):
            interdite = any(m in lignes[0].lower() for m in MARQUES)
        texte = "\n".join(lignes)
        if interdite:
            jetons |= {j for j in re.findall(r"`([^`\n]+)`", texte)
                       if ressemble_a_un_chemin(j, True)}
            continue
        for phrase in re.split(r"(?<=[.;])\s+|\n\s*\n|\n\s*-\s", texte):
            if any(m in phrase.lower() for m in MARQUES):
                jetons |= {j for j in re.findall(r"`([^`\n]+)`", phrase)
                           if ressemble_a_un_chemin(j, False)}
    return jetons


def motifs_settings(settings_json, dossier):
    """Motifs absolus des règles Read(...) de .claude/settings.json."""
    try:
        refus = json.loads(settings_json).get("permissions", {}).get("deny", [])
    except (ValueError, AttributeError):
        raise Erreur(".claude/settings.json illisible : refus de lire ce projet")
    motifs = []
    for r in refus:
        m = re.fullmatch(r"Read\((.+)\)", str(r).strip())
        if not m:
            continue
        p = m.group(1).replace("\\", "/")
        if p.startswith("/") and not p.startswith("//"):
            motifs += [absolu("." + p, dossier), absolu("./.claude" + p, dossier)]
        elif p.startswith(("./", "~", "//")) or re.match(r"^[a-zA-Z]:/", p):
            motifs.append(absolu(p, dossier))
        else:
            motifs.append(normaliser(str(dossier)) + "/**/" + normaliser(p))
    return motifs


def interdits(dossier, rev):
    jetons = jetons_interdits(montrer(dossier, rev, "CLAUDE.md") or "")
    prefixes = [absolu(j, dossier) for j in jetons]
    settings = montrer(dossier, rev, ".claude/settings.json")
    motifs = motifs_settings(settings, dossier) if settings else []
    return prefixes, motifs


def controler(dossier, chemin, regles):
    """Lève Refus si le chemin relatif ne peut pas être lu."""
    prefixes, motifs = regles
    p = chemin.replace("\\", "/")
    if not p or p.startswith("/") or re.match(r"^[a-zA-Z]:", p) or p.startswith("~"):
        raise Refus("chemin absolu : seuls les chemins relatifs au projet se lisent")
    if ".." in p.split("/"):
        raise Refus("« .. » : sort du dossier du projet")
    racine = normaliser(str(Path(dossier).resolve()))
    cible = normaliser(str((Path(dossier) / p).resolve()))
    if cible != racine and not cible.startswith(racine + "/"):
        raise Refus("hors du dossier du projet")
    cible = normaliser(str(dossier)) + "/" + normaliser(p).rstrip("/")
    for pre in prefixes:
        if cible == pre or cible.startswith(pre + "/"):
            raise Refus("cité dans une interdiction du CLAUDE.md du projet")
    for m in motifs:
        if fnmatch.fnmatchcase(cible, m) or fnmatch.fnmatchcase(cible + "/", m):
            raise Refus("refusé par une règle Read(...) de .claude/settings.json")


# --- Ce qui a changé ------------------------------------------------------------------------


def lignes_ajoutees(dossier, depuis, jusqu, chemin):
    """[(numéro dans la nouvelle version, texte)] des lignes ajoutées."""
    diff = git(dossier, "diff", "--no-ext-diff", "--no-textconv", "--no-color", "-U0",
               depuis, jusqu, "--", chemin)
    ajouts, n = [], 0
    for ligne in diff.split("\n"):
        m = re.match(r"^@@ -\S+ \+(\d+)", ligne)
        if m:
            n = int(m.group(1))
        elif ligne.startswith("+") and not ligne.startswith("+++"):
            ajouts.append((n, ligne[1:]))
            n += 1
    return ajouts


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


def resoudre_depuis(dossier, jusqu, tete, projet, args):
    if args.depuis:
        rev = args.depuis
    elif args.depuis_date:
        rev = git(dossier, "rev-list", "-1", f"--before={args.depuis_date}", jusqu).strip()
        if not rev:
            raise Erreur(f"aucun commit avant le {args.depuis_date}")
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


def est_ancetre(dossier, rev, de):
    try:
        git(dossier, "merge-base", "--is-ancestor", rev, de)
        return True
    except Erreur:
        return False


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


def lire_projet(lettre, projet, args):
    """Rend le texte de ce qui a changé, le commit lu et le nombre de refus."""
    dossier = dossier_du_projet(projet)
    branche = projet.get("branche", "main")
    tete, jusqu = resoudre_jusqua(dossier, branche, args.jusqua)
    depuis = resoudre_depuis(dossier, jusqu, tete, projet, args)
    prefixes, motifs = interdits(dossier, tete)
    if jusqu != tete:
        avant = interdits(dossier, jusqu)
        prefixes, motifs = prefixes + avant[0], motifs + avant[1]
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


def dossier_du_projet(projet):
    dossier = Path(os.path.expanduser(projet["dossier"])).resolve()
    if not dossier.is_dir():
        raise Erreur("dossier du projet introuvable")
    racine = Path(git(dossier, "rev-parse", "--show-toplevel").strip()).resolve()
    if normaliser(str(racine)) != normaliser(str(dossier)):
        raise Erreur("le dossier doit être la racine du dépôt du projet")
    return dossier


def charger_liste(chemin):
    if not chemin.is_file():
        raise Erreur(f"liste absente : copie outils/projets-lus.exemple.json en {chemin}")
    liste = json.loads(chemin.read_text(encoding="utf-8"))
    for lettre, projet in liste.get("projets", {}).items():
        inconnues = set(projet.get("fichiers", {})) - set(SORTES)
        if "dossier" not in projet or "fichiers" not in projet or inconnues:
            raise Erreur(f"projet {lettre} : il faut dossier et fichiers, sortes "
                         f"{', '.join(SORTES)} (inconnues : {', '.join(sorted(inconnues))})")
    return liste


def marquer(chemin, liste, lus):
    for lettre, projet in liste["projets"].items():
        dossier = normaliser(str(Path(os.path.expanduser(projet["dossier"])).resolve()))
        if normaliser(str(chemin.resolve())).startswith(dossier + "/"):
            raise Erreur(f"la liste est dans le dossier du projet {lettre} : rien n'est écrit")
    for lettre, commit in lus.items():
        liste["projets"][lettre]["dernier_commit"] = commit
    chemin.write_text(json.dumps(liste, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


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
    args = p.parse_args(argv)
    try:
        chemin = args.liste or chemin_liste_defaut()
        liste = charger_liste(chemin)
        lettres = args.projet or sorted(liste.get("projets", {}))
        if args.jusqua and len(args.projet or []) != 1:
            raise Erreur("--jusqua demande un seul --projet")
        lus, refus = {}, 0
        for lettre in lettres:
            if lettre not in liste.get("projets", {}):
                raise Erreur(f"projet {lettre} absent de la liste")
            texte, lus[lettre], n = lire_projet(lettre, liste["projets"][lettre], args)
            refus += n
            print(texte + "\n")
        if args.marquer and refus:
            raise Erreur("des chemins sont refusés : rien n'est marqué, corrige la liste")
        if args.marquer:
            marquer(chemin, liste, lus)
            print("Dernier commit lu mis à jour : " +
                  ", ".join(f"{k} {v[:7]}" for k, v in lus.items()))
    except (Erreur, ValueError, KeyError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return 2 if refus else 0


if __name__ == "__main__":
    for flux in (sys.stdout, sys.stderr):
        flux.reconfigure(encoding="utf-8")
    sys.exit(principal())
