"""Contrôle de masse de la lecture des règles (registre/0083), à graine fixe.

Lancement : python -m unittest outils/test_regles_poste_masse.py. Une lecture naïve, écrite depuis
la spec, est comparée à lire_regles sur des CLAUDE.md tirés au hasard ; puis une règle insérée hors
bloc et hors commentaire doit être lue, et dedans ne pas l'être. Aucun fichier lu ni écrit.
"""
import random
import sys
import unicodedata
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_regles_poste as t  # noqa: E402

GRAINE = 83
CAS = 20000

LIGNES = ("", "", "   ", "\t", "texte libre", "### petit titre", "#collé", "-collé", "prose <!-- fin",
          "# Titre", "## Été à côté", "##  Double", "- alpha", "* bravo été", "+ charlie",
          "-\tdelta", "- ", "-   echo   foxtrot  ", "  suite", "\tencore", "    - sous-puce",
          "  # pas un titre", "```", "```python", "````", "~~~", "~~~~ info", "``` a`b", "``", "  ```",
          "    ~~~", "  ````", "<!--", "<!-- note -->", "<!-- ouvre", "-->", "ferme --> - golf",
          "  <!--", "  <!-- n -->", "\t-->", "- ``` hôtel", "- india <!-- juliette", "  --> kilo")
DEBUTS_SUIVANTS = ("", "- suivante", "* suivante", "# Suite", "## Suite")


def cloture(nue):
    """La marque qui ouvre un bloc de code, ou ""."""
    for signe in "`~":
        longueur = len(nue) - len(nue.lstrip(signe))
        if longueur >= 3 and not (signe == "`" and "`" in nue[longueur:]):
            return signe * longueur
    return ""


def naive(source):
    """[(section, texte)] : d'abord les lignes retirées, puis les règles assemblées."""
    lignes = source.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    regles, section, regle = [], "", None
    bloc, dans_regle, commentaire = "", False, False

    def clore():
        if regle is not None:
            texte = " ".join(unicodedata.normalize("NFC", " ".join(regle)).split())
            if texte:
                regles.append((section, texte))

    for ligne in lignes:
        nue, retrait = ligne.strip(), ligne[:1] in (" ", "\t")
        if commentaire:
            commentaire = "-->" not in ligne
            continue
        if bloc and dans_regle and nue and not retrait:
            bloc = ""  # le bloc finit avec la règle
        if bloc:
            if dans_regle:
                regle.append(ligne)
            if nue and set(nue) == {bloc[0]} and len(nue) >= len(bloc):
                bloc = ""
            continue
        if not nue:
            continue
        if nue.startswith("<!--"):
            commentaire = "-->" not in nue[4:]
            if not retrait:
                clore()
                regle = None
            continue
        bloc = cloture(nue)
        if bloc:
            dans_regle = retrait and regle is not None
        if retrait:
            if regle is not None:
                regle.append(ligne)
            continue
        clore()
        regle = None
        if ligne[0] in "-*+" and ligne[1:2] in (" ", "\t"):
            regle = [ligne[2:]]
        elif ligne.startswith("# ") or ligne.startswith("## "):
            section = ligne.lstrip("#").strip()
    clore()
    return regles


def habiller(hasard, lignes):
    """Les lignes jointes, parfois en CRLF ou CR, avec BOM ou en NFD."""
    texte = hasard.choice(("\n", "\n", "\r\n", "\r")).join(lignes)
    if hasard.random() < 0.2:
        texte = unicodedata.normalize("NFD", texte)
    return ("\ufeff" if hasard.random() < 0.2 else "") + texte


def tirer(hasard, maximum=14):
    return [hasard.choice(LIGNES) for _ in range(hasard.randrange(maximum))]


class Masse(unittest.TestCase):
    def test_lecture_naive_et_lire_regles_d_accord(self):
        hasard = random.Random(GRAINE)
        lues = 0
        for numero in range(CAS):
            source = habiller(hasard, tirer(hasard))
            attendu = naive(source)
            lues += len(attendu)
            self.assertEqual(t.rp.lire_regles(source), attendu, f"cas {numero} : {source!r}")
        self.assertGreater(lues, CAS // 2, "trop peu de règles tirées pour comparer")

    def test_regle_inseree_presente_dehors_absente_dedans(self):
        hasard = random.Random(GRAINE)
        regle = ["- La règle témoin, à retrouver", "  avec sa suite → ici."]
        cherche = "La règle témoin, à retrouver avec sa suite → ici."
        comptes = [0, 0]
        for numero in range(CAS):
            avant = tirer(hasard)
            apres = [hasard.choice(DEBUTS_SUIVANTS)]
            apres = apres + tirer(hasard) if apres[0] else []
            ouverture = hasard.choice(("", "", "```", "~~~~", "<!--"))
            if ouverture:
                fin = "-->" if ouverture == "<!--" else ouverture
                # Une ligne « # hors » ferme la règle ; les fins rendent le terrain libre.
                lignes = avant + ["-->", "````", "~~~~", "-->", "# hors", ouverture] + regle + [fin]
            else:
                lignes = avant + regle + apres
                # « Hors bloc et hors commentaire » : jugé sur ce qui précède la règle.
                sonde = naive("\n".join(avant + ["- sonde"]))
                if not sonde or sonde[-1][1] != "sonde":
                    continue
            if ouverture and not self.libre(avant):
                continue
            comptes[bool(ouverture)] += 1
            source = habiller(hasard, lignes)
            trouvee = cherche in [texte for _, texte in t.rp.lire_regles(source)]
            self.assertEqual(trouvee, not ouverture, f"cas {numero} : {source!r}")
        self.assertGreater(min(comptes), CAS // 10, comptes)

    def libre(self, avant):
        """Après les fins ajoutées, ni bloc ni commentaire ne reste ouvert."""
        sonde = naive("\n".join(avant + ["-->", "````", "~~~~", "-->", "# hors", "- sonde"]))
        return bool(sonde) and sonde[-1] == ("hors", "sonde")


if __name__ == "__main__":
    unittest.main()
