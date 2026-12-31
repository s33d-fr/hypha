// Accueil public : présentation de HYPHA, installation de l'agent et connexion (SSO S33D, ou compte
// local en auto-hébergé). Styles : assets/css/accueil.css (charte S33D, tout sous .acc).
// La page du service hébergé est aussi écrite en HTML dans ui/index.html et ui/<langue>/index.html, pour les
// lecteurs sans JavaScript : après un changement ici ou dans les clés public.*, lancer `node site/accueils.mjs`.
import { h, icon, mount } from '../dom.js';
import { t, getLang, setLang, languages } from '../i18n.js';

// Documentation, tarifs, FAQ et pages légales existent dans les 22 langues de l'interface (site/build.py).
import { post } from '../api.js';

const POINTS = [
  ['infra', 'public.p.infra.t', 'public.p.infra.d'],
  ['logs', 'public.p.logs.t', 'public.p.logs.d'],
  ['apm', 'public.p.apm.t', 'public.p.apm.d'],
  ['monitor', 'public.p.monitors.t', 'public.p.monitors.d'],
  ['dashboard', 'public.p.dash.t', 'public.p.dash.d'],
  ['synthetic', 'public.p.synth.t', 'public.p.synth.d'],
];

const CHIFFRES = ['pro', 'step', 'port', 'free'];
const FORMULES = [['pro', 'Pro'], ['ent', 'Entreprise']];
const CONTACT = 'mailto:contact@s33d.fr?subject=HYPHA%20Entreprise';
// Captures de démonstration (écran Problèmes, explication réelle du modèle) disponibles par langue.
const DEMOS = ['fr', 'en', 'es', 'de', 'it', 'pt', 'pl', 'el', 'ar', 'zh'];

// Pages publiques (documentation, tarifs, FAQ, pages légales) : générées par site/build.py, une
// adresse par langue.
const SITE_PAGES = {
  fr: { docs: '/docs/', pricing: '/tarifs/', faq: '/faq/', legal: '/mentions-legales/', terms: '/cgv/', privacy: '/confidentialite/', self: '/docs/auto-hebergement/', videos: '/docs/videos/', install: '/docs/agent-linux/' },
  en: { docs: '/en/docs/', pricing: '/en/pricing/', faq: '/en/faq/', legal: '/en/legal-notice/', terms: '/en/terms/', privacy: '/en/privacy/', self: '/en/docs/self-hosting/', videos: '/en/docs/videos/', install: '/en/docs/agent-linux/' },
};
// Autres langues : mêmes chemins que l'anglais, sous /<langue>/ (site/build.py garde les adresses anglaises).
export function sitePage(key) {
  const lg = getLang();
  return SITE_PAGES[lg] ? SITE_PAGES[lg][key] : SITE_PAGES.en[key].replace(/^\/en\//, `/${lg}/`);
}

const SOURCE = 'https://github.com/s33d-fr/hypha';
const BASE = 'https://hypha.s33d.fr';

// Commandes d'installation de l'agent (mêmes lignes que la documentation et que Réglages › Installer l'agent).
function commands(key, version) {
  return {
    linux: `curl -fsSL ${BASE}/install/install.sh | sudo HYPHA_API_KEY=${key} bash`,
    macos: `curl -fsSL ${BASE}/install/install.sh | sudo HYPHA_API_KEY=${key} bash`,
    windows: `[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor 3072; $env:HYPHA_API_KEY='${key}'; iwr -useb ${BASE}/install/install.ps1 | iex`,
    docker: [
      'docker run -d --name hypha-agent --restart unless-stopped --network host --pid host \\',
      '  --cap-add SYS_PTRACE --security-opt apparmor=unconfined \\',
      '  -v /proc:/host/proc:ro -v /sys:/host/sys:ro -v /:/host/root:ro \\',
      '  -v /var/run/docker.sock:/var/run/docker.sock:ro \\',
      '  -v hypha-agent:/var/lib/hypha \\',
      `  -e HYPHA_API_KEY=${key} -e HYPHA_URL=${BASE} \\`,
      `  registre-vm.s33d.fr/hypha/agent-docker:${version || 'latest'}`,
    ].join('\n'),
  };
}
const SYSTEMS = ['linux', 'windows', 'macos', 'docker'];

// Seule une route de l'application (« #/… ») est suivie ; une ancre de l'accueil (« #installer ») ne l'est pas.
function connectUrl(route) {
  const next = '/' + (route || (location.hash.startsWith('#/') ? location.hash : '#/overview'));
  return '/api/auth/connexion?next=' + encodeURIComponent(next);
}

// Mode inconnu : on essaie POST /api/auth/local sans identifiants. La route n'existe qu'en auto-hébergé.
async function probeMode() {
  try {
    await post('/api/auth/local', {}, { quiet401: true });
    return 'selfhosted';
  } catch (e) {
    const code = String((e && e.code) || '').toLowerCase();
    if (/saas|not_selfhosted|disabled|not_available|unsupported/.test(code)) return 'saas';
    if (e && (e.status === 400 || e.status === 401 || e.status === 422)) return 'selfhosted';
    return 'saas';
  }
}

// Version publiée de l'agent (même fichier que celui que lit install.sh).
let agentVersion = null;
async function loadVersion() {
  if (agentVersion) return agentVersion;
  try {
    const r = await fetch('/install/version.txt', { cache: 'no-store' });
    const v = r.ok ? (await r.text()).trim() : '';
    if (/^\d{1,4}\.\d{1,4}\.\d{1,6}$/.test(v)) agentVersion = v;
  } catch (e) { /* hors ligne : liens sans version */ }
  return agentVersion;
}

async function copyText(text) {
  try {
    if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(text); return true; }
  } catch (e) { /* repli ci-dessous */ }
  const area = h('textarea', { style: { position: 'fixed', top: '-1000px', opacity: '0' }, readonly: true }, text);
  document.body.appendChild(area);
  area.select();
  let done = false;
  try { done = document.execCommand('copy'); } catch (e) { done = false; }
  area.remove();
  return done;
}

// Ancre interne sans toucher au hash : le hash porte la route de l'application (et le « next » de la connexion).
function jump(id) {
  return (e) => {
    const el = document.getElementById(id);
    if (!el) return;
    e.preventDefault();
    const still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    el.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' });
    if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '-1');
    el.focus({ preventScroll: true });
  };
}

function brand() {
  return h('a', { class: 'acc-logo', href: '/', 'aria-label': 'HYPHA S33D' },
    h('span', { class: 'acc-logo-mark' }, h('img', { src: 'assets/img/hypha.svg', alt: '', width: 24, height: 24 })),
    h('span', { class: 'acc-logo-texte' }, h('span', { class: 'acc-logo-s33d' }, 'S33D'), h('span', { class: 'acc-logo-nom' }, 'HYPHA')));
}

function title(a, b) {
  return h('h1', { class: 'acc-titre', id: 'acc-titre' }, h('span', t(a)), ' ', h('em', t(b)));
}

// Bloc d'installation : onglets Linux, Windows, macOS, Docker ; commande à copier ; téléchargement manuel.
function installCard() {
  const key = t('public.inst.placeholder');
  const ua = navigator.userAgent || '';
  // « Macintosh » seul : l'iPhone et l'iPad se disent aussi « like Mac OS X ».
  let current = /windows/i.test(ua) ? 'windows' : /Macintosh/.test(ua) ? 'macos' : 'linux';
  const pre = h('pre', { id: 'acc-cmd' });
  const hint = h('p', { class: 'acc-indice' });
  const copyLabel = h('span', t('public.copy'));
  const copyBtn = h('button', { class: 'acc-copier', type: 'button', 'aria-describedby': 'acc-cmd' }, icon('copy', 14), copyLabel);
  const version = h('span', { class: 'acc-version num' });
  const manual = h('div', { class: 'acc-telech' });
  const tabs = SYSTEMS.map((sys) => h('button', {
    type: 'button', role: 'tab', id: 'acc-onglet-' + sys, 'aria-controls': 'acc-panneau',
    onclick: () => { current = sys; paint(); },
    onkeydown: (e) => {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      e.preventDefault();
      const i = (SYSTEMS.indexOf(current) + (e.key === 'ArrowRight' ? 1 : SYSTEMS.length - 1)) % SYSTEMS.length;
      current = SYSTEMS[i];
      paint();
      tabs[i].focus();
    },
  }, t('public.inst.' + sys)));

  function paint() {
    const cmds = commands(key, agentVersion);
    pre.textContent = cmds[current];
    const multi = cmds[current].includes('\n');
    pre.classList.toggle('acc-lignes', multi);
    if (pre.parentNode) pre.parentNode.classList.toggle('acc-lignes', multi);
    hint.textContent = t('public.inst.' + current + '_hint');
    tabs.forEach((b, i) => {
      const on = SYSTEMS[i] === current;
      b.setAttribute('aria-selected', on ? 'true' : 'false');
      b.tabIndex = on ? 0 : -1;
    });
    const panel = pre.closest('[role="tabpanel"]');
    if (panel) panel.setAttribute('aria-labelledby', 'acc-onglet-' + current);
    version.textContent = agentVersion ? t('public.inst.version', { v: agentVersion }) : '';
    const v = agentVersion;
    mount(manual,
      h('b', t('public.inst.manual')),
      h('a', { class: 'acc-pastille', href: '/install/hypha-agent-linux-amd64', download: '' }, icon('download', 14), 'Linux x86_64'),
      h('a', { class: 'acc-pastille', href: '/install/hypha-agent-linux-arm64', download: '' }, icon('download', 14), 'Linux ARM64'),
      h('a', { class: 'acc-pastille', href: '/install/hypha-agent-windows-amd64.exe', download: '' }, icon('download', 14), 'Windows x64'),
      h('a', { class: 'acc-pastille', href: '/install/hypha-agent-darwin-arm64', download: '' }, icon('download', 14), 'macOS Apple Silicon'),
      h('a', { class: 'acc-pastille', href: '/install/hypha-agent-darwin-amd64', download: '' }, icon('download', 14), 'macOS Intel'),
      v ? h('a', { class: 'acc-pastille', href: `/install/hypha-agent_${v}_amd64.deb`, download: '' }, icon('package', 14), '.deb') : null,
      v ? h('a', { class: 'acc-pastille', href: `/install/hypha-agent-${v}-1.x86_64.rpm`, download: '' }, icon('package', 14), '.rpm') : null,
      h('a', { class: 'acc-pastille', href: '/install/SHA256SUMS' }, icon('shield', 14), t('public.inst.sums')),
      version);
  }

  copyBtn.addEventListener('click', async () => {
    const okCopy = await copyText(pre.textContent);
    copyLabel.textContent = t(okCopy ? 'public.copied' : 'public.copy_fail');
    copyBtn.classList.toggle('est-fait', okCopy);
    setTimeout(() => { copyLabel.textContent = t('public.copy'); copyBtn.classList.remove('est-fait'); }, 2200);
  });

  const card = h('div', { class: 'acc-carte' },
    h('div', { class: 'acc-onglets', role: 'tablist', 'aria-label': t('public.inst.systems') }, tabs),
    h('div', { role: 'tabpanel', id: 'acc-panneau' },
      hint,
      h('div', { class: 'acc-cmd' }, pre, copyBtn),
      h('p', { class: 'acc-cle' }, t('public.inst.key_a'), h('code', key), t('public.inst.key_b'))),
    manual);
  paint();
  loadVersion().then((v) => { if (v && card.isConnected) paint(); });
  return card;
}

export function renderPublic(root, info) {
  let mode = info.mode || null;

  // Choix de la langue : liste native (accessible au clavier et sur téléphone), habillée d'un globe.
  function langSwitch() {
    const sel = h('select', { class: 'acc-langue-liste', 'aria-label': t('public.lang') },
      languages().map((l) => h('option', { value: l.code, lang: l.code, selected: l.code === getLang() }, l.label)));
    sel.addEventListener('change', async () => {
      const ok = await setLang(sel.value);
      if (ok) renderPublic(root, Object.assign({}, info, { mode }));
      else sel.value = getLang();
    });
    return h('label', { class: 'acc-langue' }, icon('globe', 16), h('span', { class: 'acc-langue-code', 'aria-hidden': 'true' }, getLang().toUpperCase()), sel);
  }

  // Formulaire du compte local (serveur auto-hébergé).
  function localForm() {
    const login = h('input', { class: 'input', name: 'username', autocomplete: 'username', required: true, placeholder: t('auth.login_id') });
    const pwd = h('input', { class: 'input', type: 'password', name: 'password', autocomplete: 'current-password', required: true, placeholder: t('auth.password') });
    const err = h('div', { class: 'small', style: { color: 'var(--ambre-300)' }, hidden: true, role: 'alert' });
    const submit = h('button', { class: 'acc-btn azur', type: 'submit' }, t('auth.login'));
    const form = h('form', { novalidate: true },
      h('label', { class: 'field' }, h('span', { class: 'lbl' }, t('auth.login_id')), login),
      h('label', { class: 'field' }, h('span', { class: 'lbl' }, t('auth.password')), pwd),
      err, submit);
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      err.hidden = true;
      if (!login.value.trim() || !pwd.value) { err.textContent = t('auth.fill_both'); err.hidden = false; return; }
      submit.disabled = true;
      try {
        await post('/api/auth/local', { login: login.value.trim(), password: pwd.value }, { quiet401: true });
        info.onLoggedIn();
      } catch (ex) {
        submit.disabled = false;
        err.textContent = ex.status === 401 || ex.status === 403 ? t('auth.bad_credentials') : ex.status === 429 ? t('err.429') : ex.status === 0 ? t('err.network') : (ex.detail || t('err.unknown'));
        err.hidden = false;
        pwd.value = '';
        pwd.focus();
      }
    });
    return form;
  }

  function expiredNote() {
    return info.expired ? h('div', { class: 'acc-alerte', role: 'status' }, icon('info', 16), h('span', t('auth.expired'))) : null;
  }

  function topBar(self) {
    return h('header', { class: 'acc-barre' }, h('div', { class: 'acc-env' },
      brand(),
      h('nav', { class: 'acc-nav', 'aria-label': t('public.nav') },
        h('a', { href: sitePage('docs') }, t('public.foot.docs')),
        self ? null : h('a', { href: sitePage('pricing') }, t('public.foot.pricing')),
        self ? null : h('a', { href: sitePage('faq') }, t('public.foot.faq')),
        self ? h('a', { href: SOURCE, rel: 'noopener' }, t('public.foot.source')) : null),
      h('div', { class: 'acc-droite' },
        langSwitch(),
        self ? null : h('a', { class: 'acc-compte', href: connectUrl() }, icon('user', 16), h('span', t('auth.login'))))));
  }

  // Service hébergé par S33D.
  function saasPage() {
    const lang = DEMOS.includes(getLang()) ? getLang() : 'en';
    return [
      topBar(false),
      h('main', { id: 'acc-contenu' },
        h('section', { class: 'acc-heros', 'aria-labelledby': 'acc-titre' },
          h('div', { class: 'acc-env' },
            h('div', { class: 'acc-heros-texte' },
              expiredNote(),
              h('span', { class: 'acc-surtitre' }, t('public.kicker')),
              title('public.saas.h1a', 'public.saas.h1b'),
              h('p', { class: 'acc-chapeau' }, t('public.lead')),
              h('div', { class: 'acc-actions' },
                h('a', { class: 'acc-btn azur', href: connectUrl() }, t('public.start'), icon('arrow', 17)),
                h('a', { class: 'acc-btn verre', href: '#installer', onclick: jump('installer') }, icon('download', 16), t('public.download'))),
              h('p', { class: 'acc-note' }, t('public.start_note'))),
            h('div', { class: 'acc-chiffres' }, CHIFFRES.map((k) => h('div', { class: 'acc-chiffre' },
              h('b', t('public.s.' + k + '.v')), h('span', t('public.s.' + k + '.l'))))),
            h('figure', { class: 'acc-demo' },
              h('div', { class: 'acc-demo-cadre' },
                h('div', { class: 'acc-demo-barre', 'aria-hidden': 'true' }, h('i'), h('i'), h('i'), h('span', 'hypha.s33d.fr')),
                h('img', { src: `assets/img/accueil-demo-${lang}.webp`, width: 2400, height: 1500, alt: t('public.demo_alt'), decoding: 'async', fetchpriority: 'high' })),
              h('figcaption', t('public.demo_cap'))))),
        h('div', { class: 'acc-horizon', 'aria-hidden': 'true' }),

        h('section', { class: 'acc-section', id: 'installer', 'aria-labelledby': 'acc-installer' },
          h('div', { class: 'acc-env' },
            h('div', { class: 'acc-tete' }, h('span', { class: 'acc-embleme' }, icon('download', 26)),
              h('div', h('h2', { id: 'acc-installer' }, t('public.inst.t')), h('p', t('public.inst.d')))),
            h('div', { class: 'acc-install' },
              h('ol', { class: 'acc-pas' },
                h('li', h('b', t('public.step1.t')), h('span', t('public.step1.d')),
                  h('div', h('a', { class: 'acc-btn azur', href: connectUrl() }, t('public.start')))),
                h('li', h('b', t('public.step2.t')), h('span', t('public.step2.d'))),
                h('li', h('b', t('public.step3.t')), h('span', t('public.step3.d'), ' ', h('a', { href: sitePage('install') }, t('public.inst.doc'))))),
              installCard()))),

        h('section', { class: 'acc-section', 'aria-labelledby': 'acc-reparer' },
          h('div', { class: 'acc-env' },
            h('div', { class: 'acc-tete' }, h('span', { class: 'acc-embleme' }, icon('spark', 26)),
              h('div', h('h2', { id: 'acc-reparer' }, t('public.fix.t')), h('p', t('public.fix.d')))),
            h('div', { class: 'acc-trois' }, [1, 2, 3].map((n) => h('div', { class: 'acc-carte acc-etape' },
              h('span', { class: 'acc-etape-num' }, '0' + n),
              h('h3', t(`public.fix.${n}.t`)),
              h('p', t(`public.fix.${n}.d`))))))),

        h('section', { class: 'acc-section', 'aria-labelledby': 'acc-supervise' },
          h('div', { class: 'acc-env' },
            h('div', { class: 'acc-tete' }, h('span', { class: 'acc-embleme' }, icon('overview', 26)),
              h('div', h('h2', { id: 'acc-supervise' }, t('public.p.t')), h('p', t('public.p.d')))),
            h('div', { class: 'acc-points' }, POINTS.map(([ic, ti, de]) => h('div', { class: 'acc-carte acc-point' },
              h('span', { class: 'acc-point-ic' }, icon(ic, 20)),
              h('div', h('b', t(ti)), h('span', t(de)))))))),

        h('section', { class: 'acc-section', id: 'tarifs', 'aria-labelledby': 'acc-tarifs' },
          h('div', { class: 'acc-env' },
            h('div', { class: 'acc-tete' }, h('span', { class: 'acc-embleme' }, icon('check', 26)),
              h('div', h('h2', { id: 'acc-tarifs' }, t('public.foot.pricing')), h('p', t('public.prix.d')))),
            h('div', { class: 'acc-prix' }, FORMULES.map(([k, nom]) => h('div', { class: 'acc-carte acc-formule' },
              h('h3', nom),
              h('p', { class: 'acc-formule-prix' }, h('b', t(`public.prix.${k}.v`)), ' ', h('span', t(`public.prix.${k}.u`))),
              h('ul', [1, 2, 3, 4, 5, 6].map((n) => h('li', t(`public.prix.${k}.${n}`)))),
              k === 'pro' ? h('a', { class: 'acc-btn azur', href: connectUrl('#/settings/billing') }, t('public.prix.pro.cta'))
                : h('a', { class: 'acc-btn clair', href: CONTACT }, t('public.prix.ent.cta'))))),
            h('p', { class: 'acc-prix-tous' }, h('a', { href: sitePage('pricing') }, t('public.prix.tous'))))),

        h('section', { class: 'acc-section' },
          h('div', { class: 'acc-env' },
            h('div', { class: 'acc-bandeau' },
              h('div', h('h2', t('public.self_q')), h('p', t('public.self.d'))),
              h('nav', { 'aria-label': t('public.self_q') },
                h('a', { class: 'acc-btn azur', href: sitePage('self') }, t('public.self_link')),
                h('a', { class: 'acc-btn verre', href: SOURCE, rel: 'noopener' }, t('public.foot.source'))))))),
      footer(false),
    ];
  }

  // Serveur auto-hébergé : la page est celle du serveur du client. Ni tarifs, ni pages légales et
  // commerciales du service hébergé de S33D ; la documentation et le code source restent.
  function selfPage() {
    const card = h('div', { class: 'acc-verre' });
    const kids = [h('h2', t('auth.local_title')), h('p', t('auth.local_text')), localForm()];
    if (info.oidc) kids.push(h('p', { class: 'acc-ou' }, t('auth.or')), h('a', { class: 'acc-btn verre', href: connectUrl() }, icon('lock', 15), t('auth.login')));
    mount(card, kids);
    return [
      topBar(true),
      h('main', { id: 'acc-contenu' },
        h('section', { class: 'acc-heros', 'aria-labelledby': 'acc-titre' },
          h('div', { class: 'acc-env acc-heros-grille' },
            h('div', expiredNote(), title('public.h1a', 'public.h1b'), h('p', { class: 'acc-chapeau' }, t('public.lead_self'))),
            h('aside', card))),
        h('div', { class: 'acc-horizon', 'aria-hidden': 'true' }),
        h('section', { class: 'acc-section', 'aria-labelledby': 'acc-supervise' },
          h('div', { class: 'acc-env' },
            h('div', { class: 'acc-tete' }, h('span', { class: 'acc-embleme' }, icon('overview', 26)),
              h('div', h('h2', { id: 'acc-supervise' }, t('public.p.t')), h('p', t('public.p.d')))),
            h('div', { class: 'acc-points' }, POINTS.map(([ic, ti, de]) => h('div', { class: 'acc-carte acc-point' },
              h('span', { class: 'acc-point-ic' }, icon(ic, 20)),
              h('div', h('b', t(ti)), h('span', t(de))))))))),
      footer(true),
    ];
  }

  function footer(self) {
    const col = (titleKey, links) => h('div', h('h3', t(titleKey)), h('ul', links.filter(Boolean).map((l) => h('li', l))));
    const page = (k) => h('a', { href: sitePage(k) }, t('public.foot.' + k));
    return h('footer', { class: 'acc-pied' }, h('div', { class: 'acc-env' },
      h('div', { class: 'acc-pied-grille' },
        h('div', { class: 'acc-pied-marque' }, brand(), h('p', t(self ? 'public.foot.self_where' : 'public.foot.where'))),
        col('public.foot.col_product', [page('docs'), self ? null : page('pricing'), self ? null : page('faq'), page('videos')]),
        self ? col('public.foot.col_code', [h('a', { href: SOURCE, rel: 'noopener' }, t('public.foot.source'))])
          : col('public.foot.col_legal', [page('legal'), page('terms'), page('privacy'),
            // Rouvre le bandeau de consentement (retrait de l'accord), servi par consentement-boot.js.
            h('a', { href: '#', onclick: (e) => { e.preventDefault(); if (window.S33DCookies) window.S33DCookies.open(); } },
              t('public.foot.cookies'))]),
        col('public.foot.col_s33d', [
          h('a', { href: 'https://www.s33d.fr/', rel: 'noopener' }, 's33d.fr'),
          self ? null : h('a', { href: SOURCE, rel: 'noopener' }, t('public.foot.source')),
          h('a', { href: 'https://incidents.s33d.fr/', rel: 'noopener' }, t('public.foot.status'))])),
      h('div', { class: 'acc-pied-bas' }, h('span', '© 2026 S33D · ', t('public.foot.product')), h('span', t('public.foot.license')))));
  }

  function draw() {
    const self = mode === 'selfhosted';
    mount(root, h('div', { class: 'acc' },
      h('a', { class: 'acc-saut', href: '#acc-contenu', onclick: jump('acc-contenu') }, t('public.skip')),
      self ? selfPage() : saasPage()));
    noel();
  }

  // Décor de Noël de la charte S33D (assets/noel, du 20/11 au 6/01) posé sur la coque de l'accueil.
  function noel() {
    const poser = () => window.S33DNoel && window.S33DNoel.poser({ barre: '.acc-barre', logo: '.acc-logo-mark', nuit: '.acc-heros' });
    if (window.S33DNoel) poser(); else window.addEventListener('load', poser, { once: true });
  }

  // Titre et description : les mêmes que dans l'en-tête de ui/<langue>/index.html (service hébergé).
  function entete() {
    if (mode === 'selfhosted') { document.title = 'HYPHA · ' + t('public.title_suffix'); return; }
    document.title = t('public.page_title');
    const d = document.querySelector('meta[name="description"]');
    if (d) d.setAttribute('content', t('public.desc'));
  }

  entete();
  draw();
  if (mode === null) {
    probeMode().then((m) => { mode = m; if (root.querySelector('.acc') && m === 'selfhosted') { entete(); draw(); } });
  }
}
