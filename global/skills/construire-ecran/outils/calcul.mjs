// Calculs du budget d'écran, sans DOM et sans dépendance : analyse d'un relevé (releve.js), constats par règle
// (references/regles.md), message de construction. Testé par evals/calcul.test.mjs sur des relevés fabriqués.

/** Règles mesurées par l'outil : statut par défaut du tronc, niveau de preuve, profils, seuil. Le texte, les sources
 *  et les règles vérifiées à l'œil sont dans references/regles.md ; evals/calcul.test.mjs vérifie l'accord. */
export const REGLES = {
  F1: { statut: 'interdit', niveau: 'Étude', profils: 'tous' },
  F2: { statut: 'interdit', niveau: 'Observation', profils: 'tous' },
  F3: { statut: 'repère', niveau: 'Avis', profils: 'tous', seuil: 16 },
  F4: { statut: 'repère', niveau: 'Hypothèse', profils: 'tous', seuil: 20 },
  F5: { statut: 'déconseillé', niveau: 'Avis', profils: 'tous', seuil: 1 },
  F6: { statut: 'déconseillé', niveau: 'Étude', profils: ['telephone'], seuil: 25 },
  F7: { statut: 'déconseillé', niveau: 'Avis', profils: 'tous', seuil: 3 },
  F8: { statut: 'déconseillé', niveau: 'Avis', profils: 'tous', seuil: 2 },
  F12: { statut: 'repère', niveau: 'Avis', profils: 'tous' },
  F14: { statut: 'déconseillé', niveau: 'Avis', profils: ['telephone'] },
  F15: { statut: 'interdit', niveau: 'Norme', profils: 'tous' },
  F16: { statut: 'interdit', niveau: 'Norme', profils: 'tous' },
  F17: { statut: 'repère', niveau: 'Avis', profils: 'tous' },
  F18: { statut: 'déconseillé', niveau: 'Observation', profils: ['telephone'] },
  F19: { statut: 'déconseillé', niveau: 'Norme', profils: 'tous' },
  F20: { statut: 'déconseillé', niveau: 'Avis', profils: ['telephone'] },
};

export const STATUTS = ['interdit', 'déconseillé', 'repère'];
const FORCE = { interdit: 3, 'déconseillé': 2, 'repère': 1 };
const NIVEAUX_FORTS = ['Norme', 'Étude'];

export const OPTIONS_ARBITRAGE = ['retirer', 'fusionner', 'replier', 'déplacer vers un autre moment',
  'accepter le défilement avec un indice visible'];

/**
 * Les règles du projet : le tronc, plus les surcharges de sa couche (ecrans.json, `surcharges`). Une surcharge sans
 * fiche de registre citée (`decision`) est ignorée et signalée. Assouplir une règle de niveau Étude ou Norme se
 * signale aussi : l'avant / après et la décision de l'utilisateur viennent d'abord.
 * @param {{ regle: string, statut?: string, seuil?: number, decision?: string }[]} [surcharges]
 */
export function reglesDuProjet(surcharges = []) {
  const regles = structuredClone(REGLES);
  const avis = [];
  for (const s of surcharges) {
    const r = regles[s.regle];
    if (!r) { avis.push(`surcharge de ${s.regle} ignorée : l'outil ne mesure pas cette règle`); continue; }
    if (!s.decision) { avis.push(`surcharge de ${s.regle} ignorée : aucune fiche de registre citée (champ decision)`); continue; }
    if (s.statut !== undefined && !STATUTS.includes(s.statut)) { avis.push(`surcharge de ${s.regle} ignorée : statut « ${s.statut} » inconnu`); continue; }
    if (s.statut && FORCE[s.statut] < FORCE[r.statut] && NIVEAUX_FORTS.includes(r.niveau)) {
      avis.push(`${s.regle} assouplie (${r.statut} → ${s.statut}) par ${s.decision} : règle de niveau ${r.niveau}, l'avant / après doit figurer dans la fiche`);
    }
    if (s.statut) r.statut = s.statut;
    if (typeof s.seuil === 'number') r.seuil = s.seuil;
    r.decision = s.decision;
  }
  return { regles, avis };
}

const arrondi = (n) => Math.round(n * 10) / 10;
const place = (el, ligne) => (el ? { ...el, part: arrondi((100 * el.haut) / ligne), dessus: el.bas <= ligne } : null);

/**
 * Le budget d'un écran : hauteur utile, dépassement en px et en %, blocs entièrement cachés, bloc coupé à la ligne,
 * place de l'action et du verdict, options par décision, profondeur des dépliants, poids.
 * @param {object} r relevé de releve.js
 * @param {{ coupe?: number }} [seuils]
 */
export function analyser(r, { coupe = REGLES.F3.seuil } = {}) {
  const fin = Math.max(0, ...r.blocs.map((b) => b.bas));
  const depassement = Math.max(0, Math.round(fin - r.ligne));
  const aCheval = (b) => b.haut <= r.ligne - coupe && b.bas > r.ligne;
  const coupeBloc = r.blocs.find(aCheval) || (r.cadres ?? []).find(aCheval) || null;
  return {
    ligne: r.ligne, fenetre: r.fenetre, largeur: r.largeur, barre: r.barre ?? null,
    fin: Math.round(fin), depassement, pourcent: arrondi((100 * depassement) / r.ligne),
    noms: r.blocs.map((b) => b.nom),
    caches: r.blocs.filter((b) => b.haut >= r.ligne).map((b) => b.nom),
    coupe: coupeBloc?.nom ?? null,
    actions: (r.actions ?? []).map((a) => place(a, r.ligne)),
    verdict: place(r.verdict ?? null, r.ligne),
    decisions: r.decisions ?? [], profondeur: r.profondeur ?? { max: 0, ou: '' },
    poids: { ...(r.poids ?? {}), hauteur: Math.round(fin) },
    stylesVh: r.stylesVh ?? [], deduits: r.deduits ?? [], rognes: r.rognes ?? [],
    controles: r.controles ?? null,
  };
}

const pluriel = (n, mot) => `${n} ${mot}${n > 1 ? 's' : ''}`;
const concerne = (r, profil) => r.profils === 'tous' || !profil || r.profils.includes(profil);

/**
 * Les constats d'un écran analysé, un par règle enfreinte : `{ regle, statut, cle, message }`. La clé ne contient ni
 * pixel ni pourcentage : elle reste stable d'une mesure à l'autre. Les points à juger à l'œil vont dans `notes`.
 * @param {ReturnType<typeof analyser>} a
 * @param {{ regles?: typeof REGLES, profil?: string, longueurVariable?: string|boolean, ouverture?: boolean }} [reglages]
 *   `ouverture: false` pour un état atteint par des clics : F1 et F6 ne valent qu'à l'ouverture.
 */
export function constater(a, { regles = REGLES, profil, longueurVariable = false, ouverture = true } = {}) {
  const constats = [];
  const notes = [];
  const ajouter = (id, cle, message) => {
    if (concerne(regles[id], profil)) constats.push({ regle: id, statut: regles[id].statut, cle: `${id} ${cle}`, message });
  };
  const action = a.actions[0] ?? null;
  for (const act of a.actions.filter((x) => ouverture && !x.dessus)) ajouter('F1', `action › ${act.nom}`, `l'action principale « ${act.nom} » est sous la ligne à l'ouverture (bas à ${Math.round(act.bas)} px, ligne à ${a.ligne} px)`);
  if (ouverture && a.verdict && !a.verdict.dessus) ajouter('F1', `verdict › ${a.verdict.nom}`, `la phrase-verdict « ${a.verdict.nom} » est sous la ligne à l'ouverture`);
  if (a.depassement > 0 && !a.coupe) ajouter('F2', 'faux plancher', `la page dépasse de ${a.depassement} px sans élément coupé à la ligne (${regles.F3.seuil} px visibles au moins) : elle paraît finie ; ${pluriel(a.caches.length, 'élément')} caché${a.caches.length > 1 ? 's' : ''}`);
  if (a.depassement > 0 && a.pourcent <= regles.F4.seuil && !longueurVariable) {
    const quoi = a.caches.length ? `${a.caches.join(' ; ')} sous la ligne` : `${a.coupe ?? 'un élément'} coupé`;
    ajouter('F4', 'petit dépassement', `dépasse de ${a.depassement} px (${a.pourcent} %) : ${quoi} ; arbitrer (${OPTIONS_ARBITRAGE.join(', ')})`);
  }
  const declarees = a.actions.filter((x) => x.source !== 'déduit');
  if (declarees.length > regles.F5.seuil) ajouter('F5', 'plusieurs actions principales', `${declarees.length} actions principales visibles : ${declarees.map((x) => `« ${x.nom} »`).join(', ')}`);
  if (ouverture && action && action.dessus && action.part < regles.F6.seuil) ajouter('F6', `action dans le quart haut › ${action.nom}`, `« ${action.nom} » commence à ${action.part} % de la hauteur utile (sous ${regles.F6.seuil} %)`);
  for (const d of a.decisions.filter((x) => x.n > regles.F7.seuil)) {
    ajouter('F7', `options › ${d.nom}`, `${d.n} options pour « ${d.nom} » : à garder seulement si la décision n'est pas à trancher vite ni sans préférence claire (œil)`);
  }
  if (a.profondeur.max > regles.F8.seuil) ajouter('F8', `profondeur › ${a.profondeur.ou}`, `${a.profondeur.max} niveaux de dépliants ouverts (au plus ${regles.F8.seuil}) : ${a.profondeur.ou}`);
  for (const s of a.stylesVh) ajouter('F14', `vh › ${s.selecteur}`, `${s.selecteur} { ${s.propriete}: ${s.valeur} } : une hauteur en vh dépasse l'écran visible sous la barre du navigateur ; svh, dvh, ou pas de hauteur`);
  if (!a.actions.length) notes.push('action principale non repérée : F1, F5 et F6 à l\'œil, ou déclarer data-ecran-action="principale"');
  if (!a.verdict) notes.push('phrase-verdict non repérée : F1 à l\'œil, ou déclarer data-ecran-verdict');
  for (const d of a.deduits) notes.push(`déduit, à confirmer : ${d}`);
  for (const r of a.rognes ?? []) notes.push(`contenu rogné sans indice : ${r.nom}, ${r.cache} px cachés par un débordement caché (F2, F9 valeurs longues, œil)`);
  constaterControles(a.controles, ajouter, notes, ouverture);
  return { constats, notes };
}

/** Les constats des contrôles F15 à F20 (releve.js, `controles`) ; un contrôle qui a échoué devient une note. Une
 *  animation n'est « au chargement » qu'à l'ouverture ; dans un état atteint par des clics, seul « moins d'animations »
 *  compte. */
function constaterControles(c, ajouter, notes, ouverture) {
  if (!c) return;
  for (const [nom, v] of Object.entries(c)) if (v?.erreur) notes.push(`${nom} non mesuré : ${v.erreur}`);
  const ok = (v) => v && !v.erreur;
  const { texte200: t, focus: f, etatsComposants: e, toucher: s, animations: m, zonesSures: z } = c;
  if (ok(t) && t.defilement > 0) ajouter('F15', 'défilement horizontal', `texte à 200 % : la page défile de ${t.defilement} px en largeur`);
  const n = ok(t) ? t.coupes.length : 0;
  if (n) ajouter('F15', 'texte coupé', `texte à 200 % : ${pluriel(n, 'élément')} qui ${n > 1 ? 'débordent ou rognent leur' : 'déborde ou rogne son'} texte : ${quelques(t.coupes)}`);
  if (ok(f) && f.sans.length) ajouter('F16', 'focus invisible', `focus sans changement visible : ${quelques(f.sans)}`);
  if (ok(f) && f.total > f.mesures) notes.push(`focus : ${f.mesures} éléments actifs mesurés sur ${f.total} (F16, le reste à l'œil)`);
  if (ok(f) && f.nonMesures) notes.push(`focus : ${pluriel(f.nonMesures, 'élément')} non mesuré${f.nonMesures > 1 ? 's' : ''} : focus refusé, ou :focus-visible non déclenché par le script ; essayer au clavier (F16, œil)`);
  if (ok(e) && e.desactivesSans.length) ajouter('F17', 'désactivé', `désactivé, et pareil qu'actif : ${quelques(e.desactivesSans)}`);
  if (ok(e) && e.choisisSans.length) ajouter('F17', 'choisi', `choisi, et pareil qu'au repos : ${quelques(e.choisisSans)}`);
  if (ok(e) && e.appuyesSans.length) ajouter('F17', 'appuyé', `aucun style :active lisible (état appuyé) : ${quelques(e.appuyesSans)} ; un bouton au dessin natif du navigateur a le sien`);
  if (ok(s) && s.avec.length) ajouter('F18', 'surbrillance au toucher', `surbrillance du navigateur au toucher (${s.couleur}) sur ${quelques(s.avec)} : -webkit-tap-highlight-color: transparent, et un état appuyé à la place (F17)`);
  if (ok(m) && ouverture && m.animees.length) ajouter('F19', 'animation au chargement', `animation déclarée à l'ouverture : ${quelques(m.animees)}`);
  if (ok(m) && m.animees.length && !m.reduit) ajouter('F19', "moins d'animations", `${pluriel(m.animees.length, 'animation')} et aucune règle prefers-reduced-motion lisible (feuilles, scripts en ligne) : ${quelques(m.animees)}`);
  if (ok(z) && z.cover && !z.inset) ajouter('F20', 'zones sûres', "viewport-fit=cover sans env(safe-area-inset-*) dans les styles lisibles : le contenu passe sous l'encoche et la barre de gestes");
}

/** Le poids des écrans sœurs (F12) : un tableau, l'écart à la médiane de chaque mesure. Le jugement reste à l'œil. */
export function comparerPoids(liste) {
  if (liste.length < 2) return [];
  const mediane = (k) => { const v = liste.map((x) => x.poids[k] ?? 0).sort((p, q) => p - q); return v[Math.floor(v.length / 2)] || 1; };
  const m = { mots: mediane('mots'), cibles: mediane('cibles'), hauteur: mediane('hauteur') };
  return liste.map(({ nom, poids }) => {
    const ecarts = ['mots', 'cibles', 'hauteur'].map((k) => `${k} ${poids[k] ?? 0} (×${arrondi((poids[k] ?? 0) / m[k])})`);
    return `${nom} : ${ecarts.join(', ')}`;
  });
}

/** Au plus trois noms, puis « et n autres ». */
const quelques = (noms) => (noms.length > 3 ? `${noms.slice(0, 3).join(' ; ')} et ${noms.length - 3} autre${noms.length > 4 ? 's' : ''}` : noms.join(' ; '));

/**
 * Le message de construction : ce qu'un ajout fait au budget, entre deux analyses du même écran, du même état et du
 * même profil. Ce qui est ajouté, la session le nomme (`quoi`) ; la recommandation est la sienne.
 * @param {ReturnType<typeof analyser>} avant
 * @param {ReturnType<typeof analyser>} apres
 * @param {string} [quoi]
 * @param {{ profilSeul?: string, ouverture?: boolean }} [reglages] profilSeul : dépassement sur ce profil seulement ;
 *   ouverture : false pour un état atteint par des clics (F1 n'y vaut pas)
 */
export function messageAjout(avant, apres, quoi = 'cette modification', { profilSeul, ouverture = true } = {}) {
  const lignes = [];
  if (apres.depassement > 0 && apres.depassement === avant.depassement && apres.fin === avant.fin) {
    lignes.push(`Ajouter ${quoi} ne change pas le budget : dépassement de ${apres.depassement} px (${apres.pourcent} %), comme avant.`);
  } else if (apres.depassement === 0) {
    lignes.push(`Ajouter ${quoi} : l'écran tient (marge ${apres.ligne - apres.fin} px sur ${apres.ligne} px utiles).`);
  } else {
    const nouveaux = apres.caches.filter((n) => !avant.caches.includes(n));
    const sous = nouveaux.length ? `${quelques(nouveaux)} passe${nouveaux.length > 1 ? 'nt' : ''} sous la ligne.`
      : apres.coupe ? `${apres.coupe} est coupé à la ligne ; rien de plus ne passe entier dessous.` : 'Rien de plus ne passe entier sous la ligne.';
    const depuis = avant.depassement > 0 ? ` (avant : ${avant.depassement} px)` : '';
    const options = [...OPTIONS_ARBITRAGE];
    if (profilSeul) options.splice(3, 0, `replier sur le profil ${profilSeul} seulement`);
    lignes.push(`Ajouter ${quoi} fait dépasser l'écran de ${apres.depassement} px (${apres.pourcent} %)${depuis}. ${sous}`,
      `Options, de la moins chère à la plus chère : ${options.join(', ')}.`);
  }
  for (const act of apres.actions.filter((x) => ouverture && !x.dessus)) lignes.push(`L'action principale « ${act.nom} » passe sous la ligne : interdit (F1), à corriger, jamais une option.`);
  if (ouverture && apres.verdict && !apres.verdict.dessus) lignes.push(`La phrase-verdict passe sous la ligne : interdit (F1), à corriger.`);
  if (apres.depassement > 0 && !apres.coupe) lignes.push('Aucun élément coupé à la ligne : faux plancher, interdit (F2), à corriger.');
  if (apres.depassement > 0) lignes.push('Recommandation : <la session l\'écrit, avec sa raison ; l\'utilisateur tranche>.');
  return lignes.join('\n');
}

/** Une ligne de bilan lisible. */
export function resumer(a) {
  const action = a.actions[0] ? `action « ${a.actions[0].nom} » à ${a.actions[0].part} % (${a.actions[0].dessus ? 'au-dessus' : 'dessous'})` : 'action non repérée';
  const verdict = a.verdict ? `verdict ${a.verdict.dessus ? 'au-dessus' : 'dessous'}` : 'verdict non repéré';
  const options = a.decisions.length ? `options ${a.decisions.map((d) => d.n).join(', ')}` : 'aucune décision';
  return `hauteur utile ${a.ligne} px, fin ${a.fin} px, dépassement ${a.depassement} px (${a.pourcent} %), `
    + `${pluriel(a.caches.length, 'caché')}, coupé : ${a.coupe ?? 'aucun'} ; ${action} ; ${verdict} ; ${options} ; `
    + `dépliants ${a.profondeur.max} niveau${a.profondeur.max > 1 ? 'x' : ''}`;
}
