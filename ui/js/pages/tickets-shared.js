// Outils de tickets (§§ 57, 58) : badge d'un ticket (numéro, lien vers l'outil, personne affectée), partagé par les pages.
import { h, icon } from '../dom.js';
import { t } from '../i18n.js';

export const STATE_BADGE = { pending: 'info', open: 'warn', resolved: 'ok', closed: 'muted', abandoned: 'crit' };

export function ticketBadge(tk, opts = {}) {
  const label = tk.ext_key || t('tickets.state.' + tk.state);
  const title = [t('tickets.kind.' + tk.kind) + (tk.channel_name ? ' · ' + tk.channel_name : ''),
    tk.ext_status ? t('tickets.col.status') + ' : ' + tk.ext_status : null,
    tk.ext_assignee ? t('tickets.col.assignee') + ' : ' + tk.ext_assignee : t('tickets.unassigned'),
    tk.last_error ? t('tickets.col.error') + ' : ' + tk.last_error : null].filter(Boolean).join('\n');
  const cls = ['badge', tk.last_error ? 'crit' : (STATE_BADGE[tk.state] || 'info')];
  const body = [icon('ticket', 12), label, opts.assignee && tk.ext_assignee ? ' · ' + tk.ext_assignee : null];
  // GLPI, iTop, Znuny et Redmine hébergés chez le client admettent http ; aucun autre schéma n'est suivi.
  if (tk.ext_url && /^https?:\/\//i.test(tk.ext_url)) {
    return h('a', { class: cls, href: tk.ext_url, target: '_blank', rel: 'noopener noreferrer', title }, ...body);
  }
  return h('span', { class: cls, title }, ...body);
}
