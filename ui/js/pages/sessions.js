// Sessions des utilisateurs (contrat § 54) : utilisateurs actifs à l'instant T par application, nœud et
// serveur ; liste des sessions ; chronologie d'une session (pages, clics, appels, erreurs, requêtes
// HTTP et leurs cibles, traces) ; recherche par la valeur d'un cookie de session (jamais gardée).
import { h, clear, icon } from '../dom.js';
import { t } from '../i18n.js';
import { get, post, asList, isAbort } from '../api.js';
import { fmtDuration, fmtCompact, fmtRel, fmtDateTime, fmtTime, toMs, isNum } from '../format.js';
import { section, empty, panel, modal, errorMessage, errorState, loading, tabs } from '../components/ui.js';
import { dataTable } from '../components/table.js';
import { timeChart } from '../components/chart.js';

export async function render(root, ctx) {
  if (ctx.route.view === 'detail') return renderDetail(root, ctx);
  return renderList(root, ctx);
}

function who(s) {
  if (s.user_id) return s.user_id;
  if (s.kind === 'visitor') return t('us.visitor') + ' ' + String(s.session_key).slice(2, 8);
  if (s.kind === 'cookie') return t('us.cookie_session') + ' ' + String(s.session_key).slice(2, 8);
  return t('us.session') + ' ' + String(s.session_key).slice(0, 8);
}

function kindBadge(kind) {
  return h('span', { class: 'badge', title: t('us.kind_hint.' + kind) }, t('us.kind.' + kind));
}

function errCount(s) { return (s.errors || 0) + (s.http_errors || 0); }

function client(s) {
  const parts = [s.platform === 'ios' ? 'iOS app' : s.platform === 'android' ? 'Android app' : null, s.browser, s.os,
    s.device ? t('us.device.' + s.device) : null].filter(Boolean);
  return parts.join(' · ') || '-';
}

function statusCell(st) {
  if (!isNum(st)) return h('span', { class: 'muted' }, '-');
  const cls = st === 0 || st >= 500 ? 'st-text-error' : st >= 400 ? 'st-text-warning' : null;
  return h('span', { class: ['mono', cls] }, st === 0 ? t('us.network_error') : String(st));
}

// ── utilisateurs actifs ───────────────────────────────────────────────────────

function activeTable(title, rows, cols, onPick) {
  return panel(title, dataTable({
    columns: cols.concat([
      { key: 'users', label: t('us.users'), align: 'r', value: (r) => r.users, render: (r) => h('b', { class: 'num' }, fmtCompact(r.users)) },
      { key: 'one_hit', label: t('us.one_hit'), align: 'r', value: (r) => r.one_hit || 0, render: (r) => h('span', { class: 'num muted' }, fmtCompact(r.one_hit || 0)) },
      { key: 'bots', label: t('us.bots'), align: 'r', value: (r) => r.bots, render: (r) => h('span', { class: 'num muted' }, fmtCompact(r.bots)) },
    ]),
    rows, sortKey: 'users', sortDir: 'desc', maxRows: 20, emptyText: t('us.none_active'), onRowClick: onPick,
  }), { flush: true });
}

function activeView(a, ctx) {
  const box = h('div', { class: 'col gap-3' });
  const tile = (label, value, sub) => h('div', { class: 'tile' }, h('div', { class: 't-label' }, label),
    h('div', { class: 't-value num', style: { fontSize: 'var(--fs-xl)' } }, value), sub ? h('div', { class: 't-sub' }, sub) : null);
  box.appendChild(h('div', { class: 'tiles' },
    tile(t('us.active_now'), fmtCompact(a.users), t('us.window', { n: Math.round((a.window_s || 300) / 60) })),
    tile(t('us.one_hit_now'), fmtCompact(a.one_hit || 0), t('us.one_hit_hint')),
    tile(t('us.bots_now'), fmtCompact(a.bots), t('us.bots_hint')),
    tile(t('us.apps_now'), fmtCompact((a.by_app || []).filter((r) => r.users).length + (a.by_rum_app || []).filter((r) => r.users).length)),
    tile(t('us.servers_now'), fmtCompact((a.by_server || []).filter((r) => r.users).length))));
  const apps = (a.by_app || []).map((r) => ({ ...r, label: r.app, filter: { app: r.app } }))
    .concat((a.by_rum_app || []).map((r) => ({ ...r, label: r.app + ' (RUM)', filter: { q: null } })));
  const pick = (f) => (r) => ctx.setParams(r.filter || f(r));
  box.appendChild(h('div', { class: 'grid c2' },
    activeTable(t('us.by_app'), apps, [{ key: 'label', label: t('us.app'), tdCls: 'trunc', render: (r) => h('span', { class: 'mono small', title: r.label }, r.label) }], pick(() => ({}))),
    activeTable(t('us.by_server'), a.by_server || [], [
      { key: 'server', label: t('us.server'), render: (r) => h('span', { class: 'mono small' }, r.server || '-') },
      { key: 'backend', label: t('us.backend'), render: (r) => {
        const all = (r.backend || '').split(', ').filter(Boolean);
        return h('span', { class: 'mono small muted', title: all.join('\n') },
          all.length ? all.slice(0, 2).join(', ') + (all.length > 2 ? ' +' + (all.length - 2) : '') : '-');
      } }],
    pick((r) => (r.server ? { server: r.server } : {}))),
    activeTable(t('us.by_proxy'), a.by_proxy || [], [{ key: 'proxy', label: t('us.proxy'), render: (r) => h('span', { class: 'mono small' }, r.proxy) }],
      pick((r) => ({ server: r.proxy }))),
    activeTable(t('us.by_platform'), a.by_platform || [], [{ key: 'platform', label: t('us.platform'), render: (r) => t('us.platform.' + (r.platform || 'web')) }],
      pick((r) => ({ platform: r.platform })))));
  return box;
}

function seriesChart(resp) {
  const pts = asList(resp && resp.points);
  return timeChart({
    xs: pts.map((p) => p.ts), height: 170, legend: true, emptyText: t('us.no_history'),
    lines: [{ label: t('us.users'), values: pts.map((p) => p.users), display: 'area' },
      { label: t('us.one_hit'), values: pts.map((p) => p.one_hit || 0) },
      { label: t('us.bots'), values: pts.map((p) => p.bots) }],
  });
}

// ── recherche par cookie ──────────────────────────────────────────────────────

function cookieDialog(ctx) {
  const area = h('textarea', { class: 'input mono small', rows: 3, placeholder: 'session=s%3A…', autocomplete: 'off', spellcheck: 'false' });
  const out = h('div');
  const btn = h('button', { class: 'btn primary', type: 'button' }, icon('search', 14), t('us.lookup.go'));
  const m = modal({
    title: t('us.lookup.title'), wide: true,
    body: h('div', { class: 'col gap-3' }, h('p', { class: 'small text-2' }, t('us.lookup.hint')), area, out),
    actions: [h('button', { class: 'btn', type: 'button', onclick: () => m.close() }, t('action.close')), btn],
  });
  btn.addEventListener('click', async () => {
    if (!area.value.trim()) return;
    btn.disabled = true;
    clear(out);
    try {
      const r = await post('/user-sessions/lookup', { cookie: area.value });
      area.value = '';                          // la valeur ne reste pas à l'écran
      const list = asList(r && r.sessions);
      out.appendChild(h('p', { class: 'small muted' }, t('us.lookup.fingerprint'), ' ', h('span', { class: 'mono' }, r.fingerprint)));
      if (!list.length) out.appendChild(empty(t('us.lookup.none'), t('us.lookup.none_text')));
      else out.appendChild(sessionsTable(list, ctx, (s) => { m.close(); ctx.navigate('/sessions/' + encodeURIComponent(s.session_key)); }));
    } catch (e) { out.appendChild(h('div', { class: 'small', style: { color: 'var(--crit)' } }, errorMessage(e))); }
    btn.disabled = false;
  });
}

// ── liste ─────────────────────────────────────────────────────────────────────

function sessionsTable(list, ctx, onClick) {
  return dataTable({
    columns: [
      { key: 'last_seen', label: t('us.last_seen'), value: (s) => toMs(s.last_seen), render: (s) => h('span', { title: fmtDateTime(s.last_seen) }, fmtRel(s.last_seen)) },
      { key: 'who', label: t('us.user'), tdCls: 'trunc', value: (s) => who(s), render: (s) => h('span', null, h('b', null, who(s)), ' ', kindBadge(s.kind)) },
      { key: 'app', label: t('us.app'), tdCls: 'trunc', value: (s) => s.rum_app || s.app, render: (s) => h('span', { class: 'mono small', title: s.app || '' }, s.rum_app || s.app || '-') },
      { key: 'client', label: t('us.client'), tdCls: 'trunc', value: (s) => client(s), render: (s) => h('span', { class: 'small' }, client(s)) },
      { key: 'ip', label: t('us.ip'), value: (s) => s.client_ip, render: (s) => h('span', { class: 'mono small' }, (s.client_ip || '-') + (s.country ? ' · ' + s.country : '')) },
      { key: 'views', label: t('us.pages'), align: 'r', value: (s) => s.views, render: (s) => fmtCompact(s.views) },
      { key: 'requests', label: t('us.requests'), align: 'r', value: (s) => s.requests, render: (s) => fmtCompact(s.requests) },
      { key: 'errors', label: t('us.errors'), align: 'r', value: (s) => errCount(s), render: (s) => h('span', { class: errCount(s) ? 'st-text-error num' : 'num muted' }, fmtCompact(errCount(s))) },
      { key: 'duration', label: t('us.duration'), align: 'r', value: (s) => s.duration_ms, render: (s) => fmtDuration(s.duration_ms) },
    ],
    rows: list, sortKey: 'last_seen', sortDir: 'desc', maxRows: 500, emptyText: t('us.none'),
    onRowClick: onClick || ((s) => ctx.navigate('/sessions/' + encodeURIComponent(s.session_key))),
  });
}

async function renderList(root, ctx) {
  const { signal, range, params } = ctx;
  ctx.setCrumbs([{ label: t('nav.sessions') }]);
  const q = h('input', { class: 'input', type: 'search', placeholder: t('us.search_ph'), value: params.get('q') || '' });
  q.addEventListener('keydown', (e) => { if (e.key === 'Enter') ctx.setParams({ q: q.value.trim() || null }); });
  const chk = (key, label) => {
    const c = h('input', { type: 'checkbox', checked: params.get(key) === '1' });
    c.addEventListener('change', () => ctx.setParams({ [key]: c.checked ? '1' : null }));
    return h('label', { class: 'row gap-1 small' }, c, label);
  };
  const active = ['app', 'server', 'platform', 'user'].filter((k) => params.get(k));
  root.appendChild(h('div', { class: 'querybar' }, h('span', { class: 'grow' }, q), chk('errors', t('us.only_errors')), chk('bots', t('us.with_bots')),
    h('button', { class: 'btn', type: 'button', onclick: () => cookieDialog(ctx) }, icon('key', 14), t('us.lookup.open'))));
  if (active.length) {
    root.appendChild(h('div', { class: 'row gap-2 mb-2 wrap' }, active.map((k) => h('span', { class: 'tag' }, t('us.filter.' + k) + ' : ' + params.get(k), ' ',
      h('a', { href: '#', onclick: (e) => { e.preventDefault(); ctx.setParams({ [k]: null }); } }, '×')))));
  }
  const now = h('div', { class: 'mb-3' });
  const chartBody = h('div');
  const chart = panel(t('us.history'), chartBody);
  const list = h('div');
  root.appendChild(now);
  root.appendChild(chart);
  root.appendChild(panel(t('us.sessions'), list, { flush: true }));
  root.appendChild(h('p', { class: 'small muted mt-2' }, t('us.privacy_note')));

  const drawNow = () => section(now, () => get('/user-sessions/active', null, { signal }), (a) => activeView(a, ctx));
  drawNow();
  const timer = setInterval(() => { if (!document.hidden && now.isConnected) drawNow(); else if (!now.isConnected) clearInterval(timer); }, 30000);
  section(chartBody, () => get('/user-sessions/active/series', { from: range.from, to: range.to, points: 90 }, { signal }), seriesChart);
  section(list, async () => asList(await get('/user-sessions', {
    from: range.from, to: range.to, q: params.get('q') || undefined, app: params.get('app') || undefined,
    server: params.get('server') || undefined, platform: params.get('platform') || undefined, user: params.get('user') || undefined,
    errors: params.get('errors') === '1' ? 'true' : undefined, bots: params.get('bots') === '1' ? 'true' : undefined, limit: 300,
  }, { signal })), (rows) => (rows.length ? sessionsTable(rows, ctx) : empty(t('us.none_title'), t('us.none_text'))));
}

// ── détail ────────────────────────────────────────────────────────────────────

function timelineTable(d, onlyErrors, href) {
  const start = toMs(d.session.first_seen);
  const rows = asList(d.timeline).filter((e) => !onlyErrors || e.type === 'error' || (isNum(e.status) && (e.status === 0 || e.status >= 400)));
  const typeLabel = (e) => (e.source === 'http' ? t('us.ev.request') : t('us.ev.' + e.type));
  return dataTable({
    columns: [
      { key: 'ts', label: t('us.when'), value: (e) => e.ts, render: (e) => h('span', { class: 'mono small', title: fmtDateTime(e.ts) }, '+' + fmtDuration(e.ts - start, true) + ' · ' + fmtTime(e.ts)) },
      { key: 'source', label: t('us.source'), value: (e) => e.source, render: (e) => h('span', { class: 'small', title: e.source === 'http' ? t('us.src.http_hint') : t('us.src.rum_hint') }, icon(e.source === 'http' ? 'server' : 'rum', 12), ' ', t('us.src.' + e.source)) },
      { key: 'type', label: t('us.type'), value: (e) => typeLabel(e), render: (e) => h('span', { class: e.type === 'error' ? 'st-text-error' : null }, typeLabel(e)) },
      { key: 'what', label: t('us.what'), tdCls: 'wrap', value: (e) => e.name || e.url, render: (e) => h('div', { class: 'small' },
        e.source === 'http' ? h('span', { class: 'mono' }, (e.name || '') + ' ' + (e.url || '')) : h('span', null, h('b', null, e.name || ''), e.type !== 'view' && e.url ? h('div', { class: 'mono xsmall muted' }, e.url) : (e.url ? h('div', { class: 'mono xsmall muted' }, e.url) : null))) },
      { key: 'status', label: t('us.status'), align: 'r', value: (e) => e.status, render: (e) => statusCell(e.status) },
      { key: 'duration_ms', label: t('us.duration'), align: 'r', value: (e) => e.duration_ms, render: (e) => (isNum(e.duration_ms) && e.type !== 'vital' ? fmtDuration(e.duration_ms) : (e.type === 'vital' && isNum(e.duration_ms) ? String(Math.round(e.duration_ms * 1000) / 1000) : '-')) },
      { key: 'target', label: t('us.target'), value: (e) => e.server, render: (e) => (e.server ? h('span', { class: 'mono small' }, (e.backend ? e.backend + '/' : '') + e.server) : h('span', { class: 'muted' }, '-')) },
      { key: 'trace', label: t('us.trace'), render: (e) => (e.trace_id ? h('a', { class: 'mono xsmall', href: href('/apm/trace/' + encodeURIComponent(e.trace_id)), onclick: (ev) => ev.stopPropagation() }, String(e.trace_id).slice(0, 12)) : null) },
    ],
    rows, sortKey: 'ts', sortDir: 'asc', maxRows: 2000, emptyText: t('us.no_events'),
  });
}

async function renderDetail(root, ctx) {
  const { args, signal, href } = ctx;
  const key = args.key;
  ctx.setCrumbs([{ label: t('nav.sessions'), href: href('/sessions') }, { label: String(key).slice(0, 18) }]);
  root.appendChild(loading());
  let d;
  try { d = await get('/user-sessions/' + encodeURIComponent(key), null, { signal }); } catch (e) {
    if (isAbort(e)) return;
    clear(root); root.appendChild(errorState(e, () => ctx.refresh())); return;
  }
  clear(root);
  const s = d.session;
  ctx.setCrumbs([{ label: t('nav.sessions'), href: href('/sessions') }, { label: who(s) }]);
  root.appendChild(h('div', { class: 'page-head' }, h('h1', who(s)), kindBadge(s.kind), h('span', { class: 'mono xsmall muted' }, s.session_key)));
  const tile = (label, value, cls) => h('div', { class: 'tile' }, h('div', { class: 't-label' }, label), h('div', { class: ['t-value num', cls], style: { fontSize: 'var(--fs-xl)' } }, value));
  root.appendChild(h('div', { class: 'tiles mb-3' },
    tile(t('us.started'), fmtRel(s.first_seen)), tile(t('us.duration'), fmtDuration(s.duration_ms)),
    tile(t('us.pages'), fmtCompact(s.views)), tile(t('us.actions'), fmtCompact(s.actions)),
    tile(t('us.requests'), fmtCompact(s.requests)), tile(t('us.errors'), fmtCompact(errCount(s)), errCount(s) ? 'st-text-error' : null)));
  const kv = (label, value) => h('tr', h('th', { class: 'small text-2', style: { fontWeight: 'normal', width: '40%' } }, label), h('td', { class: 'small wrap' }, value === null || value === undefined || value === '' ? '-' : value));
  root.appendChild(h('div', { class: 'grid c2 mb-3' },
    panel(t('us.about'), h('table', { class: 'tbl' }, h('tbody',
      kv(t('us.user'), s.user_id || t('us.user_unknown')),
      kv(t('us.app'), s.rum_app ? s.rum_app + (s.app ? ' · ' + s.app : '') : s.app),
      kv(t('us.client'), client(s)),
      kv(t('us.ip'), (s.client_ip || '-') + (s.country ? ' · ' + s.country : '')),
      kv(t('us.cookie'), s.has_cookie ? t('us.cookie_yes') : t('us.cookie_no')),
      kv(t('us.first_seen'), fmtDateTime(s.first_seen)), kv(t('us.last_seen'), fmtDateTime(s.last_seen)),
      kv(t('us.last_page'), h('span', { class: 'mono xsmall' }, s.last_url || '-')),
      kv(t('us.user_agent'), h('span', { class: 'xsmall muted' }, s.user_agent || '-'))))),
    panel(t('us.targets'), dataTable({
      columns: [
        { key: 'app', label: t('us.app'), tdCls: 'trunc', render: (r) => h('span', { class: 'mono small' }, r.app || '-') },
        { key: 'proxy', label: t('us.proxy'), render: (r) => h('span', { class: 'mono small' }, r.proxy || '-') },
        { key: 'server', label: t('us.server'), render: (r) => h('span', { class: 'mono small' }, (r.backend ? r.backend + '/' : '') + (r.server || '-')) },
        { key: 'requests', label: t('us.requests'), align: 'r', value: (r) => r.requests, render: (r) => fmtCompact(r.requests) },
        { key: 'errors', label: t('us.errors_5xx'), align: 'r', value: (r) => r.errors, render: (r) => h('span', { class: r.errors ? 'st-text-error' : 'muted' }, fmtCompact(r.errors)) },
      ],
      rows: asList(d.targets), sortKey: 'requests', sortDir: 'desc', emptyText: t('us.no_targets'),
    }), { flush: true })));
  let onlyErrors = false;
  const tlBody = h('div');
  const bar = h('div', { class: 'mb-2' });
  const draw = () => { clear(tlBody); tlBody.appendChild(timelineTable(d, onlyErrors, href)); };
  bar.appendChild(tabs([{ key: 'all', label: t('us.tl.all') }, { key: 'errors', label: t('us.tl.errors') }], 'all', (k) => { onlyErrors = k === 'errors'; draw(); }));
  draw();
  root.appendChild(panel(t('us.timeline') + (d.truncated ? ' · ' + t('us.truncated') : ''), h('div', null, bar, tlBody), { flush: true }));
  if (asList(d.traces).length) {
    root.appendChild(panel(t('us.traces'), h('div', { class: 'row gap-2 wrap' }, asList(d.traces).map((id) => h('a', { class: 'mono small tag', href: href('/apm/trace/' + encodeURIComponent(id)) }, id)))));
  }
  if (!asList(d.timeline).length) root.appendChild(h('p', { class: 'small muted' }, t('us.no_events_hint')));
  if (s.kind !== 'rum') root.appendChild(h('p', { class: 'small muted mt-2' }, t('us.add_rum_hint')));
}
