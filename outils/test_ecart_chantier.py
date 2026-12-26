"""Tests de l'écart médian par méthode (registre/0058, critères C1 à C6).

Lancement : python -m unittest outils/test_ecart_chantier.py. Fiches fabriquées dans un dossier
temporaire ; l'outil est lancé en `python -I`, sauf role_de et ROLES, importés.
"""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

OUTIL = Path(__file__).resolve().parent.parent / "modele" / "outils" / "cout_chantier.py"
ENTETE = "chantiers clos retenus (cout_estime, cout_reel, réel sur estimé) :"
TABLEAU = "| nature | etape | statut | cout_estime | cout_reel | modele |\n|---|---|---|---|---|---|\n"
SKILL, TEXTE, SEULE, SANS = "skill complète", "texte seul", "session seule", "non notée"

def methode(valeur):
    return "\nMéthode : %s\n" % valeur

def bloc(**roles):
    """Bloc collé de l'outil ; le nombre exact entre parenthèses diffère des milliers."""
    return "rôles :\n" + "".join("  %s : %d (%d)\n" % (r, n, n * 1000 + 123)
                                 for r, n in roles.items())

class Aide(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.tmp = Path(dossier.name)

    def ecart(self, fiches):
        """fiches : (numéro, jour de clôture, cout_reel pour 100 estimés, suite) ; rend la sortie."""
        registre = Path(tempfile.mkdtemp(dir=str(self.tmp)))
        for numero, jour, reel, suite in fiches:
            rangee = "| `chantier` | m | `clos 2026-01-%02d` | 100 | %s | m |\n" % (jour, reel)
            (registre / ("%s-essai.md" % numero)).write_text(
                "# %s — Essai\n\n%s%s%s" % (numero, TABLEAU, rangee, suite), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(OUTIL), "--ecart", str(registre)],
                           capture_output=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        return r.stdout.decode("utf-8", "replace").replace("\r\n", "\n")

    def groupes(self, sortie):
        """[(méthode, lignes du groupe)], dans l'ordre de la sortie, avant les écartées."""
        rendus = []
        for l in sortie.splitlines():
            if l.startswith("chantiers clos écartés"):
                break
            if l.startswith("méthode ") and l.endswith(" :"):
                rendus.append((l[len("méthode "):-2], []))
            elif rendus:
                rendus[-1][1].append(l)
        return rendus

    def fiches_de(self, lignes):
        return [l.strip()[:4] for l in lignes if ", clos " in l]

    def roles_de_groupe(self, lignes):
        debut = next((i for i, l in enumerate(lignes) if l.startswith("rôles")), len(lignes))
        return lignes[debut:]

class Methodes(Aide):
    def test_c1_un_groupe_et_une_mediane_par_methode_dans_l_ordre(self):
        sortie = self.ecart([("0001", 1, 300, methode(SEULE)), ("0002", 2, 700, ""),
                             ("0003", 3, 200, methode(TEXTE)), ("0004", 4, 120, methode(SKILL))])
        self.assertEqual(sortie.splitlines()[0], ENTETE)
        groupes = self.groupes(sortie)
        self.assertEqual([g for g, _ in groupes], [SKILL, TEXTE, SEULE, SANS], sortie)
        for (nom, lignes), numero, ratio in zip(groupes, ("0004", "0003", "0001", "0002"),
                                                ("×1,20", "×2,00", "×3,00", "×7,00")):
            with self.subTest(groupe=nom):
                self.assertEqual(self.fiches_de(lignes), [numero], sortie)
                self.assertIn("médiane : " + ratio, lignes, sortie)
                self.assertIn("moins de cinq chantiers retenus : 1", lignes, sortie)
        medianes = [l for l in sortie.splitlines() if l.startswith("médiane")]
        self.assertEqual(len(medianes), 4, sortie)
        sortie = self.ecart([("0003", 3, 200, methode(TEXTE))])
        self.assertEqual([g for g, _ in self.groupes(sortie)], [TEXTE], sortie)

    def test_c2_cinq_dernieres_par_methode(self):
        fiches = [(n, jour, reel, methode(SKILL)) for n, jour, reel in
                  (("0101", 7, 100), ("0102", 6, 200), ("0103", 5, 300), ("0104", 2, 1000),
                   ("0105", 2, 400), ("0106", 4, 500))]
        sortie = self.ecart(fiches + [("0090", 1, 900, methode(TEXTE))])
        groupes = dict(self.groupes(sortie))
        self.assertEqual(sorted(groupes), sorted((SKILL, TEXTE)), sortie)
        # date puis numéro : 0104 sort, 0105 (même date) reste.
        self.assertEqual(self.fiches_de(groupes[SKILL]), ["0105", "0106", "0103", "0102", "0101"])
        self.assertIn("médiane : ×3,00", groupes[SKILL], sortie)
        self.assertFalse([l for l in groupes[SKILL] if l.startswith("moins de cinq")], sortie)
        self.assertEqual(self.fiches_de(groupes[TEXTE]), ["0090"], sortie)
        self.assertIn("moins de cinq chantiers retenus : 1", groupes[TEXTE], sortie)

    def verifier_methode(self, cas):
        for nom, suite, attendue in cas:
            with self.subTest(cas=nom):
                sortie = self.ecart([("0001", 1, 200, suite)])
                self.assertEqual([g for g, _ in self.groupes(sortie)], [attendue], sortie)

    def test_c3_ligne_non_lue_groupe_non_notee(self):
        self.verifier_methode((
            ("absente", "", SANS),
            ("valeur inconnue", methode("à deux"), SANS),
            ("au milieu d'une phrase", "\nLa ligne Méthode : texte seul se pose.\n", SANS),
            ("dans un bloc de code", "\n```\nMéthode : texte seul\n```\n", SANS),
        ))

    def test_c3_ligne_lue(self):
        self.verifier_methode((
            ("la dernière de deux", methode(TEXTE) + methode(SEULE), SEULE),
            ("accents graves", methode("`skill complète`"), SKILL),
            ("point final", methode("texte seul."), TEXTE),
            ("parenthèse", methode("session seule (aucun sous-agent)"), SEULE),
            ("majuscules", methode("Skill Complète"), SKILL),
            ("tout à la fois", methode("`Texte Seul` (étape 7)."), TEXTE),
            ("bloc de code après", methode(TEXTE) + "\n```\nMéthode : session seule\n```\n", TEXTE),
            ("phrase après", methode(TEXTE) + "\nVoir Méthode : session seule.\n", TEXTE),
            ("après un bloc de code", "\n```\nx\n```\n" + methode(SEULE), SEULE),
        ))

class Roles(Aide):
    def test_c4_mediane_par_role_des_fiches_affichees(self):
        m = methode(SKILL)
        remplace = bloc(session=9000, spec=9000, code=9000)
        parasites = ("\nrôles par modèle :\n  code : 777 (777000)\n"
                     "\nprix par rôle :\n  tests : 888 (888000)\n")
        fin = "  total : 1 (1)\n  tests : 999 (999000)\n"
        fiches = [
            ("0201", 1, 100, m + bloc(session=5000, corrections=5000)),  # hors des cinq dernières
            ("0202", 2, 100, m + "\n```\n" + bloc(revue=4, session=100) + "```\n"),
            ("0203", 3, 100, m + remplace + "reprise : aucune\n\n" + bloc(session=200, spec=90)
             + parasites + "\nrôles :\n"),
            ("0204", 4, 100, m + "\n```\nrôles :  \n    autre : 3 (3000)\n    essai : 7 (7000)\n"
             "    spec : 10 (10000)\n    session : 500 (500000)\n" + fin + "```\n"),
            ("0205", 5, 100, m + bloc(revue=5, spec=20, session=300)),
            ("0206", 6, 100, m),
        ]
        sortie = self.ecart(fiches + [("0090", 1, 100, methode(TEXTE))])
        groupes = dict(self.groupes(sortie))
        self.assertIn(SKILL, groupes, sortie)
        self.assertEqual(self.roles_de_groupe(groupes[SKILL]), [
            "rôles, médiane des fiches qui le portent :",
            "  session : 250 (4 fiches sur 4)",
            "  spec : 20 (3 fiches sur 4)",
            "  revue : 5 (2 fiches sur 4)",
            "  essai : 7 (1 fiche sur 4)",
            "  autre : 3 (1 fiche sur 4)",
        ], sortie)
        self.assertEqual(self.roles_de_groupe(groupes[TEXTE]), ["rôles : aucun relevé"], sortie)

class Ecartees(Aide):
    def test_c5_ecartees_en_une_seule_liste_a_la_fin(self):
        roles = bloc(session=10)
        ecartees = [("0020", 10, 900, methode(SKILL) + "\nMesure : partielle (x)\n" + roles),
                    ("0021", 11, 200, methode(TEXTE) + "\nMesure : non recomptée (x)\n"),
                    ("0022", 12, "", methode(SEULE))]
        attendu = ["chantiers clos écartés :", "  0020, clos 2026-01-10 : partielle",
                   "  0021, clos 2026-01-11 : non recomptée",
                   "  0022, clos 2026-01-12 : sans cout_reel"]
        sortie = self.ecart(ecartees + [("0001", 1, 200, methode(SKILL)),
                                        ("0002", 2, 300, methode(TEXTE))])
        self.assertEqual(sortie.splitlines()[-4:], attendu, sortie)
        self.assertEqual(sortie.count("chantiers clos écartés"), 1, sortie)
        sortie = self.ecart(ecartees)
        self.assertEqual(sortie.splitlines(),
                         [ENTETE, "  aucune fiche retenue : pas d'écart médian"] + attendu)

class RoleEssai(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("cout_chantier_essai", str(OUTIL))
        cls.outil = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.outil)

    def test_c6_role_essai(self):
        for description, role in (("essai : copie jetable", "essai"),
                                  ("Essais au hasard", "essai"),
                                  ("chantier 12 : essai des tests", "essai"),
                                  ("tests : essai", "tests"),
                                  ("revue de l'essai", "revue")):
            with self.subTest(description=description):
                self.assertEqual(self.outil.role_de(description), role)
        self.assertEqual(self.outil.ROLES, ("session", "spec", "tests", "code", "revue",
                                            "corrections", "essai", "autre"))

if __name__ == "__main__":
    unittest.main()
