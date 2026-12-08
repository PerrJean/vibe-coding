"""Contrôle la ligne « Version X.Y » des skills de global/skills/ entre deux commits.

    python outils/controler_versions_skills.py [--base REF] [--tete REF]

Agit sur le dépôt git du dossier courant et lit tout dans les commits, jamais sur le disque.
Tête par défaut : HEAD. Base par défaut : git merge-base <tete> origin/main, ou le premier
parent de la tête si cette base vaut la tête.
Refuse :
- un SKILL.md de la tête dont la première ligne non vide sous le premier titre « # » n'est
  pas « Version X.Y », seule ;
- une skill dont un fichier diffère entre base et tête sans montée d'un pas, mineure
  (X.(Y+1)) ou majeure ((X+1).0), depuis la version de la base ;
- une skill modifiée que la section « ## À paraître » de CHANGELOG.md ne cite pas
  sous la forme « <skill> X.Y » ou « <skill>, version X.Y ».
Codes : 0 accepté, 1 refusé, 2 erreur d'usage ou de git.
"""
import argparse
import re
import subprocess
import sys

DOSSIER = "global/skills/"
VERSION = re.compile(r"^Version (\d+)\.(\d+)$")
SECTION = "## À paraître"
REGLE = ("Règle : version mineure, X.Y vers X.(Y+1), pour un ajout, une précision, une "
         "correction ; majeure, X.Y vers (X+1).0, quand une session ou un projet doit faire "
         "autrement (étape retirée ou renumérotée, fichier produit au format changé).")


class ErreurGit(Exception):
    """Commande git en échec, ou référence introuvable."""


def git(racine, *args):
    """Rend la sortie de git, décodée en UTF-8."""
    commande = ["git"] + (["-C", racine] if racine else []) + list(args)
    try:
        resultat = subprocess.run(commande, capture_output=True)
    except OSError as erreur:
        raise ErreurGit("git introuvable : %s" % erreur)
    if resultat.returncode != 0:
        message = resultat.stderr.decode("utf-8", "replace").strip()
        raise ErreurGit("git %s : %s" % (" ".join(args), message or "échec"))
    return resultat.stdout.decode("utf-8", "replace")


def commit(racine, ref):
    """Rend le SHA complet du commit désigné par ref."""
    try:
        return git(racine, "rev-parse", "--verify", "--quiet", ref + "^{commit}").strip()
    except ErreurGit:
        raise ErreurGit("référence introuvable ou qui n'est pas un commit : %s" % ref)


def base_par_defaut(racine, tete):
    """Rend merge-base(tete, origin/main), ou le premier parent si elle vaut la tête."""
    try:
        origine = commit(racine, "refs/remotes/origin/main")
    except ErreurGit:
        raise ErreurGit("origin/main introuvable : récupérez-la (git fetch origin main) "
                        "ou donnez la base par --base REF")
    base = git(racine, "merge-base", tete, origine).strip()
    if base != tete:
        return base
    try:
        return commit(racine, tete + "^1")
    except ErreurGit:
        raise ErreurGit("la tête vaut origin/main et n'a pas de parent : donnez --base REF")


def fichiers(racine, rev):
    """Rend les chemins suivis sous global/skills/ dans rev."""
    sortie = git(racine, "ls-tree", "-r", "-z", "--name-only", rev, "--", DOSSIER)
    return [c for c in sortie.split("\0") if c]


def lire(racine, rev, chemin):
    """Rend le texte du fichier chemin dans rev, ou None s'il n'y est pas."""
    try:
        return git(racine, "show", "%s:%s" % (rev, chemin))
    except ErreurGit:
        return None


def skills_presentes(racine, rev):
    """Rend {nom: chemin de SKILL.md} des skills de rev."""
    trouvees = {}
    for chemin in fichiers(racine, rev):
        morceaux = chemin.split("/")
        if len(morceaux) == 4 and morceaux[3] == "SKILL.md":
            trouvees[morceaux[2]] = chemin
    return trouvees


def skills_modifiees(racine, base, tete):
    """Rend les noms des skills dont un fichier diffère entre base et tête."""
    sortie = git(racine, "diff", "--name-only", "-z", base, tete, "--", DOSSIER)
    noms = set()
    for chemin in (c for c in sortie.split("\0") if c):
        morceaux = chemin.split("/")
        if len(morceaux) >= 4:
            noms.add(morceaux[2])
    return sorted(noms)


def ligne_version(texte):
    """Rend (première ligne non vide sous le premier titre « # », ou None, version ou None)."""
    lignes = [l[:-1] if l.endswith("\r") else l for l in texte.split("\n")]
    debut = 0
    if lignes and lignes[0] == "---":
        fin = next((i for i in range(1, len(lignes)) if lignes[i] == "---"), None)
        debut = fin + 1 if fin is not None else 0
    titre = next((i for i in range(debut, len(lignes)) if lignes[i].startswith("# ")), None)
    if titre is None:
        return None, None
    ligne = next((l for l in lignes[titre + 1:] if l.strip()), None)
    trouve = VERSION.match(ligne) if ligne is not None else None
    return ligne, (int(trouve.group(1)), int(trouve.group(2))) if trouve else None


def texte_version(version):
    return "%d.%d" % version


def controler_forme(racine, tete, presentes):
    """Rend (refus, {nom: version}) pour chaque SKILL.md de la tête."""
    refus, versions = [], {}
    for nom, chemin in sorted(presentes.items()):
        ligne, version = ligne_version(lire(racine, tete, chemin) or "")
        if version is not None:
            versions[nom] = version
        elif ligne is None:
            refus.append("REFUS : `%s` : aucune ligne « Version X.Y » sous le titre de %s"
                         % (nom, chemin))
        else:
            refus.append("REFUS : `%s` : la ligne sous le titre de %s doit être « Version X.Y »"
                         " seule, trouvé « %s »" % (nom, chemin, ligne.strip()))
    return refus, versions


def pas(ancienne, nouvelle):
    """Rend « mineure », « majeure » ou None selon le pas de ancienne à nouvelle."""
    if nouvelle == (ancienne[0], ancienne[1] + 1):
        return "mineure"
    if nouvelle == (ancienne[0] + 1, 0):
        return "majeure"
    return None


def controler_montee(nom, ancienne, nouvelle, existait):
    """Rend (refus ou None, ligne de bilan) pour une skill modifiée."""
    if ancienne is None:
        sorte = "sans version valide à la base" if existait else "nouvelle"
        return None, "`%s` : %s, %s" % (nom, texte_version(nouvelle), sorte)
    avant, apres = texte_version(ancienne), texte_version(nouvelle)
    sorte = pas(ancienne, nouvelle)
    if sorte is not None:
        return None, "`%s` : %s → %s, %s" % (nom, avant, apres, sorte)
    if ancienne == nouvelle:
        return "REFUS : `%s` modifiée, version %s inchangée" % (nom, avant), None
    attendu = "%d.%d ou %d.0" % (ancienne[0], ancienne[1] + 1, ancienne[0] + 1)
    return ("REFUS : `%s` modifiée, version %s → %s : un seul pas, %s"
            % (nom, avant, apres, attendu)), None


def section_a_paraitre(texte):
    """Rend le texte de la section « ## À paraître », ou None si elle manque."""
    lignes = texte.split("\n")
    debut = next((i for i, l in enumerate(lignes) if l.rstrip() == SECTION), None)
    if debut is None:
        return None
    fin = next((i for i in range(debut + 1, len(lignes)) if lignes[i].startswith("## ")),
               len(lignes))
    return "\n".join(lignes[debut + 1:fin])


def citee(section, nom, version):
    """Dit si la section cite « <nom> X.Y » ou « <nom>, version X.Y »."""
    numero = re.escape(texte_version(version))
    motif = (r"(?<![\w-])(`?)" + re.escape(nom) + r"\1(?: |, version )" + numero
             + r"(?!\d|\.\d)")
    return re.search(motif, section) is not None


def controler_changelog(racine, tete, a_citer):
    """Rend les refus pour les skills {nom: version} absentes de « À paraître »."""
    if not a_citer:
        return []
    section = section_a_paraitre(lire(racine, tete, "CHANGELOG.md") or "")
    if section is None:
        return ["REFUS : CHANGELOG.md de la tête sans section « %s » : %s à y citer"
                % (SECTION, ", ".join("`%s %s`" % (n, texte_version(v))
                                      for n, v in sorted(a_citer.items())))]
    return ["REFUS : `%s` %s non citée dans la section « %s » de CHANGELOG.md "
            "(attendu : « %s %s » ou « %s, version %s »)"
            % (nom, texte_version(v), SECTION, nom, texte_version(v), nom, texte_version(v))
            for nom, v in sorted(a_citer.items()) if not citee(section, nom, v)]


def controler(racine, base, tete):
    """Rend (refus, lignes de bilan) entre base et tête."""
    presentes = skills_presentes(racine, tete)
    refus, versions = controler_forme(racine, tete, presentes)
    anciennes = skills_presentes(racine, base)
    bilan, a_citer, refus_montee = [], {}, []
    for nom in skills_modifiees(racine, base, tete):
        if nom not in presentes or nom not in versions:
            continue
        texte_base = lire(racine, base, anciennes[nom]) if nom in anciennes else None
        ancienne = ligne_version(texte_base)[1] if texte_base is not None else None
        echec, ligne = controler_montee(nom, ancienne, versions[nom], texte_base is not None)
        if echec:
            refus_montee.append(echec)
        else:
            bilan.append(ligne)
        a_citer[nom] = versions[nom]
    if refus_montee:
        refus_montee.append(REGLE)
    refus += refus_montee + controler_changelog(racine, tete, a_citer)
    return refus, bilan, sorted(a_citer)


def arguments():
    analyseur = argparse.ArgumentParser(
        description="Contrôle la ligne Version des skills de global/skills/ entre deux commits.")
    analyseur.add_argument("--base", help="commit de base (défaut : départ de la tête sur "
                                          "origin/main, ou son premier parent)")
    analyseur.add_argument("--tete", default="HEAD", help="commit contrôlé (défaut : HEAD)")
    return analyseur.parse_args()


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    args = arguments()
    try:
        racine = git(None, "rev-parse", "--show-toplevel").strip()
        tete = commit(racine, args.tete)
        base = commit(racine, args.base) if args.base else base_par_defaut(racine, tete)
        courte_base = git(racine, "rev-parse", "--short", base).strip()
        courte_tete = git(racine, "rev-parse", "--short", tete).strip()
        refus, bilan, controlees = controler(racine, base, tete)
    except ErreurGit as erreur:
        print("ERREUR : %s" % erreur, file=sys.stderr)
        return 2
    entete = "versions des skills : base %s, tête %s" % (courte_base, courte_tete)
    if refus:
        for ligne in refus:
            print(ligne)
        print("%s : refusé, %d refus" % (entete, len([r for r in refus if r != REGLE])))
        return 1
    if not controlees:
        print("%s : aucune skill modifiée, accepté" % entete)
        return 0
    for ligne in bilan:
        print("  " + ligne)
    print("%s : %d skill(s) contrôlée(s), accepté" % (entete, len(controlees)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
