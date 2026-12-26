import * as THREE from 'three';
import * as SkeletonUtils from 'three/examples/jsm/utils/SkeletonUtils.js';
import { M, patch, skinMaterials } from './materials.js';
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

/** Lighter triangle lists for actors while they are small on screen (vertices are shared with the full model). */
export async function lighten(gltf, err) { await MeshoptSimplifier.ready; const G = new Set(); gltf.scene.traverse((o) => o.isMesh && G.add(o.geometry) && (o.geometry.userData.cloth = /dhoti|skirt|drape|jacket|shirt|tee|kurta|coat|blouse|trousers|shorts|lungi|sash/.test(o.name) || /dhoti|skirt|drape|jacket|shirt|tee|kurta|coat|blouse|trousers|shorts|lungi|sash/.test(o.parent?.name))); for (const g of G) { const p = g.attributes.position, P = p.isInterleavedBufferAttribute ? Float32Array.from({ length: p.count * 3 }, (_, i) => p.getComponent(i / 3 | 0, i % 3)) : p.array; const [ix] = MeshoptSimplifier.simplify(new Uint32Array(g.index.array), P, 3, 0, g.userData.cloth ? err * .3 : err, ['Prune', 'ErrorAbsolute']); if (ix.length < 30) continue; const l = new THREE.BufferGeometry(); for (const a in g.attributes) l.setAttribute(a, g.attributes[a]); l.setIndex(new THREE.BufferAttribute(ix.slice(), 1)); l.boundingSphere = g.boundingSphere; g.userData.light = l; l.userData.full = g; } }
const STRIDE = new Set(['run', 'sprint', 'run_tired', 'look_back', 'strafe_L', 'strafe_R', 'curve_L', 'curve_R']);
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
    { id: 'silk', name: 'Mysuru Silk', price: 0, shell: '#f7f1e6', shell2: '#c2185b', silk: '#a3125c', low: '#5e0a36', silk2: '#0f7a6c', glow: '#5ff0ff', acc: ['blouse', 'puff', 'drape', 'skirt', 'shorts', 'legs', 'braid', 'jasmine', 'jhumka'] },
    { id: 'techie', name: 'Whitefield Techie', price: 400, shell: '#e8eef5', shell2: '#1f6feb', silk: '#1b2a4a', cloth: '#2456c9', top: '#f2f5f8', low: '#26304a', gold: '#b9c6d8', glow: '#8affc1', acc: ['tee', 'jacket', 'sleeves', 'hood', 'trousers', 'lanyard', 'headphones', 'backpack', 'braid'] },
    { id: 'monsoon', name: 'Monsoon Yellow', price: 900, shell: '#eef4f4', shell2: '#0f7c8a', silk: '#0f6b7a', cloth: '#ffc51f', low: '#0d5866', glow: '#7df0ff', acc: ['coat', 'sleeves', 'trousers', 'cap', 'braid', 'jhumka'] },
    { id: 'dasara', name: 'Dasara Gold', price: 2200, shell: '#f3b83f', sm: .85, sr: .24, shell2: '#8f1d1d', silk: '#8c0a26', low: '#520616', silk2: '#c98a12', glow: '#ff8a3c', acc: ['blouse', 'puff', 'drape', 'skirt', 'shorts', 'legs', 'braid', 'jasmine', 'jhumka'] },
    { id: 'neon', name: 'Koramangala Neon', price: 3500, shell: '#191425', sr: .2, shell2: '#ff2e88', silk: '#2a1060', cloth: '#2a1b52', top: '#0f0c1a', low: '#17122a', gold: '#7df9ff', glow: '#ff5ad9', dark: '#0c0a14', acc: ['tee', 'jacket', 'sleeves', 'hood', 'trousers', 'headphones', 'glasses', 'braid', 'jhumka'] },
    { id: 'morning', name: 'Malleshwaram Morning', price: 1400, shell: '#f6f3ea', shell2: '#2f7d5b', silk: '#2f7d5b', low: '#184632', silk2: '#e0a92a', gold: '#e8b53a', glow: '#b6ff9c', acc: ['blouse', 'puff', 'drape', 'skirt', 'shorts', 'legs', 'braid', 'jasmine', 'jhumka'] },
    { id: 'metro', name: 'Namma Metro Purple', price: 2600, shell: '#efeaf7', shell2: '#5b2a86', silk: '#2d1547', cloth: '#6a35a0', top: '#cdb4ea', low: '#3a2160', gold: '#c9c2da', glow: '#c79bff', acc: ['shirt', 'half', 'trousers', 'cap', 'lanyard', 'braid'] },
    { id: 'ilkal', name: 'Ilkal Saree', price: 1800, shell: '#f4eee2', shell2: '#8c1426', silk: '#1d3a78', low: '#10224a', silk2: '#a5162c', gold: '#f1c65a', glow: '#ffd27a', acc: ['blouse', 'puff', 'drape', 'skirt', 'shorts', 'legs', 'braid', 'jasmine', 'jhumka'] },
    { id: 'coast', name: 'Karavali Coast', price: 1600, shell: '#f5f4ee', shell2: '#0b7fa0', silk: '#e8842c', silk2: '#f08a3c', top: '#5cc3cf', low: '#f3efe2', glow: '#7df0ff', acc: ['kurta', 'long', 'drape', 'trousers', 'braid', 'jasmine', 'jhumka'] },
  ],
  kiran: [
    { id: 'peta', name: 'Mysuru Peta', price: 0, shell: '#ece4d4', shell2: '#0d6b5e', silk: '#f0e2bd', top: '#f6ecd2', cloth: '#0e5f56', glow: '#ffd27a', acc: ['turban', 'kurta', 'long', 'jacket', 'dhoti', 'legs'] },
    { id: 'techie', name: 'Stand-Up Ready', price: 400, shell: '#e6ebf0', shell2: '#ff7a1a', silk: '#39404d', cloth: '#3b4250', top: '#f4f4f0', low: '#2c4468', gold: '#c3ccd6', glow: '#8affc1', acc: ['tee', 'jacket', 'sleeves', 'hood', 'trousers', 'lanyard', 'headphones', 'backpack', 'hair'] },
    { id: 'cricket', name: 'Gully Cricket', price: 900, shell: '#f4f1ea', shell2: '#c81e2c', silk: '#141414', cloth: '#c81e2c', top: '#d3202f', low: '#f3f0e6', gold: '#f2b632', glow: '#ffe27a', acc: ['tee', 'half', 'trousers', 'cap', 'pads', 'backpack'] },
    { id: 'raja', name: 'Dasara Raja', price: 2200, shell: '#f3b83f', sm: .85, sr: .24, shell2: '#5b1a8a', silk: '#5a1590', silk2: '#c21d3a', cloth: '#6b1b9a', glow: '#ffb03c', acc: ['turban', 'coat', 'sleeves', 'sash', 'drape', 'dhoti', 'legs'] },
    { id: 'neon', name: 'Indiranagar Neon', price: 3500, shell: '#12161f', sr: .2, shell2: '#00d5ff', silk: '#07304a', cloth: '#123a55', top: '#0b0f18', low: '#101a28', gold: '#ff4fd8', glow: '#5effa1', dark: '#080a10', acc: ['tee', 'jacket', 'sleeves', 'hood', 'trousers', 'headphones', 'glasses', 'hair'] },
    { id: 'coorg', name: 'Kodava Kupya', price: 1400, shell: '#efe8da', shell2: '#3a2a22', silk: '#a3182c', silk2: '#a3182c', cloth: '#17171c', top: '#f7f3e8', low: '#f3efe4', gold: '#d9a441', glow: '#ffd27a', acc: ['turban', 'coat', 'long', 'halfc', 'sash', 'trousers'] },
    { id: 'metro', name: 'Namma Metro Purple', price: 2600, shell: '#efeaf7', shell2: '#5b2a86', silk: '#2d1547', cloth: '#6a35a0', top: '#cdb4ea', low: '#3a2160', gold: '#c9c2da', glow: '#c79bff', acc: ['shirt', 'half', 'trousers', 'cap', 'lanyard', 'hair'] },
    { id: 'coast', name: 'Karavali Coast', price: 1600, shell: '#f1ede2', shell2: '#8a4b20', silk: '#e8842c', silk2: '#d8432e', top: '#f7f4ea', low: '#1f6f8f', glow: '#7df0ff', acc: ['shirt', 'half', 'lungi', 'shorts', 'legs', 'knees', 'drape', 'hair'] },
    { id: 'kurta', name: 'Dharwad Kurta', price: 1200, shell: '#efe9dc', shell2: '#7a4a1e', silk: '#d9a03a', top: '#e39a2c', low: '#f6f1e4', glow: '#ffd27a', acc: ['kurta', 'long', 'trousers', 'hair'] },
  ],
  tagadu: [
    { id: 'tin', name: 'Toy Shop Blue', price: 0, shell: '#4f9fb4', sm: .55, sr: .34, shell2: '#d8412f', s2m: .35, dark: '#2b2d33', gold: '#e8b04a', silk: '#a3125c', cloth: '#b98a4a', glow: '#ffd75a', acc: ['antenna'] },
    { id: 'driver', name: 'Auto Driver', price: 500, shell: '#e9b21d', sm: .45, sr: .36, shell2: '#1c7a43', s2m: .3, gold: '#d8dde2', silk: '#1c7a43', cloth: '#a98a55', glow: '#fff0a8', acc: ['cap', 'radio'] },
    { id: 'post', name: 'Post Box Red', price: 700, shell: '#c8281f', sm: .4, sr: .34, shell2: '#23262d', s2m: .4, gold: '#e8b04a', silk: '#23262d', cloth: '#7a2018', glow: '#ffd27a', acc: ['antenna', 'bow'] },
    { id: 'lamp', name: 'Brass Lamp', price: 1600, shell: '#d9a441', sm: .92, sr: .24, shell2: '#7a3d1c', s2m: .5, gold: '#fff0c4', silk: '#c2185b', silk2: '#ff8c1a', cloth: '#7a3d1c', glow: '#ffae4a', acc: ['antenna', 'garland'] },
    { id: 'raja', name: 'Dasara Drum', price: 1400, shell: '#8d1f3a', sm: .4, sr: .32, shell2: '#e0a92a', s2m: .8, gold: '#f1c65a', silk: '#5a1590', silk2: '#e0a92a', cloth: '#5a1590', glow: '#ffd27a', acc: ['turban', 'scarf'] },
    { id: 'space', name: 'Space Age Silver', price: 2400, shell: '#cfd6dc', sm: .9, sr: .22, shell2: '#2456c9', s2m: .5, gold: '#ffffff', silk: '#2456c9', cloth: '#2456c9', glow: '#7df0ff', acc: ['antenna', 'jet'] },
    { id: 'metro', name: 'Namma Metro Purple', price: 2000, shell: '#6a35a0', sm: .5, sr: .3, shell2: '#e6e1f0', s2m: .2, gold: '#c9c2da', silk: '#2d1547', silk2: '#cdb4ea', cloth: '#4a2475', glow: '#d6b3ff', acc: ['cap', 'scarf', 'radio'] },
  ],
  gatti: [
    { id: 'site', name: 'Site Boss', price: 0, shell: '#eea41c', sm: .12, sr: .42, shell2: '#3a4048', s2m: .4, gold: '#c9ced3', silk: '#a3125c', cloth: '#ff6a1a', top: '#7a4a26', glow: '#8fe9ff', acc: ['hat', 'vest', 'belt'] },
    { id: 'metro', name: 'Metro Tunneller', price: 700, shell: '#6a35a0', sm: .2, sr: .38, shell2: '#d9d4e4', s2m: .3, gold: '#c9c2da', silk: '#2d1547', cloth: '#f4c21d', top: '#3a2160', glow: '#d6b3ff', acc: ['hat', 'belt', 'guards', 'pack'] },
    { id: 'welder', name: 'Shivajinagar Welder', price: 900, shell: '#4d5a63', sm: .75, sr: .34, shell2: '#b5402a', s2m: .3, gold: '#e8b04a', silk: '#b5402a', cloth: '#b5402a', top: '#5a3a22', glow: '#ffb45a', acc: ['visor', 'belt', 'guards', 'pack'] },
    { id: 'granite', name: 'Kolar Granite', price: 1300, shell: '#8d8f92', sm: .1, sr: .55, shell2: '#2d3035', s2m: .2, gold: '#e8b04a', silk: '#8c0a26', cloth: '#2d3035', top: '#2d3035', glow: '#ffd27a', acc: ['belt', 'guards'] },
    { id: 'raja', name: 'Dasara Guard', price: 1800, shell: '#b9262f', sm: .25, sr: .34, shell2: '#e0a92a', s2m: .85, gold: '#f8dc8c', silk: '#e0a92a', silk2: '#1d3a78', cloth: '#1d3a78', top: '#5a1a12', glow: '#ffd27a', acc: ['turban', 'drape', 'belt'] },
    { id: 'monsoon', name: 'Monsoon Crew', price: 1100, shell: '#1f8f86', sm: .15, sr: .36, shell2: '#f3f0e6', s2m: .1, gold: '#c9ced3', silk: '#0f6b7a', cloth: '#ffc51f', top: '#22414a', glow: '#b6ff9c', acc: ['hat', 'vest', 'guards'] },
    { id: 'neon', name: 'Night Shift Neon', price: 3000, shell: '#14161f', sm: .3, sr: .22, shell2: '#00d5ff', s2m: .3, dark: '#0b0c12', gold: '#ff4fd8', silk: '#07304a', cloth: '#ff2e88', top: '#101a28', glow: '#5effa1', acc: ['visor', 'vest', 'pack'] },
  ],
};

/** How tall each runner stands next to Kavya and Kiran. */
const TALL = { tagadu: .95, gatti: 1.1 };
export class Runner extends Actor {
  constructor(gltf, who) {
    super(gltf); this.who = who; this.root.rotation.y = Math.PI; this.tilt = new THREE.Group(); this.g.remove(this.root); this.tilt.add(this.root); this.g.add(this.tilt);
    this.root.scale.setScalar(TALL[who] || 1); this.key = who === 'tagadu' && this.root.getObjectByName('card'); if (this.key) this.keyq = this.key.quaternion.clone(); this.ks = 2; this.kt = 0; this.springs = new Springs(this.root, [[['tail1', 'tail2', 'tail3', 'tail4'], .13, 3.2, .14, 3.4], [['braid1', 'braid2', 'braid3', 'braid4'], .12, 3.2, .1, 3.6], ...(this.key ? [] : [[['card'], .12, 2.0, .06, 5]]), [['earL'], .05, 2.0, .05, 4], [['earR'], .05, 2.0, .05, 4]]);
    this.hand = this.root.getObjectByName('handR'); this.handL = this.root.getObjectByName('handL'); this.footL = this.root.getObjectByName('toeL'); this.footR = this.root.getObjectByName('toeR'); this.chest = this.root.getObjectByName('chest'); this.head = this.root.getObjectByName('head');
  }
  skin(i, studio) { const sk = this.sk = SKINS[this.who][i] || SKINS[this.who][0]; const ms = skinMaterials(sk, studio); this.mats = ms; this.root.traverse((o) => { if (!o.isMesh) return; const n = o.material.name || o.userData.mn; o.userData.mn = n.replace(/\.\d+$/, ''); o.material = ms[o.userData.mn] || ms.c_shell; }); this.root.traverse((o) => { if (o.name.startsWith('acc_') && !o.parent.name.startsWith('acc_')) o.visible = sk.acc.some((a) => o.name === 'acc_' + a); }); return sk; }
  update(dt, wind) { this.mixer.update(dt); if (this.key) { this.kt += dt * this.ks; this.ks += (2 - this.ks) * Math.min(1, dt * 1.5); this.key.quaternion.copy(this.keyq).multiply(q1.setFromAxisAngle(UP, this.kt)); } this.g.updateMatrixWorld(true); this.springs.update(dt, wind, this.g.getWorldPosition(v2).clone()); }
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
  constructor(scene, models) { this.pool = {}; for (const [k, n] of [['cow', 5], ['dog', 5], ['maker', 1], ['jogger', 3]]) this.pool[k] = [...Array(n)].map(() => { const a = new Actor(models[k]); a.root.traverse((o) => { if (o.isMesh) o.material = M.uber; }); a.g.visible = false; a.detail(false); scene.add(a.g); a.kind = k; return a; }); }
  get(kind, clip, seg, o) {
    const a = this.pool[kind].find((x) => !x.used); if (!a) return null; a.used = true; a.g.visible = true; const cl = kind + '_' + clip; a.play(cl, 0, { restart: true, from: Math.random() * a.clips[cl].getClip().duration }); let yaw = kind === 'jogger' ? -o.jog * Math.PI / 2 : clip === 'walk' ? 0 : Math.PI / 2 * (Math.random() < .5 ? 1 : -1) + (Math.random() - .5) * .5; if (kind === 'cow' && clip === 'stand') yaw = (Math.random() - .5) * .8 + (Math.random() < .5 ? Math.PI : 0); let fl = 0;
    const sc = kind === 'dog' ? 1.15 : 1; a.g.scale.setScalar(sc); const place = (x, s) => { const f = seg.f, r = seg.r; a.g.position.set(seg.ox + f.x * s + r.x * x, 0, seg.oz + f.y * s + r.y * x); a.g.rotation.y = seg.yaw + yaw; }; place(o.x, o.s);
    return { a, update: (dt, ob, ps) => { if (Math.abs(ob.s - ps) > 110) return; if (ob.jog && !fl) { if (ob.s - ps < 34 && ob.x * ob.jog > -7.2) ob.x -= ob.jog * 3.9 * dt; } if (fl) { ob.x += fl * dt * (kind === 'dog' ? 7 : 4.5); if (Math.abs(ob.x) > 5.5) fl = 0; } a.mixer.update(dt); place(ob.x, ob.s); }, flee: (sd) => { fl = sd; yaw = sd * Math.PI / 2; a.play(kind + (kind === 'dog' ? '_run' : kind === 'jogger' ? '_jog' : '_walk'), .15, { speed: kind === 'jogger' ? 1.5 : 2.2 }); }, release: () => { a.used = false; a.g.visible = false; } };
  }
}
export { Actor, Springs };
