"""Tests de modele/.githooks/lancer_tests.py (registre/0033, points 2 et 3, critères V6 à V9 ;
arrêt du lanceur sous POSIX : SIGTERM et SIGHUP tuent l'arbre du test, un test orphelin tient
la place du verrou).

Délais, rejeu, budgets : horloge et exécuteur injectés, sauf les tests marqués « réel », qui
lancent de fausses étapes de quelques dixièmes de seconde. Une étape arrêtée par son délai attend
un fichier « fin » qui ne vient qu'au nettoyage : le test attend des conditions, jamais une durée.
Lancement : python -m unittest outils/test_lancer_tests.py -v
"""
import contextlib
import datetime
import io
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_verrou_poste as commun  # noqa: E402

# LANCER_TESTS_SCRIPT désigne une autre copie du script, pour vérifier qu'un test rougit.
SCRIPT = os.path.abspath(os.environ.get("LANCER_TESTS_SCRIPT") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), os.pardir, "modele", ".githooks", "lancer_tests.py"))
sys.path.insert(0, os.path.dirname(SCRIPT))
import lancer_tests  # noqa: E402

verrou_poste = commun.verrou_poste
GITHOOKS = os.path.dirname(commun.SCRIPT)
LENTS = "tests/lents.txt"
DATE = datetime.datetime(2026, 12, 8, 10, 0, 0)

# Fausse étape : argv[1] dossier des signaux, argv[2] fichier de test. « echec* » : code 1 ;
# « lent-une-fois* » : au premier passage, crée le drapeau deja-<nom> en entrant et attend « fin »
# (arrêtée par son délai) ; au second, le drapeau existe : code 0 tout de suite.
# « lent-toujours* » : attend « fin » à chaque passage.
ETAPE = '''import os, sys, time
signaux, nom = sys.argv[1], os.path.basename(sys.argv[2])
if nom.startswith("echec"):
    sys.exit(1)
if nom.startswith("lent"):
    marque = os.path.join(signaux, "deja-" + nom)
    if nom.startswith("lent-toujours") or not os.path.exists(marque):
        open(marque, "w").close()
        limite = time.monotonic() + 60
        while not os.path.exists(os.path.join(signaux, "fin")) and time.monotonic() < limite:
            time.sleep(0.02)
sys.exit(0)
'''
# Étape qui lance un petit-enfant, puis attend « fin ». argv : githooks, places, signaux, fichier.
ENFANT = '''import os, subprocess, sys, time
githooks, places, signaux = sys.argv[1:4]
subprocess.Popen([sys.executable, os.path.join(signaux, "petit.py"), githooks, places, signaux])
limite = time.monotonic() + 60
while not os.path.exists(os.path.join(signaux, "fin")) and time.monotonic() < limite:
    time.sleep(0.02)
'''
# Petit-enfant : tient la place du verrou (relâchée à sa mort), crée pret-petit, attend « fin ».
PETIT = '''import os, sys, time
githooks, places, signaux = sys.argv[1:4]
sys.path.insert(0, githooks)
import verrou_poste
place = verrou_poste.prendre_place(places, "petit", "essai", attente_max=5, sortie=sys.stderr)
open(os.path.join(signaux, "pret-petit"), "w").close()
limite = time.monotonic() + 60
while not os.path.exists(os.path.join(signaux, "fin")) and time.monotonic() < limite:
    time.sleep(0.02)
'''
# Étape lancée par le lanceur (stdout hérité, donc le tube du test). argv : signaux, nom, « petit »
# ou « - », fichier. Avec « petit », lance d'abord un petit-enfant (même groupe, stdout hérité)
# qui crée pret-petit-<nom> ; crée pret-<nom> ; tous deux attendent fin-<nom>.
ETAPE_TUBE = '''import os, subprocess, sys, time
ATTENDRE = """import os, sys, time
signaux, nom, quoi = sys.argv[1:4]
open(os.path.join(signaux, quoi + nom), "w").close()
limite = time.monotonic() + 60
while not os.path.exists(os.path.join(signaux, "fin-" + nom)) and time.monotonic() < limite:
    time.sleep(0.02)
"""
signaux, nom, petit = sys.argv[1:4]
if petit == "petit":
    subprocess.Popen([sys.executable, "-c", ATTENDRE, signaux, nom, "pret-petit-"])
subprocess.run([sys.executable, "-c", ATTENDRE, signaux, nom, "pret-"])
'''


class Horloge:
    """Horloge factice que l'exécuteur factice avance."""

    def __init__(self):
        self.instant = 1000.0

    def __call__(self):
        return self.instant


class Executeur:
    """Exécuteur factice : issues[fichier] = [(code, en_delai, duree), ...], une par appel."""

    def __init__(self, horloge, issues):
        self.horloge = horloge
        self.issues = {fichier: list(suite) for fichier, suite in issues.items()}
        self.appels = []

    def __call__(self, commande, fichier, delai):
        self.appels.append((fichier, delai))
        if not self.issues.get(fichier):
            raise AssertionError("appel de trop pour %s" % fichier)
        code, en_delai, duree = self.issues[fichier].pop(0)
        self.horloge.instant += duree
        return code, en_delai


class Base(unittest.TestCase):

    def setUp(self):
        self.signaux = tempfile.mkdtemp(prefix="signaux-")
        self.addCleanup(commun.supprimer, self.signaux)
        # « fin » libère toute étape encore vivante (orphelin d'un arbre mal tué).
        self.addCleanup(lambda: open(os.path.join(self.signaux, "fin"), "w").close())

    def ecrire(self, nom, contenu):
        chemin = os.path.join(self.signaux, nom)
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(contenu)
        return chemin

    def lancer_factice(self, fichiers, issues, **options):
        horloge = Horloge()
        executeur = Executeur(horloge, issues)
        sortie = io.StringIO()
        options.setdefault("budget_fichier", 10)
        options.setdefault("facteur", 5)
        resultat = lancer_tests.lancer_fichiers(fichiers, ["faux"], horloge=horloge,
                                                executer=executeur, sortie=sortie, **options)
        return resultat, executeur, sortie.getvalue()

    def par_chemin(self, resultat):
        self.assertEqual(len(resultat.fichiers), len({f[0] for f in resultat.fichiers}),
                         "un fichier figure deux fois : %s" % resultat.fichiers)
        return {chemin: (duree, statut, rejeu) for chemin, duree, statut, rejeu in resultat.fichiers}

    def avertissements_de(self, resultat, nom):
        return [a for a in resultat.avertissements if nom in a]

    def bilan(self, journal, duree, budget, fichiers=(), **options):
        sortie = io.StringIO()
        reglages = dict(niveau="CI", budget_niveau=budget, duree=duree, attente=0, mode="fusion",
                        branche="chantier/essai", journal=journal, fichiers=list(fichiers),
                        delais=0, rejeux=0, horloge_murale=lambda: DATE, sortie=sortie)
        reglages.update(options)
        nombre = lancer_tests.bilan(**reglages)
        return nombre, sortie.getvalue()

    def avec_echeance(self, fonction, *arguments):
        """Appelle fonction dans un fil ; échoue si elle ne rend pas avant l'échéance."""
        issue = {}

        def appeler():
            try:
                issue["valeur"] = fonction(*arguments)
            except BaseException as erreur:  # rendue au test
                issue["erreur"] = erreur

        fil = threading.Thread(target=appeler, daemon=True)
        fil.start()
        fil.join(timeout=commun.ECHEANCE)
        if fil.is_alive():
            self.fail("%s ne rend pas en %s s" % (fonction.__name__, commun.ECHEANCE))
        if "erreur" in issue:
            raise issue["erreur"]
        return issue["valeur"]


class Delais(Base):
    """V6 : délai étiqueté, rejeu unique après les autres, arbre de processus tué."""

    def test_v6_delai_rejoue_une_fois_apres_les_autres_rejeu_vert_code_0_et_avertissement(self):
        a, lent, b = "tests/test_a.py", "tests/test_lent.py", "tests/test_b.py"
        resultat, executeur, sortie = self.lancer_factice(
            [a, lent, b], {a: [(0, False, 1)], lent: [(None, True, 50), (0, False, 2)],
                           b: [(0, False, 1)]})
        self.assertEqual([f for f, _ in executeur.appels], [a, lent, b, lent])
        self.assertTrue(all(d == 50 for _, d in executeur.appels), executeur.appels)
        self.assertEqual(resultat.code, 0, sortie)
        self.assertEqual((resultat.delais, resultat.rejeux), (1, 1))
        fichiers = self.par_chemin(resultat)
        self.assertEqual(fichiers[lent][1:], (lancer_tests.STATUT_OK, True))
        self.assertEqual(fichiers[a][1:], (lancer_tests.STATUT_OK, False))
        self.assertTrue(self.avertissements_de(resultat, lent), resultat.avertissements)
        self.assertIn("rejeu", sortie.lower())
        self.assertIn("AVERT", sortie)

    def test_v6_rejeu_de_nouveau_en_delai_echec_delai(self):
        lent = "tests/test_lent.py"
        resultat, executeur, sortie = self.lancer_factice(
            [lent], {lent: [(None, True, 50), (None, True, 50)]})
        self.assertEqual(len(executeur.appels), 2, "rejoué plus d'une fois : %s" % executeur.appels)
        self.assertEqual(resultat.code, 1)
        self.assertEqual((resultat.delais, resultat.rejeux), (1, 1))
        self.assertEqual(self.par_chemin(resultat)[lent][1:], (lancer_tests.STATUT_DELAI, True))
        self.assertIn(lent, sortie)
        self.assertIn("délai", sortie)

    def test_v6_reel_etape_au_dela_du_delai_etiquetee_rejouee_comptee(self):
        # Délai de 2 s : le rejeu doit démarrer Python et sortir dans ce délai, même sur un poste
        # chargé ; la logique du rejeu est jugée par l'exécuteur factice. -S : démarrage court.
        etape = self.ecrire("etape.py", ETAPE)
        fichier = "tests/lent-une-fois.py"
        sortie = io.StringIO()
        resultat = self.avec_echeance(lambda: lancer_tests.lancer_fichiers(
            [fichier], [sys.executable, "-S", etape, self.signaux], budget_fichier=0.4, facteur=5,
            sortie=sortie))
        self.assertTrue(os.path.exists(os.path.join(self.signaux, "deja-lent-une-fois.py")),
                        "étape jamais lancée")
        self.assertEqual(resultat.code, 0, sortie.getvalue())
        self.assertEqual((resultat.delais, resultat.rejeux), (1, 1), sortie.getvalue())
        self.assertEqual(self.par_chemin(resultat)[fichier][1:], (lancer_tests.STATUT_OK, True))
        self.assertTrue(self.avertissements_de(resultat, fichier), resultat.avertissements)

    def test_v6_reel_executer_fichier_code_et_delai(self):
        etape = self.ecrire("etape.py", ETAPE)
        commande = [sys.executable, "-S", etape, self.signaux]
        self.assertEqual(self.avec_echeance(lancer_tests.executer_fichier, commande, "ok.py", 10),
                         (0, False))
        code, en_delai = self.avec_echeance(lancer_tests.executer_fichier, commande, "echec.py", 10)
        self.assertEqual((code, en_delai), (1, False))
        _, en_delai = self.avec_echeance(lancer_tests.executer_fichier, commande,
                                         "lent-toujours.py", 0.3)
        self.assertTrue(en_delai)

    def test_v6_reel_tuer_arbre_petit_enfant_compris(self):
        places = tempfile.mkdtemp(prefix="places-")
        self.addCleanup(commun.supprimer, places)
        enfant = self.ecrire("enfant.py", ENFANT)
        self.ecrire("petit.py", PETIT)
        processus = lancer_tests.demarrer([sys.executable, enfant, GITHOOKS, places, self.signaux])
        self.addCleanup(self.attendre_processus, processus)
        pret = os.path.join(self.signaux, "pret-petit")
        limite = time.monotonic() + commun.ECHEANCE
        while not os.path.exists(pret):
            if processus.poll() is not None:
                self.fail("l'enfant s'arrête (code %s) avant que le petit-enfant tienne la place"
                          % processus.returncode)
            if time.monotonic() > limite:
                self.fail("le petit-enfant ne tient pas la place en %s s" % commun.ECHEANCE)
            time.sleep(commun.SONDAGE)
        self.avec_echeance(lancer_tests.tuer_arbre, processus)
        self.assertIsNotNone(processus.poll(), "l'enfant vit encore après tuer_arbre")
        try:
            place = verrou_poste.prendre_place(places, "test", "essai",
                                               attente_max=commun.ECHEANCE, sortie=io.StringIO())
        except verrou_poste.PlaceNonObtenue:
            self.fail("le petit-enfant tient encore la place après tuer_arbre : arbre non tué")
        place.rendre()

    def attendre_processus(self, processus):
        """Nettoyage : « fin » libère l'enfant s'il vit encore ; on attend sa fin."""
        open(os.path.join(self.signaux, "fin"), "w").close()
        try:
            processus.wait(timeout=commun.ECHEANCE)
        except subprocess.TimeoutExpired:
            processus.kill()
            processus.wait(timeout=commun.ECHEANCE)


class Echecs(Base):
    """V7 : un échec ordinaire n'est pas rejoué."""

    def test_v7_echec_ordinaire_non_rejoue(self):
        rouge, vert = "tests/test_rouge.py", "tests/test_vert.py"
        resultat, executeur, sortie = self.lancer_factice(
            [rouge, vert], {rouge: [(1, False, 1)], vert: [(0, False, 1)]})
        self.assertEqual([f for f, _ in executeur.appels], [rouge, vert])
        self.assertEqual(resultat.code, 1)
        self.assertEqual((resultat.delais, resultat.rejeux), (0, 0))
        self.assertEqual(self.par_chemin(resultat)[rouge][1:], (lancer_tests.STATUT_ECHEC, False))
        self.assertNotIn("rejeu", sortie.lower())


class Budgets(Base):
    """V8 : budget par fichier et budget du niveau, horloge injectée."""

    def test_v8_fichier_au_dela_du_budget_avertissement_qui_le_nomme_et_propose_lents_code_0(self):
        lourd, leger = "tests/test_lourd.py", "tests/test_leger.py"
        resultat, executeur, sortie = self.lancer_factice(
            [lourd, leger], {lourd: [(0, False, 12)], leger: [(0, False, 3)]})
        self.assertEqual(resultat.code, 0)
        self.assertEqual(self.par_chemin(resultat)[lourd][0], 12)
        messages = self.avertissements_de(resultat, lourd)
        self.assertTrue(messages, resultat.avertissements)
        self.assertTrue(any(LENTS in m for m in messages), messages)
        self.assertFalse(self.avertissements_de(resultat, leger), resultat.avertissements)
        self.assertTrue(any("AVERT" in ligne and lourd in ligne for ligne in sortie.splitlines()),
                        sortie)

    def test_v8_passage_en_delai_hors_budget_seul_le_rejeu_se_mesure(self):
        lent = "tests/test_lent.py"
        for duree_rejeu, au_dela in ((2, False), (12, True)):
            with self.subTest(duree_rejeu=duree_rejeu):
                resultat, _, _ = self.lancer_factice(
                    [lent], {lent: [(None, True, 50), (0, False, duree_rejeu)]})
                self.assertEqual(resultat.code, 0)
                self.assertEqual(self.par_chemin(resultat)[lent][0], duree_rejeu)
                budget = [a for a in self.avertissements_de(resultat, lent) if LENTS in a]
                self.assertEqual(bool(budget), au_dela, resultat.avertissements)

    def test_v8_fichier_sans_budget_ni_avertissement_ni_delai_par_fichier(self):
        lent, autre = "tests/test_lent.py", "tests/test_autre.py"
        resultat, executeur, _ = self.lancer_factice(
            [lent, autre], {lent: [(0, False, 300)], autre: [(0, False, 1)]}, sans_budget=[lent])
        self.assertEqual(resultat.code, 0)
        self.assertEqual(dict(executeur.appels),
                         {lent: lancer_tests.DELAI_SANS_BUDGET, autre: 50})
        self.assertFalse(self.avertissements_de(resultat, lent), resultat.avertissements)

    def test_v8_niveau_au_dela_du_budget_nomme_les_trois_plus_lents(self):
        fichiers = [("tests/test_%s.py" % nom, duree, lancer_tests.STATUT_OK, False)
                    for nom, duree in (("alpha", 2), ("beta", 9), ("gamma", 1), ("delta", 7),
                                       ("epsilon", 8))]
        nombre, sortie = self.bilan(os.path.join(self.signaux, "journal.tsv"), 30, 20, fichiers)
        self.assertGreaterEqual(nombre, 1, sortie)
        self.assertIn("AVERT", sortie)
        for nom in ("beta", "epsilon", "delta"):
            self.assertIn("tests/test_%s.py" % nom, sortie)
        for nom in ("alpha", "gamma"):
            self.assertNotIn("tests/test_%s.py" % nom, sortie)

    def test_v8_niveau_sous_budget_aucun_avertissement(self):
        fichiers = [("tests/test_a.py", 2, lancer_tests.STATUT_OK, False)]
        nombre, sortie = self.bilan(os.path.join(self.signaux, "journal.tsv"), 10, 20, fichiers)
        self.assertEqual(nombre, 0, sortie)
        self.assertNotIn("AVERT", sortie)

    def test_contrat_pyramide_imprimee(self):
        _, sortie = self.bilan(os.path.join(self.signaux, "journal.tsv"), 10, 600,
                               pyramide=(3, 10, 2))
        self.assertIn("commit 3, CI 10, lents 2", sortie)


class Journal(Base):
    """V9 : une ligne par passage, résumé par mode."""

    def lignes(self, journal):
        with open(journal, encoding="utf-8") as f:
            return [ligne.rstrip("\r\n") for ligne in f if ligne.strip()]

    def test_v9_journal_une_ligne_par_passage_entete_une_fois(self):
        journal = os.path.join(self.signaux, "journal.tsv")
        self.bilan(journal, 30, 600, attente=4, delais=1, rejeux=2)
        self.bilan(journal, 12, 600, mode="rapide", branche="main")
        lignes = self.lignes(journal)
        self.assertEqual(len(lignes), 3, lignes)
        self.assertEqual(lignes[0], "\t".join(lancer_tests.ENTETE_JOURNAL))
        premiere = dict(zip(lancer_tests.ENTETE_JOURNAL, lignes[1].split("\t")))
        self.assertTrue(premiere["date"].startswith("2026-12-08T10:00:00"), premiere)
        self.assertEqual((premiere["mode"], premiere["branche"]), ("fusion", "chantier/essai"))
        self.assertEqual([float(premiere[c]) for c in ("duree", "attente", "delais", "rejeux")],
                         [30, 4, 1, 2])
        self.assertEqual(lignes[2].split("\t")[1:3], ["rapide", "main"])

    def ecrire_journal(self, passages):
        lignes = ["\t".join(lancer_tests.ENTETE_JOURNAL)]
        for mode, duree in passages:
            lignes.append("\t".join(("2026-12-08T10:00:00", mode, "main", str(duree), "0", "0", "0")))
        return self.ecrire("journal.tsv", "\n".join(lignes) + "\n")

    def test_v9_resume_nombre_mediane_maximum_par_mode(self):
        journal = self.ecrire_journal([("fusion", 10), ("rapide", 5), ("fusion", 30),
                                       ("fusion", 20), ("rapide", 7)])
        self.assertEqual(lancer_tests.resumer_journal(journal),
                         {"fusion": (3, 20, 30), "rapide": (2, 6, 7)})

    def test_v9_resume_journal_absent_vide(self):
        self.assertEqual(lancer_tests.resumer_journal(os.path.join(self.signaux, "absent.tsv")), {})

    def principal(self, argv, entree=""):
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(sortie), \
                mock.patch.object(sys, "stdin", io.StringIO(entree)):
            code = lancer_tests.main(argv)
        return code, sortie.getvalue()

    def test_v9_mesures_journal_absent_code_0_et_message(self):
        code, sortie = self.principal(["mesures", "--journal",
                                       os.path.join(self.signaux, "absent.tsv")])
        self.assertEqual(code, 0, sortie)
        self.assertIn("aucune mesure", sortie)

    def test_v9_mesures_rend_le_nombre_par_mode(self):
        journal = os.path.join(self.signaux, "journal.tsv")
        self.bilan(journal, 30, 600)
        self.bilan(journal, 40, 600)
        code, sortie = self.principal(["mesures", "--journal", journal])
        self.assertEqual(code, 0, sortie)
        self.assertIn("fusion : 2 passage(s)", sortie)

    def test_v9_reel_chaine_tests_bilan_mesures_en_ligne_de_commande(self):
        mesures = os.path.join(self.signaux, "mesures.tsv")
        journal = os.path.join(self.signaux, "journal.tsv")
        code, sortie = self.principal(
            ["tests", "--budget-fichier", "10", "--facteur", "5", "--sortie-mesures", mesures,
             "--", sys.executable, "-c", "import sys; sys.exit(0)"],
            entree="tests/test_un.py\ntests/test_deux.py\n")
        self.assertEqual(code, 0, sortie)
        with open(mesures, encoding="utf-8") as f:
            contenu = f.read()
        for fichier in ("tests/test_un.py", "tests/test_deux.py"):
            self.assertTrue(any(ligne.startswith(fichier + "\t") and "\tok\t" in ligne + "\t"
                                for ligne in contenu.splitlines()), contenu)
        code, sortie = self.principal(
            ["bilan", "--niveau", "lents", "--budget-niveau", "1800", "--duree", "12",
             "--attente", "0", "--mode", "complet", "--branche", "chantier/essai",
             "--journal", journal, "--mesures-fichiers", mesures, "--pyramide", "1,2,0"])
        self.assertEqual(code, 0, sortie)
        self.assertIn("commit 1, CI 2, lents 0", sortie)
        self.assertEqual(len(self.lignes(journal)), 2)
        code, sortie = self.principal(["mesures", "--journal", journal])
        self.assertEqual(code, 0, sortie)
        self.assertIn("complet : 1 passage(s)", sortie)


@unittest.skipIf(os.name == "nt", "POSIX : sous Windows, le job object du verrou tue l'arbre")
class ArretDuLanceur(commun.Places):
    """Lanceur arrêté (SIGTERM, SIGHUP) ou tué (SIGKILL) : aucun test orphelin hors du verrou."""

    def lancer_lanceur(self, nom, petit=False, sous_verrou=False):
        """Ligne de commande réelle du lanceur, un fichier de test (l'étape) ; stdout en tube,
        hérité par l'étape et son petit-enfant : sa fin de fichier dit qu'ils sont tous morts."""
        etape = self.ecrire_script("etape-tube.py", ETAPE_TUBE)
        liste = self.ecrire_script("liste-" + nom, "tests/test_%s.py\n" % nom)
        commande = [sys.executable, SCRIPT, "tests", "--budget-fichier", "10", "--facteur", "5",
                    "--sortie-mesures", os.path.join(self.signaux, "mesures-" + nom), "--",
                    sys.executable, etape, self.signaux, nom, "petit" if petit else "-"]
        if sous_verrou:
            commande = [sys.executable, commun.SCRIPT, "--depot", "depot-" + nom,
                        "--mode", "verification", "--"] + commande
        with open(liste, "rb") as entree, open(self.chemin_erreur(nom), "wb") as erreur:
            processus = subprocess.Popen(commande, env=self.env, stdin=entree,
                                         stdout=subprocess.PIPE, stderr=erreur)
        self.lances.append((nom, processus))
        self.lire_jusqu_a_la_fin(nom, processus)
        return processus

    def ecrire_script(self, nom, contenu):
        chemin = os.path.join(self.signaux, nom)
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(contenu)
        return chemin

    def existe(self, nom):
        return os.path.exists(os.path.join(self.signaux, nom))

    def arreter_par_signal(self, nom, numero, code):
        lanceur = self.lancer_lanceur(nom, petit=True)
        self.attendre(lambda: self.existe("pret-" + nom) and self.existe("pret-petit-" + nom),
                      "étape et petit-enfant lancés", nom, lanceur)
        lanceur.send_signal(numero)
        self.assertTrue(self.fins_de_fichier[nom].wait(timeout=commun.ECHEANCE),
                        "le test ou son petit-enfant vit encore %s s après le signal (tube ouvert) ;"
                        " stderr :\n%s" % (commun.ECHEANCE, self.erreur(nom)))
        self.attendre_fin(nom, lanceur, code)

    def test_sigterm_tue_l_arbre_du_test_en_cours_code_143(self):
        self.arreter_par_signal("term", signal.SIGTERM, 128 + signal.SIGTERM)

    def test_sighup_tue_l_arbre_du_test_en_cours_code_129(self):
        self.arreter_par_signal("hup", signal.SIGHUP, 128 + signal.SIGHUP)

    def test_lanceur_tue_par_sigkill_le_test_orphelin_tient_la_place(self):
        # Le test hérite du descripteur du verrou de son lanceur (close_fds=False) : tant qu'il
        # vit, la place reste tenue, même lanceur mort.
        lanceur = self.lancer_lanceur("etape", sous_verrou=True)
        self.attendre_pret("etape", lanceur)
        lanceur.kill()
        lanceur.wait(timeout=commun.ECHEANCE)
        second = self.lancer("b", depot="depot-second", mode="verification")
        self.attendre(lambda: "tenue par" in self.erreur("b") or self.pret("b"),
                      "b en attente", "b", second)
        self.assertFalse(self.pret("b"), "place obtenue par b alors que le test orphelin vit")
        self.assertFalse(self.fins_de_fichier["etape"].is_set(), "le test orphelin est mort tôt")
        self.finir("etape")
        self.assertTrue(self.fins_de_fichier["etape"].wait(timeout=commun.ECHEANCE),
                        "le test orphelin ne finit pas après fin-etape")
        self.attendre_pret("b", second)


if __name__ == "__main__":
    unittest.main()
