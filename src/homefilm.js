/* When nobody touches the home page for a while, the camera goes for a walk: first slowly past the runner, then to two places in Karnataka with their landmarks. Any touch or key brings the runner back. */
const POOL = ['malles', 'market', 'basava', 'park', 'lalbagh', 'church', 'hampi', 'mysuru', 'gok', 'srp', 'bad', 'jog', 'udu', 'bid', 'vij', 'mad', 'nandi', 'bel', 'ckm'], WAIT = 15, FADE = .55;
const ease = (k) => k * k * (3 - 2 * k), mix = (a, b, k) => a + (b - a) * k;
export class HomeFilm {
  constructor(G) { this.G = G; this.idle = 0; this.on = false; this.i = 0; for (const e of ['pointerdown', 'pointermove', 'keydown', 'wheel', 'touchstart']) addEventListener(e, () => this.wake(), { capture: true, passive: true }); }
  get calm() { return this.calm_ ??= matchMedia('(prefers-reduced-motion: reduce)').matches; }
  /** Somebody is here: end the film and put the home street back before the next picture. */
  wake() { this.idle = 0; if (this.on) this.back = true; }
  look(on) { document.querySelector('#menu')?.classList.toggle('film', on); }
  stop() { if (!this.on) return; const G = this.G; this.on = this.back = false; this.look(false); if (this.away) { this.away = false; const T = this.tour; G.reset('mg'); G.world.tour = T; G.state = 'menu'; G.R.play('idle', 0); G.R.springs.reset(); } G.gfx.fx.fade = 0; this.idle = 0; }
  /** A run begins straight from the film: the new street is already on its way, so only the picture needs clearing. */
  leave() { this.idle = 0; this.lift = 0; if (!this.on) return; this.on = this.back = this.away = false; this.look(false); this.G.gfx.fx.fade = 0; }
  start() { const L = POOL.filter((z) => z !== this.last); this.on = true; this.back = false; this.tour = { ...(this.G.world.tour || {}) }; this.away = false; const a = L.splice(Math.floor(Math.random() * L.length), 1)[0], b = L[Math.floor(Math.random() * L.length)]; this.last = b; this.list = [['near'], [a, 0], [a, 1], [b, 0], [b, 1]]; this.k = 0; this.t = 0; this.side = Math.random() < .5 ? -1 : 1; this.len = 7.5; this.look(true); }
  /** Go to a place and clear the road in front of its landmark. */
  go(z) {
    const G = this.G, W = G.world; this.away = true; G.reset(z); G.state = 'menu'; const g = W.seg, q = this.q = g.keep[0]; for (const o of g.obs) W.delOb(o); g.obs = []; g.row = 1e9; for (const it of g.items) W.freeItem(it); g.items = []; G.dabba.g.visible = false; G.R.play('idle', 0); if (!q) { this.at = 30; W.fill(g, 30, W.view); return; }
    this.at = Math.max(20, q.a - 5); W.fill(g, this.at, W.view);
  }
  /** Called instead of the usual home camera. Returns true while the film has the picture. */
  tick(dt) {
    const G = this.G; if (this.on && this.back) { this.stop(); return false; } const ok = G.ui.cur === 'menu' && !G.up && !G.guest && !this.calm && !document.hidden && !G.ui.root.querySelector('.modal.on'); if (!ok) { this.idle = 0; this.stop(); return false; }
    if (!this.on) { this.idle += dt; if (this.idle < WAIT || dt <= 0) return false; this.start(); }
    this.t += dt; if (this.t > this.len) { this.t = 0; this.k++; const S = this.list[this.k]; if (!S) { this.stop(); G.gfx.fx.fade = 1; this.lift = 1; return false; } if (S[1] === 0) { this.go(S[0]); } }
    const S = this.list[this.k], k = Math.min(1, this.t / this.len), wide = G.gfx.cam.aspect > 1, R = G.R, W = G.world, g = W.seg; G.gfx.fx.fade = ease(Math.max(0, 1 - this.t / FADE, this.k || this.t > 1 ? 1 - (this.len - this.t) / FADE : 0)) * (S[0] === 'near' && this.t < 1 ? 0 : 1); if (S[0] !== 'near' && S[1] === 1 && this.t < .05 || S[1] === 0 && this.t < .05) { R.g.updateMatrixWorld(true); R.springs.reset(); }
    G.dabba.g.visible = false; const sh = S[1], q = this.q, p = G.p; if (S[0] === 'near') { const e = this.near ||= {}; p.s = 0; W.toWorld(g, 0, 0, 0, R.g.position); R.g.rotation.y = 0; const a = this.side * mix(1.15, .55, ease(k)); G.cut(Math.sin(a) * 2.9, mix(.45, 1.15, ease(k)), Math.cos(a) * 2.9, 0, mix(.95, 1.02, k), 0, 34); G.gfx.fx.dof = .9; }
    else if (!q) { p.s = this.at; W.toWorld(g, this.at, 0, 0, R.g.position); R.g.rotation.y = g.yaw; const e = ease(k); sh ? G.cut(2.2, 1.2, this.at + 3.6 - e, 0, .95, this.at, 34) : G.cut(-1.6, mix(1.3, 2.6, e), this.at - 5.5, 0, 1.6, this.at + 14, 48); }
    else {
      const d = q.sd, m = (q.a + q.b) / 2, deep = Math.min(9, (q.out - q.in) / 2), high = Math.min(9, 3 + (q.b - q.a) * .14), e = ease(k); p.s = this.at; let rx, rs, ry;
      if (!sh) { rx = d * 1.7; rs = this.at + 1.5; ry = -d * .95; G.cut(-d * 3.4, mix(1.15, 2.5, e), this.at - (wide ? 6.4 : 8) + 1.6 * e, d * (q.in + deep) * (wide ? .55 : .42), high * (wide ? .3 : .5) + (wide ? .3 : .6), mix(m, m + 1.5, e), wide ? 46 : 44); }   // the whole place, with the runner looking at it
      else { rx = d * .2; rs = m - 2.2; ry = d * 1.05; const cs = m - 3.6 + 1.5 * e; G.cut(-d * 3.3, mix(1.0, 1.3, e), cs, rx + d * .9, wide ? .72 : 1.15, rs + (wide ? 1.1 : .5), wide ? 42 : 36); }   // close to the runner, the place soft behind
      W.toWorld(g, rs, rx, 0, R.g.position); R.g.rotation.y = g.yaw + ry; G.gfx.fx.dof = sh ? .8 : .12; if (sh) { const c = G.gfx.cam.position; G.gfx.fx.foc = c.distanceTo(R.g.position); } if (this.t - dt < 1.6 && this.t >= 1.6 && sh) R.play(G.shown === 'kavya' || Math.random() < .5 ? 'namaste' : 'wave', .3, { once: true, restart: true });
    }
    if (R.done) R.play('idle', .35); W.update(p.s, dt, 0); return true;
  }
  /** The first moments back at home fade in. */
  open(dt) { if (!this.lift) return; this.lift = Math.max(0, this.lift - dt / FADE); this.G.gfx.fx.fade = this.lift; }
}
