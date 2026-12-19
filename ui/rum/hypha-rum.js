/*! HYPHA RUM (S33D) : sessions, vues, actions, appels réseau, signaux web (LCP, CLS, INP), erreurs JS, ressources lentes. Sans dépendance. */
(function () {
  'use strict';
  if (window.__hyphaRum) return;
  var script = document.currentScript || document.querySelector('script[data-token][src*="hypha-rum"]');
  if (!script) return;
  var token = script.getAttribute('data-token');
  if (!token) return;
  window.__hyphaRum = true;

  var attr = function (n, d) { var v = script.getAttribute(n); return v === null || v === '' ? d : v; };
  var origin;
  try { origin = new URL(script.src, location.href).origin; } catch (e) { origin = location.origin; }
  var endpoint = attr('data-endpoint', origin + '/api/v1/intake/rum');
  var endpointBase = endpoint.split('?')[0];
  endpoint += (endpoint.indexOf('?') >= 0 ? '&' : '?') + 'token=' + encodeURIComponent(token);
  var fullUrl = attr('data-full-url', 'false') === 'true';
  var base = { service: attr('data-service', null), env: attr('data-env', null), version: attr('data-version', null) };
  var sample = parseFloat(attr('data-sample', '1'));
  if (!(sample >= 0 && sample <= 1)) sample = 1;
  // Cookie de session (contrat § 54) : il porte l'identifiant de la session vers le serveur, qui le
  // retrouve dans ses journaux d'accès (même session côté navigateur et côté serveur). data-cookie="false" :
  // pas de cookie, la session reste dans l'onglet (sessionStorage) et le serveur ne la voit pas.
  var cookieName = attr('data-session-cookie', 'hypha_sid').replace(/[^A-Za-z0-9_-]/g, '');
  var useCookie = attr('data-cookie', 'true') !== 'false';
  var cookieDomain = attr('data-cookie-domain', null);
  var traceOn = attr('data-trace', 'true') !== 'false';
  var traceOrigins = (attr('data-trace-origins', '') || '').split(/[\s,]+/).filter(Boolean);
  var userId = attr('data-user', null);

  var SID = 'hypha_rum_sid';
  var IDLE = 30 * 60 * 1000;
  var now = function () { return Date.now(); };
  function hex(n) {
    var a = new Uint8Array(n);
    (window.crypto || window.msCrypto).getRandomValues(a);
    var s = '';
    for (var i = 0; i < a.length; i++) s += (a[i] < 16 ? '0' : '') + a[i].toString(16);
    return s;
  }
  function readCookie() {
    var m = document.cookie.match(new RegExp('(?:^|;\\s*)' + cookieName + '=([0-9a-f]{32})-([01])'));
    return m ? { id: m[1], keep: m[2] === '1' } : null;
  }
  function writeCookie(s) {
    if (!useCookie) return;
    var c = cookieName + '=' + s.id + '-' + (s.keep ? '1' : '0') + '; Path=/; Max-Age=' + (IDLE / 1000) + '; SameSite=Lax';
    if (location.protocol === 'https:') c += '; Secure';
    if (cookieDomain) c += '; Domain=' + cookieDomain;
    try { document.cookie = c; } catch (e) { /* cookies refusés */ }
  }
  // Session : 30 min d'inactivité. Avec le cookie, tous les onglets du site partagent la session.
  function session() {
    var raw = null;
    try { raw = JSON.parse(sessionStorage.getItem(SID) || 'null'); } catch (e) { raw = null; }
    var c = useCookie ? readCookie() : null;
    if (c && (!raw || raw.id !== c.id)) raw = { id: c.id, last: now(), keep: c.keep };
    if (!raw || now() - raw.last > IDLE) raw = { id: hex(16), last: now(), keep: Math.random() < sample };
    raw.last = now();
    try { sessionStorage.setItem(SID, JSON.stringify(raw)); } catch (e) { /* stockage indisponible */ }
    writeCookie(raw);
    return raw;
  }
  var sess = session();
  if (!sess.keep) return;

  // Une route en fragment (#/logs) fait partie de la page ; ses paramètres (#/logs?q=…) non, ils
  // peuvent porter des recherches de l'utilisateur.
  function pageUrl() {
    if (fullUrl) return location.href;
    var frag = location.hash ? location.hash.split('?')[0] : '';
    return location.origin + location.pathname + (frag.length > 1 ? frag : '');
  }
  function clip(s, n) { s = s === null || s === undefined ? '' : String(s); return s.length > n ? s.slice(0, n) : s; }
  // Campagne (contrat § 56), seulement avec data-campaign="true" : les trois étiquettes utm_ d'un lien de publicité
  // ou de publication, rien d'autre des paramètres de l'adresse (recherches, identifiants). À annoncer aux visiteurs.
  function campaign(extra) {
    if (attr('data-campaign', 'false') !== 'true') return extra;
    try {
      var q = new URLSearchParams(location.search);
      ['utm_source', 'utm_medium', 'utm_campaign'].forEach(function (k) { var v = q.get(k); if (v) extra[k] = clip(v, 100); });
    } catch (e) { /* navigateur sans URLSearchParams */ }
    return extra;
  }
  function attrs(extra) {
    var o = {};
    for (var k in base) if (base[k] !== null) o[k] = base[k];
    if (extra) for (var j in extra) if (extra[j] !== undefined) o[j] = extra[j];
    return o;
  }

  var queue = [];
  var errorsSent = 0;
  function push(type, name, duration, extra, url) {
    queue.push({ ts: now(), type: type, url: url || pageUrl(), name: clip(name, 500), duration_ms: typeof duration === 'number' && isFinite(duration) ? Math.round(duration * 1000) / 1000 : null, attributes: attrs(extra) });
    if (queue.length >= 30) flush(false);
  }

  var origFetch = window.fetch;
  function send(body, unloading) {
    // fetch keepalive (JSON, CORS) d'abord ; sendBeacon en text/plain quand fetch n'est pas utilisable.
    var sent = false;
    if (origFetch && body.length < 60000) {
      try {
        origFetch.call(window, endpoint, { method: 'POST', body: body, keepalive: true, credentials: 'omit', mode: 'cors', headers: { 'Content-Type': 'application/json' } })['catch'](function () {});
        sent = true;
      } catch (e) { sent = false; }
    }
    if (!sent && navigator.sendBeacon) {
      try { sent = navigator.sendBeacon(endpoint, new Blob([body], { type: 'text/plain;charset=UTF-8' })); } catch (e) { sent = false; }
    }
    if (!sent && !unloading && origXhrOpen) {
      try { var x = new XMLHttpRequest(); x.__hyphaSkip = true; origXhrOpen.call(x, 'POST', endpoint, true); x.setRequestHeader('Content-Type', 'application/json'); x.send(body); } catch (e) { /* abandon */ }
    }
  }
  function envelope(events, ping) {
    var o = { session_id: sess.id, platform: 'web', events: events };
    if (userId) o.user = { id: clip(userId, 200) };
    if (ping) o.ping = true;
    return JSON.stringify(o);
  }
  var lastSent = now();
  function flush(unloading) {
    if (!queue.length) return;
    sess = session();
    lastSent = now();
    send(envelope(queue.splice(0, queue.length), false), unloading);
  }
  // Présence : une page visible sans événement depuis une minute le signale (« ping »), pour que
  // les utilisateurs actifs à l'instant T comptent ceux qui lisent sans cliquer. Rien quand l'onglet
  // est caché, ni après 30 min sans geste de l'utilisateur.
  var lastGesture = now();
  function ping() {
    if (document.visibilityState !== 'visible' || now() - lastGesture > IDLE || now() - lastSent < 55000) return;
    sess = session();
    lastSent = now();
    send(envelope([], true), false);
  }

  // Vue initiale : navigation timing.
  function initialView() {
    var nav = performance.getEntriesByType && performance.getEntriesByType('navigation')[0];
    var extra = { referrer: document.referrer ? clip(document.referrer.split('?')[0], 300) : undefined, viewport: window.innerWidth + 'x' + window.innerHeight, lang: navigator.language };
    campaign(extra);
    var dur = null;
    if (nav) {
      dur = nav.loadEventEnd > 0 ? nav.loadEventEnd : nav.domContentLoadedEventEnd;
      extra.ttfb_ms = Math.round(nav.responseStart);
      extra.dom_interactive_ms = Math.round(nav.domInteractive);
      extra.dcl_ms = Math.round(nav.domContentLoadedEventEnd);
      extra.load_ms = Math.round(nav.loadEventEnd);
      extra.transfer_size = nav.transferSize;
      extra.nav_type = nav.type;
      if (nav.responseStatus) extra.status = nav.responseStatus;
    }
    push('view', document.title, dur, extra);
  }
  if (document.readyState === 'complete') setTimeout(initialView, 0);
  else window.addEventListener('load', function () { setTimeout(initialView, 0); });

  // Navigations d'application à page unique.
  var lastUrl = pageUrl();
  function spaView() {
    var u = pageUrl();
    if (u === lastUrl) return;
    lastUrl = u;
    setTimeout(function () { push('view', document.title, null, { spa: true }); }, 0);
  }
  ['pushState', 'replaceState'].forEach(function (m) {
    var orig = history[m];
    if (typeof orig !== 'function') return;
    history[m] = function () { var r = orig.apply(this, arguments); spaView(); return r; };
  });
  window.addEventListener('popstate', spaView);
  window.addEventListener('hashchange', spaView);

  // Actions de l'utilisateur (clics) : nom lisible de l'élément, jamais une valeur saisie. Un élément
  // marqué data-hypha-private (ou dans un bloc marqué) ne donne que sa balise.
  var actionsSent = 0;
  function label(el) {
    if (el.closest && el.closest('[data-hypha-private]')) return el.tagName.toLowerCase();
    var n = el.getAttribute('data-hypha-action') || el.getAttribute('aria-label') || el.getAttribute('title');
    if (!n && el.tagName !== 'INPUT' && el.tagName !== 'TEXTAREA' && el.tagName !== 'SELECT') n = (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim();
    if (!n && el.tagName === 'INPUT' && /^(submit|button|reset)$/i.test(el.type)) n = el.value;
    if (!n) n = el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.name ? '[' + el.name + ']' : '');
    return clip(n, 80);
  }
  document.addEventListener('click', function (ev) {
    lastGesture = now();
    var el = ev.target && ev.target.closest ? ev.target.closest('a,button,[role=button],[role=link],[role=menuitem],[role=tab],input[type=submit],input[type=button],input[type=checkbox],input[type=radio],select,summary,label,[data-hypha-action]') : null;
    if (!el || actionsSent >= 200) return;
    actionsSent++;
    var extra = { target: el.tagName.toLowerCase() };
    if (el.tagName === 'A' && el.href) extra.href = clip(el.href.split('?')[0].split('#')[0], 300);
    push('action', label(el), null, extra);
  }, true);
  ['keydown', 'scroll', 'touchstart'].forEach(function (t) { window.addEventListener(t, function () { lastGesture = now(); }, { passive: true, capture: true }); });

  // Appels réseau (fetch, XMLHttpRequest) : méthode, adresse sans paramètres, statut, durée. Les
  // échecs et les appels lents (> 1 s) partent toujours ; les autres, 100 par vue au plus. Un en-tête
  // traceparent (W3C) part avec les appels du même site (et de data-trace-origins) : le serveur instrumenté
  // rattache sa trace à la session.
  var callsSent = 0;
  function sameSite(u) {
    try {
      var o = new URL(u, location.href).origin;
      return o === location.origin || traceOrigins.indexOf(o) >= 0;
    } catch (e) { return false; }
  }
  function traceparent() {
    var tid = hex(16);
    return { header: '00-' + tid + '-' + hex(8) + '-01', id: tid };
  }
  function cleanUrl(u) {
    try { var x = new URL(u, location.href); return x.origin + x.pathname; } catch (e) { return clip(String(u).split('?')[0], 500); }
  }
  function record(kind, method, url, status, started, tid) {
    var dur = now() - started;
    var failed = status === 0 || status >= 400;
    if (!failed && dur <= 1000 && callsSent >= 100) return;
    callsSent++;
    push('resource', cleanUrl(url), dur, { kind: kind, method: method, status: status, trace_id: tid || undefined });
  }
  if (origFetch) {
    window.fetch = function (input, init) {
      var url = typeof input === 'string' ? input : (input && input.url) || String(input);
      if (url.indexOf(endpointBase) === 0) return origFetch.apply(this, arguments);
      var method = ((init && init.method) || (input && input.method) || 'GET').toUpperCase();
      var started = now();
      var tp = null;
      if (traceOn && sameSite(url)) {
        try {
          tp = traceparent();
          init = Object.assign({}, init || {});
          var hdrs = new Headers(init.headers || (typeof input !== 'string' && input && input.headers) || {});
          if (!hdrs.has('traceparent')) hdrs.set('traceparent', tp.header); else tp = null;
          init.headers = hdrs;
        } catch (e) { tp = null; }
      }
      var p = origFetch.call(this, input, init);
      p.then(function (r) { record('fetch', method, url, r.status, started, tp && tp.id); },
        function () { record('fetch', method, url, 0, started, tp && tp.id); });
      return p;
    };
  }
  var origXhrOpen = window.XMLHttpRequest && XMLHttpRequest.prototype.open;
  if (origXhrOpen) {
    var origSend = XMLHttpRequest.prototype.send;
    XMLHttpRequest.prototype.open = function (method, url) {
      this.__hypha = { method: String(method || 'GET').toUpperCase(), url: String(url) };
      return origXhrOpen.apply(this, arguments);
    };
    XMLHttpRequest.prototype.send = function () {
      var x = this, m = x.__hypha;
      if (m && !x.__hyphaSkip && m.url.indexOf(endpointBase) !== 0) {
        m.started = now();
        if (traceOn && sameSite(m.url)) {
          try { var tp = traceparent(); x.setRequestHeader('traceparent', tp.header); m.tid = tp.id; } catch (e) { /* en-têtes déjà partis */ }
        }
        x.addEventListener('loadend', function () { record('xhr', m.method, m.url, x.status || 0, m.started, m.tid); });
      }
      return origSend.apply(this, arguments);
    };
  }

  // Signaux web.
  var lcp = null; var cls = 0; var clsWin = 0; var clsFirst = 0; var clsLast = 0; var inp = null;
  var observe = function (type, cb, opts) {
    try {
      var po = new PerformanceObserver(function (list) { list.getEntries().forEach(cb); });
      po.observe(Object.assign({ type: type, buffered: true }, opts || {}));
    } catch (e) { /* type non pris en charge */ }
  };
  observe('largest-contentful-paint', function (e) { lcp = e.renderTime || e.startTime; });
  observe('layout-shift', function (e) {
    if (e.hadRecentInput) return;
    if (clsWin && e.startTime - clsLast < 1000 && e.startTime - clsFirst < 5000) { clsWin += e.value; clsLast = e.startTime; }
    else { clsWin = e.value; clsFirst = clsLast = e.startTime; }
    if (clsWin > cls) cls = clsWin;
  });
  observe('event', function (e) { if (e.interactionId && (inp === null || e.duration > inp)) inp = e.duration; }, { durationThreshold: 40 });
  observe('resource', function (e) {
    // fetch et XHR sont déjà suivis par leurs propres événements (avec le statut).
    if (e.initiatorType === 'fetch' || e.initiatorType === 'xmlhttprequest') return;
    if (e.duration > 1000 && e.name.indexOf(endpointBase) !== 0) {
      push('resource', clip(e.name.split('?')[0], 500), e.duration, { initiator: e.initiatorType, transfer_size: e.transferSize });
    }
  });

  var vitalsSent = false;
  function sendVitals() {
    if (vitalsSent) return;
    vitalsSent = true;
    if (lcp !== null) push('vital', 'LCP', lcp, { value: Math.round(lcp) });
    push('vital', 'CLS', cls, { value: Math.round(cls * 10000) / 10000 });
    if (inp !== null) push('vital', 'INP', inp, { value: Math.round(inp) });
  }

  // Erreurs JS (50 par page au plus).
  // Avertissements du navigateur sans conséquence pour l'utilisateur : jamais comptés comme erreurs.
  var BENIGN = /^(ResizeObserver loop (completed with undelivered notifications|limit exceeded)|Script error\.?)$/;
  window.addEventListener('error', function (ev) {
    if (BENIGN.test(ev.message || '')) return;
    if (errorsSent++ >= 50) return;
    var err = ev.error;
    push('error', ev.message || (err && err.message) || 'error', null, { source: clip(ev.filename, 300), line: ev.lineno, col: ev.colno, stack: err && err.stack ? clip(err.stack, 4000) : undefined, kind: 'error' });
  });
  window.addEventListener('unhandledrejection', function (ev) {
    if (errorsSent++ >= 50) return;
    var r = ev.reason;
    push('error', (r && r.message) || clip(r, 300) || 'unhandledrejection', null, { stack: r && r.stack ? clip(r.stack, 4000) : undefined, kind: 'unhandledrejection' });
  });

  // API de la page : identifiant de l'utilisateur (un identifiant interne plutôt qu'une adresse
  // e-mail) et actions nommées.
  window.hyphaRum = {
    setUser: function (id) { userId = id === null || id === undefined ? null : String(id); },
    addAction: function (name, extra) { lastGesture = now(); push('action', clip(name, 200), null, extra && typeof extra === 'object' ? extra : undefined); },
    sessionId: function () { return sess.id; }
  };

  // Envoi : toutes les 10 s, présence toutes les 60 s, et à la sortie de la page.
  setInterval(function () { flush(false); }, 10000);
  setInterval(ping, 60000);
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'hidden') { sendVitals(); flush(true); } else { lastGesture = now(); ping(); }
  });
  window.addEventListener('pagehide', function () { sendVitals(); flush(true); });
})();
