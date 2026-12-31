/** Ajji: she chases the runner with a lunch box, because nobody has eaten. This file holds her, her washing lines, her sweaters, and what happens when she catches up. */
import * as THREE from 'three';
import { Actor } from './actors.js';
import { M } from './materials.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), ease = (k) => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }, pick = (L) => L[Math.floor(Math.random() * L.length)];
/** What the game calls a movement, and the clip that shows it. */
const CLIP = { chase: 'run', drive: 'run', idle: 'stand', serve: 'offer', bump: 'trip', tumble: 'trip', grab: 'cheer', sad: 'worry' }, NOBOX = new Set(['pinch', 'wrap', 'cheer']);
export class Ajji extends Actor {
  constructor(gltf) { super(gltf); this.root.rotation.y = Math.PI; this.root.scale.setScalar(1.13); this.root.traverse((o) => { if (!o.isMesh) return; o.material = M.uber; const n = o.name + ' ' + (o.parent?.name || ''); if (/tiffin/.test(n)) this.box = o; if (/spoon/.test(n)) this.spoon = o; }); this.spoon.visible = false; }
  paint() {}
  play(n, fade = .12, o = {}) { const c = 'ajji_' + (CLIP[n] || n), a = super.play(c, fade, o); this.name = n; this.clip = c; this.pace = o.speed || 1; this.box.visible = !NOBOX.has(CLIP[n] || n); this.spoon.visible = n === 'feed'; return a; }
  /** Small quick steps, more of them the faster she goes; standing still she stands. */
  update(dt, v) { if (this.clip === 'ajji_run') { const go = v > .4, a = this.clips.ajji_run, b = this.clips.ajji_stand; if (go !== this.going) { this.going = go; const [x, y] = go ? [a, b] : [b, a]; x.reset().setEffectiveWeight(1).play(); x.enabled = true; this.cur = x; y.crossFadeTo(x, .18, false); } if (go) a.timeScale = clamp(v / 10.5, .62, 1.75) * this.pace; } else this.going = undefined; this.mixer.update(dt); }
}

export const SAY = {
  chase: [['ಊಟ ಆಯ್ತಾ?', 'Oota aayta? Have you eaten?'], ['ಕಂದ, ನಿಲ್ಲು!', 'Kanda, wait!'], ['ಎಷ್ಟು ಸಣ್ಣ ಆಗಿದ್ದೀಯ!', 'So thin!'], ['ಮೊದಲು ಊಟ ಮಾಡು!', 'Eat first!'], ['ಡಬ್ಬಿ ಮರೆತೆ!', 'You forgot your lunch box!'], ['ಒಂದೇ ತುತ್ತು!', 'Just one bite!'], ['ಬಿಸಿ ಬಿಸಿ ಇದೆ!', 'It is still hot!']],
  bump: [['ಅಯ್ಯೋ, ನನ್ ಚಪ್ಪಲಿ!', 'Ayyo, my shoe!'], ['ಲಾಡು ಬಿತ್ತು!', 'My laddus!'], ['ಅಯ್ಯಯ್ಯೋ!', 'Ayyayyo!'], ['ನನಗೇನೂ ಆಗಿಲ್ಲ!', 'I am fine!']],
};
const got = ['ಸಿಕ್ಕಿಬಿಟ್ಟೆ! ಊಟ ಆಯ್ತಾ?', 'Got you! Oota aayta?'];
export const ENDS = { hit: { say: got, why: 'Stopped by a crash' }, grab: { say: got, why: 'Stumbled while Ajji was close' }, gate: { say: ['ಗೇಟ್ ಮುಚ್ಚಿತ್ತಲ್ಲ, ಕಂದ!', 'The gate was closed, kanda!'], why: 'Stopped by a closed gate' }, turn: { soft: 1, say: ['ದಾರಿ ತಪ್ಪಿತಾ? ಬಾ, ಊಟ ಮಾಡು!', 'Lost? Come, eat first!'], why: 'Missed a turn' }, slow: { soft: 1, say: ['ಸುಸ್ತಾಯ್ತಾ, ಕಂದ?', 'Tired, kanda?'], why: 'Too low on battery to get away' }, jam: { say: ['ಬಾ, ಕೆಳಗೆ ಬಾ! ಊಟ ಆಯ್ತಾ?', 'Come down! Oota aayta?'], why: 'Fell into the traffic with no lives left' }, accept: { soft: 1, say: ['ಜಾಣ ಮಗು! ಬಾ, ಊಟ ಮಾಡು!', 'Good child! Come and eat!'], why: 'You stopped for lunch' } };
export const SCENES = ['spoon', 'sweater', 'pinch'];
/** Where a shorter repeat of each ending starts, which beat comes next, and how fast it plays. */
export const BRIEF = { spoon: [4.3, 2, 1.1], sweater: [4.1, 2, 1.15], pinch: [0, 0, 1.25], lunch: [2.3, 1, 1.1] };
/** How long each ending is, in full. */
export const LENGTH = { spoon: 13.6, sweater: 13.6, pinch: 11.6, lunch: 13.8 };
/** How far from the runner she stops, in each ending. */
const REACH = { spoon: 1.02, sweater: .8, pinch: .56, lunch: 1.15 };
const BACK = { spoon: [10.8, .12], sweater: [8.3, .2], pinch: [8.4, .26] };   // when she lets go she takes a small step back: [second, metres]
export const reach = (k, u = 0) => (REACH[k] ?? 1.6) + (BACK[k] ? BACK[k][1] * ease((u - BACK[k][0]) / .7) : 0);

const TOUCH = /^(pinch|wrap|feed)$/, HANDS = /^(hand|arm2|prop)/;
/** Two people never stand in the same place. A few hundred points of each body, taken as it is posed right now, tell how far the second one has to step back so that nothing passes through anything. Hands may touch: that is what they are for. */
export class Room {
  constructor() { this.C = new Map(); this.v = V(); this.back = 0; }
  /** Points to watch on a body. free: bones that may touch the other one. */
  pick(a, free) {
    const L = []; let all = 0; a.root.traverse((o) => { if (o.isMesh && o.geometry.attributes.position.count > 11) { let on = true; for (let p = o; p && p !== a.root; p = p.parent) if (!p.visible) on = false; if (on && !o.material?.transparent) { L.push(o); all += o.geometry.attributes.position.count; } } }); const key = !!free + L.map((o) => o.uuid + o.geometry.uuid).join(), was = this.C.get(a); if (was?.key === key) return was;
    const P = [], step = Math.max(1, Math.floor(all / 1000)); let k = 0; for (const o of L) { const G = o.geometry.attributes, n = G.position.count, B = o.isSkinnedMesh ? o.skeleton.bones : null; for (let i = 0; i < n; i++) { if (k++ % step) continue; if (B && free) { let w = 0, b = 0; for (let j = 0; j < 4; j++) { const q = G.skinWeight.getComponent(i, j); if (q > w) { w = q; b = G.skinIndex.getComponent(i, j); } } if (free.test(B[b]?.name || '')) continue; } P.push(o, i); } } const r = { key, P }; this.C.set(a, r); return r;
  }
  /** Metres that b, who stands behind a on a line along f, has to step back. c: any point near both. */
  need(a, b, f, c) {
    const A = this.pick(a), B = this.pick(b, TOUCH.test(b.name) ? HANDS : null), S = .1, near = new Map(), v = this.v, put = (P, far) => { for (let i = 0; i < P.length; i += 2) { const o = P[i]; if (o.isSkinnedMesh) o.getVertexPosition(P[i + 1], v); else v.fromBufferAttribute(o.geometry.attributes.position, P[i + 1]); v.applyMatrix4(o.matrixWorld); const x = v.x - c.x, z = v.z - c.z, d = x * f.x + z * f.y, s = Math.round((x * -f.y + z * f.x) / S), y = Math.round(v.y / S); far(s, y, d); } }; a.g.updateMatrixWorld(true); b.g.updateMatrixWorld(true);
    put(A.P, (s, y, d) => { for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const k = (s + i + 60) * 100 + y + j + 10, q = near.get(k); if (q === undefined || d < q) near.set(k, d); } }); let m = 0; put(B.P, (s, y, d) => { const q = near.get((s + 60) * 100 + y + 10); if (q !== undefined && d - q > m) m = d - q; }); return Math.min(2.4, m ? m + .025 : 0);
  }
  /** Step back at once when it is needed, come closer again without hurry. */
  keep(a, b, f, c, dt) { const q = this.need(a, b, f, c), n = q > 0 ? Math.min(2.4, q + Math.max(0, q - (this.was || 0))) : 0; this.was = q;   /* a moving arm is a little further on by the time it is seen */ this.back = n > this.back ? n : this.back + (n - this.back) * (1 - Math.exp(-3 * dt)); b.g.position.x -= f.x * this.back; b.g.position.z -= f.y * this.back; return this.back; }
}

/** A sweater and a monkey cap for each runner, hung on the same bones that move the runner. */
export class Woollies {
  constructor(kit, runners) {
    this.S = {}; const N = {}; kit.scene.traverse((o) => { if (o.isMesh) N[o.name] = o.geometry; else if (o.children[0]?.isMesh) N[o.name] = o.children[0].geometry; }); this.N = N;
    for (const [w, R] of Object.entries(runners)) {
      let sk = null; R.root.traverse((o) => { if (!sk && o.isSkinnedMesh && ['head', 'foreL', 'chest'].every((n) => o.skeleton.bones.some((b) => b.name === n))) sk = o.skeleton; }); if (!sk) continue;
      const hang = (g, bone, k) => { const i = sk.bones.findIndex((b) => b.name === bone), m = new THREE.Mesh(N[g], M.uber); m.matrixAutoUpdate = false; m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.visible = false; m.userData.keep = 1; m.name = 'wool'; sk.bones[i].add(m); return { m, inv: sk.boneInverses[i], k }; };
      this.S[w] = [hang(`sw_${w}_body`, 'chest', 'body'), ...['L', 'R'].flatMap((d) => [hang(`sw_${w}_arm${d}`, 'arm' + d, 'arm'), hang(`sw_${w}_fore${d}`, 'fore' + d, 'arm')]), hang(`cap_${w}`, 'head', 'cap')];
    }
  }
  /** a: how far the sweater is down (0 to 1). b: the same for the cap. */
  wear(who, a, b) { for (const q of this.S[who] || []) { const k = q.k === 'cap' ? b : q.k === 'arm' ? clamp((a - .62) / .3, 0, 1) : a; q.m.visible = k > 0; if (k <= 0) continue; const e = ease(k), pop = 1 + .14 * Math.sin(clamp(k, 0, 1) * Math.PI), T = this._t ||= new THREE.Matrix4(); T.makeTranslation(0, (1 - e) * (q.k === 'cap' ? .42 : q.k === 'body' ? .5 : 0), 0); if (q.k !== 'arm') { this._s ||= new THREE.Matrix4(); T.multiply(this._s.makeScale(pop, 1, pop)); } q.m.matrix.copy(q.inv).multiply(T); q.m.matrixWorldNeedsUpdate = true; } }
  off() { for (const w in this.S) for (const q of this.S[w]) q.m.visible = false; }
}

/** The four things that happen when she catches somebody. u: seconds into the scene. G is the game. */
export function lunch(G, u, dt, side) {
  const R = G.R, D = G.dabba, at = (n, t) => u > t && G.sc === n && (G.sc = n + 1), me = (kn, en) => { G.ui.speech(kn, en, R); G.snd.play('say3', { vol: .4, rate: 1.3 }); }, aj = (kn, en) => G.say('chase', [kn, en]), once = { once: true, restart: true }, k = G.scene, puff = (n) => { const q = R.head.getWorldPosition(V()); for (let i = 0; i < n; i++) G.fx.emit(V(q.x + (Math.random() - .5) * .16, q.y + .2, q.z + (Math.random() - .5) * .16), V((Math.random() - .5) * .3, .9, (Math.random() - .5) * .3), { life: 1.1, size: .16, grow: .5, col: [1, 1, 1], a: .34 }); };
  if (k === 'spoon') {
    if (at(0, 0)) { R.play('idle', .4); D.play('sad', .3); aj('ಎಷ್ಟು ಸಣ್ಣ ಆಗಿದ್ದೀಯ!', 'Look at you. So thin!'); }
    if (at(1, 2.3)) { R.play('shrug', .3, once); me('ಅಜ್ಜಿ, ನಾನು ರೋಬೋಟ್!', "Ajji, I'm a robot!"); }
    if (at(2, 4.4)) { D.play('feed', .15, once); aj('ಆದ್ರೆ ಏನು? ಆ ಅನ್ನು!', 'So what? Say aaa!'); }
    if (at(3, 5.5)) { G.snd.play('steel', { vol: .8, rate: 1.5 }); R.play('nope', .15, once); G.tap = .35; }
    if (at(4, 6.6)) me('ಅಜ್ಜಿ, ನನಗೆ ಬಾಯೇ ಇಲ್ಲ!', "Ajji, I don't have a mouth!");
    if (at(5, 8.8)) { D.play('sad', .3); R.play('idle', .4); aj('ಅಯ್ಯೋ! ಯಾರು ಹೀಗೆ ಮಾಡಿದ್ದು?', 'Ayyo! Who made you like this?'); }
    if (at(6, 11.4)) { D.play('serve', .3); R.play('shrug', .3, once); aj('ಸರಿ, ದಾರಿಯಲ್ಲಿ ತಿನ್ನು!', 'Fine. Eat it on the way!'); } if (at(7, 13.6)) R.play('idle', .4);
  } else if (k === 'sweater') {
    if (at(0, 0)) { R.play('idle', .4); D.play('sad', .3); aj('ಚಳಿ ಆಗ್ತಿಲ್ವಾ, ಕಂದ?', "Aren't you cold, kanda?"); }
    if (at(1, 2.2)) { R.play('shrug', .3, once); me('ಅಜ್ಜಿ, 38 ಡಿಗ್ರಿ ಇದೆ!', 'Ajji, it is 38 degrees!'); }
    if (at(2, 4.2)) { R.play('idle', .25); D.play('wrap', .2, { ...once, speed: .8 }); aj('ಅದಕ್ಕೇ ಸ್ವೆಟರ್ ತಂದೆ!', 'So I brought a sweater!'); G.snd.play('slide', { vol: .5, rate: .8 }); }
    if (at(3, 6.9)) { D.play('wrap', .2, { ...once, speed: 1.1 }); aj('ಟೋಪಿನೂ ಇದೆ!', 'And a cap!'); } if (at(4, 7.7)) { G.snd.play('steel', { vol: .5, rate: 1.7 }); G.tap = .25; }
    if (at(5, 9)) { D.play('grab', .3); aj('ಎಷ್ಟು ಚೆಂದ ಕಾಣ್ತೀಯ!', 'Now you look so nice!'); G.snd.play('chime', { vol: .4 }); }
    if (at(6, 11.2)) { R.play('run_tired', .4, { speed: .45 }); me('ಯಾರಾದ್ರೂ ಫ್ಯಾನ್ ಹಾಕಿ!', 'Somebody, please, a fan!'); } if (at(7, 13.4)) R.play('idle', .5);
    if (u > 10.4 && Math.random() < dt * 14) puff(1); G.wool.wear(R.who, clamp((u - 4.7) / 1.5, 0, 1), clamp((u - 7.1) / .6, 0, 1));
  } else if (k === 'pinch') {
    if (at(0, 0)) { R.play('idle', .4); D.play('pinch', .25, { restart: true }); aj('ನನ್ ಬಂಗಾರ! ಎಷ್ಟು ಉದ್ದ ಆಗಿದ್ದೀಯ!', 'My golden child! So tall now!'); }
    if (at(1, 2.6)) me('ಅಜ್ಜಿ, ನನ್ನನ್ನ ಇಷ್ಟೇ ಉದ್ದ ಮಾಡಿದ್ದು!', 'Ajji, I was built this tall!');
    if (at(2, 5)) aj('ಕೆನ್ನೆ ಮಾತ್ರ ಎಷ್ಟು ಗಟ್ಟಿ!', 'But such hard cheeks!'); if (at(3, 7.2)) me('ಅದು ಸ್ಟೀಲ್, ಅಜ್ಜಿ!', 'That is steel, Ajji!');
    if (at(4, 9.2)) { D.play('sad', .3); R.play('shrug', .3, once); aj('ಸರಿಯಾಗಿ ತಿನ್ನಲ್ಲ, ಅದಕ್ಕೇ!', 'Because you never eat!'); } if (at(5, 11.4)) { R.play('idle', .4); D.play('serve', .3); }
    if (u > .7 && u < 9) { const b = Math.floor(u * 3.3); if (b !== G.sq) { G.sq = b; if (b % 4 < 2) G.snd.play('steel', { vol: .16, rate: 2.1 + (b % 2) * .25 }); } G.tap = Math.max(G.tap || 0, .12); }
  } else {   // she knew all along
    if (at(0, 0)) { R.play('run_tired', .4, { speed: .5 }); D.play('serve', .3); aj('ಸುಸ್ತಾಯ್ತಾ? ತಗೋ, ಡಬ್ಬಿ ತೆಗಿ.', 'Tired? Here, open the box.'); } if (at(1, 2.4)) { R.play('shrug', .3, once); me('ಅಜ್ಜಿ, ನಾನು ತಿನ್ನಲ್ಲ...', "Ajji, you know I don't eat..."); }
    if (at(2, 4.6)) { G.snd.play('battery', { vol: .8 }); G.snd.play('chime', { vol: .5 }); D.box.getWorldPosition(G.cellAt = V()); } if (at(3, 5.4)) { R.play('victory', .25, once); me('ಬ್ಯಾಟರಿ?!', 'A battery?!'); }
    if (at(4, 7.6)) { D.play('sad', .3); R.play('idle', .4); aj('ನೀನೇನು ತಿಂತೀಯ ಅಂತ ಗೊತ್ತಿಲ್ವಾ ನನಗೆ?', 'You think I do not know what you eat?'); } if (at(5, 10.6)) { R.play('namaste', .35, once); me('ಥ್ಯಾಂಕ್ಸ್, ಅಜ್ಜಿ.', 'Thank you, Ajji.'); } if (at(6, 12.8)) { D.play('grab', .3); R.play('idle', .4); }
    const c = G.props.battery; if (c) { const a = clamp((u - 4.6) / 1.1, 0, 1); c.visible = u > 4.6 && u < 7.4; if (c.visible) { const p = D.g.position.clone().lerp(R.g.position, .3 + .42 * ease(a)); c.position.set(p.x, 1.0 + .42 * ease(a) + Math.sin(u * 4) * .02, p.z); c.rotation.y = u * 3; c.scale.setScalar(.7); if (Math.random() < dt * 30) G.fx.emit(c.position.clone().add(V((Math.random() - .5) * .4, (Math.random() - .5) * .4, (Math.random() - .5) * .4)), V(0, .5, 0), { life: .7, size: .07, add: true, col: [.4, 2.4, .9] }); } }
  }
  G.who = null; void side;
}
export { pick };
