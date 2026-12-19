// Audience des sites (contrat § 56) : tous les sites côte à côte, puis un site (pages, sources, campagnes, appareils,
// langues). Deux comptes jamais additionnés : visites estimées (journaux d'accès) et visites mesurées (RUM, avec accord).
import { h, clear, icon } from '../dom.js';
import { t, locale } from '../i18n.js';
import { get, put, asList } from '../api.js';
import { fmtCompact, fmtInt, fmtDate, isNum } from '../format.js';
import { section, empty, panel, pills, errorMessage, kv, modal, field, toast } from '../components/ui.js';
import { dataTable } from '../components/table.js';
import { timeChart } from '../components/chart.js';
import { sparkbars } from '../components/spark.js';
import { isAdmin } from './ops-shared.js';

const PERIODS = [7, 30, 90, 365];
const BUCKETS = ['day', 'week', 'month'];
const AUTO = { 7: 'day', 30: 'day', 90: 'week', 365: 'month' };
const dateMs = (iso) => { const [y, m, d] = String(iso).split('-').map(Number); return new Date(y, m - 1, d).getTime(); };
const pct = (v) => new Intl.NumberFormat(locale(), { style: 'percent', maximumFractionDigits: 0 }).format(v);
const visits = (x) => (x ? x.visits : null);
const keyed = (site) => site.key.replace(/[^\w.:-]/g, '');

export async function render(root, ctx) {
  if (ctx.route.view === 'detail') return renderSite(root, ctx);
  return renderAll(root, ctx);
}

function choice(ctx) {
  const days = PERIODS.includes(Number(ctx.params.get('days'))) ? Number(ctx.params.get('days')) : 30;
  const asked = ctx.params.get('bucket');
  return { days, bucket: BUCKETS.includes(asked) ? asked : AUTO[days] };
}

function controls(ctx, sel, extra) {
  return h('div', { class: 'row gap-2 wrap mb-3' },
    pills(PERIODS.map((d) => ({ key: d, label: t('au.period.' + d) })), sel.days, (d) => ctx.setParams({ days: String(d), bucket: null })),
    pills(BUCKETS.map((b) => ({ key: b, label: t('au.bucket.' + b) })), sel.bucket, (b) => ctx.setParams({ bucket: b })),
    h('span', { class: 'grow' }), extra || null);
}

function tile(label, value, sub, title) {
  return h('div', { class: 'tile', title: title || null }, h('div', { class: 't-label' }, label),
    h('div', { class: 't-value num', style: { fontSize: 'var(--fs-xl)' } }, value === null || value === undefined ? '-' : fmtInt(value)), sub ? h('div', { class: 't-sub' }, sub) : null);
}

function change(v) {
  if (!isNum(v)) return null;
  const txt = (v > 0 ? '+' : '') + pct(v);
  return h('span', { class: 'xsmall', style: { color: v > 0 ? 'var(--ok)' : v < 0 ? 'var(--crit)' : 'var(--muted)' }, title: t('au.change_hint') }, txt);
}

function count(x, why) {
  if (!x) return h('span', { class: 'muted', title: why }, '-');
  return h('div', null, h('b', { class: 'num' }, fmtInt(x.visits)), ' ', change(x.change),
    h('div', { class: 'xsmall muted' }, t('au.n_pages', { n: fmtInt(x.pages) })));
}

// Ce que valent les nombres de la page, en trois lignes : toujours à l'écran, jamais dans une infobulle seule.
function note(o) {
  const since = [o.estimated_since ? t('au.since_estimated', { date: fmtDate(dateMs(o.estimated_since)) }) : null,
    o.measured_since ? t('au.since_measured', { date: fmtDate(dateMs(o.measured_since)) }) : null].filter(Boolean).join(' ');
  return h('div', { class: 'callout mb-3' }, icon('info', 16), h('div', { class: 'grow small' },
    h('div', null, h('b', t('au.estimated')), ' : ', t('au.estimated_note')),
    h('div', null, h('b', t('au.measured')), ' : ', t('au.measured_note')),
    since ? h('div', { class: 'muted' }, since) : null));
}

function chart(o, estimated, measured) {
  const lines = [];
  if (estimated) lines.push({ label: t('au.estimated'), values: estimated, display: 'bars' });
  if (measured) lines.push({ label: t('au.measured'), values: measured, display: 'line', width: 2 });
  // Avant le premier jour d'un compte, rien n'était compté : pas de point, plutôt qu'un zéro.
  const cut = (values, since) => values.map((v, i) => (since && (o.buckets[i + 1] || '9999') > since ? v : null));
  if (estimated) lines[0].values = cut(estimated, o.estimated_since);
  if (measured) lines[lines.length - 1].values = cut(measured, o.measured_since);
  const xs = o.buckets.map(dateMs);
  const half = (xs.length > 1 ? xs[1] - xs[0] : 86400000) / 2;        // la première et la dernière barre entières
  return timeChart({ xs, xRange: [xs[0] - half, xs[xs.length - 1] + half], lines, height: 220, legend: true, emptyText: t('au.none') });
}

// Un compte commencé après le début de la période ne se compare pas à l'autre : la page le dit sous le nombre.
function late(o, since) { return since && since > o.from ? h('div', { class: 'xsmall' }, t('au.only_since', { date: fmtDate(dateMs(since)) })) : null; }

const sum = (list, f) => list.reduce((a, x) => a + (f(x) || 0), 0);
const addSeries = (sites, k, n) => {
  const on = sites.filter((s) => s[k]);
  return on.length ? Array.from({ length: n }, (_, i) => sum(on, (s) => s[k].series[i])) : null;
};

function sitesTable(rows, o, ctx, sel) {
  return dataTable({
    columns: [
      { key: 'name', label: t('au.site'), tdCls: 'trunc', value: (s) => s.name, render: (s) => h('div', null, h('b', null, s.name),
        s.hosts.length && s.hosts[0] !== s.name ? h('div', { class: 'mono xsmall muted' }, s.hosts.slice(0, 2).join(', ') + (s.hosts.length > 2 ? ' +' + (s.hosts.length - 2) : '')) : null) },
      { key: 'spark', label: t('au.trend'), sort: false, render: (s) => sparkbars((s.estimated || s.measured || { series: [] }).series, { width: 110, height: 26 }) },
      { key: 'estimated', label: t('au.estimated'), align: 'r', value: (s) => visits(s.estimated), render: (s) => count(s.estimated, t('au.no_logs')) },
      { key: 'measured', label: t('au.measured'), align: 'r', value: (s) => visits(s.measured), render: (s) => count(s.measured, t('au.no_rum')) },
      { key: 'mobile', label: t('au.mobile'), align: 'r', value: (s) => mobile(s), render: (s) => (mobile(s) === null ? '-' : pct(mobile(s))) },
      { key: 'bots', label: t('au.bots'), align: 'r', title: t('au.bots_hint'), value: (s) => s.bots, render: (s) => h('span', { class: 'num muted' }, fmtCompact(s.bots)) },
    ],
    rows, sortKey: 'order', sortDir: 'asc', maxRows: 300, emptyText: t('au.none'),
    onRowClick: (s) => ctx.navigate('/audience/' + encodeURIComponent(s.key), { days: String(sel.days), bucket: sel.bucket }),
  });
}

function mobile(s) {
  const x = s.estimated && s.estimated.visits ? s.estimated : s.measured;
  return x && x.visits ? x.mobile / x.visits : null;
}

function settingsDialog(ctx, o) {
  const tz = h('input', { class: 'input', value: o.tz, list: 'au-tz', spellcheck: 'false' });
  const zones = typeof Intl.supportedValuesOf === 'function' ? Intl.supportedValuesOf('timeZone') : [];
  const ex = h('textarea', { class: 'input mono small', rows: 5, placeholder: '203.0.113.7\n192.0.2.0/24', spellcheck: 'false' });
  ex.value = asList(o.exclude).join('\n');
  const btn = h('button', { class: 'btn primary', type: 'button' }, t('action.save'));
  const m = modal({
    title: t('au.settings'),
    body: h('div', { class: 'col gap-3' }, field(t('au.exclude'), ex, t('au.exclude_hint')), field(t('au.tz'), tz, t('au.tz_hint')),
      h('datalist', { id: 'au-tz' }, zones.map((z) => h('option', { value: z })))),
    actions: [h('button', { class: 'btn', type: 'button', onclick: () => m.close() }, t('action.cancel')), btn],
  });
  btn.addEventListener('click', async () => {
    btn.disabled = true;
    try {
      await put('/audience/settings', { tz: tz.value.trim(), exclude: ex.value.split(/[\s,;]+/).filter(Boolean) });
      m.close(); toast(t('au.saved'), 'ok'); ctx.refresh();
    } catch (e) { btn.disabled = false; toast(errorMessage(e), 'error'); }
  });
}

async function renderAll(root, ctx) {
  const sel = choice(ctx);
  ctx.setCrumbs([{ label: t('nav.audience') }]);
  const box = h('div');
  let showAll = false;
  let data = null;
  const admin = isAdmin(ctx.me);
  root.appendChild(controls(ctx, sel, admin ? h('button', { class: 'btn', type: 'button', onclick: () => data && settingsDialog(ctx, data) }, icon('settings', 14), t('au.settings')) : null));
  root.appendChild(box);
  section(box, () => get('/audience', { days: sel.days, bucket: sel.bucket }, { signal: ctx.signal }), (o) => {
    data = o;
    const hidden = new Set(asList(o.hidden));
    const all = asList(o.sites).map((s, i) => ({ ...s, order: i }));
    const shown = all.filter((s) => !hidden.has(s.key));
    const seen = (s) => visits(s.estimated) > 0 || visits(s.measured) > 0;
    const active = shown.filter(seen);
    const quiet = all.length - active.length;
    if (!all.length) return empty(t('au.empty_title'), t('au.empty_text'));
    const blind = active.filter((s) => !s.estimated).length;
    const list = h('div');
    const more = h('div', { class: 'mt-2' });
    const draw = () => {
      clear(list); clear(more);
      list.appendChild(sitesTable(showAll ? all : active, o, ctx, sel));
      if (quiet) more.appendChild(h('button', { class: 'btn sm ghost', type: 'button', onclick: () => { showAll = !showAll; draw(); } }, showAll ? t('au.less') : t('au.more', { n: quiet })));
    };
    draw();
    const est = active.filter((s) => s.estimated);
    return h('div', null, note(o),
      h('div', { class: 'tiles mb-3' },
        tile(t('au.estimated'), est.length ? sum(est, (s) => s.estimated.visits) : null, h('div', null, est.length ? t('au.n_pages', { n: fmtInt(sum(est, (s) => s.estimated.pages)) }) : null, blind ? h('div', { class: 'xsmall' }, t('au.partial', { n: blind })) : null, late(o, o.estimated_since))),
        tile(t('au.measured'), sum(active, (s) => visits(s.measured)), h('div', null, t('au.n_pages', { n: fmtInt(sum(active, (s) => s.measured && s.measured.pages)) }), late(o, o.measured_since))),
        tile(t('au.sites'), active.length),
        tile(t('au.bots'), sum(shown, (s) => s.bots), t('au.n_pages', { n: fmtCompact(sum(shown, (s) => s.bot_pages)) }), t('au.bots_hint'))),
      panel(t('au.all_sites'), chart(o, addSeries(active, 'estimated', o.buckets.length), addSeries(active, 'measured', o.buckets.length))),
      h('div', { class: 'mt-3' }),
      panel(t('au.sites'), h('div', null, list, more), { flush: true }));
  });
}

// ── un site ───────────────────────────────────────────────────────────────────

function langName(code) {
  try { return new Intl.DisplayNames([locale()], { type: 'language' }).of(code) || code; } catch (e) { return code; }
}

function label(dim, v) {
  if (dim === 'source') return v === '(direct)' ? t('au.src.direct') : v === '(internal)' ? t('au.src.internal') : v;
  if (dim === 'device') return ['mobile', 'tablet', 'desktop'].includes(v) ? t('us.device.' + v) : v;
  if (dim === 'lang') return langName(v);
  return v;
}

function topPanel(dim, rows, total, pages) {
  const cols = [{ key: 'value', label: t('au.dim.' + dim), tdCls: 'wrap', value: (r) => label(dim, r.value), render: (r) => h('span', { class: dim === 'page' ? 'mono small' : 'small' }, label(dim, r.value)) },
    { key: 'visits', label: t('au.visits'), align: 'r', value: (r) => r.visits, render: (r) => h('b', { class: 'num' }, fmtInt(r.visits)) }];
  if (pages) cols.push({ key: 'pages', label: t('au.views'), align: 'r', value: (r) => r.pages, render: (r) => fmtInt(r.pages) });
  else cols.push({ key: 'share', label: t('au.share'), align: 'r', value: (r) => r.visits, render: (r) => (total ? pct(r.visits / total) : '-') });
  return panel(t('au.top.' + dim), dataTable({ columns: cols, rows, sortKey: 'visits', sortDir: 'desc', maxRows: 25, emptyText: t(dim === 'campaign' ? 'au.no_campaign' : 'au.none') }), { flush: true });
}

function tagPanel(o) {
  const cols = [{ key: 'value', label: t('au.dim.source'), tdCls: 'wrap', value: (r) => r.value, render: (r) => h('span', { class: 'small' }, r.value) },
    { key: 'visitors', label: t('au.visitors'), align: 'r', value: (r) => r.visitors, render: (r) => h('b', { class: 'num' }, fmtInt(r.visitors)) },
    { key: 'share', label: t('au.share'), align: 'r', value: (r) => r.visitors, render: (r) => (o.visitors ? pct(r.visitors / o.visitors) : '-') }];
  return panel(t('au.top.tag'), h('div', null, h('p', { class: 'small muted', style: { margin: '0', padding: '8px 12px' } }, t('au.tag_note')),
    dataTable({ columns: cols, rows: asList(o.tags), sortKey: 'visitors', sortDir: 'desc', maxRows: 25, emptyText: t('au.no_tag') })), { flush: true });
}

async function renderSite(root, ctx) {
  const sel = choice(ctx);
  const key = ctx.args.key;
  const back = ctx.href('/audience', { days: String(sel.days), bucket: sel.bucket });
  ctx.setCrumbs([{ label: t('nav.audience'), href: back }, { label: key }]);
  const box = h('div');
  root.appendChild(controls(ctx, sel));
  root.appendChild(box);
  section(box, () => get('/audience/site', { key, days: sel.days, bucket: sel.bucket }, { signal: ctx.signal }), (o) => {
    const s = o.site;
    ctx.setCrumbs([{ label: t('nav.audience'), href: back }, { label: s.name }]);
    const hidden = asList(o.hidden);
    const off = hidden.includes(s.key);
    const toggle = h('button', { class: 'btn sm', type: 'button', title: t('au.hide_hint') }, t(off ? 'au.unhide' : 'au.hide'));
    toggle.addEventListener('click', async () => {
      toggle.disabled = true;
      try { await put('/audience/settings', { hidden: off ? hidden.filter((k) => k !== s.key) : hidden.concat([keyed(s)]) }); ctx.refresh(); } catch (e) { toggle.disabled = false; toast(errorMessage(e), 'error'); }
    });
    const m = s.measured;
    const top = o.top || {};
    return h('div', null,
      h('div', { class: 'page-head' }, h('h1', s.name), s.hosts.map((x) => h('span', { class: 'tag mono' }, x)), h('span', { class: 'grow' }), isAdmin(ctx.me) ? toggle : null),
      note(o),
      h('div', { class: 'tiles mb-3' },
        tile(t('au.estimated'), visits(s.estimated), s.estimated ? h('span', null, t('au.n_pages', { n: fmtInt(s.estimated.pages) }), ' ', change(s.estimated.change), late(o, o.estimated_since)) : t('au.no_logs')),
        tile(t('au.measured'), visits(m), m ? h('span', null, t('au.n_pages', { n: fmtInt(m.pages) }), ' ', change(m.change), late(o, o.measured_since)) : t('au.no_rum')),
        tile(t('au.bots'), s.bots, t('au.n_pages', { n: fmtCompact(s.bot_pages) }), t('au.bots_hint'))),
      panel(t('au.history'), chart(o, s.estimated && s.estimated.series, m && m.series)),
      s.estimated ? h('div', { class: 'mt-3' }, tagPanel(o)) : null,
      s.rum ? h('div', null, h('p', { class: 'small muted mt-3' }, t('au.top_note')),
        h('div', { class: 'grid c2' }, topPanel('page', asList(top.page), m.visits, true), topPanel('source', asList(top.source), m.visits),
          asList(top.campaign).length ? topPanel('campaign', asList(top.campaign), m.visits) : null, topPanel('device', asList(top.device), m.visits), topPanel('lang', asList(top.lang), m.visits)))
        : h('div', { class: 'callout mt-3' }, icon('info', 16), h('div', { class: 'grow small' }, t('au.add_rum')), h('a', { class: 'btn sm', href: ctx.href('/rum') }, t('nav.rum'))));
  });
}
