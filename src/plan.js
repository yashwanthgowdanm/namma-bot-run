/** Looks a few seconds ahead and answers one question: is there still a way through?
 *  Used by the world to keep the road fair, by the autopilot, and by the tests. */
const LANE = 2.4, DT = .06, SWITCH = 5;          // a lane change takes about .3 s including the thought
const dirOf = (o) => Math.sign(o.v0 ?? o.v ?? 0);

/** Where blocker o will be t seconds from now, and which lanes it can touch. */
function at(W, o, t, stop) {
  let s = o.s, x = o.x, x2 = null; if (o.v) { const d = dirOf(o), u1 = Math.abs(o.v0 ?? o.v), u0 = o.sp ?? u1, k = Math.abs(u0 - u1) / (u0 > u1 ? 16 : 5) || 1e-6; s -= d * (u1 * t + (u0 - u1) * (t < k ? t - t * t / (2 * k) : k / 2)); s = d > 0 ? Math.max(s, stop) : Math.min(s, stop); }
  if (o.turn !== undefined) x2 = o.to * LANE; if (o.sw) x = W.sway(o, t); if (o.pull) x = o.pull.side * LANE; if (o.tv) s = o.s + o.tv * t; return [s, x, x2];
}
export function blockers(g, s, v, T) {
  const out = []; for (const o of g.obs) { if (o.fly || o.away || o.jog || o.shy) continue; const far = s + v * T + 30; if (o.s - (o.d || 1) > far || o.s + (o.d || 1) < s - 6) continue; if (o.t === 'block' || (o.t === 'gate' && !o.open) || (o.fall && o.t === 'none') || o.t === 'pit') out.push(o); } return out;
}
/** Drivers stop behind whatever stands in their own lane. */
function stopAt(g, o) { if (!o.v) return 0; const d = dirOf(o); let e = d > 0 ? -1e9 : 1e9; for (const q of g.obs) if (q !== o && !q.v && !q.fly && q.t !== 'none' && q.t !== 'wall' && q.t !== 'rail' && (q.t === 'pit' || Math.abs(q.x - o.x) < 1.5) && (d > 0 ? q.s < o.s : q.s > o.s)) e = d > 0 ? Math.max(e, q.s + q.d + o.d + 1) : Math.min(e, q.s - q.d - o.d - 1); return d > 0 ? Math.min(e, o.s) : Math.max(e, o.s); }
/** Can a runner in this lane at distance s, doing v, get through the next T seconds? Returns the lanes to take, or what closed the road. */
export function plan(W, g, s, lane, v, T = 3.4, room = .3, ease = 0) {   // ease: extra seconds of gap wanted at each end, for things that are still a second away
  const B = blockers(g, s, v, T), S = B.map((o) => stopAt(g, o)), n = Math.ceil(T / DT), free = [], hit = [];
  for (let i = 0; i <= n; i++) {
    const t = i * DT, q = s + v * t, rm = room + ease * v * Math.min(1, Math.max(0, (t - .7) / .6)), f = [true, true, true], h = [];
    if (q < g.L - 2) for (let b = 0; b < B.length; b++) { const o = B[b];
      if (o.t === 'pit') { if (Math.abs(o.s - q) < o.d + .3) for (let l = 0; l < 3; l++) if (!g.obs.some((r) => (r.t === 'rail' && r.lane === l - 1 || r.t === 'wall' && r.side === l - 1) && Math.abs(r.s - o.s) < 3)) f[l] = false; continue; }
      const [os, x, x2] = at(W, o, t, S[b]); if (Math.abs(os - q) > o.d + .26 + rm) continue; const w = (o.ani ? 1.15 : o.hw || 1) + .3;
      for (let l = 0; l < 3; l++) if (Math.abs((l - 1) * LANE - x) < w || (x2 !== null && Math.abs((l - 1) * LANE - x2) < w)) { f[l] = false; h.push(o); }
    }
    free.push(f); hit.push(h);
  }
  // which lanes can be reached at each moment; from[] remembers the way
  const R = [[false, false, false]], from = [[-1, -1, -1]]; R[0][lane + 1] = true; let last = 0;
  for (let i = 1; i <= n; i++) {
    const r = [false, false, false], w = [-1, -1, -1];
    for (let l = 0; l < 3; l++) { if (!free[i][l]) continue; if (R[i - 1][l]) { r[l] = true; w[l] = l; continue; } if (i >= SWITCH) for (const m of [l - 1, l + 1]) if (m >= 0 && m < 3 && R[i - SWITCH][m]) { let ok = true; for (let k = i - SWITCH + 1; k <= i && ok; k++) ok = free[k][l] && (k > i - 2 || free[k][m]); if (ok) { r[l] = true; w[l] = m; break; } } }
    R.push(r); from.push(w); if (!r[0] && !r[1] && !r[2]) return { ok: false, t: i * DT, by: [...new Set(hit.slice(Math.max(0, i - 2), i + SWITCH + 1).flat())], near: last };
    last = i;
  }
  // walk back from the lane closest to the middle of the open road
  let l = [1, 0, 2].map((k) => [k, R[n][k] ? 0 : 9]).sort((a, b) => a[1] - b[1])[0][0]; if (R[n][lane + 1]) l = lane + 1; const path = Array(n + 1); let i = n; while (i > 0) { path[i] = l; const m = from[i][l]; if (m !== l) { for (let k = 1; k < SWITCH && i - k > 0; k++) path[i - k] = l; i -= SWITCH; l = m; } else i--; } path[0] = lane + 1;
  return { ok: true, path: path.map((k) => (k ?? 1) - 1) };
}
/** Keep the road fair. If traffic is about to close every lane, a driver waits, pulls away or gets a move on, as drivers do. */
export function fair(W, g, s, lane, v) {
  const T = Math.min(3.6, Math.max(1.5, 78 / v)); const E = .22; let p = plan(W, g, s, lane, v, T, .3, E), n = 0; if (p.ok) return 0; const log = W.fairLog || (W.fairLog = { n: 0, fix: 0, gone: 0, stuck: 0 }); log.n++;
  while (!p.ok && n++ < 4) {
    const D = (o) => o.s - s, c = p.by.filter((o) => o.t === 'block' && D(o) > 9).sort((a, b) => (b.v ? 1 : 0) - (a.v ? 1 : 0) || D(b) - D(a)); let done = false;
    for (const o of c) {
      const was = [o.v, o.v0, o.sp, o.cut, o.kind], tries = [];
      if (o.v && !o.roll) tries.push(...(dirOf(o) > 0 ? [0.02, Math.abs(o.v0 ?? o.v) * 1.7] : [-(v * .8), -(v * 1.05)])); else if (!o.v && o.veh && Math.cos(o.ry) < -.9 && !o.pull && !o.sw) tries.push(-(v * .55), -(v * .85));
      for (const q of tries) { o.v = q; o.v0 = q; o.sp = was[2] ?? Math.abs(was[1] ?? was[0] ?? 0); o.cut = 0; const r = plan(W, g, s, lane, v, T, .3, E); if (r.ok || (r.t ?? 0) > (p.t ?? 0) + .4) { p = r; done = true; o.eased = 1; log.fix++; break; } [o.v, o.v0, o.sp, o.cut, o.kind] = was; }
      if (done) break;
    }
    if (!done) { const o = c.filter((q) => D(q) > 40 && !q.pull && !q.tv).sort((a, b) => D(b) - D(a))[0]; if (!o) { log.stuck++; W.fairDbg?.push(`${g.zone} s${s | 0} lane${lane} t${p.t.toFixed(2)} ` + p.by.map((q) => `${q.name}@${(D(q)).toFixed(0)} l${q.lane} v${(+(q.sp ?? q.v ?? 0)).toFixed(1)}${q.turn !== undefined ? 'T' : ''}`).join(', ')); return p; } W.delOb(o); g.obs.splice(g.obs.indexOf(o), 1); log.gone++; p = plan(W, g, s, lane, v, T, .3, E); }
  }
  return p;
}
