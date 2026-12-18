"""Tests de modele/outils/prochain_sujet.py (registre/0068, point 3, critères 16 à 21).

Le script calcule la ligne « Prochain sujet dû : <sujet>, butoir <événement> » depuis SUJETS.md, et
contrôle celle de PASSATION.md. Chaque test écrit un SUJETS.md jetable (le format du gabarit du
modèle) dans un dossier temporaire, lance le script avec l'interpréteur courant et compare les
octets. Dates fixées dans les fichiers, aucune horloge.
Lancement : python -m unittest outils/test_prochain_sujet.py
"""
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unicodedata
import unittest

# PROCHAIN_SUJET_SCRIPT désigne une autre copie du script, pour vérifier qu'un test rougit.
SCRIPT = os.environ.get("PROCHAIN_SUJET_SCRIPT") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "modele", "outils", "prochain_sujet.py")

RECONNUS = ["ouverture", "destination connue", "SPEC validée", "modèle de données esquissé",
            "parcours écrit", "première donnée réelle lue", "premier fichier de code",
            "premier écran codé", "premières sessions parallèles", "mise en usage",
            "premier utilisateur autre que l'auteur", "mise en ligne"]
DATE = "2026-12-01"
DEBUT = "Prochain sujet dû : "


def supprimer(dossier):
    def rendre_inscriptible(fonction, chemin, _erreur):
        os.chmod(chemin, stat.S_IWRITE | stat.S_IREAD)
        fonction(chemin)
    if sys.version_info >= (3, 12):
        shutil.rmtree(dossier, onexc=rendre_inscriptible)
    else:
        shutil.rmtree(dossier, onerror=rendre_inscriptible)


def sujets_md(atteints, lignes, reconnus=RECONNUS, entete="| sujet | déclencheur | butoir | état | où |",
              colonnes=("sujet", "déclencheur", "butoir", "état", "où")):
    """Un SUJETS.md au format du gabarit. `atteints` : événements datés, ou puces brutes (« - … »).
    `lignes` : (sujet, déclencheur, butoir, état), rangées selon `colonnes` si l'en-tête change."""
    puces = [a if a.startswith("- ") else "- %s : %s" % (a, DATE) for a in atteints]
    rangs = {"sujet": 0, "déclencheur": 1, "butoir": 2, "état": 3}
    carte = [entete, "|" + "---|" * len(colonnes)]
    for ligne in lignes:
        carte.append("| " + " | ".join(ligne[rangs[c]] if c in rangs else "" for c in colonnes) + " |")
    return "\n".join(
        ["# Sujets : essai", "", "Modèle vibe-coding 4.8", "",
         "Une ligne par sujet. Déclencheur : pas avant cet événement. Butoir : pas après.", "",
         "## Événements atteints", "", "Un événement par ligne, daté.", ""] + puces +
        ["", "Événements reconnus, dans leur ordre habituel : %s." % ", ".join(reconnus), "",
         "## Carte", ""] + carte) + "\n"


# Exemple réel figé : événements atteints et sujets encore ouverts d'un projet en cours.
ATTEINTS_REELS = ["ouverture", "destination connue", "SPEC validée", "modèle de données esquissé",
                  "première donnée réelle lue", "premier fichier de code"]
LIGNES_REELLES = [
    ("besoin", "ouverture", "SPEC validée", "tranché 2026-12-02"),
    ("stockage", "modèle de données esquissé", "première donnée réelle lue", "tranché 2026-12-03"),
    ("règles métier", "première donnée réelle lue", "mise en usage", "ouvert"),
    ("parcours", "SPEC validée", "premier écran codé", "sans objet"),
    ("mesure du succès", "SPEC validée", "mise en usage", "ouvert"),
    ("journaux et alertes", "premier fichier de code", "mise en usage", "ouvert"),
    ("méthode revue avant le parallèle (vérification, crochets, CI ; écarts en constats au "
     "journal de méthode)", "premier fichier de code", "premières sessions parallèles", "ouvert"),
]


class Projet(unittest.TestCase):
    """Dossier jetable avec SUJETS.md et, au besoin, PASSATION.md."""

    def setUp(self):
        self.dossier = tempfile.mkdtemp(prefix="prochain-sujet-")
        self.addCleanup(supprimer, self.dossier)
        self.env = dict(os.environ, PYTHONIOENCODING="utf-8")

    def chemin(self, nom):
        return os.path.join(self.dossier, nom)

    def ecrire(self, nom, texte):
        with open(self.chemin(nom), "wb") as f:
            f.write(texte.encode("utf-8") if isinstance(texte, str) else texte)

    def lancer(self, *args, cwd=None):
        r = subprocess.run([sys.executable, SCRIPT] + list(args), cwd=cwd or self.dossier,
                           env=self.env, capture_output=True)
        return r.returncode, r.stdout.decode("utf-8"), r.stderr.decode("utf-8")

    def ligne(self, atteints, lignes, **options):
        """Écrit SUJETS.md, lance le script : code 0 et une ligne exactement ; rend la ligne et l'erreur."""
        self.ecrire("SUJETS.md", sujets_md(atteints, lignes, **options))
        code, sortie, erreur = self.lancer(self.chemin("SUJETS.md"))
        self.assertEqual(code, 0, erreur)
        self.assertTrue(sortie.startswith(DEBUT) and sortie.endswith("\n"), repr(sortie))
        self.assertEqual(sortie.count("\n"), 1, repr(sortie))
        self.assertNotIn("\r", sortie)
        return sortie[:-1], erreur

    def du(self, atteints, lignes, **options):
        """Sans signalement : la ligne seule."""
        ligne, erreur = self.ligne(atteints, lignes, **options)
        self.assertEqual(erreur, "", "aucun signalement attendu")
        return ligne


class Forme(Projet):
    """Critère 16 : la ligne et elle seule."""

    def test_exemple_reel(self):
        self.assertEqual(
            self.du(ATTEINTS_REELS, LIGNES_REELLES),
            "Prochain sujet dû : méthode revue avant le parallèle, butoir premières sessions parallèles")

    def test_sans_argument_lit_sujets_md_du_dossier_courant(self):
        self.ecrire("SUJETS.md", sujets_md(ATTEINTS_REELS, LIGNES_REELLES))
        code, sortie, _ = self.lancer()
        self.assertEqual((code, sortie), (0, "Prochain sujet dû : méthode revue avant le parallèle, "
                                             "butoir premières sessions parallèles\n"))

    def test_gabarit_du_modele(self):
        gabarit = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "modele", "SUJETS.md")
        code, sortie, erreur = self.lancer(gabarit)
        self.assertEqual((code, sortie), (0, "Prochain sujet dû : aucun, prochain déclencheur ouverture\n"))
        self.assertEqual(len(erreur.splitlines()), 1, "la puce « <AAAA-MM-JJ> » est signalée")


class SujetDu(Projet):
    """Critère 17 : ouvert ou reporté dont le déclencheur est atteint ; départage par le butoir."""

    def test_ouvert_au_declencheur_atteint_est_du(self):
        self.assertEqual(self.du(["ouverture"], [("vocabulaire", "ouverture", "mise en usage", "ouvert")]),
                         DEBUT + "vocabulaire, butoir mise en usage")

    def test_ouvert_au_declencheur_non_atteint_n_est_pas_du(self):
        lignes = [("tard", "mise en usage", "mise en ligne", "ouvert"),
                  ("tot", "ouverture", "mise en ligne", "ouvert")]
        self.assertEqual(self.du(["ouverture"], lignes), DEBUT + "tot, butoir mise en ligne")

    def test_tranche_ou_sans_objet_ne_sont_jamais_dus(self):
        lignes = [("a", "ouverture", "SPEC validée", "tranché 2026-12-10"),
                  ("b", "ouverture", "SPEC validée", "sans objet"),
                  ("c", "ouverture", "mise en ligne", "ouvert")]
        self.assertEqual(self.du(["ouverture"], lignes), DEBUT + "c, butoir mise en ligne")

    def test_reporte_du_quand_l_evenement_et_le_declencheur_sont_atteints(self):
        lignes = [("r", "ouverture", "mise en ligne", "reporté jusqu'à SPEC validée")]
        self.assertEqual(self.du(["ouverture", "SPEC validée"], lignes), DEBUT + "r, butoir mise en ligne")

    def test_reporte_pas_du_tant_que_l_evenement_n_est_pas_atteint(self):
        lignes = [("r", "ouverture", "mise en ligne", "reporté jusqu'à SPEC validée")]
        self.assertEqual(self.du(["ouverture"], lignes),
                         "Prochain sujet dû : aucun, prochain déclencheur SPEC validée")

    def test_reporte_pas_du_si_le_declencheur_n_est_pas_atteint(self):
        lignes = [("r", "destination connue", "mise en ligne", "reporté jusqu'à ouverture")]
        self.assertEqual(self.du(["ouverture"], lignes),
                         "Prochain sujet dû : aucun, prochain déclencheur destination connue")

    def test_le_butoir_le_premier_de_la_liste_des_evenements_l_emporte(self):
        lignes = [("tard", "ouverture", "mise en ligne", "ouvert"),
                  ("tot", "ouverture", "SPEC validée", "ouvert")]
        self.assertEqual(self.du(["ouverture"], lignes), DEBUT + "tot, butoir SPEC validée")

    def test_a_butoir_egal_le_premier_de_la_carte(self):
        lignes = [("premier", "ouverture", "SPEC validée", "ouvert"),
                  ("second", "ouverture", "SPEC validée", "ouvert")]
        self.assertEqual(self.du(["ouverture"], lignes), DEBUT + "premier, butoir SPEC validée")

    def test_butoir_hors_de_la_liste_vient_apres_les_autres(self):
        lignes = [("inconnu", "ouverture", "un jour lointain", "ouvert"),
                  ("connu", "ouverture", "mise en ligne", "ouvert")]
        ligne, erreur = self.ligne(["ouverture"], lignes)
        self.assertEqual(ligne, DEBUT + "connu, butoir mise en ligne")
        self.assertIn("un jour lointain", erreur)


class AucunSujetDu(Projet):
    """Critère 18 : le prochain déclencheur, ou rien."""

    def test_le_premier_evenement_a_venir_quel_que_soit_le_butoir(self):
        lignes = [("a", "SPEC validée", "mise en ligne", "ouvert"),
                  ("b", "parcours écrit", "premier écran codé", "ouvert")]
        self.assertEqual(self.du(["ouverture", "destination connue"], lignes),
                         "Prochain sujet dû : aucun, prochain déclencheur SPEC validée")

    def test_sujet_reporte_son_evenement_de_report(self):
        lignes = [("r", "ouverture", "mise en ligne", "reporté jusqu'à mise en usage")]
        self.assertEqual(self.du(["ouverture"], lignes),
                         "Prochain sujet dû : aucun, prochain déclencheur mise en usage")

    def test_le_dernier_des_deux_quand_declencheur_et_report_manquent(self):
        lignes = [("r", "premier fichier de code", "mise en ligne", "reporté jusqu'à mise en usage")]
        self.assertEqual(self.du(["ouverture"], lignes),
                         "Prochain sujet dû : aucun, prochain déclencheur mise en usage")

    def test_a_butoir_egal_le_premier_de_la_carte(self):
        lignes = [("a", "SPEC validée", "mise en ligne", "ouvert"),
                  ("b", "parcours écrit", "mise en ligne", "ouvert")]
        self.assertEqual(self.du(["ouverture"], lignes),
                         "Prochain sujet dû : aucun, prochain déclencheur SPEC validée")

    def test_le_declencheur_quand_il_vient_apres_le_report(self):
        lignes = [("r", "mise en usage", "mise en ligne", "reporté jusqu'à premier fichier de code")]
        self.assertEqual(self.du(["ouverture"], lignes),
                         "Prochain sujet dû : aucun, prochain déclencheur mise en usage")

    def test_les_sujets_tranches_n_ont_pas_de_prochain_declencheur(self):
        lignes = [("a", "SPEC validée", "mise en ligne", "tranché 2026-12-02"),
                  ("b", "parcours écrit", "premier écran codé", "sans objet"),
                  ("c", "mise en usage", "mise en ligne", "ouvert")]
        self.assertEqual(self.du(["ouverture"], lignes),
                         "Prochain sujet dû : aucun, prochain déclencheur mise en usage")

    def test_aucun_sujet_ouvert_ni_reporte(self):
        lignes = [("a", "ouverture", "SPEC validée", "tranché 2026-12-02"),
                  ("b", "SPEC validée", "premier écran codé", "sans objet")]
        self.assertEqual(self.du(["ouverture"], lignes), "Prochain sujet dû : aucun")


class EvenementAtteint(Projet):
    """Critère 19 : une puce datée ; comparaisons tolérantes ; colonnes lues par leur nom."""

    LIGNE_SPEC = ("s", "SPEC validée", "mise en ligne", "ouvert")

    def est_du(self, puce, declencheur="SPEC validée", etat="ouvert", reconnus=RECONNUS):
        ligne = ("s", declencheur, "mise en ligne", etat)
        atteint, erreur = self.ligne([puce], [ligne], reconnus=reconnus)
        self.assertEqual(erreur, "")
        return atteint == DEBUT + "s, butoir mise en ligne"

    def test_puce_datee_suivie_d_un_texte(self):
        self.assertTrue(self.est_du("- SPEC validée : 2026-12-01 (avec l'auteur, relue le lendemain)"))

    def test_jamais_atteint_sans_date_valide(self):
        for puce in ("- SPEC validée : <AAAA-MM-JJ>", "- SPEC validée :", "- SPEC validée : bientôt",
                     "- SPEC validée : 2026-02-30", "- SPEC validée : 2026-13-01", "- SPEC validée : 26-12-01"):
            with self.subTest(puce=puce):
                ligne, erreur = self.ligne([puce], [self.LIGNE_SPEC])
                self.assertEqual(ligne, "Prochain sujet dû : aucun, prochain déclencheur SPEC validée")
                self.assertEqual(len(erreur.splitlines()), 1)

    def test_casse_mise_en_forme_parenthese_espaces_et_accents_ne_comptent_pas(self):
        nfd = unicodedata.normalize("NFD", "première donnée réelle lue")
        cas = [
            ("- spec VALIDÉE : %s" % DATE, "SPEC validée"),
            ("- **SPEC validée** : %s" % DATE, "SPEC validée"),
            ("- `SPEC validée` : %s" % DATE, "SPEC validée"),
            ("- *SPEC validée* : %s" % DATE, "SPEC validée"),
            ("- SPEC validée (v2) : %s" % DATE, "SPEC validée"),
            ("- SPEC validée : %s" % DATE, "SPEC validée (à confirmer)"),
            ("- SPEC validée : %s" % DATE, "**SPEC validée**"),
            ("- SPEC   validée : %s" % DATE, " SPEC validée "),
            ("- %s : %s" % (nfd, DATE), "première donnée réelle lue"),
            ("- première donnée réelle lue : %s" % DATE, nfd),
            ("- premier utilisateur autre que l’auteur : %s" % DATE, "premier utilisateur autre que l'auteur"),
            ("- premier utilisateur autre que l'auteur : %s" % DATE, "premier utilisateur autre que l’auteur"),
        ]
        for puce, declencheur in cas:
            with self.subTest(puce=puce, declencheur=declencheur):
                self.assertTrue(self.est_du(puce, declencheur))

    def test_apostrophe_et_mise_en_forme_de_l_etat_reporte(self):
        for etat in ("reporté jusqu’à SPEC validée", "reporté jusqu'à **SPEC validée**",
                     "reporté jusqu'à spec validée"):
            with self.subTest(etat=etat):
                ligne, erreur = self.ligne(["ouverture", "SPEC validée"],
                                           [("s", "ouverture", "mise en ligne", etat)])
                self.assertEqual((ligne, erreur), (DEBUT + "s, butoir mise en ligne", ""))

    def test_colonnes_lues_par_leur_nom(self):
        colonnes = ("où", "état", "note", "butoir", "sujet", "déclencheur")
        entete = "| où | état | note | butoir | sujet | déclencheur |"
        self.assertEqual(
            self.du(["ouverture"], [("vocabulaire", "ouverture", "mise en usage", "ouvert")],
                    colonnes=colonnes, entete=entete),
            DEBUT + "vocabulaire, butoir mise en usage")


class Signalements(Projet):
    """Critère 20 : une ligne d'erreur par anomalie, code 0 ; code 2 sans rien sur la sortie."""

    STABLE = ("stable", "ouverture", "premier fichier de code", "ouvert")

    def signale(self, lignes_en_plus, atteints=("ouverture",), attendu="faute"):
        ligne, erreur = self.ligne(list(atteints), [self.STABLE] + lignes_en_plus)
        self.assertEqual(ligne, DEBUT + "stable, butoir premier fichier de code")
        self.assertEqual(len(erreur.splitlines()), 1, erreur)
        self.assertIn(attendu, erreur)

    def test_declencheur_ni_reconnu_ni_atteint(self):
        self.signale([("x", "faute de frappe", "mise en ligne", "ouvert")], attendu="faute de frappe")

    def test_butoir_ni_reconnu_ni_atteint(self):
        self.signale([("x", "ouverture", "butoir inventé", "ouvert")], attendu="butoir inventé")

    def test_report_ni_reconnu_ni_atteint(self):
        self.signale([("x", "ouverture", "mise en ligne", "reporté jusqu'à un jour inventé")],
                     attendu="un jour inventé")

    def test_rien_pour_un_sujet_tranche_ou_sans_objet(self):
        lignes = [self.STABLE, ("x", "faute", "butoir inventé", "tranché"),
                  ("y", "faute", "butoir inventé", "sans objet")]
        self.assertEqual(self.du(["ouverture"], lignes),
                         DEBUT + "stable, butoir premier fichier de code")

    def test_butoir_hors_liste_atteint_sans_sa_parenthese(self):
        ligne, erreur = self.ligne(["ouverture", "- ouverture de la V2 (décidée) : %s" % DATE],
                                   [("x", "ouverture", "ouverture de la V2", "ouvert")])
        self.assertEqual((ligne, erreur), (DEBUT + "x, butoir ouverture de la V2", ""))

    def test_puce_d_evenement_sans_date_valide(self):
        self.signale([], atteints=("ouverture", "- mise en usage : un jour"), attendu="mise en usage")

    def test_etat_inconnu_compte_ouvert(self):
        ligne, erreur = self.ligne(["ouverture"], [("x", "ouverture", "SPEC validée", "à voir")])
        self.assertEqual(ligne, DEBUT + "x, butoir SPEC validée")
        self.assertEqual(len(erreur.splitlines()), 1)
        self.assertIn("à voir", erreur)

    def test_les_etats_se_lisent_par_leur_debut_sans_signalement(self):
        lignes = [("a", "ouverture", "SPEC validée", "tranché 2026-12-10"),
                  ("b", "ouverture", "SPEC validée", "sans objet (voir 0042)"),
                  ("c", "ouverture", "mise en ligne", "ouvert (à relire)")]
        self.assertEqual(self.du(["ouverture"], lignes), DEBUT + "c, butoir mise en ligne")

    def test_fichier_absent_code_2(self):
        code, sortie, erreur = self.lancer(self.chemin("SUJETS.md"))
        self.assertEqual((code, sortie), (2, ""))

    def test_carte_introuvable_code_2(self):
        texte = sujets_md(["ouverture"], []).split("## Carte")[0]
        self.ecrire("SUJETS.md", texte)
        self.assertEqual(self.lancer(self.chemin("SUJETS.md"))[:2], (2, ""))

    def test_liste_des_evenements_introuvable_code_2(self):
        texte = "\n".join(l for l in sujets_md(["ouverture"], [self.STABLE]).split("\n")
                          if not l.startswith("Événements reconnus"))
        self.ecrire("SUJETS.md", texte)
        self.assertEqual(self.lancer(self.chemin("SUJETS.md"))[:2], (2, ""))

    def test_carte_sans_aucun_sujet(self):
        self.assertEqual(self.du(["ouverture"], []), DEBUT + "aucun")

    def test_liste_des_evenements_coupee_en_plusieurs_lignes(self):
        texte = sujets_md(["ouverture", "parcours écrit"],
                          [("a", "parcours écrit", "mise en ligne", "ouvert")])
        self.ecrire("SUJETS.md", texte.replace("parcours écrit, ", "parcours écrit,\n"))
        self.assertEqual(self.lancer(self.chemin("SUJETS.md")),
                         (0, DEBUT + "a, butoir mise en ligne\n", ""))

    def test_barre_echappee_dans_une_cellule(self):
        self.assertEqual(self.du(["ouverture"], [("a \\| b", "ouverture", "mise en ligne", "ouvert")]),
                         DEBUT + "a \\| b, butoir mise en ligne")

    def test_carte_coupee_par_une_ligne_vide_ou_un_second_tableau(self):
        debut = sujets_md(["ouverture"], [("a", "ouverture", "mise en ligne", "tranché")])
        suite = "| z | ouverture | mise en ligne | ouvert | |\n"
        entete = "| sujet | déclencheur | butoir | état | où |\n|---|---|---|---|---|\n"
        for texte in (debut + "\n" + suite, debut + "\nTexte.\n\n" + entete + suite):
            with self.subTest(texte=texte):
                self.ecrire("SUJETS.md", texte)
                self.assertEqual(self.lancer(), (0, DEBUT + "z, butoir mise en ligne\n", ""))

    def test_seuls_les_tableaux_qui_ont_les_colonnes_de_la_carte(self):
        debut = sujets_md(["ouverture"], [("besoin", "ouverture", "mise en usage", "ouvert")])
        autre = "| date | qui | quoi | pourquoi |\n|---|---|---|---|\n| 2026 | ouverture | SPEC validée | note |\n"
        exemple = "```\n| sujet | déclencheur | butoir | état |\n|---|---|---|---|\n| ex | ouverture | ouverture | ouvert |\n```\n"
        inverse = "| état | butoir | déclencheur | sujet |\n|---|---|---|---|\n| ouvert | SPEC validée | ouverture | z |\n"
        for texte, attendu in ((debut + "\n" + autre, "besoin, butoir mise en usage"),
                               (debut + "\n" + exemple.replace("```", "~~~"), "besoin, butoir mise en usage"),
                               (debut + "\n" + exemple, "besoin, butoir mise en usage"),
                               (debut + "\n" + inverse, "z, butoir SPEC validée")):
            with self.subTest(texte=texte):
                self.ecrire("SUJETS.md", texte)
                self.assertEqual(self.lancer(self.chemin("SUJETS.md"))[:2], (0, DEBUT + attendu + "\n"))

    def test_ligne_vide_de_tableau_ignoree(self):
        texte = sujets_md(["ouverture"], [("a", "ouverture", "mise en ligne", "tranché")])
        self.ecrire("SUJETS.md", texte + "| | | | | |\n")
        self.assertEqual(self.lancer(self.chemin("SUJETS.md")), (0, DEBUT + "aucun\n", ""))

    def test_bom_et_puce_etoile(self):
        texte = sujets_md(["ouverture"], [self.STABLE]).replace("- ouverture", "* ouverture")
        self.ecrire("SUJETS.md", "\ufeff" + texte)
        self.assertEqual(self.lancer(), (0, DEBUT + "stable, butoir premier fichier de code\n", ""))

    def test_ligne_incomplete_signalee(self):
        self.ecrire("SUJETS.md", sujets_md(["ouverture"], [self.STABLE]) + "| faute | ouverture |\n")
        code, sortie, erreur = self.lancer(self.chemin("SUJETS.md"))
        self.assertEqual((code, sortie), (0, DEBUT + "stable, butoir premier fichier de code\n"))
        self.assertEqual(len(erreur.splitlines()), 1)
        self.assertIn("faute", erreur)


class Controle(Projet):
    """Critères 21 : --controle PASSATION.md."""

    JUSTE = ("Prochain sujet dû : méthode revue avant le parallèle, "
             "butoir premières sessions parallèles")

    def setUp(self):
        super().setUp()
        self.ecrire("SUJETS.md", sujets_md(ATTEINTS_REELS, LIGNES_REELLES))

    def controle(self, passation=None):
        if passation is not None:
            self.ecrire("PASSATION.md", passation)
        return self.lancer(self.chemin("SUJETS.md"), "--controle", self.chemin("PASSATION.md"))

    def assertRien(self, passation=None):
        code, sortie, _ = self.controle(passation)
        self.assertEqual((code, sortie), (0, ""))

    def test_passation_absente(self):
        self.assertRien()

    def test_ligne_absente(self):
        self.assertRien("# Passation\n\nRien sur les sujets.\n")

    def test_ligne_juste(self):
        self.assertRien("# Passation\n\nModèle vibe-coding 4.8\n\n%s\n\n## Fait\n- rien\n" % self.JUSTE)

    def test_ligne_juste_aux_parentheses_au_point_et_a_la_casse_pres(self):
        nfd = unicodedata.normalize("NFD", "méthode revue")
        variantes = [
            self.JUSTE + ".",
            self.JUSTE.replace("parallèle,", "parallèle (vérification, crochets),") + ".",
            self.JUSTE.replace("méthode revue", nfd),
            self.JUSTE.replace("méthode revue avant le parallèle", "MÉTHODE REVUE avant le Parallèle"),
            self.JUSTE.replace("butoir premières", "butoir *premières").replace("parallèles", "parallèles*"),
        ]
        for ligne in variantes:
            with self.subTest(ligne=ligne):
                self.assertRien("# Passation\n\n%s\n" % ligne)

    def test_ligne_fausse_code_1_et_une_phrase_avec_les_deux_textes(self):
        code, sortie, _ = self.controle("# Passation\n\nProchain sujet dû : besoin, butoir SPEC validée\n")
        self.assertEqual(code, 1)
        self.assertIn("besoin", sortie)
        self.assertIn("méthode revue avant le parallèle", sortie)
        self.assertEqual(len(sortie.strip().splitlines()), 1, sortie)

    def test_la_ligne_se_reconnait_quelle_que_soit_sa_mise_en_forme(self):
        formes = ("**Prochain sujet dû** : %s", "**Prochain sujet dû :** %s", "## Prochain sujet dû : %s",
                  "> prochain sujet dû : %s", "- Prochain sujet dû : %s", "\ufeffProchain sujet dû : %s",
                  unicodedata.normalize("NFD", "Prochain sujet dû") + "\u00a0: %s")
        for forme in formes:
            with self.subTest(forme=forme):
                self.assertRien(forme % self.JUSTE[len(DEBUT):] + "\n")
                self.assertEqual(self.controle(forme % "besoin, butoir SPEC validée" + "\n")[0], 1)

    def test_soulignes_et_bloc_tilde(self):
        self.assertEqual(self.controle("__Prochain sujet dû__ : besoin, butoir SPEC validée\n")[0], 1)
        self.assertRien("%s\n\n~~~\nProchain sujet dû : besoin, butoir SPEC validée\n~~~\n" % self.JUSTE)

    def test_ligne_aucun_alors_qu_un_sujet_est_du(self):
        code, sortie, _ = self.controle("Prochain sujet dû : aucun\n")
        self.assertEqual(code, 1)
        self.assertIn("méthode revue avant le parallèle", sortie)

    def test_deux_lignes_hors_bloc_de_code_code_1(self):
        for passation in ("%s\n\nTexte.\n\nProchain sujet dû : besoin, butoir SPEC validée\n" % self.JUSTE,
                          "%s\n\n%s\n" % (self.JUSTE, self.JUSTE)):
            with self.subTest(passation=passation):
                code, sortie, _ = self.controle(passation)
                self.assertEqual(code, 1)
                self.assertTrue(sortie.strip())

    def test_ligne_dans_un_bloc_de_code_ne_compte_pas(self):
        self.assertRien("%s\n\n```\nProchain sujet dû : besoin, butoir SPEC validée\n```\n" % self.JUSTE)
        self.assertRien("```\nProchain sujet dû : besoin, butoir SPEC validée\n```\n")

    def test_controle_sans_fichier_code_2(self):
        self.assertEqual(self.lancer(self.chemin("SUJETS.md"), "--controle")[:2], (2, ""))


if __name__ == "__main__":
    unittest.main()
