// Traduction : français (référence) et anglais chargés d'office ; espagnol, allemand, italien, portugais,
// polonais, grec, arabe et chinois chargés à la demande. Choix mémorisé dans le navigateur. Une clé absente d'une langue
// s'affiche en anglais, puis en français.
import fr from '../assets/i18n/fr.js';
import en from '../assets/i18n/en.js';
// Exploitation 0.4.0 (problèmes, maintenances, incidents, pages de statut, rapports, audit, actions) :
// dictionnaire à part pour que deux chantiers puissent l'enrichir sans se gêner, fusionné ici.
import opsFr from '../assets/i18n/ops.fr.js';
import opsEn from '../assets/i18n/ops.en.js';
// Données et exploration 0.4.0 (équipements, inventaire, journaux, erreurs, services, flotte, synthétiques,
// métriques, tableaux de bord, bases de données, consommation) : même principe.
import dataFr from '../assets/i18n/data.fr.js';
import dataEn from '../assets/i18n/data.en.js';
// Formules et facturation (§ 52) : même principe.
import billingFr from '../assets/i18n/billing.fr.js';
import billingEn from '../assets/i18n/billing.en.js';
// Application installable et notifications push : même principe.
import pushFr from '../assets/i18n/push.fr.js';
import pushEn from '../assets/i18n/push.en.js';
// Sessions des utilisateurs (§ 54) : même principe.
import sessionsFr from '../assets/i18n/sessions.fr.js';
import sessionsEn from '../assets/i18n/sessions.en.js';
// Agent d'astreinte (§ 55) : même principe.
import oncallFr from '../assets/i18n/oncall.fr.js';
import oncallEn from '../assets/i18n/oncall.en.js';
import audienceFr from '../assets/i18n/audience.fr.js';
import audienceEn from '../assets/i18n/audience.en.js';
import ticketsFr from '../assets/i18n/tickets.fr.js';
import ticketsEn from '../assets/i18n/tickets.en.js';

Object.assign(fr, opsFr, dataFr, billingFr, pushFr, sessionsFr, oncallFr, audienceFr, ticketsFr);
Object.assign(en, opsEn, dataEn, billingEn, pushEn, sessionsEn, oncallEn, audienceEn, ticketsEn);

// Langues proposées. locale : formats des nombres et des dates (chiffres occidentaux en arabe).
const LANGS = [
  { code: 'fr', label: 'Français', locale: 'fr-FR' },
  { code: 'en', label: 'English', locale: 'en-GB' },
  { code: 'es', label: 'Español', locale: 'es-ES' },
  { code: 'de', label: 'Deutsch', locale: 'de-DE' },
  { code: 'it', label: 'Italiano', locale: 'it-IT' },
  { code: 'pt', label: 'Português', locale: 'pt-PT' },
  { code: 'pl', label: 'Polski', locale: 'pl-PL' },
  { code: 'el', label: 'Ελληνικά', locale: 'el-GR' },
  { code: 'ar', label: 'العربية', locale: 'ar-u-nu-latn', dir: 'rtl' },
  { code: 'zh', label: '中文', locale: 'zh-CN' },
  { code: 'nl', label: 'Nederlands', locale: 'nl-NL' },
  { code: 'sv', label: 'Svenska', locale: 'sv-SE' },
  { code: 'nb', label: 'Norsk', locale: 'nb-NO' },
  { code: 'cs', label: 'Čeština', locale: 'cs-CZ' },
  { code: 'hu', label: 'Magyar', locale: 'hu-HU' },
  { code: 'ro', label: 'Română', locale: 'ro-RO' },
  { code: 'sk', label: 'Slovenčina', locale: 'sk-SK' },
  { code: 'hr', label: 'Hrvatski', locale: 'hr-HR' },
  { code: 'sl', label: 'Slovenščina', locale: 'sl-SI' },
  { code: 'tr', label: 'Türkçe', locale: 'tr-TR' },
  { code: 'ja', label: '日本語', locale: 'ja-JP' },
  { code: 'ko', label: '한국어', locale: 'ko-KR' },
];
const BY_CODE = Object.fromEntries(LANGS.map((l) => [l.code, l]));
const PARTS = ['', 'ops.', 'data.', 'billing.', 'push.', 'sessions.', 'oncall.', 'audience.', 'tickets.'];
const DICTS = { fr, en };
const loading = {};

export function supported(code) { return Object.prototype.hasOwnProperty.call(BY_CODE, code); }

function loadDict(code) {
  if (DICTS[code]) return Promise.resolve(DICTS[code]);
  if (!loading[code]) {
    loading[code] = Promise.all(PARTS.map((p) => import(`../assets/i18n/${p}${code}.js`).then((m) => m.default)))
      .then((parts) => { DICTS[code] = Object.assign({}, ...parts); return DICTS[code]; })
      .catch((e) => { delete loading[code]; throw e; });
  }
  return loading[code];
}

function readStored() {
  try {
    const v = localStorage.getItem('hypha.lang');
    return supported(v) ? v : null;
  } catch (e) {
    return null;
  }
}

// Sans préférence enregistrée, l'adresse décide : /en/, /es/… sont les entrées de chaque langue.
function fromPath() {
  const m = /^\/([a-z]{2})\//.exec(location.pathname);
  return m && supported(m[1]) ? m[1] : null;
}

function fromAppli() {
  const v = document.documentElement.getAttribute('data-appli-langue');
  return v && supported(v) ? v : null;
}

// Langue voulue ; son dictionnaire est chargé par initLang() s'il n'est pas d'office en mémoire.
// Dans l'application iOS ou Android, la langue est celle de l'application (theme-boot.js).
let lang = fromAppli() || readStored() || fromPath() || 'fr';

function applyDocument() {
  const el = document.documentElement;
  el.setAttribute('lang', lang);
  el.setAttribute('dir', (BY_CODE[lang] && BY_CODE[lang].dir) || 'ltr');
}

// À attendre avant le premier rendu : charge la langue retenue (repli sur l'anglais si son fichier manque).
export async function initLang() {
  if (!DICTS[lang]) {
    try { await loadDict(lang); } catch (e) { lang = 'en'; }
  }
  applyDocument();
  return lang;
}

export function getLang() { return DICTS[lang] ? lang : 'en'; }
export function locale() { return (BY_CODE[getLang()] || BY_CODE.fr).locale; }
export function isRtl() { return (BY_CODE[getLang()] || {}).dir === 'rtl'; }
export function languages() { return LANGS.map((l) => ({ code: l.code, label: l.label })); }

// Changement de langue : charge le dictionnaire puis bascule. Rend false si la langue est indisponible.
export async function setLang(code) {
  if (!supported(code)) return false;
  try { await loadDict(code); } catch (e) { return false; }
  lang = code;
  try { localStorage.setItem('hypha.lang', code); } catch (e) { /* préférence non mémorisée */ }
  applyDocument();
  return true;
}

function interpolate(str, params) {
  if (!params) return str;
  return str.replace(/\{(\w+)\}/g, (m, k) => (params[k] === undefined || params[k] === null ? '' : String(params[k])));
}

const own = (d, k) => d && Object.prototype.hasOwnProperty.call(d, k);

export function has(key) {
  return own(DICTS[getLang()], key) || own(en, key) || own(fr, key);
}

export function t(key, params) {
  const d = DICTS[getLang()];
  let str = own(d, key) ? d[key] : own(en, key) ? en[key] : fr[key];
  if (str === undefined) str = key;
  return interpolate(str, params);
}

// Pluriel : clé + "_one" quand la règle de la langue dit « one » (0 et 1 en français, 1 en anglais,
// jamais en chinois) ; sinon clé + "_other".
let rules = null;
let rulesLang = null;
export function tn(key, n, params) {
  if (rulesLang !== getLang()) {
    try { rules = new Intl.PluralRules(locale()); } catch (e) { rules = null; }
    rulesLang = getLang();
  }
  const num = Math.abs(Number(n));
  const one = rules ? rules.select(num) === 'one' : num === 1;
  return t(key + (one ? '_one' : '_other'), Object.assign({ n: fmtInt(n) }, params || {}));
}

let intFmt = null;
let intFmtLang = null;
function fmtInt(n) {
  if (intFmtLang !== getLang()) { intFmt = new Intl.NumberFormat(locale(), { maximumFractionDigits: 0 }); intFmtLang = getLang(); }
  return typeof n === 'number' && Number.isFinite(n) ? intFmt.format(n) : String(n);
}
