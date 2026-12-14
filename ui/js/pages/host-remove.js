// Suppression d'un hôte muet (fiches hôte, ressource, équipement) : administrateurs, hôte silencieux
// depuis plus d'une heure. Le serveur refuse (409) tant que l'hôte, ses ressources ou ses séries
// ont parlé dans l'heure ; la liste des noms encore actifs s'affiche alors.
import { h, icon } from '../dom.js';
import { t } from '../i18n.js';
import { del } from '../api.js';
import { toMs } from '../format.js';
import { toast, errorMessage, modal } from '../components/ui.js';
import { isAdmin } from './kit.js';

const SILENCE_MS = 3600 * 1000;

export function removeHostButton(ctx, host, name) {
  const seen = toMs(host.last_seen);
  if (!isAdmin(ctx.me) || host.id === undefined || host.id === null || (seen && Date.now() - seen < SILENCE_MS)) return null;
  const btn = h('button', { class: 'btn sm', type: 'button' }, icon('trash', 13), t('host.remove'));
  btn.addEventListener('click', () => {
    const ok = h('button', { class: 'btn danger solid', type: 'button' }, t('host.remove_go'));
    const m = modal({
      title: t('host.remove_title', { host: name }),
      body: h('div', { class: 'col gap-3' }, h('div', { class: 'callout warn' }, icon('warn', 16), h('span', { class: 'small' }, t('host.remove_text')))),
      actions: [h('button', { class: 'btn', type: 'button', onclick: () => m.close() }, t('action.cancel')), ok],
    });
    ok.addEventListener('click', async () => {
      ok.disabled = true;
      try {
        await del('/hosts/' + encodeURIComponent(host.id));
        m.close();
        toast(t('host.removed', { host: name }), 'ok');
        ctx.navigate('/infrastructure');
      } catch (e) {
        ok.disabled = false;
        const active = e && e.status === 409 && e.body && Array.isArray(e.body.active) ? e.body.active : null;
        toast(active ? t('host.remove_active', { list: active.join(', ') }) : errorMessage(e), 'error');
      }
    });
  });
  return btn;
}
