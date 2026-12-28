"""Lecture git en lecture seule d'un projet, et ses interdits ; sert à outils/lire_projets.py.

Lecture seule stricte : tout se lit dans les objets git du projet (git show à une révision) ;
aucune commande qui écrit : ni status, ni fetch, ni checkout ; GIT_OPTIONAL_LOCKS=0.

Interdits du projet : CLAUDE.md (racine ou .claude/), les règles .claude/rules/**/*.md et .claude/settings.json, lus à la
révision donnée ; l'un d'eux en lien ou pas en UTF-8 arrête la lecture, comme un settings.json à
la forme inattendue. Refus d'un chemin absolu, d'un « .. », d'un chemin hors du dossier, d'un
chemin qu'une règle « Read(...) » refuse dans .claude/settings.json, d'un chemin cité dans une
phrase d'interdiction du CLAUDE.md ou d'une règle (prudent : refuse plus que nécessaire).

Sources hors de vue (registre/0080), cherchées dans l'arbre git, sans égard à la casse, jamais
ouvertes (d'un lien, seul le chemin de sa cible est lu) :
- AGENTS.md, CLAUDE.md et CLAUDE.local.md de tout dossier, sauf les deux CLAUDE.md lus ;
- settings.local.json de tout .claude/ ; dans le .claude/ d'un sous-dossier, aussi settings.json,
  rules/**/*.md, et .claude ou rules eux-mêmes s'ils sont des liens ;
- un import « @chemin » d'un CLAUDE.md ou d'une règle, vers un fichier ou un lien de l'arbre, à
  travers un lien ou un sous-module, hors du projet, ou finissant par .md.
Une source ou une cible déjà lue ne compte pas. Une source non confirmée arrête la lecture.

Limites : les imports d'une source confirmée ne sont pas suivis ; une cible hors de l'arbre est
confirmée par son seul nom ; dans un dossier lié confirmé, ce que visent les liens qu'il contient peut
changer sans nouvel arrêt ; les fichiers absents de git ne se voient pas.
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
IMPORT = re.compile(r"(?<![^\W_])(?<!`)@(?=((?:\\ |[^\s`]){1,4096}))")  # borné : la longueur d'un chemin
PONCTUATION = ".,;:!?)]}>*\"'»…”’_|<-"

ABSOLU = re.compile(r"[/~]|[a-zA-Z]:")  # chemin absolu ou du dossier personnel
LIENS_AU_PLUS = 40  # au-delà, le système abandonne aussi : liens en boucle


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


def suivre(arbre, chemin):
    """(chemin réel depuis la racine, ou None s'il sort de l'arbre ; empreintes des liens et du
    sous-module traversés), comme le système suit un chemin, liens vers des liens compris."""
    reste, pile, traverses = chemin.split("/"), [], []
    while reste:
        partie = reste.pop(0)
        if partie == ".." and not pile:
            return None, traverses
        if partie == "..":
            pile.pop()
        elif partie not in ("", "."):
            pile.append(partie)
            speciaux = [c for c in arbre.trouver("/".join(pile)) if not arbre.est_fichier(c)]
            if speciaux:
                traverses.append(arbre.entrees[speciaux[0]][1])
                if not arbre.est_lien(speciaux[0]) or len(traverses) > LIENS_AU_PLUS:
                    return None, traverses
                cible = git(arbre.dossier, "cat-file", "blob", traverses[-1]).replace("\\", "/")
                if ABSOLU.match(cible):
                    return None, traverses
                pile, reste = speciaux[0].split("/")[:-1], cible.split("/") + reste
    return "/".join(pile), traverses


def entrees_vers(arbre, chemin):
    """(vrai si le chemin mène à un fichier de l'arbre, liens suivis ; ses entrées). Empreintes jointes
    par « + » : liens traversés, puis fichier, dossier, ou « - » hors de l'arbre. Aucune entrée pour ce
    que l'outil lit déjà, ni pour un chemin sans lien qui ne mène à aucun fichier."""
    reel, traverses = suivre(arbre, chemin)
    fichiers = arbre.trouver(reel) if reel else []
    chemin = next(iter(arbre.trouver(chemin)), chemin)  # un lien est noté sous son nom de l'arbre
    if fichiers:
        return True, ["+".join([*traverses, arbre.entrees[c][1]]) + " " + (chemin if traverses else c)
                      for c in fichiers if not lu_par_l_outil(c)]
    if not traverses:
        return False, []
    dossier = "-" if reel is None else arbre.empreinte_dossier(reel)
    return False, ["+".join([*traverses, dossier]) + " " + chemin]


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


def ecritures_possibles(brut):
    """Le texte d'un import, entier puis coupé à chaque signe qui peut le finir, du plus long au plus
    court : un nom de fichier peut porter un de ces signes. « . », « - » et « _ » ne coupent que suivis
    de ponctuation seule."""
    fin_nue = len(brut.rstrip(PONCTUATION))
    coupes = [i for i in range(1, len(brut))
              if i >= fin_nue or brut[i] == "#" or brut[i] in PONCTUATION and brut[i] not in ".-_"]
    return [brut, *(brut[:i] for i in reversed(coupes))]


def entrees_de_l_import(arbre, porteur, brut):
    """Entrées d'un import écrit dans `porteur`, résolu depuis son dossier ; [] si ce n'en est pas un."""
    net = re.split(r"[,;|]@", brut)[0].rstrip(PONCTUATION).split("#")[0].rstrip(PONCTUATION)
    trouvees, a_travers, un_existe = [], [], False
    for ecrit in map(en_chemin, ecritures_possibles(brut)):
        chemin = posixpath.normpath(posixpath.join(posixpath.dirname(porteur), ecrit))
        if ABSOLU.match(ecrit) or chemin.split("/")[0] == "..":
            continue
        existe, entrees = entrees_vers(arbre, chemin)
        un_existe = un_existe or existe
        if existe:
            trouvees += entrees
        else:
            a_travers = a_travers or entrees
    if trouvees or not net:
        return trouvees
    entrees = entrees_sans_fichier(arbre, posixpath.dirname(porteur), en_chemin(net))
    return entrees or ([] if un_existe else a_travers)


def entrees_sans_fichier(arbre, depart, ecrit):
    """Entrées d'un import dont la cible n'est pas un fichier de l'arbre."""
    if ABSOLU.match(ecrit):
        return [f"- {ecrit}"]
    chemin = posixpath.normpath(posixpath.join(depart, ecrit))
    if chemin.split("/")[0] == "..":
        return [f"- {chemin}"]
    existe, entrees = entrees_vers(arbre, chemin)
    if existe or entrees:
        return entrees
    return [f"- {chemin}"] if chemin.lower().endswith(".md") else []


def sources_hors_de_vue(dossier, rev):
    """Sources d'interdits que l'outil ne lit pas, à la révision : textes « empreinte chemin », triés."""
    arbre = Arbre(dossier, rev)
    textes, _ = lire_sources(dossier, rev, arbre.entrees)
    trouvees = set()
    for chemin, (mode, _) in arbre.entrees.items():
        if hors_de_vue_par_son_nom(chemin, mode):
            trouvees.update(entrees_vers(arbre, chemin)[1])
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
