/** The cricket stadium on MG Road: in through one gate, along the walkway between the crowd, out of another.
 *  By day the ground is empty but for two practice nets. After dark there is a match, with a full house.
 *  The home side wears the yellow and red of Karnataka; it is nobody's real team. */
import * as THREE from 'three';
import { bent, U } from './materials.js';
import { save, store } from './save.js';
export const CH = 20, LANE = 2.4;
/** Steps up, the walkway, steps down, in blocks of twenty metres. */
export const IN = [5, 6], WALK = [7, 11], OUT = [12, 13];
/** The street climbs to the walkway and comes down again: from, to, length of each slope, height. */
export const RISE = { s: 100, e: 280, rp: 42, k: 1, y: 4.6, stad: 1 };
const MID = 190, H = Math.PI / 2, FX = 51.1, FA = 38, FB = 56, BAT = 8.6, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
/** Is the runner under the sky between the two flights of steps? 0 to 1. */
export const open = (s) => clamp(Math.min((s - 128) / 22, (252 - s) / 22), 0, 1);
/** Lights on from dusk to dawn. The match is chosen a little ahead, when the street is laid out. */
export const dusk = (h, ahead = .55) => { const q = (h + ahead) % 24; return q >= 18 || q < 5.6; };
/** Beside the walkway the game draws things at the height of the street; on it, at the height of the walkway. */
const level = (x, y) => { let m = clamp((Math.abs(x) - 4.35) / .4, 0, 1); m = m * m * (3 - 2 * m); return y - RISE.y * (1 - m); };

/** One block of it. hold(name, x, y, s, last) places a thing that must stay until the runner has passed "last". */
export function build(W, g, i, s0, A, R, hold) {
  const c = s0 + 10; g.match ??= dusk(W.hour?.() ?? 12); g.br = g.bl = Math.max(g.br, s0 + CH);
  if (i % 2 === 0) A('viaduct', -12.3, 0, s0 + 20); A(W.pick(['raintree', 'neem', 'gulmohar']), -23 - R() * 5, 0, s0 + R() * 18, R() * 6, 1);
  if (i <= IN[1] || i >= OUT[0]) {
    const up = i <= IN[1]; A('st_side1', 0, 0, c); A('st_up' + (1 + i % 2), 0, 0, c, up ? 0 : Math.PI); (g.over ||= []).push({ s: c, h: 3.4, d: 10, in: 1 });
    if (i === IN[0]) { A('st_queue', 0, 0, s0); A('st_gate', 0, 0, s0 + .2); } if (i === IN[1]) A('st_mouth', 0, 0, s0 + CH); if (i === OUT[0]) A('st_mouth', 0, 0, s0); if (i === OUT[1]) A('st_gate', 0, 0, s0 + CH - 1.8); return;
  }
  if (i === 8 || i === 10) A('st_cam', 12.6, .1, c, -H); A('st_side2', 0, 0, c); A('st_walk' + (1 + i % 2), 0, 0, c); const M = g.stad ||= { fans: [], far: [], men: [] };
  if (g.match) for (const q of [5, 15]) { const h = A('st_fans' + (1 + (i * 2 + (q > 9 ? 1 : 0)) % 3), 0, 0, s0 + q); if (h) M.fans.push(h); }
  if (i === WALK[0]) { hold('st_far', 0, 0, MID); if (g.match) for (let k = 1; k <= 12; k++) { const h = hold('st_far' + k, 0, 0, MID); if (h) M.far.push(h); } else { for (const x of [28, 41]) hold('st_nets', x, .1, MID + (x > 35 ? 6 : -12)); hold('st_roller', 22, .1, MID + 24, 1); } team(g, M, hold); }
  if (i % 2) for (const q of [1, 2]) A('gt' + (1 + Math.floor(R() * 4)), 128 + q * 14 + R() * 16, -.2, s0 + R() * 18, -.6, 1);
}
/** Everybody on the grass: [model, across, along, turn, part]. */
function team(g, M, hold) {
  const P = g.match ? [['st_bat', FX - .5, -BAT, H * 1, 'bat'], ['st_bowler', FX + .7, 26, Math.PI, 'bowl'], ['st_bat', FX + 1.6, BAT + .6, -.4, ''], ['st_keep', FX, -BAT - 9, 0, ''], ['st_ump', FX + 1.2, BAT + 5, Math.PI, ''], ['st_ump', FX + 17, -BAT, -H, ''], ['st_field', FX - 3.6, -BAT - 8, .4, ''], ['st_field', 18.5, -26, H, 'run'], ['st_field', 19, 24, H, 'run'], ['st_field', FX - 14, 3, H, 'run'], ['st_field', FX + 14, 8, -H, 'run'], ['st_field', FX + 28, -22, -H, 'run'], ['st_field', FX + 24, 26, -H, 'run']]
    : [['st_bat', 30, 2.6, 0, 'bat'], ['st_bowler', 26, -24, 0, ''], ['st_bat', 39, 20.6, 0, ''], ['st_bowler', 43, -4, 0, ''], ['st_field', 18.5, -26, H, 'run'], ['st_field', 19, 20, H, 'run'], ['ppl3c', 22.4, 27, Math.PI, '']];
  for (const [n, x, s, ry, k] of P) { const h = hold(n, x, .1, MID + s, ry); if (h) M.men.push({ h, k, x, s: MID + s, ry, x0: x, s0: MID + s, r0: ry, ph: Math.random() * 6 }); }
}
/** Between these marks the road is a single gangway: one lane, so the runner only jumps and slides. Queue rails lead in. */
export const single = (g, s) => !!g.P?.ramp?.stad && s > 84 && s < 284;
/** The road just before and after it stays clear, so that nobody is pushed into anything where the lanes meet. */
export const shut = (g, a, b) => !!g.P?.ramp?.stad && b > 66 && a < 292;
/** One thing after another, all in the same lane. */
export function row(W, g) {
  const s = g.row, R = () => W.rnd(), cn = W.daily && W.canon ? W.canon(g.ix * 490 + s) : null, v = Math.max(12, cn ? cn.v : W.speed), lv = cn ? cn.lv : W.lv || 0, learn = W.tame ? .5 : cn ? 9 : W.learn ?? 9, walk = s > 144 && s < 232, O = (n, q) => W.ob(g, n, 0, q, { v: 0, st: 1 }), P = (...a) => W.pick(a);
  const over = (q) => { O(walk ? P('st_ice', 'st_kit', 'st_dive', 'st_kit') : P('st_ice', 'st_kit'), q); W.coins(g, 0, q - 4.3, 6, (k) => .85 + Math.sin(k * Math.PI) * 1.15); }, under = (q) => { O(P('st_score', 'st_bigbat'), q); W.coins(g, 0, q + 3, 4); };
  if (s < 106) { W.coins(g, 0, 87, 7); g.row = learn < 1 ? 130 : 114; return; } if (s > 256) { if (s < 278) W.coins(g, 0, s + 1, Math.floor((281 - s) / 1.7)); g.row = 296; return; }
  let adv = v * (1.5 - Math.min(.3, lv * .1)) + (learn < 1 ? 11 : 2); g.last = 'one';
  if (walk && !g.six && s > 150 && learn >= 1) { const q = s + 8; g.six = { s: q, x: 0, st: 0 }; W.coins(g, 0, q - 13, 5); adv = v * 1.65 + 9; }   // a big hit is coming down here: jump in the ring to catch it
  else { const r = R(); if (learn < 1) r < .6 ? over(s) : W.coins(g, 0, s, 6); else if (r < .08) W.coins(g, 0, s, 7); else if (r < .46) { over(s); if (lv > .7 && R() < .4) { under(s + v); adv += v; } } else if (r < .76) { under(s); if (lv > .7 && R() < .4) { over(s + v); adv += v; } } else if (walk) { const n = R() < .5 ? 2 : 1; for (let i = 0; i < n; i++) O('st_ball', s + i * v * 1.1); adv += (n - 1) * v * 1.1; } else over(s); }
  const q = s + adv * .62; if ((g.batt -= adv) < 0) { W.item(g, 'battery', 0, 1, q); g.batt = 105 + R() * 45; } else if ((g.food -= adv) < 0) { W.item(g, P('dosa', 'idli', 'vada'), 0, 1, q); g.food = 55 + R() * 40; } else if ((g.power -= adv) < 0) { W.item(g, W.only || P('magnet', 'shield', 'double'), 0, 1.1, q); g.power = 170 + R() * 90; }
  g.row += adv;
}

/** What moves in the stadium: the match, the wave, the big hit, the screen, and Dabba on the grass. */
export class Stadium {
  constructor(G) { this.G = G; this.t = 0; this.wave = -99; this.shot = 0; }
  /** The big screen: a second, tiny picture of the runner alone, taken from in front. */
  screen(g) {
    const G = this.G; if (!this.scr) {
      this.rt = new THREE.WebGLRenderTarget(384, 236, { type: THREE.HalfFloatType, samples: 2 }); const c = this.cv = document.createElement('canvas'); c.width = 768; c.height = 472; this.card = new THREE.CanvasTexture(c); this.card.colorSpace = THREE.SRGBColorSpace; this.cam = new THREE.PerspectiveCamera(33, 384 / 236, .1, 30); this.cam.layers.set(5);
      this.mat = bent(new THREE.MeshBasicMaterial({ map: this.rt.texture, side: THREE.DoubleSide, fog: false })); this.scr = new THREE.Mesh(new THREE.PlaneGeometry(11.4, 7.1, 6, 1), this.mat); this.scr.frustumCulled = false; this.scr.visible = false; G.gfx.scene.add(this.scr); G.gfx.noReflect.push(this.scr);
    }
    const q = this.scr; q.position.copy(G.world.toWorld(g, MID + 52.48, 11.4, 16.6, V())); q.rotation.y = g.yaw; q.updateMatrixWorld();
  }
  /** Big words on the screen for a moment. */
  words(en, kn) {
    const c = this.cv, x = c.getContext('2d'), t = document.documentElement.lang === 'kn' ? kn : en; x.fillStyle = '#14603c'; x.fillRect(0, 0, 768, 472); x.save(); x.translate(384, 236); for (let i = 0; i < 24; i++) { x.rotate(Math.PI / 12); x.fillStyle = i % 2 ? 'rgba(255,255,255,.12)' : 'rgba(0,0,0,.06)'; x.beginPath(); x.moveTo(0, 0); x.lineTo(560, -40); x.lineTo(560, 40); x.fill(); } x.restore();
    let f = 230; x.textAlign = 'center'; x.textBaseline = 'middle'; const F = getComputedStyle(document.body).fontFamily; do { x.font = `900 ${f}px ${F}`; f -= 8; } while (x.measureText(t).width > 690 && f > 40); x.lineWidth = 26; x.lineJoin = 'round'; x.strokeStyle = '#06251a'; x.strokeText(t, 384, 246); x.fillStyle = '#fffdf2'; x.fillText(t, 384, 246); this.card.needsUpdate = true; this.wordT = 2.6;
  }
  /** The runner alone, seen from in front, for the screen. */
  film(dt) {
    const G = this.G, r = G.gfx.r, S = G.gfx.scene, R = G.R.g; if (this.wordT > 0) { this.wordT -= dt; this.mat.map = this.card; this.mat.color.setScalar(1.25); return; } this.mat.map = this.rt.texture; this.mat.color.setScalar(1.15);
    if (G.blind) return; const lite = G.gfx.Q.refl < .3; if (this.shot++ % (lite ? 4 : 2)) return; if (this.on5 !== R) { this.on5 = R; for (const l of [G.gfx.sun, G.gfx.hemi, ...G.gfx.lamps, G.gfx.head]) l.layers.enable(5); } R.traverse((o) => o.layers.enable(5));
    const f = G.world.seg.f, q = R.position, a = Math.sin(G.time * .35) * .5, c = this.cam, X = f.x * Math.cos(a) - f.y * Math.sin(a), Z = f.x * Math.sin(a) + f.y * Math.cos(a); c.position.set(q.x + X * 2.9, q.y + 1.3, q.z + Z * 2.9); c.lookAt(q.x, q.y + 1.0, q.z); c.updateMatrixWorld();
    const bg = S.background, cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha(), au = r.shadowMap.autoUpdate, tg = r.getRenderTarget(); S.background = null; r.shadowMap.autoUpdate = false; r.setClearColor('#14503a', 1); r.setRenderTarget(this.rt); r.clear(); r.render(S, c); r.setRenderTarget(tg); r.setClearColor(cc, ca); S.background = bg; r.shadowMap.autoUpdate = au;
  }
  /** On the walkway the camera turns a little towards the ground. A narrow phone would not see the match otherwise. */
  look() { const G = this.G; return G.world.seg.stad && G.state === 'run' ? -open(G.p.s) * (G.gfx.cam.aspect < .8 ? .13 : .05) : 0; }
  /** And it opens up, and rises a little: degrees of extra view on an upright screen. */
  wide() { const G = this.G; return G.world.seg.stad && G.state === 'run' && G.gfx.cam.aspect < .8 ? 14 * open(G.p.s) : 0; }
  /** How much floodlight falls on the runner. */
  flood() { const g = this.G.world.seg; return g.P?.ramp?.stad && g.match && this.G.sky && U.uNight.value > .05 ? open(this.G.p.s) : 0; }
  /** Every frame, while the street with the stadium is here. */
  update(dt, live) {
    const G = this.G, W = G.world, g = W.seg, M = g.stad, p = G.p, here = !!M && p.s > 96 && p.s < 262; if (this.scr) this.scr.visible = !!M && p.s < 262 && p.s > 60; if (!M) { this.ball(null); if (g.six && g.six.st < 2) g.six.st = 2; return; }
    if (!g.stadIn) { g.stadIn = 1; this.screen(g); this.t = 0; this.wave = -99; this.dabT = 0; } if (this.scr.visible && p.s > 118) this.film(dt); if (!live || !dt) return; this.t += dt; const t = this.t;
    if (!save.tips.one && p.s > 68 && p.s < 110) { save.tips.one = 1; store(); G.ui.tip('One Lane', 'Jump and slide only'); }
    if (here && !g.stadSeen && p.s > 100) { g.stadSeen = 1; if (!save.sights.stadium) { save.sights.stadium = 1; (G.ui.got.sight ||= []).push('Chinnaswamy Stadium'); } G.snd.play('star', { vol: .28, rate: .75 }); }
    if (g.match && !g.cheer && p.s > 136) { g.cheer = 1; this.roar(.8); this.wave = 118; }
    if (this.wave > -90) { this.wave += dt * 46; for (const h of M.fans) if (!h.dead) W.move(h, g, 0, .42 * Math.exp(-(((h.s - this.wave) / 9) ** 2)), h.s, 0); const n = M.far.length, u = (this.wave - 240) / 46 * 5.2; for (let i = 0; i < n; i++) if (!M.far[i].dead) W.move(M.far[i], g, 0, .6 * Math.exp(-(((i - (n - u)) / 1.1) ** 2)), MID, 0); if (this.wave > 420) this.wave = -99; }
    this.play(dt, g, M); if (g.six) this.big(dt, g, g.six, M); for (const o of g.obs) if (o.name === 'st_ball' && !o.fly && o.h) {   // a stray ball drops in over the seats and comes bouncing up the gangway
      const d = o.s - p.s, e = clamp((d - 34) / 26, 0, 1), x = 10 * e * e * (3 - 2 * e), y = d > 62 ? -9 : Math.abs(Math.sin(d * .17)) * (.12 + Math.max(0, d) * .02) + 5 * e * (1.6 - e); W.move(o.h, g, x, y + RISE.y + level(x, 0), o.s + d * .35, 0, 1, d * 1.4); }
    if (g.match && !this.dabT && p.s > 146 && W.schemer && !G.busy() && !G.cam_ && !(G.near > 0) && !G.low && !G.boss.on && !G.hunt.on) { this.dabT = 1; const c = { k: 'field', g, s: p.s + 24, x: 17, t: 0, said: 0 }; c.h = W.add(null, g, 'ppl3c', 17, .1, p.s + 19, Math.PI); G.cam_ = c; G.dabba.play('drive', 0); }
  }
  roar(v) { const s = this.G.snd; s.play('waves', { vol: .55 * v, rate: 1.75 }); s.play('murmur', { vol: .7 * v, rate: 1.35 }); }
  /** Ball after ball: the run-up, the stroke, and somebody has to fetch it. */
  play(dt, g, M) {
    const W = this.G.world, t = this.t % 6.4, bat = M.men.find((m) => m.k === 'bat'), bwl = M.men.find((m) => m.k === 'bowl'), six = g.six && g.six.st === 1; if (!bat) return; const n = Math.floor(this.t / 6.4); if (n !== this.n) { this.n = n; const a = Math.random() * 6.283, d = .45 + Math.random() * .4; this.to = [FX + Math.cos(a) * FA * d, MID + Math.sin(a) * FB * d]; }
    if (bwl) { const k = clamp(t / 1.7, 0, 1); bwl.s = bwl.s0 - 16.4 * k; bwl.h.fl = k < 1 ? .001 + (t * 10 % 6.283) * .001 : 0; W.move(bwl.h, g, bwl.x, .1, bwl.s, bwl.ry); } const hit = six ? 0 : t - 2.05; W.move(bat.h, g, bat.x, .1, bat.s, bat.ry - (hit > -.18 && hit < .8 ? Math.sin(clamp((hit + .18) / .98, 0, 1) * Math.PI) * 1.9 : 0));
    if (!six && bwl) { let q = null; if (t > 1.7 && t < 2.05) { const k = (t - 1.7) / .35; q = [bat.x, lerp(1.9, .7, k) - Math.sin(k * Math.PI) * .5, lerp(bwl.s, bat.s, k)]; } else if (hit > 0 && hit < 2.4) { const k = hit / 2.4, e = 1 - (1 - k) ** 1.7; q = [lerp(bat.x, this.to[0], e), .15 + 7 * Math.sin(Math.min(1, k * 1.6) * Math.PI) * (k < .625 ? 1 : .0), lerp(bat.s, this.to[1], e)]; } this.ball(g, q, .8); }
    for (const m of M.men) if (m.k === 'run') { const near = bwl && !six && hit > .2 && Math.hypot(m.x0 - this.to[0], m.s0 - this.to[1]) < 26, tx = near ? this.to[0] : m.x0, ts = near ? this.to[1] : m.s0, dx = tx - m.x, ds = ts - m.s, d = Math.hypot(dx, ds); if (d > .4) { const v = Math.min(d, 6.5 * dt); m.x += dx / d * v; m.s += ds / d * v; m.ry = Math.atan2(-dx, -ds) + Math.PI; m.ph += dt * 10; m.h.fl = .001 + (m.ph % 6.283) * .001; } else { m.h.fl = 0; m.ry += (m.r0 - m.ry) * Math.min(1, dt * 4); } W.move(m.h, g, m.x, .1, m.s, m.ry); }
  }
  /** Show the ball at [across, height over the street, along], or put it away. */
  ball(g, q, k = 1) { const W = this.G.world; if (!q) { if (this.bh && !this.bh.dead) W.del(this.bh); this.bh = null; return; } if (this.bg !== g) { if (this.bh) W.del(this.bh); this.bh = null; this.bg = g; } this.bh ||= W.add(null, g, 'st_ball', 0, -9, q[2]); if (this.bh) W.move(this.bh, g, q[0], level(q[0], q[1]) - .2, q[2], this.t * 9, k * 1.7, this.t * 13); }
  /** The big hit. It always comes down exactly when the runner gets to the ring. */
  big(dt, g, x, M) {
    const G = this.G, W = G.world, p = G.p, far = 62, d = x.s - p.s, bat = M.men.find((m) => m.k === 'bat'); if (x.st >= 2 || !bat) { if (x.ring) { W.del(x.ring); x.ring = null; } return; }
    if (x.st === 0) { if (d > far) return; if (d < 20) { x.st = 2; return; } x.st = 1; x.d0 = d; x.ring = W.add(null, g, 'st_ring', x.x, 0, x.s); G.snd.play('ponk', { vol: .5, rate: .7 }); G.ui.big('Six! Jump for It!', 'ಸಿಕ್ಸ್! ಹಾರಿ ಹಿಡಿಯಿರಿ!', 'ready'); }
    const u = clamp(1 - d / x.d0, 0, 1), q = [lerp(bat.x, x.x, u), lerp(1, RISE.y + 2.55, u) + 21 * 4 * u * (1 - u), lerp(bat.s, x.s + .4, u)]; this.ball(g, q, 1.15); if (x.ring) W.move(x.ring, g, x.x, .02, x.s, this.t * 1.5, 1 + .7 * clamp(d / 34, 0, 1) + .06 * Math.sin(this.t * 9));
    G.fx.emit(W.toWorld(g, q[2], q[0], level(q[0], q[1]), V()), V(), { life: .5, size: .3, grow: -.3, col: [3, 2.3, .7], a: .8, add: true }); if (d > .2) return;
    x.st = 2; this.ball(null); const at = W.toWorld(g, p.s + 1, x.x, 2.2, V()); if (p.y > .3 && !G.busy()) { G.bonus('Caught a Six', 600); G.run.coins += 25; G.stat('coins', 25); G.ach?.('six'); G.ui.big('What a Catch!', 'ಎಂಥಾ ಕ್ಯಾಚ್!', 'ready'); G.snd.play('fanfare', { vol: .7 }); this.words('CATCH!', 'ಕ್ಯಾಚ್!'); G.fx.burst(at, 40, 5, { life: 1, size: .12, type: 4, grav: 6, cols: [[1, .78, .1], [.8, .06, .18], [1, 1, .95]], floor: .05 }); this.roar(1); if (g.match) this.wave = p.s - 14; } else { this.words('SIX!', 'ಸಿಕ್ಸ್!'); G.fx.burst(at, 14, 3, { life: .5, size: .1, col: [3, 2.3, .7], add: true }); G.snd.play('thump', { vol: .5 }); this.roar(.5); if (g.match && this.wave < -90) this.wave = p.s - 14; }
  }
}
