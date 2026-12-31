/** Play as Ajji: the player carries the lunch box, and a robot is the one who gets away. The same rules serve a second player on a split screen (see duo.js). */
import * as THREE from 'three';
import { Ajji } from './ajji.js';
import { LANE } from './world.js';
import { plan } from './plan.js';
import { save, store } from './save.js';
import { M } from './materials.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), rand = (a, b) => a + Math.random() * (b - a);
/** Ajji as the one who is steered: she answers to everything the game asks of a runner. */
const AS = { idle: 'idle', sad: 'sad', nope: 'sad', shrug: 'sad', sit_dizzy: 'sad', stumble: 'bump', crash: 'tumble', startle: 'call', wave: 'throw', namaste: 'serve', push: 'grab' };
export class Rider {
  constructor(gltf) {
    const D = this.D = new Ajji(gltf); this.g = D.g; this.tilt = new THREE.Group(); D.g.remove(D.root); this.tilt.add(D.root); D.g.add(this.tilt); this.root = D.root; this.name = 'idle'; this.who = 'dabba'; this.mix = 0; this.ks = 0; this.tum = { on: false, t: 0 }; this.clips = {}; this.sk = {}; this.v = 0; this.sq = 0; this.sv = 0; this.lean = 0;
    this.body = { in: { ax: 0, vx: 0, look: 0, v: 0, tilt: 0, on: 0 }, hit: (p = 0) => { this.sv -= p * 1.6; }, land: () => { this.sv -= 5; }, pitch: { v: 0, x: 0 }, roll: { v: 0, x: 0 }, yaw: { v: 0, x: 0 } }; this.chest = this.hand = this.handL = this.head = this.footL = this.footR = D.root.getObjectByName('body') || D.root; this.springs = { reset() {}, update() {} };
  }
  get cur() { return this.D.cur; } get done() { return this.D.done; } get mats() { return null; }
  paint() {} skin() {} detail(f) { this.D.detail(f); } face() {} over() {} fall() { return false; }
  play(n, fade = .12, o = {}) { this.name = n; if (/^(jump|t_|vault|land|pickup)/.test(n)) return this.D.cur; const k = AS[n] || (/^(p_|victory|cheer|dance)/.test(n) ? 'cheer' : 'chase'); return this.D.play(k, fade, { ...o, once: ['bump', 'tumble', 'call', 'throw', 'grab'].includes(k), speed: k === 'chase' ? 1 : o.speed || 1 }); }
  gait() { return this.play('run'); }
  update(dt, wind) { const I = this.body.in; this.sv += (-this.sq * 260 - this.sv * 15) * dt; this.sq = clamp(this.sq + this.sv * dt, -.22, .16); this.lean = damp(this.lean, clamp(-I.vx * .035, -.3, .3), 11, dt); this.D.root.scale.set(1 - this.sq * .4, 1 + this.sq, 1 - this.sq * .4).multiplyScalar(1.13); this.D.root.rotation.z = -this.lean; this.D.root.rotation.x = clamp(-I.ax * .012, -.12, .12) + (this.air || 0); this.D.update(dt, this.v, wind); }
}
/** How each order goes: seconds on the clock, how close to your own pace the runner is, and how good he is at dodging parcels. */
const ORDER = (n) => ({ t: Math.max(68, 83 - n * .6), k: Math.min(.972, .953 + n * .0011), dodge: Math.min(.42, .13 + n * .018), gap: Math.min(54, 46 + n * .4), coffee: n > 1 ? Math.max(12, 18 - n * .35) : 1e9, slow: Math.max(.8, 1.05 - n * .013) });
export const huntPay = (n) => 40 + n * 10;
export class Hunt {
  constructor(G) { this.G = G; }
  get rider() { return this.r ||= (() => { const r = new Rider(this.G.md.ajji); r.g.visible = false; this.G.gfx.scene.add(r.g); return r; })(); }
  /** link: another player's game when two people play; without it the runner thinks for himself. */
  begin(link) {
    const G = this.G; this.on = 1; this.link = link || null; this.n = link ? 1 : (save.hunt || 0) + 1; const O = this.O = ORDER(this.n); this.left = this.end = link ? 100 : O.t; this.gap = O.gap; this.x = 0; this.lane = 0; this.y = 0; this.vy = 0; this.st = 'run'; this.stun = 0; this.think = 0; this.fly = null; this.side = 0; this.quip = 5; this.hits = 0; this.dodgeT = 0; this.over = null; this.goner = 0; this.said = 0; this.cofT = undefined; this.dash = 0;
    const R = this.R = G.runners[link ? link.who : save.who]; R.skin(link ? link.skin : save.skin[save.who] || 0); R.g.visible = true; R.play('run', 0); this.rider.skin(); this.rider.g.visible = true; this.rider.play('run', 0); G.dabba.g.visible = false; G.food = 60;
  }
  end_() { this.on = 0; this.link = null; if (this.r) this.r.g.visible = false; if (this.box) this.box.visible = false; }
  /** A laddu, straight ahead along your lane. */
  throw() {
    const G = this.G; if (this.fly || G.food < 100 || G.state !== 'run') return; G.food = 0; const o = this.box ||= (() => { const b = new THREE.Mesh(G.wool.N.laddu, M.uber); b.castShadow = true; b.frustumCulled = false; G.gfx.scene.add(b); return b; })(); o.visible = true; o.scale.setScalar(2.4); const T = clamp(this.gap / 38, .35, .9); this.fly = { t: 0, T, lane: Math.round(G.p.x / LANE), a: this.rider.g.position.clone().add(V(0, 1.1, 0)), dodge: !this.link && this.gap > 9 && Math.random() < this.O.dodge }; G.snd.play('jump', { vol: .6, rate: .8 }); this.rider.play('wave', .1); this.rider.body.hit(1); this.link?.throwAt?.(this.fly.lane);
  }
  parcel(dt) {
    const f = this.fly, G = this.G, o = this.box; if (!f) return; f.t += dt; const k = Math.min(1, f.t / f.T), to = G.world.toWorld(G.world.seg, G.p.s + Math.min(this.gap, 40), f.lane * LANE, .5, V()); o.position.lerpVectors(f.a, to, k); o.position.y += Math.sin(Math.PI * k) * (1.2 + this.gap * .05); o.rotation.x += dt * 9; o.rotation.z += dt * 5; if (f.dodge && k > .45 && !f.moved) { f.moved = 1; this.go(f.lane === this.lane ? (this.lane ? 0 : Math.random() < .5 ? -1 : 1) : this.lane); }
    if (k < 1) return; this.fly = null; o.visible = false; G.fx.burst(o.position.clone(), 14, 4, { life: .8, size: .15, type: 4, grav: 13, cols: [[1, .62, .12], [1, .75, .25], [.9, .5, .1]] }, 1.1); if (this.link) return; if (Math.abs(this.x - f.lane * LANE) < 1.15 && this.gap < 42 && this.y < 1.2) { this.stun = this.O.slow; this.hits++; this.R.play('stumble', .06, { once: true, restart: true, speed: 1.1 }); this.R.body.hit(2.6, rand(-1, 1)); G.snd.play('stumble', { vol: .7 }); G.ui.bonus('Direct Hit!', 50); G.run.score += 50; } else G.snd.play('clatter', { vol: .4 });
  }
  go(l) { this.lane = clamp(l, -1, 1); }
  /** One moment of the chase. */
  step(dt) {
    const G = this.G, p = G.p, W = G.world, g = W.seg, L = this.link; if (this.over) return; if (!this.fly) G.food = Math.min(100, G.food + dt * (this.link ? 13 : 11)); this.left -= dt; G.battery = Math.max(3, this.left / this.end * 100); this.parcel(dt);
    if (L) { L.pull(this); if (this.over) return; } else {
      const base = G.level(); this.stun = Math.max(0, this.stun - dt); let vr = base * this.O.k * (this.stun > 0 ? .5 : 1); if (this.gap > 66) vr *= .9; if ((this.cofT = (this.cofT ?? this.O.coffee) - dt) < 0) { this.cofT = this.O.coffee * rand(.8, 1.2); if (this.gap < 40) { this.dash = 1.9; G.ui.line('Coffee! Faster Now', 'ಕಾಫಿ! ಈಗ ಇನ್ನೂ ಜೋರು!', 1); G.snd.play('boost', { vol: .35 }); } } if (this.dash > 0) { this.dash -= dt; vr *= 1.3; if (Math.random() < dt * 40 && this.R.g.visible) G.fx.emit(this.R.g.position.clone().add(V(rand(-.3, .3), rand(.2, 1.4), rand(-.3, .3))), V(0, .4, 0), { life: .45, size: .45, type: 1, col: [1.5, .8, .4], add: true }); } if (this.gap < 9 && this.goner < 3) { this.goner += dt; vr *= 1.06; } this.gap = clamp(this.gap + (vr - G.v) * dt, .4, 90);
    }
    const s = this.s = p.s + this.gap, R = this.R; this.brain(dt, g, s); const seen = !p.arc && s < g.L + 1.5 && (!L || L.same); R.g.visible = seen; if (seen) { W.toWorld(g, s, this.x, this.y, R.g.position); R.g.rotation.y = g.yaw + (this.look || 0); }
    if (!g.away && s > g.L - 4) { g.away = 1; const o = g.opt || []; this.side = L ? L.turn || 0 : o[0] && o[1] ? (Math.random() < .5 ? -1 : 1) : o[0] ? -1 : 1; if (o[0] && o[1]) G.ui.big(this.side < 0 ? 'It Went Left' : 'It Went Right', this.side < 0 ? 'ಎಡಕ್ಕೆ ಹೋಯ್ತು!' : 'ಬಲಕ್ಕೆ ಹೋಯ್ತು!', 'warn'); }
    if ((this.quip -= dt) < 0) { this.quip = rand(9, 15); const q = this.gap < 14 ? [['ಅಜ್ಜಿ, ನನಗೆ ಹಸಿವಿಲ್ಲ!', 'Ajji, I am not hungry!'], ['ಅಯ್ಯೋ, ಅಜ್ಜಿ ಹತ್ರ ಬಂದ್ರು!', 'Oh no, Ajji is close!']] : [['ಅಜ್ಜಿ, ನಾನು ರೋಬೋಟ್!', "Ajji, I'm a robot!"], ['ನನಗೆ ಮೀಟಿಂಗ್ ಇದೆ!', 'I have a meeting!']]; if (seen) { const m = q[Math.random() * 2 | 0]; G.ui.speech(m[0], m[1], R); } }
    if (!L) { if (this.gap < 2.3 && Math.abs(this.x - p.x) < 1.25 && !p.arc && s < g.L - 2) { this.finish(true); return; } if (this.left <= 0) this.finish(false); }
  }
  /** The runner's own eyes and feet. */
  brain(dt, g, s) {
    const G = this.G, R = this.R, L = this.link, v = G.v; if (!L) {
      if ((this.think -= dt) < 0 && this.st === 'run' && s > 4 && s < g.L - 12) { this.think = .12; const w = plan(G.world, g, s, this.lane, v, 1.9, .5); if (w.ok) { const k = w.path.findIndex((l) => l !== this.lane); if (k >= 0 && k < 12) { this.go(this.lane + Math.sign(w.path[k] - this.lane)); this.think = .3; } } if (this.gap < 4 && this.dodgeT <= 0 && Math.abs(this.x - G.p.x) < 1.2) { this.dodgeT = Math.max(.6, 1.15 - this.n * .05); const c = [-1, 1].map((d) => this.lane + d).filter((l) => Math.abs(l) < 2 && !g.obs.some((o) => o.t === 'block' && Math.abs(o.x - l * LANE) < 1.6 && Math.abs(o.s - s) < o.d + 6)); if (c.length) this.go(c[Math.random() * c.length | 0]); } }
      this.dodgeT -= dt; for (const o of g.obs) { const e = o.s - o.d - s; if (e < 0 || e > v * .24 || Math.abs(o.x - this.lane * LANE) > 1.2 || this.st !== 'run') continue; if (o.t === 'jump' || o.t === 'pit') { this.st = 'air'; this.vy = o.t === 'pit' ? 11 : 9.2; R.play(['jump', 'jump_flip', 'vault', 't_front'][Math.random() * 4 | 0], .07, { once: true, restart: true, speed: 1.2 }); } else if (o.t === 'slide') { this.st = 'slide'; this.sl = .7; R.play('slide', .08, { restart: true }); } }
      if (this.st === 'air') { this.vy -= 27 * dt; this.y += this.vy * dt; if (this.y <= 0 && this.vy < 0) { this.y = 0; this.st = 'run'; R.body.land(-9); } } if (this.st === 'slide' && (this.sl -= dt) < 0) this.st = 'run'; if (this.st === 'run' && this.stun <= .2 && !['run', 'stumble'].includes(R.name)) R.play('run', .14); if (this.st === 'run' && R.name === 'stumble' && this.stun <= 0) R.play('run', .2);
      const x0 = this.x; this.x = damp(this.x, this.lane * LANE, 9, dt); R.body.in.vx = dt > 0 ? (this.x - x0) / dt : 0; }
    R.body.in.v = v; R.body.in.on = 1; R.body.in.look = this.gap < 16 && Math.sin(G.time * 1.3) > .55 ? .7 : 0; R.face(this.stun > 0 || this.gap < 12 ? 'scared' : this.gap > 40 ? 'proud' : 'calm'); R.over(clamp((v - 13) / 9, 0, 1) * .7);
  }
  /** Caught, or the food has gone cold. */
  finish(won) {
    const G = this.G; if (this.over) return; this.over = { won, t: 0, s: 0 }; this.took = this.end - this.left; if (this.box) this.box.visible = false; this.fly = null; G.state = 'won'; G.cin = 0; G.stopLoops(); G.endAll(); G.clearAhead(26); G.ui.turnHint(null); G.ui.show('none'); G.combo = 0; G.coast = G.v; G.stopS = Math.min(G.p.s + (won ? 5 : 9), G.world.seg.L - 7); G.p.st = 'run'; G.snd.play(won ? 'fanfare' : 'down'); if (won && !this.link) { save.hunt = Math.max(save.hunt || 0, this.n); if (!save.huntT || this.took < save.huntT) save.huntT = +this.took.toFixed(1); this.pay = huntPay(this.n); G.run.coins += this.pay; store(); } else this.pay = 0;
  }
  /** One lunch box: a short scene either way. */
  scene(dt) {
    const G = this.G, O = this.over, p = G.p, W = G.world, g = W.seg, R = this.R, D = this.rider, t = O.t += dt; G.roll(dt); p.y = damp(p.y, 0, 9, dt); W.toWorld(g, p.s, p.x, p.y, D.g.position); D.g.rotation.y = damp(D.g.rotation.y, G.yaw, 6, dt); D.v = G.coast; const sd = p.x > .6 ? -1 : 1, at = (n, T) => O.s === n && t >= T && ((O.s = n + 1), true);
    if (O.won) { const gx = p.x + sd * .35, gs = p.s + 2.15; this.gap = damp(this.gap, gs - p.s, 4, dt); this.x = damp(this.x, gx, 4, dt); this.y = damp(this.y, 0, 9, dt); R.g.visible = true; W.toWorld(g, p.s + this.gap, this.x, this.y, R.g.position); this.turn = damp(this.turn || 0, t > .5 ? Math.PI : 0, 6, dt); R.g.rotation.y = G.yaw + this.turn;
      if (at(0, .1)) { R.play('run', .2, { speed: .7 }); R.face('scared'); } if (at(1, .9)) { R.play('shrug', .25, { once: true, restart: true }); R.face('tired'); G.ui.speech('ಸರಿ ಸರಿ, ಅಜ್ಜಿ! ಡಬ್ಬಿ ಕೊಡಿ!', 'All right, Ajji! Give me the box!', R); D.play('namaste', .2); G.snd.play('steel', { vol: .6 }); } if (at(2, 2.3)) { D.play('cheer', .2); G.ui.speech('ನನ್ ಬಂಗಾರ! ಪೂರ್ತಿ ತಿನ್ನು!', 'My golden child! Eat all of it!', D); G.snd.play('happy'); G.confetti(D.g.position, 80); G.snd.layers({ drone: .8, lead: .9, mridangam: .9, bass: .7, drums: .6 }); } if (R.done && t > 2.5) { R.play('idle', .3); R.face('calm'); } }
    else { this.gap += dt * Math.max(0, 12 - t * 2); const s = p.s + this.gap; R.g.visible = s < g.L; W.toWorld(g, s, this.x = damp(this.x, 0, 2, dt), 0, R.g.position); R.g.rotation.y = G.yaw; if (at(0, .5)) { D.play('sad', .3); G.ui.speech('ಊಟ ತಣ್ಣಗಾಯ್ತು... ಬಿಸಿ ಮಾಡಿ ತರ್ತೀನಿ!', 'It has gone cold... I will warm it up and come!', D); G.snd.play('sad', { vol: .7 }); G.snd.layers({ drone: .5 }, .5); } }
    const wide = G.gfx.cam.aspect > 1, k = Math.min(1, t / 3.5), a = Math.sin(t * .4) * .2; if (O.won) G.cut(p.x + sd * (2.6 + a), 1.5, p.s + (wide ? 5.6 : 6.4) - k * .5, p.x, .85, p.s + .7, wide ? 42 : 52); else G.cut(p.x - 1.9 + a, 1.25, p.s + 3.9, p.x, .7, p.s, wide ? 40 : 50); W.update(p.s, dt, 11);
    if (this.link) return; if (at(O.won ? 3 : 1, O.won ? 3.9 : 2.6)) { G.kind = O.won ? 'win' : 'cold'; G.settle(); const r = G.result; r.hunt = { n: this.n, won: O.won, took: this.took, pay: this.pay, hits: this.hits }; G.ui.show('over', r); }
  }
  /** Round a corner: the right way keeps the runner in sight. */
  turned(d, late) { const G = this.G; if (!this.link) { if (this.side && d !== this.side) { this.gap = Math.min(80, this.gap + 18); G.ui.big('Wrong Way', 'ಆ ಕಡೆ ಹೋದ್ರು!', 'warn'); } else if (late) this.gap = Math.min(80, this.gap + 6); } this.side = 0; }
  /** A bump: no run ends here, it only costs time. */
  hit(o) { const G = this.G, p = G.p; if (G.time - (this.bT ?? -9) < .45) return; this.bT = G.time; p.inv = 1.1; G.v *= .35; G.stum = 1; G.combo = 0; this.rider.body.hit(3); this.rider.play('stumble', .05, { restart: true }); G.shake = Math.max(G.shake, .3); G.snd.play('clatter', { vol: .8 }); navigator.vibrate?.(40); if (o && !['pit', 'gate', 'rail', 'wall'].includes(o.t)) G.world.knock(o, Math.sign(o.x - p.x) || 1); G.ui.bonus('Bump!'); }
}
