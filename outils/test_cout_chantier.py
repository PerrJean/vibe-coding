"""Tests de modele/outils/cout_chantier.py (registre/0034, critères 1 à 9).

Lancement : python -m unittest outils/test_cout_chantier.py. Données fabriquées dans un dossier
temporaire ; HOME et USERPROFILE sur un faux dossier personnel : aucun test ne lit ~/.claude.
Ligne de sortie trouvée par son premier mot ; on y lit milliers, (nombre exact) ou pourcentage %.
"""
import ast
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

OUTIL = Path(__file__).resolve().parent.parent / "modele" / "outils" / "cout_chantier.py"
BRANCHE = "chantier/0001"
REVUE = "Revue neuve du chantier, étape 6"
ROLES = ("session", "spec", "tests", "code", "revue", "corrections", "autre")
USAGE = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
NUMEROS = itertools.count(1)
MAISON = {}

def t(heure, jour="2026-03-01"):  # instant ISO UTC, « 10:00 » ou « 10:00:02 »
    return "%sT%s%sZ" % (jour, heure, ":00" if heure.count(":") == 1 else "")

def rep(mid, ts, e=0, cc=0, cl=0, so=0, texte=None, uuid=None, branche=BRANCHE, rendu=None):
    """Ligne assistant : bloc text, sinon rendu SubagentHandback, sinon tool_use seul."""
    bloc = ({"type": "text", "text": texte} if texte is not None else
            {"type": "tool_use", "name": "Read"} if rendu is None else
            {"type": "tool_use", "name": "SubagentHandback", "input": {"message": rendu}})
    message = {"role": "assistant", "content": [bloc], "usage": dict(zip(USAGE, (e, cc, cl, so)))}
    if mid:
        message["id"] = mid
    objet = {"type": "assistant", "uuid": uuid or "u%d" % next(NUMEROS), "gitBranch": branche,
             "message": message}
    if ts:
        objet["timestamp"] = t(ts) if len(ts) <= 8 else ts
    return objet

def user(ts, branche=BRANCHE, contenu="Suite du chantier."):
    return {"type": "user", "timestamp": ts, "uuid": "u%d" % next(NUMEROS), "gitBranch": branche,
            "message": {"role": "user", "content": contenu}}

RELANCES = {"user": "Suite du chantier.", "relance": [{"type": "text", "text": "Relance."}],
            "outil": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}]}

def tours(*pas, n=100):
    """Réponses de n tokens : « HH:MM texte » (bloc text), « HH:MM >texte » (SubagentHandback),
    « HH:MM » (tool_use seul) ; lignes user : « HH:MM user », « relance », « outil » (RELANCES)."""
    lignes = []
    for p in pas:
        heure, _, reste = p.partition(" ")
        if reste in RELANCES:
            lignes.append(user(t(heure), contenu=RELANCES[reste]))
        else:
            rendu = reste[1:] if reste.startswith(">") else None
            texte = reste if reste and rendu is None else None
            lignes.append(rep("a%d" % next(NUMEROS), heure, n, texte=texte, rendu=rendu))
    return lignes

def ecrire(chemin, contenu):
    """Écrit un texte, ou une liste de lignes JSONL (objet ou chaîne brute)."""
    if not isinstance(contenu, str):
        contenu = "".join((l if isinstance(l, str) else json.dumps(l, ensure_ascii=False)) + "\n"
                          for l in contenu)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(str(chemin), "w", encoding="utf-8", newline="\n") as f:
        f.write(contenu)

def sous_agent(session, nom, lignes, description=None, meta=True):
    dossier = session.with_suffix("") / "subagents"
    ecrire(dossier / ("agent-%s.jsonl" % nom), lignes)
    if meta:
        contenu = {"agentType": "general-purpose"}
        if description is not None:
            contenu["description"] = description
        ecrire(dossier / ("agent-%s.meta.json" % nom), json.dumps(contenu, ensure_ascii=False))

def setUpModule():
    MAISON["tmp"] = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(MAISON["tmp"].cleanup)
    ecrire(Path(MAISON["tmp"].name) / ".claude" / "projects" / "proj" / "defaut.jsonl",
           [rep("h1", "09:00", 4200, texte="Fait.", branche="chantier/0042")])

def lancer(*args, amorce=None):
    """L'outil en `python -I`, ou `python -I -c amorce args` ; code, sortie et erreur lues en UTF-8."""
    env = dict(os.environ, HOME=MAISON["tmp"].name, USERPROFILE=MAISON["tmp"].name)
    tete = ["-c", amorce] if amorce else [str(OUTIL)]
    r = subprocess.run([sys.executable, "-I"] + tete + [str(a) for a in args],
                       capture_output=True, env=env, timeout=30)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")

def rang(sortie, mot):
    """Rang de la première ligne dont le premier mot est `mot`, sinon -1."""
    mots = [re.match(r"\W*(\w*)", l).group(1).lower() for l in sortie.splitlines()]
    return mots.index(mot) if mot in mots else -1

def ligne(sortie, mot):
    i = rang(sortie, mot)
    return sortie.splitlines()[i] if i >= 0 else ""

def ligne_avec(sortie, texte):
    return next((l for l in sortie.splitlines() if texte in l), "")

def principal(racine):
    """Une session, dix sous-agents. Total 15695 : session 4070, spec 2000, tests 1500,
    code 6000, revue 700, corrections 1300, autre 125. Cache 69000. Coupure 11:00 (agent-04)."""
    s = racine / "proj" / "sess1.jsonl"
    ecrire(s, [user(t("10:00")),
               rep("m-s1", "10:00", 1000, 2000, 5000, 100, "Je lance la spec."),
               rep("m-s1", "10:00:02", 1000, 1500, 5000, 300),
               "{ligne illisible",
               rep("m-s2", "10:30", 10, 0, 20000, 500, "Suite."),
               rep(None, "12:00", 7, 0, 0, 3, uuid="u-sans-id"),
               user(t("13:30")),
               rep("m-s4", "14:00", 200, 0, 1000, 50, "Prêt.")])
    a1 = rep("m-a1", "10:05", 400, 600, 3000, 1000, "Spec écrite.")
    sous_agent(s, "01", [a1], "SPÉCIFICATION DU CHANTIER")
    sous_agent(s, "02", [rep("m-a2", "10:10", 300, 0, 0, 1200, "Écrits.")], "Écrire les tests d'abord")
    sous_agent(s, "03", [rep("m-a3", "10:20", 1000, 2000, 40000, 3000, "Écrit.")], "Coder selon la spec")
    sous_agent(s, "04", [rep("m-a4a", "10:40", 100, 0, 0, 100, "Je relis."),
                         rep("m-a4b", "11:00", 100, 0, 0, 300, "Verdict : NE PASSE PAS.")], REVUE)
    sous_agent(s, "05", [rep("m-s2", "10:30", 10, 0, 20000, 500, "Suite."),
                         rep("m-a5", "11:30", 500, 0, 0, 500, "Corrigé.")], "Corriger selon la revue")
    sous_agent(s, "06", [dict(a1, uuid="u-copie-a1"),
                         rep("m-a6", "13:00", 50, 0, 0, 50, "Verdict : PASSE.")], "Relecture finale")
    sous_agent(s, "07", [rep("m-a7", "12:30", 100, 100, 0, 100, "Fait.")], "Code du point 2")
    sous_agent(s, "08", [rep("m-a8", "10:15", 20, 0, 0, 20, "Vu.")], meta=False)
    sous_agent(s, "09", [rep("m-a9", "10:16", 30, 0, 0, 30, "Vu.")])
    sous_agent(s, "10", [rep("m-a10", "10:17", 10, 0, 0, 15, "Vu.")], "Inventaire contesté")
    return s

class Aide(unittest.TestCase):
    def setUp(self):
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.tmp = Path(dossier.name)

    def chiffres(self, sortie, mot, milliers=None, exact=None):
        l = ligne(sortie, mot)
        self.assertTrue(l, "aucune ligne « %s » dans la sortie :\n%s" % (mot, sortie))
        if milliers is not None:
            self.assertRegex(l, r"(?<![\d(,.])%d(?![\d,.])" % milliers)
        if exact is not None:
            self.assertRegex(l, r"\(\s*%d(?!\d)" % exact)
        return l

    def pourcent(self, l, p):
        self.assertRegex(l, r"(?<![\d,.])%d\s?%%" % p)

    def absents(self, sortie, *mots):
        self.assertEqual([m for m in mots if ligne(sortie, m)], [], "lignes inattendues :\n" + sortie)

    def fichiers(self, sortie, *nombres):
        """Sessions, sous-agents, et lignes illisibles si donné."""
        l = self.chiffres(sortie, "fichiers")
        for n, forme in zip(nombres, (r"sessions?\b", r"sous-agents?\b", r"lignes?\s+illisibles?")):
            self.assertRegex(l, r"(?<!\d)%d\s+%s" % (n, forme))

    def ok(self, *args, **options):
        code, sortie, erreur = lancer(*args, **options)
        self.assertEqual(code, 0, erreur)
        return sortie

    def refus(self, *args):
        code, sortie, erreur = lancer(*args)
        self.assertEqual(code, 2, "code %d pour %s" % (code, args))
        self.assertTrue((sortie + erreur).strip(), "code 2 sans message pour %s" % (args,))
        return sortie + erreur

    def relever(self, agents=(), session=None):
        """Session (1000 tokens à 09:00 par défaut), sous-agents agent-NN (description, lignes)."""
        s = self.tmp / ("p%d" % next(NUMEROS)) / "r.jsonl"
        ecrire(s, tours("09:00", n=1000) if session is None else session)
        for i, (description, lignes) in enumerate(agents):
            sous_agent(s, "%02d" % i, lignes, description, meta=description is not None)
        return self.ok(s)

    def ordre(self, sortie, mots):
        rangs = [rang(sortie, m) for m in mots]
        self.assertTrue(-1 not in rangs and rangs == sorted(rangs), sortie)

    def coupure(self, sortie, part, nom, heure):
        l = self.chiffres(sortie, "reprise")
        self.pourcent(l, part)
        self.assertTrue(nom in l and heure in l, "attendu %s à %s :\n%s" % (nom, heure, sortie))

class Principal(Aide):
    @classmethod
    def setUpClass(cls):
        dossier = tempfile.TemporaryDirectory()
        cls.addClassCleanup(dossier.cleanup)
        cls.session = principal(Path(dossier.name))
        cls.sous = cls.session.with_suffix("") / "subagents"
        cls.code, cls.sortie, cls.erreur = lancer(cls.session)

    def test_c1_total_et_fichiers_lus(self):
        self.assertEqual(self.code, 0, self.erreur)
        self.chiffres(self.sortie, "total", 16, 15695)
        self.fichiers(self.sortie, 1, 10, 1)

    def test_c1_fichier_lu_une_seule_fois_et_sous_agent_donne_seul(self):
        detour = self.session.parent / "sess1" / ".." / "sess1.jsonl"
        sortie = self.ok(self.session, detour, self.sous / "agent-03.jsonl", self.sous / "agent-05.jsonl")
        self.chiffres(sortie, "total", 16, 15695)
        self.fichiers(sortie, 1, 10, 1)
        _, sortie, _ = lancer(self.sous / "agent-03.jsonl")
        self.chiffres(sortie, "total", 6, 6000)
        self.chiffres(sortie, "code", 6, 6000)
        self.absents(sortie, "session")
        self.fichiers(sortie, 0, 1)

    def test_c2_cache_a_part_et_contexte_le_plus_long(self):
        self.chiffres(self.sortie, "cache", 69, 69000)
        self.assertIn("Coder selon la spec", self.chiffres(self.sortie, "contexte", 43))

    def test_c3_roles_leur_ordre_et_leur_somme(self):
        attendus = {"session": (4, 4070), "spec": (2, 2000), "tests": (2, 1500), "code": (6, 6000),
                    "revue": (1, 700), "corrections": (1, 1300), "autre": (0, 125)}
        for role, (k, n) in attendus.items():
            with self.subTest(role=role):
                self.chiffres(self.sortie, role, k, n)
        self.ordre(self.sortie, ROLES)
        trouves = [re.search(r"\(\s*(\d+)", ligne(self.sortie, r)) for r in ROLES]
        self.assertEqual(sum(int(m.group(1)) for m in trouves if m), 15695, self.sortie)

    def test_c4_reprise_apres_la_premiere_revue_ne_passe_pas(self):
        self.coupure(self.sortie, 11, REVUE, "11:00")

    def test_c4_reprise_forcee_et_reclassement_en_corrections(self):
        _, sortie, _ = lancer("--reprise-depuis", "2026-03-01T12:00:00Z", self.session)
        l = self.chiffres(sortie, "reprise")
        self.pourcent(l, 4)
        self.assertTrue("forcée" in l or "--reprise-depuis" in l, l)
        self.chiffres(sortie, "corrections", 1, 1300)
        _, sortie, _ = lancer("--reprise-depuis", "2026-03-01T10:12:00Z", self.session)
        self.pourcent(self.chiffres(sortie, "reprise"), 57)
        self.chiffres(sortie, "corrections", 7, 7300)
        self.chiffres(sortie, "tests", 2, 1500)
        self.absents(sortie, "code")

    def test_c5_bornes_en_instants_avec_decalage(self):
        _, sortie, _ = lancer("--depuis", "2026-03-01T10:50:00Z",
                              "--jusqua", "2026-03-01T13:45:00+01:00", self.session)
        self.chiffres(sortie, "total", 2, 1710)
        self.chiffres(sortie, "cache", 0, 0)
        for role, n in (("session", 10), ("revue", 400), ("corrections", 1300)):
            self.chiffres(sortie, role, exact=n)
        self.absents(sortie, "spec", "tests", "code", "autre")
        self.pourcent(self.chiffres(sortie, "reprise"), 77)
        self.assertRegex(self.chiffres(sortie, "période"), "11:00.*12:30")

    def test_c8_ordre_des_lignes_et_periode(self):
        self.ordre(self.sortie, "fichiers période total cache contexte session reprise".split())
        self.assertRegex(ligne(self.sortie, "période"), "10:00.*14:00")

    def test_c8_sortie_utf8_meme_sur_un_flux_ascii(self):
        """Sortie standard remplacée par un flux ASCII dans le processus même (`-I` ignore
        PYTHONIOENCODING) : sans son propre réglage, l'outil échoue sur la description accentuée."""
        amorce = ("import io, runpy, sys; sys.stdout = io.TextIOWrapper(sys.stdout.buffer, "
                  "encoding='ascii'); sys.argv = sys.argv[1:]; "
                  "runpy.run_path(sys.argv[0], run_name='__main__')")
        self.assertIn(REVUE, self.ok(OUTIL, self.session, amorce=amorce))

class Transcriptions(Aide):
    def test_c1_arrondi_moitie_vers_le_haut_et_roles_nuls_omis(self):
        sortie = self.relever(session=[rep("r1", "09:00", 1000, 500, 1500, 1000, "Fini.")])
        self.chiffres(sortie, "total", 3, 2500)
        self.chiffres(sortie, "cache", 2, 1500)
        self.assertIn("session", self.chiffres(sortie, "contexte", 3).lower())
        self.chiffres(sortie, "session", 3, 2500)
        self.absents(sortie, *ROLES[1:])
        self.assertRegex(self.chiffres(sortie, "reprise"), r"(?<![\d,.])0\s?%.*aucune revue NE PASSE")

    def test_c3_doublon_au_premier_lu_dans_l_ordre_des_arguments(self):
        p, q = self.tmp / "proj" / "p.jsonl", self.tmp / "proj" / "q.jsonl"
        commune = rep("m-commune", "09:30", 1000, texte="Bloc partagé.")
        ecrire(p, tours("09:00 P.")), ecrire(q, tours("09:01 Q."))
        sous_agent(p, "01", [rep("p2", "09:10", 10, texte="Tests."), commune], "Tests du point 1")
        sous_agent(q, "01", [rep("q2", "09:20", 20, texte="Verdict : PASSE."),
                             dict(commune, uuid="u-copie-q")], "Revue du point 1")
        for ordre, tests, revue in (((p, q), 1010, 20), ((q, p), 10, 1020)):
            with self.subTest(ordre=[x.name for x in ordre]):
                _, sortie, _ = lancer(*ordre)
                self.chiffres(sortie, "total", exact=1230)
                self.chiffres(sortie, "tests", exact=tests)
                self.chiffres(sortie, "revue", exact=revue)
                self.fichiers(sortie, 2, 2)

    def test_c3_sous_agent_sans_meta_nomme_par_son_fichier(self):
        sortie = self.relever([(None, [rep("z1", "09:05", 10, 0, 7000, 5, texte="Fait.")])])
        self.assertIn("agent-00", self.chiffres(sortie, "contexte", 7))
        self.chiffres(sortie, "autre", 0, 15)

    def test_c4_coupure_au_premier_rendu_ne_passe_pas(self):
        cas = (("premier rendu de toutes les revues, dernier texte du tour, capitales", [
                   ("Revue A", tours("09:10 NE PASSE PAS", "09:20 Bon : PASSE.", "09:25")),
                   ("Revue B", tours("09:30 Verdict : ne passe pas.")),
                   ("Revue C", tours("09:40 Verdict : NE PASSE PAS.", "10:00")),  # pas 10:00, fin
                   ("Revue D", tours("09:05 NE PASSE PAS", "10:30 Toujours NE PASSE PAS.")),
                   ("Inventaire", tours("11:00", n=1000))], 43, "Revue C", "09:40"),
               ("handback, deux tours", [(REVUE, tours(
                   "09:10 NE PASSE PAS sur le critère 2, je rends.", "09:20 >NE PASSE PAS : critère 2.",
                   "09:30 user", "09:40 >Verdict : PASSE."))], 8, REVUE, "09:20"),
               ("sans handback, deux tours", [
                   (REVUE, tours("09:10 Verdict : NE PASSE PAS.", "09:30 relance", "09:40 PASSE.")),
                   ("Revue bis", tours("09:05 NE PASSE PAS ?", "09:06 outil", "09:07 Rien à signaler."))],
                7, REVUE, "09:10"),
               ("NE PASSE PAS hors de la première ligne qui dit PASSE, titre avant le verdict", [
                   ("Revue A", tours("09:10 PASSE.\n\nLe tour 1 disait « NE PASSE PAS ».")),
                   ("Revue B", tours("09:20 >\n\nVerdict : PASSE.\nAvant : NE PASSE PAS.")),
                   ("Revue C", tours("09:30 >\n# Revue\nVerdict : NE PASSE PAS.\nDétail.", "09:40 Fin."))],
                7, "Revue C", "09:30"))
        for nom, agents, part, auteur, heure in cas:
            with self.subTest(nom):
                self.coupure(self.relever(agents), part, auteur, heure)

    def test_c3_reponses_tests_et_code_apres_la_coupure_et_radical_correct(self):
        sortie = self.relever([(REVUE, tours("09:30 Verdict : NE PASSE PAS.")),
                               ("Coder le point 1", tours("09:10 Écrit.", "09:40 user", "09:50", n=500)),
                               ("Tests du point 1", tours("09:30 Écrits.", "10:00 Ajouté.", n=40)),
                               ("Correctif selon la revue", tours("09:20 Fait.", n=7))])
        for role, n in (("code", 500), ("tests", 40), ("corrections", 547), ("revue", 100)):
            with self.subTest(role=role):
                self.chiffres(sortie, role, exact=n)

    def test_c5_bornes_en_jours_entiers_utc_et_erreurs_d_usage(self):
        s = self.tmp / "proj" / "dates.jsonl"  # sorties 1, 10, 100, 1000 (+90000 en cache), 10000
        instants = ("2026-03-01T23:59:59Z", "2026-03-02T00:00:00Z", "2026-03-02T23:59:59Z",
                    "2026-03-03T00:00:00Z", None)
        ecrire(s, [rep("d%d" % i, ts, cl=90000 if i == 3 else 0, so=10 ** i, texte="x")
                   for i, ts in enumerate(instants)])
        for options, total, cache in (((), 11111, 90000),
                                      (("--depuis", "2026-03-02", "--jusqua", "2026-03-02"), 110, 0),
                                      (("--depuis", "2026-03-02"), 1110, 90000),
                                      (("--jusqua", "2026-03-02"), 111, 0)):
            with self.subTest(options=options):
                sortie = self.ok(*(options + (s,)))
                self.chiffres(sortie, "total", exact=total)
                self.chiffres(sortie, "cache", exact=cache)
        for options in (("--depuis", "2026-03-03", "--jusqua", "2026-03-02", s),
                        ("--depuis", "2026-03-02T12:00:00Z", "--jusqua", "2026-03-02T11:00:00Z", s),
                        ("--depuis", "hier", s), ("--jusqua", "2026-02-30", s),
                        ("--reprise-depuis", "midi", s), (self.tmp / "absent.jsonl",), (),
                        ("--branche", BRANCHE, s)):
            with self.subTest(refus=options):
                self.refus(*options)

    def test_c8_quarante_lignes_pour_vingt_sous_agents(self):
        noms = ("Spec", "Tests", "Code", "Revue", "Corrections", "Inventaire")
        sortie = self.relever([("%s du lot %d" % (noms[i % 6], i), tours("%02d:30 %s" % (
            9 + i // 3, "Verdict : NE PASSE PAS." if i == 3 else "Fait."))) for i in range(20)],
            tours("09:00", "18:00", n=1000))
        self.chiffres(sortie, "total", 4, 4000)
        self.assertLessEqual(len(sortie.splitlines()), 40, sortie)

class Branche(Aide):
    def projets(self):
        """Retenues : s-alpha (3500, avec main), s-gamma (9000), s-eta (300) ; total 12800."""
        racine, b = self.tmp / "projets", "chantier/0099"

        def r(mid, jour_heure, e, branche=b):
            return rep(mid, "2026-04-%sZ" % jour_heure, e, texte="x", branche=branche)
        alpha = racine / "projA" / "s-alpha.jsonl"
        ecrire(alpha, [r("b1", "01T09:00:00", 1000), r("b2", "01T09:30:00", 500, "main")])
        sous_agent(alpha, "01", [r("b3", "01T09:10:00", 2000)], "Tests du point 1")
        ecrire(racine / "projA" / "s-beta.jsonl", [r("b4", "01T10:00:00", 7000, "chantier/0100")])
        ecrire(racine / "projA" / "s-eta.jsonl",
               [user("2026-04-03T08:00:00Z", b), r("b8", "03T08:05:00", 300, "main")])
        ecrire(racine / "projB" / "s-gamma.jsonl", [r("b5", "02T10:00:00", 9000)])
        ecrire(racine / "projB" / "archives" / "s-delta.jsonl", [r("b6", "02T11:00:00", 50000)])
        ecrire(racine / "s-racine.jsonl", [r("b7", "02T12:00:00", 70000)])
        return racine

    def test_c6_branche_retient_les_sessions_et_leurs_sous_agents(self):
        sortie = self.ok("--branche", "chantier/0099", "--racine", self.projets())
        self.chiffres(sortie, "total", 13, 12800)
        self.fichiers(sortie, 3, 1)
        alpha = ligne_avec(sortie, "s-alpha")
        for attendu in ("main", "chantier/0099", "09:00", "09:30"):
            self.assertIn(attendu, alpha, sortie)
        self.assertRegex(alpha, r"(?<![\d(,.:-])4(?![\d,.:])")
        self.assertRegex(ligne_avec(sortie, "s-gamma"), r"(?<![\d(,.:-])9(?![\d,.:])")
        self.assertTrue(ligne_avec(sortie, "s-eta"), sortie)
        self.assertEqual([x for x in ("s-beta", "s-delta", "s-racine") if x in sortie], [], sortie)

    def test_c6_bornes_racine_par_defaut_et_refus(self):
        racine = self.projets()
        _, sortie, _ = lancer("--branche", "chantier/0099", "--racine", racine,
                              "--depuis", "2026-04-02", "--jusqua", "2026-04-02")
        self.chiffres(sortie, "total", 9, 9000)
        self.chiffres(self.ok("--branche", "chantier/0042"), "total", 4, 4200)
        message = self.refus("--branche", "chantier/9999", "--racine", racine)
        self.assertTrue("chantier/9999" in message and "projets" in message, message)
        self.refus("--branche", "chantier/0099", "--racine", self.tmp / "absente")
        self.refus("--branche", "chantier/0099", "--racine", racine, racine / "projB" / "s-gamma.jsonl")

    def test_c6_sous_agents_hors_racine_ignores(self):
        racine, dehors = self.tmp / "projets", self.tmp / "dehors.jsonl"
        s = racine / "projA" / "s-lien.jsonl"  # son dossier subagents : jonction ou lien hors racine
        ecrire(s, [rep("l1", "2026-04-01T09:00:00Z", 1000, texte="x", branche="chantier/0099")])
        sous_agent(dehors, "01", tours("09:10 x", n=50000), "Tests hors racine")
        s.with_suffix("").mkdir()  # et un dossier de projet projB, jonction vers un dossier hors racine
        ecrire(self.tmp / "ailleurs" / "s.jsonl", [rep("e1", t("09:00"), 7000, branche="chantier/0099")])
        cible, lien = str(dehors.with_suffix("") / "subagents"), str(s.with_suffix("") / "subagents")
        lier = __import__("_winapi").CreateJunction if os.name == "nt" else os.symlink
        try:
            lier(cible, lien), lier(str(self.tmp / "ailleurs"), str(racine / "projB"))
        except OSError as erreur:
            self.skipTest("jonction ou lien impossible : %s" % erreur)
        _, sortie, _ = lancer("--branche", "chantier/0099", "--racine", racine)
        self.chiffres(sortie, "total", 1, 1000)
        self.fichiers(sortie, 1, 0)

TABLEAU = "| nature | etape | statut | cout_estime | cout_reel | modele |\n|---|---|---|---|---|---|\n"
FICHES = {  # numéro : nature, statut, cout_estime, cout_reel, suite de la fiche
    "0010": ("chantier", "clos 2026-01-08", "30", "45", ""),
    "0011": ("chantier", "clos 2026-01-05", "100", "250", "| chantier | | clos 2026-02-01 | 1 | 1000\n"),
    "0012": ("chantier", "clos 2026-01-03", "10", "30", ""),
    "0013": ("chantier", "clos 2026-01-07", "50", "50", ""),
    "0014": ("chantier", "clos 2026-01-07", "40", "434", ""),
    "0015": ("chantier", "clos 2026-01-09", "20", "90", "\nVoir la règle « Mesure : partielle ».\n"),
    "0016": ("chantier", "clos 2026-01-05", "10", "70", ""),
    "0020": ("chantier", "clos 2026-01-10", "100", "900", "\nMesure : partielle (session maître)\n"),
    "0021": ("chantier", "clos 2026-01-11", "100", "200", "\nMesure : non recomptée (effacées)\n"),
    "0022": ("chantier", "clos 2026-01-12", "100", "", ""),
    "0023": ("chantier", "clos 2026-01-12", "100", "", "\nMesure : non recomptée (poste changé)\n"),
    "0024": ("defaut", "clos 2026-01-12", "10", "20", ""),
    "0025": ("chantier", "en cours", "100", "50", ""),
    "0026": ("chantier", "clos 2026-01-13", "", "60", ""),
    "0027": ("chantier", "clos 2026-01-13", "0", "60", ""),
}

def registre(dossier, numeros):
    """Fiches d'essai (accents graves sauf 0013) ; 0000-convention.md et notes.md ne comptent pas."""
    for n in numeros:
        nature, statut, estime, reel, suite = FICHES[n]
        g = "" if n == "0013" else "`"
        rangee = "| {0}{1}{0} | m | {0}{2}{0} | {3} | {4} | m |\n".format(g, nature, statut, estime, reel)
        ecrire(dossier / ("%s-essai.md" % n), "# %s — Essai\n\n%s%s%s" % (n, TABLEAU, rangee, suite))
    intrus = "# Convention\n\n%s| `chantier` | `modele` | `clos 2026-01-20` | 1 | 99 | `m` |\n" % TABLEAU
    ecrire(dossier / "0000-convention.md", intrus)
    ecrire(dossier / "notes.md", intrus)
    return dossier

class Ecart(Aide):
    def test_c7_cinq_dernieres_mediane_et_ecartees(self):
        sortie = self.ok("--ecart", registre(self.tmp / "registre", FICHES))
        for n, *attendus in (x.split() for x in ("0016 10 70 ×7,00", "0013 50 50 ×1,00",
                                                 "0014 40 434 ×10,85", "0010 30 45 ×1,50",
                                                 "0015 20 90 ×4,50")):
            with self.subTest(fiche=n):
                self.assertEqual([a for a in attendus if a not in ligne_avec(sortie, n)], [], sortie)
        self.assertIn("×4,50", self.chiffres(sortie, "médiane"))
        for n, raison in (x.split(" ", 1) for x in ("0020 partielle", "0021 non recomptée",
                          "0022 sans cout_reel", "0023 non recomptée", "0026 sans cout_estime",
                          "0027 sans cout_estime")):
            with self.subTest(fiche=n):
                self.assertIn(raison, ligne_avec(sortie, n), sortie)
        self.assertNotIn("sans cout_reel", ligne_avec(sortie, "0023"))
        absents = ("0011", "0012", "0024", "0025", "0000", "×99,00", "×1000,00", "moins de cinq")
        self.assertEqual([x for x in absents if x in sortie], [], sortie)

    def test_c7_moins_de_cinq_puis_aucune(self):
        sortie = self.ok("--ecart", registre(self.tmp / "r1", ("0011", "0015", "0020")))
        self.assertIn("×2,50", ligne_avec(sortie, "0011"))
        self.assertIn("×3,50", self.chiffres(sortie, "médiane"))
        self.assertRegex(ligne_avec(sortie.lower(), "moins de cinq"), r"(?<!\d)2(?!\d)")
        self.assertIn("partielle", ligne_avec(sortie, "0020"))
        sortie = self.ok("--ecart", registre(self.tmp / "r2", ("0020", "0022", "0025")))
        self.assertIn("aucune", sortie.lower())
        self.assertIn("sans cout_reel", ligne_avec(sortie, "0022"))

    def test_c7_refus(self):
        reg = registre(self.tmp / "registre", ("0011",))
        s = self.tmp / "proj" / "s.jsonl"
        ecrire(s, [rep("x", "09:00", 1, texte="x")])
        self.refus("--ecart", self.tmp / "absent")
        for autre in (("--depuis", "2026-01-01"), ("--jusqua", "2026-01-01"), (s,),
                      ("--branche", BRANCHE), ("--racine", self.tmp),
                      ("--reprise-depuis", "2026-01-01T00:00:00Z")):
            with self.subTest(option=autre):
                self.refus("--ecart", reg, *autre)

class Source(unittest.TestCase):
    def test_c9_syntaxe_python_3_8_en_tete_et_longueurs(self):
        texte = OUTIL.read_text(encoding="utf-8")
        ast.parse(texte, feature_version=(3, 8))
        lignes = texte.splitlines()
        self.assertEqual(lignes[0], "#!/usr/bin/env python3")
        self.assertTrue(lignes[1].startswith("# Modèle vibe-coding "), lignes[1])
        self.assertLessEqual(len(lignes), 500)
        for noeud in ast.walk(ast.parse(texte)):
            if isinstance(noeud, (ast.FunctionDef, ast.AsyncFunctionDef)):
                with self.subTest(fonction=noeud.name):
                    self.assertLessEqual(noeud.end_lineno - noeud.lineno + 1, 80)
