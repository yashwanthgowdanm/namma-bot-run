/** Living streets: people who walk along the footpath, stop at stalls, stand and talk, and cross the road well ahead of the runner. Nobody here can be hit. */
import { isRoad, stretch } from './areas.js';
const CH = 20, H = Math.PI / 2, STEP = 4.6;   // STEP: how far through a stride one metre takes a walker
const SHOP = /(stall|cart|^fl_nuts)$/, FREE = /^(g_|butterfly|rangoli|arbour|fl_diyas|sgn_|glow)/;
const wide = (n) => SHOP.test(n) ? 1.15 : /^busstop/.test(n) ? 1.7 : /^(bench|hedge|flowers|fl_dolls|fence|sidescreen)/.test(n) ? 1.05 : /^(lamp|oldlamp|pole|traffic|ho\d|fl_flag|bin)/.test(n) ? .32 : /^ppl/.test(n) ? .5 : .55;
const LONG = new Set(['ppl1', 'ppl2', 'ppl5', 'ppl6']);   // sarees and lungis: short steps
const gait = (h, ph) => (LONG.has(h.name) ? .011 : .001) + (ph % 6.283) * .001;
const luck = (k) => { const v = Math.abs(Math.sin(k * 91.17) * 43758.5453); return v - Math.floor(v); };
export const Street = {
  /** Is a strip of footpath clear between two points? */
  strip(g, sd, x, a, b, me) {
    for (let c = Math.floor((a - 2) / CH); c <= Math.floor((b + 2) / CH); c++) for (const h of g.chunks.get(c) || []) {
      if (h.dead || h === me || Math.sign(h.x) !== sd || Math.abs(h.x) > 9.5 || Math.abs(h.x) < 4.3 || h.y > 2.2 || FREE.test(h.name)) continue;
      if (h.wk) { if (Math.abs(h.wk.x - x) < .7 && h.wk.b > a && h.wk.a < b) return false; continue; }
      if (h.s > a - 1 && h.s < b + 1 && Math.abs(Math.abs(h.x) - x) < wide(h.name) + .28) return false; }
    return true;
  },
  /** Decide, once for each piece of street, who walks, who shops and who has met a friend. */
  wake(g, c, l, face) {
    l.wk = 1; if (g.zone === 'metro' || g.zone === 'tube' || g.zone === 'gully' || stretch(g, c) || c < -1) return; const lite = this.gfx.Q.view < .75;
    for (const h of [...l]) {
      if (h.dead) continue; const r = luck(h.s + h.x * 3.1), sd = Math.sign(h.x), ax = Math.abs(h.x);
      if (SHOP.test(h.name) && ax < 7.8 && ax > 5 && !lite && r < .72) { const n = r < .3 ? 2 : 1; for (let k = 0; k < n; k++) { const s = h.s + (n > 1 ? (k ? .5 : -.55) : (r - .5) * .6), x = Math.max(4.5, ax - 1.25); const q = this.add(l, g, 'ppl' + (1 + Math.floor(luck(h.s + k * 7 + ax) * 14)), sd * x, h.y, s, sd * H + (k ? .25 : -.2), .96 + r * .08); if (q) q.shop = 1; } continue; }
      if (!h.name.startsWith('ppl') || h.y > .6 || ax < 4.3 || ax > 8.8 || h.shop) continue;
      if (r < .56) {   // a walker, on whichever part of the footpath is clear
        const u = luck(h.s * 3.3 + 5), top = (face[sd > 0 ? 0 : 1] || 8.6) - .65;
        find: for (const len of [11 + u * 9, 7.5, 5]) for (const f of [u, .1, .9]) { const a = Math.max(h.s - len * f, 4), b = a + len; if (b > g.L - 26) continue; for (const x of [ax, 4.85, 5.35, 5.9, 6.5, 7.1]) if (x <= top && x > (g.P?.ramp && a < g.P.ramp.e && b > g.P.ramp.s ? 5.2 : 4.6) && this.strip(g, sd, x, a, b, h)) { const d = r < .28 ? 1 : -1; h.wk = { x, a, b, d, v: 1.05 + u * .45, ph: u * 6.28, t: 1 }; h.x = sd * x; h.ry = d > 0 ? Math.PI : 0; (g.walk ||= []).push(h); break find; } }
      } else if (r > .8 && !lite && this.strip(g, sd, ax, h.s + .5, h.s + 1.1, h)) { const q = this.add(l, g, 'ppl' + (1 + Math.floor(luck(h.s + 2) * 14)), h.x, h.y, h.s + .82, .12, .95 + luck(h.s) * .1); h.ry = Math.PI - .15; h.shop = 2; if (q) q.shop = 2; }
    }
  },
  /** Move everyone on foot. People close to the runner are drawn by crowd(), which adds their glance and their leap. */
  stroll(g, s, dt, face) {
    for (const [c, l] of g.chunks) if (!l.wk && g.next > c + 1 && c >= 0 && c < g.n) this.wake(g, c, l, face);
    const W = g.walk || []; for (let i = W.length - 1; i >= 0; i--) { const h = W[i]; if (h.dead) { W.splice(i, 1); continue; } const d = h.s - s, w = h.wk; if (h.leap || d > 110 || d < -14) { if (h.leap) h.fl = 0; continue; }
      if (w.t < 1) { w.t = Math.min(1, w.t + dt / .7); h.fl = gait(h, w.ph); const k = w.t * w.t * (3 - 2 * w.t); h.ry = (w.d > 0 ? 0 : -Math.PI) + Math.PI * k * 1; if (w.t >= 1) h.ry = w.d > 0 ? Math.PI : 0; }
      else { h.s += w.d * w.v * dt; if ((w.d > 0 && h.s > w.b) || (w.d < 0 && h.s < w.a)) { w.d = -w.d; w.t = 0; } } w.ph += w.v * dt * STEP; h.fl = gait(h, w.ph); if (d > 22 || d < -14) this.move(h, g, h.x, h.y, h.s, h.ry, h.sc); }
    this.crossing(g, s, dt);
  },
  /** Something has come into the way since they set out: wait for it to pass if it is moving, walk around it if it stands. */
  mind(g, C, dt) {
    const h = C.h, way = Math.sign(C.to - h.x); let go = 1; for (const o of g.obs) { if (o.t === 'none' || o.fly || !o.h) continue; const w = (o.hw || .9) + .45, d = (o.d || 1) + .45, ds = h.s - o.s, dx = (o.x - h.x) * way, v = Math.abs(o.v || 0) + Math.abs(o.tv || 0); if (Math.abs(ds) > d + v * 1.1 || dx < -w || dx > w + .5) continue;
      if (Math.abs(dx) < w && Math.abs(ds) < d || !v) { h.s += (ds < 0 ? -1 : 1) * 4 * dt; if (dx > 0 && Math.abs(ds) < d) go = 0; } else if (dx > w - .1) go = 0; else C.v = 6.5; }
    return go;
  },
  /** Now and then a few people cross, far enough ahead to be on the other side long before the runner is there. If time gets short they hurry. */
  crossing(g, s, dt) {
    const v0 = Math.max(8, this.speed || 12); for (const C of g.cross || []) { if (C.done) continue; const left = Math.abs(C.to - C.h.x), time = (C.h.s - s - 9) / v0; C.v += (Math.min(6.5, Math.max(2.3, left / Math.max(.25, time - .6))) - C.v) * Math.min(1, dt * 5); C.wait -= dt; if (C.wait > 0) continue; const go = C.held > 1.8 || C.h.s - s < 36 ? 1 : this.mind(g, C, dt); if (!go) C.held = (C.held || 0) + dt;
      C.h.x += Math.sign(C.to - C.h.x) * Math.min(left, C.v * dt) * go; C.ph += C.v * dt * STEP * .8; C.h.fl = gait(C.h, C.ph); C.h.y = Math.abs(C.h.x) > 4.3 ? .15 : .02; if (left < .02) { C.done = 1; C.h.fl = 0; C.h.cr = 0; C.h.ry = -Math.sign(C.h.x) * H; } this.move(C.h, g, C.h.x, C.h.y, C.h.s, C.h.ry, C.h.sc); }
    if ((g.crossT = (g.crossT ?? 3) - dt) > 0 || v0 < 9 || isRoad(g.zone) || g.zone === 'metro' || g.zone === 'tube' || g.zone === 'hampi' || g.zone === 'gully' || this.still) return; g.crossT = .5;
    const cs = s + v0 * 4.4 + 22 + Math.random() * 14, c = Math.floor(cs / CH), l = g.chunks.get(c); if (!l || g.P?.ramp && cs > g.P.ramp.s - 4 && cs < g.P.ramp.e + 4 || cs > g.L - 36 || cs > s + this.view * .9 || stretch(g, c)) return;
    for (const o of g.obs) { if (o.t === 'none' || o.fly) continue; const m = Math.abs(o.v || 0) * 7.5 + (o.v ? 4 : 0) + (o.tv || 0) * 6; if (o.s + (o.d || 1) + m > cs - 3.5 && o.s - (o.d || 1) - m < cs + 3.5) return; }
    const sd = Math.random() < .5 ? 1 : -1; if (!this.strip(g, sd, 4.85, cs - 1.6, cs + 1.6) || !this.strip(g, -sd, 4.85, cs - 1.6, cs + 1.6)) return;
    const n = 1 + Math.floor(Math.random() * 3); for (let k = 0; k < n; k++) { const h = this.add(l, g, 'ppl' + (1 + Math.floor(Math.random() * 14)), sd * 4.85, .15, cs + (k - (n - 1) / 2) * 1.05, -sd * H, .95 + Math.random() * .1); if (h) { h.cr = 1; (g.cross ||= []).push({ h, to: -sd * (4.75 + Math.random() * .4), v: 2.3, ph: Math.random() * 6, wait: k * .28 }); } }
    g.crossT = 6 + Math.random() * 7;
  },
};
