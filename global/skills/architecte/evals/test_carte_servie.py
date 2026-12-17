"""Tests de outils/carte.py et imports.py : racine servie déclarée (critères 31 à 36 de
registre/0060), sur des projets jetables.

Le champ de tête « racine_servie » de blocs.json se déclare par declarer(blocs, racine_servie=...).
Sous « app/ecrans/ », un « / » d'une page se lit depuis ce dossier ; sans le champ, depuis la
racine du dépôt. Les octets des fichiers sont écrits exacts (rempli), compression absente.
"""
import json
import unittest

from aide_carte import BaseEnProcessus
from test_carte_imports import couples

SERVIE = "app/ecrans"
PIEGE = b"abcdef"
TITRE = "Poids servi, par entrée :"
LIGNE_36 = ("Racine servie : app/ecrans. Non compté : fichiers ajoutés par un script "
            "d'enregistrement (manifeste, icônes, service worker) ; le contrôle de poids du "
            "projet fait foi.")


def rempli(debut, n):
    """Octets de `debut`, complétés par des espaces jusqu'à n octets exactement."""
    brut = debut.encode("utf-8")
    if len(brut) > n:
        raise ValueError("%d octets au lieu de %d au plus" % (len(brut), n))
    return brut + b" " * (n - len(brut))


class BaseServie(BaseEnProcessus):
    PAGE = ("<!doctype html>\n<link rel=\"stylesheet\" href=\"/design/jetons.css\">\n"
            "<script type=\"importmap\">{\"imports\": {\"noyau/\": \"/noyau/\"}}</script>\n"
            "<script type=\"module\" src=\"/accueil/main.js\"></script>\n")

    def chiffre(self, **tete):
        """Cas chiffré du critère 33 : 1 400 octets servis sous la racine servie, deux pièges de
        6 octets à la racine du dépôt."""
        for chemin, debut, n in (
                (f"{SERVIE}/accueil/index.html", self.PAGE, 300),
                (f"{SERVIE}/design/jetons.css", "a{}", 300),
                (f"{SERVIE}/accueil/main.js", "import \"noyau/a.js\";\nimport \"/noyau/b.js\";\n",
                 100),
                (f"{SERVIE}/noyau/a.js", "export const a = 1;\n", 500),
                (f"{SERVIE}/noyau/b.js", "export const b = 1;\n", 200)):
            self.ecrire(chemin, rempli(debut, n))
        self.ecrire("design/jetons.css", PIEGE)
        self.ecrire("noyau/a.js", PIEGE)
        self.declarer([{"nom": "accueil", "chemins": [f"{SERVIE}/accueil/**"],
                        "entree": f"{SERVIE}/accueil/index.html", "octets": 2000}], **tete)

    def servi(self, carte, nom="accueil"):
        bloc = self.bloc(carte, nom)
        self.assertIn("servi", bloc, "poids servi absent du bloc à entrée")
        return bloc["servi"]

    def sortie(self, *args):
        code, texte, err = self.lancer(*self.options(), *args)
        self.assertEqual(code, 0, err)
        return texte

    def section_servi(self, texte):
        lignes = texte.splitlines()
        self.assertIn(TITRE, lignes, texte)
        debut = lignes.index(TITRE)
        fin = debut + 1
        while fin < len(lignes) and lignes[fin].strip():
            fin += 1
        return lignes[debut:fin]


class Validation(BaseServie):
    """Critère 31 : texte non vide, mis en forme, avec au moins un fichier lu dessous."""

    def setUp(self):
        super().setUp()
        self.ecrire(f"{SERVIE}/a.txt", "a\n")
        (self.racine / "vide").mkdir()

    def lancer_avec(self, valeur):
        self.declarer([{"nom": "tout", "chemins": ["app/**"]}], racine_servie=valeur)
        return self.lancer(*self.options())

    def test_valeurs_refusees_code_2_et_champ_nomme(self):
        refusees = ["", 3, True, [SERVIE], "/app/ecrans", "../x", "app\\ecrans", "absent",
                    f"{SERVIE}/a.txt", "vide"]
        for valeur in refusees:
            with self.subTest(valeur=valeur):
                code, _, err = self.lancer_avec(valeur)
                self.assertEqual(code, 2, err)
                self.assertIn("racine_servie", err)
                self.assertNotIn("Traceback", err)

    def test_dossier_sans_fichier_lu_refuse(self):
        self.ecrire("app/.cache/c.txt", "c\n")
        code, _, err = self.lancer_avec("app/.cache")
        self.assertEqual(code, 2, err)
        self.assertIn("racine_servie", err)

    def test_formes_acceptees(self):
        for valeur in ("app/ecrans", "app/ecrans/", "./app/ecrans", "."):
            with self.subTest(valeur=valeur):
                code, _, err = self.lancer_avec(valeur)
                self.assertEqual(code, 0, err)

    def test_point_est_la_racine_du_depot(self):
        self.chiffre(racine_servie=".")
        servi = self.servi(self.carte())
        self.assertEqual((servi["octets"], servi["fichiers"]), (306, 2))


class Identite(BaseServie):
    """Critère 32 : champ absent ou null, même texte et même JSON, aucune trace du champ."""

    def sorties(self, **tete):
        self.chiffre(**tete)
        return self.sortie(), self.sortie("--json")

    def test_absent_et_null_donnent_les_memes_octets(self):
        texte_a, json_a = self.sorties()
        texte_n, json_n = self.sorties(racine_servie=None)
        self.assertEqual(texte_n, texte_a)
        self.assertEqual(json_n, json_a)

    def test_ni_cle_ni_ligne_et_lecture_depuis_la_racine_du_depot(self):
        for tete in ({}, {"racine_servie": None}):
            with self.subTest(tete=tete):
                texte, _ = self.sorties(**tete)
                carte = self.carte()
                self.assertNotIn("racine_servie", carte)
                self.assertNotIn("Non compté", texte)
                self.assertNotIn("Racine servie", texte)
                servi = self.servi(carte)
                self.assertEqual((servi["octets"], servi["fichiers"]), (306, 2))
                self.assertEqual(self.bloc(carte, "accueil")["budgets"]["octets"]["pct"], 15)


class Lecture(BaseServie):
    """Critère 33 : le cas chiffré, en octets."""

    def test_avec_le_champ_tout_slash_se_lit_depuis_la_racine_servie(self):
        self.chiffre(racine_servie=SERVIE)
        carte = self.carte()
        servi = self.servi(carte)
        self.assertEqual((servi["octets"], servi["fichiers"], servi["socle_pct"]),
                         (1400, 5, 71))
        self.assertEqual(self.bloc(carte, "accueil")["budgets"]["octets"],
                         {"budget": 2000, "mesure": 1400, "pct": 70})

    def test_sans_le_champ_les_pieges_de_la_racine_du_depot(self):
        self.chiffre()
        carte = self.carte()
        servi = self.servi(carte)
        self.assertEqual((servi["octets"], servi["fichiers"]), (306, 2))
        self.assertEqual(self.bloc(carte, "accueil")["budgets"]["octets"]["pct"], 15)

    def test_la_racine_servie_est_mise_en_forme(self):
        self.chiffre(racine_servie="./app/ecrans/")
        self.assertEqual(self.servi(self.carte())["octets"], 1400)


class ImportsJs(BaseServie):
    """Critère 34 : « /x » dans un import JS, lu depuis la racine servie si le champ est déclaré."""

    FORMES = {"imp": ("import { a } from \"/lib/imp.js\";\n", "lib/imp.js"),
              "exp": ("export { a } from \"/lib/exp.js\";\n", "lib/exp.js"),
              "dyn": ("const m = () => import(\"/lib/dyn.js\");\n", "lib/dyn.js"),
              "req": ("const r = require(\"/lib/req.js\");\n", "lib/req.js"),
              "suf": ("import \"/lib/suf\";\n", "lib/suf.js"),
              "idx": ("import \"/lib/dir\";\n", "lib/dir/index.js"),
              "page": None, "dbl": ("import \"//lib/dbl.js\";\n", "lib/dbl.js")}

    def projet(self, **tete):
        blocs = []
        for cle, forme in self.FORMES.items():
            if cle == "page":
                source, cible = f"{SERVIE}/page.html", f"{SERVIE}/lib/inline.js"
                self.ecrire(source, "<!doctype html>\n<script type=\"module\">\n"
                                    "import \"/lib/inline.js\";\n</script>\n")
            else:
                source, cible = f"{SERVIE}/src/{cle}.js", f"{SERVIE}/{forme[1]}"
                self.ecrire(source, forme[0])
            self.ecrire(cible, "export const x = 1;\n")
            blocs += [{"nom": f"s_{cle}", "chemins": [source]},
                      {"nom": f"t_{cle}", "chemins": [cible]}]
        # Piège : lu depuis la racine du dépôt, « /lib/imp.js » viserait ce bloc.
        self.ecrire("lib/imp.js", "export const x = 1;\n")
        blocs.append({"nom": "piege", "chemins": ["lib/**"]})
        self.declarer(blocs, **tete)
        return couples(self.carte())

    def test_import_export_from_dynamique_et_require(self):
        deps = self.projet(racine_servie=SERVIE)
        for cle in ("imp", "exp", "dyn", "req"):
            with self.subTest(forme=cle):
                self.assertIn(("s_" + cle, "t_" + cle), deps)

    def test_suffixes_d_un_import_relatif(self):
        deps = self.projet(racine_servie=SERVIE)
        self.assertIn(("s_suf", "t_suf"), deps)
        self.assertIn(("s_idx", "t_idx"), deps)

    def test_module_en_ligne_dans_une_page(self):
        deps = self.projet(racine_servie=SERVIE)
        self.assertEqual(deps.get(("s_page", "t_page")), 3, deps)

    def test_double_barre_reste_ignore_avec_le_champ(self):
        deps = self.projet(racine_servie=SERVIE)
        self.assertNotIn(("s_dbl", "t_dbl"), deps)
        self.assertIn(("s_imp", "t_imp"), deps, "le champ n'a pas joué")

    def test_ignore_sans_le_champ_ou_a_null(self):
        for tete in ({}, {"racine_servie": None}):
            with self.subTest(tete=tete):
                self.assertEqual(self.projet(**tete), {})


class Gardes(BaseServie):
    """Critère 35 : un test par garde."""

    def test_jamais_de_repli_sur_la_racine_du_depot(self):
        self.ecrire(f"{SERVIE}/accueil/index.html",
                    "<link rel=\"stylesheet\" href=\"/design/jetons.css\">\n"
                    "<script type=\"module\" src=\"/accueil/main.js\"></script>\n")
        self.ecrire(f"{SERVIE}/accueil/main.js", "import \"/noyau/b.js\";\n")
        self.ecrire("design/jetons.css", PIEGE)
        self.ecrire("noyau/b.js", PIEGE)
        self.declarer([{"nom": "accueil", "chemins": [f"{SERVIE}/accueil/**"],
                        "entree": f"{SERVIE}/accueil/index.html", "octets": 2000},
                       {"nom": "noyau", "chemins": ["noyau/**"]}], racine_servie=SERVIE)
        carte = self.carte()
        propres = sum(len((self.racine / f"{SERVIE}/accueil/{f}").read_bytes())
                      for f in ("index.html", "main.js"))
        servi = self.servi(carte)
        self.assertEqual((servi["octets"], servi["fichiers"]), (propres, 2))
        self.assertNotIn(("accueil", "noyau"), couples(carte))

    def test_jamais_hors_de_la_racine_servie_lien_html(self):
        self.ecrire(f"{SERVIE}/index.html", "<link rel=\"stylesheet\" href=\"/../hors.css\">\n")
        self.ecrire("app/hors.css", PIEGE)
        self.ecrire("hors.css", PIEGE)
        self.declarer([{"nom": "e", "chemins": [f"{SERVIE}/**"],
                        "entree": f"{SERVIE}/index.html", "octets": 2000}],
                      racine_servie=SERVIE)
        servi = self.servi(self.carte(), "e")
        self.assertEqual(servi["fichiers"], 1, servi)

    def test_jamais_hors_de_la_racine_servie_cible_de_carte(self):
        self.ecrire(f"{SERVIE}/index.html", "<script type=\"importmap\">"
                    "{\"imports\": {\"k\": \"/../hors.js\"}}</script>\n")
        self.ecrire(f"{SERVIE}/s/a.js", "import \"k\";\n")
        self.ecrire("app/hors.js", PIEGE)
        self.ecrire("hors.js", PIEGE)
        self.declarer([{"nom": "src", "chemins": [f"{SERVIE}/s/**"]},
                       {"nom": "pages", "chemins": [f"{SERVIE}/index.html"]},
                       {"nom": "hors", "chemins": ["app/hors.js", "hors.js"]}],
                      racine_servie=SERVIE)
        self.assertNotIn(("src", "hors"), couples(self.carte()))

    def test_jamais_hors_de_la_racine_servie_import_js(self):
        self.ecrire(f"{SERVIE}/s/a.js", "import \"/../hors.js\";\nimport \"/dans.js\";\n")
        self.ecrire(f"{SERVIE}/dans.js", "export const d = 1;\n")
        self.ecrire("app/hors.js", PIEGE)
        self.declarer([{"nom": "src", "chemins": [f"{SERVIE}/s/**"]},
                       {"nom": "dans", "chemins": [f"{SERVIE}/dans.js"]},
                       {"nom": "hors", "chemins": ["app/hors.js"]}], racine_servie=SERVIE)
        self.assertEqual(list(couples(self.carte())), [("src", "dans")])

    def test_un_chemin_relatif_n_est_pas_change_par_le_champ(self):
        self.ecrire(f"{SERVIE}/accueil/index.html",
                    "<link rel=\"stylesheet\" href=\"x.css\">\n<a href=\"../z.css\">z</a>\n"
                    "<script type=\"module\" src=\"./y.js\"></script>\n")
        self.ecrire(f"{SERVIE}/accueil/x.css", rempli("a{}", 10))
        self.ecrire(f"{SERVIE}/x.css", rempli("a{}", 77))
        self.ecrire(f"{SERVIE}/z.css", rempli("a{}", 20))
        self.ecrire(f"{SERVIE}/accueil/y.js", "import \"./q.js\";\nimport \"../r.js\";\n")
        self.ecrire(f"{SERVIE}/y.js", rempli("export {}", 99))
        self.ecrire(f"{SERVIE}/accueil/q.js", rempli("export {}", 30))
        self.ecrire(f"{SERVIE}/r.js", rempli("export {}", 40))
        bloc = [{"nom": "accueil", "chemins": [f"{SERVIE}/accueil/**"],
                 "entree": f"{SERVIE}/accueil/index.html", "octets": 2000}]
        self.declarer(bloc)
        sans = self.servi(self.carte())
        self.assertEqual(sans["fichiers"], 6)
        self.declarer(bloc, racine_servie=SERVIE)
        self.assertEqual(self.servi(self.carte()), sans)

    def test_page_hors_de_la_racine_servie(self):
        self.ecrire("essais/banc.html", rempli("<link href=\"/design/jetons.css\">\n", 120))
        self.ecrire(f"{SERVIE}/design/jetons.css", rempli("a{}", 300))
        self.ecrire("design/jetons.css", PIEGE)
        self.declarer([{"nom": "banc", "chemins": ["essais/**"],
                        "entree": "essais/banc.html", "octets": 5000}], racine_servie=SERVIE)
        servi = self.servi(self.carte(), "banc")
        self.assertEqual((servi["octets"], servi["fichiers"]), (420, 2))


class CartesDImport(BaseServie):
    """Critères 33 et 35, revue : cibles de carte et imports « / », page dedans ou dehors."""

    def viser(self, cle, cible, specificateur, *fichiers, page=f"{SERVIE}/a/i.html",
              source=f"{SERVIE}/a/s.js"):
        """Fichiers visés par source, parmi `fichiers`, chacun son bloc."""
        self.ecrire(page, "<script type=\"importmap\">{\"imports\": {\"%s\": \"%s\"}}</script>\n"
                    % (cle, cible))
        self.ecrire(source, "import \"%s\";\n" % specificateur)
        for f in fichiers:
            self.ecrire(f, "export const x = 1;\n")
        self.declarer([{"nom": "src", "chemins": [source]}]
                      + [{"nom": f, "chemins": [f]} for f in fichiers], racine_servie=SERVIE)
        return sorted(vers for de, vers in couples(self.carte()) if de == "src")

    def test_prefixe_jamais_hors_de_la_racine_servie(self):
        dehors = ("app/hors.js", "hors.js", f"{SERVIE}.js")
        for cible, specificateur in (("/noyau/", "n/../../hors.js"), ("/", "n/../hors.js"),
                                     ("/", "n/../../hors.js"), ("/", "n/")):
            with self.subTest(cible=cible, specificateur=specificateur):
                self.assertEqual(self.viser("n/", cible, specificateur, *dehors), [])

    def test_import_de_la_racine_seule_ne_vise_pas_son_voisin(self):
        self.assertEqual(self.viser("k", "/k.js", "/", f"{SERVIE}.js"), [])

    def test_prefixe_vers_la_racine_servie(self):
        self.assertEqual(self.viser("r/", "/", "r/k.js", f"{SERVIE}/k.js", "k.js"),
                         [f"{SERVIE}/k.js"])

    def test_cible_jamais_repliee_sur_la_racine_du_depot(self):
        self.assertEqual(self.viser("k", "/k.js", "k", "k.js"), [])

    def test_cible_relative_lue_depuis_sa_page(self):
        self.assertEqual(self.viser("k", "./k.js", "k", f"{SERVIE}/a/k.js", f"{SERVIE}/k.js"),
                         [f"{SERVIE}/a/k.js"])

    def test_cible_relative_d_une_page_hors_de_la_racine_servie(self):
        self.assertEqual(self.viser("k", "./k.js", "k", "essais/k.js", f"{SERVIE}/k.js",
                                    page="essais/i.html", source="essais/a.js"), ["essais/k.js"])

    def test_prefixe_relatif_inchange_par_le_champ(self):
        self.assertEqual(self.viser("n/", "./b/", "n/../../../x.js", "app/x.js"), ["app/x.js"])

    def test_carte_et_import_hors_de_la_racine_servie(self):
        for specificateur in ("k", "/k.js"):
            with self.subTest(specificateur=specificateur):
                self.assertEqual(
                    self.viser("k", "/k.js", specificateur, f"{SERVIE}/k.js", "k.js",
                               page="essais/i.html", source="essais/a.js"), [f"{SERVIE}/k.js"])


class BornesDesPrefixes(BaseServie):
    """Critère 35, revue, tour 2 : un préfixe à cible « / » borne sa suite à sa cible ; lui seul."""

    SOURCE = f"{SERVIE}/a/s.js"

    def viser(self, cartes, specificateur, *fichiers, servie=SERVIE):
        """Cibles de SOURCE ; cartes : une carte d'import par page, a/i.html puis b/i.html."""
        for dossier, carte in zip("ab", cartes):
            self.ecrire(f"{SERVIE}/{dossier}/i.html", "<script type=\"importmap\">%s</script>\n"
                        % json.dumps({"imports": carte}))
        self.ecrire(self.SOURCE, "import \"%s\";\n" % specificateur)
        for f in fichiers:
            self.ecrire(f, "export const x = 1;\n")
        self.declarer([{"nom": "src", "chemins": [self.SOURCE]}]
                      + [{"nom": f, "chemins": [f]} for f in fichiers], racine_servie=servie)
        return sorted(vers for de, vers in couples(self.carte()) if de == "src")

    def test_cle_exacte_vers_la_racine_servie_ne_vise_pas_son_voisin(self):
        for cible in ("/", "/.", "/noyau/.."):
            with self.subTest(cible=cible):
                self.assertEqual(self.viser([{"k": cible}], "k", f"{SERVIE}.js"), [])

    def test_double_barre_apres_un_prefixe_ne_sort_pas(self):
        self.assertEqual(self.viser([{"n/": "/noyau/"}], "n//../../hors.js", "app/hors.js"), [])

    def test_suite_bornee_a_la_cible_pas_a_la_racine_servie(self):
        self.assertEqual(self.viser([{"n/": "/l/"}], "n/../z.js", f"{SERVIE}/z.js"), [])
        self.assertEqual(self.viser([{"n/": "/l/"}], "n/../z.js", "z.js", servie="."), [])

    def test_sans_le_champ_la_suite_n_est_pas_bornee(self):
        self.assertEqual(self.viser([{"n/": "/l/"}], "n/../z.js", "z.js", servie=None), ["z.js"])

    def test_la_premiere_page_l_emporte_avec_sa_borne(self):
        cartes = [{"n/": "./l/"}, {"n/": "/l/"}]
        propre, commun = f"{SERVIE}/a/l/k.js", f"{SERVIE}/l/k.js"
        self.assertEqual(self.viser(cartes, "n/k.js", propre, commun), [propre])
        self.assertEqual(self.viser(cartes, "n/../z.js", f"{SERVIE}/a/z.js"),
                         [f"{SERVIE}/a/z.js"])

    def test_une_borne_ne_vaut_que_pour_son_prefixe(self):
        self.assertEqual(self.viser([{"n/": "./l/", "m/": "/m/"}], "n/../z.js",
                                    f"{SERVIE}/a/z.js"), [f"{SERVIE}/a/z.js"])

    def test_pas_de_repli_sur_un_prefixe_plus_court(self):
        self.assertEqual(self.viser([{"n/": "./l/", "n/x/": "/q/"}], "n/x/../z.js",
                                    f"{SERVIE}/a/l/z.js", f"{SERVIE}/z.js"), [])


class Sortie(BaseServie):
    """Critère 36 : la ligne « Racine servie », la clé JSON."""

    def test_texte_exact_et_derniere_de_la_section(self):
        self.chiffre(racine_servie=SERVIE)
        texte = self.sortie()
        self.assertEqual(texte.splitlines().count(LIGNE_36), 1, texte)
        self.assertEqual(self.section_servi(texte)[-1], LIGNE_36)

    def test_une_seule_ligne_de_plus(self):
        self.chiffre()
        sans = self.sortie().splitlines()
        self.chiffre(racine_servie=SERVIE)
        avec = self.sortie().splitlines()
        self.assertEqual(len(avec), len(sans) + 1)

    def test_absente_si_aucun_bloc_n_a_d_entree(self):
        self.ecrire(f"{SERVIE}/a.txt", "a\n")
        self.declarer([{"nom": "tout", "chemins": ["app/**"]}], racine_servie=SERVIE)
        texte = self.sortie()
        self.assertNotIn("Racine servie", texte)
        self.assertNotIn("Non compté", texte)

    def test_racine_du_depot_nommee(self):
        self.chiffre(racine_servie=".")
        self.assertIn("Racine servie : . (racine du dépôt). Non compté : ", self.sortie())

    def test_cle_json_presente_meme_sans_bloc_a_entree(self):
        self.ecrire(f"{SERVIE}/a.txt", "a\n")
        self.declarer([{"nom": "tout", "chemins": ["app/**"]}], racine_servie=SERVIE)
        self.assertEqual(self.carte().get("racine_servie"), SERVIE)

    def test_cle_json_et_ligne_mises_en_forme(self):
        for valeur in ("app/ecrans/", "./app/ecrans", "app/ecrans"):
            with self.subTest(valeur=valeur):
                self.chiffre(racine_servie=valeur)
                self.assertEqual(self.carte().get("racine_servie"), SERVIE)
                self.assertEqual(self.section_servi(self.sortie())[-1], LIGNE_36)


if __name__ == "__main__":
    unittest.main()
