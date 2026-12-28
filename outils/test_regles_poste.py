"""Tests de global/regles_poste.py (registre/0083, C1 à C6).

Lancement : python -m unittest outils/test_regles_poste.py. Le script est copié, à côté d'un
global/CLAUDE.md de fixture, dans un dépôt jetable ; il lit et note dans un poste jetable. HOME,
USERPROFILE et CLAUDE_CONFIG_DIR visent ce dossier temporaire : jamais ~/.claude. La ligne au
démarrage par le hook se teste dans outils/test_maj_main.py.
"""
import contextlib
import datetime
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

RACINE = Path(__file__).resolve().parent.parent
SCRIPT = RACINE / "global" / "regles_poste.py"

COMMIT = "Commit après chaque étape qui marche."
REFUS = "Tout refus de hook se signale → jamais contourné."
CHIFFRE = ("Tout chiffre cité sort d'une commande, jamais de compte de mémoire même quand on "
           "croit le savoir.")
CHIFFRE_COUPE = "Tout chiffre cité sort d'une commande, jamais de…"
MODELE = ("# Règles communes\n\nTexte sans puce.\n\n## Environnement\n- Système : <…>\n\n"
          f"## Git\n- {COMMIT}\n- {REFUS}\n\n## Preuve\n- {CHIFFRE}\n")
AUCUN = "vibe-coding : aucun CLAUDE.md sur ce poste, lancer l'installateur."
FICHIER = "regles-communes.json"


def charger(chemin):
    spec = importlib.util.spec_from_file_location("regles_poste_essai", chemin)
    module = importlib.util.module_from_spec(spec)
    avant, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = avant
    return module


rp = charger(SCRIPT)


def comptes(presentes, reportees, ecartees, absentes):
    return (f"Règles communes : {presentes} présente(s), {reportees} reportée(s), "
            f"{ecartees} écartée(s), {absentes} absente(s).")


def signal(*absentes):
    """La ligne attendue au démarrage pour des couples (section, texte affiché)."""
    n = len(absentes)
    mot = "règle commune absente" if n == 1 else "règles communes absentes"
    noms = " ; ".join(f"{section} « {texte} »" for section, texte in absentes)
    return (f"vibe-coding : {n} {mot} du CLAUDE.md de ce poste ({noms}) : "
            "python global/regles_poste.py, dans le dépôt du modèle.")


def sans(*regles):
    texte = MODELE
    for regle in regles:
        texte = texte.replace(f"- {regle}\n", "")
    return texte


class Lecture(unittest.TestCase):
    """C1 : ce qui est une règle."""

    def textes(self, texte, **options):
        return [t for _, t in rp.lire_regles(texte, **options)]

    def verifier(self, texte, *mots):
        """Autant de règles que de mots, chacune portant le sien, dans l'ordre."""
        lues = self.textes(texte)
        self.assertEqual(len(lues), len(mots), lues)
        for mot, lue in zip(mots, lues):
            self.assertIn(mot, lue)
        return lues

    def test_c1_trois_puces_sections_et_ordre(self):
        lues = rp.lire_regles("# Un\n- alpha\n## Deux\n* bravo\n### Sous-titre\n+ charlie\n")
        self.assertEqual([s for s, _ in lues], ["Un", "Deux", "Deux"])
        for mot, (_, texte) in zip(("alpha", "bravo", "charlie"), lues):
            self.assertIn(mot, texte)

    def test_c1_lignes_en_retrait_et_ligne_vide(self):
        lue = self.verifier("## S\n- alpha\n  suite\n\n\tencore\n  - sous-puce\n", "alpha")[0]
        for mot in ("alpha suite encore", "sous-puce"):
            self.assertIn(mot, lue)
        self.assertNotIn("\n", lue)
        self.assertNotIn("  ", lue)

    def test_c1_une_ligne_au_bord_gauche_ferme(self):
        for coupure in ("texte libre", "### titre trois", "```\ncode\n```", "<!-- note -->"):
            with self.subTest(coupure=coupure):
                lue = self.verifier(f"## S\n- alpha\n{coupure}\n  orphelin\n- bravo\n",
                                    "alpha", "bravo")[0]
                self.assertNotIn("orphelin", lue)

    def test_c1_bloc_de_code_et_commentaire_hors_regle(self):
        for cache in ("```\n- faux\n```", "~~~text\n- faux\n~~~", "<!-- - faux -->",
                      "<!--\n- faux\n\n- faux aussi\n-->"):
            with self.subTest(cache=cache):
                self.verifier(f"## S\n- alpha\n\n{cache}\n\n- bravo\n", "alpha", "bravo")

    def test_c1_texte_sans_puce_et_puce_en_retrait(self):
        self.verifier("## S\nprose\n  - en retrait\n-collé\n- alpha\n", "alpha")

    def test_c1_bom_et_crlf(self):
        texte = "## S\n- alpha\n  suite\n\n- bravo\n"
        attendu = rp.lire_regles(texte)
        self.assertEqual(len(attendu), 2, attendu)
        self.assertEqual(rp.lire_regles("\ufeff" + texte.replace("\n", "\r\n")), attendu)
        self.assertEqual(rp.lire_regles("\ufeff## S\n- alpha\n")[0][0], "S")

    def test_c1_texte_normalise_espaces_et_nfc(self):
        propre = rp.lire_regles("## S\n- étape réunie ici\n")
        decompose = unicodedata.normalize("NFD", "## S\n-   étape \t réunie\n    ici  \n")
        self.assertEqual(len(propre), 1, propre)
        self.assertEqual(rp.lire_regles(decompose)[0][1], propre[0][1])

    def test_c1_sections_exclues_sans_casse(self):
        texte = "## ENVIRONNEMENT\n- faux\n## Git\n- alpha\n"
        lues = rp.lire_regles(texte, exclues=("environnement",))
        self.assertEqual([s for s, _ in lues], ["Git"])
        self.assertEqual(len(rp.lire_regles(texte)), 2)

    def test_c1_vrai_claude_md_du_depot(self):
        texte = (RACINE / "global" / "CLAUDE.md").read_text(encoding="utf-8-sig")
        puces, section = [], None
        for ligne in texte.splitlines():
            if ligne.startswith(("# ", "## ")):
                section = ligne.lstrip("#").strip()
            elif ligne.startswith(("- ", "* ", "+ ")) and section != "Environnement":
                puces.append(section)
        self.assertTrue(puces)
        lues = rp.lire_regles(texte, exclues=("Environnement",))
        self.assertEqual([s for s, _ in lues], puces)

    def test_empreinte_sha256_du_texte(self):
        for texte in ("alpha", REFUS):
            self.assertEqual(rp.empreinte(texte), hashlib.sha256(texte.encode("utf-8")).hexdigest())


class Jetable(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.racine = Path(tmp.name)
        self.maison = self.racine / "maison"
        self.poste = self.racine / "poste"
        self.depot = self.racine / "depot" / "global"
        for d in (self.maison, self.poste, self.depot):
            d.mkdir(parents=True)
        shutil.copy2(SCRIPT, self.depot)
        self.modele(MODELE)
        self.claude(MODELE)

    def modele(self, texte):
        (self.depot / "CLAUDE.md").write_bytes(texte.encode("utf-8"))

    def claude(self, texte, dossier=None):
        (dossier or self.poste).mkdir(parents=True, exist_ok=True)
        ((dossier or self.poste) / "CLAUDE.md").write_bytes(texte.encode("utf-8"))

    def env(self, config=True):
        env = {k: v for k, v in os.environ.items()
               if k not in ("CLAUDE_CONFIG_DIR", "PYTHONIOENCODING", "PYTHONUTF8")}
        env.update(HOME=str(self.maison), USERPROFILE=str(self.maison))
        if config:
            env["CLAUDE_CONFIG_DIR"] = str(self.poste)
        return env

    def etat_claude(self):
        """Octets et date de chaque CLAUDE.md de poste : aucune commande ne les change."""
        chemins = [self.poste / "CLAUDE.md", self.maison / ".claude" / "CLAUDE.md"]
        return [(p.read_bytes(), p.stat().st_mtime_ns) if p.is_file() else None for p in chemins]

    def lancer(self, *args, config=True):
        """(code, sortie, erreurs) ; la sortie doit être en UTF-8."""
        avant = self.etat_claude()
        r = subprocess.run([sys.executable, "-B", str(self.depot / SCRIPT.name), *args],
                           capture_output=True, env=self.env(config), timeout=60)
        self.assertEqual(self.etat_claude(), avant, "CLAUDE.md du poste touché")
        erreurs = r.stderr.decode("utf-8", "replace")
        self.assertNotIn("Traceback", erreurs)
        return r.returncode, r.stdout.decode("utf-8").replace("\r\n", "\n"), erreurs

    def etat(self, *args, **options):
        code, sortie, erreurs = self.lancer(*args, **options)
        self.assertEqual(code, 0, erreurs)
        self.assertTrue(sortie.strip(), "rien d'imprimé")
        return sortie

    def premiere(self, *args, **options):
        return self.etat(*args, **options).splitlines()[0]

    def refuse(self, *args):
        code, _, erreurs = self.lancer(*args)
        self.assertEqual(code, 2, erreurs)
        self.assertTrue(erreurs.strip(), "rien sur la sortie d'erreur")
        return erreurs

    def empreinte(self, debut):
        """L'empreinte de la règle de la fixture qui commence par ce texte."""
        trouvees = [t for _, t in rp.lire_regles(MODELE, exclues=("Environnement",))
                    if t.endswith(debut)]
        self.assertEqual(len(trouvees), 1, f"règle non lue : {debut}")
        return rp.empreinte(trouvees[0])

    def ident(self, texte):
        return self.empreinte(texte)[:6]

    def notes(self):
        return json.loads((self.poste / FICHIER).read_bytes().decode("utf-8"))["regles"]

    def ligne_signal(self, *args):
        module = charger(self.depot / SCRIPT.name)
        with mock.patch.dict(os.environ, self.env(), clear=True):
            return module.ligne_signal(*args)

    def erreur_signal(self):
        module = charger(self.depot / SCRIPT.name)
        with mock.patch.dict(os.environ, self.env(), clear=True):
            with self.assertRaises(module.Erreur) as attrape:
                module.ligne_signal()
        self.assertTrue(str(attrape.exception).strip())


class Reconnaitre(Jetable):
    """C2 : présente ou absente."""

    def test_c2_presente_ailleurs_espaces_crlf_et_nfd(self):
        mots = COMMIT.split(" ")
        ailleurs = (f"# Mes règles\n- {'   '.join(mots[:2])}\n  {' '.join(mots[2:])}\n"
                    f"## Divers\n- {REFUS}\n- {CHIFFRE}\n- une règle à moi\n")
        self.claude(unicodedata.normalize("NFD", ailleurs.replace("\n", "\r\n")))
        self.assertEqual(self.premiere(), comptes(3, 0, 0, 0))

    def test_c2_un_mot_change_absente(self):
        self.claude(MODELE.replace("étape qui marche", "étape qui passe"))
        sortie = self.etat()
        self.assertEqual(sortie.splitlines()[0], comptes(2, 0, 0, 1))
        self.assertIn(COMMIT, " ".join(sortie.split()))

    def test_c2_dans_un_commentaire_ou_un_bloc_absente(self):
        for avant, apres in (("<!--\n", "-->\n"), ("```\n", "```\n")):
            with self.subTest(avant=avant):
                self.claude(sans(COMMIT) + f"{avant}- {COMMIT}\n{apres}")
                self.assertEqual(self.premiere(), comptes(2, 0, 0, 1))

    def test_c2_l_environnement_du_modele_ne_compte_pas(self):
        self.claude(MODELE.replace("Système : <…>", "Système : Linux"))
        self.assertEqual(self.premiere(), comptes(3, 0, 0, 0))


class Etat(Jetable):
    """Point 3 : ce que la commande imprime, et le dossier du poste."""

    def test_absentes_identifiant_section_texte_et_commandes(self):
        self.claude(sans(COMMIT, CHIFFRE))
        sortie = self.etat()
        plat = " ".join(sortie.split())
        self.assertEqual(sortie.splitlines()[0], comptes(1, 0, 0, 2))
        for morceau in (self.ident(COMMIT), self.ident(CHIFFRE), "Git", "Preuve", COMMIT, CHIFFRE,
                        "--reportee", "--ecartee"):
            self.assertIn(morceau, plat)
        self.assertNotIn(REFUS, plat)
        self.assertNotIn("--poste", sortie)

    def test_sans_absente_ni_commandes(self):
        sortie = self.etat()
        self.assertEqual(sortie.splitlines()[0], comptes(3, 0, 0, 0))
        self.assertNotIn("--reportee", sortie)
        self.assertNotIn("--ecartee", sortie)

    def test_commandes_avec_poste_hors_du_defaut(self):
        autre = self.racine / "autre poste"
        self.claude(sans(COMMIT), autre)
        sortie = self.etat("--poste", str(autre))
        commandes = [l for l in sortie.splitlines() if "--reportee" in l or "--ecartee" in l]
        self.assertEqual(len(commandes), 2, sortie)
        for ligne in commandes:
            self.assertIn("--poste", ligne)
            self.assertIn("autre poste", ligne)

    def test_poste_par_defaut_sans_l_option_dans_les_commandes(self):
        self.claude(sans(COMMIT))
        sortie = self.etat("--poste", str(self.poste))
        self.assertIn("--reportee", sortie)
        self.assertNotIn("--poste", sortie)

    def test_ordre_des_dossiers_poste_option_variable_maison(self):
        self.claude(sans(COMMIT, REFUS), self.maison / ".claude")
        self.claude(sans(COMMIT))
        self.claude(MODELE, self.racine / "autre")
        self.assertEqual(self.premiere(config=False), comptes(1, 0, 0, 2))
        self.assertEqual(self.premiere(), comptes(2, 0, 0, 1))
        self.assertEqual(self.premiere("--poste", str(self.racine / "autre")), comptes(3, 0, 0, 0))

    def test_sortie_utf8_sans_pythonioencoding(self):
        self.claude(sans(REFUS))
        self.assertIn("→", self.etat())


class Trier(Jetable):
    """C3 et C4 : noter, changer d'état, tout ou rien."""

    def setUp(self):
        super().setUp()
        self.claude(sans(COMMIT, CHIFFRE))

    def test_c3_notee_plus_d_alerte(self):
        self.assertEqual(self.ligne_signal(),
                         signal(("Git", COMMIT), ("Preuve", CHIFFRE_COUPE)))
        avant = datetime.date.today().isoformat()
        sortie = self.etat("--reportee", self.ident(COMMIT), "--ecartee", self.ident(CHIFFRE))
        self.assertEqual(sortie.splitlines()[0], comptes(1, 1, 1, 0))
        self.assertIsNone(self.ligne_signal())
        for texte, mot in ((COMMIT, "reportée"), (CHIFFRE, "écartée")):
            self.assertTrue(any(self.ident(texte) in l and mot in l for l in sortie.splitlines()),
                            sortie)
        self.assertNotIn(CHIFFRE, sortie, "une notée tient en une ligne courte")
        notes = self.notes()
        self.assertEqual(set(notes), {self.empreinte(COMMIT), self.empreinte(CHIFFRE)})
        note = notes[self.empreinte(COMMIT)]
        self.assertEqual((note["etat"], note["regle"].endswith(COMMIT)), ("reportée", True))
        self.assertIn(note["date"], (avant, datetime.date.today().isoformat()))
        self.assertEqual(notes[self.empreinte(CHIFFRE)]["etat"], "écartée")
        self.assertEqual(self.premiere(), comptes(1, 1, 1, 0))

    def test_c3_texte_change_dans_le_depot_revient(self):
        self.etat("--ecartee", self.ident(COMMIT), self.ident(CHIFFRE))
        self.assertIsNone(self.ligne_signal())
        self.modele(MODELE.replace("étape qui marche", "étape verte"))
        self.assertEqual(self.ligne_signal(), signal(("Git", "Commit après chaque étape verte.")))
        self.assertEqual(self.premiere(), comptes(1, 0, 1, 1))

    def test_c4_noter_de_nouveau_change_l_etat_et_garde_le_reste(self):
        self.etat("--reportee", self.ident(COMMIT))
        self.etat("--ecartee", self.ident(CHIFFRE))
        self.assertEqual(self.premiere("--ecartee", self.ident(COMMIT)), comptes(1, 0, 2, 0))
        self.assertEqual(sorted(n["etat"] for n in self.notes().values()), ["écartée", "écartée"])

    def test_c4_identifiant_plus_long_admis(self):
        self.etat("--reportee", self.empreinte(COMMIT)[:12], self.empreinte(CHIFFRE))
        self.assertEqual(set(self.notes()), {self.empreinte(COMMIT), self.empreinte(CHIFFRE)})

    def test_c4_tout_ou_rien(self):
        bon, autre = self.ident(COMMIT), self.ident(CHIFFRE)
        inconnu = "0" * 64
        cas = (("--reportee", bon, inconnu), ("--reportee", bon, "--ecartee", inconnu),
               ("--reportee", bon, "--ecartee", bon), ("--reportee", bon, autre, "--ecartee", autre))
        self.assertIn(inconnu, self.refuse("--reportee", inconnu))
        for args in cas:
            with self.subTest(args=args):
                self.refuse(*args)
                self.assertFalse((self.poste / FICHIER).exists())
        self.etat("--reportee", bon)
        avant = (self.poste / FICHIER).read_bytes()
        self.refuse("--ecartee", bon, inconnu)
        self.assertEqual((self.poste / FICHIER).read_bytes(), avant)

    def test_c4_identifiant_ambigu(self):
        texte = "## S\n" + "".join(f"- règle numéro {i}\n" for i in range(20000))
        vues, paire = {}, None
        for _, regle in rp.lire_regles(texte):
            e = rp.empreinte(regle)
            if e[:6] in vues and vues[e[:6]] != e:
                paire = (vues[e[:6]], e)
                break
            vues[e[:6]] = e
        self.assertIsNotNone(paire, "aucune paire : règles non lues")
        self.modele(texte)
        self.refuse("--reportee", paire[0][:6])
        self.assertFalse((self.poste / FICHIER).exists())
        long = len(os.path.commonprefix(paire)) + 1
        self.etat("--reportee", paire[0][:long])
        self.assertEqual(list(self.notes()), [paire[0]])

    def test_c4_ecriture_par_remplacement(self):
        self.etat("--reportee", self.ident(COMMIT))
        avant = (self.poste / FICHIER).read_bytes()
        module = charger(self.depot / SCRIPT.name)
        flux = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with mock.patch.dict(os.environ, self.env(), clear=True), \
                mock.patch("os.replace", side_effect=OSError("essai")) as remplacer, \
                contextlib.redirect_stdout(flux), contextlib.redirect_stderr(flux):
            code = module.principal(["--ecartee", self.ident(CHIFFRE)])
        self.assertTrue(remplacer.called, "écrit sans os.replace")
        self.assertEqual(code, 2)
        self.assertEqual((self.poste / FICHIER).read_bytes(), avant)


class Gardes(Jetable):
    """C4 à C6 : erreurs, fichiers jamais écrasés."""

    def test_c4_json_illisible_ou_d_une_autre_forme_jamais_ecrase(self):
        self.claude(sans(COMMIT))
        identifiant = self.ident(COMMIT)
        for contenu in (b"pas du json", b"\xff\xfe\x00", b"[]", b'{"regles": []}',
                        b'{"regles": {"abc": "x"}}'):
            with self.subTest(contenu=contenu):
                (self.poste / FICHIER).write_bytes(contenu)
                self.assertIn(FICHIER, self.refuse())
                self.refuse("--reportee", identifiant)
                self.assertEqual((self.poste / FICHIER).read_bytes(), contenu)
                self.erreur_signal()

    def test_claude_md_du_poste_absent(self):
        (self.poste / "CLAUDE.md").unlink()
        self.assertIn("lancer l'installateur", self.etat())
        self.assertEqual(self.ligne_signal(), AUCUN)
        self.refuse("--reportee", self.ident(COMMIT))
        self.assertEqual(list(self.poste.iterdir()), [], "rien ne se crée dans le poste")

    def test_claude_md_du_poste_pas_en_utf8(self):
        (self.poste / "CLAUDE.md").write_bytes("- règle\n".encode("cp1252"))
        self.assertIn("CLAUDE.md", self.refuse())
        self.erreur_signal()

    def test_zero_regle_lue_dans_le_modele(self):
        for texte in ("## Git\nsans puce\n", "## Environnement\n- Système : <…>\n", ""):
            with self.subTest(texte=texte):
                self.modele(texte)
                self.refuse()
                self.erreur_signal()


class Signal(Jetable):
    """C6 : la fonction ligne_signal ; les fichiers du poste restent tels quels."""

    def test_c6_une_absente(self):
        self.claude(sans(COMMIT))
        avant = self.etat_claude()
        self.assertEqual(self.ligne_signal(), signal(("Git", COMMIT)))
        self.assertEqual(self.etat_claude(), avant)

    def test_c6_toutes_nommees_dans_l_ordre(self):
        self.claude("# Vide\n")
        self.assertEqual(self.ligne_signal(), signal(
            ("Git", COMMIT), ("Git", REFUS), ("Preuve", CHIFFRE_COUPE)))

    def test_c6_coupe_a_50_caracteres_entre_deux_mots(self):
        juste = "abcd " * 9 + "fghij"  # 50 caractères : entier
        long = "abcd " * 9 + "fghijk fin"  # le dernier mot dépasse : retiré
        self.modele(f"## S\n- {juste}\n- {long}\n")
        self.claude("# Vide\n")
        self.assertEqual(self.ligne_signal(),
                         signal(("S", juste), ("S", ("abcd " * 9).strip() + "…")))

    def test_c6_dossier_du_poste_donne(self):
        self.claude(sans(REFUS), self.racine / "autre")
        self.assertEqual(self.ligne_signal(self.racine / "autre"), signal(("Git", REFUS)))


if __name__ == "__main__":
    unittest.main()
