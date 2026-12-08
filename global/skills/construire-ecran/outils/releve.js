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
  + '[contenteditable="true"], [contenteditable=""], [role="button"], [role="link"], [role="tab"]';
const APPUYABLES = 'button, [role="button"], input[type="submit"], input[type="button"], input[type="reset"], summary, a[href]';
const FOCUS_MAX = 200;
const actifs = (o, sel = ACTIFS) => [...document.querySelectorAll(sel)].filter((e) => o.visible(e) && !o.ignore(e));

/** Toutes les règles lisibles des feuilles de style, à plat ; les feuilles d'une autre origine sont sautées. */
function reglesLisibles() {
  const out = [];
  const lire = (regles) => { for (const r of regles) { out.push(r); if (r.cssRules) lire(r.cssRules); } };
  for (const f of document.styleSheets) { try { lire(f.cssRules); } catch (e) { /* signalé par stylesVh */ } }
  return out;
}

/** Ce qui se voit d'un élément : ses styles, ceux de ses pseudo-éléments et de ses premiers enfants ; `large` ajoute
 *  son voisin suivant et son parent (un état se montre souvent par l'un d'eux). */
function empreinte(el, large = true) {
  const PROPS = ['color', 'background-color', 'background-image', 'border-top-color', 'border-bottom-color',
    'border-top-width', 'border-bottom-width', 'outline-style', 'outline-width', 'outline-color', 'box-shadow',
    'opacity', 'filter', 'text-decoration-line', 'font-weight', 'transform'];
  const parts = [];
  const lire = (e, p) => { const cs = getComputedStyle(e, p); parts.push(PROPS.map((k) => cs.getPropertyValue(k)).join('|')); };
  lire(el); lire(el, '::before'); lire(el, '::after');
  for (const c of [...el.children].slice(0, 5)) lire(c);
  if (large && el.nextElementSibling) lire(el.nextElementSibling);
  if (large && el.parentElement) lire(el.parentElement);
  return parts.join('§');
}

/** F19 : animations par images clés (CSS) ou par script, déclarées à la mesure, et présence d'une règle
 *  prefers-reduced-motion dans les feuilles lisibles. Les transitions ne comptent pas. */
function releverAnimations(o) {
  const reduit = reglesLisibles().some((r) => r.media && /prefers-reduced-motion/.test(r.media.mediaText));
  const animees = [];
  for (const e of document.querySelectorAll('body *')) {
    if (o.ignore(e) || !o.visible(e)) continue;
    const nom = getComputedStyle(e).animationName;
    if (nom && nom !== 'none') animees.push(`${o.decrire(e)} (${nom})`);
  }
  for (const a of document.getAnimations ? document.getAnimations() : []) {
    if (a.playState === 'running' && a.constructor.name === 'Animation') animees.push(`animation par script${a.effect && a.effect.target ? ` sur ${o.decrire(a.effect.target)}` : ''}`);
  }
  return { animees, reduit };
}

/** F20 : viewport-fit=cover déclaré, et env(safe-area-inset-*) présent dans une déclaration lisible ou en ligne. */
function releverZonesSures() {
  const meta = document.querySelector('meta[name="viewport"]');
  const cover = !!meta && /viewport-fit\s*=\s*cover/i.test(meta.content);
  if (!cover) return { cover, inset: false };
  const inset = reglesLisibles().some((r) => r.style && r.style.cssText.includes('safe-area-inset'))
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
  const tous = actifs(o).filter((e) => !e.disabled);
  const liste = tous.slice(0, FOCUS_MAX);
  const repos = liste.map((e) => empreinte(e));
  const sans = [];
  let nonMesures = 0;
  liste.forEach((e, i) => {
    e.focus({ preventScroll: true, focusVisible: true });
    if (document.activeElement !== e) { nonMesures++; return; }
    if (empreinte(e) !== repos[i]) return;
    if (e.matches(':focus-visible')) sans.push(o.decrire(e)); else nonMesures++;
  });
  if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
  return { total: tous.length, mesures: liste.length, sans, nonMesures };
}

/** F17, choisi par un attribut ARIA : comparé aux éléments voisins du même genre qui ne le sont pas (le style suit
 *  souvent une classe ou un data-state, pas l'attribut). Sans voisin de comparaison, l'élément n'est pas jugé. */
function choisisAria(o) {
  const ARIA = ['aria-pressed', 'aria-selected', 'aria-checked', 'aria-current'];
  const choisi = (e) => ARIA.some((a) => e.getAttribute(a) && e.getAttribute(a) !== 'false');
  const tous = actifs(o);
  const sans = [];
  for (const e of tous.filter(choisi)) {
    const attr = ARIA.find((a) => e.getAttribute(a) && e.getAttribute(a) !== 'false');
    const groupe = e.closest('[role="tablist"], [role="radiogroup"], [role="group"], [role="toolbar"], nav, ul, ol') || e.parentElement;
    const proches = tous.filter((x) => x !== e && groupe.contains(x) && x.tagName === e.tagName && !x.disabled && !choisi(x));
    // D'abord les voisins qui portent le même attribut à false, ou le même rôle : ce sont les mêmes contrôles au repos.
    const memes = proches.filter((x) => x.getAttribute(attr) === 'false' || (e.getAttribute('role') && x.getAttribute('role') === e.getAttribute('role')));
    const pairs = memes.length ? memes : proches;
    const moi = empreinte(e, false);
    if (pairs.some((x) => empreinte(x, false) === moi)) sans.push(o.decrire(e));
  }
  return sans;
}

/** Coupe une liste de sélecteurs aux virgules de premier niveau, pas à celles de :is(), :not() ou d'un attribut. */
function couperSelecteurs(liste) {
  const out = [];
  let prof = 0, debut = 0;
  for (let i = 0; i < liste.length; i++) {
    const c = liste[i];
    if (c === '\\') { i++; continue; }
    if (c === '(' || c === '[') prof++;
    else if (c === ')' || c === ']') prof--;
    else if (c === ',' && prof === 0) { out.push(liste.slice(debut, i)); debut = i + 1; }
  }
  out.push(liste.slice(debut));
  return out;
}

/** Les sélecteurs des règles :active, chaque pseudo-classe d'action remplacée par :is(*) (toujours valide, y compris
 *  dans :is(:active, .x)) ; `&` d'une règle imbriquée remplacé par le sélecteur de chaque règle parente, en remontant
 *  (@media sauté). Un élément est appuyable s'il est visé, ou s'il contient la cible (button:active > span). */
function selecteursAppui() {
  const ACTIVE = /(?<!\\):active(?![\w-])/;
  const out = [];
  for (const r of reglesLisibles()) {
    if (!r.selectorText || !ACTIVE.test(r.selectorText)) continue;
    for (const s of couperSelecteurs(r.selectorText)) {
      if (!ACTIVE.test(s)) continue;
      let sel = s.replace(/(?<!\\):(active|hover|focus-visible|focus-within|focus)(?![\w-])/g, ':is(*)').trim();
      for (let p = r.parentRule; p && sel.includes('&'); p = p.parentRule) {
        if (p.selectorText) sel = sel.replace(/&/g, `:is(${p.selectorText})`);
      }
      if (!sel.includes('&')) out.push(sel);
    }
  }
  return out;
}

/** F17 : désactivé et case choisie comparés au même élément remis au repos un instant ; choisi par ARIA comparé à ses
 *  voisins ; appuyé : une règle :active lisible qui vise l'élément. Une case au dessin natif se voit déjà. */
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
  choisisSans.push(...choisisAria(o));
  const appui = selecteursAppui();
  const appuyable = (e) => appui.some((s) => { try { return e.matches(s) || !!e.querySelector(s); } catch (x) { return false; } });
  const appuyesSans = actifs(o, APPUYABLES).filter((e) => !e.disabled && (e.tagName !== 'A' || getComputedStyle(e).display !== 'inline') && !appuyable(e)).map(o.decrire);
  return { desactivesSans, choisisSans, appuyesSans };
}

/** F15 : la taille de chaque texte doublée (hauteur de ligne en px comprise), puis les éléments qui débordent ou rognent
 *  leur contenu sans l'avoir fait avant, et le défilement horizontal ajouté. La largeur se compare à clientWidth : sur
 *  un téléphone, innerWidth s'élargit avec le contenu (page dézoomée). Les styles sont rendus par releverControles. */
function releverTexteDouble(o) {
  const candidats = [...document.querySelectorAll('body, body *')].filter((e) => !o.ignore(e) && o.visible(e));
  const deborde = (e) => {
    const cs = getComputedStyle(e);
    if (/^(inline|contents)$/.test(cs.display) || /auto|scroll/.test(cs.overflowX + cs.overflowY)) return false;
    return e.scrollHeight > e.clientHeight + 1 || e.scrollWidth > e.clientWidth + 1;
  };
  const deja = new Set(candidats.filter(deborde));
  const racine = document.documentElement;
  const largeurAvant = Math.max(0, racine.scrollWidth - racine.clientWidth);
  const tailles = [racine, ...racine.querySelectorAll('body, body *')].filter((e) => e.style)
    .map((e) => { const cs = getComputedStyle(e); return [e, parseFloat(cs.fontSize), cs.lineHeight]; });
  for (const [e, fs, lh] of tailles) {
    e.style.setProperty('font-size', `${2 * fs}px`, 'important');
    if (lh.endsWith('px')) e.style.setProperty('line-height', `${2 * parseFloat(lh)}px`, 'important');
  }
  const largeur = Math.max(0, racine.scrollWidth - racine.clientWidth);
  const nouveaux = new Set(candidats.filter((e) => !deja.has(e) && deborde(e)));
  // Le plus profond seulement : un parent qui déborde parce que son enfant déborde n'est pas nommé.
  const coupes = [...nouveaux].filter((e) => ![...e.querySelectorAll('*')].some((x) => nouveaux.has(x)));
  return { defilement: largeur > largeurAvant ? largeur : 0, coupes: coupes.map(o.decrire) };
}

/** Rend l'attribut style d'un élément. Chromium réécrit un style en ligne changé par le CSSOM à la lecture suivante,
 *  même après removeAttribute (il reste style="") : on le relit avant de le retirer, jusqu'à ce qu'il parte. */
function rendreStyle(e, v) {
  if (v !== null) { e.style.cssText = v; return; } // cssText passe sous une CSP sans 'unsafe-inline', setAttribute non
  for (let k = 0; k < 3 && e.getAttribute('style') !== null; k++) e.removeAttribute('style');
}

/** Joue les contrôles, puis rend la page : attribut style des éléments que F15 a changés, focus, défilement. Les
 *  transitions sont coupées par une feuille construite (adoptedStyleSheets), que la politique CSP de la page ne bloque
 *  pas : un état changé se lit aussitôt. */
function releverControles(o) {
  const sur = (f) => { try { return f(); } catch (e) { return { erreur: String((e && e.message) || e).slice(0, 160) }; } };
  const animations = sur(() => releverAnimations(o));
  const zonesSures = sur(releverZonesSures);
  const toucher = sur(() => releverToucher(o));
  const actif = document.activeElement;
  const styles = [...document.querySelectorAll('html, body, body *')].filter((e) => e.style).map((e) => [e, e.getAttribute('style')]);
  const adoptees = document.adoptedStyleSheets;
  try {
    if (adoptees && typeof CSSStyleSheet === 'function' && CSSStyleSheet.prototype.replaceSync) {
      const neutre = new CSSStyleSheet();
      neutre.replaceSync('*, *::before, *::after { transition: none !important; }');
      document.adoptedStyleSheets = [...adoptees, neutre];
    }
    return { animations, zonesSures, toucher, focus: sur(() => releverFocus(o)), etatsComposants: sur(() => releverEtats(o)), texte200: sur(() => releverTexteDouble(o)) };
  } finally {
    if (adoptees) document.adoptedStyleSheets = adoptees;
    for (const [e, v] of styles) rendreStyle(e, v);
    if (actif && actif !== document.body && actif.focus) actif.focus({ preventScroll: true });
    else if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
    scrollTo(0, 0);
  }
}
