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
    t.st = 'closed'; t.exit = st.dates[i]; t.why = why; t.gross = gross; t.net = net(gross);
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
  return { P, net, scan, step, newBook, equity, ingest, metrics, channel, size, active, gap, lastClose };
});
