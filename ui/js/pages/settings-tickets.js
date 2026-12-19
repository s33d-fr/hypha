// Réglages › Gestion des tickets (§§ 57, 58) : outils branchés (GLPI, ServiceNow, Jira, iTop, Znuny, Redmine) et tickets ouverts
// par HYPHA pour les problèmes, les incidents déclarés et les maintenances.
import { h, clear, icon } from '../dom.js';
import { t } from '../i18n.js';
import { get, post, put, del, asList } from '../api.js';
import { fmtRel, toMs } from '../format.js';
import { section, empty, panel, select, toast, confirmDialog, errorMessage } from '../components/ui.js';
import { dataTable } from '../components/table.js';
import { isAdmin } from './ops-shared.js';
import { channelDialog, channelTarget, TICKET_KINDS } from './settings-channels.js';
import { ticketBadge, STATE_BADGE } from './tickets-shared.js';

const LABELS = { new: 'tickets.dialog.new', edit: 'tickets.dialog.edit', create: 'tickets.dialog.create' };

// Objet suivi par le ticket : problème d'un moniteur, incident déclaré ou maintenance.
function objectLabel(r) {
  if (r.object_type === 'incident' || r.object_type === 'downtime') return r.object_name || ('#' + r.object_id);
  return r.monitor_name || ('#' + r.monitor_id);
}

function objectCell(r, ctx) {
  const kind = h('span', { class: 'badge muted xsmall' }, t('tickets.object.' + (r.object_type || 'alert')));
  if (r.object_type === 'incident' || r.object_type === 'downtime') {
    const base = r.object_type === 'incident' ? '/incidents/' + r.object_id : '/downtimes/' + r.object_id + '/edit';
    return h('span', kind, ' ', r.object_name ? h('a', { href: ctx.href(base) }, r.object_name) : h('span', { class: 'muted' }, t('tickets.object_gone')));
  }
  return h('span', kind, ' ', r.monitor_id ? h('a', { href: ctx.href('/monitors/' + r.monitor_id) }, r.monitor_name || ('#' + r.monitor_id)) : h('span', { class: 'muted' }, t('tickets.monitor_gone')),
    r.group_key && r.group_key !== '*' ? h('span', { class: 'mono xsmall muted' }, ' ' + r.group_key) : null);
}

async function sendTest(id) {
  const r = await post('/channels/' + encodeURIComponent(id) + '/test', {});
  return { ok: !!(r && r.ok), detail: (r && r.detail) || '' };
}

export async function renderTickets(root, ctx) {
  const admin = isAdmin(ctx.me);
  const add = () => channelDialog(ctx, null, TICKET_KINDS, LABELS);
  root.appendChild(h('div', { class: 'querybar' }, h('span', { class: 'muted small grow' }, t('tickets.intro')),
    admin ? h('button', { class: 'btn primary', type: 'button', onclick: add }, icon('plus', 14), t('tickets.add')) : null));
  root.appendChild(h('div', { class: 'callout mb-3' }, icon('info', 16), h('div', { class: 'small' },
    h('div', t('tickets.how.1')), h('div', t('tickets.how.4')), h('div', t('tickets.how.2')), h('div', t('tickets.how.3')))));

  const toolsEl = h('div');
  // Canaux prévenus des incidents déclarés (§ 58) : la liste de l'espace porte aussi les autres canaux, gardés tels quels.
  let incidentIds = new Set();
  const incidentToggle = (c) => {
    const cb = h('input', { type: 'checkbox', checked: incidentIds.has(c.id), disabled: !admin, title: t('tickets.incidents_title'), 'aria-label': t('tickets.incidents_title') });
    cb.addEventListener('click', (e) => e.stopPropagation());
    cb.addEventListener('change', async () => {
      const next = new Set(incidentIds);
      if (cb.checked) next.add(c.id); else next.delete(c.id);
      cb.disabled = true;
      try {
        const r = await put('/incidents/settings', { incident_channel_ids: [...next] });
        incidentIds = new Set((r && r.incident_channel_ids) || [...next]);
        toast(t(cb.checked ? 'tickets.incidents_on' : 'tickets.incidents_off', { name: c.name || '' }), 'ok');
      } catch (err) { cb.checked = !cb.checked; toast(errorMessage(err), 'error'); }
      cb.disabled = !admin;
    });
    return cb;
  };
  root.appendChild(panel(t('tickets.tools'), toolsEl, { flush: true }));
  await section(toolsEl, async () => {
    const [summary, channels, incSettings] = await Promise.all([
      get('/tickets/channels', null, { signal: ctx.signal }),
      admin ? get('/channels', null, { signal: ctx.signal }) : Promise.resolve([]),
      get('/incidents/settings', null, { signal: ctx.signal }).catch(() => ({})),
    ]);
    incidentIds = new Set((incSettings && incSettings.incident_channel_ids) || []);
    const full = new Map(asList(channels, 'channels').map((c) => [c.id, c]));
    return asList(summary).map((s) => Object.assign({}, full.get(s.id) || { id: s.id, kind: s.kind, name: s.name, config: {} }, s));
  }, (list) => {
    if (!list.length) return empty(t('tickets.none_title'), t('tickets.none_text'),
      admin ? h('button', { class: 'btn primary', type: 'button', onclick: add }, icon('plus', 14), t('tickets.add')) : null);
    return dataTable({
      columns: [
        { key: 'enabled', label: t('col.status'), value: (c) => (c.enabled === false ? 0 : 1), render: (c) => (c.enabled === false ? h('span', { class: 'badge muted' }, t('channels.disabled')) : h('span', { class: 'badge ok' }, t('channels.enabled'))) },
        { key: 'name', label: t('col.name') },
        { key: 'kind', label: t('tickets.col.tool'), render: (c) => t('tickets.kind.' + c.kind) },
        { key: 'target', label: t('channels.target'), value: channelTarget, render: (c) => h('span', { class: 'mono small' }, channelTarget(c)) },
        { key: 'incidents', label: t('tickets.col.incidents'), value: (c) => (incidentIds.has(c.id) ? 1 : 0), render: incidentToggle },
        { key: 'maintenances', label: t('tickets.col.maintenances'), value: (c) => (c.maintenances || (c.config || {}).maintenances ? 1 : 0), render: (c) => (c.maintenances || (c.config || {}).maintenances ? h('span', { class: 'badge ok' }, t('tickets.yes')) : h('span', { class: 'muted' }, '-')) },
        { key: 'open', label: t('tickets.col.open'), align: 'r', value: (c) => Number(c.open) || 0 },
        { key: 'queued', label: t('tickets.col.queued'), align: 'r', value: (c) => Number(c.queued) || 0 },
        { key: 'failing', label: t('tickets.col.error'), render: (c) => (c.failing ? h('span', { class: 'xsmall ellipsis', title: c.failing, style: { color: 'var(--crit)', display: 'inline-block', maxWidth: '180px', verticalAlign: 'bottom' } }, c.failing) : h('span', { class: 'muted' }, '-')) },
        { key: 'synced_at', label: t('tickets.col.synced'), align: 'r', value: (c) => toMs(c.synced_at), render: (c) => (c.synced_at ? fmtRel(c.synced_at) : '-') },
        { key: 'actions', label: '', sort: false, render: (c) => (admin ? h('span', { class: 'row', style: { gap: '2px', justifyContent: 'flex-end' } },
          h('button', { class: 'btn ghost sm', type: 'button', title: t('tickets.test_title'), onclick: async (e) => {
            const b = e.currentTarget;
            b.disabled = true;
            try { const res = await sendTest(c.id); toast((res.ok ? t('channels.test_ok') : t('channels.test_ko')) + (res.detail ? ' · ' + res.detail : ''), res.ok ? 'ok' : 'error', 8000); } catch (err) { toast(errorMessage(err), 'error'); }
            b.disabled = false;
          } }, icon('send', 13), t('channels.test')),
          h('button', { class: 'btn ghost sm icon', type: 'button', title: t('action.edit'), onclick: () => channelDialog(ctx, c, TICKET_KINDS, LABELS) }, icon('edit', 13)),
          h('button', { class: 'btn ghost sm icon danger', type: 'button', title: t('action.delete'), onclick: async () => {
            if (!(await confirmDialog({ title: t('channels.delete_title'), text: t('tickets.delete_text', { name: c.name || '' }), confirmLabel: t('action.delete'), danger: true }))) return;
            try { await del('/channels/' + c.id); toast(t('channels.deleted'), 'ok'); ctx.refresh(); } catch (e) { toast(errorMessage(e), 'error'); }
          } }, icon('trash', 13))) : null) },
      ],
      rows: list, sortKey: 'name', sortDir: 'asc', onRowClick: admin ? (c) => channelDialog(ctx, c, TICKET_KINDS, LABELS) : null,
    });
  });

  const listEl = h('div');
  const filterSlot = h('span');
  let state = 'live';
  root.appendChild(panel(t('tickets.list'), h('div', h('div', { class: 'querybar' }, filterSlot), listEl), { flush: true }));
  const drawFilter = () => {
    clear(filterSlot);
    filterSlot.appendChild(select(['live', 'resolved,closed', 'abandoned', 'all'].map((k) => ({ value: k, label: t('tickets.filter.' + k.split(',')[0]) })), state,
      (v) => { state = v; load(); }, { style: { width: 'auto' }, 'aria-label': t('tickets.list') }));
  };
  async function load() {
    clear(listEl);
    await section(listEl, async () => asList(await get('/tickets', state === 'all' ? { limit: 500 } : { state, limit: 500 }, { signal: ctx.signal })), (list) => {
      if (!list.length) return empty(t('tickets.list_none'), '');
      return dataTable({
        columns: [
          { key: 'ext_key', label: t('tickets.col.ticket'), value: (r) => r.ext_key || '', render: (r) => ticketBadge(Object.assign({ kind: r.channel_kind }, r)) },
          { key: 'channel_name', label: t('tickets.col.tool'), render: (r) => t('tickets.kind.' + r.channel_kind) + ' · ' + (r.channel_name || '') },
          { key: 'object', label: t('tickets.col.object'), value: (r) => objectLabel(r), render: (r) => objectCell(r, ctx) },
          { key: 'state', label: t('tickets.col.state'), render: (r) => h('span', { class: ['badge', STATE_BADGE[r.state] || 'info'] }, t('tickets.state.' + r.state)) },
          { key: 'ext_status', label: t('tickets.col.status'), render: (r) => r.ext_status || '-' },
          { key: 'ext_assignee', label: t('tickets.col.assignee'), render: (r) => r.ext_assignee || h('span', { class: 'muted' }, t('tickets.unassigned')) },
          { key: 'created_at', label: t('col.created'), align: 'r', value: (r) => toMs(r.created_at), render: (r) => fmtRel(r.created_at) },
          { key: 'last_error', label: t('tickets.col.error'), render: (r) => (r.last_error ? h('span', { class: 'xsmall ellipsis', title: r.last_error, style: { color: 'var(--crit)', display: 'inline-block', maxWidth: '180px', verticalAlign: 'bottom' } }, r.last_error) : h('span', { class: 'muted' }, '-')) },
        ],
        rows: list, sortKey: 'created_at', sortDir: 'desc',
      });
    });
  }
  drawFilter();
  await load();
}
