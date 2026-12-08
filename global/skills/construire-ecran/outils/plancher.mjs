// Le plancher d'un profil d'appareil : la plus grande taille d'écran (en surface) qui couvre au moins
// `couverture_visee` % des tailles détaillées du marché (logique 80/20), puis la fenêtre selon le mode (PWA installée :
// barres système retirées ; navigateur : fenêtre mesurée, lue dans ecrans.json). Les données vivent dans
// ../donnees/ecrans-<appareil>-<région>-<mois>.json : un fichier plus récent déplace le plancher sans toucher au code.
// Usage : node plancher.mjs [--donnees <fichier.json> | --tailles <fr-2026-11>]
import { readFileSync, realpathSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

/** Vrai si le module `url` est le script lancé, même par un lien (jonction de ~/.claude/skills) : chemins réels comparés. */
export function estLance(url) {
  if (!process.argv[1]) return false;
  try { return realpathSync(process.argv[1]) === realpathSync(fileURLToPath(url)); } catch { return false; }
}

const DONNEES = fileURLToPath(new URL('../donnees/', import.meta.url));
const lireJson = (f) => JSON.parse(readFileSync(f, 'utf8'));

/** Le fichier de tailles d'un profil : `fr-2026-11` → donnees/ecrans-mobile-fr-2026-11.json. */
export const fichierTailles = (cle, appareil = 'mobile') => `${DONNEES}ecrans-${appareil}-${cle}.json`;

/** Les tailles détaillées : { largeur, hauteur, part }. */
export function tailles(donnees) {
  return Object.entries(donnees.parts).map(([cle, part]) => {
    const [largeur, hauteur] = cle.split('x').map(Number);
    return { largeur, hauteur, part };
  });
}

/** Part (en % des tailles détaillées) des écrans au moins aussi larges ET aussi hauts que `l` × `h`. */
export function couverture(liste, l, h) {
  const total = liste.reduce((s, t) => s + t.part, 0);
  const ok = liste.filter((t) => t.largeur >= l && t.hauteur >= h).reduce((s, t) => s + t.part, 0);
  return (100 * ok) / total;
}

/** L'écran plancher : parmi les tailles détaillées, la plus grande dont la couverture atteint la cible. */
export function plancher(donnees) {
  const liste = tailles(donnees);
  const candidats = liste.map((t) => ({ ...t, couverture: couverture(liste, t.largeur, t.hauteur) }))
    .filter((t) => t.couverture >= donnees.couverture_visee)
    .sort((a, b) => b.largeur * b.hauteur - a.largeur * a.hauteur || b.couverture - a.couverture);
  if (!candidats.length) throw new Error(`aucune taille ne couvre ${donnees.couverture_visee} %`);
  const { largeur, hauteur, couverture: c } = candidats[0];
  return { ecran: { largeur, hauteur }, couverture: c, detaille: liste.reduce((s, t) => s + t.part, 0) };
}

/**
 * La fenêtre de mesure d'un profil déclaré dans ecrans.json.
 * @param {{ mode: string, donnees_tailles: string, fenetre?: { largeur: number, hauteur: number, mesuree_le?: string } }} profil
 * @param {{ modes?: object, donnees?: object }} [sources] pour les tests : données déjà lues
 */
export function fenetreDuProfil(profil, sources = {}) {
  const modes = sources.modes ?? lireJson(`${DONNEES}modes-telephone.json`).modes;
  const mode = modes[profil.mode];
  if (!mode) throw new Error(`mode « ${profil.mode} » inconnu (connus : ${Object.keys(modes).join(', ')})`);
  const donnees = sources.donnees ?? lireJson(fichierTailles(profil.donnees_tailles));
  const p = plancher(donnees);
  if (mode.fenetre_mesuree) {
    const f = profil.fenetre;
    if (!f?.largeur || !f?.hauteur || !f?.mesuree_le) throw new Error(`mode ${profil.mode} : la fenêtre se mesure (largeur, hauteur, mesuree_le dans ecrans.json)`);
    return { ...p, fenetre: { width: f.largeur, height: f.hauteur }, origine: `fenêtre mesurée le ${f.mesuree_le}` };
  }
  return { ...p, fenetre: { width: p.ecran.largeur, height: p.ecran.hauteur - mode.barre_etat - mode.barre_navigation },
    origine: `écran moins les barres système (${mode.barre_etat} + ${mode.barre_navigation} px)` };
}

if (estLance(import.meta.url)) {
  const args = process.argv.slice(2);
  const opt = (n) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : undefined; };
  const fichier = opt('--donnees') ?? fichierTailles(opt('--tailles') ?? 'fr-2026-11');
  const donnees = lireJson(fichier);
  const liste = tailles(donnees);
  const p = plancher(donnees);
  console.log(`${donnees.region ?? ''}, ${donnees.appareil ?? ''} : tailles détaillées ${p.detaille.toFixed(2)} % du marché (${donnees.source}, ${donnees.releve})`);
  for (const t of [...liste].sort((a, b) => a.largeur * a.hauteur - b.largeur * b.hauteur)) {
    console.log(`  ${t.largeur} × ${t.hauteur} ou plus grand : ${couverture(liste, t.largeur, t.hauteur).toFixed(1)} %`);
  }
  console.log(`Plancher (${donnees.couverture_visee} %) : écran ${p.ecran.largeur} × ${p.ecran.hauteur}, couvre ${p.couverture.toFixed(1)} % des tailles détaillées`);
}
