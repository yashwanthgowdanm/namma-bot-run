/** Bengaluru Traffic: an endless jam at the city's five famous spots. The runner hops from roof to roof while the lanes stop and go, slides under what hangs over the road and jumps what is tied to the roofs.
 *  Every lane can be run from end to end on its own, whatever the others do, so there is always a way through. The lanes creep forward with the runner's own progress, so what will be under a beam when you get there is known when the road is laid. */
import { save, store } from './save.js';
const LANE = 2.4, STEP = 2, GRAV = 33, JUMP = 11.6, CLIMB = .72, LEDGE = 1.25, GRAB = .32, CLOSE = 1.3;   // CLOSE: bumper to bumper, a gap you run across
/** The five spots in a ring along real roads: the Outer Ring Road, Ballari Road, the old city and Hosur Road. */
export const SPOTS = ['silk', 'bell', 'hebbal', 'majestic', 'market'], LIVES = 5;
/** Three goals for each spot: [what is counted in one pass through it, how many, words]. The first is the same everywhere, because it also wins back a life. */
const CLEAN = ['clean', 1, 'Get through without a fall'];
export const JAMGOALS = { silk: [CLEAN, ['coins', 60, 'Collect 60 Gold Coins'], ['roofs', 40, 'Cross 40 Roofs']], bell: [CLEAN, ['under', 3, 'Slide under 3 things'], ['autos', 5, 'Land on 5 Autos']], hebbal: [CLEAN, ['bus', 8, 'Jump up on to 8 Bus Tops'], ['coins', 90, 'Collect 90 Gold Coins']], majestic: [CLEAN, ['tricks', 5, 'Land 5 Tricks in the Air'], ['roofs', 50, 'Cross 50 Roofs']], market: [CLEAN, ['under', 4, 'Slide under 4 things'], ['tricks', 8, 'Land 8 Tricks in the Air']] };
export const JAMPAY = 60, JAMTOK = 10;
export const jamGot = (z, i) => !!((save.jamG?.[z] || 0) >> i & 1), jamCount = (z) => [0, 1, 2].filter((i) => jamGot(z, i)).length;
/** Not wanted over the heads of people on roofs. */
export const NOJAM = /^(f_)?(traffic|footbridge|stringlights|fl_stars|bunting|marigoldarch|garland|arch\w*)$/;
const OVER = [['j_signal', 0], ['j_gantry', 0], ['j_beam', 0], ['j_cable', 0], ['j_branch', 0]], CARGO = ['j_bundles', 'j_ac', 'j_tanks', 'j_boxes'], TALL = ['bus', 'bus2', 'bus'];
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

export class Jam {
  constructor(G) { this.G = G; this.on = false; this.cam = 0; }
  begin() { this.on = true; this.G.gfx.fx.fade = 0; this.falls = 0; this.back_ = 0; this.at = null; this.hops = 0; this.cam = 0; this.was = null; this.i = 0; this.G.world.jam = this; }
  end() { this.on = false; this.G.world.jam = null; this.G.p && (this.G.p.vt = null); }
  /** One way on at every junction: the next spot in the ring. */
  next(z) { const k = SPOTS[(SPOTS.indexOf(z) + 1) % SPOTS.length]; return this.G.world.rnd() < .5 ? [k, null] : [null, k]; }

  // ---------------------------------------------------------------- how the lanes move
  /** How far lane l has crept when the runner is at p. */
  D(J, l, p) { const A = J.D[l + 1], q = clamp(p / STEP, 0, A.length - 1.001), i = q | 0; return A[i] + (A[i + 1] - A[i]) * (q - i); }
  /** The place in a lane that will be under point x when the runner reaches it, and the other way round. */
  S(J, l, x) { return x - this.D(J, l, x); }
  A(J, l, s) { let x = s; for (let i = 0; i < 7; i++) x = s + this.D(J, l, x); return x; }
  lay(g) {
    const W = this.G.world, R = () => W.rnd(), lv = clamp(W.lv || 0, 0, 5), n = Math.ceil(g.L / STEP) + 4, J = g.jam = { v: [[], [], []], D: [], f: [], X: [], done: [0, 0, 0], a: g.first ? 58 : 46, e: g.L - 76, batt: 70, food: 40, power: 60 };
    for (let l = 0; l < 3; l++) {   // stop, go, stop: rates in metres of traffic for each metre of runner
      const r = new Float32Array(n); let i = 0, go = R() < .5; while (i < n) { const len = (go ? 22 + R() * 34 : 12 + R() * 22) / STEP | 0, k = go ? .1 + R() * (.12 + lv * .012) : 0; for (let j = 0; j < len && i < n; j++, i++) r[i] = i * STEP > J.e - 34 ? 0 : k; go = !go; }
      const D = new Float32Array(n); let s = 0; for (let j = 0; j < n; j++) { let q = 0; for (let k = -3; k <= 3; k++) q += r[clamp(j + k, 0, n - 1)]; D[j] = s; s += q / 7 * STEP; } J.D.push(D); J.f.push(J.a + (l === 1 ? 0 : R() * 4) - 1.8);
    }
    let x = J.a + 44 + R() * 14, last = ''; while (x < J.e - 26) { const c = OVER.filter((q) => q[0] !== last), [k] = c[Math.floor(R() * c.length)]; last = k; J.X.push({ x, k }); x += Math.max(50, 84 - lv * 6 + (R() - .4) * 26); }
  }
  /** Lay the next stretch of traffic. Called while the road ahead is being built. */
  row(g) {
    const W = this.G.world, J = g.jam || (this.lay(g), g.jam), to = g.row + 24;
    for (const q of J.X) if (!q.o && q.x < to) { const o = { name: q.k, t: 'slide', over: 1, lane: 9, x: 0, s: q.x, d: q.k === 'j_beam' ? .5 : .2, b: 4.42, ht: 6.6, hw: 4, ry: 0, h: W.add(null, g, q.k, 0, 0, q.x) }; if (q.k === 'j_beam') o.s0 = q.x; g.obs.push(o); q.o = o; }
    for (const l of [0, -1, 1]) this.fill(g, J, l, to); g.row = to;
  }
  put(g, J, l, name, rear) {
    const W = this.G.world, o = W.ob(g, name, l, rear + l * .37, { v: 0, ry: Math.PI, S: 0 }); if (!o) return null; o.S = rear + o.d; o.s = o.S + this.D(J, l, this.G.p?.s || 0); o.ps = o.s; o.ry = Math.PI + (o.d < 3 ? (W.rnd() - .5) * .03 : 0); W.move(o.h, g, o.x, 0, o.s, o.ry); J.v[l + 1].push(o); o.first = J.v[l + 1].length === 1 && !J.n?.[l + 1]; (J.n ||= [0, 0, 0])[l + 1]++; J.f[l + 1] = rear + o.d * 2; return o;
  }
  len(n) { const L = this.lens ||= {}; return L[n] ||= 2 * this.G.world.halfOf(n); }
  pick(R, tall) { const r = R(); return r < .44 ? 'car' : r < .66 ? 'auto' : r < .8 || !tall ? (r < .74 ? 'tanker' : 'lorry') : TALL[Math.floor(R() * 3)]; }
  fill(g, J, l, to) {
    const W = this.G.world, R = () => W.rnd(), k = l + 1, lv = clamp(W.lv || 0, 0, 5), gmin = 1.7, gmax = 2.5 + lv * .16, gap = () => gmin + R() * (gmax - gmin);
    while (!J.done[k] && this.A(J, l, J.f[k]) < to) {
      const f = J.f[k]; if (!J.v[k].length && !J.n?.[k]) { this.put(g, J, l, 'car', f + 1.8); this.treats(g, J, l, J.v[k].at(-1)); continue; }
      if (this.A(J, l, f) > J.e) { J.done[k] = 1; break; }
      const X = J.X.find((q) => this.S(J, l, q.x) > f + 1), sx = X ? this.S(J, l, X.x) : 1e9, lo = sx - 15, hi = sx - 10.4;
      if (lo - f < 24) {   // something hangs over the road ahead: two or three buses, nose to tail, will be under it
        let seq = null; if (hi - f > gmin) for (let t = 0; t < 90 && !seq; t++) { const n = Math.floor(R() * 4), a = Array.from({ length: n }, () => this.pick(R, 1)), sum = a.reduce((s, q) => s + this.len(q), 0), m = n + 1, u0 = Math.max(lo - f, sum + m * gmin), u1 = Math.min(hi - f, sum + m * gmax); if (u0 <= u1) seq = [a, (u0 + R() * (u1 - u0) - sum) / m]; }
        const [a, d] = seq || [[], gmin]; for (const n of a) this.treats(g, J, l, this.put(g, J, l, n, J.f[k] + d)); this.convoy(g, J, l, J.f[k] + d, sx + 6.5, 0, R, sx); continue; }
      if (R() < .15 + lv * .015 && lo - f > 58) { this.convoy(g, J, l, f + gap(), f + 20, 1, R); continue; }
      this.treats(g, J, l, this.put(g, J, l, this.pick(R, 1), f + gap()));
    }
  }
  /** Buses standing nose to tail: room to land, slide, and jump whatever is tied to the roof. */
  convoy(g, J, l, rear, end, cargo, R, sx) {
    const W = this.G.world, k = l + 1; let r = rear, n = 0; while (n < 2 || J.f[k] < end) { const o = this.put(g, J, l, n === 0 && R() < .3 ? 'tanker' : TALL[Math.floor(R() * 3)], r); if (!o) return; r = J.f[k] + .7 + R() * .3; n++; }
    const last = J.v[k].at(-1); if (cargo) { const at = Math.min(rear + 12 + R() * 3.5, J.f[k] - 2.6), o = J.v[k].find((q) => at > q.S - q.d + 1 && at < q.S + q.d - .8); if (o) { const u = at - o.S, y = this.top(o, u), name = CARGO[Math.floor(R() * CARGO.length)], c = { name, t: 'jump', jam: 1, lane: l, x: l * LANE, s: o.s + u, S: at, d: .44, ht: .84, hw: 1, y, ry: 0, on: o }; c.h = W.add(null, g, name, c.x, y, c.s); g.obs.push(c); o.cargo = c; for (let i = 0; i < 5; i++) this.gift(g, o, 'coin', u - 3.4 + i * 1.7, 1 + Math.sin(i / 4 * Math.PI) * 1.5); } }
    else if (R() < .75) for (let i = 0; i < 6; i++) this.gift(g, last, 'coin', -last.d + 1 + i * 1.4, sx && Math.abs(last.S - last.d + 1 + i * 1.4 - sx) < 3 ? .45 : .9);
  }
  /** Coins, food, batteries and power-ups ride on the roofs. */
  gift(g, o, type, u, up) { const W = this.G.world; if (type === 'coin' && W.pool.coin.free.length < 30) return; const y = Math.max(0, this.top(o, clamp(u, -o.d + .1, o.d - .1))) + up, it = W.item(g, type, o.x, y, o.s + u); if (it) { it.on = o; it.u = u; } return it; }
  treats(g, J, l, o) {
    if (!o) return; const W = this.G.world, R = () => W.rnd(), k = o.d * 2 / 3; J.batt -= k; J.food -= k; J.power -= k; if (J.batt < 0) { this.gift(g, o, 'battery', 0, .95); J.batt = 75 + R() * 30; return; } if (J.power < 0) { this.gift(g, o, ['magnet', 'shield', 'double', 'magnet'][Math.floor(R() * 4)], 0, 1.05); J.power = 130 + R() * 60; return; } if (J.food < 0) { this.gift(g, o, ['dosa', 'idli', 'vada'][Math.floor(R() * 3)], 0, 1.); J.food = 42 + R() * 26; return; }
    if (R() < .3) { const n = Math.min(4, Math.floor(o.d * 2 / 1.2)); for (let i = 0; i < n; i++) this.gift(g, o, 'coin', (i - (n - 1) / 2) * 1.2, .9); } else if (R() < .3) for (let i = 0; i < 3; i++) this.gift(g, o, i === 1 && R() < .4 ? 'token' : 'coin', o.d + .2 + i * .9, 1.5 + (i === 1 ? .3 : 0));
  }
  /** Move the lanes. Vehicles rock a little when somebody lands on them. */
  move(g, s, dt) {
    const J = g.jam, W = this.G.world; if (!J) return; const D = [-1, 0, 1].map((l) => this.D(J, l, s));
    for (const o of g.obs) { if (o.S === undefined || o.fly) continue; const q = o.S + D[o.lane + 1]; let y = o.y || 0; const b = o.on || o; if (o.dip) { o.dip.t += dt; if (o.dip.t > .7) o.dip = 0; } if (b.dip) y -= b.dip.k * Math.sin(b.dip.t * 15) * Math.exp(-b.dip.t * 6); if (o.h && (Math.abs(q - o.s) > 1e-4 || b.dip || o.stir)) { o.s = q; W.move(o.h, g, o.x, y, o.s, o.ry); o.stir = b.dip ? 1 : 0; } }
    for (const it of g.items) if (it.on && !it.gone) { const q = it.on.s + it.u; if (Math.abs(q - it.s) > 1e-4) { it.s = q; W.placeItem(g, it); } }
    for (let k = 0; k < 3; k++) while (J.v[k].length && J.v[k][0].s + J.v[k][0].d < s - 9) J.v[k].shift();
  }

  // ---------------------------------------------------------------- what is underfoot
  top(o, u) { return this.G.world.topAt(o, u - .32, u + .32); }
  /** The roof of lane l under point s when the runner is there: [height, vehicle], or null over the road. */
  sup(J, l, s) {
    const L = J.v[l + 1], D = this.D(J, l, s); for (let i = 0; i < L.length; i++) { const o = L[i], c = o.S + D, u = s - c; if (u < -o.d - GRAB) return null; if (u <= o.d + GRAB) return [Math.max(.6, this.top(o, clamp(u, -o.d + .05, o.d - .05))), o]; const n = L[i + 1]; if (n) { const a = c + o.d, b = n.S + D - n.d; if (s < b && b - a < CLOSE) return [Math.min(this.top(o, o.d - .1), this.top(n, -n.d + .1)), o]; } } return null;
  }
  /** Is the runner between the first and the last vehicle of this lane? */
  inside(J, l, s) { const L = J.v[l + 1]; if (!L.length) return null; const D = this.D(J, l, s); return L.find((o) => o.S + D - o.d > s - .6 && o.S + D - o.d < s + 16) || null; }
  contacts(dt, g) {
    const G = this.G, p = G.p, J = g.jam; p.floor = 0; this.tally(g); if (!J || p.arc || p.vt) return; const turbo = G.pw.sprint > 0 || G.pw.coffee > 0, h = p.st === 'slide' ? 1.02 : 1.72, x0 = p.px ?? p.x; let on = null, block = null;
    if (G.pw.fly > 0) return;
    for (const l of [-1, 0, 1]) { const q = this.sup(J, l, p.s); if (!q) continue; const [t, o] = q, w = (o.hw || 1) + .16, lx = l * LANE; if (Math.abs(p.x - lx) > w) continue; if (t <= p.y + CLIMB) { if (t > p.floor) { p.floor = t; on = o; } } else block = [t, o, Math.abs(x0 - lx) > w - .03, lx, w]; }
    if (block && p.floor < block[0]) { const [t, o, side, lx, w] = block; if (p.y > t - LEDGE && p.y > .5 || turbo || p.inv > 0) { p.floor = t; p.y = Math.max(p.y, t - .25); if (p.st === 'air' && p.vy < 0 || p.y < t) { p.y = t; } on = o; if (!turbo) G.v *= .94; } else if (side) { p.lane = clamp(Math.round((lx + Math.sign(x0 - lx) * LANE) / LANE), -1, 1); p.x = lx + Math.sign(x0 - lx) * (w + .01); p.nudge = 0; if (G.time > (this.pk || 0)) { this.pk = G.time + .4; G.snd.play('ponk', { vol: .5 }); G.R.body.hit(.5, Math.sign(x0 - lx) * 2); } } else { this.fell(p.y < .4 && (o.first || p.s < J.a + 14) ? 'climb' : 'bump', o); return; } }
    if (turbo && !on) { const n = this.inside(J, p.lane, p.s), b = this.back; if (n && b) { p.floor = b; if (p.st === 'run') p.y = Math.max(p.y, b - .05); } }   // fast enough to cross any gap
    if (on) { this.back = p.floor; this.cam += (p.floor - this.cam) * Math.min(1, dt * 5); if (on !== this.was && p.y < p.floor + .3 && p.vy <= 0) this.landed(on); }
    else if (p.y <= .05 && p.vy <= 0) { const n = this.inside(J, clamp(Math.round(p.x / LANE), -1, 1), p.s), L = J.n?.[p.lane + 1]; if (n && !n.first && L && p.s > J.a) { this.fell('gap', n); return; } this.cam += (0 - this.cam) * Math.min(1, dt * 4); this.was = null; }
    // what hangs over the road, and what is tied to the roofs
    for (const o of g.obs) { if (o.fly || o.hit || !(o.over || o.on)) continue; const a = p.ps - (o.ps ?? o.s), b = p.s - o.s, r = o.d + .22; if (b < -r || a > r) continue; if (o.over) { if (p.y + h > o.b && p.y < o.ht) { o.hit = 1; if (turbo || p.inv > 0) continue; G.fx.burst(G.headAt(), 16, 5, { life: .5, size: .12, col: [3, 2, .7], type: 1, grav: 12, add: true }); G.snd.play('ponk', { vol: .9, rate: .8 }); this.fell('head', null); return; } if (b > 0 && p.y > 2) { o.hit = 1; if (p.st === 'slide') { this.c.under++; G.bonus('Under It', 40); } } } else if (Math.abs(p.x - o.x) < o.hw + .1 && p.y < o.y + o.ht - .24) { o.hit = 1; G.world.del(o.h); o.h = null; o.t = 'none'; G.fx.burst(G.headAt(.5), 22, 5, { life: 1, size: .16, type: 4, grav: 14, cols: [[.76, .1, .36], [.12, .44, .68], [.88, .63, .12], [.75, .54, .32]] }, 1.2); G.snd.play('clatter', { vol: .7 }); if (turbo) { G.run.smash++; G.stat('smash'); continue; } if (p.inv > 0) continue; this.fell('cargo', null); return; } }
  }
  landed(o) {
    const G = this.G; if (this.was !== undefined && o !== this.was) { if (!o.seen) { o.seen = 1; this.hops++; this.c.roofs++; if (o.name === 'auto') this.c.autos++; G.run.score += 15 * G.pts; } const tall = o.d > 4, wasTall = this.was && this.was.d > 4; o.dip = { t: 0, k: tall ? .025 : .06 }; if (tall && !wasTall && this.was) { this.c.bus++; G.bonus('Bus Top', 60); } if (G.R.g.visible && G.time > (this.sn || 0)) { this.sn = G.time + .1; G.snd.play('thump', { vol: tall ? .3 : .22, rate: tall ? .8 : 1.15 }); if (Math.random() < .12) G.world.onHorn?.(o, o.x / 4); } } this.was = o;
  }

  // ---------------------------------------------------------------- goals, and lives won back
  /** What has been done since this spot began. Called on every step. */
  tally(g) {
    const G = this.G, R = G.run, J = g.jam; if (this.at !== g) { this.at = g; this.c = { roofs: 0, autos: 0, bus: 0, under: 0, f: this.falls, c0: R.coins, t0: R.tricks || 0 }; } if (!J || !JAMGOALS[g.zone]) return; const c = this.c;
    c.coins = R.coins - c.c0; c.tricks = (R.tricks || 0) - c.t0;
    if (!J.clear && G.p.s > J.e + 13 && !G.p.vt) { J.clear = 1; if (c.f === this.falls) { c.clean = 1; if (this.falls > 0) { this.falls--; c.f--; this.back_ = 1; G.ui.bonus('One Life Back'); G.snd.play('fanfare', { vol: .5 }); navigator.vibrate?.(30); } } }
    JAMGOALS[g.zone].forEach(([k, n], i) => { if ((c[k] || 0) >= n && !jamGot(g.zone, i)) this.won(g.zone, i); });
  }
  won(z, i) { const G = this.G; save.jamG[z] = (save.jamG[z] || 0) | 1 << i; save.coins += JAMPAY; if (jamCount(z) > 2) save.tokens += JAMTOK; store(); (G.ui.got.goal ||= []).push(JAMGOALS[z][i][2]); G.ui.bonus('Goal Done', 200); G.run.score += 200; G.snd.play('token', { vol: .6 }); if (SPOTS.every((k) => jamCount(k) > 2)) G.ach('jam'); }

  // ---------------------------------------------------------------- falls
  /** Five lives. The last fall is where Dabba is waiting. */
  fell(kind, o) {
    const G = this.G, p = G.p, J = G.world.seg.jam; if (p.vt || G.state !== 'run') return; const free = kind === 'climb' || p.inv > 0; if (!free) { if (G.pw.shield > 0) { G.pw.shield = 0; G.endPower('shield'); G.snd.play('clatter'); G.ui.bonus('Shield Holds!'); } else { this.falls++; this.back_ = 0; } G.combo = 0; G.run.clean = 0; G.shake = .34; G.kick.v -= 22; navigator.vibrate?.(40); G.R.body.hit(2.4, Math.random() * 2 - 1); G.snd.play('stumble'); G.snd.play('horn', { vol: .45, rate: 1.05 }); const left = LIVES - this.falls; if (left < 1) { p.vt = null; G.gfx.fx.fade = 1; G.crash(null, true, 'jam'); this.part(); return; } G.ui.big(left > 1 ? `${left} Lives Left` : 'Last Life', left > 1 ? '' : 'ಕೊನೆಯ ಅವಕಾಶ!', 'warn'); }
    G.v = Math.min(G.v, 8.5); if (kind === 'head' || kind === 'cargo') { p.inv = 1.3; p.vy = Math.min(p.vy, 0); if (p.st !== 'air') { p.st = 'run'; G.R.play('stumble', .06, { once: true, speed: 1.35, restart: true }); p.anim = .46; } return; }
    const to = o || this.inside(J, p.lane, p.s); if (!to) return; p.lane = to.lane; p.vt = { t: 0, d: free ? .62 : .95, s: p.s, x: p.x, y: p.y, o: to, free }; p.st = 'run'; p.vy = 0; p.slide = 0; if (!free) { G.R.play('roll', .06, { once: true, restart: true, speed: 1.5 }); G.puff(8); } p.anim = 1.2;
  }
  /** The last fall: in a blink the drivers around have made room, so that Dabba can get through. */
  part() { const W = this.G.world, g = W.seg, s = this.G.p.s; g.obs = g.obs.filter((o) => { if (o.S === undefined || o.s + o.d < s - 26 || o.s - o.d > s + 17) return true; W.delOb(o); return false; }); for (let k = 0; k < 3; k++) if (g.jam) g.jam.v[k] = g.jam.v[k].filter((o) => g.obs.includes(o)); }
  /** Back up on to the next roof, with a push of steam. */
  vault(dt) {
    const G = this.G, p = G.p, q = p.vt, o = q.o; q.t += dt; const a = q.free ? .08 : .34, rear = o.s - o.d, stand = Math.min(q.s, rear - .62), y1 = Math.max(.6, this.top(o, -o.d + 1.4)); p.x += (o.x - p.x) * Math.min(1, dt * 9); p.floor = p.y; this.back = y1;
    if (q.t < a) { const k = q.t / a; p.s = q.s + (stand - q.s) * k; p.y = q.y * (1 - k) ** 2; } else { if (!q.up) { q.up = 1; G.R.play('vault', .06, { once: true, restart: true, speed: 1.15 }); G.snd.play('jump', { rate: .85 }); G.puff(12, [.95, .96, 1]); } const k = Math.min(1, (q.t - a) / (q.d - a)), e = k * k * (3 - 2 * k); p.s = stand + (rear + 1.4 - stand) * e; p.y = y1 * Math.min(1, k * 1.25) + Math.sin(Math.PI * k) * .75; }
    this.cam += (y1 - this.cam) * Math.min(1, dt * 4); if (q.t >= q.d) { p.vt = null; p.y = y1; p.floor = y1; p.st = 'run'; p.vy = 0; p.anim = 0; p.inv = q.free ? .5 : 1.1; p.ps = p.s; this.was = o; }
  }

  /** Low battery: put a cell on a roof a few seconds ahead. */
  cell(g) { const G = this.G, J = g.jam; if (!J) return false; for (const l of [G.p.lane, 0, 1, -1]) if (Math.abs(l) < 2) { const o = J.v[l + 1].find((q) => q.s > G.p.s + G.v * 4 && q.s < G.p.s + G.v * 7 && q.d > 1.5 && !q.cargo); if (o) return !!this.gift(g, o, 'battery', 0, .95); } return false; }

  // ---------------------------------------------------------------- the autopilot, and the proof that every lane can be run
  /** Can lane l be run from here for T seconds at speed v? Returns the first thing to do: 'run', 'jump', 'slide', or null when there is no way. */
  plan(g, l, s, y, vy, st, sl, v, T = 1.9, hold = 2) {
    const J = g.jam, dt = 1 / 30, N = Math.ceil(T / dt), memo = new Map(), H = g.obs.filter((o) => !o.fly && !o.hit && (o.over || (o.on && o.lane === l)));
    const go = (k, s, y, vy, st, sl) => {   // st: 0 on a roof, 1 in the air, 2 sliding
      if (k >= N) return 'run'; const key = [k, Math.round(y * 12), st, Math.round(vy * 2), Math.round(sl * 15)].join(); if (memo.has(key)) return memo.get(key); memo.set(key, null); let r = null;
      const step = (y, vy, st, sl) => { const s1 = s + v * dt; if (st === 1 && sl > 0) sl = .001; if (st === 1) { vy -= GRAV * dt * (vy < 0 ? 1.12 : 1); y += vy * dt; } if (st === 2 && (sl -= dt) <= 0) st = 0; const q = this.sup(J, l, s1), f = q ? q[0] : 0; if (f > y + CLIMB) { if (y > f - LEDGE + .12 && y > .5) { y = f; vy = 0; st = 0; } else return false; } if (st === 1) { if (y <= f && vy <= 0) { if (f < .5) return s1 > J.e || s1 < J.a ? go(k + 1, s1, 0, 0, 0, 0) !== null : false; y = f; vy = 0; st = sl > 0 ? 2 : 0; if (st) sl = .72; } } else if (y > f + .5) { if (st === 2) { st = 1; vy = -1; } else { st = 1; vy = -1; } } else y = f; const h = st === 2 ? 1.02 : 1.72; for (const o of H) { const c = o.over ? o.s : o.S + this.D(J, l, s1); if (Math.abs(s1 - c) > o.d + .22 + v * dt * .5 + .08) continue; if (o.over ? y + h > o.b - .02 : y < o.y + o.ht - .2) return false; } return go(k + 1, s1, y, vy, st, sl) !== null; };
      if (step(y, vy, st, sl)) r = 'run'; else if (st !== 1) { if (step(y, JUMP, 1, 0)) r = 'jump'; else if (st === 0 && step(y, 0, 2, .72)) r = 'slide'; } else if (vy > -20 && step(y, -24, 1, .001)) r = 'slide'; memo.set(key, r); return r; };
    const r = go(0, s, y, vy, st, sl); if (r !== 'run' || st === 1 || !hold) return r; const late = this.plan(g, l, s + v * dt * hold, y, 0, st, Math.max(0, sl - dt * hold), v, T - dt * hold, 0); if (late === 'run' || this.sup(J, l, s) === null) return r; memo.clear(); return late || r;   // do not leave it to the very last moment
  }
  think() {
    const G = this.G, p = G.p, g = G.world.seg, J = g.jam; if (!J || p.vt || p.arc || G.time < (this.bt || 0)) return; const st = p.st === 'air' ? 1 : p.st === 'slide' ? 2 : 0, l = p.lane; if (p.s > J.e || Math.abs(p.x - l * LANE) > .5) return;
    if (p.y < .4 && st === 0) { const o = J.v[l + 1].find((q) => q.s > p.s); if (o && o.first && o.s - o.d - p.s < G.v * .3 && o.s - o.d > p.s) G.act('jump'); return; }
    const a = this.plan(g, l, p.s, p.y, p.vy, st, p.slide || 0, G.v, 1.5); if (a === 'jump' || a === 'slide') { G.act(a); return; }
    if (a === null || (st === 0 && Math.random() < .02)) for (const m of [l - 1, l + 1]) if (Math.abs(m) < 2) { const q = this.sup(J, m, p.s + G.v * .12), q2 = this.sup(J, m, p.s + G.v * .3); if (q && q2 && q[0] < p.y + .5 && q2[0] < p.y + .5 && this.plan(g, m, p.s + G.v * .2, q2[0], 0, 0, 0, G.v, 1.3, 0)) { G.act(m < l ? 'left' : 'right'); this.bt = G.time + .3; return; } }
  }
}
