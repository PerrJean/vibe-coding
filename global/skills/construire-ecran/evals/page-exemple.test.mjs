// Le relevé (releve.js) et budget.mjs de bout en bout, sur evals/page-exemple.html, à la fenêtre du plancher
// (PWA Android : 360 × 728). Playwright est pris dans le dossier ECRAN_PLAYWRIGHT (un projet qui l'a), sinon
// dans le dossier courant ; absent, le test est sauté.
// Lancer : ECRAN_PLAYWRIGHT=<projet avec Playwright> node --test evals/
import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { analyser, constater, messageAjout } from '../outils/calcul.mjs';
import { principal } from '../outils/budget.mjs';

const ICI = fileURLToPath(new URL('.', import.meta.url));
const RELEVE = readFileSync(new URL('../outils/releve.js', import.meta.url), 'utf8');
const DOSSIER_PW = resolve(process.env.ECRAN_PLAYWRIGHT ?? '.');

async function chargerPlaywright() {
  const req = createRequire(join(DOSSIER_PW, 'package.json'));
  for (const nom of ['@playwright/test', 'playwright']) {
    try { const m = await import(pathToFileURL(req.resolve(nom)).href); return m.chromium ? m : m.default; } catch { /* suivant */ }
  }
  return null;
}
const pw = await chargerPlaywright();
const sauter = pw ? false : `Playwright introuvable depuis ${DOSSIER_PW} (ECRAN_PLAYWRIGHT)`;

let serveur, adresse, navigateur;
before(async () => {
  if (!pw) return;
  serveur = createServer((req, res) => {
    const nom = new URL(req.url, 'http://x').pathname.slice(1);
    if (!['page-exemple.html', 'page-controles.html'].includes(nom)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
    res.end(readFileSync(join(ICI, nom)));
  });
  await new Promise((ok) => serveur.listen(0, '127.0.0.1', ok));
  adresse = `http://127.0.0.1:${serveur.address().port}/`;
  navigateur = await pw.chromium.launch();
});
after(async () => {
  await navigateur?.close();
  await new Promise((ok) => (serveur ? serveur.close(ok) : ok()));
});

async function relever(chemin, clics = []) {
  const contexte = await navigateur.newContext({ viewport: { width: 360, height: 728 }, isMobile: true, hasTouch: true });
  const page = await contexte.newPage();
  await page.goto(new URL(chemin, adresse).href);
  for (const c of clics) await page.locator(c).click();
  const r = await page.evaluate(`${RELEVE}\n;releverEcran({})`);
  await contexte.close();
  return r;
}
const cles = (a) => constater(a, { profil: 'telephone' }).constats.map((c) => `${c.statut} ${c.cle}`);
// Les règles F1 à F14 seules : F15 à F20 s'essaient sur page-controles.html.
const clesBudget = (a) => cles(a).filter((c) => Number(c.match(/ F(\d+) /)[1]) <= 14);

test('ouverture : hauteur utile au haut de la barre déclarée, tout tient, bandeau ignoré', { skip: sauter }, async () => {
  const r = await relever('page-exemple.html');
  const a = analyser(r);
  assert.equal(r.ligne, 664);
  assert.deepEqual(r.barre.source, 'déclaré');
  assert.equal(a.depassement, 0);
  assert.equal(a.fin, 556);
  assert.deepEqual(a.actions.map((x) => [x.nom, x.part, x.dessus, x.source]), [['Valider', 69.3, true, 'déclaré']]);
  assert.equal(a.verdict.source, 'déclaré');
  assert.deepEqual(a.decisions, [{ nom: 'choix', n: 4 }]);
  assert.deepEqual(a.stylesVh.map((s) => s.selecteur), ['.jamais']);
  assert.deepEqual(r.deduits, []);
  assert.deepEqual(clesBudget(a), ['déconseillé F7 options › choix', 'déconseillé F14 vh › .jamais']);
});

test('une carte ajoutée : 42 px de dépassement sans élément coupé, faux plancher (F2)', { skip: sauter }, async () => {
  const a = analyser(await relever('page-exemple.html', ['#ajouter']));
  assert.equal(a.depassement, 42);
  assert.equal(a.pourcent, 6.3);
  assert.equal(a.coupe, null);
  assert.ok(cles(a).includes('interdit F2 faux plancher'));
  assert.ok(cles(a).includes('repère F4 petit dépassement'));
});

test('deux cartes ajoutées : l\'action passe sous la ligne (F1) ; le message de construction le dit', { skip: sauter }, async () => {
  const avant = analyser(await relever('page-exemple.html'));
  const apres = analyser(await relever('page-exemple.html', ['#ajouter', '#ajouter']));
  assert.equal(apres.depassement, 192);
  assert.equal(apres.pourcent, 28.9);
  assert.match(apres.coupe, /^label « Reporter/);
  assert.ok(cles(apres).includes('interdit F1 action › Valider'));
  const m = messageAjout(avant, apres, 'deux cartes');
  assert.match(m, /^Ajouter deux cartes fait dépasser l'écran de 192 px \(28\.9 %\)\./);
  assert.match(m, /« Valider » passe sous la ligne : interdit \(F1\)/);
});

test('tout déplié : trois niveaux de dépliants (F8)', { skip: sauter }, async () => {
  const a = analyser(await relever('page-exemple.html', ['#deplier']));
  assert.equal(a.profondeur.max, 3);
  assert.ok(cles(a).some((c) => c.startsWith('déconseillé F8')));
});

test('sans repères déclarés : barre et action déduites et signalées, verdict non repéré ; le bandeau compte', { skip: sauter }, async () => {
  const r = await relever('page-exemple.html?sans-reperes');
  const a = analyser(r);
  assert.equal(r.ligne, 664);
  assert.equal(r.barre.source, 'déduit');
  assert.deepEqual(a.actions.map((x) => [x.nom, x.source]), [['Valider', 'déduit']]);
  assert.equal(a.verdict, null);
  assert.equal(r.deduits.length, 2);
  assert.equal(a.depassement, 192);
  assert.match(a.coupe, /Bandeau/);
  assert.equal(constater(a).notes.filter((n) => n.startsWith('déduit')).length, 2);
  assert.ok(constater(a).notes.some((n) => n.startsWith('phrase-verdict non repérée')));
});

test('budget.mjs de bout en bout : couche, états, sortie, code 1 sur un interdit', { skip: sauter }, async () => {
  const tmp = mkdtempSync(join(tmpdir(), 'budget-ecran-'));
  try {
    const couche = {
      profils: { telephone: { mode: 'pwa-android', donnees_tailles: 'fr-2026-11' } },
      servir: { commande: '', adresse },
      ecrans: [{ nom: 'Exemple', chemin: 'page-exemple.html', etats: [{ nom: 'une carte', clics: ['#ajouter'] }] }],
      surcharges: [{ regle: 'F4', statut: 'déconseillé', decision: 'registre/0001' }],
    };
    writeFileSync(join(tmp, 'ecrans.json'), JSON.stringify(couche));
    const sortie = join(tmp, 'sortie.json');
    const journal = [];
    const log = console.log;
    console.log = (t) => journal.push(t);
    let code;
    try { code = await principal(['--projet', tmp, '--playwright', DOSSIER_PW, '--sortie', sortie]); } finally { console.log = log; }
    const texte = journal.join('\n');
    assert.equal(code, 1, texte);
    assert.match(texte, /Profil telephone : écran 360 × 800 .* fenêtre 360 × 728/);
    assert.match(texte, /Exemple · ouverture · telephone : hauteur utile 664 px, fin 556 px/);
    assert.match(texte, /\[interdit F2\] la page dépasse de 42 px/);
    assert.match(texte, /\[déconseillé F4\] dépasse de 42 px \(6\.3 %\)/);
    assert.deepEqual(Object.keys(JSON.parse(readFileSync(sortie, 'utf8'))), ['Exemple · ouverture · telephone', 'Exemple · une carte · telephone']);
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});

test('contrôles F15 à F20 sur page-controles.html : chaque défaut voulu est vu, son pendant correct ne l\'est pas', { skip: sauter }, async () => {
  const r = await relever('page-controles.html');
  const c = r.controles;
  assert.deepEqual(c.texte200.coupes.map((n) => n.split(' ')[0]), ['p.fixe', 'div.long']);
  assert.ok(c.texte200.defilement > 0, JSON.stringify(c.texte200));
  assert.deepEqual(c.focus.sans, ['button.sans-focus « Sans focus »'], JSON.stringify(c.focus));
  assert.equal(c.focus.nonMesures, 0);
  assert.deepEqual(c.etatsComposants, {
    desactivesSans: ['button.plat « Éteint plat »'], choisisSans: ['button.choisi-sans « Choisi sans »'], appuyesSans: ['button.sans-appui « Sans appui »'],
  });
  assert.deepEqual(c.toucher.avec, ['button.gris « Gris »']);
  assert.deepEqual(c.animations.animees.map((n) => n.split(' ')[0]), ['div.tourne']);
  assert.equal(c.animations.reduit, false);
  assert.deepEqual(c.zonesSures, { cover: true, inset: false });
  const statuts = cles(analyser(r)).filter((k) => / F(1[5-9]|20) /.test(k));
  assert.deepEqual(statuts, [
    'interdit F15 défilement horizontal', 'interdit F15 texte coupé', 'interdit F16 focus invisible',
    'repère F17 désactivé', 'repère F17 choisi', 'repère F17 appuyé', 'déconseillé F18 surbrillance au toucher',
    'déconseillé F19 animation au chargement', 'déconseillé F19 moins d\'animations', 'déconseillé F20 zones sûres',
  ]);
});

test('contrôles : prefers-reduced-motion et env(safe-area-inset-*) dans une feuille de style sont vus (?correct)', { skip: sauter }, async () => {
  const c = (await relever('page-controles.html?correct')).controles;
  assert.equal(c.animations.reduit, true);
  assert.deepEqual(c.zonesSures, { cover: true, inset: true });
});

test('contrôles : page-exemple sans viewport-fit=cover ni animation, aucun constat F19 ni F20', { skip: sauter }, async () => {
  const c = (await relever('page-exemple.html')).controles;
  assert.deepEqual(c.zonesSures, { cover: false, inset: false });
  assert.deepEqual(c.animations.animees, []);
  assert.equal(c.texte200.erreur, undefined);
});

test('contrôles : la page est rendue telle qu\'elle était (texte, focus, états)', { skip: sauter }, async () => {
  const contexte = await navigateur.newContext({ viewport: { width: 360, height: 728 }, isMobile: true, hasTouch: true });
  const page = await contexte.newPage();
  await page.goto(new URL('page-controles.html', adresse).href);
  const etat = () => page.evaluate(() => [document.documentElement.scrollWidth, document.activeElement.tagName,
    document.querySelector('.plat').disabled, document.querySelector('.choisi-sans').getAttribute('aria-pressed'),
    document.querySelector('.cache').checked, document.querySelectorAll('[style]').length, document.styleSheets.length]);
  const avant = await etat();
  await page.evaluate(`${RELEVE}\n;releverEcran({})`);
  const restes = await page.evaluate(() => [...document.querySelectorAll('[style]')].map((e) => `${e.tagName}:${e.getAttribute('style')}`).join(' | '));
  assert.deepEqual(await etat(), avant, restes);
  await contexte.close();
});

test('budget.mjs : une couche incomplète rend ses manques et le code 2', async () => {
  const tmp = mkdtempSync(join(tmpdir(), 'budget-ecran-'));
  try {
    writeFileSync(join(tmp, 'ecrans.json'), readFileSync(new URL('../gabarit-ecrans.json', import.meta.url)));
    const journal = [];
    const log = console.log;
    console.log = (t) => journal.push(t);
    let code;
    try { code = await principal(['--projet', tmp]); } finally { console.log = log; }
    assert.equal(code, 2);
    assert.match(journal.join('\n'), /À demander à l'utilisateur[\s\S]*profils\.telephone\.mode/);
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
});
