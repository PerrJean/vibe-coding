"""Bords de global/regles_poste.py, trouvés en cassant le code (registre/0083).

Lancement : python -m unittest outils/test_regles_poste_bords.py. Fixtures et dossiers jetables de
test_regles_poste.py : jamais ~/.claude.
"""
import contextlib
import io
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_regles_poste as t  # noqa: E402  (module entier : ses cas ne se rejouent pas ici)


def textes(source):
    return [texte for _, texte in t.rp.lire_regles(source)]


class Lecture(unittest.TestCase):
    def test_puce_vide_sans_regle(self):
        self.assertEqual(textes("- \n- alpha\n-  \n"), ["alpha"])

    def test_tabulation_apres_la_puce(self):
        self.assertEqual(textes("-\talpha\n"), ["alpha"])

    def test_retour_chariot_seul(self):
        self.assertEqual(textes("- alpha\r- bravo\r"), ["alpha", "bravo"])

    def test_cloture_plus_courte_ne_ferme_pas(self):
        self.assertEqual(textes("````\n```\n- faux\n````\n- vrai\n"), ["vrai"])

    def test_cloture_suivie_d_un_texte_ne_ferme_pas(self):
        self.assertEqual(textes("```\n```python\n- faux\n```\n- vrai\n"), ["vrai"])

    def test_bloc_en_retrait_garde_dans_la_regle(self):
        source = "- alpha\n  ```\n\n  code\n  ```\n  fin\n- bravo\n"
        self.assertEqual(textes(source), ["alpha ``` code ``` fin", "bravo"])

    def test_bloc_en_retrait_non_ferme_finit_avec_la_regle(self):
        self.assertEqual(textes("- alpha\n  ```\n  code\n- bravo\n"), ["alpha ``` code", "bravo"])

    def test_bloc_en_retrait_hors_regle_attend_sa_cloture(self):
        self.assertEqual(textes("prose\n  ```\ncode\n- faux\n  ```\n- vrai\n"), ["vrai"])

    def test_commentaire_en_retrait_retire_sans_fermer(self):
        source = "- alpha\n  <!-- note -->\n  <!--\nautre\n  -->\n  suite\n"
        self.assertEqual(textes(source), ["alpha suite"])

    def test_mot_sans_espace_coupe_a_50(self):
        self.assertEqual(t.rp.debut("x" * 60), "x" * 50 + "…")


class Poste(t.Jetable):
    def test_claude_md_vide_regles_absentes(self):
        self.claude("")
        self.assertEqual(self.premiere(), t.comptes(0, 0, 0, 3))

    def test_claude_md_est_un_dossier(self):
        (self.poste / "CLAUDE.md").unlink()
        (self.poste / "CLAUDE.md").mkdir()
        self.assertIn("illisible", self.refuse())

    def test_modele_absent(self):
        (self.depot / "CLAUDE.md").unlink()
        self.refuse()
        self.erreur_signal()

    def test_variable_vide_vaut_absente(self):
        self.claude(t.sans(t.COMMIT), self.maison / ".claude")
        env = dict(self.env(), CLAUDE_CONFIG_DIR="")
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertEqual(t.rp.poste_par_defaut(), self.maison / ".claude")

    def test_deux_absentes_d_une_section_toutes_listees(self):
        self.claude(t.sans(t.COMMIT, t.REFUS))
        sortie = self.etat()
        self.assertIn(t.COMMIT, sortie)
        self.assertIn(t.REFUS, sortie)

    def test_dossier_du_poste_en_texte(self):
        self.claude(t.sans(t.REFUS))
        self.assertEqual(self.ligne_signal(str(self.poste)), t.signal(("Git", t.REFUS)))

    def test_commandes_poste_relatif_rendu_absolu_entre_guillemets(self):
        with mock.patch.dict(os.environ, self.env(), clear=True):
            lignes = t.rp.commandes(Path("autre poste"))
        attendu = f'--poste "{os.path.abspath("autre poste")}" '
        self.assertIn(attendu + "--reportee", lignes[2])
        self.assertIn(attendu + "--ecartee", lignes[3])

    @unittest.skipUnless(os.name == "nt", "casse des chemins ignorée sous Windows seulement")
    def test_poste_par_defaut_ecrit_en_majuscules(self):
        self.claude(t.sans(t.COMMIT))
        self.assertNotIn("--poste", self.etat("--poste", str(self.poste).upper()))


class Notes(t.Jetable):
    def setUp(self):
        super().setUp()
        self.claude(t.sans(t.COMMIT, t.CHIFFRE))

    def ecrire(self, contenu):
        (self.poste / t.FICHIER).write_bytes(contenu)

    def test_bom_admis(self):
        self.ecrire(b'\xef\xbb\xbf{"regles": {}}')
        self.assertEqual(self.premiere(), t.comptes(1, 0, 0, 2))

    def test_etat_seul_exige(self):
        self.ecrire(json.dumps({"regles": {self.empreinte(t.COMMIT): {"etat": "écartée"}}})
                    .encode("utf-8"))
        self.assertEqual(self.premiere(), t.comptes(1, 0, 1, 1))

    def test_etat_inconnu_ou_json_trop_profond_refuse(self):
        for contenu in (b'{"regles": {"a": {}}}', b'{"regles": {"a": {"etat": "vue"}}}',
                        b"[" * 100000):
            with self.subTest(debut=contenu[:30]):
                self.ecrire(contenu)
                self.assertIn(t.FICHIER, self.refuse())

    def test_presente_et_notee_compte_presente(self):
        self.etat("--ecartee", self.ident(t.REFUS))  # présente : le tri reste admis
        self.assertEqual(self.premiere(), t.comptes(1, 0, 0, 2))

    def test_identifiant_de_5_caracteres_refuse_majuscules_admises(self):
        self.refuse("--reportee", self.empreinte(t.COMMIT)[:5])
        self.etat("--reportee", self.ident(t.COMMIT).upper())
        self.assertEqual(list(self.notes()), [self.empreinte(t.COMMIT)])

    def test_option_repetee_cumule(self):
        self.etat("--reportee", self.ident(t.COMMIT), "--reportee", self.ident(t.CHIFFRE))
        self.assertEqual(len(self.notes()), 2)

    def test_ecriture_interrompue_ne_laisse_rien(self):
        avant = sorted(p.name for p in self.poste.iterdir())
        module = t.charger(self.depot / t.SCRIPT.name)
        with mock.patch.dict(os.environ, self.env(), clear=True), \
                mock.patch("os.replace", side_effect=OSError("essai")), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(module.principal(["--ecartee", self.ident(t.COMMIT)]), 2)
        self.assertEqual(sorted(p.name for p in self.poste.iterdir()), avant)

    def test_temporaire_dans_le_dossier_du_poste(self):
        """Ailleurs, il pourrait être sur un autre volume, et le remplacement échouerait."""
        module = t.charger(self.depot / t.SCRIPT.name)
        with mock.patch.dict(os.environ, self.env(), clear=True), \
                mock.patch("os.replace", side_effect=OSError("essai")) as remplacer, \
                contextlib.redirect_stderr(io.StringIO()):
            module.principal(["--ecartee", self.ident(t.COMMIT)])
        self.assertEqual(Path(remplacer.call_args[0][0]).parent, self.poste)

    def test_erreurs_en_utf8_et_raison_juste(self):
        self.modele("## S\n" + "".join(f"- règle numéro {i}\n" for i in range(20000)))
        vues, double = set(), None
        for _, regle in t.rp.lire_regles((self.depot / "CLAUDE.md").read_text(encoding="utf-8")):
            court = t.rp.empreinte(regle)[:6]
            double = double or (court if court in vues else None)
            vues.add(court)
        inconnu = next(f"{i:06x}" for i in range(16 ** 6) if f"{i:06x}" not in vues)
        for identifiant, raison in ((double, "ambigu"), (inconnu, "inconnu")):
            r = subprocess.run([sys.executable, "-B", str(self.depot / t.SCRIPT.name),
                                "--ecartee", identifiant], capture_output=True, env=self.env())
            self.assertIn(f"Règles communes : identifiant {raison}", r.stderr.decode("utf-8"))


@unittest.skipUnless(os.name == "nt", "installer.ps1 : Windows seulement")
class Installateur(t.Jetable):
    def test_ps1_dossier_avec_espace_et_barre_finale(self):
        """En simulation : rien n'est posé. La suite de l'installateur n'est pas jugée ici."""
        poste = self.racine / "poste avec espace"
        self.claude("# Vide\n", poste)
        script = str(t.RACINE / "global" / "installer.ps1").replace("'", "''")
        destination = (str(poste) + "\\").replace("'", "''")
        commande = ("[Console]::OutputEncoding = [Text.Encoding]::UTF8; "
                    f"& '{script}' -Destination '{destination}' -Simulation")
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                            "-Command", commande], capture_output=True, env=self.env(False),
                           timeout=60)
        sortie = r.stdout.decode("utf-8", "replace")
        self.assertIn("Règles communes : 0 présente(s)", sortie)
        self.assertIn(f'poste avec espace" --reportee', sortie)
        self.assertEqual([p.name for p in poste.iterdir()], ["CLAUDE.md"])


if __name__ == "__main__":
    unittest.main()
