// Replays the full history through the app engine and compares every trade with the Python study. Data stays outside the repository.
const fs = require('fs'), E = require('../src/engine.js'), dir = process.argv[2];
const st = JSON.parse(fs.readFileSync(dir + '/full.json')), rd = k => JSON.parse(fs.readFileSync(`${dir}/${k}_trades.json`));
const run = (from, force) => { const bk = E.newBook(1); const scan0 = st.dates.findIndex(d => d >= from); for (let i = scan0; i < st.dates.length; i++) E.step(st, bk, i); return bk; };
const bk = run(st.dates[0]); let bad = 0;
const js = new Map(bk.trades.filter(t => t.st === 'closed' && t.market).map(t => [t.sym + t.signal, t])), py = rd('T2');
for (const [s, d, e, x, net, why] of py) { const t = js.get(s + d); if (!t || t.entry !== e || t.exit !== x || Math.abs(t.net - net) > 1e-4 || t.why !== why) { bad++; if (bad < 8) console.log('diff', s, d, e, x, net, why, t && [t.entry, t.exit, t.net, t.why]); } }
console.log('T2 python', py.length, 'app', js.size, 'mismatches', bad);
const b2 = run('2020-01-01'), eq = b2.equity.map(x => x[1]); let pk = 1, dd = 0; for (const e of eq) { pk = Math.max(pk, e); dd = Math.max(dd, 1 - e / pk); }
console.log('portfolio 2020+: total', (eq.at(-1) - 1).toFixed(3), 'max drawdown', dd.toFixed(3), 'sized trades', b2.trades.filter(t => t.units).length);
process.exit(bad || js.size !== py.length ? 1 : 0);
