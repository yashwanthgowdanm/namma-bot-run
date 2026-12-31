import * as THREE from 'three';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';
import { M, patch, skinMaterials } from './materials.js';
import { Tumble } from './tumble.js';
import { Body } from './body.js';
import { MeshoptSimplifier } from 'meshoptimizer/simplifier';

const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion();
const v1 = V(), v2 = V(), v3 = V(), q1 = Q(), q2 = Q(), UP = new THREE.Vector3(0, 1, 0);

/** Live cloth/hair/earring motion on top of the baked clips. */
class Springs {
  constructor(root, chains) { this.j = []; for (const [names, len, stiff, drag, grav] of chains) names.forEach((n, i) => { const b = root.getObjectByName(n); if (!b) return; const nx = names[i + 1] && root.getObjectByName(names[i + 1]); const L = nx ? nx.position.length() : len; this.j.push({ b, L, stiff: stiff * (1 - i * .14), drag, grav, rest: b.quaternion.clone(), cur: null, prev: V() }); }); this.last = V(); }
  reset() { for (const j of this.j) j.cur = null; }
  update(dt, wind, origin) {
    dt = Math.min(dt, .033); const mv = v3.copy(origin).sub(this.last); this.last.copy(origin); if (mv.lengthSq() > 30) this.reset(); const mvc = mv.clone(); const t = performance.now() * .001;
    for (const j of this.j) { const b = j.b, p = b.parent; b.quaternion.copy(j.rest); b.updateWorldMatrix(false, false); const pos = v1.setFromMatrixPosition(b.matrixWorld); p.matrixWorld.decompose(v2, q1, new THREE.Vector3()); const rq = q1.clone().multiply(j.rest); const ax = UP.clone().applyQuaternion(rq);
      if (!j.cur) { j.cur = pos.clone().addScaledVector(ax, j.L); j.prev.copy(j.cur); } else { j.cur.add(mvc); j.prev.add(mvc); }
      const nx = j.cur.clone().add(j.cur.clone().sub(j.prev).multiplyScalar(1 - j.drag)).addScaledVector(ax, j.stiff * dt); nx.y -= j.grav * dt; nx.addScaledVector(wind, dt); nx.x += Math.sin(t * 11 + pos.y * 9) * wind.length() * dt * .16; nx.y += Math.sin(t * 9 + pos.y * 14) * wind.length() * dt * .1;
      nx.sub(pos).normalize(); const dot = nx.dot(ax); if (dot < -.35) nx.addScaledVector(ax, -.35 - dot).normalize(); j.prev.copy(j.cur); j.cur.copy(pos).addScaledVector(nx, j.L);
      q2.setFromUnitVectors(ax, nx); b.quaternion.copy(q1.invert().multiply(q2).multiply(rq)); b.updateWorldMatrix(false, false); }
  }
}

const SK = 12, SKN = /^acc_(saree|langa|kachche|kupya|jubba|achkan|lungi|chele|rain)$/, ANG = [...Array(SK)].map((_, c) => c / SK * 2 * Math.PI);
/** Cloth below the waist. Twelve strips hang from the hips; each joint swings in and out on a damped spring, is dragged by the
 *  wind, and is pushed clear of the thighs and shins, so a full-length saree opens with the stride and closes again. */
class Skirt {
  constructor(root) {
    this.hips = root.getObjectByName('hips'); this.root = root; this.b = ANG.map((_, c) => { const l = []; for (let i = 0; i < 6; i++) { const b = root.getObjectByName(`sk${c}_${i}`); if (!b) break; l.push(b); } return l; }); if (!(this.n = this.b[0].length)) return;
    root.updateMatrixWorld(true); const inv = this.hips.matrixWorld.clone().invert(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = V();
    this.c = this.b.map((l) => { const P = l.map((b) => V().setFromMatrixPosition(m.multiplyMatrices(inv, b.matrixWorld))), d = P[1].clone().sub(P[0]); return { l, p0: P[0], L: d.length(), rest: l.map((b) => b.quaternion.clone()), hq: l.map((b) => { m.multiplyMatrices(inv, b.matrixWorld).decompose(s, q, s.clone()); return q.clone(); }), d0: d.normalize(), th: new Float32Array(this.n), w: new Float32Array(this.n) }; });
    // hips-space axes: down, and outward for each strip
    this.dn = this.c.reduce((a, c) => a.add(c.d0), V()).normalize(); for (const c of this.c) { c.o = c.d0.clone().addScaledVector(this.dn, -c.d0.dot(this.dn)).normalize(); c.t0 = Math.atan2(c.d0.dot(c.o), c.d0.dot(this.dn)); c.t = this.dn.clone().cross(c.o).normalize(); c.ax = c.hq.map((h) => c.t.clone().applyQuaternion(h.clone().invert())); c.th.fill(c.t0); }
    this.leg = ['thighL', 'shinL', 'footL', 'toeL', 'thighR', 'shinR', 'footR', 'toeR'].map((n) => root.getObjectByName(n)); this.q = [...Array(20)].map(V); this.R = [.1, .092, .085, .082, .08, .08, .145, .145, .135, .15]; this.R.push(...this.R); this.need = this.c.map(() => new Float32Array(this.n)); this.foot = this.c[0].p0.dot(this.dn) + this.c[0].L * this.n;
  }
  reset() { if (this.n) for (const c of this.c) { c.th.fill(c.t0); c.w.fill(0); } }
  update(dt, wind, floor) {
    if (!this.n) return; const H = this.hips.matrixWorld, inv = skM.copy(H).invert(), Q = this.q, k = V;
    for (let s = 0; s < 2; s++) { const a = skA.setFromMatrixPosition(this.leg[s * 4].matrixWorld).applyMatrix4(inv), b = skB.setFromMatrixPosition(this.leg[s * 4 + 1].matrixWorld).applyMatrix4(inv), c = skC.setFromMatrixPosition(this.leg[s * 4 + 2].matrixWorld).applyMatrix4(inv), o = s * 10, t = skU.setFromMatrixPosition(this.leg[s * 4 + 3].matrixWorld).applyMatrix4(inv); Q[o].copy(a).lerp(b, .3); Q[o + 1].copy(a).lerp(b, .65); Q[o + 2].copy(b); Q[o + 3].copy(b).lerp(c, .3); Q[o + 4].copy(b).lerp(c, .6); Q[o + 5].copy(b).lerp(c, .85); Q[o + 6].copy(c); const sd = skW.copy(c).sub(b).normalize(); t.addScaledVector(sd, .03); Q[o + 7].copy(t); Q[o + 8].copy(t).lerp(c, -.6); Q[o + 9].copy(c).addScaledVector(sd, .075).addScaledVector(skG.copy(c).sub(t), .45); }
    const e = H.elements, sc = Math.hypot(e[4], e[5], e[6]) || 1, up = skU.set(e[1], e[5], e[9]).divideScalar(sc); // world up seen from the hips
    const wl = skW.copy(wind).transformDirection(inv).multiplyScalar(wind.length()), g = skG.copy(this.dn); { const t = -up.dot(this.dn); if (t > .25) g.lerp(skA.copy(up).negate(), .55).normalize(); }
    const need = this.need, n = this.n;
    // points 6 to 9 of each leg are the shoe: it is wide, and the cloth is flat between two strips, so both strips have to make way for it
    let tug = 0; for (let c = 0; c < SK; c++) { const C = this.c[c], p = skP.copy(C.p0); for (let i = 0; i < n; i++) { let m = -1; const left = C.L * (n - i) + .06; for (let j = 0; j < 20; j++) { if (j % 10 > 6 && Q[j].dot(this.dn) > this.foot) continue; const q = skA.copy(Q[j]).sub(p), out = q.dot(C.o), lat = Math.abs(q.dot(C.t)) / (1 + 2.2 * Math.max(0, out)), ft = j % 10 > 5; if (lat > (ft ? .28 : .2)) continue; const dn = q.dot(this.dn), d = Math.hypot(dn, out); if (d > left || d < .05 || (dn < 0 && out < 0)) continue; const f = 1 - Math.max(0, lat - (ft ? .13 : .09)) / (ft ? .15 : .11), a = Math.atan2(out + (this.R[j] + (ft ? .015 : 0)) * f, Math.max(dn, -.2)); if (a > m) m = a; } need[c][i] = m; const th = Math.max(C.t0, m); p.addScaledVector(C.o, Math.sin(th) * C.L).addScaledVector(this.dn, Math.cos(th) * C.L); if (i === n - 1) tug += Math.max(0, m - C.t0) / SK; } }
    const st = Math.min(dt, .033);
    for (let c = 0; c < SK; c++) { const C = this.c[c], A = need[(c + 1) % SK], B = need[(c + SK - 1) % SK]; const gt = Math.atan2(g.dot(C.o), Math.max(.2, g.dot(this.dn))), push = wl.dot(C.o); skP.copy(C.p0);
      for (let i = 0; i < n; i++) { const lo = Math.max(need[c][i], (A[i] + B[i]) * .5 - .04), tgt = C.t0 + gt * .8 - tug * .32 + push * .012 * (1 + i * .5); let w = C.w[i], t = C.th[i]; w += ((tgt - t) * 70 - w * (9 - i)) * st; t += w * st; if (t < lo) { w = Math.max(w, Math.min(4, (lo - t) / Math.max(st, .008) * .35)); t = lo; } if (t > 2) { t = 2; w = 0; }
        // stay above the ground
        skA.copy(skP).addScaledVector(C.o, Math.sin(t) * C.L).addScaledVector(this.dn, Math.cos(t) * C.L); const y = skB.copy(skA).applyMatrix4(H).y; if (y < floor) { const t2 = t + Math.min(.9, (floor - y) / (C.L * Math.max(.25, Math.sin(t) + .25))); t = Math.min(2, t2); w = 0; skA.copy(skP).addScaledVector(C.o, Math.sin(t) * C.L).addScaledVector(this.dn, Math.cos(t) * C.L); }
        C.th[i] = t; C.w[i] = w; skP.copy(skA); const dlt = t - (i ? C.th[i - 1] : C.t0); C.l[i].quaternion.copy(C.rest[i]).multiply(skQ.setFromAxisAngle(C.ax[i], dlt)); } }
  }
}
const skM = new THREE.Matrix4(), skQ = new THREE.Quaternion(), [skA, skB, skC, skU, skW, skG, skP] = [...Array(7)].map(() => new THREE.Vector3());

/** Lighter triangle lists for actors while they are small on screen (vertices are shared with the full model). */
export async function lighten(gltf, err) { await MeshoptSimplifier.ready; const G = new Set(); gltf.scene.traverse((o) => o.isMesh && G.add(o.geometry) && (o.geometry.userData.cloth = /saree|langa|kachche|pallu|davani|choli|kupya|chele|jubba|achkan|shalya|hoodie|bomber|rain|jersey|jacket|shirt|tee|coat|trousers|shorts|lungi/.test(o.name) || /saree|langa|kachche|pallu|davani|choli|kupya|chele|jubba|achkan|shalya|hoodie|bomber|rain|jersey|jacket|shirt|tee|coat|trousers|shorts|lungi/.test(o.parent?.name))); for (const g of G) { const p = g.attributes.position, P = p.isInterleavedBufferAttribute ? Float32Array.from({ length: p.count * 3 }, (_, i) => p.getComponent(i / 3 | 0, i % 3)) : p.array; const [ix] = MeshoptSimplifier.simplify(new Uint32Array(g.index.array), P, 3, 0, g.userData.cloth ? err * .3 : err, ['Prune', 'ErrorAbsolute']); if (ix.length < 30) continue; const l = new THREE.BufferGeometry(); for (const a in g.attributes) l.setAttribute(a, g.attributes[a]); l.setIndex(new THREE.BufferAttribute(ix.slice(), 1)); l.boundingSphere = g.boundingSphere; g.userData.light = l; l.userData.full = g; } }
const clampN = (v, a, b) => Math.max(a, Math.min(b, v));
const STRIDE = new Set(['run', 'sprint', 'run_tired', 'look_back', 'strafe_L', 'strafe_R', 'curve_L', 'curve_R']);
const NEAT = new Set([...STRIDE, 'walk', 'wallrun_L', 'wallrun_R', 'push', 'stumble', 'startle', 'sneak', 'land', 'jump', 'jump_star', 'jump_spin', 'fall', 'vault', 'pickup', 'grind', 'drive']);
class Actor {
  detail(full) { if (this.full === full) return; this.full = full; this.root.traverse((o) => { if (o.isMesh) o.geometry = full ? o.geometry.userData.full || o.geometry : o.geometry.userData.light || o.geometry; }); }
  constructor(gltf) { this.root = SkeletonUtils.clone(gltf.scene); this.g = new THREE.Group(); this.g.add(this.root); this.mixer = new THREE.AnimationMixer(this.root); this.clips = {}; for (const c of gltf.animations) this.clips[c.name] = this.mixer.clipAction(c); this.cur = null; this.root.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; } }); }
  play(n, fade = .12, { once = false, speed = 1, restart = false, from = 0 } = {}) { const a = this.clips[n]; if (!a) return; if (this.cur === a && !restart) { a.timeScale = speed; return a; } a.reset(); a.time = from; a.timeScale = speed; a.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, Infinity); a.clampWhenFinished = once; a.enabled = true; a.setEffectiveWeight(1); if (this.cur && this.cur !== a && fade > 0) { a.play(); this.cur.crossFadeTo(a, fade, false); } else { if (this.cur && this.cur !== a) this.cur.stop(); a.play(); } this.cur = a; this.name = n; return a; }
  /** Change between running clips without breaking stride: the new clip starts at the same point of the step. */
  gait(n, fade, speed) { const c = this.cur, k = c && c.isRunning() ? c.time / c.getClip().duration : 0, a = this.clips[n]; if (c === a) { a.timeScale = speed; return a; } return this.play(n, fade, { speed, from: STRIDE.has(this.name) ? k * a.getClip().duration : 0 }); }
  get done() { return this.cur && !this.cur.isRunning(); }
}

export const SKINS = {
  kavya: [
    { id: 'silk', name: 'Mysuru Silk', price: 0, shell: '#f7f1e6', shell2: '#c2185b', silk: ['mysuru', '#960b4e', '#700839', '#ffffff'], silk2: ['mysuruP', '#960b4e', '#840b46', '#ffffff'], silk3: ['khana', '#9c0d51', '#960b4e', '#960b4e'], low: '#8c0c4a', glow: '#5ff0ff', acc: ['saree', 'pallu', 'choli', 'petti', 'braid', 'jasmine', 'jhumka'] },
    { id: 'techie', name: 'Whitefield Techie', price: 400, shell: '#e8eef5', shell2: '#1f6feb', silk: '#1b2a4a', silk3: ['mysuru', '#1a3f94', '#1a3f94', '#1a3f94', 0.1], cloth: '#2456c9', top: '#f2f5f8', low: '#2a3c62', gold: '#b9c6d8', glow: '#8affc1', acc: ['tee', 'hoodie', 'sleeves', 'trousers', 'denim', 'lanyard', 'headphones', 'backpack', 'braid'] },
    { id: 'monsoon', name: 'Monsoon Yellow', price: 900, shell: '#eef4f4', shell2: '#0f7c8a', silk: '#0f6b7a', cloth: '#f7b90f', slick: 1, low: '#2b4a63', glow: '#7df0ff', acc: ['rain', 'sleeves', 'trousers', 'gumboots'] },
    { id: 'dasara', name: 'Dasara Gold', price: 2200, shell: '#f3b83f', sm: .85, sr: .24, shell2: '#8f1d1d', silk: ['dasara', '#96101f', '#145a30', '#ffffff'], silk2: ['dasaraP', '#96101f', '#145a30', '#ffffff'], silk3: ['khana', '#145a30', '#0f4a26', '#e2a83a'], low: '#7a0c19', glow: '#ff8a3c', acc: ['saree', 'pallu', 'choli', 'jewel', 'petti', 'braid', 'jasmine', 'jhumka'] },
    { id: 'neon', name: 'Koramangala Neon', price: 3500, shell: '#191425', sr: .2, shell2: '#ff2e88', silk: '#2a1060', silk3: ['mysuru', '#d81f74', '#d81f74', '#d81f74', 0.1], cloth: '#2a1b52', slick: 1, top: '#0f0c1a', low: '#17122a', gold: '#7df9ff', glow: '#ff5ad9', dark: '#0c0a14', acc: ['tee', 'bomber', 'sleeves', 'trousers', 'cargo', 'headphones', 'glasses', 'braid', 'jhumka'] },
    { id: 'morning', name: 'Malleshwaram Morning', price: 1400, shell: '#f6f3ea', shell2: '#2f7d5b', silk: ['langa', '#1f6b4a', '#86182f', '#ffffff'], silk2: ['mysuru', '#d99a1c', '#86182f', '#ffffff'], silk3: ['khana', '#86182f', '#6b1226', '#e0a92a'], low: '#174f37', gold: '#e8b53a', glow: '#b6ff9c', acc: ['langa', 'davani', 'choli', 'petti', 'braid', 'jasmine', 'jhumka'] },
    { id: 'metro', name: 'Namma Metro Operator', price: 2600, shell: '#efeaf7', shell2: '#2b2327', silk: '#2d1547', silk2: ['mysuru', '#33202e', '#33202e', '#33202e', 0.4], cloth: '#2b2327', top: '#eba6cb', low: '#241f29', gold: '#e2dccb', glow: '#ffb3e0', acc: ['ushirt', 'half', 'trousers', 'uniform', 'peak', 'braid'] },
    { id: 'ilkal', name: 'Ilkal Saree', price: 1800, shell: '#f4eee2', shell2: '#8c1426', silk: ['ilkal', '#1b3370', '#a30f20', '#f3ead8', .45], silk2: ['ilkalP', '#a30f20', '#a30f20', '#f3ead8', .7], silk3: ['khana', '#6f0d2a', '#b52f42', '#f0c040', .5], low: '#1b3370', gold: '#f1c65a', glow: '#ffd27a', acc: ['kachche', 'pallu', 'choli', 'braid', 'jasmine', 'jhumka'] },
    { id: 'coast', name: 'Karavali Coast', price: 1600, shell: '#f5f4ee', shell2: '#0b7fa0', silk: ['udupi', '#dd7420', '#155a4e', '#ffeccb', .3], silk2: ['udupi', '#155a4e', '#dd7420', '#ffeccb', .3], silk3: ['khana', '#155a4e', '#104840', '#ffeccb', .3], low: '#b85c16', glow: '#7df0ff', acc: ['saree', 'pallu', 'choli', 'petti', 'braid', 'jasmine', 'jhumka'] },
    { id: 'stone', set: 'stone', name: 'Temple Border Silk', price: 0, shell: '#ece6da', shell2: '#7a2e1a', silk: ['dasara', '#3d4450', '#8c2f1e', '#ffffff'], silk2: ['dasaraP', '#3d4450', '#8c2f1e', '#ffffff'], silk3: ['khana', '#8c2f1e', '#702414', '#e2b878'], low: '#2c323c', gold: '#d9a860', glow: '#ffc890', acc: ['saree', 'pallu', 'choli', 'jewel', 'petti', 'braid', 'jasmine', 'jhumka'] },
    { id: 'bloom', set: 'blr', name: 'Lalbagh Bloom', price: 0, shell: '#f7f3ea', shell2: '#c2487a', silk: ['langa', '#d9688f', '#2f7d4b', '#ffffff'], silk2: ['mysuru', '#2f7d4b', '#e0a92a', '#ffffff'], silk3: ['khana', '#2f7d4b', '#245f39', '#f1c65a'], low: '#b84a74', gold: '#f1c65a', glow: '#ffb3d0', acc: ['langa', 'davani', 'choli', 'petti', 'braid', 'jasmine', 'jhumka'] },
  ],
  kiran: [
    { id: 'peta', name: 'Mysuru Peta', price: 0, shell: '#ece4d4', shell2: '#0d6b5e', silk: ['panche', '#f4ecd8', '#0d5a4e', '#ffffff', .5], silk2: ['panche', '#f4ecd8', '#0d5a4e', '#ffffff', .5], silk3: ['jari', '#f7efdc', '#c08a2e', '#ffffff'], top: '#f2e6ca', glow: '#ffd27a', acc: ['peta', 'jubba', 'long', 'kachche', 'shalya'] },
    { id: 'techie', name: 'Stand-Up Ready', price: 400, shell: '#e6ebf0', shell2: '#ff7a1a', silk: '#39404d', silk3: ['mysuru', '#262b35', '#262b35', '#262b35', 0.1], cloth: '#3b4250', top: '#f4f4f0', low: '#2c4468', gold: '#c3ccd6', glow: '#8affc1', acc: ['tee', 'hoodie', 'sleeves', 'trousers', 'denim', 'lanyard', 'headphones', 'backpack', 'hair'] },
    { id: 'cricket', name: 'Gully Cricket', price: 900, shell: '#f4f1ea', shell2: '#c81e2c', silk: ['jersey', '#c0182a', '#141c3c', '#ffffff', .3], silk2: ['mysuru', '#141c3c', '#141c3c', '#141c3c', 0.1], silk3: ['mysuru', '#d9b27a', '#d9b27a', '#d9b27a', 0.1], cloth: '#141c3c', low: '#141c3c', gold: '#f2b632', glow: '#ffe27a', acc: ['jersey', 'trousers', 'cap', 'pads', 'bat'] },
    { id: 'raja', name: 'Dasara Raja', price: 2200, shell: '#f3b83f', sm: .85, sr: .24, shell2: '#5b1a8a', silk: ['achkan', '#431680', '#431680', '#ffffff'], silk2: ['valli', '#a8142e', '#a8142e', '#ffffff'], silk3: ['jari', '#54189a', '#a8142e', '#ffffff'], cloth: '#431680', low: '#f0e9d8', glow: '#ffb03c', acc: ['rajpeta', 'achkan', 'sleeves', 'chele', 'pearls', 'trousers'] },
    { id: 'neon', name: 'Indiranagar Neon', price: 3500, shell: '#12161f', sr: .2, shell2: '#00d5ff', silk: '#07304a', silk3: ['mysuru', '#0a87ad', '#0a87ad', '#0a87ad', 0.1], cloth: '#123a55', slick: 1, top: '#0b0f18', low: '#101a28', gold: '#ff4fd8', glow: '#5effa1', dark: '#080a10', acc: ['tee', 'bomber', 'sleeves', 'trousers', 'cargo', 'headphones', 'glasses', 'hair'] },
    { id: 'coorg', name: 'Kodava Kupya', price: 1400, shell: '#efe8da', shell2: '#3a2a22', silk: ['panche', '#f6efdd', '#a3182c', '#ffffff', .3], silk2: ['chele', '#981226', '#981226', '#ffffff'], silk3: ['panche', '#f8f4e8', '#efe6cc', '#ffffff', .3], cloth: '#141418', top: '#f7f3e8', low: '#f3efe4', gold: '#d9a441', glow: '#ffd27a', acc: ['mande', 'shirt', 'long', 'kupya', 'chele', 'trousers'] },
    { id: 'metro', name: 'Namma Metro Operator', price: 2600, shell: '#efeaf7', shell2: '#2b2327', silk: '#2d1547', silk2: ['mysuru', '#33202e', '#33202e', '#33202e', 0.4], cloth: '#2b2327', top: '#eba6cb', low: '#241f29', gold: '#e2dccb', glow: '#ffb3e0', acc: ['ushirt', 'half', 'trousers', 'uniform', 'peak'] },
    { id: 'coast', name: 'Karavali Coast', price: 1600, shell: '#f1ede2', shell2: '#8a4b20', silk: ['lungi', '#24569a', '#0b2f5c', '#f4efe0', .15], silk2: ['towel', '#f3efe2', '#b8342a', '#ffffff', .1], silk3: ['mysuru', '#b98f55', '#b98f55', '#b98f55', .1], gold: '#a87f4a', top: '#f7f4ea', low: '#f3efe2', glow: '#7df0ff', acc: ['muttale', 'shirt', 'half', 'lungi', 'shorts', 'legs', 'knees', 'shalya'] },
    { id: 'kurta', name: 'Dharwad Kurta', price: 1200, shell: '#efe9dc', shell2: '#7a4a1e', silk: ['panche', '#f6f1e4', '#86182f', '#ffffff', .3], silk2: ['kasuti', '#d98a1c', '#7d1020', '#fff2d8', .3], top: '#d98a1c', low: '#f6f1e4', glow: '#ffd27a', acc: ['jubba', 'long', 'kachche', 'hair'] },
    { id: 'bidri', set: 'fort', name: 'Bidri Silver', price: 0, shell: '#e6e8ea', shell2: '#23252c', silk: ['panche', '#e9eaec', '#1c1d22', '#ffffff', .2], silk2: ['kasuti', '#17181d', '#b9c0c8', '#e6ebef', .4], silk3: ['jari', '#23252c', '#c9d0d6', '#ffffff'], top: '#191a20', low: '#e9eaec', gold: '#cfd6dc', glow: '#cfe6ff', acc: ['peta', 'jubba', 'long', 'kachche', 'shalya'] },
  ],
  tagadu: [
    { id: 'tin', name: 'Toy Shop Blue', price: 0, shell: '#4f9fb4', sm: .55, sr: .34, shell2: '#d8412f', s2m: .35, dark: '#2b2d33', gold: '#e8b04a', silk: '#a3125c', cloth: '#b98a4a', glow: '#ffd75a', acc: ['antenna'] },
    { id: 'driver', name: 'Auto Driver', price: 500, shell: '#e9b21d', sm: .45, sr: .36, shell2: '#1c7a43', s2m: .3, gold: '#d8dde2', silk: '#1c7a43', cloth: '#a98a55', glow: '#fff0a8', acc: ['cap', 'radio'] },
    { id: 'post', name: 'Post Box Red', price: 700, shell: '#c8281f', sm: .4, sr: .34, shell2: '#23262d', s2m: .4, gold: '#e8b04a', silk: '#23262d', cloth: '#7a2018', glow: '#ffd27a', acc: ['antenna', 'bow'] },
    { id: 'lamp', name: 'Brass Lamp', price: 1600, shell: '#d9a441', sm: .92, sr: .24, shell2: '#7a3d1c', s2m: .5, gold: '#fff0c4', silk: '#c2185b', silk2: '#ff8c1a', cloth: '#7a3d1c', glow: '#ffae4a', acc: ['antenna', 'garland'] },
    { id: 'raja', name: 'Dasara Drum', price: 1400, shell: '#8d1f3a', sm: .4, sr: .32, shell2: '#e0a92a', s2m: .8, gold: '#f1c65a', silk: '#5a1590', silk2: '#e0a92a', cloth: '#5a1590', glow: '#ffd27a', acc: ['turban', 'scarf'] },
    { id: 'space', name: 'Space Age Silver', price: 2400, shell: '#cfd6dc', sm: .9, sr: .22, shell2: '#2456c9', s2m: .5, gold: '#ffffff', silk: '#2456c9', cloth: '#2456c9', glow: '#7df0ff', acc: ['antenna', 'jet'] },
    { id: 'metro', name: 'Namma Metro Purple', price: 2000, shell: '#6a35a0', sm: .5, sr: .3, shell2: '#e6e1f0', s2m: .2, gold: '#c9c2da', silk: '#2d1547', silk2: '#cdb4ea', cloth: '#4a2475', glow: '#d6b3ff', acc: ['cap', 'scarf', 'radio'] },
    { id: 'boat', set: 'sea', name: 'Fishing Boat Blue', price: 0, shell: '#1f7fa6', sm: .3, sr: .38, shell2: '#f2c21a', s2m: .2, gold: '#f4f1e8', silk: '#d8412f', silk2: '#f4f1e8', cloth: '#8a5a34', glow: '#8ff0ff', acc: ['antenna', 'scarf', 'radio'] },
  ],
  gatti: [
    { id: 'site', name: 'Site Boss', price: 0, shell: '#eea41c', sm: .12, sr: .42, shell2: '#3a4048', s2m: .4, gold: '#c9ced3', silk: '#a3125c', cloth: '#ff6a1a', top: '#7a4a26', glow: '#8fe9ff', acc: ['hat', 'vest', 'belt'] },
    { id: 'metro', name: 'Metro Tunneller', price: 700, shell: '#6a35a0', sm: .2, sr: .38, shell2: '#d9d4e4', s2m: .3, gold: '#c9c2da', silk: '#2d1547', cloth: '#f4c21d', top: '#3a2160', glow: '#d6b3ff', acc: ['hat', 'belt', 'guards', 'pack'] },
    { id: 'welder', name: 'Spark Master', price: 900, shell: '#4d5a63', sm: .75, sr: .34, shell2: '#b5402a', s2m: .3, gold: '#e8b04a', silk: '#b5402a', cloth: '#b5402a', top: '#5a3a22', glow: '#ffb45a', acc: ['visor', 'belt', 'guards', 'pack'] },
    { id: 'granite', name: 'Kolar Granite', price: 1300, shell: '#8d8f92', sm: .1, sr: .55, shell2: '#2d3035', s2m: .2, gold: '#e8b04a', silk: '#8c0a26', cloth: '#2d3035', top: '#2d3035', glow: '#ffd27a', acc: ['belt', 'guards'] },
    { id: 'raja', name: 'Dasara Guard', price: 1800, shell: '#b9262f', sm: .25, sr: .34, shell2: '#e0a92a', s2m: .85, gold: '#f8dc8c', silk: '#e0a92a', silk2: '#1d3a78', cloth: '#1d3a78', top: '#5a1a12', glow: '#ffd27a', acc: ['turban', 'drape', 'belt'] },
    { id: 'monsoon', name: 'Monsoon Crew', price: 1100, shell: '#1f8f86', sm: .15, sr: .36, shell2: '#f3f0e6', s2m: .1, gold: '#c9ced3', silk: '#0f6b7a', cloth: '#ffc51f', top: '#22414a', glow: '#b6ff9c', acc: ['hat', 'vest', 'guards'] },
    { id: 'neon', name: 'Night Shift Neon', price: 3000, shell: '#14161f', sm: .3, sr: .22, shell2: '#00d5ff', s2m: .3, dark: '#0b0c12', gold: '#ff4fd8', silk: '#07304a', cloth: '#ff2e88', top: '#101a28', glow: '#5effa1', acc: ['visor', 'vest', 'pack'] },
    { id: 'estate', set: 'hills', name: 'Coffee Estate', price: 0, shell: '#3a6b45', sm: .15, sr: .42, shell2: '#5a3a22', s2m: .2, gold: '#e8b53a', silk: '#8c2f1e', silk2: '#e8b53a', cloth: '#c9742a', top: '#4a2e1a', glow: '#ffd27a', acc: ['hat', 'belt', 'guards', 'pack'] },
  ],
};

/** How tall each runner stands next to Kavya and Kiran. */
const TALL = { tagadu: .95, gatti: 1.1 };
/** Clips that run, and how many metres a foot on the ground sweeps back in one full cycle of each. */
const GRIP = { run: 2.7, sprint: 3.1, run_tired: 2.2, look_back: 2.7 };
const PED = [.42, .34, -.12, .42, .7];
export class Runner extends Actor {
  constructor(gltf, who) {
    super(gltf); this.who = who; this.root.rotation.y = Math.PI; this.tilt = new THREE.Group(); this.g.remove(this.root); this.tilt.add(this.root); this.g.add(this.tilt);
    this.root.scale.setScalar(TALL[who] || 1); this.key = who === 'tagadu' && this.root.getObjectByName('card'); this.body = new Body(this.root); this.mix = 0; this.skirt = new Skirt(this.root); this.tum = new Tumble(this.root); this.shins = ['shinL', 'shinR'].map((n) => this.root.getObjectByName(n)); if (this.key) this.keyq = this.key.quaternion.clone(); this.ks = 2; this.kt = 0; this.springs = new Springs(this.root, [[['tail1', 'tail2', 'tail3', 'tail4'], who === 'kavya' ? .2 : .13, 3.2, .14, who === 'kiran' ? 9 : who === 'kavya' ? 5.2 : 3.4], [['braid1', 'braid2', 'braid3', 'braid4'], .12, 3.2, .1, 3.6], ...(this.key ? [] : [[['card'], .12, 2.0, .06, 5]]), [['earL'], .05, 2.0, .05, 4], [['earR'], .05, 2.0, .05, 4]]);
    this.hand = this.root.getObjectByName('handR'); this.handL = this.root.getObjectByName('handL'); this.footL = this.root.getObjectByName('toeL'); this.footR = this.root.getObjectByName('toeR'); this.chest = this.root.getObjectByName('chest'); this.head = this.root.getObjectByName('head');
  }
  skin(i, studio) { const sk = this.sk = SKINS[this.who][i] || SKINS[this.who][0]; const ms = skinMaterials(sk, studio); this.mats = ms; this.root.traverse((o) => { if (!o.isMesh || o.userData.keep) return; const n = o.material.name || o.userData.mn; o.userData.mn = n.replace(/\.\d+$/, ''); o.material = ms[o.userData.mn] || ms.c_shell; }); this.root.traverse((o) => { if (o.name.startsWith('acc_') && !o.parent.name.startsWith('acc_')) o.visible = sk.acc.some((a) => o.name === 'acc_' + a); }); this.face(this.look || 'calm', true); this.wrap = this.skirt.n && sk.acc.some((a) => SKN.test('acc_' + a)); this.skirt.reset(); this.long = sk.acc.includes('saree') || sk.acc.includes('langa'); return sk; }
  /** One of four faces: calm, scared, proud, tired. Eyes open wide, smile or droop with it, and a tired runner hangs his head. */
  face(n, now) { if (this.look === n && !now) return; this.look = n; this.fk ??= this.root.children.length ? ['calm', 'scared', 'proud', 'tired'].map((k) => [k, this.root.getObjectByName('acc_f' + k)]) : []; for (const [k, o] of this.fk) if (o) o.visible = k === n; }
  /**
   * Feet that grip. A foot on the ground has to travel back as fast as the road does, but at speed the clip alone is far too slow, and the runner seems to skate.
   * So each stride is played unevenly: quickly while a foot is down, a little slower in the air, with the same number of steps a second, and the body really leaves the ground in between.
   */
  step(dt) {
    const a = this.cur, S = GRIP[this.name], v = this.body.in.v || 0; let hop = 0; if (a && S && v > 4 && dt > 0 && dt < .2) {
      const D = a.getClip().duration, ts = a.timeScale, x = (a.time / D * 2) % 1, on = .46, ws = clampN(v / (S * ts / D), 1, 2.6), wf = (1 - on) / (1 - on / ws), e = (q, r) => { const z = clampN((x - q) / r, 0, 1); return z * z * (3 - 2 * z); }, w = e(.05, .08) * (1 - e(.5, .08));
      a.timeScale = ts * (wf + (ws - wf) * w); this.mixer.update(dt); a.timeScale = ts; const T = (1 - on) / (2 * ts / D * wf), u = x > .56 ? (x - .56) / .5 : x < .06 ? (x + .44) / .5 : -1; if (u > 0) hop = Math.min(.075, 1.2 * T * T) * 4 * u * (1 - u) * Math.min(1.2, (ws - 1) / 1.3);
    } else this.mixer.update(dt); this.hop = (this.hop || 0) + (hop - (this.hop || 0)) * Math.min(1, dt * 40); this.tilt.position.y = this.hop;
  }
  /** Loose wrists that follow the arms a moment late, so the hands are never stiff. */
  wrists(dt) {
    const H = this.hs ||= ['handL', 'handR'].map((n) => this.root.getObjectByName(n)), a = this.cur; if (!a || !H[0] || dt <= 0) return; const S = GRIP[this.name], f = S ? a.time / a.getClip().duration * Math.PI * 2 : 0, live = this.wk = (this.wk || 0) + ((S ? 1 : /^(idle|look|wait)/.test(this.name) ? .35 : 0) - (this.wk || 0)) * Math.min(1, dt * 6); if (live < .01) return; const t = this.wt = (this.wt || 0) + dt;
    H.forEach((h, i) => { const s = i ? 1 : -1, sw = S ? Math.sin(f + (i ? 0 : Math.PI) - .9) * .34 : Math.sin(t * 1.3 + i * 2) * .16; h.quaternion.multiply(q1.setFromAxisAngle(v1.set(1, 0, 0), sw * live)).multiply(q1.setFromAxisAngle(v1.set(0, 0, 1), s * (.1 + (S ? .12 * Math.cos(f + i * Math.PI) : .06 * Math.sin(t * .8 + i))) * live)); });
  }
  /** Eyes that blink, and wander, and look where he is going (look), or at whatever the game points to (gaze). */
  alive(dt) {
    const E = this.eyes; if (!E || E.length < 2) return; if (!this.ea) { this.ea = E.map((o) => o.position.clone()); this.ex = this.ea[1].clone().sub(this.ea[0]); this.ey = this.ex.length(); this.ex.normalize(); this.bl = 1.5; this.sc = 1; this.gx = this.gy = 0; }
    this.bl -= dt; if (this.bl < -.13) this.bl = Math.random() < .18 ? .12 : 1.8 + Math.random() * 3.4; const shut = this.bl < 0 ? Math.sin(Math.min(1, -this.bl / .13) * Math.PI) : 0; this.sc -= dt; if (this.sc < 0) { this.sc = .5 + Math.random() * 2; this.ax = (Math.random() - .5) * .8; }
    const G = this.gaze, tx = G ? G[0] : clampN((this.body.in.look || 0) * 2.2, -1, 1) || (this.ax || 0) * .5; this.gx += (tx - this.gx) * Math.min(1, dt * 14); for (let i = 0; i < 2; i++) { E[i].position.copy(this.ea[i]).addScaledVector(this.ex, this.gx * this.ey * .11); if (shut > .02) { E[i].scale.y *= Math.max(.08, 1 - shut); E[i].userData.ly = E[i].scale.y; } }
  }
  feel(dt) { const E = { calm: [1, 1, 0], scared: [1.32, 1.12, -.05], proud: [.42, 1.16, -.09], tired: [.5, 1.02, .2] }[this.look] || [1, 1, 0], k = Math.min(1, dt * 9), e = this.ek ??= [1, 1, 0]; for (let i = 0; i < 3; i++) e[i] += (E[i] - e[i]) * k; this.eyes ??= ['eyeL', 'eyeR'].map((n) => this.root.getObjectByName(n)).filter(Boolean); for (const o of this.eyes) { const b = o.userData; if (o.scale.y !== b.ly) b.y = o.scale.y; if (o.scale.x !== b.lx) b.x = o.scale.x; o.scale.y = b.ly = Math.max(.06, b.y * (b.y < .3 ? 1 : e[0])); o.scale.x = b.lx = b.x * e[1]; } this.body.in.hang = e[2]; this.alive(dt); }
  /** Clips start at once; the body layer melts the old pose into the new one. */
  play(n, fade = .12, o = {}) { const a = this.clips[n]; if (!a) return; const fell = this.tum.on; if (fell) { this.tum.stop(); this.body.take(); } if (this.cur === a && !o.restart && !fell) { a.timeScale = o.speed ?? 1; return a; } if (this.cur && (fade > 0 || fell)) this.body.begin(fell ? .85 : clampN(fade * 1.7, .14, .5)); else this.body.reset(); this.over(0); if (this.cur !== a) this.body.fresh = true; return super.play(n, 0, o); }
  /** Longer strides as he speeds up: the sprint is mixed into the run, both on the same foot. */
  over(k) { const r = this.clips.run, s = this.clips.sprint; if (this.cur !== r || k < .02) { if (this.mixed) { this.mixed = 0; s.setEffectiveWeight(1); if (this.cur !== s) s.stop(); r.setEffectiveWeight(1); } return; } if (!this.mixed) { this.mixed = 1; s.reset(); s.setLoop(THREE.LoopRepeat, Infinity); s.play(); } s.timeScale = 0; s.time = r.time / r.getClip().duration * s.getClip().duration; s.setEffectiveWeight(k); r.setEffectiveWeight(1 - k); }
  /** Knocked over: the clip stops and the body falls by its own weight. */
  fall(vel, spin, floor, wall) { if (!this.tum.ok) return false; this.tum.start(vel, spin, floor, wall); return true; }
  /** Legs go round with the pedals of the electric cycle. */
  turnPedals() { const B = this.pb ||= ['L', 'R'].map((s) => [this.root.getObjectByName('thigh' + s) || this.root.getObjectByName('thigh.' + s), this.root.getObjectByName('shin' + s) || this.root.getObjectByName('shin.' + s)]); B.forEach(([t, s], i) => { if (!t || !s) return; const a = this.pedal + i * Math.PI; t.quaternion.multiply(q1.setFromAxisAngle(v1.set(1, 0, 0), PED[0] + PED[1] * Math.sin(a))); s.quaternion.multiply(q1.setFromAxisAngle(v1.set(1, 0, 0), PED[2] + PED[3] * Math.sin(a + PED[4]))); }); }
  /** The air as this runner feels it: a quick step to the side or a fall drags the pallu, the braid and the hem the other way, and they settle a moment later. */
  felt(dt, wind) { const p = this.g.position, L = this.lp ||= p.clone(), k = this.lv ||= V(), o = this.fw ||= V(); if (dt > .0005) { v1.copy(p).sub(L).divideScalar(dt); L.copy(p); const n = v2.copy(wind).setY(0).normalize(), a = v1.dot(n); v1.addScaledVector(n, -a); if (v1.lengthSq() > 900) v1.set(0, 0, 0); k.lerp(v1, 1 - Math.exp(-dt * 16)); } return o.copy(k).multiplyScalar(-.34).clampLength(0, 5.5).add(wind); }
  update(dt, wind) { wind = this.felt(dt, wind); if (this.tum.on) { const th = this.tum.step(dt); if (th > 0) this.onThud?.(th); this.g.updateMatrixWorld(true); this.tum.apply(); this.g.updateMatrixWorld(true); if (this.wrap) this.skirt.update(dt, wind, this.tum.floor + .02); this.springs.update(dt, wind, this.g.getWorldPosition(v2).clone()); return; } this.over(this.mix); this.body.restore(); this.step(dt); if (this.pedal !== undefined) this.turnPedals(); this.feel(dt); this.body.update(dt); this.wrists(dt); if (this.key) { this.kt += dt * this.ks; this.ks += (2 - this.ks) * Math.min(1, dt * 1.5); this.key.quaternion.copy(this.keyq).multiply(q1.setFromAxisAngle(UP, this.kt)); } this.neat = (this.neat ?? 0) + ((NEAT.has(this.name) ? 1 : 0) - (this.neat ?? 0)) * Math.min(1, dt * 14); if (this.long && this.neat > .01) for (const b of this.shins) { const w = Math.min(1, Math.abs(b.quaternion.w)), a = 2 * Math.acos(w); if (a > .6) b.quaternion.slerp(skQ.identity(), (1 - (.6 + (a - .6) * .3) / a) * this.neat); }   // smaller, neater steps in a full-length saree; kneeling, sliding and tumbling need the whole bend of the knee
    this.g.updateMatrixWorld(true); this.body.plant(); if (this.body.ground || this.body.dn > .004) this.body.settle(dt, this.g.getWorldPosition(v2).y, STRIDE.has(this.name) ? (this.long ? .05 : .09) : .06); if (this.wrap) this.skirt.update(dt, wind, this.g.getWorldPosition(v2).y + .03); this.springs.update(dt, wind, this.g.getWorldPosition(v2).clone()); }
}

/** Paint jobs for Dabba: body, darker trim, lid. */
export const PAINT = [
  { name: 'Delivery Orange', price: 0, body: '#ff6a13', trim: '#c9430a', lid: '#fff1dc' }, { name: 'Auto Green', price: 300, body: '#12813f', trim: '#0a5a2a', lid: '#ffc800' }, { name: 'Raincoat Yellow', price: 500, body: '#ffc81f', trim: '#c98f00', lid: '#f4f7f7' },
  { name: 'Mysuru Silk', price: 900, body: '#a3125c', trim: '#6d0a3c', lid: '#f0b53a' }, { name: 'Bus Blue', price: 700, body: '#1769aa', trim: '#0e4778', lid: '#eef3f7' }, { name: 'Dasara Gold', price: 2000, body: '#f0a81f', trim: '#8c0a26', lid: '#8c0a26' }, { name: 'Midnight', price: 1500, body: '#231a3a', trim: '#120c22', lid: '#ff4fa0' },
];
/** Coloured light on the road under a robot. */
export function underglow(col, w, l) { const g = new THREE.PlaneGeometry(w, l).rotateX(-Math.PI / 2), u = g.attributes.uv, n = u.count, c = new THREE.Color(col), a = new Float32Array(n * 4); for (let i = 0; i < n; i++) { u.setXY(i, (515 + u.getX(i) * 250) / 2048, (1795 + u.getY(i) * 250) / 2048); a.set([c.r, c.g, c.b, 1], i * 4); } g.setAttribute('color', new THREE.BufferAttribute(a, 4)); const m = new THREE.Mesh(g, M.holo); m.position.y = .035; m.renderOrder = 9; m.frustumCulled = false; return m; }
export class Dabba extends Actor {
  /** Swap the three body colours in the model's vertex colours; everything else keeps its own. */
  paint(i) {
    const to = PAINT[i] || PAINT[0]; if (this.pt === i) return; this.pt = i; const from = PAINT[0], C = (h) => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; }, keys = ['body', 'trim', 'lid'], F = keys.map((k) => C(from[k])), T = keys.map((k) => C(to[k])); const seen = new Set();
    this.root.traverse((o) => { if (!o.isMesh || !o.geometry.attributes.color) return; for (const g of [o.geometry, o.geometry.userData.light, o.geometry.userData.full]) { if (!g || seen.has(g)) continue; seen.add(g); const src = g.userData.c0 || (g.userData.c0 = g.attributes.color); if (!g.userData.map) { const m = new Int8Array(src.count).fill(-1); for (let v = 0; v < src.count; v++) for (let k = 0; k < 3; k++) if (Math.abs(src.getX(v) - F[k][0]) + Math.abs(src.getY(v) - F[k][1]) + Math.abs(src.getZ(v) - F[k][2]) < .05) m[v] = k; g.userData.map = m; }
      const n = src.count, z = src.itemSize, a = new Float32Array(n * z); for (let v = 0; v < n; v++) { const k = g.userData.map[v], c = k < 0 ? null : T[k]; a[v * z] = c ? c[0] : src.getX(v); a[v * z + 1] = c ? c[1] : src.getY(v); a[v * z + 2] = c ? c[2] : src.getZ(v); if (z > 3) a[v * z + 3] = src.getW(v); } g.setAttribute('color', new THREE.BufferAttribute(a, z)); } });
  }
  constructor(gltf) { super(gltf); this.root.rotation.y = Math.PI; this.root.traverse((o) => { if (o.isMesh) o.material = o.material.name.startsWith('sign') ? M.sign : M.uber; }); this.g.add(underglow('#ff2e9a', 2.5, 3.1)); this.wheels = ['wheel0L', 'wheel1L', 'wheel2L', 'wheel0R', 'wheel1R', 'wheel2R'].map((n) => this.root.getObjectByName(n)); this.wq = this.wheels.map((w) => w.quaternion.clone()); this.spin = 0; this.springs = new Springs(this.root, [[['flag1', 'flag2', 'flag3', 'flag4'], .22, 120, .3, .5]]); }
  update(dt, v, wind) { this.mixer.update(dt); this.spin += v * dt / .19; q1.setFromAxisAngle(v1.set(1, 0, 0), this.spin); this.wheels.forEach((w, i) => w.quaternion.copy(this.wq[i]).multiply(q1)); this.g.updateMatrixWorld(true); this.springs.update(dt, wind, this.g.getWorldPosition(v2).clone()); }
}

export class Animals {
  constructor(scene, models) { this.pool = {}; for (const [k, n] of [['cow', 6], ['dog', 6], ['maker', 1], ['jogger', 3]]) this.pool[k] = [...Array(n)].map((_, i) => { const a = new Actor(models[k + ['', 2, 3][i % 3]] || models[k]); a.root.traverse((o) => { if (o.isMesh) o.material = M.uber; }); a.g.visible = false; a.detail(false); scene.add(a.g); a.kind = k; return a; }); }
  get(kind, clip, seg, o) {
    const free = this.pool[kind].filter((x) => !x.used), a = o?.name ? free[Math.floor(Math.random() * free.length)] : free[0]; if (!a) return null; a.used = true; a.g.visible = true; const cl = kind + '_' + clip; a.play(cl, 0, { restart: true, from: Math.random() * a.clips[cl].getClip().duration }); let yaw = kind === 'jogger' ? -o.jog * Math.PI / 2 : clip === 'walk' ? 0 : Math.PI / 2 * (Math.random() < .5 ? 1 : -1) + (Math.random() - .5) * .5; if (kind === 'cow' && clip === 'stand') yaw = (Math.random() - .5) * .8 + (Math.random() < .5 ? Math.PI : 0); let fl = 0;
    const sc = kind === 'dog' ? 1.15 : 1; a.g.scale.setScalar(sc); const place = (x, s) => { const f = seg.f, r = seg.r; a.g.position.set(seg.ox + f.x * s + r.x * x, 0, seg.oz + f.y * s + r.y * x); a.g.rotation.y = seg.yaw + yaw; }; place(o.x, o.s);
    return { a, update: (dt, ob, ps) => { if (Math.abs(ob.s - ps) > 110) return; if (ob.jog && !fl) { if (ob.s - ps < 34 && ob.x * ob.jog > -7.2) ob.x -= ob.jog * 3.9 * dt; } if (fl) { ob.x += fl * dt * (kind === 'dog' ? 7 : 4.5); if (Math.abs(ob.x) > 5.5) fl = 0; } a.mixer.update(dt); place(ob.x, ob.s); }, flee: (sd) => { fl = sd; yaw = sd * Math.PI / 2; a.play(kind + (kind === 'dog' ? '_run' : kind === 'jogger' ? '_jog' : '_walk'), .15, { speed: kind === 'jogger' ? 1.5 : 2.2 }); }, release: () => { a.used = false; a.g.visible = false; } };
  }
}
export { Actor, Springs };
