"""Aide des tests de outils/carte.py : main() appelé dans le processus, appels « git log » comptés.

Le module carte.py est chargé par son chemin, une fois, à la première demande : un module de
test qui importe cette aide s'importe sans erreur, même si les modules d'outils manquent.
"""
import contextlib
import importlib.util
import io
import subprocess
from unittest import mock

from test_carte import Base, SCRIPT

_CHARGE = {}


def carte_module():
    if "carte" not in _CHARGE:
        spec = importlib.util.spec_from_file_location("carte_sous_test", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _CHARGE["carte"] = module
    return _CHARGE["carte"]


def est_git_log(commande):
    if isinstance(commande, (list, tuple)):
        return "log" in [str(c) for c in commande]
    return isinstance(commande, str) and " log" in commande


def appeler(argv):
    """Appelle main(argv) dans le processus ; rend (code, sortie, erreur, appels git log)."""
    module = carte_module()
    vrai_run = subprocess.run
    appels = []

    def compter(*args, **kwargs):
        commande = args[0] if args else kwargs.get("args")
        if est_git_log(commande):
            appels.append(commande)
        return vrai_run(*args, **kwargs)

    sortie, erreur = io.StringIO(), io.StringIO()
    with mock.patch("subprocess.run", side_effect=compter), \
            contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(erreur):
        try:
            code = module.main([str(a) for a in argv])
        except SystemExit as fin:
            code = fin.code if isinstance(fin.code, int) else (0 if fin.code is None else 1)
    return code, sortie.getvalue(), erreur.getvalue(), len(appels)


class BaseEnProcessus(Base):
    """Base, mais carte.py tourne dans le processus du test : plus rapide qu'un sous-processus."""

    def lancer(self, *args, cwd=None, env=None):
        self.assertIsNone(cwd, "dossier courant : passer par Base.lancer")
        self.assertIsNone(env, "environnement : passer par Base.lancer")
        code, sortie, err, _ = appeler(args)
        return code, sortie, err

    def code(self, *args):
        return self.lancer(*self.options(), *args)[0]

    def verifier_code(self, attendu, *args):
        code, _, err = self.lancer(*self.options(), *args)
        self.assertEqual(code, attendu, err)
        self.assertNotIn("Traceback", err)
