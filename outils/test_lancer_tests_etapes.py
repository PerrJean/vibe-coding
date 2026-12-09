"""Tests de la durée par étape de modele/.githooks/lancer_tests.py (registre/0045, critères E1
à E4) : lecture des instants écrits par ./verifier, avertissement de dépassement qui nomme les
étapes hors tests les plus lentes, colonne etapes du journal, lignes d'étape de --mesures.

Aucune durée réelle : les fichiers d'instants et les journaux sont écrits à la main.
Lancement : python -m unittest outils/test_lancer_tests_etapes.py -v
"""
import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_lancer_tests import Base, lancer_tests  # noqa: E402

PREPARATION = "Préparation : appels git, liste des fichiers"
ENTETE_ANCIEN = "date\tmode\tbranche\tduree\tattente\tdelais\trejeux"
ENTETE_NOUVEAU = ENTETE_ANCIEN + "\tetapes"


def passage(mode, duree, etapes=None):
    """Ligne de journal : sept champs (ancienne) si etapes vaut None, huit sinon."""
    champs = ["2026-12-08T10:00:00", mode, "main", str(duree), "0", "0", "0"]
    if etapes is not None:
        champs.append(etapes)
    return "\t".join(champs)


class Commun(Base):
    """Écriture des fichiers d'instants et des journaux, comparaison des étapes."""

    def instants(self, *lignes, nom="etapes.tsv"):
        """Fichier d'instants de ./verifier : une ligne « <instant>\\t<titre> » par couple."""
        return self.ecrire(nom, "".join("%s\t%s\n" % ligne for ligne in lignes))

    def journal(self, *lignes):
        return self.ecrire("journal.tsv", "\n".join(lignes) + "\n")

    def lignes_journal(self, journal):
        with open(journal, encoding="utf-8") as f:
            return [ligne.rstrip("\r\n") for ligne in f if ligne.strip()]

    def assertEtapes(self, obtenues, attendues):
        """Mêmes clés, dans le même ordre ; durées égales à 1e-6 près."""
        obtenues = list(obtenues)
        self.assertEqual([c for c, _ in obtenues], [c for c, _ in attendues], obtenues)
        for (cle, duree), (_, attendue) in zip(obtenues, attendues):
            self.assertAlmostEqual(duree, attendue, places=6, msg="%s : %s" % (cle, obtenues))

    def principal(self, argv):
        """main(argv), sortie capturée ; une erreur d'argparse rend son code au lieu de sortir."""
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(sortie):
            try:
                code = lancer_tests.main(argv)
            except SystemExit as sortie_argparse:
                code = sortie_argparse.code
        return code, sortie.getvalue()


ETAPES_QUATRE = [(PREPARATION, 4.0), ("Secrets en clair", 1.0), ("Termes interdits", 12.0),
                 ("Poids des fichiers", 0.5)]


class AvertissementDesEtapes(Commun):
    """E1 : au-delà du budget, la ligne AVERT nomme les trois étapes hors tests les plus lentes."""

    def test_e1_bilan_au_dela_du_budget_nomme_les_trois_etapes_les_plus_lentes(self):
        nombre, sortie = self.bilan(os.path.join(self.signaux, "journal.tsv"), 30, 20,
                                    niveau="commit", mode="rapide", etapes=ETAPES_QUATRE)
        averts = [ligne for ligne in sortie.splitlines() if ligne.startswith("  AVERT  ")]
        self.assertEqual(averts, [
            "  AVERT  niveau commit au-delà de son budget (30 s pour 20 s). Plus lents : aucun "
            "fichier de test mesuré. Étapes hors tests les plus lentes : Termes interdits (12 s), "
            "%s (4 s), Secrets en clair (1 s)" % PREPARATION], sortie)
        self.assertNotIn("Poids des fichiers", sortie)
        self.assertEqual(nombre, 1, sortie)

    def test_e1_bilan_egalites_departagees_par_l_ordre_d_apparition(self):
        _, sortie = self.bilan(os.path.join(self.signaux, "journal.tsv"), 30, 20, etapes=[
            ("Bêta", 1), ("Zêta", 2), ("Alpha", 2), ("Gamma", 2)])
        self.assertIn("lentes : Zêta (2 s), Alpha (2 s), Gamma (2 s)", sortie)

    def test_e1_bilan_fichiers_de_test_puis_etapes_sur_la_meme_ligne(self):
        fichiers = [("tests/test_a.py", 5, lancer_tests.STATUT_OK, False)]
        nombre, sortie = self.bilan(os.path.join(self.signaux, "journal.tsv"), 30, 20, fichiers,
                                    etapes=[("Termes interdits", 2.5)])
        averts = [ligne for ligne in sortie.splitlines() if "AVERT" in ligne]
        self.assertEqual(len(averts), 1, sortie)
        self.assertTrue(averts[0].endswith(
            "Plus lents : tests/test_a.py (5 s). Étapes hors tests les plus lentes : "
            "Termes interdits (2.5 s)"), averts[0])
        self.assertEqual(nombre, 1, sortie)

    def test_e1_bilan_etapes_vides_ligne_sans_suffixe(self):
        nombre, sortie = self.bilan(os.path.join(self.signaux, "journal.tsv"), 30, 20, etapes=[])
        averts = [ligne for ligne in sortie.splitlines() if "AVERT" in ligne]
        self.assertEqual(len(averts), 1, sortie)
        self.assertTrue(averts[0].endswith("Plus lents : aucun fichier de test mesuré"), averts[0])
        self.assertEqual(nombre, 1, sortie)

    def test_e1_bilan_sous_le_budget_aucun_avertissement_meme_avec_etapes(self):
        nombre, sortie = self.bilan(os.path.join(self.signaux, "journal.tsv"), 10, 20,
                                    etapes=ETAPES_QUATRE)
        self.assertEqual(nombre, 0, sortie)
        self.assertNotIn("AVERT", sortie)
        self.assertNotIn("Étapes hors tests", sortie)

    def test_e1_bilan_en_ligne_de_commande_avec_etapes_sans_la_duree_des_fichiers_de_test(self):
        mesures = self.ecrire("mesures.tsv", "tests/test_un.py\t3\tok\t0\n#compteurs\t0\t0\t0\n")
        instants = self.instants((100, PREPARATION), (101, "Tests des modules touchés (main)"),
                                 (106, "Termes interdits"), (110, "fin"))
        code, sortie = self.principal(
            ["bilan", "--niveau", "commit", "--budget-niveau", "20", "--duree", "30",
             "--attente", "0", "--mode", "rapide", "--branche", "chantier/essai",
             "--journal", os.path.join(self.signaux, "journal.tsv"),
             "--mesures-fichiers", mesures, "--etapes", instants])
        self.assertEqual(code, 0, sortie)
        self.assertIn(
            "Plus lents : tests/test_un.py (3 s). Étapes hors tests les plus lentes : "
            "Termes interdits (4 s), Tests des modules touchés, hors fichiers de test (2 s), "
            "%s (1 s)" % PREPARATION, sortie)


class LectureDesInstants(Commun):
    """E1 et E4 : lire_etapes, des instants de ./verifier aux durées par étape."""

    def test_e1_lire_etapes_titres_reels_parentheses_coupees_tests_sans_leurs_fichiers(self):
        chemin = self.instants(
            ("100.0", PREPARATION),
            ("101.5", "Fichiers interdits : secrets, sorties, dépendances, données"),
            ("102.0", "Taille des fichiers de code (plafond 500, limite dure 800)"),
            ("102.25", "Termes interdits"),
            ("106.25", "Tests des modules touchés (chantier/essai)"),
            ("116.25", "Fin : hooks actifs, pyramide"),
            ("117.0", "fin"))
        self.assertEtapes(lancer_tests.lire_etapes(chemin, 7.5), [
            (PREPARATION, 1.5),
            ("Fichiers interdits : secrets, sorties, dépendances, données", 0.5),
            ("Taille des fichiers de code", 0.25),
            ("Termes interdits", 4.0),
            ("Tests des modules touchés, hors fichiers de test", 2.5),
            ("Fin : hooks actifs, pyramide", 0.75)])

    def test_e1_lire_etapes_chaque_titre_des_tests_perd_la_duree_des_fichiers(self):
        for titre, cle in (("Tous les tests", "Tous les tests"),
                           ("Tests de la fusion : tous sauf les lents (tests/lents.txt)",
                            "Tests de la fusion : tous sauf les lents"),
                           ("Tests des modules touchés (main, bloquants)",
                            "Tests des modules touchés")):
            with self.subTest(titre=titre):
                chemin = self.instants((10, "Secrets en clair"), (11, titre), (20, "fin"))
                self.assertEtapes(lancer_tests.lire_etapes(chemin, 6), [
                    ("Secrets en clair", 1), (cle + lancer_tests.SUFFIXE_TESTS, 3)])

    def test_e1_lire_etapes_plancher_0_quand_les_fichiers_de_test_depassent(self):
        chemin = self.instants((10, PREPARATION), (11, "Tous les tests"), (15, "fin"))
        self.assertEtapes(lancer_tests.lire_etapes(chemin, 50),
                          [(PREPARATION, 1), ("Tous les tests, hors fichiers de test", 0)])

    def test_e1_lire_etapes_fichier_absent_ou_vide_liste_vide(self):
        self.assertEqual(lancer_tests.lire_etapes(os.path.join(self.signaux, "absent.tsv")), [])
        self.assertEqual(lancer_tests.lire_etapes(self.ecrire("vide.tsv", "")), [])

    def test_e1_lire_etapes_meme_cle_deux_fois_durees_sommees(self):
        chemin = self.instants((10, "Termes interdits"), (11, "Secrets en clair"),
                               (13, "Termes interdits (bis)"), (14, "fin"))
        self.assertEtapes(lancer_tests.lire_etapes(chemin),
                          [("Termes interdits", 2), ("Secrets en clair", 2)])

    def test_e1_lire_etapes_ligne_illisible_sautee_duree_negative_ramenee_a_0(self):
        chemin = self.ecrire("etapes.tsv", "10\tA\nxyz\tB\nsans tabulation\n12\tC\n11\tD\n15\tfin\n")
        self.assertEtapes(lancer_tests.lire_etapes(chemin), [("A", 2), ("C", 0), ("D", 4)])

    def test_e1_lire_etapes_derniere_ligne_ne_fait_que_fermer(self):
        chemin = self.instants((10, "Secrets en clair"), (12, "Termes interdits"))
        self.assertEtapes(lancer_tests.lire_etapes(chemin), [("Secrets en clair", 2)])

    def test_e4_instants_a_virgule_decimale_lus(self):
        chemin = self.instants(("100,5", "Secrets en clair"), ("101,25", "Termes interdits"),
                               ("103,75", "fin"))
        self.assertEtapes(lancer_tests.lire_etapes(chemin),
                          [("Secrets en clair", 0.75), ("Termes interdits", 2.5)])

    def test_e4_instants_entiers_de_bash_3_2_lus(self):
        chemin = self.instants((3, PREPARATION), (5, "Termes interdits"),
                               (5, "Secrets en clair"), (9, "fin"))
        self.assertEtapes(lancer_tests.lire_etapes(chemin), [
            (PREPARATION, 2), ("Termes interdits", 0), ("Secrets en clair", 4)])


class JournalDesEtapes(Commun):
    """E2 : huitième colonne etapes au journal ; lignes anciennes à sept colonnes lues."""

    def test_e2_journal_entete_huit_colonnes_et_colonne_etapes_relue(self):
        journal = os.path.join(self.signaux, "journal.tsv")
        self.bilan(journal, 30, 600, etapes=[("Termes interdits", 2.5), ("Secrets en clair", 1)])
        self.bilan(journal, 20, 600)
        lignes = self.lignes_journal(journal)
        self.assertEqual(lignes[0], ENTETE_NOUVEAU)
        self.assertEqual(tuple(lancer_tests.ENTETE_JOURNAL), tuple(ENTETE_NOUVEAU.split("\t")))
        self.assertEqual(lignes[1].split("\t")[7], "Termes interdits=2.50;Secrets en clair=1")
        self.assertEqual(lignes[2].split("\t")[7:], [""], "sans étape : colonne vide")
        self.assertEqual(lancer_tests.resumer_journal(journal), {"fusion": (2, 25, 30)})
        self.assertEqual(lancer_tests.resumer_etapes(journal), {"fusion": [
            ("Termes interdits", 1, 2.5, 2.5), ("Secrets en clair", 1, 1, 1)]})

    def test_e2_entete_ancien_ligne_ancienne_et_ligne_nouvelle_comptees(self):
        journal = self.journal(ENTETE_ANCIEN, passage("rapide", 5))
        self.bilan(journal, 9, 600, mode="rapide", etapes=[("Termes interdits", 2)])
        self.assertEqual(lancer_tests.resumer_journal(journal), {"rapide": (2, 7, 9)})
        self.assertEqual(lancer_tests.resumer_etapes(journal),
                         {"rapide": [("Termes interdits", 1, 2, 2)]})

    def test_e2_entree_d_etape_illisible_sautee_la_ligne_reste(self):
        journal = self.journal(ENTETE_ANCIEN, passage("rapide", 5), passage(
            "rapide", 7, "Termes interdits=2;illisible;Secrets en clair=abc;Poids des fichiers=0.5"))
        self.assertEqual(lancer_tests.resumer_journal(journal), {"rapide": (2, 6, 7)})
        self.assertEqual(lancer_tests.resumer_etapes(journal), {"rapide": [
            ("Termes interdits", 1, 2, 2), ("Poids des fichiers", 1, 0.5, 0.5)]})

    def test_e2_cle_etape_parentheses_point_virgule_egal_tabulation(self):
        for titre, cle in (("Taille des fichiers de code (plafond 500, limite dure 800)",
                            "Taille des fichiers de code"),
                           ("  Termes interdits  ", "Termes interdits"),
                           ("Contrôle a;b=c", "Contrôle a,b:c"),
                           ("Contrôle\tà\rdeux\nlignes", "Contrôle à deux lignes")):
            with self.subTest(titre=titre):
                self.assertEqual(lancer_tests.cle_etape(titre), cle)

    def test_e2_cle_avec_point_virgule_ou_egal_relue_sans_casser_la_ligne(self):
        instants = self.instants((10, "Contrôle a;b=c (détail)"), (12, "Termes interdits"),
                                 (13, "fin"))
        journal = os.path.join(self.signaux, "journal.tsv")
        self.bilan(journal, 30, 600, etapes=lancer_tests.lire_etapes(instants))
        self.assertEqual(len(self.lignes_journal(journal)[1].split("\t")), 8)
        self.assertEqual(lancer_tests.resumer_journal(journal), {"fusion": (1, 30, 30)})
        self.assertEqual(lancer_tests.resumer_etapes(journal), {"fusion": [
            ("Contrôle a,b:c", 1, 2, 2), ("Termes interdits", 1, 1, 1)]})

    def test_e2_bilan_assainit_les_cles_recues_telles_quelles(self):
        journal = os.path.join(self.signaux, "journal.tsv")
        self.bilan(journal, 30, 600, etapes=[("a;b=c\td", 1), ("Termes interdits", 2)])
        self.assertEqual(len(self.lignes_journal(journal)[1].split("\t")), 8)
        self.assertEqual(lancer_tests.resumer_etapes(journal), {"fusion": [
            ("a,b:c d", 1, 1, 1), ("Termes interdits", 1, 2, 2)]})


class MesuresParEtape(Commun):
    """E3 : --mesures donne, sous chaque mode, une ligne par étape (nombre, médiane, maximum)."""

    def journal_e3(self):
        return self.journal(
            ENTETE_NOUVEAU,
            passage("rapide", 10),
            passage("rapide", 12, PREPARATION + "=0.5;Termes interdits=1"),
            passage("fusion", 30, "Secrets en clair=3"),
            passage("rapide", 14, PREPARATION + "=0.5;Termes interdits=9"),
            passage("rapide", 20, PREPARATION + "=1.5;Termes interdits=2"))

    def test_e3_mesures_ligne_de_mode_inchangee_puis_une_ligne_par_etape(self):
        code, sortie = self.principal(["mesures", "--journal", self.journal_e3()])
        self.assertEqual(code, 0, sortie)
        self.assertEqual(sortie.splitlines(), [
            "  fusion : 1 passage(s), médiane 30 s, maximum 30 s, attente max 0 s, délais 0, "
            "rejeux 0",
            "    Secrets en clair : 1 mesure(s), médiane 3 s, maximum 3 s",
            "  rapide : 4 passage(s), médiane 13 s, maximum 20 s, attente max 0 s, délais 0, "
            "rejeux 0",
            "    %s : 3 mesure(s), médiane 0.50 s, maximum 1.50 s" % PREPARATION,
            "    Termes interdits : 3 mesure(s), médiane 2 s, maximum 9 s"])

    def test_e3_resumer_etapes_nombre_mediane_maximum_dans_l_ordre_d_apparition(self):
        self.assertEqual(lancer_tests.resumer_etapes(self.journal_e3()), {
            "fusion": [("Secrets en clair", 1, 3, 3)],
            "rapide": [(PREPARATION, 3, 0.5, 1.5), ("Termes interdits", 3, 2, 9)]})

    def test_e3_resumer_etapes_journal_absent_vide(self):
        self.assertEqual(
            lancer_tests.resumer_etapes(os.path.join(self.signaux, "absent.tsv")), {})


if __name__ == "__main__":
    unittest.main()
