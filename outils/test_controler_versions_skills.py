"""Tests de outils/controler_versions_skills.py (registre/0025, critères 1 à 4 et option --tete).

Chaque test crée un dépôt git jetable, y committe des skills et un CHANGELOG, puis lance le
script dans ce dépôt. Lancement : python -m unittest outils/test_controler_versions_skills.py
"""
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

# CONTROLE_VERSIONS_SCRIPT désigne une autre copie du script, pour vérifier qu'un test rougit.
SCRIPT = os.environ.get("CONTROLE_VERSIONS_SCRIPT") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "controler_versions_skills.py")

VARIABLES_GIT_RETIREES = (
    "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_PREFIX",
)


def environnement():
    env = {k: v for k, v in os.environ.items() if k not in VARIABLES_GIT_RETIREES}
    env.update({
        "GIT_AUTHOR_NAME": "Essai",
        "GIT_AUTHOR_EMAIL": "essai",
        "GIT_COMMITTER_NAME": "Essai",
        "GIT_COMMITTER_EMAIL": "essai",
        "PYTHONIOENCODING": "utf-8",
    })
    return env


def rendre_inscriptible(fonction, chemin, _erreur):
    os.chmod(chemin, stat.S_IWRITE | stat.S_IREAD)
    fonction(chemin)


def supprimer(dossier):
    if sys.version_info >= (3, 12):
        shutil.rmtree(dossier, onexc=rendre_inscriptible)
    else:
        shutil.rmtree(dossier, onerror=rendre_inscriptible)


def changelog(a_paraitre=(), section=True, anciennes=()):
    lignes = ["# Historique", ""]
    if section:
        lignes += ["## À paraître", ""] + ["- " + l for l in a_paraitre] + [""]
    lignes += ["## 1.0, 1er janvier 2026", ""] + ["- " + l for l in anciennes]
    lignes += ["- Première version.", ""]
    return "\n".join(lignes)


def contenu_skill(nom, version="1.2", corps="Texte de la skill."):
    lignes = ["---", "name: " + nom, "description: Skill d'essai.", "---", "", "# Skill " + nom, ""]
    if version is not None:
        lignes += ["Version " + version, ""]
    lignes += [corps, ""]
    return "\n".join(lignes)


class DepotJetable(unittest.TestCase):
    """Dépôt git jetable et aides communes."""

    fin_de_ligne = "\n"

    def setUp(self):
        self.depot = tempfile.mkdtemp(prefix="versions-skills-")
        self.addCleanup(supprimer, self.depot)
        self.hooks_vides = tempfile.mkdtemp(prefix="hooks-vides-")
        self.addCleanup(supprimer, self.hooks_vides)
        self.env = environnement()
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        commande = ["git", "-c", "core.hooksPath=" + self.hooks_vides,
                    "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false"] + list(args)
        resultat = subprocess.run(commande, cwd=self.depot, env=self.env,
                                  capture_output=True, text=True, encoding="utf-8")
        if resultat.returncode != 0:
            self.fail("git %s : %s%s" % (" ".join(args), resultat.stdout, resultat.stderr))
        return resultat.stdout.strip()

    def ecrire(self, chemin, contenu):
        complet = os.path.join(self.depot, *chemin.split("/"))
        os.makedirs(os.path.dirname(complet), exist_ok=True)
        with open(complet, "w", encoding="utf-8", newline=self.fin_de_ligne) as f:
            f.write(contenu)

    def skill(self, nom, version="1.2", corps="Texte de la skill.", brut=None):
        contenu = brut if brut is not None else contenu_skill(nom, version, corps)
        self.ecrire("global/skills/%s/SKILL.md" % nom, contenu)

    def supprimer_skill(self, nom):
        supprimer(os.path.join(self.depot, "global", "skills", nom))

    def changelog(self, *args, **kwargs):
        self.ecrire("CHANGELOG.md", changelog(*args, **kwargs))

    def commit(self, message="Étape."):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD")

    def base(self, skills=None):
        """Commit de base : skills {nom: version}, CHANGELOG à « À paraître » vide."""
        for nom, version in (skills or {"alpha": "1.2"}).items():
            self.skill(nom, version)
        self.changelog()
        self.ecrire("README.md", "Lisez-moi.\n")
        return self.commit("Base.")

    def lancer(self, *args):
        resultat = subprocess.run([sys.executable, SCRIPT] + list(args), cwd=self.depot,
                                  env=self.env, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace")
        return resultat.returncode, resultat.stdout + resultat.stderr

    def verifier(self, attendu, code, sortie):
        self.assertEqual(code, attendu, "code %s au lieu de %s ; sortie :\n%s" % (code, attendu, sortie))

    def monter(self, version_base, version_tete, citations, section=True, anciennes=()):
        """Base avec alpha à version_base, tête avec alpha modifiée à version_tete."""
        base = self.base({"alpha": version_base})
        self.skill("alpha", version_tete, corps="Texte modifié.")
        self.changelog(citations, section=section, anciennes=anciennes)
        self.commit("Tête.")
        return self.lancer("--base", base)


class Montee(DepotJetable):
    """Critères 2 à 4 : montée d'un pas et citation au CHANGELOG."""

    def test_01_aucune_skill_modifiee_accepte_et_nomme_la_base(self):
        base = self.base({"alpha": "1.2", "beta": "1.0"})
        self.ecrire("README.md", "Lisez-moi, autrement.\n")
        self.changelog(["Une ligne sans skill."])
        self.commit()
        code, sortie = self.lancer("--base", base)
        self.verifier(0, code, sortie)
        self.assertIn(base[:7], sortie)

    def test_02_version_inchangee_refuse(self):
        code, sortie = self.monter("1.2", "1.2", ["Skill alpha 1.2 : précision."])
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)
        self.assertIn("inchangée", sortie)
        for mot in ("mineure", "majeure"):
            self.assertIn(mot, sortie, "règle d'incrément absente du refus")

    def test_03_montee_mineure_citee_accepte(self):
        code, sortie = self.monter("1.2", "1.3", ["Skill alpha 1.3 : précision."])
        self.verifier(0, code, sortie)
        self.assertIn("mineure", sortie)

    def test_04_montee_majeure_citee_entre_accents_graves_accepte(self):
        code, sortie = self.monter("1.2", "2.0", ["Skill `alpha` 2.0 : étape retirée."])
        self.verifier(0, code, sortie)
        self.assertIn("majeure", sortie)

    def test_05a_saut_mineur_refuse(self):
        code, sortie = self.monter("1.2", "1.4", ["Skill alpha 1.4 : précision."])
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)
        self.assertIn("1.2", sortie)
        self.assertIn("1.4", sortie)

    def test_05b_majeure_sans_remise_a_zero_refuse(self):
        code, sortie = self.monter("1.2", "2.1", ["Skill alpha 2.1 : étape retirée."])
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)

    def test_05c_baisse_refuse(self):
        code, sortie = self.monter("1.3", "1.2", ["Skill alpha 1.2 : retour."])
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)

    def test_06a_version_montee_non_citee_refuse(self):
        code, sortie = self.monter("1.2", "1.3", ["Une ligne sans skill.", "Skill beta 1.3 : autre."])
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)

    def test_06b_citation_1_30_au_lieu_de_1_3_refuse(self):
        code, sortie = self.monter("1.2", "1.3", ["Skill alpha 1.30 : précision."])
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)

    def test_06d_citation_1_3_1_au_lieu_de_1_3_refuse(self):
        code, sortie = self.monter("1.2", "1.3", ["Skill alpha 1.3.1 : précision."])
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)

    def test_06c_citee_seulement_sous_une_version_parue_refuse(self):
        code, sortie = self.monter("1.2", "1.3", ["Une ligne sans skill."],
                                   anciennes=["Skill alpha 1.3 : précision."])
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)

    def test_06e_citation_par_un_nom_plus_long_avec_tiret_refuse(self):
        code, sortie = self.monter("1.2", "1.3", ["Skill beta-alpha 1.3 : précision."])
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)

    def test_06f_citation_par_un_nom_plus_long_colle_refuse(self):
        code, sortie = self.monter("1.2", "1.3", ["Skill xalpha 1.3 : précision."])
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)

    def test_07_changelog_sans_section_a_paraitre_refuse(self):
        code, sortie = self.monter("1.2", "1.3", [], section=False,
                                   anciennes=["Skill alpha 1.3 : précision."])
        self.verifier(1, code, sortie)

    def test_12_forme_virgule_version_acceptee(self):
        code, sortie = self.monter("1.2", "1.3", ["Skill alpha, version 1.3 : précision."])
        self.verifier(0, code, sortie)
        self.assertIn("mineure", sortie)

    def test_16_fins_de_ligne_crlf_acceptees(self):
        self.fin_de_ligne = "\r\n"
        code, sortie = self.monter("1.2", "1.3", ["Skill alpha 1.3 : précision."])
        fins = self.git("ls-files", "--eol", "global/skills/alpha/SKILL.md", "CHANGELOG.md")
        self.assertEqual(fins.count("i/crlf"), 2, "git a normalisé les fins de ligne :\n" + fins)
        self.verifier(0, code, sortie)
        self.assertIn("mineure", sortie)


class Forme(DepotJetable):
    """Critère 1 : ligne Version de chaque SKILL.md de la tête, même non modifié."""

    def forme_fautive(self, brut):
        self.skill("beta", brut=brut)
        base = self.base({"alpha": "1.2"})
        self.ecrire("README.md", "Lisez-moi, autrement.\n")
        self.commit("Tête sans skill touchée.")
        code, sortie = self.lancer("--base", base)
        self.verifier(1, code, sortie)
        self.assertIn("beta", sortie)

    def test_08a_sans_ligne_version_refuse(self):
        self.forme_fautive(contenu_skill("beta", version=None))

    def test_08b_version_suivie_de_texte_refuse(self):
        self.forme_fautive("---\nname: beta\ndescription: Essai.\n---\n\n# Skill beta\n\n"
                           "Version 1.0. Texte sur la même ligne.\n")

    def test_08c_version_pas_en_premiere_ligne_refuse(self):
        self.forme_fautive("---\nname: beta\ndescription: Essai.\n---\n\n# Skill beta\n\n"
                           "Texte d'abord.\n\nVersion 1.0\n")


class Cas(DepotJetable):
    """Skills nouvelles, supprimées, fichiers annexes."""

    def test_09a_skill_nouvelle_citee_accepte(self):
        base = self.base({"alpha": "1.2"})
        self.skill("gamma", "1.0")
        self.changelog(["Skill gamma 1.0 : nouvelle."])
        self.commit()
        code, sortie = self.lancer("--base", base)
        self.verifier(0, code, sortie)

    def test_09b_skill_sans_version_a_la_base_recoit_1_0_accepte(self):
        self.skill("alpha", "1.2")
        self.skill("gamma", version=None)
        self.changelog()
        base = self.commit("Base.")
        self.skill("gamma", "1.0")
        self.changelog(["Skill `gamma` 1.0 : ligne Version ajoutée."])
        self.commit()
        code, sortie = self.lancer("--base", base)
        self.verifier(0, code, sortie)

    def test_10_skill_supprimee_accepte(self):
        base = self.base({"alpha": "1.2", "beta": "1.0"})
        self.supprimer_skill("beta")
        self.commit()
        code, sortie = self.lancer("--base", base)
        self.verifier(0, code, sortie)

    def test_11_fichier_annexe_modifie_sans_montee_refuse(self):
        self.ecrire("global/skills/alpha/evals/a.txt", "Premier essai.\n")
        base = self.base({"alpha": "1.2"})
        self.ecrire("global/skills/alpha/evals/a.txt", "Second essai.\n")
        self.commit()
        code, sortie = self.lancer("--base", base)
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)


class References(DepotJetable):
    """Base par défaut, --tete, références inexistantes."""

    def origine(self, sha):
        self.git("update-ref", "refs/remotes/origin/main", sha)

    def test_13a_base_par_defaut_merge_base_refuse(self):
        base = self.base({"alpha": "1.2"})
        self.origine(base)
        self.skill("alpha", "1.2", corps="Texte modifié.")
        self.commit("Skill modifiée sans montée.")
        self.ecrire("README.md", "Lisez-moi, autrement.\n")
        self.commit("Dernier commit sans skill.")
        code, sortie = self.lancer()
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)
        self.assertIn(base[:7], sortie)

    def test_13b_base_par_defaut_merge_base_accepte(self):
        base = self.base({"alpha": "1.2"})
        self.origine(base)
        self.skill("alpha", "1.3", corps="Texte modifié.")
        self.changelog(["Skill alpha 1.3 : précision."])
        self.commit("Montée mineure.")
        self.skill("alpha", "1.3", corps="Texte encore modifié.")
        self.commit("Seconde retouche, même version.")
        code, sortie = self.lancer()
        self.verifier(0, code, sortie)
        self.assertIn("mineure", sortie)
        self.assertIn(base[:7], sortie)

    def test_13c_tete_egale_origin_main_base_premier_parent(self):
        premier_parent = self.base({"alpha": "1.2"})
        self.git("switch", "-q", "-c", "cote")
        self.skill("alpha", "1.2", corps="Texte modifié.")
        self.commit("Skill modifiée sans montée.")
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "Fusion de cote.", "cote")
        self.origine(self.git("rev-parse", "HEAD"))
        code, sortie = self.lancer()
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)
        self.assertIn(premier_parent[:7], sortie)

    def test_14a_tete_designee_controlee_head_et_disque_ignores(self):
        base = self.base({"alpha": "1.2"})
        self.skill("alpha", "1.3", corps="Texte modifié.")
        self.changelog(["Skill alpha 1.3 : précision."])
        tete = self.commit("Tête correcte.")
        self.skill("alpha", "1.3", corps="Texte encore modifié.")
        self.changelog()
        self.commit("HEAD fautive : citation retirée.")
        self.skill("alpha", version=None, corps="Disque fautif.")
        code, sortie = self.lancer("--base", base, "--tete", tete)
        self.verifier(0, code, sortie)
        self.assertIn("mineure", sortie)

    def test_14b_tete_designee_fautive_head_correcte_refuse(self):
        base = self.base({"alpha": "1.2"})
        self.skill("alpha", "1.2", corps="Texte modifié.")
        tete = self.commit("Tête fautive.")
        self.skill("alpha", "1.3", corps="Texte modifié.")
        self.changelog(["Skill alpha 1.3 : précision."])
        self.commit("HEAD correcte.")
        code, sortie = self.lancer("--base", base, "--tete", tete)
        self.verifier(1, code, sortie)
        self.assertIn("alpha", sortie)

    def test_14c_disque_ignore_head_par_defaut(self):
        base = self.base({"alpha": "1.2"})
        self.skill("alpha", "1.3", corps="Texte modifié.")
        self.changelog(["Skill alpha 1.3 : précision."])
        self.commit()
        self.skill("alpha", version=None, corps="Disque fautif.")
        self.changelog()
        code, sortie = self.lancer("--base", base)
        self.verifier(0, code, sortie)

    def test_15_base_inexistante_erreur(self):
        self.base({"alpha": "1.2"})
        code, sortie = self.lancer("--base", "reference-inexistante")
        self.verifier(2, code, sortie)


if __name__ == "__main__":
    unittest.main()
