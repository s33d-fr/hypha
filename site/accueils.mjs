// Accueil public écrit en HTML dans ui/index.html et ui/<langue>/index.html (22 langues), pour les moteurs et les
// assistants qui lisent la page sans exécuter JavaScript.
//   node site/accueils.mjs              réécrit #root, le titre, la description et les données structurées
//   node site/accueils.mjs --verifier   n'écrit rien ; code 1 si une page n'est plus à jour ou si un prix diverge
// Une seule source : la page est rendue par ui/js/pages/public.js (celle que voit le visiteur) avec les textes de
// ui/assets/i18n/, sur un DOM réduit à ce que ui/js/dom.js utilise. Les offres viennent de site/offres.json.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ICI = path.dirname(fileURLToPath(import.meta.url));
const UI = path.join(ICI, '..', 'ui');
const SITE = 'https://hypha.s33d.fr';
const VIDES = new Set(['img', 'input', 'br', 'hr', 'path']);
const BLOCS = new Set(['header', 'main', 'section', 'footer']);
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

// ── DOM réduit ────────────────────────────────────────────────────────────────────────────────
class Node {
  constructor() { this.childNodes = []; this.parentNode = null; }
  get firstChild() { return this.childNodes[0] || null; }
  appendChild(n) { n.parentNode = this; this.childNodes.push(n); return n; }
  removeChild(n) { this.childNodes = this.childNodes.filter((x) => x !== n); n.parentNode = null; return n; }
}
class Texte extends Node {
  constructor(v) { super(); this.valeur = v; }
  html() { return esc(this.valeur); }
}
class Element extends Node {
  constructor(nom) {
    super();
    this.nom = nom; this.attrs = new Map(); this.style = {}; this.dataset = {};
    this.classList = {
      add: (c) => this.classer(c, true), remove: (c) => this.classer(c, false), toggle: (c, on) => this.classer(c, on),
    };
  }
  classer(c, on) {
    const l = (this.attrs.get('class') || '').split(' ').filter((x) => x && x !== c);
    if (on) l.push(c);
    if (l.length) this.attrs.set('class', l.join(' ')); else this.attrs.delete('class');
  }
  set className(v) { if (v) this.attrs.set('class', v); }
  set selected(v) { if (v) this.attrs.set('selected', ''); }
  set tabIndex(v) { this.attrs.set('tabindex', String(v)); }
  set textContent(v) { this.childNodes = []; if (v !== '') this.appendChild(new Texte(String(v))); }
  get isConnected() { return false; }
  setAttribute(k, v) { this.attrs.set(k, String(v)); }
  addEventListener() {}
  closest(sel) {
    const role = /^\[role="(.+)"\]$/.exec(sel)[1];
    for (let n = this; n; n = n.parentNode) if (n.attrs && n.attrs.get('role') === role) return n;
    return null;
  }
  querySelector() { return null; }
  html() {
    if (Object.keys(this.style).length || Object.keys(this.dataset).length) throw new Error(`style ou dataset non rendu sur <${this.nom}>`);
    const a = [...this.attrs].map(([k, v]) => (v === '' && k !== 'alt' ? ` ${k}` : ` ${k}="${esc(v)}"`)).join('');
    if (VIDES.has(this.nom)) return `<${this.nom}${a}>` + (this.nom === 'path' ? '</path>' : '');
    return `<${this.nom}${a}>${this.childNodes.map((c) => c.html()).join('')}</${this.nom}>` + (BLOCS.has(this.nom) ? '\n' : '');
  }
}
globalThis.Node = Node;
globalThis.document = {
  documentElement: new Element('html'),
  createElement: (n) => new Element(n), createElementNS: (_, n) => new Element(n), createTextNode: (v) => new Texte(v),
  getElementById: () => null, querySelector: () => null,
};
globalThis.window = { addEventListener() {} };
globalThis.location = { hash: '', pathname: '/', search: '', hostname: 'hypha.s33d.fr' };
globalThis.localStorage = { getItem: () => null, setItem() {}, removeItem() {} };

const module = (f) => import(new URL(`../ui/js/${f}`, import.meta.url).href);
const { t, setLang, languages } = await module('i18n.js');
const { renderPublic } = await module('pages/public.js');

// ── Pages ─────────────────────────────────────────────────────────────────────────────────────
const OFFRES = JSON.parse(fs.readFileSync(path.join(ICI, 'offres.json'), 'utf8'));
const verifier = process.argv.includes('--verifier');
let ecarts = 0;
const dire = (m) => { ecarts++; console.log('ÉCART ' + m); };

function remplacer(s, motif, par, quoi) {
  const n = (s.match(new RegExp(motif.source, motif.flags + 'g')) || []).length;
  if (n !== 1) throw new Error(`${quoi} : ${n} emplacements au lieu d'un`);
  return s.replace(motif, () => par);
}

for (const { code } of languages()) {
  if (!await setLang(code)) throw new Error('langue illisible : ' + code);
  const url = code === 'fr' ? '/' : `/${code}/`;
  const root = new Element('div');
  renderPublic(root, { mode: 'saas' });
  const acc = root.firstChild;
  acc.classer('accueil-statique', true);
  // <base href="/"> : une ancre seule mènerait à la racine française.
  const corps = acc.html().replace(/href="#/g, `href="${url}#`).trimEnd();

  const fichier = path.join(UI, url.slice(1), 'index.html');
  const avant = fs.readFileSync(fichier, 'utf8').replace(/\r\n/g, '\n');
  const titre = t('public.page_title');
  const desc = t('public.desc');
  const donnees = {
    '@context': 'https://schema.org', '@type': 'SoftwareApplication', name: 'HYPHA', url: SITE + url, inLanguage: code, description: desc,
    applicationCategory: 'BusinessApplication', operatingSystem: 'Linux, Windows, macOS',
    image: SITE + '/assets/img/accueil-demo-' + (/assets\/img\/accueil-demo-([a-z]{2})\.webp/.exec(corps)[1]) + '.webp',
    publisher: { '@type': 'Organization', '@id': 'https://www.s33d.fr/#organization', name: 'S33D', url: 'https://www.s33d.fr/' },
    offers: OFFRES,
    sameAs: ['https://github.com/s33d-fr/hypha', 'https://www.youtube.com/@hypha-s33d', 'https://alternativeto.net/software/hypha-by-s33d/'],
  };
  let s = avant;
  s = remplacer(s, /<title>[^<]*<\/title>/, `<title>${esc(titre)}</title>`, `${url} titre`);
  s = remplacer(s, /<meta name="description" content="[^"]*">/, `<meta name="description" content="${esc(desc)}">`, `${url} description`);
  s = remplacer(s, /<meta property="og:title" content="[^"]*">/, `<meta property="og:title" content="${esc(titre)}">`, `${url} og:title`);
  s = remplacer(s, /<meta property="og:description" content="[^"]*">/, `<meta property="og:description" content="${esc(desc)}">`, `${url} og:description`);
  s = remplacer(s, /<script type="application\/ld\+json">.*?<\/script>/, `<script type="application/ld+json">${JSON.stringify(donnees)}</script>`, `${url} données structurées`);
  s = remplacer(s, /<body>[\s\S]*<\/body>/, `<body>\n  <div id="root">\n<div class="boot accueil-attente"><div class="boot-mark" aria-hidden="true"></div></div>\n${corps}\n  </div>\n</body>`, `${url} corps`);

  // Les prix de l'accueil sont ceux de la page des tarifs de la même langue.
  const tarifs = fs.readFileSync(path.join(UI, code === 'fr' ? 'tarifs' : `${code}/pricing`, 'index.html'), 'utf8');
  for (const k of ['pro', 'ent']) if (!tarifs.includes(`<p class="price">${t(`public.prix.${k}.v`)}</p>`)) dire(`${url} : prix « ${t(`public.prix.${k}.v`)} » absent de la page des tarifs`);
  if ((s.match(/<h1[ >]/g) || []).length !== 1) dire(`${url} : un seul H1 attendu`);
  for (const [, cible] of corps.matchAll(/href="(\/[^"#?]*\/)"/g)) if (!fs.existsSync(path.join(UI, cible, 'index.html'))) dire(`${url} : lien mort ${cible}`);

  if (s === avant) continue;
  if (verifier) dire(`${url} : page à réécrire (node site/accueils.mjs)`);
  else { fs.writeFileSync(fichier, s); console.log('écrit ' + url); }
}
console.log(ecarts ? `${ecarts} écart(s)` : '22 accueils à jour');
process.exit(ecarts ? 1 : 0);
