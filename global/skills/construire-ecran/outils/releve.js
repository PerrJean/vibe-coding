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
  const mesure = {
    ligne: Math.round(l), fenetre: innerHeight, largeur: innerWidth,
    barre: b ? { nom: decrire(b.el), source: b.source } : null,
    ...blocs(racine, l, b && b.el),
    actions: actions(racine), verdict: verdict(),
    decisions: decisions(), profondeur: profondeur(), poids: poids(racine), stylesVh: stylesVh(), rognes: rognes(racine),
    deduits,
  };
  // Après le budget : les contrôles F15 à F20 changent la page un instant (focus, états, texte doublé) puis la rendent.
  mesure.controles = releverControles({ visible, ignore, decrire });
  return mesure;
}

// Contrôles F15 à F20 (references/regles.md). Chacun rend { erreur } s'il échoue, sans bloquer le relevé.
const ACTIFS = 'a[href], button, input:not([type="hidden"]), select, textarea, summary, [tabindex]:not([tabindex="-1"]), '
  + '[contenteditable="true"], [contenteditable=""], [role="button"], [role="link"]';
const APPUYABLES = 'button, [role="button"], input[type="submit"], input[type="button"], input[type="reset"], summary, a[href]';
const LISTE_MAX = 200;
const actifs = (o, sel = ACTIFS) => [...document.querySelectorAll(sel)].filter((e) => o.visible(e) && !o.ignore(e)).slice(0, LISTE_MAX);

/** Toutes les règles lisibles des feuilles de style, à plat ; les feuilles d'une autre origine sont sautées. */
function reglesLisibles() {
  const out = [];
  const lire = (regles) => { for (const r of regles) { out.push(r); if (r.cssRules) lire(r.cssRules); } };
  for (const f of document.styleSheets) { try { lire(f.cssRules); } catch (e) { /* signalé par stylesVh */ } }
  return out;
}

/** Ce qui se voit d'un élément : ses styles, ceux de ses pseudo-éléments, de ses premiers enfants, de son voisin
 *  suivant et de son parent (un état se montre souvent par l'un d'eux). */
function empreinte(el) {
  const PROPS = ['color', 'background-color', 'background-image', 'border-top-color', 'border-bottom-color',
    'border-top-width', 'border-bottom-width', 'outline-style', 'outline-width', 'outline-color', 'box-shadow',
    'opacity', 'filter', 'text-decoration-line', 'font-weight', 'transform'];
  const parts = [];
  const lire = (e, p) => { const cs = getComputedStyle(e, p); parts.push(PROPS.map((k) => cs.getPropertyValue(k)).join('|')); };
  lire(el); lire(el, '::before'); lire(el, '::after');
  for (const c of [...el.children].slice(0, 5)) lire(c);
  if (el.nextElementSibling) lire(el.nextElementSibling);
  if (el.parentElement) lire(el.parentElement);
  return parts.join('§');
}

/** F19 : animations en cours à la mesure, éléments qui bougent (animation, transition de position ou de forme), et
 *  présence d'une règle prefers-reduced-motion (feuilles lisibles, scripts en ligne). */
function releverAnimations(o) {
  const MOUVEMENT = /transform|translate|scale|rotate|^(top|left|right|bottom|inset|all)$|^margin/;
  const reduit = reglesLisibles().some((r) => r.media && /prefers-reduced-motion/.test(r.media.mediaText))
    || [...document.querySelectorAll('script:not([src])')].some((s) => s.textContent.includes('prefers-reduced-motion'));
  const auChargement = [];
  let mouvement = 0;
  for (const e of document.querySelectorAll('body *')) {
    if (o.ignore(e) || !o.visible(e)) continue;
    const cs = getComputedStyle(e);
    if (cs.animationName && cs.animationName !== 'none') { auChargement.push(`${o.decrire(e)} (${cs.animationName})`); mouvement++; continue; }
    const durees = cs.transitionDuration.split(',').map(parseFloat);
    if (cs.transitionProperty.split(',').some((p, i) => (durees[i % durees.length] || 0) > 0 && MOUVEMENT.test(p.trim()))) mouvement++;
  }
  for (const a of document.getAnimations ? document.getAnimations() : []) {
    if (a.playState === 'running' && a.constructor.name === 'Animation') { auChargement.push(`animation par script${a.effect && a.effect.target ? ` sur ${o.decrire(a.effect.target)}` : ''}`); mouvement++; }
  }
  return { auChargement: auChargement.slice(0, LISTE_MAX), mouvement, reduit };
}

/** F20 : viewport-fit=cover déclaré, et env(safe-area-inset-*) présent dans les styles lisibles ou en ligne. */
function releverZonesSures() {
  const meta = document.querySelector('meta[name="viewport"]');
  const cover = !!meta && /viewport-fit\s*=\s*cover/i.test(meta.content);
  if (!cover) return { cover, inset: false };
  const inset = reglesLisibles().some((r) => !r.cssRules && (r.cssText || '').includes('safe-area-inset'))
    || [...document.querySelectorAll('[style]')].some((e) => e.getAttribute('style').includes('safe-area-inset'));
  return { cover, inset };
}

/** F18 : éléments actifs dont la surbrillance au toucher du navigateur n'est pas transparente. */
function releverToucher(o) {
  const liste = actifs(o);
  const lire = (e) => getComputedStyle(e).getPropertyValue('-webkit-tap-highlight-color');
  if (liste.length && !lire(liste[0])) return { erreur: '-webkit-tap-highlight-color illisible (navigateur sans cette propriété)' };
  const transparente = (c) => { const v = c.match(/[\d.]+/g); return c === 'transparent' || (!!v && v.length >= 4 && Number(v[3]) === 0); };
  const avec = liste.filter((e) => !transparente(lire(e)));
  return { avec: avec.map(o.decrire), couleur: avec.length ? lire(avec[0]) : '' };
}

/** F16 : chaque élément actif reçoit le focus par script ; son apparence est comparée au repos. Si rien ne change et
 *  que :focus-visible n'est pas déclenché, l'élément est « non mesuré » (focus visible attendu au clavier seulement). */
function releverFocus(o) {
  if (document.activeElement && document.activeElement !== document.body) document.activeElement.blur();
  const liste = actifs(o).filter((e) => !e.disabled);
  const repos = liste.map(empreinte);
  const sans = [];
  let nonMesures = 0;
  liste.forEach((e, i) => {
    e.focus({ preventScroll: true, focusVisible: true });
    if (document.activeElement !== e || empreinte(e) !== repos[i]) return;
    if (e.matches(':focus-visible')) sans.push(o.decrire(e)); else nonMesures++;
  });
  return { total: liste.length, sans, nonMesures };
}

/** F17 : désactivé et choisi comparés au même élément remis au repos un instant ; appuyé : une règle :active lisible
 *  qui vise l'élément. Un choix au dessin natif du navigateur (case, bouton radio visibles) se voit déjà. */
function releverEtats(o) {
  const comparer = (e, basculer, retablir) => { const avant = empreinte(e); basculer(); const apres = empreinte(e); retablir(); return avant === apres; };
  const desactivesSans = actifs(o).filter((e) => e.disabled || e.getAttribute('aria-disabled') === 'true').filter((e) => (e.disabled
    ? comparer(e, () => { e.disabled = false; }, () => { e.disabled = true; })
    : comparer(e, () => e.setAttribute('aria-disabled', 'false'), () => e.setAttribute('aria-disabled', 'true')))).map(o.decrire);
  const choisisSans = [];
  for (const e of document.querySelectorAll('input[type="checkbox"]:checked, input[type="radio"]:checked')) {
    if (o.ignore(e) || !o.visible(e.closest('label') || e)) continue;
    if (o.visible(e) && getComputedStyle(e).appearance !== 'none') continue;
    const groupe = e.type === 'radio' && e.name ? [...document.querySelectorAll(`input[type="radio"][name="${CSS.escape(e.name)}"]`)] : [e];
    const etat = groupe.map((x) => x.checked);
    if (comparer(e, () => { e.checked = false; }, () => groupe.forEach((x, i) => { x.checked = etat[i]; }))) choisisSans.push(o.decrire(e.closest('label') || e));
  }
  for (const e of actifs(o)) {
    const a = ['aria-pressed', 'aria-selected', 'aria-checked', 'aria-current'].find((x) => e.getAttribute(x) && e.getAttribute(x) !== 'false');
    if (!a) continue;
    const v = e.getAttribute(a);
    if (comparer(e, () => e.setAttribute(a, 'false'), () => e.setAttribute(a, v))) choisisSans.push(o.decrire(e));
  }
  // Le sélecteur de chaque règle :active, coupé après le composé qui porte :active, sans les pseudo-classes d'action.
  const appui = [];
  for (const r of reglesLisibles()) {
    if (!r.selectorText || !r.selectorText.includes(':active')) continue;
    for (const s of r.selectorText.split(',')) {
      const i = s.indexOf(':active');
      if (i < 0) continue;
      const fin = s.slice(i).search(/[\s>+~]/);
      const tete = (fin < 0 ? s : s.slice(0, i + fin)).replace(/:(active|hover|focus-visible|focus-within|focus)\b/g, '').trim();
      appui.push(!tete || /[\s>+~]$/.test(tete) ? `${tete}*` : tete);
    }
  }
  const appuyable = (e) => appui.some((s) => { try { return e.matches(s); } catch (x) { return false; } });
  const appuyesSans = actifs(o, APPUYABLES).filter((e) => !e.disabled && (e.tagName !== 'A' || getComputedStyle(e).display !== 'inline') && !appuyable(e)).map(o.decrire);
  return { desactivesSans, choisisSans, appuyesSans };
}

/** F15 : la taille de chaque texte doublée (hauteur de ligne en px comprise), puis les éléments qui débordent ou rognent
 *  leur contenu sans l'avoir fait avant, et le défilement horizontal ajouté. Les styles en ligne sont rendus ensuite. */
function releverTexteDouble(o) {
  const candidats = [...document.querySelectorAll('body, body *')].filter((e) => !o.ignore(e) && o.visible(e));
  const deborde = (e) => {
    const cs = getComputedStyle(e);
    if (/^(inline|contents)$/.test(cs.display) || /auto|scroll/.test(cs.overflowX + cs.overflowY)) return false;
    return e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1;
  };
  const deja = new Set(candidats.filter(deborde));
  const largeurAvant = Math.max(0, document.documentElement.scrollWidth - innerWidth);
  const gardes = [document.documentElement, ...document.documentElement.querySelectorAll('body, body *')].filter((e) => e.style).map((e) => {
    const cs = getComputedStyle(e);
    return { e, fs: parseFloat(cs.fontSize), lh: cs.lineHeight, ancien: ['font-size', 'line-height'].map((p) => [p, e.style.getPropertyValue(p), e.style.getPropertyPriority(p)]) };
  });
  for (const g of gardes) {
    g.e.style.setProperty('font-size', `${2 * g.fs}px`, 'important');
    if (g.lh.endsWith('px')) g.e.style.setProperty('line-height', `${2 * parseFloat(g.lh)}px`, 'important');
  }
  try {
    const largeur = Math.max(0, document.documentElement.scrollWidth - innerWidth);
    const nouveaux = candidats.filter((e) => !deja.has(e) && deborde(e));
    return {
      defilement: largeur > largeurAvant ? largeur : 0,
      coupes: nouveaux.filter((e) => !nouveaux.some((x) => x !== e && e.contains(x))).slice(0, LISTE_MAX).map(o.decrire),
    };
  } finally {
    for (const g of gardes) for (const [p, v, prio] of g.ancien) { if (v) g.e.style.setProperty(p, v, prio); else g.e.style.removeProperty(p); }
  }
}

function releverControles(o) {
  const sur = (f) => { try { return f(); } catch (e) { return { erreur: String((e && e.message) || e).slice(0, 160) }; } };
  const animations = sur(() => releverAnimations(o));
  const zonesSures = sur(releverZonesSures);
  const toucher = sur(() => releverToucher(o));
  // Sans transitions pendant les essais d'états : un style changé se lit aussitôt, pas au début de sa transition.
  const neutre = document.createElement('style');
  neutre.textContent = '*, *::before, *::after { transition: none !important; }';
  const actif = document.activeElement;
  document.head.appendChild(neutre);
  try {
    return { animations, zonesSures, toucher, focus: sur(() => releverFocus(o)), etatsComposants: sur(() => releverEtats(o)), texte200: sur(() => releverTexteDouble(o)) };
  } finally {
    neutre.remove();
    if (actif && actif !== document.body && actif.focus) actif.focus({ preventScroll: true });
    else if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
    scrollTo(0, 0);
  }
}
