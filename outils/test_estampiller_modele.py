"""Tests de outils/estampiller_modele.py et des règles à la demande de modele/ (registre/0073, C3, C4, C8).

    python -m unittest outils/test_estampiller_modele.py
"""
import re
import sys
import unittest
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "outils"))
import estampiller_modele  # noqa: E402

T48, T49 = "Modèle vibe-coding 4.8", "Modèle vibe-coding 4.9"
CORPS = ["paths:", '  - "**/*.py"', "---", "# Code", "", "- Une règle."]


def poser(texte, est_md=True, tampon=T48):
    return "\n".join(estampiller_modele.estampiller(texte.split("\n"), est_md, tampon))


class EnTete(unittest.TestCase):
    """C3 : un .md à en-tête reçoit le tampon en commentaire, à la ligne 2."""

    ATTENDU = "\n".join(["---", f"# {T48}", *CORPS])

    def test_pose(self):
        self.assertEqual(poser("\n".join(["---", *CORPS])), self.ATTENDU)

    def test_relance_sans_changement(self):
        self.assertEqual(poser(self.ATTENDU), self.ATTENDU)

    def test_version_suivante(self):
        self.assertEqual(poser(self.ATTENDU, tampon=T49), self.ATTENDU.replace("4.8", "4.9"))

    def test_tampon_pose_avant_l_en_tete(self):
        self.assertEqual(poser("\n".join([T48, "", "---", *CORPS])), self.ATTENDU)

    def test_tampon_et_deux_lignes_vides_avant_l_en_tete(self):
        self.assertEqual(poser("\n".join([T48, "", "", "---", *CORPS])), self.ATTENDU)

    def test_en_tete_long(self):
        motifs = [f'  - "**/{i}/**"' for i in range(12)]
        self.assertEqual(poser("\n".join(["---", "paths:", *motifs, "---", "# Code"])),
                         "\n".join(["---", f"# {T48}", "paths:", *motifs, "---", "# Code"]))

    def test_tampon_dans_le_corps(self):
        court = ["---", "paths: x", "---", T48, "# Code"]
        self.assertEqual(poser("\n".join(court)), f"---\n# {T48}\npaths: x\n---\n# Code")

    def test_bom(self):
        self.assertEqual(poser("\ufeff" + "\n".join(["---", *CORPS])), self.ATTENDU)

    def test_tampon_a_la_cinquieme_ligne(self):
        court = ["---", "paths: x", "---", "# Code", T48]
        self.assertEqual(poser("\n".join(court)), f"---\n# {T48}\npaths: x\n---\n# Code")

    def test_bom_et_tampon_avant_l_en_tete(self):
        self.assertEqual(poser("\ufeff" + "\n".join([T48, "", "---", *CORPS])), self.ATTENDU)


class Ordinaire(unittest.TestCase):
    """C4 : les autres fichiers, comme avant."""

    def test_md_a_titre(self):
        self.assertEqual(poser("# Titre\n\nTexte."), f"# Titre\n\n{T48}\n\nTexte.")

    def test_md_a_titre_mis_a_jour(self):
        self.assertEqual(poser(f"# Titre\n\n{T48}\n\nTexte.", tampon=T49), f"# Titre\n\n{T49}\n\nTexte.")

    def test_md_sans_titre(self):
        self.assertEqual(poser("Texte."), f"{T48}\n\nTexte.")

    def test_md_en_tete_jamais_ferme(self):
        self.assertEqual(poser("---\nTexte."), f"{T48}\n\n---\nTexte.")

    def test_md_filet_sous_le_titre(self):
        self.assertEqual(poser("# Titre\n\n---\n\nTexte\n\n---"),
                         f"# Titre\n\n{T48}\n\n---\n\nTexte\n\n---")

    def test_script_avec_shebang(self):
        self.assertEqual(poser("#!/bin/sh\nx", est_md=False), f"#!/bin/sh\n# {T48}\nx")

    def test_script_sans_shebang(self):
        self.assertEqual(poser("x", est_md=False), f"# {T48}\nx")

    def test_script_qui_commence_par_des_tirets(self):
        self.assertEqual(poser("---\na: 1\n---", est_md=False), f"# {T48}\n---\na: 1\n---")

    def test_md_ligne_vide_avant_les_tirets(self):
        self.assertEqual(poser("\n---\na: 1\n---"), f"{T48}\n\n\n---\na: 1\n---")

    def test_md_reduit_au_tampon(self):
        self.assertEqual(poser(T48, tampon=T49), T49)

    def test_md_vide(self):
        self.assertEqual(poser(""), f"{T48}\n\n")

    def test_md_commence_par_une_ligne_vide(self):
        self.assertEqual(poser("\nTexte."), f"{T48}\n\n\nTexte.")

    def test_md_tampon_a_la_cinquieme_ligne(self):
        self.assertEqual(poser(f"# Titre\n\na\nb\n{T48}", tampon=T49), f"# Titre\n\na\nb\n{T49}")

    def test_script_mis_a_jour(self):
        self.assertEqual(poser(f"#!/bin/sh\n# {T48}\nx", est_md=False, tampon=T49), f"#!/bin/sh\n# {T49}\nx")


class ReglesDuModele(unittest.TestCase):
    """C8 : les fichiers réels de modele/.claude/rules/."""

    REGLES = RACINE / "modele" / ".claude" / "rules"

    def motif(self, nom):
        texte = (self.REGLES / nom).read_text(encoding="utf-8")
        entete = re.match(r"---\n# Modèle vibe-coding \S+\npaths:\n  - \"([^\"\n]+)\"\n---\n# ", texte)
        self.assertIsNotNone(entete, f"en-tête inattendu : {nom}")
        return entete.group(1)

    def test_code_vise_les_extensions_du_verifieur(self):
        verifier = (RACINE / "modele" / "verifier").read_text(encoding="utf-8")
        attendues = re.search(r"^EXT_CODE='([^']+)'", verifier, re.MULTILINE).group(1).split("|")
        trouve = re.fullmatch(r"\*\*/\*\.\{([^}]+)\}", self.motif("code.md"))
        self.assertEqual(sorted(trouve.group(1).split(",")), sorted(attendues))

    def test_tests_vise_le_dossier_tests(self):
        self.assertEqual(self.motif("tests.md"), "**/tests/**")


if __name__ == "__main__":
    unittest.main()
