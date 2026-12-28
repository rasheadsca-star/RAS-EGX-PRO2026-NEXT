// Compares the app's surge trial with research/surge_trade.py on all history. Usage: node test/surge_parity.cjs <EGX_WORK> (needs full.json and surge_trades.json).
const fs = require('fs'), E = require('../src/engine.js'), dir = process.argv[2], st = JSON.parse(fs.readFileSync(dir + '/full.json')), py = JSON.parse(fs.readFileSync(dir + '/surge_trades.json'));
const sb = E.newSurge(), i0 = st.dates.findIndex(d => d >= '2017-01-01'); for (let i = i0; i < st.dates.length; i++) E.surgeStep(st, sb, i);
const js = new Map(sb.trades.filter(t => t.st === 'closed').map(t => [t.sym + t.signal, t])); let bad = 0;
for (const [s, d, e, x, net, why] of py) { const t = js.get(s + d); if (!t || t.entry !== e || t.exit !== x || Math.abs(t.net - net) > 1e-4 || t.why !== why) { bad++; if (bad < 8) console.log('diff', s, d, e, x, net, why, t && [t.entry, t.exit, t.net, t.why]); } }
console.log('surge python', py.length, 'app', js.size, 'mismatches', bad);
