"""Tests de outils/carte.py et imports.py : import maps, scripts modules en ligne, commentaires
HTML et JS, imports de types (critères 16 et 17 de registre/0049).

Chaque source et chaque cible a son bloc : un import résolu se lit dans « dependances » comme
un couple (source, cible) et sa ligne.
"""
import ast
import json
import unittest

from aide_carte import BaseEnProcessus
from test_carte_decoupe import OUTILS

CARTE = {"imports": {"exact": "./c/exact.js", "pre/": "./c/pre/", "pre/long/": "./c/long/",
                     "pre/exact": "./c/gagne.js", "sansbarre/": "./c/sb",
                     "abs": "/racine/abs.js", "remonte": "../racine/rem.js",
                     "suffixe": "./c/suf", "schema": "https://cdn.example/s.js",
                     "double": "//cdn.example/d.js", "forme": "c/nu.js"},
         "scopes": {"/": {"portee": "./c/portee.js"}}}
CIBLES = {"t_exact": "pages/c/exact.js", "t_pre": "pages/c/pre/y.js",
          "t_long": "pages/c/long/x.js", "t_gagne": "pages/c/gagne.js",
          "t_court": ["pages/c/pre/long/x.js", "pages/c/pre/exact.js"],
          "t_sb": "pages/c/sbq.js", "t_abs": "racine/abs.js", "t_rem": "racine/rem.js",
          "t_suf": "pages/c/suf.js",
          "t_ign": ["pages/c/nu.js", "c/nu.js", "pages/c/portee.js", "pages/c/s.js"]}
SOURCES = {"u_exact": "// exact\nimport { e } from \"exact\";\n",
           "u_pre": "import { y } from \"pre/y.js\";\n",
           "u_long": "import \"pre/long/x.js\";\n",
           "u_gagne": "import \"pre/exact\";\n",
           "u_sb": "import \"sansbarre/q.js\";\n",
           "u_abs": "import \"abs\";\n",
           "u_rem": "import \"remonte\";\n",
           "u_suf": "import \"suffixe\";\n",
           "u_schema": "import \"schema\";\nimport \"double\";\n",
           "u_forme": "import \"forme\";\n",
           "u_portee": "import \"portee\";\n",
           "u_inconnu": "import \"inconnu\";\nimport \"c/nu.js\";\n"}


def couples(carte):
    return {(d["de"], d["vers"]): d["ligne"] for d in carte["dependances"]}


class CartesDImport(BaseEnProcessus):
    """Critère 16 : clé exacte, préfixes, cibles, scopes ignorés, spécificateur sans clé."""

    def setUp(self):
        super().setUp()
        self.ecrire("pages/index.html", "<!doctype html>\n<script type=\"importmap\">\n"
                    + json.dumps(CARTE) + "\n</script>\n")
        blocs = [{"nom": "page", "chemins": ["pages/index.html"]}]
        for nom, chemins in CIBLES.items():
            chemins = chemins if isinstance(chemins, list) else [chemins]
            for chemin in chemins:
                self.ecrire(chemin, "export const x = 1;\n")
            blocs.append({"nom": nom, "chemins": chemins})
        for nom, contenu in SOURCES.items():
            self.ecrire(f"{nom}/a.js", contenu)
            blocs.append({"nom": nom, "chemins": [f"{nom}/**"]})
        self.declarer(blocs)
        self.deps = couples(self.carte())

    def vers(self, source):
        return {v for (d, v) in self.deps if d == source}

    def test_cle_exacte(self):
        self.assertEqual(self.deps.get(("u_exact", "t_exact")), 2, self.deps)

    def test_exacte_avant_prefixe_et_plus_long_prefixe_d_abord(self):
        self.assertEqual(self.vers("u_pre"), {"t_pre"})
        self.assertEqual(self.vers("u_long"), {"t_long"})
        self.assertEqual(self.vers("u_gagne"), {"t_gagne"})

    def test_prefixe_dont_la_cible_ne_finit_pas_par_barre_ignore(self):
        self.assertEqual(self.vers("u_pre"), {"t_pre"})
        self.assertEqual(self.vers("u_sb"), set())

    def test_cibles_relative_au_html_montante_et_absolue(self):
        self.assertEqual(self.vers("u_abs"), {"t_abs"})
        self.assertEqual(self.vers("u_rem"), {"t_rem"})

    def test_cible_passe_par_les_suffixes(self):
        self.assertEqual(self.vers("u_suf"), {"t_suf"})

    def test_cibles_a_schema_double_barre_ou_autre_forme_ignorees(self):
        self.assertIn(("u_exact", "t_exact"), self.deps)
        self.assertEqual(self.vers("u_schema"), set())
        self.assertEqual(self.vers("u_forme"), set())

    def test_scopes_ignores(self):
        self.assertIn(("u_exact", "t_exact"), self.deps)
        self.assertEqual(self.vers("u_portee"), set())

    def test_specificateur_nu_sans_cle_ignore(self):
        self.assertIn(("u_exact", "t_exact"), self.deps)
        self.assertEqual(self.vers("u_inconnu"), set())


class CartesReunies(BaseEnProcessus):
    """Critère 16 : cartes de tous les HTML réunies par ordre de chemin, la première l'emporte ;
    JSON illisible ignoré, code 0."""

    def setUp(self):
        super().setUp()
        self.ecrire("0/index.html", "<script type=\"importmap\">{\"imports\": {\"k\": "
                                    "\"./k.js\"</script>\n")
        self.ecrire("a/index.html", "<script type=\"importmap\">"
                    + json.dumps({"imports": {"k": "./k.js"}}) + "</script>\n")
        self.ecrire("b/index.html", "<script type=\"importmap\">"
                    + json.dumps({"imports": {"k": "./k.js", "k2": "./k2.js"}}) + "</script>\n")
        for chemin in ("0/k.js", "a/k.js", "b/k.js", "b/k2.js"):
            self.ecrire(chemin, "export const k = 1;\n")
        self.ecrire("u/x.js", "import \"k\";\nimport \"k2\";\n")
        self.declarer([{"nom": "u", "chemins": ["u/**"]},
                       {"nom": "pages", "chemins": ["*/index.html"]},
                       {"nom": "zk", "chemins": ["0/k.js"]}, {"nom": "ak", "chemins": ["a/k.js"]},
                       {"nom": "bk", "chemins": ["b/k.js"]},
                       {"nom": "bk2", "chemins": ["b/k2.js"]}])

    def test_union_la_premiere_l_emporte(self):
        deps = couples(self.carte())
        self.assertEqual({v for (d, v) in deps if d == "u"}, {"ak", "bk2"}, deps)

    def test_json_illisible_ignore_code_zero(self):
        self.verifier_code(0)
        deps = couples(self.carte())
        self.assertIn(("u", "ak"), deps)
        self.assertNotIn(("u", "zk"), deps)

    def test_json_trop_profond_ignore_code_zero(self):
        """Revue 0049 : une carte imbriquée au point de dépasser la récursion est ignorée."""
        self.ecrire("00/index.html", "<script type=\"importmap\">" + "[" * 200000 + "]" * 200000
                    + "</script>\n")
        self.verifier_code(0)
        self.assertIn(("u", "ak"), couples(self.carte()))


class HtmlEnLigneEtCommentaires(BaseEnProcessus):
    """Critère 16 : module en ligne analysé comme du JS, script classique non ; rien entre
    <!-- et --> ne compte."""

    def test_module_en_ligne_relatif_au_html_aux_lignes_du_html(self):
        self.ecrire("pages/p.html", "<!doctype html>\n<script type=\"module\">\n// en ligne\n"
                    "import { a } from \"./mod/a.js\";\n</script>\n<script>\n"
                    "import { b } from \"./mod/b.js\";\n</script>\n")
        for chemin in ("pages/mod/a.js", "pages/mod/b.js", "mod/a.js"):
            self.ecrire(chemin, "export const a = 1;\n")
        self.declarer([{"nom": "page", "chemins": ["pages/p.html"]},
                       {"nom": "ma", "chemins": ["pages/mod/a.js"]},
                       {"nom": "mb", "chemins": ["pages/mod/b.js"]},
                       {"nom": "faux", "chemins": ["mod/a.js"]}])
        deps = couples(self.carte())
        self.assertEqual({(d, v): l for (d, v), l in deps.items() if d == "page"},
                         {("page", "ma"): 4}, deps)

    def test_commentaires_html_ne_comptent_pas(self):
        self.ecrire("pages/q.html", "<!doctype html>\n"
                    "<!-- <script src=\"./x/cache.js\"></script>\n"
                    "<a href=\"./x/lien.html\">lien</a> -->\n"
                    "<!-- <script type=\"importmap\">{\"imports\": {\"cle\": \"./x/carte.js\"}}"
                    "</script> -->\n"
                    "<!-- <script type=\"module\">import \"./x/mod.js\";</script> -->\n"
                    "<script src=\"./x/vu.js\"></script>\n")
        cibles = {"cache": "pages/x/cache.js", "lien": "pages/x/lien.html",
                  "carte": "pages/x/carte.js", "mod": "pages/x/mod.js", "vu": "pages/x/vu.js"}
        for chemin in cibles.values():
            self.ecrire(chemin, "x\n")
        self.ecrire("u/a.js", "import \"cle\";\n")
        self.declarer([{"nom": "page", "chemins": ["pages/q.html"]},
                       {"nom": "u", "chemins": ["u/**"]}]
                      + [{"nom": n, "chemins": [c]} for n, c in cibles.items()])
        deps = couples(self.carte())
        self.assertEqual({k: l for k, l in deps.items() if k[0] in ("page", "u")},
                         {("page", "vu"): 6}, deps)


class CommentairesEtTypesJs(BaseEnProcessus):
    """Critère 17 : commentaires, chaînes, numéros de ligne, imports de types."""

    SOURCES = {
        "s_com/a.js": "// import \"../t/ligne.js\";\n"
                      "/* import { x } from \"../t/bloc.js\";\n"
                      "   require(\"../t/bloc2.js\") */\n"
                      "/** @type {import('../t/jsdoc.js').T} */\n"
                      "/**\n * @import { U } from \"../t/jsdocimp.js\"\n */\n"
                      "import { vrai } from \"../t/vrai.js\";\n",
        "s_chaine/a.js": "const u = \"https://x.example/\"; import { z } from \"../t/z.js\";\n"
                         "const s = '/*'; import { y } from \"../t/y.js\"; "
                         "// import \"../t/w.js\";\n"
                         "const g = `*/ //`; import { q } from \"../t/q.js\";\n"
                         "const e = \"a\\\"//b\"; import { e2 } from \"../t/e2.js\";\n",
        "s_type/a.ts": "import type { T } from \"../t/type\";\n"
                       "export type { U } from \"../t/etype\";\n"
                       "import { type A } from \"../t/ta\";\n"
                       "import { type B, c } from \"../t/tb\";\n",
        "s_type2/a.ts": "export { a, b }\n"
                        "import type { T2 } from \"../t/type2\";\n",
    }
    CIBLES = ("ligne.js", "bloc.js", "bloc2.js", "jsdoc.js", "jsdocimp.js", "vrai.js", "z.js",
              "y.js", "w.js", "q.js", "type.ts", "etype.ts", "ta.ts", "tb.ts", "e2.js", "type2.ts")

    def setUp(self):
        super().setUp()
        for chemin, contenu in self.SOURCES.items():
            self.ecrire(chemin, contenu)
        blocs = [{"nom": c.split("/")[0], "chemins": [c]} for c in self.SOURCES]
        for cible in self.CIBLES:
            self.ecrire(f"t/{cible}", "export const x = 1;\n")
            blocs.append({"nom": cible.split(".")[0], "chemins": [f"t/{cible}"]})
        self.declarer(blocs)
        self.deps = couples(self.carte())

    def de(self, source):
        return {v: l for (d, v), l in self.deps.items() if d == source}

    def test_commentaires_retires_lignes_gardees(self):
        self.assertEqual(self.de("s_com"), {"vrai": 8})

    def test_chaines_n_ouvrent_aucun_commentaire(self):
        self.assertEqual(self.de("s_chaine"), {"z": 1, "y": 2, "q": 3, "e2": 4})

    def test_imports_de_types(self):
        self.assertEqual(self.de("s_type"), {"ta": 3, "tb": 4})

    def test_type_seul_apres_un_export_sans_from(self):
        """Revue 0049 : « export { a, b } » ne fait pas compter l'import de type qui suit."""
        self.assertEqual(self.de("s_type2"), {})

    def test_limite_ecrite_dans_l_entete(self):
        chemin = OUTILS / "imports.py"
        entete = ast.get_docstring(ast.parse(chemin.read_text(encoding="utf-8"))) or ""
        self.assertIn("expression régulière", entete.lower())


if __name__ == "__main__":
    unittest.main()
