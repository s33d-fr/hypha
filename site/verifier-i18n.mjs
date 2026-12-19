// Contrôle d'un dictionnaire traduit contre l'anglais (mêmes clés, mêmes variables {x}, valeurs non vides).
//   node site/verifier-i18n.mjs es        (tous les fichiers de la langue)
// Sortie : une ligne par fichier, puis les écarts. Code 1 s'il y en a.
import { pathToFileURL } from 'node:url';
import path from 'node:path';

const lang = process.argv[2];
if (!lang) { console.error('langue attendue (es, de, it, pt, pl, el, ar, zh, nl, sv, nb, cs, hu, ro, sk, hr, sl, tr, ja, ko)'); process.exit(2); }
import { fileURLToPath } from 'node:url';
const dir = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'ui', 'assets', 'i18n');
const FILES = ['', 'ops.', 'data.', 'billing.', 'push.', 'sessions.', 'oncall.', 'audience.', 'tickets.'];
const vars = (s) => [...String(s).matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort().join(',');
// Exemples de syntaxe affichés tels quels, traduits par chaque langue (français compris) : pas des variables.
const LITTERAUX = new Set(['metrics.syntax_hint', 'synth.vars.hint', 'synth.extract.hint']);
let bad = 0;
for (const f of FILES) {
  const load = async (l) => (await import(pathToFileURL(path.join(dir, `${f}${l}.js`)).href + '?' + Date.now())).default;
  let en, tr;
  try { en = await load('en'); } catch (e) { console.log(`${f}en.js : illisible (${e.message})`); bad++; continue; }
  try { tr = await load(lang); } catch (e) { console.log(`${f}${lang}.js : ABSENT ou illisible (${e.message})`); bad++; continue; }
  const missing = Object.keys(en).filter((k) => !(k in tr));
  const extra = Object.keys(tr).filter((k) => !(k in en));
  const varDiff = Object.keys(en).filter((k) => k in tr && !LITTERAUX.has(k) && vars(en[k]) !== vars(tr[k]));
  const empty = Object.keys(tr).filter((k) => typeof tr[k] !== 'string' || (tr[k].trim() === '' && String(en[k]).trim() !== ''));
  const same = Object.keys(en).filter((k) => k in tr && tr[k] === en[k] && /[a-z]{4,}\s+[a-z]{3,}/i.test(en[k]));
  const n = missing.length + extra.length + varDiff.length + empty.length;
  bad += n;
  console.log(`${f}${lang}.js : ${Object.keys(tr).length}/${Object.keys(en).length} clés, manquantes ${missing.length}, en trop ${extra.length}, variables ${varDiff.length}, vides ${empty.length}, identiques à l'anglais ${same.length}`);
  for (const k of missing.slice(0, 15)) console.log('  manquante : ' + k);
  for (const k of extra.slice(0, 15)) console.log('  en trop : ' + k);
  for (const k of varDiff.slice(0, 15)) console.log(`  variables : ${k} (en: ${vars(en[k])} / ${lang}: ${vars(tr[k])})`);
  for (const k of empty.slice(0, 15)) console.log('  vide : ' + k);
  if (process.env.IDENTIQUES) for (const k of same.slice(0, 40)) console.log('  identique : ' + k + ' = ' + en[k]);
}
process.exit(bad ? 1 : 0);
