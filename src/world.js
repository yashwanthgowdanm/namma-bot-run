import * as THREE from 'three';
import { M } from './materials.js';
import { lampGlowMaterial } from './fx.js';

import { ZONES, HOME, AWAY, ZOB, BLD, DECOR, AHEAD, isRoad, ways, signFor } from './areas.js';
export { ZONES, HOME, AWAY };

export const LANE = 2.4, CH = 20;
// t: jump | slide | block; h top height, b clear height underneath, d half depth
const OB = {
  barricade: { t: 'jump', h: 1.0, d: .15 }, pothole: { t: 'jump', h: .42, d: .7, soft: 1 }, crates: { t: 'jump', h: .85, d: .3 }, sacks: { t: 'jump', h: .75, d: .3 }, planter: { t: 'jump', h: .85, d: .35 }, trackbox: { t: 'jump', h: .7, d: .3 }, luggage: { t: 'jump', h: .8, d: .25 }, log: { t: 'jump', h: .65, d: .3 },
  boom: { t: 'slide', b: 1.12, h: 2.0, d: .15 }, garland: { t: 'slide', b: 1.1, h: 2.5, d: .1 }, scaffold: { t: 'slide', b: 1.15, h: 3.2, d: .4 }, pipe: { t: 'slide', b: 1.12, h: 1.9, d: .3 }, branch: { t: 'slide', b: 1.15, h: 2.4, d: .3 }, laundry: { t: 'slide', b: 1.1, h: 2.4, d: .1 },
  jersey: { t: 'block', h: 1.95, d: .28 }, hoardblock: { t: 'block', h: 2.8, d: .4 }, kiosk: { t: 'block', h: 2.9, d: .9 }, dosacart: { t: 'block', h: 2.6, d: .6 }, coconutcart: { t: 'block', h: 2.4, d: .6 }, flowerstall: { t: 'block', h: 2.5, d: .6 }, fruitstall: { t: 'block', h: 2.4, d: .7 },
  auto: { t: 'block', h: 1.85, d: 1.35, veh: 1 }, taxi: { t: 'block', h: 1.6, d: 1.95, veh: 1 }, car: { t: 'block', h: 1.6, d: 1.95, veh: 1 }, bus: { t: 'block', h: 3.1, d: 4.8, veh: 1 }, bus2: { t: 'block', h: 3.1, d: 4.8, veh: 1 }, tanker: { t: 'block', h: 2.8, d: 3.4, veh: 1 }, scooter: { t: 'block', h: 1.7, d: .8, veh: 1 }, metro_front: { t: 'block', h: 3.6, d: 6, veh: 1 },
  fallenpillar: { t: 'jump', h: .62, d: .35 }, lintel: { t: 'slide', b: 1.2, h: 2.44, d: .4 }, boulderblock: { t: 'block', h: 2.0, d: 1.0 }, bananacart: { t: 'block', h: 2.4, d: .6 },
  fishcrates: { t: 'jump', h: .85, d: .3 }, netrack: { t: 'slide', b: 1.12, h: 2.7, d: .1 }, boatblock: { t: 'block', h: 1.6, d: .7 },
  nutstall: { t: 'block', h: 2.3, d: .7 }, foodtruck: { t: 'block', h: 2.6, d: 2.7, veh: 1 }, parcelbox: { t: 'jump', h: .78, d: .3 }, hookload: { t: 'block', h: 3.2, d: .4 }, movebar: { t: 'block', h: 1.7, d: .35 },
  cow: { t: 'block', h: 1.7, d: .95, ani: 'cow' }, cowlie: { t: 'block', h: 1.7, d: .8, ani: 'cow' }, dogsleep: { t: 'jump', h: .4, d: .3, ani: 'dog' },
};
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3();
const _sph = new THREE.Sphere(), _box = new THREE.Box3();
const HEAVY = new Set([...Object.values(BLD).flat().map((e) => e[0]), 'raintree', 'coffeebush', 'gopuram', 'coconutcart', 'flowerstall', 'fruitstall', 'nutstall']);   // detail is dropped sooner on these
const GATES = new Set(['metro', 'malles', 'ram', 'cha', 'man', 'nel', 'tum', 'has', 'hos']);   // real railway towns, and the metro tunnel
const ZERO = new THREE.Matrix4().makeScale(0, 0, 0);

export class World {
  constructor(gfx, models) {
    this.gfx = gfx; this.scene = gfx.scene; this.pre = {}; const parts = [];
    for (const g of [models.city, models.things]) for (const o of g.scene.children) { const l = []; o.traverse((c) => { if (c.isMesh) { c.updateMatrixWorld(); const ge = c.geometry; for (const n of Object.keys(ge.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(n)) ge.deleteAttribute(n); l.push({ mat: c.material.name.replace(/\.\d+$/, ''), geo: ge }); } }); this.pre[o.name] = l; }
    // fold "name@1" / "name@2" (distant versions) into the full model; most only need a shorter triangle list
    const lodName = (n, i) => this.pre[n + '@' + i]; for (const n of Object.keys(this.pre)) { if (n.includes('@')) continue; for (const p of this.pre[n]) { p.lods = [1, 2].map((i) => { const l = lodName(n, i); return l ? l.find((q) => q.mat === p.mat) || null : undefined; }); parts.push(p); } } for (const n of Object.keys(this.pre)) if (n.includes('@')) delete this.pre[n];
    this.batch = {}; this.shapes(); const cap = { uber: 3800, sign: 1700, window: 900, leaf: 1700, road: 170 };
    for (const k in cap) { const ps = parts.filter((p) => p.mat === k); let v = 0, i = 0; for (const p of ps) { v += p.geo.attributes.position.count; i += p.geo.index.count; for (const q of p.lods) if (q) { i += q.geo.index.count; if (q.geo.attributes.position.array !== p.geo.attributes.position.array) v += q.geo.attributes.position.count; } }
      const b = new THREE.BatchedMesh(cap[k], v, i, M[k]); b.sortObjects = k === 'uber' || k === 'leaf'; b.renderOrder = { uber: 0, leaf: 1, window: 2, sign: 3, road: 5 }[k]; b.frustumCulled = false; b.castShadow = k === 'uber' || k === 'leaf'; b.receiveShadow = true;
      const obr = b.onBeforeRender, cc = this.cull || (this.cull = new THREE.PerspectiveCamera()); b.perObjectFrustumCulled = true;
      b.onBeforeRender = (r, s, c, g, m) => { cc.fov = Math.min(140, c.fov * 1.28); cc.aspect = gfx.cam.aspect * 1.12; cc.near = .1; cc.far = c.isMirror ? gfx.Q.rfar : 420; cc.updateProjectionMatrix(); cc.matrixWorld.copy(c.matrixWorld); cc.matrixWorldInverse.copy(c.matrixWorldInverse); b._visibilityChanged = true; obr.call(b, r, s, cc, g, m); }; b.onBeforeShadow = (r, o, c, sc, g, m) => { b._visibilityChanged = true; obr.call(b, r, null, sc, g, m); };
      for (const p of ps) { const same = p.lods.map((q) => q && q.geo.attributes.position.array === p.geo.attributes.position.array); const lists = [p.geo.index.array, ...p.lods.filter((q, j) => same[j]).map((q) => q.geo.index.array)]; const all = new Uint32Array(lists.reduce((a, x) => a + x.length, 0)); let o = 0; const off = lists.map((x) => { all.set(x, o); o += x.length; return o - x.length; });
        const g = new THREE.BufferGeometry(); for (const a in p.geo.attributes) g.setAttribute(a, p.geo.attributes[a]); g.setIndex(new THREE.BufferAttribute(all, 1)); const id = b.addGeometry(g), info = b._geometryInfo[id]; b.getBoundingSphereAt(id, _sph); b.getBoundingBoxAt(id, _box); const base = info.indexStart; info.indexCount = info.count = lists[0].length; p.ids = [id]; let li = 1;
        p.lods.forEach((q, j) => { if (!q) { p.ids.push(q === undefined ? id : -1); return; } if (same[j]) { const c = { ...info, indexStart: base + off[li], start: base + off[li], indexCount: lists[li].length, count: lists[li].length }; li++; b._geometryInfo.push(c); p.ids.push(b._geometryCount++); } else p.ids.push(b.addGeometry(q.geo)); }); p.id = id; } this.batch[k] = b; this.scene.add(b); }
    gfx.noReflect.push(this.batch.road); for (const k in this.batch) { const b = this.batch[k], G = b.geometry; for (let i = 0; i < b._geometryCount; i++) { b.getBoundingSphereAt(i, _sph); b.getBoundingBoxAt(i, _box); } for (const a of [...Object.values(G.attributes), G.index]) a.onUpload(function () { this.array = new this.array.constructor(0); }); }
    // spinning pickups
    this.pool = {}; for (const n of ['coin', 'token', 'battery', 'dosa', 'idli', 'vada', 'coffee', 'magnet', 'shield', 'double', 'jetpack', 'autokey']) {
      const cnt = n === 'coin' || n === 'token' ? 260 : 10; const ms = this.pre[n].map((p) => { const im = new THREE.InstancedMesh(p.geo, p.mat === 'sign' ? M.signSpin : M.uberSpin, cnt); im.frustumCulled = false; im.castShadow = cnt < 20; for (let i = 0; i < cnt; i++) im.setMatrixAt(i, ZERO); im.count = 0; this.scene.add(im); return im; }); this.pool[n] = { ms, top: 0, free: [...Array(cnt).keys()] }; }
    for (const n in this.pre) if (!this.pool[n]) for (const p of this.pre[n]) { p.geo = null; for (const q of p.lods) if (q) q.geo = null; }
    this.glowDecals(); this.seed = 1; this.anim = models.animals; this.O = new THREE.Matrix4();
  }
  /** Measure every obstacle from its real mesh: half width, and the height of its top (or underside) along its length. */
  shapes() {
    const N = 32, v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], p = new THREE.Vector3(); for (const n in OB) { const O = OB[n], ps = this.pre[n]; if (!ps || O.ani || O.t === 'pit') continue; let zb = 0, hw = 0; for (const q of ps) { q.geo.computeBoundingBox(); const b = q.geo.boundingBox; zb = Math.max(zb, -b.min.z, b.max.z); }
      const top = new Float32Array(N).fill(-1), low = new Float32Array(N).fill(99); for (const q of ps) { if (q.mat === 'leaf') continue; const P = q.geo.attributes.position, I = q.geo.index.array; for (let i = 0; i < I.length; i += 3) { for (let k = 0; k < 3; k++) v[k].fromBufferAttribute(P, I[i + k]); const L = Math.max(v[0].distanceTo(v[1]), v[1].distanceTo(v[2]), v[2].distanceTo(v[0])), m = Math.min(12, Math.max(1, Math.ceil(L / .15))); for (let a = 0; a <= m; a++) for (let b = 0; b <= m - a; b++) { p.set(0, 0, 0).addScaledVector(v[0], a / m).addScaledVector(v[1], b / m).addScaledVector(v[2], 1 - (a + b) / m); if (p.y > .25 && p.y < 1.7) hw = Math.max(hw, Math.abs(p.x)); if (Math.abs(p.x) > .75 || p.y > 5) continue; const c = Math.min(N - 1, Math.max(0, Math.floor((p.z / zb + 1) / 2 * N))); top[c] = Math.max(top[c], p.y); if (p.y > .6) low[c] = Math.min(low[c], p.y); } } }
      O.zb = zb; O.hw = Math.min(1.32, hw); O.top = top; O.low = Math.min(...low); if (O.t !== 'slide') O.d = O.veh ? zb : Math.min(O.d + .15, zb); }
  }
  /** Highest point of obstacle o between a and b metres past its middle. */
  topAt(o, a, b) { const O = OB[o.name] || OB.metro_front; if (!O.top || O.soft || o.name === 'metro_mid') return o.ht; const n = O.top.length, f = Math.cos(o.ry) >= 0 ? 1 : -1, ix = (u) => Math.floor((-u * f / O.zb + 1) / 2 * n); let c0 = ix(a), c1 = ix(b), m = -1; if (c0 > c1) [c0, c1] = [c1, c0]; for (let c = Math.max(0, c0); c <= Math.min(n - 1, c1); c++) m = Math.max(m, O.top[c]); return m; }
  rnd() { this.seed = (this.seed * 16807) % 2147483647; return this.seed / 2147483647; }
  pick(a) { return a[Math.floor(this.rnd() * a.length)]; }
  /** light pools under street lamps after dark */
  glowDecals() {
    const g = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2); const m = lampGlowMaterial(); this.glow = new THREE.InstancedMesh(g, m, 90); this.glow.frustumCulled = false; this.glow.userData.free = [...Array(90).keys()]; for (let i = 0; i < 90; i++) this.glow.setMatrixAt(i, ZERO); this.scene.add(this.glow);
  }
  matrix(seg, x, y, s, ry = 0, sc = 1) { _m.compose(_p.set(x, y, -s), _q.setFromEuler(_e.set(0, ry, 0)), typeof sc === 'number' ? _s.set(sc, sc, sc) : _s.set(...sc)); return _m.premultiply(seg.M); }
  add(list, seg, name, x, y, s, ry = 0, sc = 1, lv = 0) {
    const ps = this.pre[name]; if (!ps) { console.warn('no prefab', name); return null; } const h = { b: [], name, lv, x, s }; this.matrix(seg, x, y, s, ry, sc);
    for (const p of ps) { const b = this.batch[p.mat]; try { const gi = p.ids[lv]; const id = b.addInstance(gi < 0 ? p.id : gi); if (gi < 0) b.setVisibleAt(id, false); b.setMatrixAt(id, _m); h.b.push([b, id, p]); } catch (e) { if (!this.warned) { this.warned = 1; console.warn('batch full', p.mat); } } }
    if (list) list.push(h); if ((name === 'lamp' || name === 'oldlamp' || name === 'flyover') && this.glow.userData.free.length) { const i = this.glow.userData.free.pop(); const k = name === 'lamp' ? 2 : 0; const c = Math.cos(ry), sn = Math.sin(ry); this.matrix(seg, x + sn * k, .05 + (x > 4.2 || x < -4.2 ? (Math.abs(x + sn * k) > 4.2 ? .16 : 0) : 0), s - c * k, 0, name === 'lamp' ? 11 : 6); this.glow.setMatrixAt(i, _m); this.glow.instanceMatrix.needsUpdate = true; h.glow = i; }
    return h;
  }
  move(h, seg, x, y, s, ry = 0, sc = 1) { this.matrix(seg, x, y, s, ry, sc); for (const [b, id] of h.b) b.setMatrixAt(id, _m); }
  /** swap a placed model to its near / middle / far version */
  lod(h, lv) { if (!h || h.dead || h.lv === lv) return; h.lv = lv; for (const [b, id, p] of h.b) { const gi = p.ids[lv]; b.setVisibleAt(id, gi >= 0); if (gi >= 0) b.setGeometryIdAt(id, gi); } }
  lodAt(d) { const k = this.gfx.Q.lod * (this.lodBoost || 1); return d < 34 * k ? 0 : d < 92 * k ? 1 : 2; }
  del(h) { if (!h || h.dead) return; h.dead = 1; for (const [b, id] of h.b) b.deleteInstance(id); if (h.glow !== undefined) { this.glow.setMatrixAt(h.glow, ZERO); this.glow.instanceMatrix.needsUpdate = true; this.glow.userData.free.push(h.glow); } }

  // ---------------------------------------------------------------- segments
  newSeg(zone, ox, oz, yaw, first, len) {
    const n = len ?? 17 + Math.floor(this.rnd() * 5); const g = { zone, ox, oz, yaw, chunks: new Map(), obs: [], items: [], n, L: (n + 1) * CH + 14, first, next: first ? -8 : 1, bl: first ? -150 : 21, br: first ? -150 : 21, row: first ? 62 : 78, par: this.par = 1 - (this.par || 0), dyn: [], trainT: 2, last: -1, batt: 120, food: 60, power: 150, sp: 0 };
    g.M = new THREE.Matrix4().compose(new THREE.Vector3(ox, 0, oz), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, yaw, 0)), new THREE.Vector3(1, 1, 1)); g.f = new THREE.Vector2(-Math.sin(yaw), -Math.cos(yaw)); g.r = new THREE.Vector2(Math.cos(yaw), -Math.sin(yaw)); return g;
  }
  toWorld(seg, s, x, y, out) { return out.set(seg.ox + seg.f.x * s + seg.r.x * x, y, seg.oz + seg.f.y * s + seg.r.y * x); }
  reset(zone = 'mg', seed = (Math.random() * 1e9) | 0) {
    this.seed = seed % 2147483646 + 1; this.homeward = false; for (const g of [this.seg, this.old, ...(this.arms || [])]) if (g) this.killSeg(g); this.old = null; this.arms = null; this.par = 1; this.turns = 0; this.seen = { [zone]: 1 }; this.prevZone = null;
    this.lv = 0; this.seg = this.newSeg(zone, 0, 0, 0, true, 14); this.junctionDone = false; this.speed = 12; this.view = 210 * this.gfx.Q.view; this.fill(this.seg, 0, this.view);
  }
  killSeg(g) { for (const c of g.chunks.values()) c.forEach((h) => this.del(h)); g.chunks.clear(); for (const o of g.obs) this.delOb(o); for (const it of g.items) this.freeItem(it); for (const d of g.dyn) this.del(d.h); g.obs = []; g.items = []; g.dyn = []; }
  delOb(o) { if (o.h) this.del(o.h); if (o.ani) { o.ani.release(); o.ani = null; } }
  fill(g, s, view, decorOnly) {
    while (g.next <= g.n && g.next * CH < s + view) { const l = []; g.chunks.set(g.next, l); this.decor(g, g.next, l); g.next++; if (g.next > g.n) this.junction(g, l); }
    if (!decorOnly) while (g.row < Math.min(s + view - 25, g.L - 78)) this.rowGen(g);
  }
  /** One or two ways on from here, always real neighbours. A single way on is a sharp bend. */
  options(z) { const seen = this.seen || (this.seen = {}); const c = ways(z, this.prevZone, this.homeward).map((k) => [k, (seen[k] || 0) + (k === this.prevZone ? 1.5 : 0) + this.rnd() * .9]).sort((a, b) => a[1] - b[1]).map((e) => e[0]).slice(0, 2); for (const k of c) seen[k] = (seen[k] || 0) + (c.length > 1 ? .5 : 1); if (c.length === 1) return this.rnd() < .5 ? [c[0], null] : [null, c[0]]; return this.rnd() < .5 ? c : [c[1], c[0]]; }
  junction(g, l) {
    const L = g.L, A = (...a) => this.add(l, g, ...a), rural = isRoad(g.zone), one = g.opt = this.options(g.zone); A('g_cross', 0, 0, L); A('g_back', 0, 0, L + 18); void one;
    A('gantry', 0, 0, L - 27); (g.over = g.over || []).push({ s: L - 27, h: 7.6 }); g.opt.forEach((z, i) => { const x = i ? 2.75 : -2.75; if (z) { A('sgn_' + signFor(g.zone, z, this.homeward).key, x, 6.6, L - 27.5); A(i ? 'arrowR' : 'arrowL', x, 5.0, L - 27.5); } else A('bendboard', x, 3.45, L - 27.4, 0, .85); });
    for (let i = -2; i <= 2; i++) A(i % 2 ? 'hoardblock' : 'jersey', i * 2.25, 0, L + 9); if (g.opt[0]) A('arrowL', -5.4, 1.4, L + 9); if (g.opt[1]) A('arrowR', 5.4, 1.4, L + 9); for (const x of [-7, 7]) A('cone', x, 0, L + 8.5); g.opt.forEach((z, i) => { if (!z) for (let k = -2; k <= 2; k++) A(k % 2 ? 'hoardblock' : 'jersey', i ? 9 : -9, 0, L + k * 2.25, i ? -Math.PI / 2 : Math.PI / 2); });
    const o = g.opt.filter(Boolean), pal = o.includes('mysuru') ? 'palace' : o.includes('hampi') ? 'hampi' : o.includes('lalbagh') && this.rnd() < .6 ? 'glass' : o.includes('majestic') && this.rnd() < .6 ? 'station' : o.includes('park') ? 'vidhana' : o.includes('market') ? 'temple' : AHEAD[o[0]] || AHEAD.mg;
    if (pal === 'palace') { A('mysorepalace', 0, .16, L + 30); for (const x of [-16, -11, 11, 16]) A('palm', x, .16, L + 21, x); for (const x of [-21, -6, 6, 21]) A('flowers', x, .16, L + 20); }
    else if (pal === 'hampi') { A('hgopuram', 0, .16, L + 22, 0, 1.3); A('mantapa', -14, .16, L + 21); A('mantapa', 14, .16, L + 21); A('boulders3', -25, .16, L + 30); A('hillrock', 12, .16, L + 52, 1, 1.4); A('hillrock', -16, .16, L + 56, 2, 1.5); A('chariot', 7.4, .16, L + 18.5, .4, .8); }
    else if (pal === 'vidhana') { A('vidhana', 0, .16, L + 30); for (const x of [-16, -12, 12, 16]) A('palm', x, .16, L + 21, x); A('fountain', -13, .16, L + 26, 0, .6); A('fountain', 13, .16, L + 26, 0, .6); }
    else if (pal === 'glass') { A('glasshouse', 0, .16, L + 23); for (const x of [-20, 20]) A('raintree', x, .16, L + 22, x); for (const x of [-12, 12]) A('flowers', x, .16, L + 20); }
    else if (pal === 'station') { A('citystation', 0, .16, L + 21); for (const x of [-20, 20]) A('palm', x, .16, L + 20, x); }
    else if (pal === 'temple') { A('gopuram', 0, .16, L + 20, 0, 1.25); A('mk3', -13, .16, L + 20); A('mk4', 12.6, .16, L + 20); A('mk5', -23, .16, L + 20); A('mk2', 22, .16, L + 20); }
    else if (pal === 'fort') { A('fortwall', -11, .1, L + 20); A('fortwall', 9, .1, L + 20); A('gopuram', 3, .1, L + 34, 0, 1.4); for (const x of [-20, 20]) A('raintree', x, .1, L + 24, x); }
    else if (pal === 'rock') { A('hillrock', 0, -.5, L + 44, 1, 1.6); A('boulders1', -13, 0, L + 24, 1, 1.3); A('boulders3', 12, 0, L + 25, 2, 1.3); for (const x of [-21, -6, 6, 20]) A('neem', x, .1, L + 20 + (x & 3), x, .9); }
    else if (pal === 'green') { A('hillgreen', 0, -1, L + 56, 1, 1.4); A('hillgreen', -34, -1, L + 60, 3, 1.3); A('hillgreen', 36, -1, L + 60, 5, 1.3); for (const x of [-20, -12, -4, 4, 12, 20]) A(x % 3 ? 'raintree' : 'areca', x, .1, L + 20 + (x & 3), x, 1); }
    else { A(pal[0], -15, .16, L + 20); A(pal[1], 0, .16, L + 20); A(pal[2], 15.5, .16, L + 20); if (rural) for (const x of [-24, 24]) A('raintree', x, .1, L + 21, x); }
    if (!rural) { for (const x of [-19, -9, 9, 19]) A('lamp', x, 0, L + 15, 0); for (let i = 0; i < 10; i++) A('ppl' + (1 + i % 14), -18 + i * 4 + this.rnd(), .16, L + 15.6 + this.rnd() * 1.6, this.rnd() - .5); } else for (const x of [-9, 9]) A('lamp', x, 0, L + 15, 0);
  }
  spawnArms() {
    const g = this.seg, C = this.toWorld(g, g.L, 0, 0, new THREE.Vector3()); this.arms = [1, -1].map((d, i) => { if (!g.opt[i]) return null; const a = this.newSeg(g.opt[i], C.x, C.z, g.yaw + d * Math.PI / 2, false); a.par = (g.par + 1 + i) % 3; return a; });
    this.arms.forEach((a) => { if (!a) return; if (a.zone === 'metro') { this.portal(a); a.rv = g.zone === 'silk'; } const l = []; const train = ['mysuru', 'hampi', 'mlr'].includes(g.zone) && a.zone === 'majestic'; if (a.zone === 'mysuru') { a.chunks.set(0, l); this.add(l, a, 'mygate', 0, 0, 30); (a.over = a.over || []).push({ s: 30, h: 11 }); } if (train) { a.train = 1; a.chunks.set(0, l); this.add(l, a, 'footbridge', 0, 0, 27); this.add(l, a, 'citystation', -13, .1, 50, Math.PI / 2); a.bl = 69; (a.over = a.over || []).push({ s: 27, h: 9.2 }); } });
  }
  portal(a) { const l = a.chunks.get(0) || []; a.chunks.set(0, l); this.add(l, a, 'portal', 0, 0, 24); for (const s of [1, -1]) { this.add(l, a, 'mk' + (s > 0 ? 2 : 4), s * 13.4, 0, 23.5, 0); this.add(l, a, 'mg4', s * 24, 0, 24, 0); } }
  turn(dir) {   // dir: -1 left, 1 right
    const g = this.seg; if (!this.arms) this.spawnArms(); const keep = dir < 0 ? 0 : 1; if (this.arms[1 - keep]) this.killSeg(this.arms[1 - keep]); if (this.old) this.killSeg(this.old); this.old = g; this.prevZone = g.zone; for (const o of g.obs) this.delOb(o); g.obs = []; this.seg = this.arms[keep]; this.arms = null; this.turns++; const a = g.zone, b = this.seg.zone; if (!isRoad(b)) this.homeward = false; if (['mysuru', 'hampi', 'mlr'].includes(a) && isRoad(b)) this.homeward = true; return this.seg;
  }
  update(s, dt, speed) {
    const g = this.seg; this.speed = speed; this.fill(g, s, this.view);
    if (!this.keep) for (const [i, l] of g.chunks) if ((i + 1) * CH < s - 16 && i !== g.n) { l.forEach((h) => this.del(h)); g.chunks.delete(i); }
    for (const [i, l] of g.chunks) { const d = i === g.n + 0 && i * CH < s ? 0 : Math.max(0, i * CH - s, s - (i + 1) * CH), lv = this.lodAt(d); if (l.lv !== lv || l.n !== l.length || l.lb !== this.lodAt(d * 2.3)) { l.lv = lv; l.n = l.length; l.lb = this.lodAt(d * 2.3); const lb = this.lodAt(d * 2.3); for (const h of l) this.lod(h, HEAVY.has(h.name) ? lb : lv); } }
    if (this.arms) for (const a of this.arms) if (a) for (const [i, l] of a.chunks) { const lv = this.lodAt(Math.hypot(g.L - s, i * CH)); if (l.lv !== lv || l.n !== l.length) { l.lv = lv; l.n = l.length; for (const h of l) this.lod(h, lv); } }
    for (const o of g.obs) if (o.h) this.lod(o.h, this.lodAt(Math.max(0, o.s - (o.d || 1) - s - 8)));
    if (g.L - s < this.view * .95 && !this.arms) this.spawnArms(); if (this.arms) for (const a of this.arms) if (a && a.next < 1 + (this.view * .62) / CH) { this.fill(a, 0, Math.min(a.next * CH + 1, this.view * .62), true); break; }
    if (this.old && s > 42) { this.killSeg(this.old); this.old = null; }
    for (let i = g.obs.length - 1; i >= 0; i--) { const o = g.obs[i];
      o.ps = o.s; o.px = o.x; if (o.v && !o.fly) { if (o.s - s < 95) this.drive(g, o, s, dt); } else if (o.sw && !o.fly && o.s - s < 90) this.swing(g, o, dt);
      if (o.fly) { o.fly.t += dt; const t = o.fly.t; o.s += o.fly.vs * dt; if (o.h) this.move(o.h, g, o.x + o.fly.vx * t, Math.max(0, o.fly.vy * t - 14 * t * t), o.s, o.ry + t * o.fly.w, 1); if (t > 1.6) { this.delOb(o); g.obs.splice(i, 1); continue; } }
      if (o.ani) { o.ani.update(dt, o, s); }
      if (o.s + (o.d || 1) < s - 9) { this.delOb(o); g.obs.splice(i, 1); } }
    for (let i = g.items.length - 1; i >= 0; i--) { const it = g.items[i]; if (it.s < s - 7) { this.freeItem(it); g.items.splice(i, 1); } }
    // trains on the MG Road viaduct, and on the tracks beside you
    if (g.zone === 'mg' || g.zone === 'indira') { g.trainT -= dt; if (g.trainT < 0) { g.trainT = 13 + this.rnd() * 8; const dir = this.rnd() < .5 ? 1 : -1; for (let k = 0; k < 4; k++) { const h = this.add(null, g, k === 0 ? 'metro_front' : 'metro_mid', 0, -60, 0); g.dyn.push({ h, s: s + (dir > 0 ? 190 + k * 12.3 : -70 - k * 12.3), v: dir > 0 ? -16 : speed + 17, x: dir > 0 ? -13.7 : -10.5, y: 9.3, ry: dir > 0 ? 0 : Math.PI, ttl: 22 }); } } }
    for (let i = g.dyn.length - 1; i >= 0; i--) { const d = g.dyn[i]; d.s += d.v * dt; d.ttl -= dt; this.move(d.h, g, d.x, d.y, d.s, d.ry); if (d.ttl < 0 || d.s > g.L - 20 || d.s < s - 90) { this.del(d.h); g.dyn.splice(i, 1); } }
  }
  /** Traffic behaves like traffic: brakes behind whatever is in its lane, or signals and changes lane if there is room. */
  drive(g, o, s, dt) {
    const dir = Math.sign(o.v0 ?? (o.v0 = o.v)), front = (q) => dir > 0 ? (o.s - o.d) - (q.s + q.d) : (q.s - q.d) - (o.s + o.d); let gap = 1e9, best = null; for (const q of g.obs) if (q !== o && !q.fly && !q.away && q.t !== 'none' && q.t !== 'wall' && q.t !== 'rail' && (q.t === 'pit' || Math.abs(q.x - o.x) < 1.5 || (o.turn !== undefined && q.lane === o.to) || (q.sw && q.sw.path.includes(o.lane))) && (dir > 0 ? q.s < o.s : q.s > o.s)) { const k = front(q) - (q.t === 'gate' && !q.fly ? 16 : 0); if (k > (q.t === 'gate' ? -17 : -1.5) && k < gap) { gap = k; best = q; } }
    const free = (l) => { const x = l * LANE; return !g.obs.some((q) => q !== o && q.t !== 'none' && (q.t === 'pit' || Math.abs(q.x - x) < 1.5 || q.sw) && (dir > 0 ? q.s < o.s + 6 && q.s > o.s - 24 : q.s > o.s - 6 && q.s < o.s + 24)); }; const near = o.s - s;
    if (o.turn === undefined && o.kind !== 'rail' && near > 13) { const want = best && gap < 9 ? 1 : o.cut && near < 46 ? 2 : 0; if (want) { const c = [-1, 1].map((k) => o.lane + k).filter((l) => Math.abs(l) < 2 && free(l) && (dir < 0 || !g.obs.some((q) => q !== o && q.t === 'block' && Math.abs(q.s - o.s) < 9 && q.lane !== o.lane && q.lane !== l))); if (c.length) { o.to = c[Math.floor(this.rnd() * c.length)]; o.turn = 0; o.sig = Math.sign(o.to - o.lane); } o.cut = 0; } }
    if (o.turn !== undefined) { o.turn += dt; const k = Math.min(1, Math.max(0, (o.turn - .75) / .75)), e = k * k * (3 - 2 * k); if (k > 0 && o.lane !== o.to && e > .5) o.lane = o.to; o.x = (o.x0 ?? (o.x0 = o.x)) + (o.to * LANE - o.x0) * e; o.yw = Math.sin(Math.PI * k) * .3 * o.sig * dir; if (k >= 1) { o.x = o.to * LANE; o.turn = undefined; o.x0 = undefined; o.yw = 0; o.sig = 0; } }
    const lim = Math.max(0, gap - 1.2) * 1.6; const tv = Math.min(Math.abs(o.v0), lim); o.sp = o.sp === undefined ? Math.abs(o.v0) : o.sp + Math.max(-16 * dt, Math.min(5 * dt, tv - o.sp)); o.s -= dir * o.sp * dt; this.move(o.h, g, o.x, 0, o.s, o.ry + (o.yw || 0));
  }
  /** Crane loads and rolling barriers: hold in a lane, warn, then move across. */
  swing(g, o, dt) { const w = o.sw; w.t += dt; const P = w.hold + w.go, c = Math.floor(w.t / P), u = (w.t % P - w.hold) / w.go, k = Math.max(0, u), e = k * k * (3 - 2 * k), n = w.path.length, a = w.path[c % n], b = w.path[(c + 1) % n]; o.x = (a + (b - a) * e) * LANE; o.lane = Math.round(o.x / LANE); o.warn = w.t % P > w.hold - .5; this.move(o.h, g, o.x, 0, o.s, o.ry + (o.name === 'hookload' ? Math.sin(w.t * 1.7) * .18 : 0)); }
  // ---------------------------------------------------------------- scenery
  decor(g, i, l) {
    const s0 = i * CH, lv0 = this.lodAt(1e3),  z = g.zone, R = () => this.rnd(), A = (n, x, y, s, ry, sc) => this.add(l, g, n, x, y, s, ry, sc, lv0), H = Math.PI / 2; const near = s0 < 60 && !g.first || s0 > g.L - 90; const face = (sd) => -sd * H;
    A(z === 'srp' && i >= 6 && i <= 9 ? 'g_bridge' : ZONES[z].ground, 0, -.02 * g.par, s0 + 10);
    const row = (sd, x, y, set, key) => { while (g[key] < s0 + CH) { const [n, w] = set[Math.floor(R() * set.length)]; if (n === g['l' + key]) continue; g['l' + key] = n; if (g[key] + w > g.L - 15) { g[key] = 1e9; break; } A(n, sd * x, y, g[key] + w / 2, face(sd)); g[key] += w + .3; } };
    const ppl = (n, x0, x1, y) => { for (let k = 0; k < n; k++) { const sd = R() < .5 ? 1 : -1; A('ppl' + (1 + Math.floor(R() * 14)), sd * (x0 + R() * (x1 - x0)), y, s0 + R() * 20, face(sd) + (R() - .5) * 1.6, .95 + R() * .12); } };
    if (DECOR[z]) DECOR[z]({ A, row, ppl, pick: (a) => this.pick(a), R, i, s0, H, face, near, g, z }); else if (z === 'mg') {
      row(1, 9.3, .16, BLD.mg, 'br'); if (i % 2 === 0 && s0 < g.L - 40) A('viaduct', -12.3, 0, s0 + 20); if (i % 2) A(this.pick(['tabebuia', 'gulmohar']), -6.3, .16, s0 + 10, R() * 6, .82 + R() * .2); else A('jacaranda', 7.2, .16, s0 + 4, R() * 6, .62);
      A('lamp', -4.8, .16, s0 + 3, -H * -1); A('lamp', 4.8, .16, s0 + 13, -H); if (i % 4 === 1) A('busstop', 6.5, .16, s0 + 6, -H); if (i % 4 === 3) A(this.pick(['coffeestall', 'flowerstall', 'fruitstall']), 6.8, .16, s0 + 9, -H); if (i % 5 === 2) A('bench', -5.6, .16, s0 + 15, H); if (i % 3 === 0) A('bin', 5.1, .16, s0 + 17, -H);
      if (!near) { A(this.pick(['raintree', 'neem', 'gulmohar']), -21 - R() * 5, 0, s0 + R() * 18, R() * 6, .9 + R() * .3); A('palm', -30 - R() * 8, 0, s0 + R() * 20, R() * 6); } if (i % 6 === 4) A('billboard', -19, 0, s0 + 8, .5); A('fence', -16.8, 0, s0 + 5, H); A('fence', -16.8, 0, s0 + 9, H); A('fence', -16.8, 0, s0 + 13, H); A('fence', -16.8, 0, s0 + 17, H); ppl(4, 5.2, 8.6, .16); if (i % 7 === 5) A('traffic', 4.9, .16, s0 + 2, 0, [-1, 1, 1]); if (i % 5 === 0) A('hedge', -8.6, .16, s0 + 15, H);
    } else if (z === 'park') {
      const big = i % 9; g.v0 = g.v0 ?? (s0 + 20); for (const sd of [1, -1]) { A('hedge', sd * 7.4, .1, s0 + 4, H); A('hedge', sd * 7.4, .1, s0 + 9, H); if (R() < .7) A('hedge', sd * 7.4, .1, s0 + 14, H); A('oldlamp', sd * 5.2, .12, s0 + (sd > 0 ? 2 : 12), H); if (R() < .6) A('bench', sd * 6.2, .12, s0 + 7 + R() * 8, face(sd)); A('flowers', sd * 9.2, .1, s0 + 6 + R() * 8, H);
        A('grass', sd * (9.6 + R() * 3), .1, s0 + 3 + R() * 4, 0, 1.4); A('grass', sd * (10 + R() * 5), .1, s0 + 13 + R() * 4, 1, 1.5);
        A(this.pick(['gulmohar', 'jacaranda', 'raintree', 'tabebuia', 'neem']), sd * (10.5 + R() * 3), .1, s0 + 3 + R() * 14, R() * 6, .85 + R() * .35); if (!near) { const lm = (sd < 0 && big >= 2 && big <= 5) || (sd > 0 && big >= 6 && big <= 8); if (!lm) { A(this.pick(['raintree', 'neem', 'bamboo', 'jacaranda']), sd * (19 + R() * 6), .1, s0 + R() * 20, R() * 6, 1 + R() * .4); A(this.pick(['raintree', 'neem', 'palm']), sd * (30 + R() * 9), .1, s0 + R() * 20, R() * 6, 1 + R() * .4); } } }
      if (!near && big === 3) { A('vidhana', -29, .1, s0 + 20, H); A('fountain', -18, .1, s0 + 20); } if (!near && big === 7) { A('redcourt', 27, .1, s0 + 10, -H); } if (!near && big === 0) A('bandstand', 16, .1, s0 + 10); ppl(2, 5, 6.6, .12); if (i % 5 === 1) A('coconutcart', 6, .12, s0 + 17, -H);
    } else if (z === 'market') {
      const sp = i % 7; if (sp === 3 && !near) { A('krmarket', 7.6, .14, Math.max(g.br, s0) + 13.5, -H); g.br = Math.max(g.br, s0) + 27.2; } if (sp === 5 && !near) { A('gopuram', -7.4, .14, Math.max(g.bl, s0) + 5.4, H, 1.15); g.bl = Math.max(g.bl, s0) + 11.4; }
      row(1, 7.2, .14, BLD.market, 'br'); row(-1, 7.2, .14, BLD.market, 'bl'); A('pole', 4.75, .14, s0 + 10, 0); A('cables', 4.75, 0, s0 + 20, 0); if (i % 2) A('stringlights', 0, 0, s0 + 5, 0, [1.05, 1, 1]); else A('bunting', 0, .4, s0 + 14); if (i % 4 === 2) A('marigoldarch', 0, 0, s0 + 18); if (i % 3 === 0) A('stringlights', 0, .8, s0 + 15, 0, [1.05, 1, 1]);
      for (const sd of [1, -1]) if (R() < .75) A(this.pick(['flowerstall', 'fruitstall', 'coconutcart', 'dosacart', 'coffeestall']), sd * 5.75, .14, s0 + 3 + R() * 14, face(sd), .92); ppl(6, 4.7, 6.6, .14); A('rangoli', (R() < .5 ? -1 : 1) * 5, .15, s0 + 12, 0, .6);
    } else if (z === 'tech') {
      row(1, 12.6, .05, BLD.tech, 'br'); if (i % 2 === 0 && s0 < g.L - 40) A('flyover', -13.5, 0, s0 + 20); if (!near && i % 2 === 1) { const [n] = BLD.tech[Math.floor(R() * 4)]; A(n, -24, .05, s0 + 10, H); }
      A('palm', 9.4, .05, s0 + 3, R() * 6, .85); A('palm', -7.6, .16, s0 + 11, R() * 6, .8); A('lamp', 4.8, .16, s0 + 8, -H); A('lamp', -4.8, .16, s0 + 18, H); A('hedge', 7.2, .16, s0 + 5, H); A('hedge', 7.2, .16, s0 + 14, H); if (i % 4 === 2) A('busstop', 6.4, .16, s0 + 10, -H); if (i % 5 === 1) A('billboard2', 9, 0, s0 + 9, -.45); if (i % 3 === 0) A('coffeestall', -6.6, .16, s0 + 4, H); ppl(4, 5, 8, .16); if (i % 3 === 1) A(this.pick(['neem', 'tabebuia']), -7, .16, s0 + 2, R() * 6, .7);
    } else if (z === 'mysuru') {
      const pal = i % 9; if (pal === 3 && !near) { A('mysorepalace', -27, .1, s0 + 22, H); A('fountain', -15.5, .1, s0 + 8); A('fountain', -15.5, .1, s0 + 36); } if (pal === 7 && !near) A('church', -20, .1, s0 + 10, H); row(1, 8.6, .1, BLD.mysuru, 'br');
      for (const sd of [1, -1]) A('oldlamp', sd * 5.1, .14, s0 + (sd > 0 ? 3 : 13), H, 1.15); A('hedge', -7.6, .14, s0 + 4, H); A('hedge', -7.6, .14, s0 + 9, H); A('hedge', -7.6, .14, s0 + 14, H); A('flowers', -9.4, .1, s0 + 8, H); if (i % 2) A(this.pick(['gulmohar', 'jacaranda']), -11.5, .08, s0 + 2 + R() * 4, R() * 6, .8); if (!near && (pal < 2 || pal > 5) && pal !== 7) { A('raintree', -22 - R() * 5, .08, s0 + R() * 18, R() * 6); A('palm', -31, .08, s0 + R() * 18, R() * 6); } A('palm', 7.4, .14, s0 + 10, R() * 6, .74); if (i % 3 === 0) A('bunting', 0, .5, s0 + 6); if (i % 5 === 2) A('marigoldarch', 0, 0, s0 + 15); if (i % 4 === 1) A(this.pick(['flowerstall', 'coconutcart', 'coffeestall']), 6.4, .14, s0 + 15, -H, .92); if (i % 4 === 3) A('bench', -5.7, .14, s0 + 11, H); ppl(5, 4.9, 6.9, .14);
    } else if (z === 'hampi') {
      for (const sd of [1, -1]) { const q = (i * 2 + (sd > 0 ? 1 : 0)) % 9; if (!near) { if (q === 2) A('mantapa', sd * 9.4, .05, s0 + 10, face(sd)); else if (q === 5) A('chariot', sd * 11.5, .05, s0 + 10, face(sd) + .3); else if (q === 7) A('hgopuram', sd * 13, .05, s0 + 11, face(sd), 1.1); else if (q === 4 || q === 0) A('ruinpillars', sd * 9.2, .05, s0 + 6 + R() * 8, face(sd)); else A('ruinwall', sd * 8.8, .05, s0 + 10, face(sd)); A(this.pick(['boulders1', 'boulders3', 'boulders2']), sd * (18 + R() * 7), 0, s0 + R() * 18, R() * 6, 1 + R() * .5); if (R() < .4) A('hillrock', sd * (42 + R() * 14), -1, s0 + 10, R() * 6, 1 + R() * .7); } else A('ruinpillars', sd * 9.2, .05, s0 + 10, face(sd));
        A('bananaplant', sd * (6.6 + R()), .1, s0 + 2 + R() * 5, R() * 6, .9 + R() * .4); A('bananaplant', sd * (7 + R() * 1.4), .1, s0 + 11 + R() * 6, R() * 6, .9 + R() * .5); if (R() < .5) A('boulders2', sd * (7.4 + R() * 2), 0, s0 + R() * 18, R() * 6, .5); A('grass', sd * (6.6 + R() * 5), .04, s0 + R() * 16, 0, 1.2); if (R() < .45) A('palm', sd * (14 + R() * 6), 0, s0 + R() * 18, R() * 6, 1 + R() * .3); }
      if (i % 4 === 1) A('bananacart', 5.9, .1, s0 + 8, -H); if (i % 5 === 3) A('coconutcart', -5.9, .1, s0 + 12, H); ppl(3, 5, 6.8, .1);
    } else if (z === 'mlr') {
      row(1, 9.7, .1, BLD.mlr, 'br'); A('seawall', -7.3, .1, s0 + 5, H); if (i % 3) A('seawall', -7.3, .1, s0 + 14, H); A('palm', -8.6 - R() * 2, -.1, s0 + 2 + R() * 4, R() * 6, .9 + R() * .3); A('palm', -11 - R() * 4, -.1, s0 + 11 + R() * 6, R() * 6, 1 + R() * .3); A('palm', 7.8, .16, s0 + 13, R() * 6, .72); A('lamp', 4.8, .16, s0 + 6, -H); A('lamp', -4.8, .16, s0 + 16, H);
      if (i % 2) A(this.pick(['boat1', 'boat2']), -17 - R() * 3, -.12, s0 + 4 + R() * 10, R() * 6); if (R() < .6) A('beachumbrella', -12.5 - R() * 3, -.12, s0 + R() * 18, R() * 6); if (i % 4 === 2) A('beachhut', -13, -.12, s0 + 10, H); if (i % 8 === 5 && !near) A('lighthouse', -20.5, -.1, s0 + 10, H); if (R() < .5) A(this.pick(['boat1', 'boat2']), -34 - R() * 40, -.42, s0 + R() * 20, R() * 6, 1.4); if (i % 4 === 0) A(this.pick(['coconutcart', 'fruitstall', 'coffeestall']), 6.9, .16, s0 + 9, -H); if (i % 5 === 1) A('bench', -5.8, .16, s0 + 9, H, 1); ppl(5, 5, 6.8, .16);
    } else {
      const st = i % 6 === 3 || i % 6 === 4; A('trackbed', 0, 0, s0 + 10); A('g_city', 0, 0, s0 + 10);
      if (g.rv && i === 3) { A('gantry', 0, 0, s0 + 2); A('sgn_rvc', 0, 6.6, s0 + 1.5); (g.over = g.over || []).push({ s: s0 + 2, h: 7.6 }); }
      if (st) { A('station', 0, 0, s0 + 10); for (let k = 0; k < 7; k++) { const sd = R() < .5 ? 1 : -1; A('ppl' + (1 + Math.floor(R() * 14)), sd * (5 + R() * 2), 1.06, s0 + R() * 20, face(sd) + (R() - .5)); } } else { A('catenary', 0, 0, s0 + 10); if (i % 6 === 2 && i > 2) 0; }
      if (!near) for (const sd of [1, -1]) { if ((i + (sd > 0 ? 1 : 0)) % 2 === 0) A('skyblock1', sd * (24 + R() * 6), -11, s0 + (sd > 0 ? 12 : 4), sd > 0 ? -H * (R() < .5 ? 1 : 2) * 0 : 0); A(this.pick(['raintree', 'palm', 'gulmohar', 'neem']), sd * (12 + R() * 6), -11, s0 + R() * 20, R() * 6, 1.15 + R() * .4); A('raintree', sd * (38 + R() * 14), -11, s0 + R() * 20, R() * 6, 1.3); if (R() < .2) A(this.pick(['tc1', 'tc4', 'tc2']), sd * (58 + R() * 10), -11, s0 + 10, face(sd)); if (R() < .16) A('gopuram', sd * 20, -11, s0 + 6, face(sd), 1.2); }
    }
  }
  // ---------------------------------------------------------------- gameplay rows
  ob(g, name, lane, s, extra = {}) {
    const { h: ht, ...d } = OB[name]; for (let i = g.obs.length - 1; i >= 0; i--) { const q = g.obs[i]; if (q.lane === lane && (q.v || extra.v) && q.t !== 'none' && Math.abs(q.s - s) < q.d + d.d + 3) { if (!q.v) return null; this.delOb(q); g.obs.splice(i, 1); } } const o = { name, ...d, ht, lane, x: lane * LANE, s, ry: 0, ...extra }; if (d.ani) { o.ani = this.anim.get(d.ani, name === 'cowlie' ? 'lie' : name === 'dogsleep' ? 'sleep' : this.rnd() < .25 && d.ani === 'cow' ? 'walk' : 'stand', g, o); if (!o.ani) return null; } else { if (o.v === undefined && d.veh && this.rnd() < .5) o.ry = Math.PI; if (g.zone !== 'metro' && d.veh && !o.v && d.d < 3) o.ry += (this.rnd() - .5) * .05; o.h = this.add(null, g, name === 'dosacart' ? name : name, o.x, 0, s, o.ry); }
    g.obs.push(o); return o;
  }
  item(g, type, x, y, s) { const p = this.pool[type]; if (!p.free.length) return; let mi = 0; for (let j = 1; j < p.free.length; j++) if (p.free[j] < p.free[mi]) mi = j; const i = p.free[mi]; p.free[mi] = p.free[p.free.length - 1]; p.free.pop(); if (i >= p.top) { p.top = i + 1; for (const m of p.ms) { m.count = p.top; m.visible = true; } } const it = { type, x, y, s, i }; this.placeItem(g, it); g.items.push(it); return it; }
  placeItem(g, it) { this.matrix(g, it.x, it.y, it.s, 0, it.type === 'coin' || it.type === 'token' ? 1.05 : 1.45); for (const m of this.pool[it.type].ms) { m.setMatrixAt(it.i, _m); m.instanceMatrix.needsUpdate = true; } }
  freeItem(it) { if (it.gone) return; it.gone = 1; const p = this.pool[it.type]; for (const m of p.ms) { m.setMatrixAt(it.i, ZERO); m.instanceMatrix.needsUpdate = true; } p.free.push(it.i); while (p.top > 0 && p.free.includes(p.top - 1)) p.top--; for (const m of p.ms) { m.count = p.top; m.visible = p.top > 0; } }
  coins(g, lane, s, n, y = .85, gap = 1.7) { const t = g.zone === 'metro' && this.rnd() < .5 ? 'token' : 'coin'; for (let i = 0; i < n; i++) this.item(g, t, lane * LANE, typeof y === 'function' ? y(i / (n - 1)) : y, s + i * gap); }
  rowGen(g) {
    const s = g.row, R = () => this.rnd(), Z = ZOB[g.zone], v = Math.max(12, this.speed), lv = this.lv || 0, T = (g.first ? 0 : 1) + this.turns; const lanes = [-1, 0, 1].sort(() => R() - .5); let adv = v * (1.55 - Math.min(.34, T * .04 + lv * .09)); const r = R(), hard = Math.min(1, T * .07 + s / 1400 + lv * .22);
    const station = g.zone === 'metro' && [3, 4].includes(Math.floor(s / CH) % 6), bridge = g.zone === 'srp' && s > 110 && s < 205, q0 = R();
    if (GATES.has(g.zone) && !g.gate && lv >= .3 && s > 150 && s < g.L - 130 && !station && !(g.zone === 'metro' && [3, 4].includes(Math.floor((s + 16) / CH) % 6)) && g.last !== 'move' && g.last !== 'works' && R() < .34) {   // a closing gate: one lane stays open longest
      const q = s + 14, open = lanes[0]; g.gate = 1; g.obs.push({ name: 'gateframe', t: 'none', lane: 9, x: 0, s: q, d: 1, h: this.add(null, g, 'gateframe', 0, 0, q) }); if (g.zone !== 'metro') g.obs.push({ name: 'railcross', t: 'none', lane: 9, x: 0, s: q + 4, d: 1, h: this.add(null, g, 'railcross', 0, 0, q + 4) });
      lanes.forEach((l, i) => { g.obs.push({ name: 'gatepanel', t: 'gate', gate: 1, open: i === 0, uc: i === 1 ? 1.7 : 1.05, lane: l, x: l * LANE, s: q, d: .12, hw: 1.16, ht: 3.4, b: 2.5, ry: 0, h: this.add(null, g, 'gatepanel', l * LANE, 2.5, q) }); g.obs.push({ name: 'gatesign', t: 'none', lane: 9, x: l * LANE, s: q, d: 1, h: this.add(null, g, i === 0 ? 'gateok' : 'gateno', l * LANE, 4.42, q - .36) }); }); this.coins(g, open, q - 9, 5); this.coins(g, open, q - .5, 3, .5, 1.7); adv = 26 + v * 1.7; g.last = 'gate';
    } else if (lv >= .5 && q0 < Math.min(.26, .1 + lv * .05) && g.last !== 'works' && s > 90) {   // works: a swinging load or a barrier on wheels
      const h = this.ob(g, R() < .55 && !station && !bridge ? 'hookload' : 'movebar', lanes[0], s + 4, { ry: 0 }) || { name: '' }; const wide = R() < .5; h.sw = { t: R() * 3, hold: Math.max(.75, 1.25 - lv * .1), go: .6, path: wide ? [-1, 0, 1, 0] : [lanes[0], lanes[0] ? 0 : lanes[1]] }; if (h.name === 'hookload') g.obs.push({ name: 'crane', t: 'none', lane: 9, x: 6.3, s: s + 4, d: 1, h: this.add(null, g, 'crane', 6.3, 0, s + 4, 0, [-1, 1, 1]) }); this.coins(g, lanes[2], s + 1, 5); adv += 5; g.last = 'works';
    } else if (lv >= .4 && q0 > 1 - Math.min(.3, .1 + lv * .06) && s > 90 && !station) {   // set pieces that need a plan
      const a = lanes[0], b = lanes[1], c = lanes[2], gap = v * Math.max(.82, 1.08 - lv * .05); if (R() < .5) { this.ob(g, this.pick(Z.jump), 0, s); this.ob(g, this.pick(Z.jump), -1, s) ; this.ob(g, this.pick(Z.jump), 1, s); for (const l of [-1, 0, 1]) this.ob(g, this.pick(Z.slide), l, s + gap); this.coins(g, 0, s + gap - 2.6, 4, .5, 1.7); adv = gap + v * 1.35; }
      else { const e = R() < .5 ? 1 : -1, st = (n, l, q) => this.ob(g, n, l, q, { v: 0 }) || this.ob(g, 'jersey', l, q); const B_ = Z.block.filter((n) => !n.startsWith('cow')); st(this.pick(B_), e, s); st(this.pick(B_), 0, s); st(this.pick(B_), -e, s + gap * 1.15); if (R() < .5) st(this.pick(B_), 0, s + gap * 1.15); this.coins(g, -e, s - 5, 6); this.coins(g, e, s + gap * 1.15 - 4, 6); adv = gap * 1.15 + v * 1.3; } g.last = 'plan'; void a; void b; void c;
    } else if (r < .2 && s > 110 && g.last !== 'pit' && !station && !bridge) {   // flooded dig: grind or wall-run across
      const o = { name: 'pit', t: 'pit', s: s + 9, d: 7, x: 0, h: this.add(null, g, 'pit', 0, 0, s + 9) }; g.obs.push(o); const w = R() < .55 ? (R() < .5 ? 1 : -1) : 0; const rails = w ? [R() < .6 ? -w : 0] : lanes.slice(0, R() < .5 ? 2 : 1);
      for (const l of rails) { g.obs.push({ name: 'rail', t: 'rail', lane: l, x: l * LANE, s: s + 9, d: 8.6, h: this.add(null, g, 'rail', l * LANE, 0, s + 9) }); this.coins(g, l, s + 2.5, 8, 1.75, 1.75); }
      if (w) { g.obs.push({ name: 'wallrun', t: 'wall', side: w, x: w * 4.0, s: s + 9, d: 9, h: this.add(null, g, 'wallrun', w * 4.0, 0, s + 9) }); for (let i = 0; i < 8; i++) this.item(g, 'coin', w * 3.1, 2.2, s + 2.4 + i * 1.75); } g.last = 'pit'; adv = 22 + v * 1.2;
    } else if (r < .42) {   // long vehicles in one or two lanes
      const two = R() < .3 + hard * .4; const n = this.pick(Z.long); const ls = lanes.slice(0, two ? 2 : 1); let len = 0; for (const l of ls) { const o = this.ob(g, n, l, s + 6, { v: 0 }) || { d: 5, s, x: l * LANE, h: null }; if (!o.h) continue; len = Math.max(len, o.d * 2); if (n === 'metro_front') { o.ry = 0; this.move(o.h, g, o.x, 0, o.s, 0); if (R() < .6) { const o2 = { ...o, name: 'metro_mid', s: o.s + 12.3, h: this.add(null, g, 'metro_mid', o.x, 0, o.s + 12.3) }; g.obs.push(o2); len = 24; } } }
      const free = lanes[2]; this.coins(g, free, s + 1, Math.min(9, len / 1.7 | 0)); if (len > 9 && hard > .3 && R() < .5) this.low(g, free, s + 6, Z); adv += len; g.last = 'long';
    } else if (r < .6) {   // traffic: towards you, or slower ahead of you; later on it cuts across after signalling
      const cnt = R() < .4 + hard * .3 ? 2 : 1, same = g.zone !== 'metro' && R() < .3; for (let i = 0; i < cnt; i++) { const n = this.pick(Z.move), cut = g.zone !== 'metro' && R() < Math.min(.75, lv * .45 + s / 4000) ? 1 : 0; const o = this.ob(g, n, lanes[i], s + (same ? 4 : 26) + i * 11, { v: n === 'metro_front' ? 9 : same ? -(4 + R() * 3) : 5 + R() * 5, ry: same ? Math.PI : 0, cut }); if (o && n === 'metro_front') o.kind = 'rail'; } this.coins(g, lanes[2], s, 7); adv += 14; g.last = 'move';
    } else {   // mixed row, at least one lane always passable
      const k = R(); const full = k < .35 + hard * .3; const c = full ? 3 : k < .75 ? 2 : 1; let passable = c < 3; for (let i = 0; i < c; i++) { const last = i === c - 1 && !passable; const q = R(); const ty = last ? (R() < .55 ? 'jump' : 'slide') : q < .36 ? 'jump' : q < .62 ? 'slide' : 'block'; if (ty !== 'block') passable = true; const n = this.pick(Z[ty]); const o = this.ob(g, n, lanes[i], s + (R() - .5) * (c < 3 ? 3 : 0)) || this.ob(g, Z.jump[0], lanes[i], s);
          if (o && o.t === 'jump' && R() < .5) this.coins(g, lanes[i], s - 4.2, 6, (t) => .9 + Math.sin(t * Math.PI) * 1.55, 1.7); if (o && o.t === 'slide' && R() < .4) this.coins(g, lanes[i], s - 2.6, 4, .5, 1.7); }
      if (c < 3 && R() < .65) this.coins(g, lanes[2], s - 5, 7); g.last = 'mix';
    }
    const fl = lanes[2] * LANE, ms = s + adv * .62; if ((g.batt -= adv) < 0) { this.item(g, 'battery', fl, 1.0, ms); g.batt = 105 + R() * 45; } else if ((g.food -= adv) < 0) { this.item(g, this.pick(['dosa', 'idli', 'vada']), fl, 1.0, ms); g.food = 55 + R() * 40; } else if ((g.power -= adv) < 0) { this.item(g, this.pick(['coffee', 'autokey', 'jetpack', 'magnet', 'shield', 'double', 'magnet', 'shield']), fl, 1.1, ms); g.power = 170 + R() * 90; }
    g.row += adv;
  }
  low(g, lane, s, Z) { this.ob(g, this.pick(R2(this) ? Z.jump : Z.slide), lane, s) || this.ob(g, 'barricade', lane, s); }
  /** knock an obstacle flying (coffee / auto / shield). Animals simply trot aside. */
  knock(o, side) { if (o.fly || o.away) return; if (o.ani) { o.away = 1; o.ani.flee(side || (this.rnd() < .5 ? 1 : -1)); o.t = 'none'; return; } o.t = 'none'; o.fly = { t: 0, vx: (side || (this.rnd() < .5 ? 1 : -1)) * (5 + this.rnd() * 5), vy: 9 + this.rnd() * 3, vs: 14, w: (this.rnd() - .5) * 9 }; o.v = 0; }
}
const R2 = (w) => w.rnd() < .5;
export { OB };
