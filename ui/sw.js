// Service worker de HYPHA : application installable, page hors ligne, notifications push.
//
// Cache : SEULEMENT les fichiers statiques de l'interface (/js/, /assets/, /vendor/, le manifeste et la
// page hors ligne), jamais une réponse de l'API ni une page publique (documentation, pages de statut,
// tableaux partagés : le réseau seul, comme sans service worker). Réseau d'abord : en ligne, l'interface
// servie est toujours celle du serveur ; le cache ne sert que hors ligne. VERSION est posée à chaque
// déploiement (empreinte de ui/, deploy/estampiller-sw.sh) : le navigateur installe alors ce fichier
// neuf, qui efface les caches des versions précédentes.
'use strict';

const VERSION = '__HYPHA_UI_VERSION__';
const CACHE = 'hypha-ui-' + VERSION;
const PRECACHE = ['/offline.html', '/assets/img/icon-192.png', '/assets/img/badge-96.png'];
const STATIC = /^\/(js|assets|vendor)\//;
const SHELL = ['/', '/index.html'];
const OWN = ['/manifest.webmanifest', '/offline.html'];

// Textes des notifications dans les 22 langues de l'interface : `ack` est le mot du bouton « Acquitter » des
// Problèmes (ack.do de ops.<xx>.js), `acked` celui de ack.acked ; `sep` sépare le message d'erreur du serveur.
const TEXT = {
  fr: { ack: 'Acquitter', open: 'Ouvrir', acked: 'Acquitté', ack_failed: 'Acquittement impossible',
        login: 'Connexion requise : ouvrez HYPHA, reconnectez-vous, puis acquittez.', ok_now: 'Déjà rétabli : rien à acquitter.',
        offline: 'Hors ligne : acquittement non envoyé.', sep: ' : ', renewed: 'Appareil renouvelé' },
  en: { ack: 'Acknowledge', open: 'Open', acked: 'Acknowledged', ack_failed: 'Could not acknowledge',
        login: 'Sign-in required: open HYPHA, sign in again, then acknowledge.', ok_now: 'Already recovered: nothing to acknowledge.',
        offline: 'Offline: acknowledgement not sent.', sep: ': ', renewed: 'Renewed device' },
  es: { ack: 'Reconocer', open: 'Abrir', acked: 'Reconocido', ack_failed: 'No se pudo reconocer',
        login: 'Sesión necesaria: abre HYPHA, vuelve a iniciar sesión y reconoce el problema.', ok_now: 'Ya restablecido: nada que reconocer.',
        offline: 'Sin conexión: reconocimiento no enviado.', sep: ': ', renewed: 'Dispositivo renovado' },
  de: { ack: 'Bestätigen', open: 'Öffnen', acked: 'Bestätigt', ack_failed: 'Bestätigung fehlgeschlagen',
        login: 'Anmeldung erforderlich: Öffnen Sie HYPHA, melden Sie sich erneut an und bestätigen Sie dann.', ok_now: 'Bereits behoben: nichts zu bestätigen.',
        offline: 'Offline: Bestätigung nicht gesendet.', sep: ': ', renewed: 'Erneuertes Gerät' },
  it: { ack: 'Prendi in carico', open: 'Apri', acked: 'Preso in carico', ack_failed: 'Presa in carico non riuscita',
        login: 'Accesso richiesto: apri HYPHA, accedi di nuovo, poi prendi in carico.', ok_now: 'Già ripristinato: niente da prendere in carico.',
        offline: 'Offline: presa in carico non inviata.', sep: ': ', renewed: 'Dispositivo rinnovato' },
  pt: { ack: 'Reconhecer', open: 'Abrir', acked: 'Reconhecido', ack_failed: 'Não foi possível reconhecer',
        login: 'Sessão necessária: abra o HYPHA, inicie sessão de novo e depois reconheça.', ok_now: 'Já restabelecido: nada a reconhecer.',
        offline: 'Sem ligação: reconhecimento não enviado.', sep: ': ', renewed: 'Dispositivo renovado' },
  pl: { ack: 'Potwierdź', open: 'Otwórz', acked: 'Potwierdzony', ack_failed: 'Nie udało się potwierdzić',
        login: 'Wymagane logowanie: otwórz HYPHA, zaloguj się ponownie, a następnie potwierdź.', ok_now: 'Już przywrócono: nie ma czego potwierdzać.',
        offline: 'Brak połączenia: potwierdzenie nie zostało wysłane.', sep: ': ', renewed: 'Odnowione urządzenie' },
  el: { ack: 'Επιβεβαίωση', open: 'Άνοιγμα', acked: 'Επιβεβαιώθηκε', ack_failed: 'Η επιβεβαίωση απέτυχε',
        login: 'Απαιτείται σύνδεση: ανοίξτε το HYPHA, συνδεθείτε ξανά και μετά επιβεβαιώστε.', ok_now: 'Έχει ήδη αποκατασταθεί: τίποτα προς επιβεβαίωση.',
        offline: 'Εκτός σύνδεσης: η επιβεβαίωση δεν στάλθηκε.', sep: ': ', renewed: 'Ανανεωμένη συσκευή' },
  ar: { ack: 'إقرار', open: 'فتح', acked: 'مقرّ بها', ack_failed: 'تعذّر الإقرار',
        login: 'يلزم تسجيل الدخول: افتح HYPHA، وسجّل الدخول مجددًا، ثم أقرّ بالمشكلة.', ok_now: 'تمت الاستعادة بالفعل: لا شيء للإقرار به.',
        offline: 'غير متصل: لم يُرسَل الإقرار.', sep: ': ', renewed: 'جهاز مُجدَّد' },
  zh: { ack: '确认', open: '打开', acked: '已确认', ack_failed: '确认失败',
        login: '需要登录：请打开 HYPHA，重新登录后再确认。', ok_now: '已恢复：无需确认。',
        offline: '离线：确认未发送。', sep: '：', renewed: '已更新的设备' },
  nl: { ack: 'Bevestigen', open: 'Openen', acked: 'Bevestigd', ack_failed: 'Bevestigen mislukt',
        login: 'Aanmelden vereist: open HYPHA, meld je opnieuw aan en bevestig daarna.', ok_now: 'Al hersteld: niets te bevestigen.',
        offline: 'Offline: bevestiging niet verzonden.', sep: ': ', renewed: 'Vernieuwd apparaat' },
  sv: { ack: 'Kvittera', open: 'Öppna', acked: 'Kvitterad', ack_failed: 'Kunde inte kvittera',
        login: 'Inloggning krävs: öppna HYPHA, logga in igen och kvittera sedan.', ok_now: 'Redan återställd: inget att kvittera.',
        offline: 'Offline: kvitteringen skickades inte.', sep: ': ', renewed: 'Förnyad enhet' },
  nb: { ack: 'Kvittere', open: 'Åpne', acked: 'Kvittert', ack_failed: 'Kunne ikke kvittere',
        login: 'Pålogging kreves: åpne HYPHA, logg på igjen og kvitter deretter.', ok_now: 'Allerede gjenopprettet: ingenting å kvittere.',
        offline: 'Frakoblet: kvitteringen ble ikke sendt.', sep: ': ', renewed: 'Fornyet enhet' },
  cs: { ack: 'Potvrdit', open: 'Otevřít', acked: 'Potvrzeno', ack_failed: 'Potvrzení se nezdařilo',
        login: 'Vyžaduje se přihlášení: otevřete HYPHA, přihlaste se znovu a pak potvrďte.', ok_now: 'Už obnoveno: není co potvrdit.',
        offline: 'Offline: potvrzení nebylo odesláno.', sep: ': ', renewed: 'Obnovené zařízení' },
  hu: { ack: 'Nyugtázás', open: 'Megnyitás', acked: 'Nyugtázva', ack_failed: 'A nyugtázás nem sikerült',
        login: 'Bejelentkezés szükséges: nyisd meg a HYPHA-t, jelentkezz be újra, majd nyugtázz.', ok_now: 'Már helyreállt: nincs mit nyugtázni.',
        offline: 'Nincs kapcsolat: a nyugtázás nem ment el.', sep: ': ', renewed: 'Megújított eszköz' },
  ro: { ack: 'Confirmă', open: 'Deschide', acked: 'Confirmată', ack_failed: 'Confirmarea a eșuat',
        login: 'Autentificare necesară: deschide HYPHA, conectează-te din nou, apoi confirmă.', ok_now: 'Deja restabilit: nimic de confirmat.',
        offline: 'Offline: confirmarea nu a fost trimisă.', sep: ': ', renewed: 'Dispozitiv reînnoit' },
  sk: { ack: 'Potvrdiť', open: 'Otvoriť', acked: 'Potvrdené', ack_failed: 'Potvrdenie zlyhalo',
        login: 'Vyžaduje sa prihlásenie: otvorte HYPHA, prihláste sa znova a potom potvrďte.', ok_now: 'Už obnovené: nie je čo potvrdiť.',
        offline: 'Offline: potvrdenie nebolo odoslané.', sep: ': ', renewed: 'Obnovené zariadenie' },
  hr: { ack: 'Potvrdi', open: 'Otvori', acked: 'Potvrđeno', ack_failed: 'Potvrda nije uspjela',
        login: 'Potrebna je prijava: otvorite HYPHA, ponovno se prijavite, a zatim potvrdite.', ok_now: 'Već ponovno uspostavljeno: nema se što potvrditi.',
        offline: 'Izvan mreže: potvrda nije poslana.', sep: ': ', renewed: 'Obnovljeni uređaj' },
  sl: { ack: 'Potrdi', open: 'Odpri', acked: 'Potrjeno', ack_failed: 'Potrditev ni uspela',
        login: 'Potrebna je prijava: odprite HYPHA, znova se prijavite in nato potrdite.', ok_now: 'Že ponovno vzpostavljeno: ni česa potrditi.',
        offline: 'Brez povezave: potrditev ni bila poslana.', sep: ': ', renewed: 'Obnovljena naprava' },
  tr: { ack: 'Üstlen', open: 'Aç', acked: 'Üstlenildi', ack_failed: 'Üstlenilemedi',
        login: 'Giriş gerekli: HYPHA’yı açın, yeniden giriş yapın, ardından üstlenin.', ok_now: 'Zaten düzeldi: üstlenilecek bir şey yok.',
        offline: 'Çevrimdışı: üstlenme gönderilmedi.', sep: ': ', renewed: 'Yenilenen cihaz' },
  ja: { ack: '確認済みにする', open: '開く', acked: '確認済み', ack_failed: '確認済みにできませんでした',
        login: 'ログインが必要です：HYPHA を開いてもう一度ログインし、それから確認済みにしてください。', ok_now: 'すでに復旧しています：確認済みにするものはありません。',
        offline: 'オフラインです：確認済みにする操作は送信されませんでした。', sep: '：', renewed: '更新されたデバイス' },
  ko: { ack: '확인 처리', open: '열기', acked: '확인됨', ack_failed: '확인 처리하지 못했어요',
        login: '로그인이 필요해요: HYPHA를 열고 다시 로그인한 다음 확인 처리하세요.', ok_now: '이미 복구됐어요: 확인 처리할 것이 없어요.',
        offline: '오프라인이에요: 확인 처리를 보내지 못했어요.', sep: ': ', renewed: '갱신된 기기' },
};

// Langue inconnue : l'anglais (le français pour une notification sans langue).
function tr(lang) { return TEXT[lang] || (lang && lang !== 'fr' ? TEXT.en : TEXT.fr); }

// Langue du navigateur ramenée à une langue de l'interface (« no » et « nn » mènent au bokmål), sinon le français.
function browserLang() {
  const l = String(self.navigator.language || '').toLowerCase().split('-')[0];
  const code = l === 'no' || l === 'nn' ? 'nb' : l;
  return TEXT[code] ? code : 'fr';
}

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE)
    .then((c) => c.addAll(PRECACHE.map((u) => new Request(u, { cache: 'reload' }))))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', (event) => {
  event.waitUntil(caches.keys()
    .then((keys) => Promise.all(keys.filter((k) => k.startsWith('hypha-ui-') && k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

async function networkFirst(request) {
  const cache = await caches.open(CACHE);
  try {
    const res = await fetch(request);
    if (res.ok && res.type === 'basic') cache.put(request, res.clone()).catch(() => {});
    return res;
  } catch (err) {
    const hit = await cache.match(request);
    if (hit) return hit;
    throw err;
  }
}

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  const path = url.pathname;
  if (path.startsWith('/api/') || path.startsWith('/v1/')) return;          // jamais l'API
  if (req.mode === 'navigate') {
    if (!SHELL.includes(path)) return;                                       // pages publiques : réseau seul
    event.respondWith(fetch(req).catch(() => caches.match('/offline.html')));
    return;
  }
  if (url.search) return;                                                    // rien de paramétré
  if (STATIC.test(path) || OWN.includes(path)) event.respondWith(networkFirst(req));
});

// ── Notifications push ─────────────────────────────────────────────────────────
self.addEventListener('push', (event) => {
  let d = {};
  try { d = event.data ? event.data.json() : {}; } catch (e) { d = { body: event.data ? event.data.text() : '' }; }
  const T = tr(d.lang);
  const options = {
    body: d.body || '',
    icon: '/assets/img/icon-192.png',
    badge: '/assets/img/badge-96.png',
    timestamp: d.ts || Date.now(),
    data: { url: d.url || '/#/problems', org_id: d.org_id, monitor_id: d.monitor_id, group: d.group, lang: d.lang,
            title: d.title || 'HYPHA', tag: d.tag || '' },
  };
  if (d.tag) {
    options.tag = d.tag;
    options.renotify = d.state !== 'OK';                 // une relance refait sonner, un retour à OK non
  }
  if (d.state === 'ALERT' && d.priority && d.priority <= 2) options.requireInteraction = true;
  if (d.can_ack && d.monitor_id) options.actions = [{ action: 'ack', title: T.ack }, { action: 'open', title: T.open }];
  event.waitUntil(self.registration.showNotification(d.title || 'HYPHA', options));
});

function sameOrigin(raw) {
  try {
    const u = new URL(raw || '/#/problems', self.location.origin);
    if (u.origin === self.location.origin) return u.href;
  } catch (e) { /* lien illisible */ }
  return self.location.origin + '/#/problems';
}

async function openApp(raw) {
  const url = sameOrigin(raw);
  const wins = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
  for (const c of wins) {
    const p = new URL(c.url);
    // Une fenêtre de l'application (pas un onglet de la documentation) : on y suit le lien.
    if (p.origin === self.location.origin && SHELL.includes(p.pathname) && 'focus' in c) {
      c.postMessage({ type: 'hypha:open', url });
      return c.focus();
    }
  }
  return self.clients.openWindow(url);
}

async function note(d, body) {
  return self.registration.showNotification(d.title || 'HYPHA', {
    body, icon: '/assets/img/icon-192.png', badge: '/assets/img/badge-96.png', silent: true,
    tag: d.tag || undefined, data: { url: d.url, lang: d.lang, title: d.title, tag: d.tag },
  });
}

// « Acquitter » : l'API avec le cookie de session du navigateur ; aucun jeton dans la notification.
async function ack(d) {
  const T = tr(d.lang);
  let res;
  try {
    res = await fetch('/api/v1/push/ack', {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ org_id: d.org_id, monitor_id: d.monitor_id, group: d.group }),
    });
  } catch (e) {
    return note(d, T.offline);
  }
  if (res.ok) return note(d, T.acked);
  if (res.status === 401) return note(d, T.login);
  if (res.status === 409) return note(d, T.ok_now);
  let detail = '';
  try { detail = (await res.json()).detail || ''; } catch (e) { /* corps illisible */ }
  return note(d, T.ack_failed + (detail ? T.sep + detail : ''));
}

// Abonnement renouvelé par le navigateur (rare) : le nouveau est déclaré avec la session en cours ;
// l'ancien sera retiré par le serveur à son premier envoi refusé (410).
self.addEventListener('pushsubscriptionchange', (event) => {
  event.waitUntil((async () => {
    const old = event.oldSubscription;
    const key = old && old.options && old.options.applicationServerKey;
    const sub = event.newSubscription || (key ? await self.registration.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: key }) : null);
    if (!sub) return;
    const j = sub.toJSON();
    const lang = browserLang();
    await fetch('/api/v1/push/subscriptions', {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ endpoint: j.endpoint, keys: j.keys, label: TEXT[lang].renewed, lang }),
    }).catch(() => {});
  })());
});

self.addEventListener('notificationclick', (event) => {
  const d = event.notification.data || {};
  event.notification.close();
  if (event.action === 'ack') event.waitUntil(ack(d));
  else event.waitUntil(openApp(d.url));
});
