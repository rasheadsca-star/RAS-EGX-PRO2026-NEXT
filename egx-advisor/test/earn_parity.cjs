// Compares the app's earnings watch with research/earn_test.py. Usage: node test/earn_parity.cjs <EGX_WORK>
// needs full.json, earn_trades.json and raw_notices.json there. All three are private working files: never commit them or their rows.
const fs = require('fs'), E = require('../src/engine.js'), dir = process.argv[2], rd = f => JSON.parse(fs.readFileSync(dir + '/' + f)), st = rd('full.json'), py = rd('earn_trades.json'), raw = rd('raw_notices.json');
const dmy = s => s.slice(0, 10).split('-').reverse().join('/'), page = lang => raw.map(r => `${lang === 'ar' ? r.heading_arabic : r.heading}\n${dmy(r.published_cairo)}\n${lang === 'ar' ? r.content_arabic_text : r.content_text}\n`).join('\n');
for (const lang of ['en', 'ar']) {
  const { items, bad } = E.parseNotices(page(lang)), ev = E.earnEvents(items), eg = E.newEarn(st.dates[0]);
  for (let i = st.dates.findIndex(d => d >= '2022-01-01'); i < st.dates.length; i++) E.earnStep(st, eg, i, ev);
  const js = new Map(eg.a.trades.filter(t => t.st === 'closed').map(t => [t.sym + t.signal, t])); let bad2 = 0;
  for (const [s, d, e, x, net, why] of py) { const t = js.get(s + d); if (!t || t.entry !== e || t.exit !== x || Math.abs(t.net - net) > 1e-4 || t.why !== why) { bad2++; if (bad2 < 8) console.log('diff', s, d, e, x, net.toFixed(4), why, t && [t.entry, t.exit, t.net, t.why]); } js.delete(s + d); }
  console.log(lang, 'notices', raw.length, 'read', items.length, 'unread', bad.length, 'ranked', ev.filter(x => x.top !== null).length, '| python', py.length, 'mismatches', bad2, 'app only', js.size);
  const why = {}; for (const b of bad) why[b.miss.join('+')] = (why[b.miss.join('+')] || 0) + 1; console.log(why);
  if (js.size) console.log([...js.keys()].slice(0, 8));
}
