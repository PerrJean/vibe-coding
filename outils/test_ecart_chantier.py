"""Tests de l'écart médian par méthode (registre/0058, critères C1 à C6).

Lancement : python -m unittest outils/test_ecart_chantier.py. Fiches fabriquées dans un dossier
temporaire ; l'outil est lancé en `python -I` ; role_de, ROLES et le contrôle de masse importent.
"""
import fractions
import importlib.util
import random
import statistics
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

    def verifier_methode(self, cas):
        for nom, suite, attendue in cas:
            with self.subTest(cas=nom):
                sortie = self.ecart([("0001", 1, 200, suite)])
                self.assertEqual([g for g, _ in self.groupes(sortie)], [attendue], sortie)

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

    def test_c3_ligne_non_lue_groupe_non_notee(self):
        self.verifier_methode((("absente", "", SANS), ("valeur inconnue", methode("à deux"), SANS),
            ("au milieu d'une phrase", "\nLa ligne Méthode : texte seul se pose.\n", SANS),
            ("dans un bloc de code", "\n```\nMéthode : texte seul\n```\n", SANS), ))

    def test_c3_ligne_lue(self):
        self.verifier_methode((("la dernière de deux", methode(TEXTE) + methode(SEULE), SEULE),
            ("accents graves", methode("`skill complète`"), SKILL),
            ("point final", methode("texte seul."), TEXTE),
            ("point avant la parenthèse", methode("texte seul. (relu)"), TEXTE),
            ("parenthèse", methode("session seule (aucun sous-agent)"), SEULE),
            ("majuscules", methode("Skill Complète"), SKILL),
            ("tout à la fois", methode("`Texte Seul` (étape 7)."), TEXTE),
            ("bloc de code après", methode(TEXTE) + "\n```\nMéthode : session seule\n```\n", TEXTE),
            ("phrase après", methode(TEXTE) + "\nVoir Méthode : session seule.\n", TEXTE),
            ("après un bloc de code", "\n```\nx\n```\n" + methode(SEULE), SEULE), ))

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
            ("0205", 5, 100, m + bloc(revue=5, spec=20, session=300)), ("0206", 6, 100, m), ]
        sortie = self.ecart(fiches + [("0090", 1, 100, methode(TEXTE))])
        groupes = dict(self.groupes(sortie))
        self.assertIn(SKILL, groupes, sortie)
        self.assertEqual(self.roles_de_groupe(groupes[SKILL]), [
            "rôles, médiane des fiches qui le portent :", "  session : 250 (4 fiches sur 4)",
            "  spec : 20 (3 fiches sur 4)", "  revue : 5 (2 fiches sur 4)",
            "  essai : 7 (1 fiche sur 4)", "  autre : 3 (1 fiche sur 4)", ], sortie)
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

def tours(*numeros, entete="Tour | Verdict"):
    """Tableau des tours d'une fiche, une ligne par première cellule donnée."""
    return "\n| %s |\n|---|---|\n" % entete + "".join("| %s | ok |\n" % n for n in numeros)

class RevueParTour(Aide):
    """registre/0079, critères C1 à C3."""

    def lignes(self, *suites):
        fiches = [("%04d" % i, i, 100, s) for i, s in enumerate(suites, 1)]
        return self.ecart(fiches).splitlines()

    def verifier_ligne(self, lignes, attendue):
        self.assertEqual([l for l in lignes if "par tour" in l], ["  revue par tour : " + attendue])

    def test_c1_mediane_de_la_revue_par_tour_et_place_de_la_ligne(self):
        impaire = [bloc(revue=r, essai=1) + tours(*range(1, t + 1))
                   for r, t in ((30, 3), (21, 2), (100, 5))]
        lignes = self.lignes(*impaire, bloc(revue=900), bloc(session=8) + tours(*range(1, 10)))
        attendue = "11, tours : 3 (3 fiches sur 5)"
        self.verifier_ligne(lignes, attendue)
        place = lignes.index("  revue par tour : " + attendue)
        self.assertTrue(lignes[place - 1].startswith("  revue : "), lignes)
        self.assertTrue(lignes[place + 1].startswith("  essai : "), lignes)
        paire = self.lignes(bloc(revue=2) + tours(1), bloc(revue=9) + tours(1, 2, 3))
        self.verifier_ligne(paire, "3, tours : 2 (2 fiches sur 2)")

    def test_c2_nombre_de_tours_median_entier_ou_au_demi(self):
        for nombres, attendu in (((3, 4), "3,5"), ((2, 4), "3"), ((1, 2, 4), "2")):
            with self.subTest(tours=nombres):
                lignes = self.lignes(*[bloc(revue=12 * t) + tours(*range(1, t + 1))
                                       for t in nombres])
                self.verifier_ligne(lignes, "12, tours : %s (%d fiches sur %d)" % (
                    attendu, len(nombres), len(nombres)))

    def test_c2_tableaux_et_lignes_comptes(self):
        deux, cinq = tours(1, 2), (1, 2, 3, 4, 5)
        for nom, suite in (
                ("majuscules, colonne en plus", tours(1, 2, entete="TOUR | verdict | Note")),
                ("colonnes inversées", deux + tours(*cinq, entete="Verdict | Tour")),
                ("autre seconde colonne", deux + tours(*cinq, entete="Tour | Note")),
                ("en-tête plus long", deux + tours(*cinq, entete="Tour | Verdict rendu")),
                ("première colonne", deux + tours(*cinq, entete="Tour de revue | Verdict")),
                ("bloc de code", deux + "\n```" + tours(*cinq) + "```\n"),
                ("lignes sans numéro", tours(1, "total", "", 0, "-1", "1.5", 2)),
                ("le dernier de deux", tours(*cinq) + deux),
                ("dernier sans tour", deux + tours() + tours("total", 0))):
            with self.subTest(cas=nom):
                self.verifier_ligne(self.lignes(bloc(revue=12) + suite),
                                    "6, tours : 2 (1 fiche sur 1)")
        with self.subTest(cas="zéro tour : fiche exclue"):
            lignes = self.lignes(bloc(revue=50) + tours(0), bloc(revue=12) + deux)
            self.verifier_ligne(lignes, "6, tours : 2 (1 fiche sur 2)")

    def test_c3_aucune_fiche_avec_les_deux_sortie_inchangee(self):
        sans_tableau, sans_revue = bloc(revue=12), bloc(session=8)
        self.assertEqual(self.lignes(sans_tableau, sans_revue + tours(1, 2), tours(1)),
                         self.lignes(sans_tableau, sans_revue, ""))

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
        for description in ("essayer les cassures", "essentiel", "un réessai"):
            with self.subTest(description=description):
                self.assertEqual(self.outil.role_de(description), "autre")
        self.assertEqual(self.outil.ROLES, ("session", "spec", "tests", "code", "revue",
                                            "corrections", "essai", "autre"))

class Trous(Aide):
    """Ce que des cassures volontaires montraient non couvert."""

    def test_methode_valeur_bloc_parentheses(self):
        self.verifier_methode((
            ("texte après la valeur", methode("texte seul puis skill complète"), SANS),
            ("clôture indentée", "\n  ```\nMéthode : texte seul\n  ```\n", SANS),
            ("bloc jamais refermé", methode(TEXTE) + "\n```\nMéthode : session seule\n", TEXTE),
            ("deux parenthèses", methode("texte seul (relu) (à l'essai)"), TEXTE),
            ("parenthèses imbriquées", methode("texte seul (voir (a))"), TEXTE),
        ))

    def roles_lus(self, suite):
        lignes = dict(self.groupes(self.ecart([("0001", 1, 100, suite)])))[SANS]
        return [l.strip() for l in self.roles_de_groupe(lignes)[1:]]

    def test_roles_blocs_colles_repetes_annotes_et_zero(self):
        un = " (1 fiche sur 1)"
        for nom, suite, attendu in (
                ("blocs collés", bloc(session=1) + bloc(spec=2), ["spec : 2" + un]),
                ("rôle répété", bloc(spec=1) + "  spec : 9 (9000)\n", ["spec : 9" + un]),
                ("ligne annotée", bloc(spec=2) + "  revue : 5 (5000) dont relecture\n",
                 ["spec : 2" + un]),
                ("moins de mille tokens", "rôles :\n  spec : 0 (400)\n", ["spec : 0" + un])):
            with self.subTest(cas=nom):
                self.assertEqual(self.roles_lus(suite), attendu)

    def test_sorties_de_l_outil_collees_telles_quelles(self):
        releve = ("total : 30 (30000 tokens : entrée, création de cache, sortie)\n"
                  "cache : 1 (1000 tokens lus en cache, hors total)\n"
                  "rôles :\n  session : 20 (20000)\n  code : 10 (10000)\n"
                  "reprise : aucune revue\nmodèles :\n  m : 30 (30000), cache 1 (1000)\n"
                  "rôles par modèle :\n  code, m : 10 (10000)\n"
                  "prix (table du 2026-01-01) :\n  m : 1,00 $\n  total : 1,00 $\n"
                  "prix par rôle :\n  session : 0,70 $\n  code : 0,30 $\n")
        ecart = self.ecart([("0009", 1, 500, methode(SEULE) + bloc(spec=77))])
        suite = methode(TEXTE) + "\n```\n" + releve + "```\n\n```\n" + ecart + "```\n"
        groupes = dict(self.groupes(self.ecart([("0001", 1, 100, suite)])))
        self.assertEqual(list(groupes), [TEXTE])
        self.assertEqual(self.roles_de_groupe(groupes[TEXTE])[1:],
                         ["  session : 20 (1 fiche sur 1)", "  code : 10 (1 fiche sur 1)"])

    def test_ratio_au_demi_centieme_arrondi_au_dessus(self):
        sortie = self.ecart([("0001", 1, 100, ""), ("0002", 2, 101, "")])
        self.assertIn("médiane : ×1,01", sortie)

    def test_en_tete_de_bloc_indente_non_lu(self):
        indente = "  " + bloc(session=900)
        sortie = self.ecart([("0001", 1, 200, bloc(session=10) + "\n" + indente)])
        self.assertIn("  session : 10 (1 fiche sur 1)", sortie.splitlines(), sortie)

    def test_fiche_hors_utf8_lue_sans_arret(self):
        registre = self.tmp / "octets"
        registre.mkdir()
        rangee = "| `chantier` | m | `clos 2026-01-01` | 100 | 200 | m |\n"
        texte = "# 0001\n\n" + TABLEAU + rangee + methode(TEXTE)
        (registre / "0001-essai.md").write_bytes(texte.encode("utf-8") + b"\xe9t\xe9\n")
        r = subprocess.run([sys.executable, "-I", str(OUTIL), "--ecart", str(registre)],
                           capture_output=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        self.assertIn("méthode texte seul :", r.stdout.decode("utf-8", "replace"))

    def test_aucune_ecartee_et_fichiers_hors_fiches(self):
        registre = Path(tempfile.mkdtemp(dir=str(self.tmp)))
        texte = TABLEAU + "| `chantier` | m | `clos 2026-01-01` | 100 | 200 | m |\n"
        for nom in ("0000-convention.md", "copie-0002-essai.md", "0001-essai.md"):
            (registre / nom).write_text(texte, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(OUTIL), "--ecart", str(registre)],
                           capture_output=True, timeout=30)
        lignes = r.stdout.decode("utf-8").splitlines()
        self.assertEqual([l.strip()[:4] for l in lignes if ", clos " in l], ["0001"], lignes)
        self.assertEqual(lignes[-1], "chantiers clos écartés : aucun")

def charger(nom):
    spec = importlib.util.spec_from_file_location(nom + "_masse", str(OUTIL.with_name(nom + ".py")))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

# Version naïve, écrite d'après la « Spec » de registre/0058 (points 4 à 6).
def naive_methode(lignes):
    dedans, lues = False, []
    for l in lignes:
        if l.strip()[:3] == "```":
            dedans = not dedans
        elif not dedans and l[:9] == "Méthode :":
            lues.append(l[9:])
    v = lues[-1].replace("`", "").strip() if lues else ""
    while v.endswith((".", " ")):
        v = v[:-1]
    if v.endswith(")") and "(" in v:
        v = v[:v.index("(")]
        while v.endswith((".", " ")):
            v = v[:-1]
    return v.lower() if v.lower() in (SKILL, TEXTE, SEULE) else SANS

def naive_ligne_role(ligne, roles):
    nom, _, reste = ligne.strip().partition(" : ")
    n, _, exact = reste.partition(" (")
    bonne = ligne[:1].isspace() and nom in roles and n.isdigit() and exact[-1:] == ")"
    return (nom, int(n)) if bonne and exact[:-1].isdigit() else None

def naive_roles(lignes, roles):
    blocs = []
    for i, l in enumerate(lignes):
        if l.rstrip() == "rôles :":
            bloc = {}
            for suivante in lignes[i + 1:]:
                lue = naive_ligne_role(suivante, roles)
                if not lue:
                    break
                bloc[lue[0]] = lue[1]
            blocs += [bloc] if bloc else []
    return ([{}] + blocs)[-1]

def demi_au_dessus(x):
    return int(x * 2 + 1) // 2
def naive_ratio(x):
    return "×%d,%02d" % divmod(demi_au_dessus(x * 100), 100)

def naive_tours(lignes):  # registre/0079, « Spec », point 1
    dedans, tableaux, courant = False, [], None
    for l in lignes:
        cloture, c = l.strip()[:3] == "```", [x.strip(" `") for x in l.strip().strip("|").split("|")]
        dedans ^= cloture
        if dedans or cloture or l.strip()[:1] != "|":
            courant = None
        elif [x.lower() for x in c[:2]] == ["tour", "verdict"]:
            courant = []
            tableaux.append(courant)
        elif courant is not None and c[0].isdigit() and int(c[0]) > 0:
            courant.append(c[0])
    return ([0] + [len(t) for t in tableaux if t])[-1]

def naive_ecart(retenues, ecartees, roles):
    sortie = [ENTETE]
    for m in (SKILL, TEXTE, SEULE, SANS):
        g = sorted((f for f in retenues if f["methode"] == m),
                   key=lambda f: (f["date"], f["numero"]))[-5:]
        if not g:
            continue
        ratios = [fractions.Fraction(f["reel"], f["estime"]) for f in g]
        sortie.append("méthode %s :" % m)
        sortie += ["  %s, clos %s : cout_estime %d, cout_reel %d, %s" % (
            f["numero"], f["date"], f["estime"], f["reel"], naive_ratio(r))
            for f, r in zip(g, ratios)]
        sortie.append("médiane : " + naive_ratio(statistics.median(ratios)))
        if len(g) < 5:
            sortie.append("moins de cinq chantiers retenus : %d" % len(g))
        avec = [f["roles"] for f in g if f["roles"]]
        titre = "rôles, médiane des fiches qui le portent :"
        sortie.append(titre if avec else "rôles : aucun relevé")
        for role in roles:
            v = [fractions.Fraction(b[role]) for b in avec if role in b]
            if v:
                sortie.append("  %s : %d (%d fiche%s sur %d)" % (
                    role, demi_au_dessus(statistics.median(v)), len(v),
                    "s" if len(v) > 1 else "", len(avec)))
            lues = [f for f in g if f["tours"] and role == "revue" and role in f["roles"]]
            if lues:  # point 2
                t = statistics.median(f["tours"] for f in lues)
                sortie.append("  revue par tour : %d, tours : %s (%d fiche%s sur %d)" % (
                    demi_au_dessus(statistics.median(fractions.Fraction(
                        f["roles"][role], f["tours"]) for f in lues)),
                    ("%.1f" % t).replace(".0", "").replace(".", ","), len(lues),
                    "s" if len(lues) > 1 else "", len(avec)))
    if not retenues:
        sortie.append("  aucune fiche retenue : pas d'écart médian")
    sortie.append("chantiers clos écartés :" if ecartees else "chantiers clos écartés : aucun")
    return sortie + ["  %s, clos %s : %s" % (f["numero"], f["date"], f["raison"])
                     for f in ecartees]

def tirer_tableau(h):
    entete = h.choice(["| Tour | Verdict |"] * 6 + [
        "| TOUR | verdict | Note |", "  |tour|Verdict|", "| `Tour` | Verdict |",
        "| Verdict | Tour |", "| Tour | Note |", "| **Tour** | Verdict |", "| Tour |"])
    lignes = [entete, "|---|---|"] + ["| %s | ok |" % h.choice(
        ["1", "2", "3", "`4`", "0", "", "total", "-1", "1.5"]) for _ in range(h.randint(0, 4))]
    lignes += tirer_tableau(h) if h.random() < .2 else []
    return ["```"] + lignes + ["```"] if h.random() < .15 else lignes

def tirer_suite(h, roles):
    """Corps de fiche au hasard : méthodes, code, blocs de rôles, tours, parasites."""
    valeurs = [SKILL, TEXTE, SEULE, "Texte Seul", "à deux", "", "texte seul puis"]
    suffixes = ["", "", ".", " (x)", " (a) (b).", " (voir (a))", " (ouverte", "  "]
    lignes = []
    for _ in range(h.randint(0, 7)):
        sorte = h.randrange(8)
        if sorte == 0:
            v = h.choice(valeurs) + h.choice(suffixes)
            v = "`%s`" % v if h.random() < .2 else v
            lignes.append(h.choice(["Méthode : "] * 4 + ["  Méthode : ", "Voir Méthode : "]) + v)
        elif sorte == 1:
            lignes.append(h.choice(["```", "```text", "  ```", "a ``` b"]))
        elif sorte in (2, 3):
            lignes.append(h.choice(["rôles :", "rôles :  ", "rôles par modèle :",
                                    "prix par rôle :", "rôles : aucun relevé"]))
            for _ in range(h.randint(0, 4)):
                role = h.choice(roles[:5] + ("essai", "autre", "inconnu", "total"))
                lignes.append(h.choice(["  ", "    ", "  ", ""]) + "%s : %d (%d)%s" % (
                    role, h.randint(0, 9), h.randint(0, 999), h.choice(["", "", "", " ", " x"])))
        elif sorte > 5:  # une fois sur deux, un relevé « revue » avant le tableau
            bloc_revue = ["rôles :", "  revue : %d (1)" % h.randint(0, 99)]
            lignes += bloc_revue[:2 * (sorte == 6)] + tirer_tableau(h)
        else:
            lignes.append(h.choice(["", "texte", "reprise : aucune", "  total : 1 (1)"]))
    return lignes

class Masse(Aide):
    """Contrôle de masse à graine fixe contre la version naïve."""

    @classmethod
    def setUpClass(cls):
        cls.ecart_mod = charger("ecart_chantier")
        cls.roles = charger("cout_chantier").ROLES

    def test_lecture_de_la_methode_et_des_blocs(self):
        h = random.Random(58)
        for i in range(5000):
            lignes = (h.choice(["\n", "\r\n"]).join(tirer_suite(h, self.roles))).splitlines()
            self.assertEqual(self.ecart_mod.methode_de(lignes), naive_methode(lignes), (i, lignes))
            self.assertEqual(self.ecart_mod.roles_de(lignes, self.roles),
                             naive_roles(lignes, self.roles), (i, lignes))
            self.assertEqual(self.ecart_mod.tours_de(lignes), naive_tours(lignes), (i, lignes))

    def fiche_tiree(self, h, numero):
        return {"numero": numero, "date": "2026-01-%02d" % h.randint(1, 6),
                "estime": h.choice([1, 8, 100, 200, 1000]), "reel": h.randint(1, 1500),
                "methode": h.choice([SKILL, TEXTE, SEULE, SANS]), "raison": None,
                "tours": h.choice((0, 0, 1, 2, 3, 4, 5)),
                "roles": {r: h.randint(0, 9) for r in h.sample(self.roles, h.randint(0, 4))}}

    def test_medianes_sur_des_registres_en_memoire(self):
        h = random.Random(77)
        for i in range(3000):
            fiches = [self.fiche_tiree(h, "%04d" % n) for n in range(1, h.randint(1, 18))]
            fiches.sort(key=lambda f: (f["date"], f["numero"]))
            self.assertEqual(self.ecart_mod.lignes_ecart(fiches, [], self.roles),
                             naive_ecart(fiches, [], self.roles), (i, fiches))

    def test_registres_sur_disque(self):
        h = random.Random(5877)
        for i in range(120):
            registre = Path(tempfile.mkdtemp(dir=str(self.tmp)))
            retenues, ecartees = [], []
            for n in range(1, h.randint(1, 14)):
                f, suite = self.fiche_tiree(h, "%04d" % n), tirer_suite(h, self.roles)
                mesure = h.choice([None] * 8 + ["partielle", "non recomptée"])
                reel = "" if h.random() < .1 else str(f["reel"])
                if mesure:
                    suite.insert(0, "Mesure : %s (x)" % mesure)
                f.update(methode=naive_methode(suite), roles=naive_roles(suite, self.roles),
                         tours=naive_tours(suite), raison=mesure or (None if reel else "sans cout_reel"))
                (ecartees if f["raison"] else retenues).append(f)
                texte = TABLEAU + "| `chantier` | m | `clos %s` | %d | %s | m |\n" % (
                    f["date"], f["estime"], reel) + "\n".join(suite) + "\n"
                fin = h.choice(["\n", "\r\n"])
                (registre / (f["numero"] + "-essai.md")).write_bytes(
                    texte.replace("\n", fin).encode("utf-8"))
            self.assertEqual(self.ecart_mod.mode_ecart(str(registre), self.roles),
                             naive_ecart(retenues, ecartees, self.roles), i)

if __name__ == "__main__":
    unittest.main()
