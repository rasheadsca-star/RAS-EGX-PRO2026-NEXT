/* EGX Advisor engine. Pure functions, no DOM. Rules are frozen in PROTOCOL.md (T1/T2). */
(function (root, factory) { if (typeof module === 'object' && module.exports) module.exports = factory(); else root.Engine = factory(); })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const P = { minValue: 5e6, breakout: 55, exitLow: 20, ma: 50, maxHold: 60, cap: 1.05, lockUp: 0.095, guard: 0.21, breadth: 0.5,
    fee: 0.005, maxPos: 8, maxWeight: 0.125, risk: 0.01, sectorMax: 2, ddStop: 0.10, ddResume: 0.05, ddPause: 20, minWeight: 0.02,
    fillWait: 15, staleMax: 30, writeOff: 0.2, keep: 220 };
  const ok = x => x !== null && x !== undefined && Number.isFinite(x);
  const net = (gross, side = P.fee / 2) => (1 + gross) * Math.pow((1 - side) / (1 + side), 2) - 1;

  // state.s[sym] = {n:name, sec:sector, sh:shares, C:[], H:[], L:[], V:[]}: C/H/L adjusted, V = traded value in EGP (0 = no trade)
  const lastClose = (a, k) => { for (let i = k; i >= 0; i--) if (ok(a[i])) return a[i]; return null; };
  function window(a, from, to) { const o = []; for (let i = Math.max(0, from); i <= to; i++) if (ok(a[i])) o.push(a[i]); return o; }
  function median(v) { const s = [...v].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; }

  function dayReturn(q, i) { // versus the last close at most 10 sessions back
    if (!ok(q.C[i])) return null;
    for (let k = i - 1; k >= Math.max(0, i - 11); k--) if (ok(q.C[k])) return q.C[i] / q.C[k] - 1;
    return null;
  }
  function metrics(q, i) {
    const m = { close: q.C[i], traded: q.V[i] > 0 && ok(q.C[i]) };
    const v = window(q.V, i - 19, i).filter(x => x > 0);
    m.adv = v.length >= 15 ? median(v) : null;
    m.closes70 = window(q.C, i - 69, i).length;
    let mx = 0; for (let k = Math.max(0, i - 19); k <= i; k++) { const r = dayReturn(q, k); if (r !== null) mx = Math.max(mx, Math.abs(r)); }
    m.jump = mx > P.guard;
    const c50 = window(q.C, i - P.ma + 1, i); m.ma50 = c50.length >= 38 ? c50.reduce((a, b) => a + b, 0) / c50.length : null;
    const h = window(q.H, i - P.breakout, i - 1); m.high55 = h.length >= 42 ? Math.max(...h) : null;
    m.low20 = channel(q, i);
    m.eligible = m.traded && m.adv !== null && m.adv >= P.minValue && m.closes70 >= 60 && !m.jump;
    m.aboveMa = m.eligible && m.ma50 !== null && m.close > m.ma50;
    m.signal = m.aboveMa && m.high55 !== null && m.close > m.high55;
    return m;
  }
  const channel = (q, i) => { const l = window(q.L, i - P.exitLow, i - 1); return l.length >= 15 ? Math.min(...l) : null; };

  function scan(st, i = st.dates.length - 1) {
    const rows = {}; let n = 0, up = 0;
    for (const s of Object.keys(st.s)) { const m = metrics(st.s[s], i); rows[s] = m; if (m.eligible) { n++; if (m.aboveMa) up++; } }
    const breadth = n >= 15 ? up / n : null;
    return { rows, eligible: n, breadth, marketOk: breadth !== null && breadth > P.breadth };
  }

  const newBook = capital => ({ start: null, capital, cash: capital, peak: capital, half: false, pauseUntil: -1, trades: [], equity: [], step: 0 });
  const active = t => ['pending', 'open', 'exit'].includes(t.st);
  const at = (st, d) => st.dates.indexOf(d);
  const price = (st, t, i) => lastClose(st.s[t.sym].C, i);

  function equity(st, bk, i) {
    let e = bk.cash;
    for (const t of bk.trades) if (t.units && active(t)) e += t.units * price(st, t, i) / st.s[t.sym].C[at(st, t.entry)] * t.entryPx;
    return e;
  }
  function close(st, bk, t, i, px, why) {
    const gross = px / st.s[t.sym].C[at(st, t.entry)] - 1;
    t.st = 'closed'; t.exit = st.dates[i]; t.why = why; t.gross = gross; t.net = net(gross); t.mkt = market(st, bk, at(st, t.entry), i);
    if (t.units) { bk.cash += t.units * t.entryPx * (1 + gross) * (1 - P.fee); }
  }
  /* Advance the paper book by one session (index i, normally the last). Order: exits, entries, exit decisions, new signals. */
  function step(st, bk, i = st.dates.length - 1) {
    const d = st.dates[i]; if (!bk.start) bk.start = d;
    bk.step++;
    for (const t of bk.trades) if (t.st === 'exit') {
      const q = st.s[t.sym]; t.wait++;
      if (q.V[i] > 0 && ok(q.C[i])) close(st, bk, t, i, q.C[i], t.reason);
      else if (t.wait > P.fillWait) close(st, bk, t, i, price(st, t, i) * (1 - P.writeOff), 'lost');
    }
    let eq = equity(st, bk, i); bk.peak = Math.max(bk.peak, eq);
    const dd = 1 - eq / bk.peak;
    if (dd > P.ddStop && !bk.half) { bk.half = true; bk.pauseUntil = bk.step + P.ddPause; }
    if (dd < P.ddResume) bk.half = false;
    const pend = bk.trades.filter(t => t.st === 'pending').sort((a, b) => b.adv - a.adv);
    for (const t of pend) {
      const q = st.s[t.sym], si = at(st, t.signal), c = q.C[i], r = dayReturn(q, i);
      if (!(q.V[i] > 0) || !ok(c)) { t.st = 'cancelled'; t.why = 'no_trade'; continue; }
      if (c > P.cap * q.C[si]) { t.st = 'cancelled'; t.why = 'above_cap'; continue; }
      if (r !== null && r >= P.lockUp) { t.st = 'cancelled'; t.why = 'limit_up'; continue; }
      t.st = 'open'; t.entry = d; t.entryPx = c; t.held = 0; t.stale = 0;
      if (!t.market) { t.skip = 'market'; continue; }
      const z = size(st, bk, t.sym, c, channel(q, si), eq);
      if (z.skip) { t.skip = z.skip; continue; }
      t.units = z.amount / c; t.weight = z.weight; bk.cash -= z.amount * (1 + P.fee);
    }
    for (const t of bk.trades) if (t.st === 'open' && t.entry !== d) {
      const q = st.s[t.sym], c = q.C[i]; t.held++;
      if (!ok(c)) { if (++t.stale >= P.staleMax) close(st, bk, t, i, price(st, t, i) * (1 - P.writeOff), 'lost'); continue; }
      t.stale = 0; const lo = channel(q, i);
      if (lo !== null && c < lo) { t.st = 'exit'; t.reason = 'channel'; t.wait = 0; }
      else if (t.held >= P.maxHold) { t.st = 'exit'; t.reason = 'time'; t.wait = 0; }
    }
    // A market-approved signal is blocked only by a live approved trade; watch-only signals never block it.
    const sc = scan(st, i), busy = new Set(bk.trades.filter(t => active(t) && (!sc.marketOk || t.market)).map(t => t.sym));
    for (const s of Object.keys(sc.rows)) if (sc.rows[s].signal && !busy.has(s))
      bk.trades.push({ sym: s, signal: d, st: 'pending', market: sc.marketOk, adv: sc.rows[s].adv });
    bk.equity.push([d, equity(st, bk, i)]);
    return sc;
  }
  /* Equal-weight market of eligible names, same definition as the study: members fixed the day before, moves clipped at 21%.
     Returns between sessions a and b; daily values are cached in the book, so books saved by older versions fill in by themselves. */
  function market(st, bk, a, b) {
    bk.ew = bk.ew || {}; let g = 1;
    for (let i = a + 1; i <= b; i++) {
      const d = st.dates[i];
      if (bk.ew[d] === undefined) {
        let sum = 0, n = 0;
        for (const s of Object.keys(st.s)) { const q = st.s[s], r = dayReturn(q, i); if (r !== null && metrics(q, i - 1).eligible) { sum += Math.max(-P.guard, Math.min(P.guard, r)); n++; } }
        bk.ew[d] = n ? sum / n : 0;
      }
      g *= 1 + bk.ew[d];
    }
    return g - 1;
  }

  /* Go-live gate. One look at the first 100 closed trades; 200 is only for dropping the rule. Trades that share a signal month
     move together, so the error is clustered by month with Student t (months - 1). GO.hurdle is a yearly rate. */
  const GO = { hurdle: 0.30, n: 100, last: 200, maxDd: 0.18 };
  const T95 = [6.314, 2.92, 2.353, 2.132, 2.015, 1.943, 1.895, 1.86, 1.833, 1.812, 1.796, 1.782, 1.771, 1.761, 1.753, 1.746, 1.74, 1.734, 1.729, 1.725, 1.721, 1.717, 1.714, 1.711, 1.708, 1.706, 1.703, 1.701, 1.699, 1.697];
  const T9875 = [25.452, 6.205, 4.177, 3.495, 3.163, 2.969, 2.841, 2.752, 2.685, 2.634, 2.593, 2.56, 2.533, 2.51, 2.49, 2.473, 2.458, 2.445, 2.433, 2.423, 2.414, 2.405, 2.398, 2.391, 2.385, 2.379, 2.373, 2.368, 2.364, 2.36];
  function clustered(rows) { // rows = [[month, value]]: mean, 95% lower bound, 98.75% upper bound (4 drop tests share 5%)
    const n = rows.length, mean = rows.reduce((a, r) => a + r[1], 0) / n, by = {};
    for (const [m, v] of rows) by[m] = (by[m] || 0) + v - mean;
    const c = Object.values(by), G = c.length; if (G < 3) return { mean, lo: null, hi: null, months: G };
    const se = Math.sqrt(G / (G - 1) * c.reduce((a, x) => a + x * x, 0)) / n, k = Math.min(G - 2, 29);
    return { mean, lo: mean - T95[k] * se, hi: mean + T9875[k] * se, months: G };
  }
  function gate(bk, go = GO) {
    const cl = bk.trades.filter(t => t.st === 'closed' && t.market).sort((a, b) => a.exit < b.exit ? -1 : a.exit > b.exit ? 1 : a.signal < b.signal ? -1 : a.signal > b.signal ? 1 : a.sym < b.sym ? -1 : 1);
    const over = t => [t.signal.slice(0, 7), t.net - go.hurdle * Math.max(1, t.held) / 242];
    const look = k => { const f = cl.slice(0, k), m = f.filter(t => ok(t.mkt)); return { cash: clustered(f.map(over)), mkt: m.length === k ? clustered(m.map(t => [t.signal.slice(0, 7), t.net - net(t.mkt)])) : null }; };
    let pk = bk.capital, dd = 0; for (const [, e] of bk.equity) { pk = Math.max(pk, e); dd = Math.max(dd, 1 - e / pk); }
    const r = { n: cl.length, wins: cl.filter(t => t.net > 0).length, mean: cl.length ? cl.reduce((a, t) => a + over(t)[1], 0) / cl.length : null, dd, status: 'collect', why: null };
    const bad = x => x && x.hi !== null && x.hi <= 0;
    if (dd >= go.maxDd) return Object.assign(r, { status: 'drop', why: 'drawdown' });
    if (cl.length < go.n) return r;
    r.first = look(go.n); const looks = [r.first]; if (cl.length >= go.last) looks.push(r.second = look(go.last));
    for (const l of looks) if (bad(l.cash) || bad(l.mkt)) return Object.assign(r, { status: 'drop', why: bad(l.cash) ? 'hurdle' : 'market' });
    if (r.first.cash.lo !== null && r.first.cash.lo > 0) r.status = 'pass';
    else r.status = cl.length >= go.last ? 'ended' : 'watch';
    return r;
  }

  /* Surge trial (PROTOCOL_P2.md, S3-X3-N). A separate paper log: it failed its tests, never touches the main book and takes no money. */
  const SG = { minValue: 2e6, look: 120, top: 0.9, near: 0.95, stop: 0.10, target: 0.40, maxHold: 60, fee: 0.0075, bank: 0.22, wait: 15 };
  const filled = (a, i) => { for (let k = i; k >= Math.max(0, i - 10); k--) if (ok(a[k])) return a[k]; return null; };
  function surgeScan(st, i = st.dates.length - 1) {
    const rows = [];
    if (i < SG.look) return rows;
    for (const s of Object.keys(st.s)) {
      const q = st.s[s], m = metrics(q, i); if (!m.traded || m.adv === null || m.adv < SG.minValue || m.closes70 < 60 || m.jump) continue;
      const b = filled(q.C, i - SG.look); if (b === null) continue;
      const h = window(q.H, i - SG.look, i - 1); rows.push({ sym: s, adv: m.adv, ret: q.C[i] / b - 1, ok: h.length >= 90 && q.C[i] >= SG.near * Math.max(...h) && m.ma50 !== null && q.C[i] > m.ma50 });
    }
    const v = rows.map(r => r.ret).sort((a, b) => a - b), n = v.length;
    const rank = x => { let lo = 0, eq = 0; for (const y of v) { if (y < x) lo++; else if (y === x) eq++; } return (lo + (eq + 1) / 2) / n; };
    return rows.filter(r => r.ok && rank(r.ret) >= SG.top - 1e-12).sort((a, b) => b.adv - a.adv);
  }
  const newSurge = () => ({ start: null, trades: [] });
  function surgeStep(st, sb, i = st.dates.length - 1, picks = surgeScan(st, i)) {
    const d = st.dates[i], side = SG.fee / 2; if (!sb.start) sb.start = d;
    const end = (t, px, why) => { t.st = 'closed'; t.exit = d; t.why = why; t.gross = px / st.s[t.sym].C[at(st, t.entry)] - 1; t.net = net(t.gross, side); };
    for (const t of sb.trades) {
      const q = st.s[t.sym], c = q.C[i], traded = q.V[i] > 0 && ok(c), r = dayReturn(q, i);
      if (t.st === 'exit') { t.wait++; t.held++; if (traded && !(r !== null && r <= -P.lockUp)) end(t, c, t.reason); else if (t.wait > SG.wait) end(t, lastClose(q.C, i) * (1 - P.writeOff), 'lost'); }
      else if (t.st === 'pending') {
        const si = at(st, t.signal); t.why = !traded ? 'no_trade' : c > P.cap * q.C[si] ? 'above_cap' : r !== null && r >= P.lockUp ? 'limit_up' : null;
        if (t.why) t.st = 'cancelled'; else Object.assign(t, { st: 'open', entry: d, entryPx: c, held: 0, stale: 0 });
      } else if (t.st === 'open') {
        t.held++; if (!ok(c)) { if (++t.stale >= P.staleMax) end(t, lastClose(q.C, i) * (1 - P.writeOff), 'lost'); continue; }
        t.stale = 0; const g = c / q.C[at(st, t.entry)]; t.reason = g <= 1 - SG.stop ? 'stop' : g >= 1 + SG.target ? 'target' : t.held >= SG.maxHold ? 'time' : null;
        if (t.reason) { t.st = 'exit'; t.wait = 0; }
      }
    }
    const busy = new Set(sb.trades.filter(active).map(t => t.sym));
    for (const r of picks) if (!busy.has(r.sym)) sb.trades.push({ sym: r.sym, signal: d, st: 'pending', adv: r.adv, ...(r.g !== undefined && { g: r.g, cut: r.cut, pub: r.pub }) });
  }
  function surgeStats(sb) {
    const c = sb.trades.filter(t => t.st === 'closed'), n = c.length, k = w => c.filter(t => t.why === w).length, mean = f => n ? c.reduce((a, t) => a + f(t), 0) / n : null;
    const x = n ? clustered(c.map(t => [t.signal.slice(0, 7), t.net - (Math.pow(1 + SG.bank, t.held / 242) - 1)])) : null;
    return { n, target: k('target'), stop: k('stop'), time: k('time'), net: mean(t => t.net), over: x && x.mean, lo: x && x.lo };
  }

  /* Earnings watch (PROTOCOL_P6.md, E1). Official results notices are pasted by the user and stay in the browser; none ship with the app. */
  const EG = { days: 120, min: 60, top: 0.7, lag: 150, lengths: [[85, 96], [178, 186], [268, 278], [360, 372]] };
  const dn = x => Date.parse(x) / 864e5;
  // Reads any number of EGX results notices (Arabic or English page text). A notice runs from its company-name line to its source line.
  function parseNotices(text) {
    const t = String(text).replace(/[\u200b-\u200f\u202a-\u202e\u2066-\u2069\u0640\u064b-\u0652]/g, '').replace(/\u00a0/g, ' ').replace(/[٠-٩]/g, c => '٠١٢٣٤٥٦٧٨٩'.indexOf(c)).replace(/[أإآ]/g, 'ا').replace(/ى/g, 'ي').replace(/：/g, ':');
    const iso = x => { const [d, m, y] = x.split('/').map(Number), z = new Date(Date.UTC(y, m - 1, d)); return z.getUTCDate() === d && z.getUTCMonth() === m - 1 ? z.toISOString().slice(0, 10) : null; };
    const at = [...t.matchAll(/(?:Company Name|(?:العنوان\s*:\s*)?اسم (?:الشركة|البنك))\s*:/g)].map(m => m.index), items = [], bad = [];
    at.forEach((a, k) => {
      const head = t.slice(k ? at[k - 1] : 0, a).split(/(?:Source|المصدر)\s*:/).pop(), body = t.slice(a, k + 1 < at.length ? at[k + 1] : t.length).split(/(?:Source|المصدر)\s*:/)[0];
      const ric = /(?<![A-Z0-9])([A-Z0-9]{2,8})\.CA(?![A-Za-z])/g, sy = [...head.matchAll(ric)].pop() || [...body.matchAll(ric)].pop(), pd = head.match(/(\d{1,2}\/\d{1,2}\/\d{4})\s*$/);
      const D = '(\\d{1,2}\\/\\d{1,2}\\/\\d{4})', per = [...body.matchAll(new RegExp('(?:from|من)\\s*:?\\s*' + D + '\\s*(?:to|ا*لي|حتي)\\s*:?\\s*' + D, 'gi'))];
      const num = '\\s*:?\\s*\\(?\\s*(-?[\\d,]+(?:\\.\\d+)?)', val = m => m && parseFloat(m[2].replace(/,/g, '')) * (/loss|خسا/i.test(m[1]) ? -1 : 1), W = 'صافي\\s+(الربح|الخسارة|الخسائر|الارباح|ربح|خسارة)';
      const mn = body.match(new RegExp('Net\\s+(Profit|Loss)\\w*' + num, 'i')) || body.match(new RegExp(W + num)), mc = body.match(new RegExp('Net\\s+Comparative\\s+(Profit|Loss)\\w*' + num, 'i')) || body.match(new RegExp(W + '\\s+[^\\d:]*المقارن[ةه]' + num));
      // the period is the last range before each figure: some notices quote another period earlier in the text
      const np = val(mn), cp = val(mc), p1 = mn && per.filter(x => x.index < mn.index).pop(), p2 = mn && mc && per.filter(x => x.index > mn.index && x.index < mc.index).pop();
      const o = { sym: sy && sy[1], pub: pd && iso(pd[1]), start: p1 && iso(p1[1]), end: p1 && iso(p1[2]), cstart: p2 && iso(p2[1]), cend: p2 && iso(p2[2]), np, cmp: cp, cons: !/Standalone|Un-?consolidated|Non-?consolidated|غير المجمع|المستقل/i.test(body.split(/Net|صافي/)[0]) && /consolidated|المجمع/i.test(body) };
      const miss = [['sym', 'رمز السهم'], ['pub', 'تاريخ النشر'], ['end', 'الفترة'], ['cend', 'فترة المقارنة'], ['np', 'صافي الربح'], ['cmp', 'ربح المقارنة']].filter(([f]) => o[f] === null || o[f] === undefined || Number.isNaN(o[f])).map(x => x[1]);
      if (miss.length) bad.push({ name: (body.match(/:\s*([^\n]{2,60})/) || [])[1] || '—', miss }); else items.push(o);
    });
    return { items, bad };
  }
  // First notice per company and period (same day: consolidated wins), both profits above zero, growth ranked against strictly earlier days
  function earnEvents(list) {
    const len = x => dn(x.end) - dn(x.start) + 1, yr = (a, b) => dn(a) - dn(b) >= 364 && dn(a) - dn(b) <= 367, seen = new Set();
    const ev = list.filter(x => { const l = len(x), g = dn(x.pub) - dn(x.end); return EG.lengths.some(([a, b]) => l >= a && l <= b) && yr(x.start, x.cstart) && yr(x.end, x.cend) && g >= 1 && g <= EG.lag; })
      .sort((a, b) => a.pub.localeCompare(b.pub) || b.cons - a.cons).filter(x => { const k = x.sym + x.end; if (seen.has(k)) return false; seen.add(k); return x.np > 0 && x.cmp > 0; }).map(x => ({ ...x, g: x.np / x.cmp - 1, d: dn(x.pub) }));
    for (const e of ev) { const w = ev.filter(x => x.d < e.d && x.d >= e.d - EG.days).map(x => x.g).sort((a, b) => a - b), n = w.length; e.n = n; if (n < EG.min) { e.top = null; continue; } const p = (n - 1) * EG.top, f = Math.floor(p); e.cut = w[f] + (p - f) * ((w[f + 1] ?? w[f]) - w[f]); e.top = e.g >= e.cut; }
    return ev;
  }
  // Stocks whose first session after publication is session i. kind true: high growth (the rule); false: other growth (comparison only)
  function earnScan(st, list, i = st.dates.length - 1, kind = true, ev = null) {
    if (i < SG.look) return [];
    const hit = new Map(); for (const e of ev || earnEvents(list)) if (e.top === kind && e.pub >= st.dates[i - 1] && e.pub < st.dates[i]) hit.set(e.sym, e);
    if (!hit.size) return [];
    const rows = []; for (const s of Object.keys(st.s)) { const q = st.s[s], m = metrics(q, i); if (!m.traded || m.adv === null || m.adv < SG.minValue || m.closes70 < 60 || m.jump) continue; const b = filled(q.C, i - SG.look); if (b !== null) rows.push({ sym: s, adv: m.adv, ret: q.C[i] / b - 1, up: m.ma50 !== null && q.C[i] > m.ma50 }); }
    const md = median(rows.map(r => r.ret));
    return rows.filter(r => hit.has(r.sym) && r.up && r.ret > md).sort((a, b) => b.adv - a.adv).map(r => { const e = hit.get(r.sym); return { sym: r.sym, adv: r.adv, g: e.g, cut: e.cut, pub: e.pub }; });
  }
  const newEarn = d => ({ start: d, nt: [], a: newSurge(), b: newSurge() });
  function earnStep(st, eg, i = st.dates.length - 1, ev = earnEvents(eg.nt)) { surgeStep(st, eg.a, i, earnScan(st, null, i, true, ev)); surgeStep(st, eg.b, i, earnScan(st, null, i, false, ev)); }
  // Adds notices once. late: its decision session is already in the app, so it can only count in the ranking, never as a trade
  function addNotices(st, eg, items) {
    const key = x => [x.sym, x.pub, x.end, x.cons, x.np].join('|'), have = new Set(eg.nt.map(key)), last = st.dates[st.dates.length - 1], r = { added: 0, dup: 0, late: 0 };
    for (const x of items) { if (have.has(key(x))) { r.dup++; continue; } have.add(key(x)); const late = x.pub < last; eg.nt.push({ ...x, late }); r.added++; if (late) r.late++; }
    return r;
  }

  function size(st, bk, sym, px, stop, eq) {
    const held = bk.trades.filter(t => t.units && active(t));
    if (bk.step <= bk.pauseUntil) return { skip: 'drawdown' };
    if (held.length >= P.maxPos) return { skip: 'slots' };
    const sec = st.s[sym].sec;
    if (sec && held.filter(t => st.s[t.sym].sec === sec).length >= P.sectorMax) return { skip: 'sector' };
    const dist = ok(stop) ? Math.max(1 - stop / px, 0.02) : 0.15;
    const weight = Math.min(P.maxWeight, P.risk / (dist + 2 * P.fee)) * (bk.half ? 0.5 : 1);
    const amount = Math.min(weight * eq, bk.cash / (1 + P.fee));
    if (amount < P.minWeight * eq) return { skip: 'cash' };
    return { weight, amount, dist };
  }

  /* Add one parsed bulletin. Returns a report; throws on a date that is not newer. */
  function ingest(st, bul) {
    const last = st.dates[st.dates.length - 1];
    if (!bul.date || !(bul.date > last)) throw new Error('DATE_NOT_NEWER');
    if (bul.rows.length < 100) throw new Error('TOO_FEW_ROWS');
    const k = st.dates.length - 1, used = new Set(), rep = { date: bul.date, linked: 0, events: [], unlinked: [], other: 0, missingDays: gap(last, bul.date) };
    const syms = Object.keys(st.s), prev = {}; for (const s of syms) prev[s] = lastClose(st.s[s].R, k);
    const same = (a, b) => Math.abs(a / b - 1) < 1e-6;
    const link = new Map();
    const pass = f => { for (const r of bul.rows) if (!link.has(r) && r.cur === 'EGP') { const m = syms.filter(s => !used.has(s) && f(r, s)); if (m.length === 1) { link.set(r, m[0]); used.add(m[0]); } } };
    pass((r, s) => r.shares && r.shares === st.s[s].sh && prev[s] && same(r.ref, prev[s]));
    pass((r, s) => r.shares && r.shares === st.s[s].sh && prev[s] && r.ref / prev[s] > 0.4 && r.ref / prev[s] < 1.02);
    pass((r, s) => !r.shares && ['FAIT', 'SEIG', 'CCAP'].includes(s) && prev[s] && same(r.ref, prev[s]));
    // share count changed (bonus / split / rights): same names seen before in the same language
    pass((r, s) => r.name && st.s[s].al && st.s[s].al.includes(r.name) && prev[s] && r.ref / prev[s] > 0.05 && r.ref / prev[s] < 1.02);
    st.dates.push(bul.date);
    for (const s of syms) { const q = st.s[s]; q.C.push(null); q.H.push(null); q.L.push(null); q.V.push(0); q.R.push(null); }
    for (const r of bul.rows) {
      if (r.cur !== 'EGP') { rep.other++; continue; }
      const s = link.get(r); if (!s) { rep.unlinked.push({ name: r.name, close: r.close, value: r.value }); continue; }
      const q = st.s[s], f = r.ref / prev[s];
      if (Math.abs(f - 1) > 1e-6) { for (const a of [q.C, q.H, q.L]) for (let i = 0; i <= k; i++) if (ok(a[i])) a[i] *= f; rep.events.push({ sym: s, factor: f, sharesFrom: q.sh, sharesTo: r.shares || q.sh }); }
      q.C[k + 1] = r.close; q.H[k + 1] = r.high; q.L[k + 1] = r.low; q.V[k + 1] = r.value; q.R[k + 1] = r.close;
      if (r.shares) q.sh = r.shares;
      if (r.name) { q.al = q.al || []; if (!q.al.includes(r.name)) q.al.push(r.name); }
      rep.linked++;
    }
    const cut = st.dates.length - P.keep;
    if (cut > 0) { st.dates.splice(0, cut); for (const s of syms) for (const a of ['C', 'H', 'L', 'V', 'R']) st.s[s][a].splice(0, cut); }
    return rep;
  }
  function gap(a, b) { // Sunday-to-Thursday dates strictly between two sessions
    const o = []; for (let t = Date.parse(a) + 864e5; t < Date.parse(b); t += 864e5) { const w = new Date(t).getUTCDay(); if (w !== 5 && w !== 6) o.push(new Date(t).toISOString().slice(0, 10)); } return o;
  }
  return { P, net, scan, step, newBook, equity, ingest, metrics, channel, size, active, gap, lastClose, market, clustered, gate, GO, SG, surgeScan, surgeStep, surgeStats, newSurge, EG, parseNotices, earnEvents, earnScan, earnStep, newEarn, addNotices };
});
