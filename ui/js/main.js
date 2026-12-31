// Démarrage : GET /api/v1/me décide entre l'accueil public (401) et l'application.
import { h, mount } from './dom.js';
import { t, initLang } from './i18n.js';
import { get, post, onUnauthorized } from './api.js';
import { errorState } from './components/ui.js';
import { startApp } from './app.js';
import { renderPublic } from './pages/public.js';
import { parseHash, buildHash } from './router.js';
import { registerServiceWorker } from './pwa.js';
import { EMBED, embedSessionLost } from './embed.js';

// Lien venu d'un courriel ou d'une notification (`/monitors/6`) : la route passe dans le hash.
// Les entrées de langue (/en/, /es/, /ar/…) restent telles quelles : ce ne sont pas des routes.
const LANG_ENTRY = /^\/(en|es|de|it|pt|pl|el|ar|zh|nl|sv|nb|cs|hu|ro|sk|hr|sl|tr|ja|ko)\/(index\.html)?$/;
if (location.pathname !== '/' && location.pathname !== '/index.html' && !LANG_ENTRY.test(location.pathname) && !location.hash) {
  history.replaceState(null, '', '/#' + location.pathname + location.search);
}

const root = document.getElementById('root');
const MOBILE_NEXT = '/api/auth/mobile/fin';
// Le service hébergé porte dans sa page un accueil écrit en HTML (site/accueils.mjs), que theme-boot.js laisse
// voir tant que rien n'annonce une session. Lu avant tout rendu : #root est remplacé ensuite.
const VITRINE = location.hostname === 'hypha.s33d.fr' && !document.documentElement.classList.contains('attente');
let app = null;

// Repère lu par theme-boot.js au chargement suivant : l'accueil ne passe pas devant une personne connectée.
function markSession(on) {
  try { if (on) localStorage.setItem('hypha.session', '1'); else localStorage.removeItem('hypha.session'); } catch (e) { /* stockage indisponible */ }
}

function showPublic(info) {
  if (EMBED) { embedSessionLost(); return; }
  if (app) { app.teardown(); app = null; }
  markSession(false);
  root.classList.remove('boot');
  renderPublic(root, Object.assign({ onLoggedIn: boot }, info || {}));
}

async function boot() {
  try {
    let me = await get('/me', null, { quiet401: true });
    if (!me || typeof me !== 'object' || !me.user) throw Object.assign(new Error('bad /me'), { status: 401, body: me });
    // Connexion de l'application iOS ou Android sur un serveur à comptes locaux : une fois connecté,
    // retour à la page qui demande l'accord (seul ce chemin est suivi).
    if (new URLSearchParams(location.search).get('suite') === MOBILE_NEXT) {
      location.replace(MOBILE_NEXT);
      return;
    }
    me = await followOrg(me);
    if (!EMBED) registerServiceWorker();
    markSession(true);
    if (app) app.teardown();
    app = startApp(root, me, { onLogout: () => showPublic({ mode: me.mode }) });
  } catch (e) {
    if (e && e.status === 401) {
      showPublic({ mode: e.body && typeof e.body === 'object' ? e.body.mode : undefined });
      return;
    }
    // API injoignable pour un visiteur (panne, ou robot à qui robots.txt interdit /api/) : l'accueil reste, pas l'erreur.
    if (VITRINE && !app) { showPublic({ mode: 'saas' }); return; }
    root.classList.remove('boot');
    document.title = 'HYPHA · ' + t('public.title_suffix');
    mount(root, h('div', { class: 'public' },
      h('div', { class: 'public-top' }, h('span', { class: 'brand' }, h('img', { src: 'assets/img/hypha.svg', alt: '' }), h('span', { class: 'brand-name' }, 'HYPHA'))),
      h('div', { style: { maxWidth: '520px', margin: '10vh auto', width: '100%' } }, errorState(e, boot))));
  }
}

// Lien d'une notification (`…&org=<espace>`) : on passe dans l'espace du problème avant d'afficher la page,
// puis le paramètre quitte l'adresse. Un espace dont on n'est pas membre est ignoré.
async function followOrg(me) {
  const loc = parseHash();
  const want = Number(loc.params.get('org'));
  if (!loc.params.has('org')) return me;
  loc.params.delete('org');
  history.replaceState(null, '', buildHash(loc.path, loc.params));
  if (!want || !me.org || me.org.id === want || !(me.orgs || []).some((o) => o.id === want)) return me;
  try {
    const next = await post('/orgs/switch', { org_id: want });
    return next && next.user ? next : me;
  } catch (e) {
    return me;
  }
}

// Clic sur une notification alors que l'application est ouverte : le service worker passe le lien.
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.addEventListener('message', (e) => {
    const d = e.data || {};
    if (d.type !== 'hypha:open' || typeof d.url !== 'string') return;
    let u;
    try { u = new URL(d.url, location.origin); } catch (err) { return; }
    if (u.origin !== location.origin) return;
    history.pushState(null, '', u.pathname + u.search + u.hash);
    boot();
  });
}

onUnauthorized(() => {
  if (app) showPublic({ expired: true });
});

// La langue retenue (espagnol, arabe…) se charge avant le premier rendu.
initLang().then(boot);
