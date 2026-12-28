"""Contrôle de masse de registre/0080 : la recherche des imports et les refus « Read(...) ».

Lancement : python -m unittest outils/test_sources_hors_de_vue_masse.py. Graine fixe. Aucun dépôt :
le relevé d'un arbre est faux, et l'attendu vient de ce qui a été mis dans le texte.
"""
import json
import os
import posixpath
import random
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lecture_projet  # noqa: E402

GRAINE = 80
TEXTES = 6000
TIRAGES_READ = 600
ARBRES = 1000

PORTEURS = ("CLAUDE.md", ".claude/CLAUDE.md", ".claude/rules/a.md", ".claude/rules/sous/b.md")
LUS = (*PORTEURS, ".claude/settings.json")
VISIBLES = ("docs/r.txt", "docs/regle.md", "mes notes/r.txt", "docs/mes notes/r.txt", "r.txt",
            ".claude/r.txt", "AGENTS.md", "ailleurs/r.txt", "equipe/membres.txt")
LIENS = {"lie": "ailleurs", "lien.txt": "docs/r.txt", "vers-claude.md": "CLAUDE.md"}
AVANT = ("", "", " ", "\t", "(", "[", "« ", "voir : ", "- ", "**", "_", "> ", "mot:", "|")
APRES = ("", "", ".", ",", ";", ":", "!", "?", ")", "]", "}", ">", "*", "**", '"', "'", "»", "…",
         ").", " suite", "#ancre", "#ancre.", "#a-b)")
INTERDITS_AVANT = ("x", "é", "à", "Z", "7", "`")
LEURRES = ("@equipe", "@types/node", "@anthropic-ai/sdk", "qui" + "@" + "exemple.md", "@ seul",
           "@", "`@docs/r.txt`", "`@absent.md`", "Demande à @equipe.", "version2@docs/regle.md",
           "été@r.txt", "@@")


def h(chemin):
    return "h:" + chemin


class FauxArbre(lecture_projet.Arbre):
    def __init__(self):
        self.dossier = Path(".")
        self.entrees = {c: ("100644", h(c)) for c in (*LUS, *VISIBLES)}
        self.entrees.update({c: ("120000", h(c)) for c in LIENS})
        self.sans_casse = {}
        for chemin in self.entrees:
            self.sans_casse.setdefault(chemin.lower(), []).append(chemin)

    def empreinte_dossier(self, chemin):
        return "-"


def faux_git(dossier, *args):
    assert args[:2] == ("cat-file", "blob"), args
    return LIENS[args[2][2:]]


def casse(tirage, texte):
    if tirage.random() < 0.7:
        return texte
    return "".join(c.upper() if tirage.random() < 0.5 else c for c in texte)


def relatif(tirage, porteur, cible):
    chemin = posixpath.relpath(cible, posixpath.dirname(porteur) or ".")
    if not chemin.startswith("..") and tirage.random() < 0.2:
        chemin = "./" + chemin
    return chemin


def ecriture(tirage, chemin):
    chemin = chemin.replace(" ", "\\ ")
    if tirage.random() < 0.2:
        chemin = chemin.replace("/", "\\")
    return chemin


def resolu(porteur, chemin):
    return posixpath.normpath(posixpath.join(posixpath.dirname(porteur), chemin))


def tirer_cible(tirage, porteur):
    """(chemin écrit avant mise en forme, entrées attendues) d'un import."""
    sorte = tirage.choice(("visible", "visible", "lu", "lien", "traverse", "absent_md", "absent",
                           "hors", "vers_lu", "traverse_absent"))
    if sorte == "visible":
        cible = tirage.choice(VISIBLES)
        return casse(tirage, relatif(tirage, porteur, cible)), {f"{h(cible)} {cible}"}
    if sorte in ("lu", "vers_lu"):
        cible = tirage.choice(LUS) if sorte == "lu" else "vers-claude.md"
        return casse(tirage, relatif(tirage, porteur, cible)), set()
    if sorte == "lien":
        ecrit = casse(tirage, relatif(tirage, porteur, "lien.txt"))
        return ecrit, {f"{h('lien.txt')}+{h('docs/r.txt')} lien.txt"}
    if sorte in ("traverse", "traverse_absent"):
        nom = "r.txt" if sorte == "traverse" else "rien.txt"
        cible = h("ailleurs/r.txt") if sorte == "traverse" else "-"
        ecrit = relatif(tirage, porteur, f"lie/{nom}")
        return ecrit, {f"{h('lie')}+{cible} {resolu(porteur, ecrit)}"}
    if sorte in ("absent_md", "absent"):
        dossier = tirage.choice(("", "docs/", "n/m/"))
        nom = casse(tirage, "neuf.md" if sorte == "absent_md" else "neuf.txt")
        ecrit = relatif(tirage, porteur, dossier + "@@").replace("@@", nom)
        return ecrit, {f"- {resolu(porteur, ecrit)}"} if sorte == "absent_md" else set()
    profondeur = porteur.count("/")
    ecrit = tirage.choice(("~/notes", "~/mes notes/n.md", "/etc/regles", "C:/d/regles.md",
                           "../" * (profondeur + 1) + "voisin.txt",
                           "../" * (profondeur + 2) + "a/b.md"))
    note = resolu(porteur, ecrit) if ecrit.startswith("..") else ecrit
    return ecrit, {f"- {note}"}


def tirer_piece(tirage, porteur):
    alea = tirage.random()
    if alea < 0.2:
        return tirage.choice(LEURRES), set()
    ecrit, attendu = tirer_cible(tirage, porteur)
    forme = "@" + ecriture(tirage, ecrit) + tirage.choice(APRES)
    if alea < 0.3:
        return tirage.choice(INTERDITS_AVANT) + forme, set()
    return tirage.choice(AVANT) + forme, attendu


def tirer_texte(tirage):
    porteur = tirage.choice(PORTEURS)
    pieces = [tirer_piece(tirage, porteur) for _ in range(tirage.randint(1, 4))]
    texte, attendu = "", set()
    for forme, entrees in pieces:
        forme = tirage.choice(("", "Voir ", "- item ")) + forme
        if tirage.random() < 0.15:
            forme = "```\n" + forme + "\n```"
        texte += forme + tirage.choice((" ", "\n", "\n\n", " puis "))
        attendu |= entrees
    return porteur, texte, attendu


class ArbreDeLiens(lecture_projet.Arbre):
    """Un petit arbre tiré au hasard, où des liens mènent à des liens, à des dossiers ou dehors."""

    def __init__(self, tirage):
        self.dossier, self.entrees, self.sans_casse, self.cibles = Path("."), {}, {}, {}
        for nom in "abcd":
            if tirage.random() < 0.5:
                self.cibles[nom] = "/".join(tirage.choice(("a", "b", "c", "d", "f", "..", "."))
                                            for _ in range(tirage.randint(1, 3)))
                self.entrees[nom] = ("120000", h(nom))
            else:
                self.entrees[f"{nom}/f"] = ("100644", h(f"{nom}/f"))
                self.cibles[f"{nom}/e"] = tirage.choice(("f", "../a", "../b/f", "../../x", "e"))
                self.entrees[f"{nom}/e"] = ("120000", h(f"{nom}/e"))
        for chemin in self.entrees:
            self.sans_casse.setdefault(chemin.lower(), []).append(chemin)

    def reel(self, chemin, sauts=0):
        """Version naïve : le chemin réel du parent d'abord, puis le dernier nom ; None dehors."""
        parent, _, nom = chemin.rpartition("/")
        dossier = self.reel(parent, sauts) if parent else ""
        if dossier is None or sauts > 60:
            return None
        if nom in ("", "."):
            return dossier
        if nom == "..":
            return posixpath.dirname(dossier) if dossier else None
        ici = f"{dossier}/{nom}" if dossier else nom
        if ici not in self.cibles:
            return ici
        return self.reel(f"{dossier}/{self.cibles[ici]}" if dossier else self.cibles[ici], sauts + 1)


def trouvees(arbre, porteur, texte):
    return {e for ecrit in lecture_projet.chemins_importes(texte)
            for e in lecture_projet.entrees_de_l_import(arbre, porteur, ecrit)}


class Imports(unittest.TestCase):
    def test_tirage(self):
        tirage, arbre = random.Random(GRAINE), FauxArbre()
        ecarts = []
        with mock.patch.object(lecture_projet, "git", faux_git):
            for _ in range(TEXTES):
                porteur, texte, attendu = tirer_texte(tirage)
                obtenu = trouvees(arbre, porteur, texte)
                if obtenu != attendu:
                    ecarts.append((porteur, texte, sorted(attendu - obtenu),
                                   sorted(obtenu - attendu)))
        ecarts.sort(key=lambda e: len(e[1]))
        self.assertEqual(len(ecarts), 0, f"{len(ecarts)} écarts sur {TEXTES} : {ecarts[:5]}")

    def test_tirage_du_suivi_des_liens(self):
        tirage, ecarts, suivis = random.Random(GRAINE), [], 0
        for _ in range(ARBRES):
            arbre = ArbreDeLiens(tirage)
            with mock.patch.object(lecture_projet, "git", lambda d, *a: arbre.cibles[a[2][2:]]):
                for _ in range(5):
                    chemin = "/".join(tirage.choice("abcdef") for _ in range(tirage.randint(1, 4)))
                    reel, traverses = lecture_projet.suivre(arbre, chemin)
                    if len(traverses) > lecture_projet.LIENS_AU_PLUS:
                        continue  # boucle, ou trop de liens : l'outil la dit hors de l'arbre
                    suivis += bool(traverses)
                    if reel != arbre.reel(chemin):
                        ecarts.append((arbre.cibles, chemin, reel, arbre.reel(chemin)))
        self.assertGreater(suivis, ARBRES)
        self.assertEqual(len(ecarts), 0, f"{len(ecarts)} écarts : {ecarts[:3]}")

    def test_la_casse_exacte_passe_avant(self):
        """Deux fichiers qui ne diffèrent que par la casse : l'import exact n'en désigne qu'un."""
        arbre = FauxArbre()
        arbre.entrees["R.txt"] = ("100644", h("R.txt"))
        arbre.sans_casse["r.txt"].append("R.txt")
        self.assertEqual(trouvees(arbre, "CLAUDE.md", "@r.txt"), {f"{h('r.txt')} r.txt"})
        self.assertEqual(len(trouvees(arbre, "CLAUDE.md", "@r.TXT")), 2)

    def test_ponctuation_typographique_finale(self):
        """« ponctuation finale ôtée » : guillemets courbes, apostrophe typographique, « _ »."""
        arbre = FauxArbre()
        rates = [texte for fin in ("”", "’", "_") for nom in ("docs/r.txt", "docs/absent.md")
                 for texte in [f"Voir @{nom}{fin}"]
                 if not trouvees(arbre, "CLAUDE.md", texte)]
        self.assertEqual(rates, [])


# --- Refus « Read(...) » ---------------------------------------------------------------------

NOMS = ("prive", "secret.md", ".env", "a", "b")


def plier(texte):
    return texte.lower() if os.name == "nt" else texte


def contient(parties, motif, depart_libre):
    """Règle naïve : la suite de segments `motif`, depuis la racine ou n'importe quel segment,
    refuse ce qu'elle désigne et tout son contenu."""
    departs = range(len(parties)) if depart_libre else (0,)
    return any(parties[i:i + len(motif)] == motif for i in departs)


def refus_naif(forme, motif, chemin):
    parties = plier(chemin).split("/")
    motif = plier(motif).split("/") if motif else []
    if forme == "tout":
        return True
    if forme in ("nu", "nu_dossier", "etoiles"):
        return contient(parties, motif, True)
    if forme == "racine_reglages":
        return contient(parties, motif, False) or contient(parties, [".claude", *motif], False)
    return contient(parties, motif, False)


FORMES = {"nu": "Read({})", "nu_dossier": "Read({}/**)", "point": "Read(./{})",
          "point_dossier": "Read(./{}/**)", "racine_reglages": "Read(/{})", "tout": "Read"}


class Reglages(unittest.TestCase):
    def tirer(self, formes):
        tirage = random.Random(GRAINE)
        dossier = Path(tempfile.gettempdir()).resolve() / "masse-0080-absent"
        ecarts, essais = [], 0
        for _ in range(TIRAGES_READ):
            forme = tirage.choice(list(formes))
            motif = "/".join(tirage.choice(NOMS) for _ in range(tirage.choice((1, 1, 2))))
            regle = formes[forme].format(motif)
            reglages = json.dumps({"permissions": {"deny": [regle]}})
            regles = ([], lecture_projet.motifs_settings(reglages, dossier))
            for _ in range(8):
                parties = [tirage.choice((*NOMS, "public", ".claude", "secret.md.txt", "privee"))
                           for _ in range(tirage.randint(1, 4))]
                if tirage.random() < 0.5:
                    i = tirage.randint(0, len(parties))
                    parties[i:i] = motif.split("/")
                chemin = casse(tirage, "/".join(parties))
                essais += 1
                try:
                    lecture_projet.controler(dossier, chemin, regles)
                    refuse = False
                except lecture_projet.Refus:
                    refuse = True
                if refuse != refus_naif(forme, motif, chemin):
                    ecarts.append((regle, chemin, "refusé à tort" if refuse else "lu à tort"))
        ecarts.sort(key=lambda e: len(e[0]) + len(e[1]))
        self.assertEqual(len(ecarts), 0, f"{len(ecarts)} écarts sur {essais} : {ecarts[:5]}")

    def test_tirage(self):
        self.tirer(FORMES)

    def test_etoiles_au_milieu(self):
        """« a/**/b », sans dossier de départ : « a » à la racine, des dossiers entre les deux."""
        dossier = Path(tempfile.gettempdir()).resolve() / "masse-0080-absent"
        reglages = json.dumps({"permissions": {"deny": ["Read(a/**/b)"]}})
        regles = ([], lecture_projet.motifs_settings(reglages, dossier))
        with self.assertRaises(lecture_projet.Refus):
            lecture_projet.controler(dossier, "a/x/b", regles)

    def test_tirage_etoiles_en_tete(self):
        """« **/x » est un motif sans dossier de départ : il vaut aussi à la racine."""
        self.tirer({"etoiles": "Read(**/{})"})


if __name__ == "__main__":
    unittest.main()
