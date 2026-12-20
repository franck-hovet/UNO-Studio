/* UNO Studio Web — tracé des liaisons.
 * Port de _v29_route, _v291_smooth_path, _v30_free_route, _v29_poly_to_path,
 * _v31_wire_update_path de V33_main.py. Les rectangles sont {l,t,r,b}.
 */
(function (root) {
  'use strict';
  const P = (x, y) => ({ x, y });

  function segHitsRect(p, q, R) { // _v29_seg_hits (boîte englobante)
    const l = Math.min(p.x, q.x), r = Math.max(p.x, q.x), t = Math.min(p.y, q.y), b = Math.max(p.y, q.y);
    return l < R.r && r > R.l && t < R.b && b > R.t;
  }
  function segHitsLB(p, q, R) { // _v30_seg_hits (Liang-Barsky)
    const x0 = p.x, y0 = p.y, dx = q.x - p.x, dy = q.y - p.y; let t0 = 0, t1 = 1;
    const tests = [[-dx, x0 - R.l], [dx, R.r - x0], [-dy, y0 - R.t], [dy, R.b - y0]];
    for (const [pp, qq] of tests) {
      if (Math.abs(pp) < 1e-9) { if (qq < 0) return false; }
      else {
        const t = qq / pp;
        if (pp < 0) { if (t > t1) return false; if (t > t0) t0 = t; }
        else { if (t < t0) return false; if (t < t1) t1 = t; }
      }
    }
    return t1 - t0 > 1e-6;
  }
  const adj = (R, a, b, c, d) => ({ l: R.l + a, t: R.t + b, r: R.r + c, b: R.b + d });

  // nodeRects : [{node, R}] avec marge 12 (+ extension de 34 vers le haut pour RÉPÉTER)
  function nodeRects(nodes, margin = 12) {
    return nodes.map((n) => {
      let R = { l: n.x, t: n.y, r: n.x + n.w, b: n.y + n.h };
      if (n.kind === 'repeat') R = adj(R, 0, -34, 0, 0);
      return { node: n, R: adj(R, -margin, -margin, margin, margin) };
    });
  }

  function polyToPath(pts, radius = 16) { // _v29_poly_to_path -> chaîne SVG
    let clean = [];
    for (const p of pts) if (!clean.length || Math.abs(p.x - clean[clean.length - 1].x) > 0.01 || Math.abs(p.y - clean[clean.length - 1].y) > 0.01) clean.push(P(p.x, p.y));
    const q = [];
    for (const p of clean) {
      while (q.length >= 2) {
        const a = q[q.length - 2], b = q[q.length - 1];
        if (Math.abs((b.x - a.x) * (p.y - b.y) - (b.y - a.y) * (p.x - b.x)) < 0.01) q.pop(); else break;
      }
      q.push(p);
    }
    let d = `M${q[0].x} ${q[0].y}`;
    for (let i = 1; i < q.length - 1; i++) {
      const prev = q[i - 1], cur = q[i], nxt = q[i + 1];
      const d1 = Math.hypot(prev.x - cur.x, prev.y - cur.y), d2 = Math.hypot(nxt.x - cur.x, nxt.y - cur.y);
      const rr = Math.min(radius, d1 / 2, d2 / 2);
      if (rr < 0.5) { d += ` L${cur.x} ${cur.y}`; continue; }
      d += ` L${cur.x + (prev.x - cur.x) / d1 * rr} ${cur.y + (prev.y - cur.y) / d1 * rr}`;
      d += ` Q${cur.x} ${cur.y} ${cur.x + (nxt.x - cur.x) / d2 * rr} ${cur.y + (nxt.y - cur.y) / d2 * rr}`;
    }
    const last = q[q.length - 1]; d += ` L${last.x} ${last.y}`;
    return d;
  }

  function smoothPath(a, b, aDown, rects) { // _v291_smooth_path
    const dx = Math.max(50, Math.abs(b.x - a.x) * 0.45);
    let c1;
    if (aDown) { const dy = Math.max(40, Math.abs(b.y - a.y) * 0.45); c1 = P(a.x, a.y + dy); } else c1 = P(a.x + dx, a.y);
    const c2 = P(b.x - dx, b.y);
    const tight = rects.map((o) => adj(o.R, 8, 8, -8, -8));
    for (let k = 1; k < 40; k++) {
      const t = k / 40, u = 1 - t;
      const x = u * u * u * a.x + 3 * u * u * t * c1.x + 3 * u * t * t * c2.x + t * t * t * b.x;
      const y = u * u * u * a.y + 3 * u * u * t * c1.y + 3 * u * t * t * c2.y + t * t * t * b.y;
      for (const R of tight) if (x >= R.l && x <= R.r && y >= R.t && y <= R.b) return null;
    }
    return `M${a.x} ${a.y} C${c1.x} ${c1.y} ${c2.x} ${c2.y} ${b.x} ${b.y}`;
  }

  function route(aPt, aDown, bPt, nodeA, nodeB, rects, used) { // _v29_route
    const stub = 26;
    const P1 = aDown ? P(aPt.x, aPt.y + stub) : P(aPt.x + stub, aPt.y);
    const Pe = P(bPt.x - stub, bPt.y);
    const allR = rects.map((o) => o.R);
    const ra = rects.filter((o) => o.node !== nodeA).map((o) => o.R);
    const rb = rects.filter((o) => o.node !== nodeB).map((o) => o.R);
    const xlo = Math.min(P1.x, Pe.x) - 40, xhi = Math.max(P1.x, Pe.x) + 40;
    const inSpan = allR.filter((R) => R.r > xlo && R.l < xhi);
    let cands = [];
    if (!aDown && Pe.x >= P1.x + 12) {
      const mid = (P1.x + Pe.x) / 2; const xs = [mid]; let k = 1;
      while (mid - k * 10 >= P1.x + 6 || mid + k * 10 <= Pe.x - 6) {
        if (mid - k * 10 >= P1.x + 6) xs.push(mid - k * 10);
        if (mid + k * 10 <= Pe.x - 6) xs.push(mid + k * 10);
        k++; if (k > 40) break;
      }
      for (const x of xs) {
        const pts = [aPt, P1, P(x, P1.y), P(x, Pe.y), Pe, bPt];
        cands.push([Math.abs(Pe.x - P1.x) + Math.abs(Pe.y - P1.y) + Math.abs(x - mid) * 0.05 + 70, pts]);
      }
    }
    const top = Math.min(...inSpan.map((R) => R.t), P1.y, Pe.y) - 8;
    const bottom = Math.max(...inSpan.map((R) => R.b), P1.y, Pe.y) + 8;
    const yl = []; const midY = (P1.y + Pe.y) / 2; yl.push([midY, 0]);
    const [y0, y1] = P1.y <= Pe.y ? [P1.y, Pe.y] : [Pe.y, P1.y];
    for (let yy = y0; yy <= y1 + 0.1; yy += 8) yl.push([yy, Math.abs(yy - midY) * 0.05 + 1]);
    for (let k = 0; k < 10; k++) { yl.push([top - k * 10, 25 + k * 2]); yl.push([bottom + k * 10, 90 + k * 2]); }
    for (const [y, pen] of yl) {
      const pts = [aPt, P1, P(P1.x, y), P(Pe.x, y), Pe, bPt];
      cands.push([Math.abs(P1.y - y) + Math.abs(Pe.y - y) + Math.abs(Pe.x - P1.x) + 140 + pen, pts]);
    }
    function evaluate(cs) {
      cs.sort((u, v) => u[0] - v[0]);
      let best = null, bestTotal = 1e18;
      for (const [base, pts] of cs) {
        if (base >= bestTotal) break;
        let ok = true;
        for (let i = 0; i < pts.length - 1; i++) {
          const rs = i === 0 ? ra : (i === pts.length - 2 ? rb : allR);
          if (rs.some((R) => segHitsRect(pts[i], pts[i + 1], R))) { ok = false; break; }
        }
        if (!ok) continue;
        let pen = 0;
        for (let i = 0; i < pts.length - 1; i++) {
          const p = pts[i], q = pts[i + 1]; let o, c, lo, hi;
          if (Math.abs(p.y - q.y) < 0.01) { o = 'h'; c = p.y; lo = Math.min(p.x, q.x); hi = Math.max(p.x, q.x); }
          else if (Math.abs(p.x - q.x) < 0.01) { o = 'v'; c = p.x; lo = Math.min(p.y, q.y); hi = Math.max(p.y, q.y); }
          else continue;
          for (const [uo, uc, ulo, uhi] of used) if (uo === o && Math.abs(uc - c) < 7 && Math.min(hi, uhi) - Math.max(lo, ulo) > 3) pen += 500;
        }
        const total = base + pen;
        if (total < bestTotal) { bestTotal = total; best = pts; if (pen === 0) break; }
      }
      return best;
    }
    let best = evaluate(cands);
    if (best === null) {
      const c2 = [];
      const ys = []; for (let k = 0; k < 14; k++) ys.push(P1.y + 8 * k); for (let k = 1; k < 7; k++) ys.push(P1.y - 8 * k);
      for (const yy of ys) for (let k = 0; k < 48; k++) {
        const x2 = Pe.x - 12 - 10 * k;
        const pts = [aPt, P1, P(P1.x, yy), P(x2, yy), P(x2, Pe.y), Pe, bPt];
        c2.push([Math.abs(P1.y - yy) + Math.abs(x2 - P1.x) + Math.abs(yy - Pe.y) + Math.abs(Pe.x - x2) + 260, pts]);
      }
      best = evaluate(c2);
    }
    return best;
  }

  function registerUsed(pts, used) {
    for (let i = 0; i < pts.length - 1; i++) {
      const p = pts[i], q = pts[i + 1];
      if (Math.abs(p.y - q.y) < 0.01) used.push(['h', p.y, Math.min(p.x, q.x), Math.max(p.x, q.x)]);
      else if (Math.abs(p.x - q.x) < 0.01) used.push(['v', p.x, Math.min(p.y, q.y), Math.max(p.y, q.y)]);
    }
  }

  function freeRoute(a, aDown, b, nodeA, nodeB, rects) { // _v30_free_route
    const ra = rects.filter((o) => o.node !== nodeA).map((o) => o.R);
    const rb = rects.filter((o) => o.node !== nodeB).map((o) => o.R);
    const rab = rects.filter((o) => o.node !== nodeA && o.node !== nodeB).map((o) => o.R);
    const allr = rects.map((o) => o.R);
    const ok = (pts) => {
      for (let i = 0; i < pts.length - 1; i++) {
        const rs = pts.length === 2 ? rab : (i === 0 ? ra : (i === pts.length - 2 ? rb : allr));
        for (const R of rs) if (segHitsLB(pts[i], pts[i + 1], R)) return false;
      }
      return true;
    };
    const dx = b.x - a.x, dy = b.y - a.y; let pts;
    if (aDown) {
      if (dy >= 24 && dx >= 30) { pts = [a, P(a.x, b.y), b]; if (ok(pts)) return pts; }
      if (dx >= 70) { pts = [a, P(a.x, a.y + 24), P(b.x - 30, b.y), b]; if (ok(pts)) return pts; }
      return null;
    }
    if (dx >= 30 && Math.abs(dy) < 2) { pts = [a, b]; if (ok(pts)) return pts; }
    if (dx >= 60) for (const s of [36, 24, 48, 64, 84, 110, 140, 180]) {
      const cx = b.x - s; if (cx < a.x + 14) continue;
      pts = [a, P(cx, b.y), b]; if (ok(pts)) return pts;
    }
    if (dx >= 70) { pts = [a, P(a.x + 26, a.y), P(b.x - 26, b.y), b]; if (ok(pts)) return pts; }
    return null;
  }

  const WIRE_DEFAULT = { color: null, width: 3.0, radius: 18.0, mode: 'auto', dash: 'solid', arrow: false };

  // Renvoie {d, endPt, prevPt} : chaîne SVG du tracé (d'après _v31_wire_update_path)
  function wirePath(wire, rects, used) {
    const st = Object.assign({}, WIRE_DEFAULT, wire.style || {});
    const a = wire.fromPos, b = wire.toPos, aDown = wire.branch === 'oui' || wire.branch === 'non';
    if (st.mode === 'curve' || st.mode === 'straight') {
      if (st.mode === 'curve') { const dx = Math.max(60, Math.abs(b.x - a.x) * 0.45); return `M${a.x} ${a.y} C${a.x + dx} ${a.y} ${b.x - dx} ${b.y} ${b.x} ${b.y}`; }
      return `M${a.x} ${a.y} L${b.x} ${b.y}`;
    }
    let pts = null, smooth = null;
    try {
      pts = freeRoute(a, aDown, b, wire.from, wire.to, rects);
      if (pts === null && rects.length) pts = route(a, aDown, b, wire.from, wire.to, rects, used);
      if (pts === null && rects.length) smooth = smoothPath(a, b, aDown, rects);
    } catch (e) { pts = null; smooth = null; }
    if (smooth !== null) return smooth;
    if (pts) { registerUsed(pts, used); return polyToPath(pts, Number(st.radius)); }
    const dx = Math.max(60, Math.abs(b.x - a.x) * 0.45);
    return `M${a.x} ${a.y} C${a.x + dx} ${a.y} ${b.x - dx} ${b.y} ${b.x} ${b.y}`;
  }

  root.UnoWires = { wirePath, nodeRects, polyToPath, WIRE_DEFAULT };
  if (typeof module !== 'undefined') module.exports = root.UnoWires;
})(typeof window !== 'undefined' ? window : globalThis);
