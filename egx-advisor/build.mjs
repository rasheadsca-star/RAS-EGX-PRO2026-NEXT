// Usage: node build.mjs <state.json> <evidence.json> <out.html> [bulletin.pdf ...]   The state holds prices: never commit it or the output.
import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { build } from 'esbuild';
const require = createRequire(import.meta.url), here = path.dirname(new URL(import.meta.url).pathname), rd = f => fs.readFileSync(f, 'utf8');
const [stateF, evF, out, ...pdfs] = process.argv.slice(2), st = JSON.parse(rd(stateF)), B = require('./src/parser.js');
if (pdfs.length) { // names printed in the bulletins, used to recognise a stock whose share count changes
  const pdfjs = await import('pdfjs-dist/legacy/build/pdf.mjs');
  for (const f of pdfs) { const b = await B.parse(pdfjs, new Uint8Array(fs.readFileSync(f))), i = st.dates.indexOf(b.date); let n = 0;
    for (const [s, q] of Object.entries(st.s)) { const m = b.rows.filter(r => r.cur === 'EGP' && r.close === q.R[i] && r.shares === q.sh); if (m.length === 1 && m[0].name) { (q.al ??= []).push(m[0].name); n++; } }
    console.log(b.date, 'names', n); }
}
const lib = (await build({ stdin: { contents: "import * as w from 'pdfjs-dist/legacy/build/pdf.worker.mjs';import * as p from 'pdfjs-dist/legacy/build/pdf.mjs';globalThis.pdfjsWorker=w;globalThis.PDFJS=p;", resolveDir: here }, bundle: true, minify: true, format: 'iife', write: false, platform: 'browser', legalComments: 'none', define: { 'import.meta.url': '"file:///app"' }, logLevel: 'error' })).outputFiles[0].text;
const js = s => s.replace(/<\/(script)/gi, '<\\/$1').replace(/<!--/g, '<\\!--'), data = o => JSON.stringify(o).replace(/</g, '\\u003c');
let h = rd(path.join(here, 'src/app.html'));
for (const [k, v] of Object.entries({ '/*SEED*/': data(st), '/*EVIDENCE*/': data(JSON.parse(rd(evF))), '/*ENGINE*/': js(rd(path.join(here, 'src/engine.js'))), '/*PARSER*/': js(rd(path.join(here, 'src/parser.js'))), '/*PDFJS*/': js(lib) })) h = h.replace(k, () => v);
fs.writeFileSync(out, h); console.log(out, (h.length / 1e6).toFixed(2) + ' MB');
