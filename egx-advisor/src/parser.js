/* Reads the stock tables of the EGX daily bulletin (DiscDoc_ID1022, Arabic or English) from pdf.js text items. */
(function (root, factory) { if (typeof module === 'object' && module.exports) module.exports = factory(); else root.Bulletin = factory(); })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const isNum = s => /^-?[\d,]*\.?\d+$/.test(s), num = s => parseFloat(s.replace(/,/g, '')), isPct = s => /^-?[\d.]+%$/.test(s);
  // columns counted outward from the currency cell
  const ENG = { ref: 0, high: 1, low: 2, close: 5, chg: 6, value: 7, pct: 8, vol: 9, shares: 11 }, ARB = { ref: 0, high: 1, low: 2, close: 3, chg: 4, value: 5, pct: 6, vol: 7, shares: 8 };
  function lines(items) {
    const t = []; for (const it of items) { const s = it.str.trim(); if (!s) continue; const parts = s.split(/\s+/), w = (it.width || 0) / parts.length; parts.forEach((p, i) => t.push({ s: p, x: it.transform[4] + i * w, y: it.transform[5] })); }
    t.sort((a, b) => b.y - a.y); const out = [];
    for (const k of t) { const l = out[out.length - 1]; if (l && Math.abs(l.y - k.y) <= 1.6) l.t.push(k); else out.push({ y: k.y, t: [k] }); }
    for (const l of out) l.t.sort((a, b) => a.x - b.x); return out;
  }
  function read(tokens, map) {
    if (tokens.length <= map.vol || !isPct(tokens[map.pct] || '')) return null;
    for (const k of ['ref', 'high', 'low', 'close', 'chg', 'value', 'vol']) if (!isNum(tokens[map[k]] || '')) return null;
    const r = {}; for (const k in map) if (k !== 'pct') r[k] = isNum(tokens[map[k]] || '') ? num(tokens[map[k]]) : null;
    if (!(r.ref > 0 && r.close > 0 && r.vol > 0 && r.high >= r.low)) return null;
    if (Math.abs((r.close / r.ref - 1) * 100 - r.chg) > 0.021) return null;            // printed change must match
    if (r.value / r.vol < r.low * 0.5 || r.value / r.vol > r.high * 1.5) return null;    // average price must be plausible
    if (r.shares !== null && r.shares < 1e5) r.shares = null; return r;
  }
  function page(items) {
    const ls = lines(items), rows = [];
    ls.forEach(l => {
      const a = l.t.findIndex(k => k.s === 'EGP' || k.s === 'USD'); if (a < 0) return;
      const all = l.t.map(k => k.s); let r = null, eng = false;
      for (let i = 0; i < all.length && !r; i++) if (all[i] === 'EGP' || all[i] === 'USD') {
        r = read(all.slice(i + 1), ENG); if (r) eng = true; else r = read(all.slice(0, i).reverse(), ARB);
        if (r) { r.cur = all[i]; r.ax = l.t[i].x; }
      }
      if (!r) return;
      const side = k => eng ? k.x < r.ax : k.x > r.ax;
      const near = ls.filter(m => Math.abs(m.y - l.y) <= 3.2).flatMap(m => m.t).filter(k => side(k) && !isNum(k.s));
      r.name = near.sort((p, q) => eng ? p.x - q.x : q.x - p.x).map(k => k.s.normalize('NFKC')).join(' ').trim(); delete r.ax; rows.push(r);
    });
    return rows;
  }
  async function parse(pdfjs, data) {
    const doc = await pdfjs.getDocument({ data, verbosity: 0, isEvalSupported: false }).promise; let date = null; const rows = [], seen = new Set();
    for (let p = 1; p <= Math.min(doc.numPages, 34); p++) {
      const items = (await (await doc.getPage(p)).getTextContent()).items;
      if (p === 1) { const m = items.map(i => i.str).join(' ').match(/(\d{2})\/(\d{2})\/(\d{4})/); if (m) date = `${m[3]}-${m[2]}-${m[1]}`; }
      for (const r of page(items)) { const k = [r.cur, r.ref, r.close, r.vol, r.value].join('|'); if (!seen.has(k)) { seen.add(k); rows.push(r); } }
    }
    return { date, rows, pages: doc.numPages };
  }
  return { parse, page };
});
