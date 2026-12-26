"""Tests du relevé par modèle et des prix de modele/outils/cout_chantier.py (registre/0062, B-D).

Lancement : python -m unittest outils/test_cout_chantier_prix.py. Transcriptions fabriquées dans un
dossier temporaire ; HOME et USERPROFILE sur un faux dossier : aucun test ne lit ~/.claude. Les .py
de modele/outils/ sont copiés en dossier temporaire, avec la table du test écrite à côté.
O = claude-opus-5-5, S = claude-sonnet-5-5, H = claude-haiku-5-5.
"""
import ast
import itertools
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SOURCES = Path(__file__).resolve().parent.parent / "modele" / "outils"
O, S, H = "claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"
USAGE = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
NUMEROS = itertools.count(1)
MAISON = {}
TABLE = {
    "source": "skill claude-api, tableau Current Models mis en cache le 2026-11-03, et "
              "shared/prompt-caching.md, Economics",
    "releve": "2026-12-11",
    "notes": "lecture de Haiku déduite : 0,1 x entrée",
    "ecriture_cache": {"5m": 1.25, "1h": 2},
    "modeles": {
        O: {"entree": 4, "lecture": 0.20, "sortie": 20},
        S: {"entree": 2, "lecture": 0.10, "sortie": 10},
        H: {"entree": 0.10, "lecture": 0.01, "sortie": 0.50,
            "au_dela": {"prompt_plus_de": 100000, "entree": 0.50, "lecture": 0.05, "sortie": 2.50}},
    },
}

def rep(mid, ts, modele, e=0, cc=0, cl=0, so=0, h1=None, fast=False, texte="Fait."):
    """Ligne assistant d'un modèle (None : sans message.model) ; h1 : création 1 h."""
    usage = dict(zip(USAGE, (e, cc, cl, so)))
    if h1 is not None:
        usage["cache_creation"] = {"ephemeral_1h_input_tokens": h1}
    if fast:
        usage["speed"] = "fast"
    message = {"role": "assistant", "id": mid, "content": [{"type": "text", "text": texte}],
               "usage": usage}
    if modele is not None:
        message["model"] = modele
    return {"type": "assistant", "uuid": "u%d" % next(NUMEROS), "gitBranch": "chantier/0001",
            "timestamp": "2026-03-01T%s:00Z" % ts, "message": message}

def ecrire(chemin, lignes):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(str(chemin), "w", encoding="utf-8", newline="\n") as f:
        for ligne in lignes:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")

def donnees(racine, session, agents=()):
    """Session proj/sess1.jsonl et ses sous-agents (description, lignes) ; renvoie son chemin."""
    chemin = racine / "proj" / "sess1.jsonl"
    ecrire(chemin, session)
    for i, (description, lignes) in enumerate(agents):
        dossier = chemin.with_suffix("") / "subagents"
        ecrire(dossier / ("agent-%d.jsonl" % i), lignes)
        (dossier / ("agent-%d.meta.json" % i)).write_text(
            json.dumps({"agentType": "general-purpose", "description": description}),
            encoding="utf-8")
    return chemin

def base():
    return ([rep("a1", "10:00", O, e=100000, cl=1000000, so=20000)],
            [("Coder selon la spec", [rep("b1", "11:00", S, e=200000, cl=2000000, so=50000)])])

def setUpModule():
    MAISON["tmp"] = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(MAISON["tmp"].cleanup)

def outils(table="valide"):
    """Copie en dossier neuf les .py de modele/outils/ ; table : « valide », None (absente),
    ou le texte du prix_chantier.json à écrire (ou un dict)."""
    dossier = Path(tempfile.mkdtemp(dir=MAISON["tmp"].name))
    for source in SOURCES.glob("*.py"):
        shutil.copy(str(source), str(dossier / source.name))
    if table is not None:
        texte = json.dumps(TABLE) if table == "valide" else (
            table if isinstance(table, str) else json.dumps(table))
        (dossier / "prix_chantier.json").write_text(texte, encoding="utf-8")
    return dossier / "cout_chantier.py"

def lancer(outil, *args):
    env = dict(os.environ, HOME=MAISON["tmp"].name, USERPROFILE=MAISON["tmp"].name)
    r = subprocess.run([sys.executable, "-I", str(outil)] + [str(a) for a in args],
                       capture_output=True, env=env, timeout=30)
    sortie = r.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    return r.returncode, sortie, r.stderr.decode("utf-8", "replace")

def releve(session, agents=(), table="valide", *options):
    dossier = Path(tempfile.mkdtemp(dir=MAISON["tmp"].name))
    chemin = donnees(dossier, session, agents)
    return lancer(outils(table), chemin, *options)

def modifie(chemin, valeur):
    """Copie de TABLE où la valeur à `chemin` (liste de clés) est remplacée ; None la retire."""
    table = json.loads(json.dumps(TABLE))
    cible = table
    for cle in chemin[:-1]:
        cible = cible[cle]
    if valeur is None:
        del cible[chemin[-1]]
    else:
        cible[chemin[-1]] = valeur
    return table

ENTETE = """fichiers lus : 1 session, 1 sous-agent, 0 ligne illisible
période : du 2026-03-01T10:00:00Z au 2026-03-01T11:00:00Z
total : 370 (370000 tokens : entrée, création de cache, sortie)
cache : 3000 (3000000 tokens lus en cache, hors total)
contexte le plus long : 2200 (2200000 tokens), Coder selon la spec
rôles :
  session : 120 (120000)
  code : 250 (250000)
reprise : 0 %, aucune revue NE PASSE PAS
"""
MODELES = """modèles :
  claude-opus-5-5 : 120 (120000), cache 1000 (1000000)
  claude-sonnet-5-5 : 250 (250000), cache 2000 (2000000)
rôles par modèle :
  session, claude-opus-5-5 : 120 (120000)
  code, claude-sonnet-5-5 : 250 (250000)
"""
PRIX = """prix (table du 2026-12-11) :
  claude-opus-5-5 : 1,00 $
  claude-sonnet-5-5 : 1,10 $
  total : 2,10 $
prix par rôle :
  session : 1,00 $
  code : 1,10 $
"""
SANS_PRIX = "prix : table absente ou illisible\n"
BASE = ENTETE + MODELES + PRIX

def entre(sortie, titre):
    """Lignes indentées qui suivent la ligne `titre`, jusqu'à la première non indentée."""
    lignes = sortie.splitlines()
    if titre not in lignes:
        return []
    suite = lignes[lignes.index(titre) + 1:]
    return list(itertools.takewhile(lambda l: l.startswith("  "), suite))

class Base(unittest.TestCase):
    def test_base_sortie_entiere(self):
        code, sortie, erreur = releve(*base())
        self.assertEqual((code, sortie), (0, BASE), erreur)

    def test_lignes_existantes_et_total_inchanges(self):
        sortie = releve(*base())[1]
        self.assertTrue(sortie.startswith(ENTETE), sortie)

    def test_branche_garde_ses_lignes(self):
        racine = Path(tempfile.mkdtemp(dir=MAISON["tmp"].name))
        donnees(racine, *base())
        code, sortie, erreur = lancer(outils(), "--branche", "chantier/0001", "--racine", racine)
        self.assertEqual(code, 0, erreur)
        self.assertIn("sessions de la branche chantier/0001 : 1\n", sortie)
        self.assertIn("coût 370 (370000)\n", sortie)
        self.assertTrue(sortie.endswith(ENTETE + MODELES + PRIX), sortie)

    def test_sommes_egales_au_total(self):
        session = [rep("a1", "10:00", O, e=1000, so=500), rep("a2", "10:10", None, e=300, so=7),
                   rep("a3", "10:20", H, cc=40, so=1, fast=True)]
        agents = [("Coder", [rep("b1", "11:00", S, e=2000, cc=900, h1=100, so=333)]),
                  ("Revue neuve", [rep("b2", "11:30", S, e=11, so=5)])]
        sortie = releve(session, agents)[1]
        total = int(sortie.split("total : ")[1].split("(")[1].split(" ")[0])
        for titre in ("modèles :", "rôles par modèle :"):
            lignes = entre(sortie, titre)
            self.assertTrue(lignes, titre)
            exacts = [int(l.split(" : ", 1)[1].split("(")[1].split(")")[0]) for l in lignes]
            self.assertEqual(sum(exacts), total, titre)

class Modeles(unittest.TestCase):
    def test_modele_de_la_premiere_ligne_qui_le_porte(self):
        session = [rep("a1", "10:00", None, e=100), rep("a1", "10:01", "", e=100),
                   rep("a1", "10:02", S, e=100, so=50), rep("a1", "10:03", O, e=100)]
        lignes = entre(releve(session)[1], "modèles :")
        self.assertEqual(lignes, ["  claude-sonnet-5-5 : 0 (150), cache 0 (0)"])

    def test_sans_modele_inconnu(self):
        lignes = entre(releve([rep("a1", "10:00", None, e=1000, so=1000)])[1], "modèles :")
        self.assertEqual(lignes, ["  inconnu : 2 (2000), cache 0 (0)"])

    def test_dedoublonnage_au_maximum_par_compteur(self):
        session = [rep("a1", "10:00", O, e=1000, so=10), rep("a1", "10:01", O, e=400, so=900)]
        lignes = entre(releve(session)[1], "modèles :")
        self.assertEqual(lignes, ["  claude-opus-5-5 : 2 (1900), cache 0 (0)"])

    def test_fast_compte_a_part(self):
        session = [rep("a1", "10:00", O, e=1000, so=1000, fast=True)]
        sortie = releve(session)[1]
        self.assertEqual(entre(sortie, "modèles :"),
                         ["  claude-opus-5-5 (fast) : 2 (2000), cache 0 (0)"])
        self.assertIn("  sans prix : claude-opus-5-5 (fast) (1 réponse)", sortie)

    def test_fast_sur_une_ligne_de_la_reponse(self):
        session = [rep("a1", "10:00", O, e=1000, so=1000), rep("a1", "10:01", O, e=1000, fast=True)]
        lignes = entre(releve(session)[1], "modèles :")
        self.assertEqual(lignes, ["  claude-opus-5-5 (fast) : 2 (2000), cache 0 (0)"])

    def test_ordre_des_modeles(self):
        session = [rep("a1", "10:00", None, e=1000), rep("a2", "10:01", S, e=1000),
                   rep("a3", "10:02", O, e=1000, fast=True), rep("a4", "10:03", O, e=1000)]
        noms = [l.split(" : ")[0].strip() for l in entre(releve(session)[1], "modèles :")]
        self.assertEqual(noms, [O, O + " (fast)", S, "inconnu"])

    def test_ordre_des_couples(self):
        session = [rep("a1", "10:00", S, e=1000)]
        agents = [("Coder", [rep("b1", "11:00", S, e=1000), rep("b2", "11:01", O, e=1000)]),
                  ("Spec", [rep("b3", "11:30", O, e=1000)])]
        lignes = entre(releve(session, agents)[1], "rôles par modèle :")
        self.assertEqual([l.split(" : ")[0].strip() for l in lignes],
                         ["session, " + S, "spec, " + O, "code, " + O, "code, " + S])

    def test_ligne_a_zero_omise_titres_toujours_ecrits(self):
        session = [rep("a1", "10:00", O, e=1000), rep("a2", "10:01", S, cl=1000)]
        sortie = releve(session)[1]
        self.assertEqual(entre(sortie, "modèles :"),
                         ["  claude-opus-5-5 : 1 (1000), cache 0 (0)",
                          "  claude-sonnet-5-5 : 0 (0), cache 1 (1000)"])
        self.assertEqual(entre(sortie, "rôles par modèle :"), ["  session, claude-opus-5-5 : 1 (1000)"])
        vide = releve([rep("a1", "10:00", "<synthetic>")])[1].splitlines()
        self.assertIn("modèles :", vide)
        self.assertIn("rôles par modèle :", vide)

    def test_roles_par_modele_avec_corrections(self):
        agents = [("Coder", [rep("b1", "10:00", S, e=1000), rep("b2", "12:00", S, e=2000)])]
        sortie = releve([rep("a1", "09:00", O, e=1000)], agents,
                        "valide", "--reprise-depuis", "2026-03-01T11:00:00Z")[1]
        self.assertEqual(entre(sortie, "rôles par modèle :"),
                         ["  session, claude-opus-5-5 : 1 (1000)", "  code, claude-sonnet-5-5 : 1 (1000)",
                          "  corrections, claude-sonnet-5-5 : 2 (2000)"])

    def test_synthetique_n_entre_dans_aucun_bloc(self):
        session, agents = base()
        session.append(rep("a9", "10:30", "<synthetic>"))
        code, sortie, erreur = releve(session, agents)
        self.assertEqual((code, sortie), (0, BASE), erreur)

class Creation(unittest.TestCase):
    def prix_total(self, session, *options):
        sortie = releve(session, (), "valide", *options)[1]
        return next((l for l in sortie.splitlines() if l.startswith("  total : ")), "")

    def test_partage_un_h_et_cinq_minutes(self):
        session = [rep("a1", "10:00", O, cc=300000, h1=200000)]
        self.assertEqual(self.prix_total(session), "  total : 2,10 $")

    def test_partage_maximum_des_lignes(self):
        session = [rep("a1", "10:00", O, cc=300000, h1=100000),
                   rep("a1", "10:01", O, cc=300000, h1=200000)]
        self.assertEqual(self.prix_total(session), "  total : 2,10 $")

    def test_un_h_seul(self):
        self.assertEqual(self.prix_total([rep("a1", "10:00", O, cc=300000, h1=100000)]),
                         "  total : 1,80 $")

    def test_partage_absent_tout_en_cinq_minutes(self):
        self.assertEqual(self.prix_total([rep("a1", "10:00", O, cc=300000)]), "  total : 1,50 $")

    def test_un_h_plafonne_a_la_creation(self):
        self.assertEqual(self.prix_total([rep("a1", "10:00", O, cc=300000, h1=500000)]),
                         "  total : 2,40 $")

class Prix(unittest.TestCase):
    def total(self, session, *options, table="valide"):
        sortie = releve(session, (), table, *options)[1]
        return next((l for l in sortie.splitlines() if l.startswith("  total : ")), "")

    def test_tranche_haute(self):
        self.assertEqual(self.total([rep("a1", "10:00", H, e=60000, cl=40000, so=100000)]),
                         "  total : 0,06 $")
        self.assertEqual(self.total([rep("a1", "10:00", H, e=60000, cl=40001, so=100000)]),
                         "  total : 0,28 $")

    def test_arrondi_une_fois_sur_la_valeur_exacte(self):
        self.assertEqual(self.total([rep("a1", "10:00", O, so=250)]), "  total : 0,01 $")
        session = [rep("a1", "10:00", O, so=245)]
        sortie = releve(session, [("Coder", [rep("b1", "11:00", S, so=490)])])[1]
        self.assertEqual(entre(sortie, "prix (table du 2026-12-11) :"),
                         ["  claude-opus-5-5 : 0,00 $", "  claude-sonnet-5-5 : 0,00 $",
                          "  total : 0,01 $"])
        self.assertEqual(entre(sortie, "prix par rôle :"), ["  session : 0,00 $", "  code : 0,00 $"])

    def test_hors_table(self):
        session, agents = base()
        session.append(rep("c1", "10:30", "claude-autre-1", e=1000, so=1000))
        sortie = releve(session, agents)[1]
        self.assertIn("  claude-autre-1 : 2 (2000), cache 0 (0)", sortie)
        self.assertIn("  total : 2,10 $, hors modèles sans prix\n  sans prix : claude-autre-1 (1 réponse)\n", sortie)
        self.assertIn("  sans prix : claude-autre-1 (1 réponse)", sortie)
        self.assertNotIn("  claude-autre-1 : 0", sortie)

    def test_hors_table_pluriel(self):
        session = [rep("c1", "10:00", "claude-autre-1", e=1), rep("c2", "10:01", "claude-autre-1")]
        session[1]["message"]["usage"]["output_tokens"] = 5
        self.assertIn("  sans prix : claude-autre-1 (2 réponses)", releve(session)[1])

    def test_prix_comme_fast(self):
        session = [rep("a1", "10:00", O, e=1000, so=1000, fast=True)]
        sortie = releve(session, (), "valide", "--prix-comme", O)[1]
        self.assertEqual(entre(sortie, "prix au tarif de %s (table du 2026-12-11) :" % O),
                         ["  claude-opus-5-5 (fast) : 0,02 $", "  total : 0,02 $"])

    def test_prix_comme_sur_la_base(self):
        code, sortie, erreur = releve(*base(), "valide", "--prix-comme", O)
        titre = "prix au tarif de claude-opus-5-5 (table du 2026-12-11) :"
        attendu = BASE.replace("prix (table du 2026-12-11) :", titre).replace(
            "claude-sonnet-5-5 : 1,10 $", "claude-sonnet-5-5 : 2,20 $").replace(
            "total : 2,10 $", "total : 3,20 $").replace("code : 1,10 $", "code : 2,20 $")
        self.assertEqual((code, sortie), (0, attendu), erreur)

    def test_prix_comme_modele_absent_code_2(self):
        code, sortie, erreur = releve(*base(), "valide", "--prix-comme", "claude-absent")
        self.assertEqual(code, 2, sortie)
        self.assertIn("claude-absent", erreur)
        self.assertNotIn("unrecognized", erreur)

    def test_prix_comme_sans_table_code_2(self):
        for table in (None, "{pas du json"):
            code, sortie, erreur = releve(*base(), table, "--prix-comme", O)
            self.assertEqual(code, 2, sortie)
            self.assertNotIn("unrecognized", erreur)

class Gardes(unittest.TestCase):
    MAL_FORMEES = {
        "json invalide": "{pas du json",
        "source absente": modifie(["source"], None),
        "releve absent": modifie(["releve"], None),
        "ecriture_cache absente": modifie(["ecriture_cache"], None),
        "modeles absent": modifie(["modeles"], None),
        "entree absente": modifie(["modeles", O, "entree"], None),
        "sortie chaîne": modifie(["modeles", O, "sortie"], "20"),
        "entree booléen": modifie(["modeles", S, "entree"], True),
        "lecture négative": modifie(["modeles", S, "lecture"], -0.1),
        "écriture 1h négative": modifie(["ecriture_cache", "1h"], -2),
        "écriture 5m chaîne": modifie(["ecriture_cache", "5m"], "1.25"),
        "releve hors format": modifie(["releve"], "11/12/2026"),
        "prompt_plus_de non entier": modifie(["modeles", H, "au_dela", "prompt_plus_de"], 1.5),
        "prompt_plus_de nul": modifie(["modeles", H, "au_dela", "prompt_plus_de"], 0),
        "prompt_plus_de booléen": modifie(["modeles", H, "au_dela", "prompt_plus_de"], True),
        "prompt_plus_de chaîne": modifie(["modeles", H, "au_dela", "prompt_plus_de"], "100000"),
        "NaN": json.dumps(TABLE).replace('"sortie": 20}', '"sortie": NaN}'),
        "Infinity": json.dumps(TABLE).replace('"sortie": 20}', '"sortie": Infinity}'),
    }

    def attendu_sans_prix(self):
        return BASE[:BASE.index("prix (table")] + SANS_PRIX

    def test_table_absente(self):
        code, sortie, erreur = releve(*base(), None)
        self.assertEqual((code, sortie), (0, self.attendu_sans_prix()), erreur)

    def test_table_mal_formee(self):
        for nom, table in self.MAL_FORMEES.items():
            with self.subTest(nom):
                code, sortie, erreur = releve(*base(), table)
                self.assertEqual((code, sortie), (0, self.attendu_sans_prix()), erreur)

    def test_ecart_ne_lit_pas_la_table(self):
        registre = Path(tempfile.mkdtemp(dir=MAISON["tmp"].name))
        sorties = [lancer(outils(t), "--ecart", registre) for t in ("valide", None, "{pas du json")]
        self.assertEqual(sorties[0][0], 0, sorties[0][2])
        self.assertEqual(sorties[1:], [sorties[0]] * 2)
        self.assertNotIn("prix", sorties[0][1])

    def test_ecart_refuse_prix_comme(self):
        registre = Path(tempfile.mkdtemp(dir=MAISON["tmp"].name))
        code, sortie, erreur = lancer(outils(), "--ecart", registre, "--prix-comme", O)
        self.assertEqual(code, 2, sortie)
        self.assertIn("--ecart s'emploie seul", erreur)

    def test_role_a_prix_exact_nul_omis(self):
        table = modifie(["modeles", S], {"entree": 0, "lecture": 0, "sortie": 0})
        sortie = releve(*base(), table)[1]
        self.assertIn("  claude-sonnet-5-5 : 0,00 $", sortie)
        self.assertEqual(entre(sortie, "prix par rôle :"), ["  session : 1,00 $"])

    def test_table_livree(self):
        dossier = Path(tempfile.mkdtemp(dir=MAISON["tmp"].name))
        code, sortie, erreur = lancer(SOURCES / "cout_chantier.py", donnees(dossier, *base()))
        livree = json.loads((SOURCES / "prix_chantier.json").read_text(encoding="utf-8"))
        attendu = BASE.replace("table du 2026-12-11", "table du " + livree["releve"])
        self.assertEqual((code, sortie), (0, attendu), erreur)
        for ancien, neuf in ((O, "claude-opus-5-6"), (S, "claude-sonnet-5-6")):
            self.assertEqual(livree["modeles"][neuf], livree["modeles"][ancien])

class Parse(unittest.TestCase):
    def test_python_3_8(self):
        for nom in ("cout_chantier.py", "ecart_chantier.py", "prix_chantier.py"):
            with self.subTest(nom):
                chemin = SOURCES / nom
                self.assertTrue(chemin.is_file(), "fichier absent : %s" % nom)
                ast.parse(chemin.read_text(encoding="utf-8"), feature_version=(3, 8))

if __name__ == "__main__":
    unittest.main()
