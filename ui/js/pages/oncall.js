// Astreinte (contrat § 55) : ce que l'agent a lu et conclu sur chaque alerte, relecture juste ou fausse,
// réglage du mode et accords permanents (Réglages › Astreinte). Le verdict de l'agent ne change jamais l'état d'une alerte.
import { h, clear, icon } from '../dom.js';
import { t, languages } from '../i18n.js';
import { get, post, put, del, asList, isAbort } from '../api.js';
import { fmtCompact, fmtDateTime, fmtDuration, fmtRel, fmtTime, toMs } from '../format.js';
import { section, empty, panel, pills, badgeState, errorMessage, errorState, loading, kv, toast, field, select, confirmDialog } from '../components/ui.js';
import { dataTable } from '../components/table.js';
import { actionLabel, actionStatusBadge } from '../components/remote-action.js';
import { canWrite, isAdmin } from './ops-shared.js';

const GESTURES = ['aucun', 'relancer_service', 'effacer_etat_echec', 'liberer_disque', 'corriger_reglage', 'redemarrer_machine', 'demarrer_machine', 'basculer', 'transmettre'];
const READS = ['journaux', 'unite', 'controles', 'mesures', 'processus', 'evenements', 'alertes', 'taches', 'parc'];
const CONFIDENCE = ['faible', 'moyenne', 'forte'];
const HELD = ['mode', 'several', 'target', 'mismatch', 'closed', 'breaker', 'agent', 'no_grant', 'hours', 'quota', 'repeat', 'unsigned', 'error'];
const OUTCOMES = { cleared: 'ok', solved: 'ok', unsolved: 'alert', refused: 'warn', failed: 'alert', back: 'alert' };
const PERIODS = [7, 30, 90];
const POLL_MS = 15000;

export async function render(root, ctx) {
  if (ctx.route.view === 'detail') return renderDetail(root, ctx);
  return renderList(root, ctx);
}

// Valeur connue : libellé traduit ; valeur d'un serveur plus récent que la page : telle quelle.
function label(prefix, known, v) { return known.includes(v) ? t(prefix + v) : String(v || '-'); }

function gestureBadge(r) {
  if (!r.gesture) return h('span', { class: 'muted' }, '-');
  const cls = r.gesture === 'aucun' ? 'muted' : r.gesture === 'transmettre' ? 'warn' : 'info';
  return h('span', { class: ['badge', cls] }, label('oc.gesture.', GESTURES, r.gesture));
}

// Geste parti : son résultat, sinon l'état de l'action. Rien n'est parti : null.
function outcomeBadge(r) {
  if (!r.action_id) return null;
  if (!r.outcome) return r.action_status ? actionStatusBadge(r.action_status) : null;
  return h('span', { class: ['badge', OUTCOMES[r.outcome] || 'muted'] }, label('oc.outcome.', Object.keys(OUTCOMES), r.outcome));
}

function runStatus(r) {
  if (r.status === 'done') return null;
  return h('span', { class: ['badge', r.status === 'failed' ? 'alert' : 'info'], title: r.error || null }, t('oc.status.' + r.status));
}

function reviewBadge(r) {
  if (!r.review) return h('span', { class: 'muted' }, '-');
  return h('span', { class: ['badge', r.review === 'right' ? 'ok' : 'alert'], title: r.review_note || null }, t('oc.review.' + r.review));
}

function took(r) {
  const a = toMs(r.started_at);
  const b = toMs(r.finished_at);
  return a && b ? fmtDuration(b - a) : '-';
}

function modeNote(o, ctx) {
  const key = !o.available ? 'oc.note.unavailable' : 'oc.note.' + o.mode;
  if (o.available && o.mode === 'act' && o.breaker_at) return breakerNote(ctx);
  return h('div', { class: ['callout', 'mb-3', o.available && o.mode !== 'off' ? null : 'warn'] }, icon('siren', 16),
    h('div', { class: 'grow small' }, h('b', t('oc.mode.' + (o.available ? o.mode : 'off'))), ' · ', t(key)),
    isAdmin(ctx.me) ? h('a', { class: 'btn sm', href: ctx.href('/settings/oncall') }, icon('settings', 13), t('oc.configure')) : null);
}

function breakerNote(ctx) {
  const rearm = async (e) => {
    const btn = e.currentTarget;
    btn.disabled = true;
    try { await post('/oncall/rearm', {}); ctx.refresh(); } catch (err) { btn.disabled = false; toast(errorMessage(err), 'error'); }
  };
  return h('div', { class: 'callout crit mb-3' }, icon('warn', 16), h('div', { class: 'grow small' }, t('oc.breaker')),
    isAdmin(ctx.me) ? h('button', { class: 'btn sm', type: 'button', onclick: rearm }, icon('refresh', 13), t('oc.rearm')) : null);
}

function tiles(o) {
  const c = o.counts || {};
  const tile = (key, value, cls) => h('div', { class: 'tile' }, h('div', { class: 't-label' }, t('oc.tile.' + key)),
    h('div', { class: ['t-value num', value ? cls : null], style: { fontSize: 'var(--fs-xl)' } }, fmtCompact(value || 0)));
  return h('div', { class: 'tiles mb-3' }, tile('runs', c.runs), tile('open', c.open), tile('gestures', c.gestures), tile('acted', c.acted), tile('bad', c.bad, 'st-text-error'),
    tile('handed', c.handed), tile('nothing', c.nothing), tile('failed', c.failed, 'st-text-error'),
    tile('right', c.right), tile('wrong', c.wrong, 'st-text-error'));
}

function runsTable(rows, ctx) {
  return dataTable({
    columns: [
      { key: 'alert_ts', label: t('oc.alert_at'), value: (r) => toMs(r.alert_ts), render: (r) => h('span', { title: fmtDateTime(r.alert_ts) }, fmtRel(r.alert_ts)) },
      { key: 'monitor', label: t('oc.alert'), tdCls: 'trunc', value: (r) => r.monitor, render: (r) => h('span', { title: r.group_key }, h('b', { class: 'small' }, r.monitor), r.groups && r.groups.length > 1 ? h('span', { class: 'muted small' }, ' +' + (r.groups.length - 1)) : null) },
      { key: 'hostname', label: t('col.host'), value: (r) => r.hostname || '', render: (r) => h('span', { class: 'mono small' }, r.hostname || '-') },
      { key: 'cause', label: t('oc.cause'), sort: false, tdCls: 'trunc', render: (r) => runStatus(r) || h('span', { class: 'small', title: r.cause || '' }, r.cause || '-') },
      { key: 'gesture', label: t('oc.gesture'), value: (r) => GESTURES.indexOf(r.gesture), render: (r) => h('div', { class: 'col', style: { gap: '4px', alignItems: 'flex-start' } }, gestureBadge(r), outcomeBadge(r)) },
      { key: 'state', label: t('oc.state_now'), value: (r) => r.state || '', render: (r) => (r.state ? badgeState(r.state) : h('span', { class: 'muted' }, '-')) },
      { key: 'review', label: t('oc.review'), value: (r) => r.review || '', render: reviewBadge },
    ],
    rows, sortKey: 'alert_ts', sortDir: 'desc', maxRows: 500, emptyText: t('oc.none_title'),
    onRowClick: (r) => ctx.navigate('/oncall/' + encodeURIComponent(r.id)),
  });
}

async function renderList(root, ctx) {
  const { signal, params } = ctx;
  ctx.setCrumbs([{ label: t('nav.oncall') }]);
  const days = PERIODS.includes(Number(params.get('days'))) ? Number(params.get('days')) : 7;
  const head = h('div');
  const list = h('div');
  root.appendChild(h('div', { class: 'querybar' }, pills(PERIODS.map((n) => ({ key: n, label: t('oc.days', { n }) })), days, (n) => ctx.setParams({ days: n === 7 ? null : n }))));
  root.appendChild(head);
  root.appendChild(panel(t('oc.tile.runs'), list, { flush: true }));
  root.appendChild(h('p', { class: 'small muted mt-2' }, t('oc.footnote')));

  const load = () => Promise.all([get('/oncall', { days }, { signal }), get('/oncall/runs', { days, limit: 300 }, { signal })]);
  function draw([o, runs]) {
    const rows = asList(runs);
    clear(head);
    head.appendChild(modeNote(o, ctx));
    head.appendChild(tiles(o));
    return rows.length ? runsTable(rows, ctx) : empty(t('oc.none_title'), t('oc.none_text'));
  }
  let last = '';
  await section(list, load, (d) => { last = JSON.stringify(d); return draw(d); });
  const timer = setInterval(async () => {
    if (document.hidden) return;
    try {
      const d = await load();
      const now = JSON.stringify(d);
      if (now === last) return;
      last = now;
      const node = draw(d);
      clear(list);
      list.appendChild(node);
    } catch (e) { /* le prochain passage relira */ }
  }, POLL_MS);
  ctx.onCleanup(() => clearInterval(timer));
}

// ── Détail d'une enquête ──────────────────────────────────────────────────

function argsText(a) {
  const o = a && typeof a === 'object' ? a : {};
  return [o.hote, o.texte, o.minutes ? o.minutes + ' min' : null].filter(Boolean).join(' · ');
}

function stepNode(s) {
  return h('details', { class: 'mb-2' },
    h('summary', { class: 'small' }, h('b', s.n + '. ' + label('oc.read.', READS, s.tool)), ' ',
      h('span', { class: 'mono xsmall muted' }, argsText(s.args)), ' ', h('span', { class: 'xsmall muted' }, fmtTime(s.ts))),
    s.note ? h('p', { class: 'small text-2' }, s.note) : null,
    h('pre', { class: 'act-out' }, s.result || ''));
}

function reviewPanel(run, ctx) {
  if (run.status !== 'done') return null;
  const note = h('textarea', { class: 'input', rows: 2, maxlength: 2000, placeholder: t('oc.review_ph') });
  note.value = run.review_note || '';
  const send = async (verdict, btn) => {
    btn.disabled = true;
    try {
      await post('/oncall/runs/' + encodeURIComponent(run.id) + '/review', { review: verdict, note: note.value.trim() });
      toast(t('oc.review_saved'), 'ok');
      ctx.refresh();
    } catch (e) { btn.disabled = false; toast(errorMessage(e), 'error'); }
  };
  const button = (verdict, cls, ic) => {
    const b = h('button', { class: ['btn', cls], type: 'button' }, icon(ic, 14), t('oc.mark.' + verdict));
    b.addEventListener('click', () => send(verdict, b));
    return b;
  };
  const seen = run.review ? h('p', { class: 'small' }, reviewBadge(run), ' ', h('span', { class: 'muted' }, [run.reviewed_by_email, fmtDateTime(run.reviewed_at)].filter(Boolean).join(' · '))) : null;
  return panel(t('oc.review'), h('div', { class: 'col gap-3' }, h('p', { class: 'small text-2' }, t('oc.review_hint')), seen,
    canWrite(ctx.me) ? note : run.review_note ? h('p', { class: 'small' }, run.review_note) : null,
    canWrite(ctx.me) ? h('div', { class: 'row gap-2' }, button('right', null, 'check'), button('wrong', 'danger', 'x')) : null));
}

async function renderDetail(root, ctx) {
  const { args, signal, href } = ctx;
  const crumbs = (last) => ctx.setCrumbs([{ label: t('nav.oncall'), href: href('/oncall') }, { label: last }]);
  crumbs('#' + args.id);
  root.appendChild(loading());
  let r;
  try { r = await get('/oncall/runs/' + encodeURIComponent(args.id), null, { signal }); } catch (e) {
    if (isAbort(e)) return;
    clear(root); root.appendChild(errorState(e, () => ctx.refresh())); return;
  }
  clear(root);
  crumbs(r.monitor);
  root.appendChild(h('div', { class: 'page-head' }, h('h1', r.monitor), r.state ? badgeState(r.state) : null, runStatus(r)));
  const proofs = Array.isArray(r.evidence) ? r.evidence : [];
  root.appendChild(h('div', { class: 'grid c2 mb-3' },
    panel(t('oc.conclusion'), kv([
      [t('oc.cause'), r.cause || r.error],
      [t('oc.gesture'), gestureBadge(r)],
      [t('oc.target'), r.target ? h('span', { class: 'mono small' }, r.target) : null],
      [t('oc.detail'), r.detail],
      [t('oc.confidence'), r.confidence ? label('oc.confidence.', CONFIDENCE, r.confidence) : null],
      [t('oc.missing'), r.missing],
      [t('oc.executed'), r.action ? h('div', { class: 'col' }, h('b', { class: 'small' }, actionLabel(r.action, r.hostname)), h('div', outcomeBadge(r)), h('span', { class: 'xsmall muted' }, [t('oc.grant.by', { who: r.action.granted_by_email || '-' }), fmtDateTime(r.action.finished_at || r.action.sent_at)].join(' · '))) : t(r.held && HELD.includes(r.held) ? 'oc.held.' + r.held : 'oc.executed_none')],
    ])),
    panel(t('oc.alert'), kv([
      [t('oc.alert'), h('a', { href: href('/monitors/' + r.monitor_id) }, r.monitor)],
      [t('oc.groups'), h('div', { class: 'col' }, (r.groups || []).map((g) => h('span', { class: 'mono xsmall' }, g)))],
      [t('col.host'), r.host_id ? h('a', { href: href('/infrastructure/host/' + r.host_id) }, r.hostname) : r.hostname],
      [t('oc.alert_at'), fmtDateTime(r.alert_ts)],
      [t('oc.took'), took(r)],
      [t('oc.model'), r.model ? h('span', { class: 'mono small' }, r.model) : null],
    ]))));
  if (r.action && r.action.output) root.appendChild(h('div', { class: 'mb-3' }, panel(t('act.output'), h('pre', { class: 'act-out' }, r.action.output))));
  if (proofs.length) root.appendChild(h('div', { class: 'mb-3' }, panel(t('oc.evidence'), h('pre', { class: 'act-out' }, proofs.join('\n')))));
  const steps = asList(r.steps);
  root.appendChild(h('div', { class: 'mb-3' }, panel(t('oc.steps', { n: steps.length }), steps.length ? h('div', steps.map(stepNode)) : h('p', { class: 'small muted' }, t('oc.no_steps')))));
  const rev = reviewPanel(r, ctx);
  if (rev) root.appendChild(rev);
  if (r.status === 'queued' || r.status === 'running') {
    const timer = setTimeout(() => ctx.refresh(), POLL_MS);
    ctx.onCleanup(() => clearTimeout(timer));
  }
}

// ── Accords permanents : le geste part sans clic, dans ces limites ───────────

const KINDS = ['reset_failed', 'restart_service'];
const DAYS = [7, 30, 90, 365];
const WAITS = [0, 10, 20, 30, 45, 60];
const names = (v) => v.split(/[,;\s]+/).map((x) => x.trim()).filter(Boolean);
const hour = (n) => String(n).padStart(2, '0') + ':00';

function grantCard(g, admin, redraw) {
  const why = g.revoked_at ? 'revoked' : g.active ? null : toMs(g.expires_at) <= Date.now() ? 'expired' : 'author_gone';
  const limits = [
    g.hosts.length ? g.hosts.join(', ') : t('oc.grant.all'),
    g.excluded_hosts.length ? t('oc.f.excluded') + ' ' + g.excluded_hosts.join(', ') : null,
    g.units.length ? g.units.join(', ') : t('oc.grant.units_all'),
    g.from_hour === null || g.from_hour === g.to_hour ? t('oc.f.always') : hour(g.from_hour) + ' - ' + hour(g.to_hour) + ' (' + g.tz + ')',
    t('oc.f.max') + ' : ' + g.max_per_day,
  ].filter(Boolean).join(' · ');
  const meta = [t('oc.grant.by', { who: g.created_by_email || '-' }), t('oc.grant.until', { d: fmtDateTime(g.expires_at) }),
    t('oc.grant.used', { n: g.used, d: g.used_today }), g.active ? t('oc.grant.covered', { n: g.covered }) : null].filter(Boolean).join(' · ');
  const revoke = async (e) => {
    const btn = e.currentTarget;
    if (!await confirmDialog({ title: t('oc.grant.revoke'), text: t('oc.grant.revoke_text'), confirmLabel: t('oc.grant.revoke'), danger: true })) return;
    btn.disabled = true;
    try { redraw(await del('/oncall/grants/' + encodeURIComponent(g.id))); } catch (err) { btn.disabled = false; toast(errorMessage(err), 'error'); }
  };
  return h('div', { class: 'row', style: { gap: '12px', alignItems: 'flex-start', opacity: g.active ? null : '.6' } },
    h('div', { class: 'grow' },
      h('div', { class: 'small' }, h('b', t('oc.g.' + g.gesture)), ' ', why ? h('span', { class: 'badge muted' }, t('oc.grant.' + why)) : null),
      h('div', { class: 'small text-2' }, limits), h('div', { class: 'xsmall muted' }, meta)),
    admin && !g.revoked_at && why !== 'expired' ? h('button', { class: 'btn sm danger', type: 'button', onclick: revoke }, icon('x', 13), t('oc.grant.revoke')) : null);
}

function grantForm(data, redraw) {
  let kind = KINDS[0];
  const hint = h('p', { class: 'xsmall muted' });
  const hosts = h('input', { class: 'input mono', list: 'oc-ready', autocomplete: 'off' });
  const list = h('datalist', { id: 'oc-ready' });
  const hostsHint = h('span', { class: 'hint' });
  const excluded = h('input', { class: 'input mono', autocomplete: 'off' });
  const units = h('input', { class: 'input mono', autocomplete: 'off', placeholder: 'nginx.service, php*' });
  const hours = [{ value: '', label: t('oc.f.always') }, ...Array.from({ length: 24 }, (_, n) => ({ value: n, label: hour(n) }))];
  const from = select(hours, '', () => { to.disabled = from.value === ''; }, { style: { width: 'auto' } });
  const to = select(hours.slice(1), 7, null, { style: { width: 'auto' }, disabled: true });
  const max = h('input', { class: 'input', type: 'number', min: 1, max: 50, value: 5, style: { width: '90px' } });
  const days = select(DAYS.map((n) => ({ value: n, label: t('oc.days', { n }) })), 90, null, { style: { width: 'auto' } });
  const draw = () => {
    const able = data.ready[kind] || [];
    hint.textContent = t('oc.g.' + kind + '_hint');
    hostsHint.textContent = able.length ? t('oc.f.hosts_hint', { n: able.length }) : t('oc.not_ready');
    clear(list);
    for (const n of able) list.appendChild(h('option', { value: n }));
  };
  const send = async (e) => {
    const btn = e.currentTarget;
    btn.disabled = true;
    const body = { gesture: kind, hosts: names(hosts.value), excluded_hosts: names(excluded.value), units: names(units.value), max_per_day: Number(max.value), days: Number(days.value), tz: Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC' };
    if (from.value !== '') { body.from_hour = Number(from.value); body.to_hour = Number(to.value); }
    try { const d = await post('/oncall/grants', body); toast(t('oc.grant.given'), 'ok'); redraw(d); } catch (err) { btn.disabled = false; toast(errorMessage(err), 'error'); }
  };
  draw();
  return h('div', { class: 'col gap-3' }, h('b', { class: 'small' }, t('oc.grant.new')),
    select(KINDS.map((k) => ({ value: k, label: t('oc.g.' + k) })), kind, (v) => { kind = v; draw(); }, { 'aria-label': t('oc.gesture') }), hint,
    h('label', { class: 'field' }, h('span', { class: 'lbl' }, t('oc.f.hosts')), hosts, list, hostsHint),
    field(t('oc.f.excluded'), excluded), field(t('oc.f.units'), units, t('oc.f.units_hint')),
    h('div', { class: 'row wrap', style: { gap: '12px', alignItems: 'flex-end' } }, field(t('oc.f.from'), from), field(t('oc.f.to'), to), field(t('oc.f.max'), max), field(t('oc.f.days'), days)),
    h('div', h('button', { class: 'btn primary', type: 'button', onclick: send }, icon('check', 14), t('oc.grant.give'))));
}

function grantsPanel(data, admin) {
  const box = h('div', { class: 'col gap-3' });
  const draw = (d) => {
    clear(box);
    box.appendChild(h('p', { class: 'small text-2' }, t('oc.grants_hint')));
    const list = asList(d.grants);
    if (list.length) for (const g of list) box.appendChild(grantCard(g, admin, draw));
    else box.appendChild(h('p', { class: 'small muted' }, t('oc.grant.none')));
    if (admin) { box.appendChild(h('div', { style: { borderTop: '1px solid var(--border)' } })); box.appendChild(grantForm(d, draw)); }
  };
  draw(data);
  return panel(t('oc.grants'), box);
}

// ── Réglages › Astreinte ──────────────────────────────────────────────────

export async function renderSettings(root, ctx) {
  const admin = isAdmin(ctx.me);
  const slot = h('div');
  root.appendChild(slot);
  await section(slot, () => Promise.all([get('/oncall', null, { signal: ctx.signal }), get('/oncall/grants', null, { signal: ctx.signal })]), ([o, grants]) => {
    const lang = select(languages().map((l) => ({ value: l.code, label: l.label })), o.lang, null, { style: { width: 'auto' }, disabled: !admin });
    const waits = WAITS.includes(o.hold_minutes) ? WAITS : [...WAITS, o.hold_minutes].sort((a, b) => a - b);
    const hold = select(waits.map((n) => ({ value: n, label: n ? n + ' min' : t('oc.hold.none') })), o.hold_minutes, null, { style: { width: 'auto' }, disabled: !admin });
    const save = async (mode, node) => {
      node.disabled = true;
      try {
        await put('/oncall', { mode, lang: lang.value, hold_minutes: Number(hold.value) });
        toast(t('oc.saved'), 'ok');
      } catch (e) { toast(errorMessage(e), 'error'); }
      ctx.refresh();
    };
    lang.addEventListener('change', () => save(o.mode, lang));
    hold.addEventListener('change', () => save(o.mode, hold));
    const choice = (mode) => {
      const input = h('input', { type: 'radio', name: 'oncall-mode', checked: o.mode === mode, disabled: !admin || (mode !== 'off' && !o.available) });
      input.addEventListener('change', () => save(mode, input));
      return h('label', { class: 'row', style: { gap: '8px', alignItems: 'flex-start' } }, input,
        h('div', h('div', { class: 'small' }, h('b', t('oc.mode.' + mode))), h('div', { class: 'xsmall muted' }, t('oc.note.' + mode))));
    };
    return h('div', { class: 'col gap-3' }, o.available && o.mode === 'act' && o.breaker_at ? breakerNote(ctx) : null, panel(t('nav.settings.oncall'), h('div', { class: 'col gap-3' },
      h('p', { class: 'small text-2' }, t('oc.intro')),
      o.available ? null : h('div', { class: 'callout warn' }, icon('warn', 16), h('span', { class: 'small' }, t('oc.note.unavailable'))),
      choice('off'), choice('observe'), choice('act'),
      field(t('oc.hold.label'), hold, t('oc.hold.hint')),
      field(t('oc.lang'), lang, t('oc.lang_hint')),
      admin ? null : h('p', { class: 'small muted' }, t('oc.admin_only'))),
    { actions: h('a', { class: 'btn sm', href: ctx.href('/oncall') }, icon('siren', 13), t('nav.oncall')) }),
    grantsPanel(grants, admin));
  });
}
