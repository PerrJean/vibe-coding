"""Tests du signal au démarrage de global/hooks/maj-main.py (registre/0052, B1, B5, B7 à B10 ;
registre/0083, C6).

Lancement : python -m unittest outils/test_maj_main.py. Le hook se lance en sous-processus depuis
un dépôt du modèle jetable qui en porte une copie, avec outils/*.py hors tests, un guide et un
CHANGELOG de fixture ; projets jetables ; HOME, USERPROFILE et CLAUDE_CONFIG_DIR sur des dossiers
jetables. Jamais ce dépôt ni ~/.claude. Un « espion » remplace au besoin signal_demarrage.py : il note ses arguments
et le drapeau -B dans un fichier, puis imprime une ligne.
"""
import ast
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_migrations as tm  # noqa: E402

HOOK = Path("global") / "hooks" / "maj-main.py"
SIGNAL = Path("outils") / "signal_demarrage.py"
B1 = tm.ligne("projet en 4.6, modèle en 4.7", "1 action de migration non notée (M48-1)")
DELAI = "vibe-coding : signal non calculé (délai)."
IMPOSSIBLE = "vibe-coding : signal impossible ("
RETIREES = ("PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX", "PYTHONIOENCODING", "PYTHONUTF8",
            "MAJ_MAIN_DELAI_TOTAL")


def meme(a, b):
    norme = lambda p: os.path.normcase(os.path.realpath(p))  # noqa: E731
    return norme(a) == norme(b)


def caches(*dossiers):
    return [str(p) for d in dossiers for p in Path(d).rglob("__pycache__")]


class Hook(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.racine = Path(self._tmp.name)
        self.maison = self.racine / "maison"
        self.maison.mkdir()
        self.modele = tm.batir_modele(self.racine)
        self.marque = self.racine / "espion.json"

    def tearDown(self):
        self._tmp.cleanup()

    def lancer(self, cwd, **env_en_plus):
        """Le hook, cwd de session donné ; rend (code, lignes du contexte, lignes d'écran)."""
        env = {k: v for k, v in tm.ENV_GIT.items() if k not in RETIREES}
        env.update(HOME=str(self.maison), USERPROFILE=str(self.maison),
                   CLAUDE_CONFIG_DIR=str(self.racine / "poste"))
        env.update(env_en_plus)
        entree = {"cwd": str(cwd), "hook_event_name": "SessionStart", "source": "startup"}
        debut = time.monotonic()
        r = subprocess.run([sys.executable, str(self.modele / HOOK)], capture_output=True,
                           input=json.dumps(entree).encode("utf-8"), env=env, timeout=90)
        self.duree = time.monotonic() - debut
        sortie = json.loads(r.stdout.decode("utf-8")) if r.stdout.strip() else {}
        contexte = sortie.get("hookSpecificOutput", {}).get("additionalContext", "")
        return r.returncode, contexte.splitlines(), sortie.get("systemMessage", "").splitlines()

    def espion(self, attente=0):
        """Remplace signal_demarrage.py par un script qui note son appel."""
        code = (f"import json, sys, time\ntime.sleep({attente})\n"
                f"with open({str(self.marque)!r}, 'w', encoding='utf-8') as f:\n"
                "    json.dump({'argv': sys.argv[1:], 'B': sys.flags.dont_write_bytecode}, f)\n"
                "print('vibe-coding : espion.')\n")
        (self.modele / SIGNAL).write_bytes(code.encode("utf-8"))

    def appel(self):
        return json.loads(self.marque.read_bytes()) if self.marque.exists() else None

    def signaux(self, lignes):
        return [l for l in lignes if l.startswith("vibe-coding :")]

    def projet_b1(self, nom="p"):
        return tm.batir_projet(self.racine, nom, tm.journal("4.6"))[0]

    def liste_b7(self, avec_b=True):
        """Projet A en retard de 2 commits ; B au dossier absent ; liste locale du modèle."""
        a, premier = tm.batir_projet(self.racine, "a", tm.journal("4.7"))
        tm.commit(a, {"x.md": "1\n"})
        tm.commit(a, {"x.md": "2\n"})
        projets = {"A": {"dossier": str(a), "branche": "main", "dernier_commit": premier,
                         "fichiers": {"journal": ["JOURNAL_METHODE.md"]}}}
        if avec_b:
            projets["B"] = {"dossier": str(self.racine / "absent"), "branche": "main",
                            "dernier_commit": premier, "fichiers": {"journal": ["J.md"]}}
        liste = self.modele / "outils" / "projets-lus.json"
        liste.write_bytes(json.dumps({"projets": projets}, indent=2).encode("utf-8"))
        attendu = (f"vibe-coding : projet A, 2 commits non lus depuis {premier[:7]} : "
                   "prends en compte projet A.")
        return a, liste, attendu


class SignalProjet(Hook):
    def test_b1_ligne_au_contexte_et_a_l_ecran(self):
        code, contexte, ecran = self.lancer(self.projet_b1())
        self.assertEqual(code, 0)
        self.assertEqual(self.signaux(contexte), [B1])
        self.assertEqual(self.signaux(ecran), [B1])

    def test_b1_depuis_un_worktree_du_projet(self):
        projet = self.projet_b1()
        arbre = self.racine / "p-arbre"
        tm.git(projet, "worktree", "add", "-q", "-b", "travail", str(arbre))
        (arbre / "sous").mkdir()
        self.assertEqual(self.signaux(self.lancer(arbre / "sous")[1]), [B1])

    def test_espion_appele_sur_le_dossier_principal_avec_b(self):
        projet = self.projet_b1()
        arbre = self.racine / "p-arbre"
        tm.git(projet, "worktree", "add", "-q", "-b", "travail", str(arbre))
        self.espion()
        code, contexte, _ = self.lancer(arbre)
        self.assertEqual(code, 0)
        self.assertIn("vibe-coding : espion.", contexte)
        appel = self.appel()
        self.assertIsNotNone(appel, "signal_demarrage.py non lancé")
        self.assertEqual(appel["argv"][0], "--projet")
        self.assertTrue(meme(appel["argv"][1], projet), appel)
        self.assertTrue(appel["B"], "lancé sans -B")

    def test_b5_sans_journal_rien_et_pas_de_python(self):
        projet, _ = tm.batir_projet(self.racine, "p")
        self.espion()
        code, contexte, _ = self.lancer(projet)
        self.assertEqual(code, 0)
        self.assertEqual(self.signaux(contexte), [])
        self.assertIsNone(self.appel())


class SignalModele(Hook):
    def test_b7_retard_et_projet_illisible(self):
        _, _, attendu = self.liste_b7()
        code, contexte, ecran = self.lancer(self.modele)
        self.assertEqual(code, 0)
        signaux = self.signaux(contexte)
        self.assertEqual(len(signaux), 2, signaux)
        self.assertEqual(signaux[0], attendu)
        self.assertTrue(signaux[1].startswith("vibe-coding : projet B illisible ("), signaux)
        self.assertEqual(self.signaux(ecran), signaux)

    def test_b7_depuis_un_worktree_du_modele(self):
        _, _, attendu = self.liste_b7(avec_b=False)
        arbre = self.racine / "modele-arbre"
        tm.git(self.modele, "worktree", "add", "-q", "-b", "chantier", str(arbre))
        self.assertEqual(self.signaux(self.lancer(arbre)[1]), [attendu])

    def test_b7_a_jour_rien(self):
        a, liste, _ = self.liste_b7(avec_b=False)
        projets = json.loads(liste.read_bytes())
        projets["projets"]["A"]["dernier_commit"] = tm.git(a, "rev-parse", "HEAD")
        liste.write_bytes(json.dumps(projets).encode("utf-8"))
        code, contexte, _ = self.lancer(self.modele)
        self.assertEqual((code, self.signaux(contexte)), (0, []))

    def test_b7_liste_absente_rien(self):
        code, contexte, _ = self.lancer(self.modele)
        self.assertEqual((code, self.signaux(contexte)), (0, []))

    def test_espion_non_lus_avec_b(self):
        self.espion()
        self.lancer(self.modele)
        appel = self.appel()
        self.assertIsNotNone(appel, "signal_demarrage.py non lancé")
        self.assertEqual(appel["argv"], ["--non-lus"])
        self.assertTrue(appel["B"], "lancé sans -B")


class Gardes(Hook):
    def test_b8_rien_n_est_modifie(self):
        a, liste, attendu = self.liste_b7()
        projet = self.projet_b1()
        avant = [tm.empreinte(d) for d in (self.modele, a, projet)] + [liste.read_bytes()]
        signaux = self.signaux(self.lancer(self.modele)[1]) + \
            self.signaux(self.lancer(projet)[1])
        apres = [tm.empreinte(d) for d in (self.modele, a, projet)] + [liste.read_bytes()]
        self.assertIn(attendu, signaux)
        self.assertIn(B1, signaux)
        self.assertEqual(apres, avant)
        self.assertEqual(caches(self.modele, a, projet), [])

    def test_b9_signal_absent(self):
        (self.modele / SIGNAL).unlink()
        code, contexte, ecran = self.lancer(self.projet_b1())
        self.assertEqual(code, 0)
        self.assertTrue(any(l.startswith(IMPOSSIBLE) for l in contexte), contexte)
        self.assertTrue(any(l.startswith(IMPOSSIBLE) for l in ecran), ecran)

    def test_b9_signal_en_erreur(self):
        (self.modele / SIGNAL).write_bytes(b"def (\n")
        code, contexte, _ = self.lancer(self.projet_b1())
        self.assertEqual(code, 0)
        self.assertTrue(any(l.startswith(IMPOSSIBLE) for l in contexte), contexte)

    def test_b9_avance_rapide_malgre_signal_casse(self):
        origine = self.racine / "origine.git"
        tm.git(self.racine, "init", "-q", "--bare", "-b", "main", str(origine))
        (self.modele / SIGNAL).write_bytes(b"raise SystemExit(3)\n")
        tm.commit(self.modele, {}, "signal cassé")
        tm.git(self.modele, "remote", "add", "origin", str(origine))
        tm.git(self.modele, "push", "-q", "-u", "origin", "main")
        autre = self.racine / "autre"
        tm.git(self.racine, "clone", "-q", str(origine), str(autre))
        tete = tm.commit(autre, {"nouveau.md": "en avance\n"}, "en avance")
        tm.git(autre, "push", "-q", "origin", "main")
        code, contexte, _ = self.lancer(self.modele)
        self.assertEqual(code, 0)
        self.assertEqual(tm.git(self.modele, "rev-parse", "HEAD"), tete)
        avance = [i for i, l in enumerate(contexte) if "main avancé de 1 commit(s)" in l]
        signal = [i for i, l in enumerate(contexte) if l.startswith(IMPOSSIBLE)]
        self.assertEqual(len(avance), 1, contexte)
        self.assertEqual(len(signal), 1, contexte)
        self.assertLess(avance[0], signal[0], "le signal suit les lignes de retard")

    def test_b10_echeance_trop_courte(self):
        self.espion()
        code, contexte, ecran = self.lancer(self.projet_b1(), MAJ_MAIN_DELAI_TOTAL="5")
        self.assertEqual(code, 0)
        self.assertIn(DELAI, contexte)
        self.assertIn(DELAI, ecran)
        self.assertIsNone(self.appel(), "signal lancé avec moins de 12 s")

    def test_b10_signal_trop_lent(self):
        self.espion(attente=30)
        code, contexte, _ = self.lancer(self.projet_b1(), MAJ_MAIN_DELAI_TOTAL="15")
        self.assertEqual(code, 0)
        self.assertIn(DELAI, contexte)
        self.assertLess(self.duree, 20, "le hook attend au-delà de son échéance")

    def test_b10_enfant_tue_au_delai(self):
        debut = self.racine / "debut-espion"
        code = ("import time\n"
                f"open({str(debut)!r}, 'w').write(repr(time.time()))\n"
                "time.sleep(15)\n"
                f"open({str(self.marque)!r}, 'w').write('trop tard')\n")
        (self.modele / SIGNAL).write_bytes(code.encode("utf-8"))
        projet = self.projet_b1()
        lancement = time.time()
        retour, contexte, _ = self.lancer(projet, MAJ_MAIN_DELAI_TOTAL="15")
        self.assertEqual(retour, 0)
        self.assertIn(DELAI, contexte)
        self.assertTrue(debut.exists(), "espion non lancé")
        echeance = max(lancement + 17, float(debut.read_text()) + 16)
        while time.time() < echeance and not self.marque.exists():
            time.sleep(0.2)
        self.assertFalse(self.marque.exists(), "l'enfant survit au délai du hook")


class Isolement(Hook):
    def test_examen_ou_fetch_en_erreur_n_empeche_pas_le_signal(self):
        original = (self.modele / HOOK).read_text(encoding="utf-8")
        for i, signature in enumerate(("examiner(depot, fetch_ok)", "fetch(depot)")):
            with self.subTest(signature=signature):
                tete = f"def {signature}:\n"
                self.assertIn(tete, original)
                casse = original.replace(tete, f"{tete}    raise RuntimeError('cassé {i}')\n")
                (self.modele / HOOK).write_bytes(casse.encode("utf-8"))
                projet = self.projet_b1(f"p{i}")
                origine = self.racine / f"origine{i}.git"
                tm.git(self.racine, "init", "-q", "--bare", "-b", "main", str(origine))
                tm.git(projet, "remote", "add", "origin", str(origine))
                tm.git(projet, "push", "-q", "-u", "origin", "main")
                code, contexte, ecran = self.lancer(projet)
                self.assertEqual(code, 0)
                self.assertEqual(self.signaux(contexte), [B1])
                self.assertEqual(self.signaux(ecran), [B1])
                journal = self.maison / ".cache" / "maj-main" / "erreurs.log"
                self.assertIn(f"cassé {i}", journal.read_text(encoding="utf-8"))


class ReglesDuPoste(Hook):
    ABSENTE = ("vibe-coding : 1 règle commune absente du CLAUDE.md de ce poste "
               "(Git « Commit après chaque étape. ») : python global/regles_poste.py, "
               "dans le dépôt du modèle.")
    NON_LUES = "vibe-coding : règles communes du poste non lues ("

    def poste(self, texte="# Mes règles\n"):
        (self.racine / "poste" / "CLAUDE.md").write_bytes(texte.encode("utf-8"))

    def signaux_de(self, cwd):
        """Les signaux du contexte ; l'écran porte les mêmes."""
        code, contexte, ecran = self.lancer(cwd)
        self.assertEqual(code, 0)
        self.assertEqual(self.signaux(ecran), self.signaux(contexte))
        return self.signaux(contexte)

    def test_c6_projet_ligne_en_dernier(self):
        self.poste()
        self.assertEqual(self.signaux_de(self.projet_b1()), [B1, self.ABSENTE])

    def test_c6_modele_ligne_en_dernier(self):
        _, _, attendu = self.liste_b7(avec_b=False)
        self.poste()
        self.assertEqual(self.signaux_de(self.modele), [attendu, self.ABSENTE])
        self.assertEqual(caches(self.modele), [])

    def test_c6_rien_si_presente_ou_notee(self):
        self.poste()
        projet = self.projet_b1()
        self.assertIn(self.ABSENTE, self.signaux_de(projet))
        self.poste(tm.REGLE)
        self.assertEqual(self.signaux_de(projet), [B1])
        self.poste()
        regle = self.modele / "global" / "regles_poste.py"
        env = dict(tm.ENV_GIT, CLAUDE_CONFIG_DIR=str(self.racine / "poste"))
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import regles_poste as r; "
                "print(r.empreinte(r.lire_regles(open(sys.argv[2], encoding='utf-8').read())[0][1]))")
        ident = subprocess.run([sys.executable, "-B", "-c", code, str(regle.parent),
                                str(regle.parent / "CLAUDE.md")], capture_output=True, env=env)
        r = subprocess.run([sys.executable, "-B", str(regle), "--ecartee",
                            ident.stdout.decode().strip()[:6]], capture_output=True, env=env)
        self.assertEqual((ident.returncode, r.returncode), (0, 0), ident.stderr + r.stderr)
        self.assertEqual(self.signaux_de(projet), [B1])

    def test_c6_sans_claude_md(self):
        (self.racine / "poste" / "CLAUDE.md").unlink()
        self.assertEqual(self.signaux_de(self.projet_b1()),
                         [B1, "vibe-coding : aucun CLAUDE.md sur ce poste, lancer l'installateur."])

    def test_c6_erreur_isolee(self):
        _, _, attendu = self.liste_b7(avec_b=False)
        projet = self.projet_b1("q")
        self.poste()
        global_ = self.modele / "global"
        cas = {"json cassé": (self.racine / "poste" / "regles-communes.json", b"{"),
               "zéro règle": (global_ / "CLAUDE.md", b"## Git\nsans puce\n"),
               "script cassé": (global_ / "regles_poste.py", b"def (\n")}
        for nom, (chemin, contenu) in cas.items():
            avant = chemin.read_bytes() if chemin.exists() else None
            chemin.write_bytes(contenu)
            for cwd, premiere in ((projet, B1), (self.modele, attendu)):
                with self.subTest(cas=nom, mode=cwd.name):
                    signaux = self.signaux_de(cwd)
                    self.assertEqual(len(signaux), 2, signaux)
                    self.assertEqual(signaux[0], premiere)
                    self.assertTrue(signaux[1].startswith(self.NON_LUES), signaux)
                    self.assertTrue(signaux[1].endswith(")."), signaux)
            chemin.write_bytes(avant) if avant is not None else chemin.unlink()


class Docstrings(unittest.TestCase):
    def test_hook_sans_registre(self):
        arbre = ast.parse((tm.RACINE / HOOK).read_text(encoding="utf-8"))
        docs = [ast.get_docstring(n) or "" for n in ast.walk(arbre)
                if isinstance(n, (ast.Module, ast.FunctionDef))]
        self.assertEqual([d for d in docs if "registre/" in d], [])


if __name__ == "__main__":
    unittest.main()
