"""Lecture git en lecture seule d'un projet, et ses interdits ; sert à outils/lire_projets.py.

Lecture seule stricte : tout se lit dans les objets git du projet (git show à une révision) ;
aucune commande qui écrit : ni status, ni fetch, ni checkout ; GIT_OPTIONAL_LOCKS=0.

Interdits du projet : CLAUDE.md (racine ou .claude/), les règles .claude/rules/**/*.md et .claude/settings.json, lus à la
révision donnée ; l'un d'eux en lien ou pas en UTF-8 arrête la lecture, comme un settings.json à
la forme inattendue. Refus d'un chemin absolu, d'un « .. », d'un chemin hors du dossier, d'un
chemin qu'une règle « Read(...) » refuse dans .claude/settings.json, d'un chemin cité dans une
phrase d'interdiction du CLAUDE.md ou d'une règle (prudent : refuse plus que nécessaire).

Sources hors de vue (registre/0080), cherchées dans l'arbre git, sans égard à la casse, jamais
ouvertes (d'un lien, la seule cible est lue) :
- AGENTS.md, CLAUDE.md et CLAUDE.local.md de tout dossier, sauf les deux CLAUDE.md lus ;
- settings.local.json de tout .claude/ ; dans le .claude/ d'un sous-dossier, aussi settings.json,
  rules/**/*.md, et .claude ou rules eux-mêmes s'ils sont des liens ;
- un import « @chemin » d'un CLAUDE.md ou d'une règle, vers un fichier ou un lien de l'arbre, à
  travers un lien ou un sous-module, hors du projet, ou finissant par .md.
Une source ou une cible déjà lue ne compte pas. Une source non confirmée arrête la lecture.

Limites : les imports d'une source confirmée ne sont pas suivis ; une cible hors de l'arbre est
confirmée par son seul nom ; d'un lien vers un lien, seule la première cible compte ; les fichiers
absents de git ne se voient pas.
"""
import fnmatch
import hashlib
import itertools
import json
import os
import posixpath
import re
import subprocess
from pathlib import Path

MARQUES = ("jamais", "interdi", "ne lis", "n'ouvre", "ne cherche", "ne liste", "ne pas lire")
SOURCES = ("claude.md", ".claude", ".claude/claude.md", ".claude/settings.json")  # et .claude/rules/
NOMS_HORS_DE_VUE = ("agents.md", "claude.md", "claude.local.md")
# Un « @ » qui ne suit ni lettre, ni chiffre, ni accent grave, puis un chemin, espaces échappés compris.
IMPORT = re.compile(r"(?<![^\W_])(?<!`)@(?=((?:\\ |[^\s`])+))")
PONCTUATION = ".,;:!?)]}>*\"'»…”’_|<-"


class Refus(Exception):
    pass


class Erreur(Exception):
    pass


def git_octets(dossier, *args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")
    cmd = ["git", "-C", str(dossier), "-c", "core.fsmonitor=false", "-c", "core.quotepath=off",
           *args]
    r = subprocess.run(cmd, capture_output=True, env=env)
    if r.returncode != 0:
        raise Erreur(f"git {' '.join(args)} : {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout


def git(dossier, *args):
    return git_octets(dossier, *args).decode("utf-8", "replace").replace("\r\n", "\n")


def montrer(dossier, rev, chemin):
    """Contenu d'un fichier à une révision, ou None s'il n'y existe pas."""
    try:
        return git(dossier, "show", "--no-textconv", f"{rev}:{chemin}")
    except Erreur:
        return None


def texte_strict(dossier, rev, chemin):
    """Contenu d'une source d'interdits, sans BOM ; Erreur s'il n'est pas en UTF-8 (ANSI, UTF-16)."""
    octets = git_octets(dossier, "show", "--no-textconv", f"{rev}:{chemin}")
    try:
        if b"\0" in octets:
            raise ValueError
        return octets.decode("utf-8-sig").replace("\r\n", "\n")
    except ValueError:
        raise Erreur(f"{chemin} : pas en UTF-8 ; interdits du projet inconnus")


def dossier_normalise(projet):
    return normaliser(str(Path(os.path.expanduser(projet["dossier"])).resolve()))


def dossier_du_projet(projet):
    dossier = Path(os.path.expanduser(projet["dossier"])).resolve()
    if not dossier.is_dir():
        raise Erreur("dossier du projet introuvable")
    racine = Path(git(dossier, "rev-parse", "--show-toplevel").strip()).resolve()
    if normaliser(str(racine)) != normaliser(str(dossier)):
        raise Erreur("le dossier doit être la racine du dépôt du projet")
    return dossier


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


def est_ancetre(dossier, rev, de):
    try:
        git(dossier, "merge-base", "--is-ancestor", rev, de)
        return True
    except Erreur:
        return False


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


def releve(dossier, rev):
    """{chemin: (mode, empreinte)} de chaque fichier, lien et sous-module de l'arbre à la révision."""
    arbre = {}
    for entree in git(dossier, "ls-tree", "-r", "-z", rev).split("\0"):
        if entree:
            infos, _, chemin = entree.partition("\t")
            mode, _, empreinte = infos.split()
            arbre[chemin] = (mode, empreinte)
    return arbre


def lu_par_l_outil(chemin):
    bas = chemin.lower()
    if bas == ".claude/settings.json":
        return True
    return bas.endswith(".md") and (bas in SOURCES or bas.startswith(".claude/rules/"))


def lire_sources(dossier, rev, arbre):
    """({chemin: texte} du CLAUDE.md et des règles, settings.json ou None) du relevé. Erreur pour un
    lien, un sous-module ou un texte illisible, plutôt qu'un interdit perdu en silence."""
    textes, settings = {}, None
    for chemin, (mode, _) in arbre.items():
        bas = chemin.lower()  # sous Windows et macOS, « .claude/Rules » est le même dossier
        if not (bas + "/").startswith(".claude/rules/") and bas not in SOURCES:
            continue
        if not mode.startswith("100"):
            raise Erreur(f"{chemin} : lien, pas un fichier ; interdits du projet inconnus")
        if bas.endswith(".md"):
            textes[chemin] = texte_strict(dossier, rev, chemin)
        elif bas == ".claude/settings.json":
            settings = texte_strict(dossier, rev, chemin)
    return textes, settings


def sources_interdits(dossier, rev):
    """(textes du CLAUDE.md et des règles, settings.json ou None) à la révision."""
    textes, settings = lire_sources(dossier, rev, releve(dossier, rev))
    return list(textes.values()), settings


def jetons_interdits(claude_md):
    """Chemins cités dans une section ou une phrase d'interdiction du CLAUDE.md ou d'une règle."""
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


def refus_settings(settings_json):
    """La liste permissions.deny de .claude/settings.json ; Erreur pour une forme inattendue."""
    def inattendu(quoi):
        return Erreur(f".claude/settings.json : {quoi} : refus de lire ce projet")

    try:
        reglages = json.loads(settings_json)
    except ValueError:
        raise inattendu("illisible")
    if not isinstance(reglages, dict):
        raise inattendu("la racine, où se lit `permissions`, n'est pas un objet")
    permissions = reglages.get("permissions", {})
    if not isinstance(permissions, dict):
        raise inattendu("`permissions` n'est pas un objet")
    refus = permissions.get("deny", [])
    if not isinstance(refus, list) or not all(isinstance(r, str) for r in refus):
        raise inattendu("`deny` n'est pas une liste de textes")
    return refus


def variantes(motif):
    """Le motif, chaque « /**/ » pris aussi comme une seule barre, ce que fnmatch ne fait pas."""
    morceaux = re.sub(r"(/\*\*)+/", "/**/", motif).split("/**/")
    for barres in itertools.product(("/**/", "/"), repeat=len(morceaux) - 1):
        yield morceaux[0] + "".join(b + m for b, m in zip(barres, morceaux[1:]))


def motifs_settings(settings_json, dossier):
    """Motifs absolus des règles Read(...) de .claude/settings.json."""
    motifs = []
    for r in refus_settings(settings_json):
        if r.strip() == "Read":
            motifs.append("*")  # « Read » seul refuse tout
            continue
        m = re.fullmatch(r"Read\((.+)\)", r.strip())
        if not m:
            continue
        p = m.group(1).replace("\\", "/")
        if p.startswith("/") and not p.startswith("//"):
            motifs += [absolu("." + p, dossier), absolu("./.claude" + p, dossier)]
        elif p.startswith(("./", "~", "//")) or re.match(r"^[a-zA-Z]:/", p):
            motifs.append(absolu(p, dossier))
        else:
            motifs.append(normaliser(str(dossier)) + "/**/" + normaliser(p).rstrip("/"))
    motifs = [v for m in motifs for v in variantes(m)]
    # Un motif de dossier vaut aussi pour son contenu.
    return motifs + [m + "/*" for m in motifs]


def interdits(dossier, rev):
    textes, settings = sources_interdits(dossier, rev)
    jetons = set().union(*map(jetons_interdits, textes))
    prefixes = [absolu(j, dossier) for j in jetons]
    motifs = motifs_settings(settings, dossier) if settings else []
    return prefixes, motifs


def interdits_ecrits(dossier, rev):
    """Les interdits reconnus à la révision, tels qu'écrits : chemins cités et règles Read."""
    textes, settings = sources_interdits(dossier, rev)
    jetons = set().union(*map(jetons_interdits, textes))
    regles = refus_settings(settings) if settings else []
    return sorted(jetons) + [r for r in regles if r.strip().startswith("Read")]


# --- Sources hors de vue (registre/0080) ----------------------------------------------------


class Arbre:
    """Le relevé d'une révision, où un chemin se retrouve aussi sans égard à la casse."""

    def __init__(self, dossier, rev):
        self.dossier = dossier
        self.entrees = releve(dossier, rev)
        self.sans_casse = {}
        for chemin in self.entrees:
            self.sans_casse.setdefault(chemin.lower(), []).append(chemin)

    def trouver(self, chemin):
        """Les chemins de l'arbre désignés : l'exact, sinon ceux qui n'en diffèrent que par la casse."""
        return [chemin] if chemin in self.entrees else self.sans_casse.get(chemin.lower(), [])

    def empreinte_dossier(self, chemin):
        """Un condensé du contenu d'un dossier de l'arbre, sans égard à la casse ; « - » s'il n'y est pas."""
        debut = chemin.lower() + "/" if chemin else ""
        dedans = [f"{e} {c}" for c, (_, e) in self.entrees.items() if c.lower().startswith(debut)]
        return hashlib.sha1("\n".join(dedans).encode("utf-8")).hexdigest() if dedans else "-"

    def est_lien(self, chemin):
        return self.entrees[chemin][0] == "120000"

    def est_fichier(self, chemin):
        """Faux pour un lien ou un sous-module, qui mènent hors de l'arbre."""
        return self.entrees[chemin][0].startswith("100")


def resoudre(arbre, depart, chemin):
    """(chemin depuis la racine, ou None s'il sort du projet ; premier lien ou sous-module traversé, ou
    None). Celui-ci est rendu avec le reste du chemin après lui."""
    if chemin.startswith(("/", "~")) or re.match(r"^[a-zA-Z]:", chemin):
        return None, None
    parties = chemin.split("/")
    pile = depart.split("/") if depart else []
    lien = None
    for i, partie in enumerate(parties):
        if partie == "..":
            if not pile:
                return None, lien
            pile.pop()
        elif partie not in ("", "."):
            pile.append(partie)
            if lien is None and i < len(parties) - 1:
                liens = [c for c in arbre.trouver("/".join(pile)) if not arbre.est_fichier(c)]
                if liens:
                    lien = (liens[0], "/".join(parties[i + 1:]))
    return "/".join(pile), lien


def entrees_liees(arbre, lien, reste, chemin):
    """Entrées « empreinte+empreinte-de-la-cible chemin » d'un lien, ou « empreinte chemin »
    d'un sous-module, suivi du reste d'un chemin qui le traverse ; « - » pour une cible hors de l'arbre. Rien pour une cible que l'outil lit déjà."""
    empreinte = arbre.entrees[lien][1]
    if not arbre.est_lien(lien):  # un sous-module : son empreinte est son commit
        return [f"{empreinte} {chemin}"]
    texte = git(arbre.dossier, "cat-file", "blob", empreinte).replace("\\", "/")
    if reste:
        texte = texte.rstrip("/") + "/" + reste
    cible, traverse = resoudre(arbre, posixpath.dirname(lien), texte)
    cibles = [] if cible is None or traverse else arbre.trouver(cible)
    if not cibles:
        dossier = "-" if cible is None or traverse else arbre.empreinte_dossier(cible)
        return [f"{empreinte}+{dossier} {chemin}"]
    return [f"{empreinte}+{arbre.entrees[c][1]} {chemin}" for c in cibles if not lu_par_l_outil(c)]


def entrees_de(arbre, chemin):
    """Entrées d'un fichier ou d'un lien de l'arbre ; rien pour ce que l'outil lit déjà."""
    if lu_par_l_outil(chemin):
        return []
    if arbre.est_lien(chemin):
        return entrees_liees(arbre, chemin, "", chemin)
    return [f"{arbre.entrees[chemin][1]} {chemin}"]


def hors_de_vue_par_son_nom(chemin, mode):
    parties = chemin.lower().split("/")
    nom = parties[-1]
    if nom in NOMS_HORS_DE_VUE or parties[-2:] == [".claude", "settings.local.json"]:
        return True
    fichier = mode.startswith("100")
    for i in range(1, len(parties)):  # le .claude/ d'un sous-dossier
        if parties[i] != ".claude":
            continue
        dedans = parties[i + 1:]
        if dedans == ["settings.json"]:
            return True
        if dedans in ([], ["rules"]):
            if not fichier:  # .claude ou rules en lien ou en sous-module
                return True
        elif dedans[0] == "rules" and (nom.endswith(".md") or not fichier):
            return True
    return False


def chemins_importes(texte):
    """Ce qui suit chaque « @ », tel qu'écrit ; « @a,@b » donne aussi le second."""
    return IMPORT.findall(texte)


def en_chemin(ecrit):
    return ecrit.replace("\\ ", " ").replace("\\", "/")


def entrees_de_l_import(arbre, porteur, brut):
    """Entrées d'un import écrit dans `porteur`, résolu depuis son dossier ; [] si ce n'en est pas un."""
    depart = posixpath.dirname(porteur)
    net = re.split(r"[,;|]@", brut)[0].rstrip(PONCTUATION).split("#")[0].rstrip(PONCTUATION)
    entrees = entrees_du_chemin(arbre, depart, en_chemin(net)) if net else []
    # Un nom de fichier peut porter un de ces signes : tout début du texte qui désigne un fichier de
    # l'arbre compte aussi.
    for fin in range(1, len(brut) + 1):
        if fin == len(brut) or brut[fin] in PONCTUATION + "#":
            chemin, lien = resoudre(arbre, depart, en_chemin(brut[:fin]))
            if chemin and not lien:
                entrees += [e for c in arbre.trouver(chemin) for e in entrees_de(arbre, c)]
    return entrees


def entrees_du_chemin(arbre, depart, ecrit):
    chemin, lien = resoudre(arbre, depart, ecrit)
    if chemin is None:
        absolu_ou_personnel = ecrit.startswith(("/", "~")) or re.match(r"^[a-zA-Z]:", ecrit)
        return [f"- {ecrit if absolu_ou_personnel else posixpath.normpath(posixpath.join(depart, ecrit))}"]
    if lien:
        return entrees_liees(arbre, *lien, chemin)
    cibles = arbre.trouver(chemin)
    if cibles:
        return [e for c in cibles for e in entrees_de(arbre, c)]
    return [f"- {chemin}"] if chemin.lower().endswith(".md") else []


def sources_hors_de_vue(dossier, rev):
    """Sources d'interdits que l'outil ne lit pas, à la révision : textes « empreinte chemin », triés."""
    arbre = Arbre(dossier, rev)
    textes, _ = lire_sources(dossier, rev, arbre.entrees)
    trouvees = set()
    for chemin, (mode, _) in arbre.entrees.items():
        if hors_de_vue_par_son_nom(chemin, mode):
            trouvees.update(entrees_de(arbre, chemin))
    for porteur, texte in textes.items():
        for ecrit in chemins_importes(texte):
            trouvees.update(entrees_de_l_import(arbre, porteur, ecrit))
    return sorted(trouvees)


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
            raise Refus("cité dans une interdiction du CLAUDE.md ou des règles (.claude/rules/) du projet")
    for m in motifs:
        if fnmatch.fnmatchcase(cible, m) or fnmatch.fnmatchcase(cible + "/", m):
            raise Refus("refusé par une règle Read(...) de .claude/settings.json")
