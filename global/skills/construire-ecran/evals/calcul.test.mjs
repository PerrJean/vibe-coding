// Calculs du budget d'écran sur des relevés fabriqués : aucun navigateur. Ligne à 600 px.
// Cas tirés de l'essai du projet A : faux « faux plancher » (bloc collant, carte coupée entre deux enfants),
// action non déclarée. Lancer : node --test evals/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { analyser, comparerPoids, constater, messageAjout, REGLES, reglesDuProjet, resumer } from '../outils/calcul.mjs';
import { controlerCouche } from '../outils/couche.mjs';
import { fenetreDuProfil, plancher } from '../outils/plancher.mjs';

const bloc = (nom, haut, bas) => ({ nom, haut, bas });
const releve = (blocs, extra = {}) => ({ ligne: 600, fenetre: 664, largeur: 360, blocs, actions: [], verdict: null, decisions: [], profondeur: { max: 1, ou: '' }, ...extra });
const cles = (a, r) => constater(a, r).constats.map((c) => `${c.statut} ${c.cle}`);
const lire = (f) => JSON.parse(readFileSync(new URL(f, import.meta.url), 'utf8'));

test('tient : aucun dépassement, aucun constat', () => {
  const a = analyser(releve([bloc('titre', 0, 80), bloc('carte', 90, 500)]));
  assert.equal(a.depassement, 0);
  assert.deepEqual(cles(a), []);
});

test('petit dépassement avec un élément coupé : repère F4 seulement', () => {
  const a = analyser(releve([bloc('titre', 0, 80), bloc('carte', 90, 660)]));
  assert.equal(a.depassement, 60);
  assert.equal(a.pourcent, 10);
  assert.equal(a.coupe, 'carte');
  assert.deepEqual(cles(a), ['repère F4 petit dépassement']);
});

test('faux plancher : la coupure tombe entre deux blocs (F2, interdit), le bloc caché est nommé', () => {
  const a = analyser(releve([bloc('titre', 0, 80), bloc('carte', 90, 590), bloc('lien', 610, 650)]));
  assert.deepEqual(a.caches, ['lien']);
  assert.deepEqual(cles(a), ['interdit F2 faux plancher', 'repère F4 petit dépassement']);
});

test('un bloc qui montre moins de 16 px au-dessus de la ligne ne compte pas comme coupé ; le seuil se surcharge', () => {
  const r = releve([bloc('carte', 0, 590), bloc('suite', 590, 700)]);
  assert.ok(cles(analyser(r)).includes('interdit F2 faux plancher'));
  assert.equal(analyser(r, { coupe: 8 }).coupe, 'suite');
});

test('au-delà de 20 % : plus de F4, les interdits restent', () => {
  const a = analyser(releve([bloc('liste', 0, 900)]));
  assert.equal(a.pourcent, 50);
  assert.deepEqual(cles(a), []);
});

test('écran à longueur variable : pas de F4, le faux plancher reste interdit', () => {
  const a = analyser(releve([bloc('carte', 0, 590), bloc('lien', 610, 650)]));
  assert.deepEqual(cles(a, { longueurVariable: 'dépend du nombre de catégories' }), ['interdit F2 faux plancher']);
});

test('action et verdict sous la ligne : F1 interdit ; action dans le quart haut : F6 au téléphone seulement', () => {
  const sous = analyser(releve([bloc('carte', 0, 700)], { actions: [{ nom: 'Valider', haut: 640, bas: 690 }], verdict: { nom: 'Ça passe', haut: 610, bas: 630 } }));
  assert.deepEqual(cles(sous).filter((c) => c.startsWith('interdit')), ['interdit F1 action › Valider', 'interdit F1 verdict › Ça passe']);
  const haut = analyser(releve([bloc('carte', 0, 500)], { actions: [{ nom: 'Valider', haut: 100, bas: 150 }] }));
  assert.equal(haut.actions[0].part, 16.7);
  assert.deepEqual(cles(haut, { profil: 'telephone' }), ['déconseillé F6 action dans le quart haut › Valider']);
  assert.deepEqual(cles(haut, { profil: 'bureau' }), []);
  const milieu = analyser(releve([bloc('carte', 0, 500)], { actions: [{ nom: 'Valider', haut: 300, bas: 350 }] }));
  assert.deepEqual(cles(milieu), []);
});

test('état atteint par des clics : F1 et F6 ne valent qu’à l’ouverture (erreur trouvée par l’essai)', () => {
  const deplie = analyser(releve([bloc('liste', 0, 590), bloc('carte', 580, 900)], { actions: [{ nom: 'Valider', haut: 860, bas: 900 }] }));
  assert.deepEqual(cles(deplie, { ouverture: false }), []);
  assert.doesNotMatch(messageAjout(deplie, deplie, 'X', { ouverture: false }), /F1/);
  const haut = analyser(releve([bloc('carte', 0, 500)], { actions: [{ nom: 'Valider', haut: 100, bas: 150 }] }));
  assert.deepEqual(cles(haut, { profil: 'telephone', ouverture: false }), []);
});

test('deux actions principales déclarées : F5 déconseillé ; une action déduite ne compte pas pour F5', () => {
  const deux = analyser(releve([bloc('carte', 0, 500)], { actions: [{ nom: 'Valider', haut: 300, bas: 350, source: 'déclaré' }, { nom: 'Envoyer', haut: 360, bas: 400, source: 'déclaré' }] }));
  assert.deepEqual(cles(deux), ['déconseillé F5 plusieurs actions principales']);
  const deduite = analyser(releve([bloc('carte', 0, 500)], { actions: [{ nom: 'OK', haut: 300, bas: 350, source: 'déduit' }], deduits: ['action principale : button « OK »'] }));
  assert.deepEqual(cles(deduite), []);
  assert.ok(constater(deduite).notes.some((n) => n.startsWith('déduit, à confirmer : action principale')));
});

test('action et verdict non repérés : notes, pas de constat (carte-lien non déclarée du projet A)', () => {
  const { constats, notes } = constater(analyser(releve([bloc('carte-lien', 0, 300)])));
  assert.deepEqual(constats, []);
  assert.equal(notes.length, 2);
  assert.match(notes[0], /data-ecran-action="principale"/);
});

test('dépliants : trois niveaux, F8 ; options au-delà de 3, F7 à juger à l\'œil ; vh au téléphone, F14', () => {
  const a = analyser(releve([bloc('carte', 0, 500)], {
    profondeur: { max: 3, ou: 'summary « Détail »' }, decisions: [{ nom: 'choix', n: 4 }, { nom: 'vue', n: 2 }],
    stylesVh: [{ selecteur: '.plein', propriete: 'min-height', valeur: '100vh' }],
  }));
  assert.deepEqual(cles(a, { profil: 'telephone' }), ['déconseillé F7 options › choix', 'déconseillé F8 profondeur › summary « Détail »', 'déconseillé F14 vh › .plein']);
});

test('un cadre coupé par la ligne est un indice, même si la ligne tombe entre deux de ses enfants (cas du projet A)', () => {
  const a = analyser(releve([bloc('titre', 0, 80), bloc('ligne 1', 100, 590), bloc('ligne 2', 625, 700)], { cadres: [bloc('section.carte', 90, 710)] }));
  assert.equal(a.coupe, 'section.carte');
  assert.ok(!cles(a).includes('interdit F2 faux plancher'));
});

test('un bloc collant compte comme bloc du flux : il peut être l\'élément coupé (cas du projet A)', () => {
  const a = analyser(releve([bloc('titre', 0, 80), bloc('div.collant', 500, 640)]));
  assert.equal(a.coupe, 'div.collant');
});

test('message de construction : X nommé, N px et P %, ce qui passe sous la ligne, options dans l\'ordre', () => {
  const avant = analyser(releve([bloc('titre', 0, 80), bloc('carte', 90, 560), bloc('lien', 570, 590)]));
  const apres = analyser(releve([bloc('titre', 0, 80), bloc('ligne Reste', 90, 154), bloc('carte', 160, 630), bloc('lien', 640, 660)]));
  const m = messageAjout(avant, apres, 'la ligne Reste');
  assert.match(m, /^Ajouter la ligne Reste fait dépasser l'écran de 60 px \(10 %\)\. lien passe sous la ligne\./);
  assert.match(m, /Options, de la moins chère à la plus chère : retirer, fusionner, replier, déplacer vers un autre moment, accepter le défilement avec un indice visible\./);
  assert.match(m, /Recommandation : /);
  assert.match(messageAjout(avant, avant), /l'écran tient \(marge 10 px sur 600 px utiles\)/);
  assert.match(messageAjout(avant, apres, 'X', { profilSeul: 'telephone' }), /replier sur le profil telephone seulement/);
});

test('message de construction : un interdit n\'est jamais une option ; au-delà de trois blocs, « et n autres »', () => {
  const avant = analyser(releve([bloc('carte', 0, 500)]));
  const apres = analyser(releve([bloc('carte', 0, 630), ...[1, 2, 3, 4, 5].map((n) => bloc(`b${n}`, 640 + n * 10, 645 + n * 10))], { actions: [{ nom: 'Valider', haut: 700, bas: 740 }] }));
  const m = messageAjout(avant, apres);
  assert.match(m, /b1 ; b2 ; b3 et 2 autres passent sous la ligne\./);
  assert.match(m, /« Valider » passe sous la ligne : interdit \(F1\), à corriger, jamais une option\./);
});

test('surcharges : statut et seuil changés avec une fiche ; sans fiche, ignorée ; assouplir une Étude se signale', () => {
  const { regles, avis } = reglesDuProjet([
    { regle: 'F4', statut: 'déconseillé', decision: 'registre/0045' },
    { regle: 'F3', seuil: 24, decision: 'registre/0046' },
    { regle: 'F5', statut: 'interdit' },
    { regle: 'F6', statut: 'repère', decision: 'registre/0047' },
    { regle: 'F99', statut: 'interdit', decision: 'registre/0048' },
  ]);
  assert.equal(regles.F4.statut, 'déconseillé');
  assert.equal(regles.F3.seuil, 24);
  assert.equal(regles.F5.statut, 'déconseillé');
  assert.equal(regles.F6.statut, 'repère');
  assert.equal(REGLES.F4.statut, 'repère', 'le tronc reste intact');
  assert.equal(avis.length, 3);
  assert.match(avis.join('\n'), /F5 ignorée : aucune fiche/);
  assert.match(avis.join('\n'), /F6 assouplie .* niveau Étude/);
});

test('les statuts et niveaux du code sont ceux de references/regles.md', () => {
  const md = readFileSync(new URL('../references/regles.md', import.meta.url), 'utf8');
  for (const [id, r] of Object.entries(REGLES)) {
    const ligne = md.split('\n').find((l) => l.startsWith(`| ${id} |`));
    assert.ok(ligne, `${id} absent de regles.md`);
    const cols = ligne.split('|').map((c) => c.trim());
    assert.match(cols[4], new RegExp(`^${r.niveau}`), `${id} : niveau`);
    assert.match(cols[5].toLowerCase(), new RegExp(`^${r.statut}`), `${id} : statut`);
  }
});

test('poids des écrans sœurs : écart à la médiane', () => {
  const p = comparerPoids([{ nom: 'A', poids: { mots: 60, cibles: 4, hauteur: 500 } }, { nom: 'B', poids: { mots: 120, cibles: 8, hauteur: 900 } }, { nom: 'C', poids: { mots: 60, cibles: 4, hauteur: 500 } }]);
  assert.equal(p[1], 'B : mots 120 (×2), cibles 8 (×2), hauteur 900 (×1.8)');
});

test('plancher : 360 × 800 en France et dans le monde (Statcounter, novembre 2026) ; PWA Android 360 × 728', () => {
  for (const f of ['ecrans-mobile-fr-2026-11.json', 'ecrans-mobile-monde-2026-11.json']) {
    assert.deepEqual(plancher(lire(`../donnees/${f}`)).ecran, { largeur: 360, hauteur: 800 }, f);
  }
  assert.deepEqual(fenetreDuProfil({ mode: 'pwa-android', donnees_tailles: 'fr-2026-11' }).fenetre, { width: 360, height: 728 });
  assert.throws(() => fenetreDuProfil({ mode: 'navigateur', donnees_tailles: 'fr-2026-11' }), /se mesure/);
  assert.deepEqual(fenetreDuProfil({ mode: 'navigateur', donnees_tailles: 'fr-2026-11', fenetre: { largeur: 360, hauteur: 660, mesuree_le: '2026-12-07' } }).fenetre, { width: 360, height: 660 });
});

test('couche de projet : le gabarit vide rend ses manques, sans rien deviner', () => {
  const { manques, erreurs } = controlerCouche(lire('../gabarit-ecrans.json'));
  assert.deepEqual(erreurs, []);
  assert.deepEqual(manques.map((m) => m.split(' :')[0]), ['profils.telephone.mode', 'servir.adresse', 'ecrans']);
  const bureau = controlerCouche({ profils: { bureau: { mode: 'navigateur', donnees_tailles: 'monde-2026-11' } } }, { pourMesurer: false });
  assert.match(bureau.erreurs[0], /profil non écrit/);
  const tronc = controlerCouche({ ...lire('../gabarit-ecrans.json'), regles_projet: [{ id: 'F3' }] }, { pourMesurer: false });
  assert.match(tronc.erreurs.join(), /identifiant F3 est celui d'une règle du tronc/);
});

test('message de construction : un ajout qui ne change rien le dit (retour des essais skill-creator)', () => {
  const a = analyser(releve([bloc('carte', 0, 650)]));
  assert.match(messageAjout(a, a, 'X'), /^Ajouter X ne change pas le budget : dépassement de 50 px/);
});

test('contenu rogné par un débordement caché : une note (retour des essais skill-creator)', () => {
  const a = analyser(releve([bloc('carte', 0, 300)], { rognes: [{ nom: 'section.carte', cache: 36 }] }));
  assert.match(constater(a).notes.join(' | '), /contenu rogné sans indice : section\.carte, 36 px/);
});

test('contrôles F15 à F20 (registre/0024) : un constat par défaut, statut du tronc, F18 et F20 au téléphone seulement', () => {
  const controles = {
    texte200: { defilement: 96, coupes: ['p.fixe « Boîte fixe »'] },
    focus: { total: 4, sans: ['button.sans-focus « Sans focus »'], nonMesures: 0 },
    etatsComposants: { desactivesSans: ['button.plat « Éteint plat »'], choisisSans: ['button.choisi-sans « Choisi sans »'], appuyesSans: ['button.sans-appui « Sans appui »'] },
    toucher: { avec: ['button.gris « Gris »'], couleur: 'rgba(0, 0, 0, 0.3)' },
    animations: { animees: ['div.tourne (tourner)'], reduit: false },
    zonesSures: { cover: true, inset: false },
  };
  const a = analyser(releve([bloc('carte', 0, 300)], { controles }));
  assert.deepEqual(cles(a, { profil: 'telephone' }), [
    'interdit F15 défilement horizontal', 'interdit F15 texte coupé', 'interdit F16 focus invisible',
    'repère F17 désactivé', 'repère F17 choisi', 'repère F17 appuyé', 'déconseillé F18 surbrillance au toucher',
    'déconseillé F19 animation au chargement', 'déconseillé F19 moins d\'animations', 'déconseillé F20 zones sûres',
  ]);
  assert.ok(!cles(a, { profil: 'bureau' }).some((c) => / F(18|20) /.test(c)));
  assert.deepEqual(cles(a, { profil: 'telephone', ouverture: false }).filter((k) => / F19 /.test(k)), ['déconseillé F19 moins d\'animations']);
});

test('contrôles : leurs pendants corrects ne donnent aucun constat (erreurs trouvées par la revue)', () => {
  const correct = {
    texte200: { defilement: 0, coupes: [] }, focus: { total: 3, mesures: 3, sans: [], nonMesures: 0 },
    etatsComposants: { desactivesSans: [], choisisSans: [], appuyesSans: [] }, toucher: { avec: [], couleur: '' },
    animations: { animees: [], reduit: false }, zonesSures: { cover: false, inset: false },
  };
  const bilan = constater(analyser(releve([bloc('carte', 0, 300)], { controles: correct })), { profil: 'telephone' });
  assert.deepEqual(bilan.constats, []);
  assert.deepEqual(bilan.notes.filter((n) => /focus|non mesuré/.test(n)), []);
  const reduit = { animations: { animees: ['div.tourne (tourner)'], reduit: true }, zonesSures: { cover: true, inset: true } };
  assert.deepEqual(cles(analyser(releve([bloc('carte', 0, 300)], { controles: reduit })), { profil: 'telephone', ouverture: false }), []);
  const un = analyser(releve([bloc('carte', 0, 300)], { controles: { texte200: { defilement: 0, coupes: ['p.fixe'] } } }));
  assert.match(constater(un).constats[0].message, /1 élément qui déborde ou rogne son texte/);
});

test('contrôles : un contrôle en échec ou un focus non déclenché devient une note, jamais un constat', () => {
  const a = analyser(releve([bloc('carte', 0, 300)], { controles: { toucher: { erreur: 'illisible' }, focus: { total: 250, mesures: 200, sans: [], nonMesures: 2 } } }));
  const { constats, notes } = constater(a, { profil: 'telephone' });
  assert.deepEqual(constats, []);
  assert.ok(notes.includes('toucher non mesuré : illisible'));
  assert.ok(notes.some((n) => n.startsWith('focus : 2 éléments non mesurés')));
  assert.ok(notes.includes('focus : 200 éléments actifs mesurés sur 250 (F16, le reste à l\'œil)'));
});

test('couche : un état de données se déclare par son adresse (chemin) au lieu de clics', () => {
  const c = { ...lire('../gabarit-ecrans.json'), ecrans: [{ nom: 'A', chemin: '/', etats: [{ nom: 'vide', chemin: '/?jeu=vide' }, { nom: 'rien' }] }] };
  const { erreurs } = controlerCouche(c, { pourMesurer: false });
  assert.equal(erreurs.length, 1);
  assert.match(erreurs[0], /etats\[1\]/);
});

test('résumé lisible', () => {
  const a = analyser(releve([bloc('carte', 0, 660)], { actions: [{ nom: 'Valider', haut: 300, bas: 350 }] }));
  assert.match(resumer(a), /^hauteur utile 600 px, fin 660 px, dépassement 60 px \(10 %\), 0 caché, coupé : carte ; action « Valider » à 50 % \(au-dessus\)/);
});
