// Relevé d'un écran ouvert, dans la page : script classique, sans import ni dépendance, joué tel quel par Playwright
// (budget.mjs) ou collé dans le navigateur intégré, puis `releverEcran(reperes)`. Rend un objet JSON que lit
// calcul.mjs. Il trouve l'action principale, la phrase-verdict, la barre fixe, le contenu et les éléments à ignorer
// par ce que le projet déclare : attributs data-ecran-*, ou sélecteurs de remplacement (ecrans.json, `reperes`).
// Ce qu'il devine faute de déclaration, il l'inscrit dans `deduits`.
/* exported releverEcran */
// eslint-disable-next-line no-unused-vars
function releverEcran(reperes) {
  const R = Object.assign({
    contenu: '[data-ecran-contenu]', action: '[data-ecran-action="principale"]', verdict: '[data-ecran-verdict]',
    barre: '[data-ecran-barre]', ignorer: '[data-ecran-ignore]', depliant: '[data-ecran-depliant]',
  }, reperes || {});
  const deduits = [];
  const normal = (s) => (s || '').replace(/[  ]/g, ' ').replace(/\s+/g, ' ').trim();
  const nomDe = (el) => normal(el.getAttribute('aria-label') || el.innerText || el.value || el.title || '').slice(0, 40);
  const decrire = (el) => {
    const id = el.id ? `#${el.id}` : '';
    const cls = !id && typeof el.className === 'string' && el.className.trim() ? `.${el.className.trim().split(/\s+/)[0]}` : '';
    const t = nomDe(el);
    return `${el.tagName.toLowerCase()}${id}${cls}${t ? ` « ${t} »` : ''}`;
  };
  const ignore = (el) => !!(R.ignorer && el.closest(R.ignorer));
  function visible(el) {
    if (el.closest('[hidden], [inert]')) return false;
    // Le contenu d'un details fermé garde une boîte dans Chromium, mais ne se voit pas : seul son summary compte.
    for (let d = el.parentElement && el.parentElement.closest('details:not([open])'); d; d = d.parentElement && d.parentElement.closest('details:not([open])')) {
      const s = d.querySelector(':scope > summary');
      if (!(s && s.contains(el))) return false;
    }
    const r = el.getBoundingClientRect();
    if (r.width < 2 && r.height < 2) return false;
    for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) === 0) return false;
    }
    return true;
  }
  // Un bloc collant (sticky) reste dans le flux et compte ; un bloc fixe (barre, bandeau) sort du contenu.
  const fixe = (el) => getComputedStyle(el).position === 'fixed';
  const boite = (el) => { const r = el.getBoundingClientRect(); return { haut: r.top + scrollY, bas: r.bottom + scrollY }; };
  const premier = (sel) => { try { return [...document.querySelectorAll(sel)].filter((e) => visible(e) && !ignore(e)); } catch (e) { return []; } };

  /** La barre fixe du bas : déclarée, sinon un élément fixe collé au bas, sur 90 % de la largeur au moins. */
  function barre() {
    const declaree = premier(R.barre)[0];
    if (declaree) return { el: declaree, source: 'déclaré' };
    const candidats = [...document.querySelectorAll('body *')].filter((e) => {
      if (!fixe(e) || ignore(e) || !visible(e)) return false;
      const r = e.getBoundingClientRect();
      return r.bottom >= innerHeight - 1 && r.width >= 0.9 * innerWidth && r.height < innerHeight / 3;
    }).sort((p, q) => p.getBoundingClientRect().top - q.getBoundingClientRect().top);
    if (!candidats.length) return null;
    deduits.push(`barre du bas : ${decrire(candidats[0])} (élément fixe collé au bas)`);
    return { el: candidats[0], source: 'déduit' };
  }

  /** Le contenu de l'écran : déclaré, sinon le `main` unique, sinon `body`. */
  function contenu() {
    const declare = premier(R.contenu)[0];
    if (declare) return declare;
    const mains = premier('main');
    if (mains.length === 1) return mains[0];
    deduits.push('contenu : body (ni contenu déclaré, ni main unique)');
    return document.body;
  }

  /** Un cadre se voit : fond non transparent, bordure basse ou ombre. Coupé par la ligne, il montre que la page continue. */
  function aUnCadre(el) {
    const cs = getComputedStyle(el);
    const fond = cs.backgroundColor.match(/[\d.]+/g);
    const opaque = fond && (fond.length < 4 || Number(fond[3]) > 0);
    return !!opaque || parseFloat(cs.borderBottomWidth) > 0 || cs.boxShadow !== 'none';
  }

  /** Les blocs : enfants visibles du contenu ; un bloc à cheval sur la ligne qui a au moins un enfant visible est
   *  remplacé par eux. S'il a un cadre, il est gardé à part : son bord coupé est un indice. */
  function blocs(racine, l, barreEl) {
    const out = [], cadres = [];
    const parcourir = (el) => {
      for (const e of el.children) {
        if (!visible(e) || fixe(e) || ignore(e) || e === barreEl) continue;
        const b = boite(e);
        const enfants = [...e.children].filter((x) => visible(x) && !fixe(x) && !ignore(x));
        // Un élément qui porte son propre texte (un label autour de sa case) reste un bloc : c'est lui qu'on voit coupé.
        const texte = [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
        if (b.haut < l && b.bas > l && enfants.length >= 1 && !texte) {
          if (aUnCadre(e)) cadres.push({ nom: decrire(e), ...b });
          parcourir(e);
        } else out.push({ nom: decrire(e), ...b });
      }
    };
    parcourir(racine);
    return { blocs: out, cadres };
  }

  /** Les actions principales : déclarées, sinon le bouton d'envoi du premier formulaire du contenu. */
  function actions(racine) {
    const declarees = premier(R.action);
    if (declarees.length) return declarees.map((e) => ({ nom: nomDe(e), source: 'déclaré', ...boite(e) }));
    const envoi = [...racine.querySelectorAll('form button[type="submit"], form button:not([type]), form input[type="submit"]')]
      .filter((e) => visible(e) && !ignore(e))[0];
    if (!envoi) return [];
    deduits.push(`action principale : ${decrire(envoi)} (bouton d'envoi du formulaire)`);
    return [{ nom: nomDe(envoi), source: 'déduit', ...boite(envoi) }];
  }

  /** La phrase-verdict : déclarée seulement. La déduction (premier paragraphe après le titre) s'est trompée deux fois
   *  sur deux à l'essai du 2026-12-07 : elle est retirée. */
  function verdict() {
    const declare = premier(R.verdict)[0];
    return declare ? { nom: nomDe(declare), source: 'déclaré', ...boite(declare) } : null;
  }

  /** Les décisions : chaque groupe de boutons radio (même `name`) et chaque `role=radiogroup`. */
  function decisions() {
    const groupes = new Map();
    for (const r of document.querySelectorAll('input[type="radio"]')) {
      if (ignore(r) || !visible(r.closest('label') || r)) continue;
      const cle = r.name || '(sans nom)';
      groupes.set(cle, (groupes.get(cle) || 0) + 1);
    }
    for (const g of document.querySelectorAll('[role="radiogroup"]')) {
      if (ignore(g) || !visible(g)) continue;
      groupes.set(g.getAttribute('aria-label') || decrire(g), g.querySelectorAll('[role="radio"]').length);
    }
    return [...groupes].map(([nom, n]) => ({ nom, n }));
  }

  /** Profondeur des dépliants ouverts : un dépliant compte 1, plus un par zone dépliée qui le contient
   *  (`aria-controls`, sinon le parent du bouton ; `details[open]`). */
  function profondeur() {
    const zones = [];
    for (const b of document.querySelectorAll('[aria-expanded="true"]')) {
      const id = b.getAttribute('aria-controls');
      const z = id ? document.getElementById(id) : b.parentElement;
      if (z) zones.push({ b, z });
    }
    for (const d of document.querySelectorAll('details[open]')) zones.push({ b: d.querySelector('summary'), z: d });
    let max = 0, ou = '';
    for (const c of document.querySelectorAll(`[aria-expanded], details > summary${R.depliant ? `, ${R.depliant}` : ''}`)) {
      if (!visible(c) || ignore(c)) continue;
      const p = 1 + zones.filter(({ b, z }) => b !== c && z.contains(c) && !c.contains(b)).length;
      if (p > max) { max = p; ou = decrire(c); }
    }
    return { max, ou };
  }

  /** Poids de l'écran (F12) : mots du contenu, cibles visibles. */
  /** Contenu rogné sans indice : un élément à débordement caché dont le contenu dépasse sa boîte. */
  function rognes(racine) {
    return [...racine.querySelectorAll('*')].filter((e) => {
      if (!visible(e) || ignore(e)) return false;
      const cs = getComputedStyle(e);
      return /hidden|clip/.test(cs.overflowY) && e.scrollHeight > e.clientHeight + 1;
    }).map((e) => ({ nom: decrire(e), cache: e.scrollHeight - e.clientHeight }));
  }

  function poids(racine) {
    const mots = normal(racine.innerText).split(' ').filter((m) => /[\p{L}\p{N}]/u.test(m)).length;
    const cibles = [...document.querySelectorAll('a[href], button, input:not([type="hidden"]), select, textarea, summary, [role="button"], [role="link"]')]
      .filter((e) => visible(e) && !ignore(e)).length;
    return { mots, cibles };
  }

  /** Hauteurs en vh dans les feuilles de style lisibles et les styles en ligne (F14). dvh, svh et lvh passent. */
  function stylesVh() {
    const VH = /(^|[^a-z])\d*\.?\d+vh\b/i;
    const PROPS = ['height', 'min-height', 'max-height'];
    const out = [];
    const lire = (regles) => {
      for (const r of regles) {
        if (r.cssRules && !r.style) { lire(r.cssRules); continue; }
        if (!r.style) continue;
        for (const p of PROPS) { const v = r.style.getPropertyValue(p); if (VH.test(v)) out.push({ selecteur: r.selectorText, propriete: p, valeur: v }); }
        if (r.cssRules) lire(r.cssRules);
      }
    };
    for (const f of document.styleSheets) { try { lire(f.cssRules); } catch (e) { deduits.push(`feuille de style illisible (autre origine) : ${f.href}`); } }
    for (const el of document.querySelectorAll('[style]')) {
      for (const p of PROPS) { const v = el.style.getPropertyValue(p); if (VH.test(v)) out.push({ selecteur: decrire(el), propriete: p, valeur: v }); }
    }
    return out;
  }

  scrollTo(0, 0);
  const b = barre();
  const l = b ? b.el.getBoundingClientRect().top : innerHeight;
  const racine = contenu();
  return {
    ligne: Math.round(l), fenetre: innerHeight, largeur: innerWidth,
    barre: b ? { nom: decrire(b.el), source: b.source } : null,
    ...blocs(racine, l, b && b.el),
    actions: actions(racine), verdict: verdict(),
    decisions: decisions(), profondeur: profondeur(), poids: poids(racine), stylesVh: stylesVh(), rognes: rognes(racine),
    deduits,
  };
}
