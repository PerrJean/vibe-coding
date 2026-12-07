// La couche de projet (ecrans.json, à la racine du projet) : lecture et contrôle. L'outil ne devine aucun champ :
// un champ manquant ou vide se rend dans `manques`, que la session demande à l'utilisateur avant de mesurer.
import { readFileSync } from 'node:fs';

export const PROFILS_ECRITS = ['telephone'];

const vide = (v) => v === undefined || v === null || v === '' || (Array.isArray(v) && !v.length);
const estTexte = (v) => typeof v === 'string' && v.trim() !== '';

/**
 * Contrôle une couche déjà lue. Rend `manques` (à demander), `erreurs` (à corriger dans le fichier) et `avis`.
 * @param {any} c
 * @param {{ pourMesurer?: boolean }} [reglages] sans `pourMesurer`, servir et écrans peuvent attendre
 */
export function controlerCouche(c, { pourMesurer = true } = {}) {
  const manques = [], erreurs = [];
  if (!c || typeof c !== 'object') return { manques: [], erreurs: ['ecrans.json n\'est pas un objet JSON'], avis: [] };
  if (vide(c.profils) || typeof c.profils !== 'object') manques.push('profils : les appareils servis, par exemple { "telephone": { … } }');
  for (const [nom, p] of Object.entries(c.profils ?? {})) {
    if (!PROFILS_ECRITS.includes(nom)) erreurs.push(`profils.${nom} : profil non écrit (écrits : ${PROFILS_ECRITS.join(', ')}) ; un profil s'écrit avec un écran pour l'essayer`);
    if (!estTexte(p?.mode)) manques.push(`profils.${nom}.mode : « pwa-android » ou « navigateur »`);
    if (!estTexte(p?.donnees_tailles)) manques.push(`profils.${nom}.donnees_tailles : par exemple « fr-2026-11 » ou « monde-2026-11 »`);
    if (p?.mode === 'navigateur' && (!p.fenetre?.largeur || !p.fenetre?.hauteur || !estTexte(p.fenetre?.mesuree_le))) {
      manques.push(`profils.${nom}.fenetre : largeur, hauteur et date de la fenêtre mesurée sur un téléphone (innerWidth, innerHeight à l'ouverture)`);
    }
  }
  if (pourMesurer) {
    if (!estTexte(c.servir?.adresse)) manques.push('servir.adresse : l\'adresse de l\'app servie sur données fictives');
    if (vide(c.ecrans)) manques.push('ecrans : au moins un écran { "nom", "chemin" }');
  }
  for (const [i, e] of (c.ecrans ?? []).entries()) {
    if (!estTexte(e?.nom) || typeof e?.chemin !== 'string') erreurs.push(`ecrans[${i}] : « nom » et « chemin » sont requis`);
    for (const [j, s] of (e?.etats ?? []).entries()) {
      const ok = estTexte(s?.nom) && (Array.isArray(s?.clics) || typeof s?.chemin === 'string') && (s?.clics === undefined || Array.isArray(s.clics));
      if (!ok) erreurs.push(`ecrans[${i}].etats[${j}] : « nom », et « clics » (liste de sélecteurs) ou « chemin » (adresse de l'état), sont requis`);
    }
    if (e?.longueur_variable !== undefined && !estTexte(e.longueur_variable)) erreurs.push(`ecrans[${i}].longueur_variable : la raison, en une phrase`);
  }
  for (const [i, s] of (c.surcharges ?? []).entries()) {
    if (!estTexte(s?.regle) || !estTexte(s?.decision)) erreurs.push(`surcharges[${i}] : « regle » et « decision » (fiche du registre) sont requis`);
  }
  for (const [i, r] of (c.regles_projet ?? []).entries()) {
    if (/^F\d+$/.test(r?.id ?? '')) erreurs.push(`regles_projet[${i}] : l'identifiant ${r.id} est celui d'une règle du tronc ; en prendre un propre au projet`);
  }
  const avis = [];
  if (!estTexte(c.verification)) avis.push('verification : commande de vérification du projet absente ; la fin de la skill la demandera');
  return { manques, erreurs, avis };
}

/** Lit et contrôle ecrans.json. */
export function lireCouche(chemin, reglages) {
  let c;
  try { c = JSON.parse(readFileSync(chemin, 'utf8')); } catch (e) {
    return { couche: null, manques: [], erreurs: [`${chemin} : ${e.code === 'ENOENT' ? 'absent (le créer depuis gabarit-ecrans.json)' : e.message}`], avis: [] };
  }
  return { couche: c, ...controlerCouche(c, reglages) };
}

/** Les sélecteurs de remplacement de la couche, pour releverEcran(). Champs absents : attributs data-ecran-*. */
export const reperesDe = (c) => Object.fromEntries(Object.entries(c?.reperes ?? {}).filter(([, v]) => estTexte(v)));
