// Budget d'écran : chaque écran et chaque état déclarés dans ecrans.json, mesurés au plancher de chaque profil.
// Le relevé (releve.js) tourne dans la page ; le calcul (calcul.mjs) dans Node. Sans dépendance propre : Playwright
// est pris dans le projet s'il l'a ; sinon le relevé se fait dans le navigateur intégré et passe par --releve.
// Usage :
//   node budget.mjs [--projet <dossier>] [--couche <ecrans.json>] [--ecran <nom>] [--etat <nom>] [--profil <nom>]
//                   [--sortie f.json] [--avant f.json --ajout "<ce qui est ajouté>"] [--playwright <dossier>]
//   node budget.mjs --plancher              fenêtre de mesure de chaque profil
//   node budget.mjs --releve r.json [--ecran <nom>] [--etat <nom>] [--profil <nom>] [--avant …]
// Sortie 0 : aucun interdit ; 1 : au moins un interdit ; 2 : couche incomplète, état non mesuré ou erreur d'usage.
import { spawn, execSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { analyser, comparerPoids, constater, messageAjout, reglesDuProjet, resumer } from './calcul.mjs';
import { lireCouche, reperesDe } from './couche.mjs';
import { fenetreDuProfil } from './plancher.mjs';

const RELEVE = fileURLToPath(new URL('./releve.js', import.meta.url));

function lireArgs(argv) {
  const opts = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith('--')) throw new Error(`argument inattendu : ${a}`);
    const nom = a.slice(2);
    if (['plancher'].includes(nom)) opts[nom] = true;
    else { opts[nom] = argv[i + 1]; i++; }
  }
  return opts;
}

/** Playwright du projet (ou d'un autre dossier) ; null s'il n'y est pas. */
async function chargerPlaywright(dossier) {
  const req = createRequire(join(resolve(dossier), 'package.json'));
  for (const nom of ['@playwright/test', 'playwright']) {
    try { const m = await import(pathToFileURL(req.resolve(nom)).href); return m.chromium ? m : m.default; } catch { /* suivant */ }
  }
  return null;
}

/** L'app servie : si l'adresse ne répond pas et qu'une commande est déclarée, la lance et attend 30 s au plus. */
async function servir(couche, projet) {
  const { adresse, commande } = couche.servir;
  const repond = async () => { try { return (await fetch(adresse)).status < 500; } catch { return false; } };
  if (await repond()) return { arreter: () => {} };
  if (!commande) throw new Error(`${adresse} ne répond pas et servir.commande est vide`);
  const p = spawn(commande, { cwd: projet, shell: true, stdio: 'ignore' });
  const arreter = () => {
    if (process.platform === 'win32') { try { execSync(`taskkill /pid ${p.pid} /T /F`, { stdio: 'ignore' }); } catch { /* déjà fini */ } } else p.kill();
  };
  for (let t = 0; t < 60; t++) {
    if (await repond()) return { arreter };
    await new Promise((ok) => setTimeout(ok, 500));
  }
  arreter();
  throw new Error(`${adresse} ne répond pas 30 s après « ${commande} »`);
}

/** Ouvre un écran à la fenêtre du profil, touche les sélecteurs de l'état, rend le relevé. */
async function relever(navigateur, url, fenetre, clics, reperes) {
  const contexte = await navigateur.newContext({ viewport: fenetre, isMobile: true, hasTouch: true, serviceWorkers: 'block' });
  try {
    const page = await contexte.newPage();
    const reponse = await page.goto(url);
    if (!reponse || reponse.status() >= 400) throw new Error(`${url} : réponse ${reponse?.status()}`);
    await page.waitForLoadState('networkidle');
    await page.evaluate(() => document.fonts.ready);
    for (const sel of clics) { await page.locator(sel).first().click({ timeout: 5000 }); await page.waitForTimeout(350); }
    return await page.evaluate(`${readFileSync(RELEVE, 'utf8')}\n;releverEcran(${JSON.stringify(reperes)})`);
  } finally {
    await contexte.close();
  }
}

/** Les mesures à faire : écran × état (l'ouverture d'abord) × profil, filtrées par les options. */
function aMesurer(couche, opts) {
  const out = [];
  for (const profil of Object.keys(couche.profils)) {
    if (opts.profil && opts.profil !== profil) continue;
    for (const e of couche.ecrans) {
      if (opts.ecran && opts.ecran !== e.nom) continue;
      for (const s of [{ nom: 'ouverture', clics: [] }, ...(e.etats ?? [])]) {
        if (opts.etat && opts.etat !== s.nom) continue;
        out.push({ profil, ecran: e, etat: s, cle: `${e.nom} · ${s.nom} · ${profil}` });
      }
    }
  }
  return out;
}

/** Écrit le bilan d'une mesure ; rend le nombre d'interdits. */
function rendre(lignes, m, a, regles, avant, ajout) {
  const ouverture = (m.etat?.nom ?? 'ouverture') === 'ouverture';
  const { constats, notes } = constater(a, { regles, profil: m.profil, longueurVariable: m.ecran?.longueur_variable, ouverture });
  lignes.push('', `${m.cle} : ${resumer(a)}`);
  for (const c of constats) lignes.push(`  [${c.statut} ${c.regle}] ${c.message}`);
  for (const n of notes) lignes.push(`  · ${n}`);
  if (avant?.[m.cle]) lignes.push(...messageAjout(avant[m.cle], a, ajout, { ouverture }).split('\n').map((l) => `  ${l}`));
  return constats.filter((c) => c.statut === 'interdit').length;
}

export async function principal(argv) {
  const opts = lireArgs(argv);
  const projet = resolve(opts.projet ?? '.');
  const { couche, manques, erreurs, avis } = lireCouche(opts.couche ?? join(projet, 'ecrans.json'), { pourMesurer: !opts.plancher && !opts.releve });
  if (manques.length || erreurs.length) {
    console.log(['ecrans.json incomplet. À demander à l\'utilisateur, puis à écrire dans le fichier :', ...manques.map((m) => `  - ${m}`),
      ...(erreurs.length ? ['À corriger :', ...erreurs.map((e) => `  - ${e}`)] : [])].join('\n'));
    return 2;
  }
  const { regles, avis: avisRegles } = reglesDuProjet(couche.surcharges);
  const fenetres = Object.fromEntries(Object.entries(couche.profils).map(([nom, p]) => [nom, fenetreDuProfil(p)]));
  const lignes = [...avis, ...avisRegles].map((a) => `avis : ${a}`);
  for (const [nom, f] of Object.entries(fenetres)) {
    lignes.push(`Profil ${nom} : écran ${f.ecran.largeur} × ${f.ecran.hauteur} (${f.couverture.toFixed(1)} % des tailles détaillées, données ${couche.profils[nom].donnees_tailles}), fenêtre ${f.fenetre.width} × ${f.fenetre.height} (${f.origine})`);
  }
  if (opts.plancher) { console.log(lignes.join('\n')); return 0; }
  const avant = opts.avant ? JSON.parse(readFileSync(opts.avant, 'utf8')) : null;
  const analyses = {};
  let interdits = 0;
  const nonMesures = [];

  if (opts.releve) {
    const profil = opts.profil ?? Object.keys(couche.profils)[0];
    const ecran = (couche.ecrans ?? []).find((e) => e.nom === opts.ecran) ?? { nom: opts.ecran ?? 'écran' };
    const m = { profil, ecran, etat: { nom: opts.etat ?? 'ouverture' }, cle: `${ecran.nom} · ${opts.etat ?? 'ouverture'} · ${profil}` };
    const r = JSON.parse(readFileSync(opts.releve, 'utf8'));
    const f = fenetres[profil].fenetre;
    if (r.largeur !== f.width || r.fenetre !== f.height) lignes.push(`avis : relevé pris à ${r.largeur} × ${r.fenetre}, plancher ${f.width} × ${f.height} : redimensionner la fenêtre et relever à nouveau`);
    analyses[m.cle] = analyser(r, { coupe: regles.F3.seuil });
    interdits += rendre(lignes, m, analyses[m.cle], regles, avant, opts.ajout);
  } else {
    const pw = await chargerPlaywright(opts.playwright ?? projet);
    if (!pw) {
      console.log(`${lignes.join('\n')}\nPlaywright absent de ${opts.playwright ?? projet} : relever dans le navigateur intégré (releve.js), puis --releve <fichier>.`);
      return 2;
    }
    const app = await servir(couche, projet);
    const navigateur = await pw.chromium.launch();
    try {
      for (const m of aMesurer(couche, opts)) {
        const url = new URL((m.etat.chemin ?? m.ecran.chemin).replace(/^\//, ''), couche.servir.adresse).href;
        let r;
        try { r = await relever(navigateur, url, fenetres[m.profil].fenetre, m.etat.clics, reperesDe(couche)); } catch (e) {
          nonMesures.push(m.cle);
          lignes.push('', `${m.cle} : non mesuré, ${e.message.split('\n')[0]}`);
          continue;
        }
        analyses[m.cle] = analyser(r, { coupe: regles.F3.seuil });
        interdits += rendre(lignes, m, analyses[m.cle], regles, avant, opts.ajout);
      }
    } finally {
      await navigateur.close();
      app.arreter();
    }
    for (const profil of Object.keys(couche.profils)) {
      const soeurs = Object.entries(analyses).filter(([cle]) => cle.endsWith(` · ouverture · ${profil}`))
        .map(([cle, a]) => ({ nom: cle.split(' · ')[0], poids: a.poids }));
      const poids = comparerPoids(soeurs);
      if (poids.length) lignes.push('', `Poids des écrans à l'ouverture, ${profil} (F12, repère ; ×1 = médiane) :`, ...poids.map((p) => `  ${p}`));
    }
  }
  if (opts.sortie) writeFileSync(opts.sortie, JSON.stringify(analyses, null, 2));
  const sans = nonMesures.length ? ` ; ${nonMesures.length} non mesuré${nonMesures.length > 1 ? 's' : ''} : ${nonMesures.join(', ')}` : '';
  lignes.push('', `${interdits} interdit${interdits > 1 ? 's' : ''}${sans}.`);
  console.log(lignes.join('\n'));
  return interdits ? 1 : nonMesures.length ? 2 : 0;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === resolve(process.argv[1])) {
  process.exitCode = await principal(process.argv.slice(2)).catch((e) => { console.error(e.message); return 2; });
}
