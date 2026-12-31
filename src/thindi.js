import * as THREE from 'three';
import { M, bent } from './materials.js';
/* Thindi, the digging machine who eats roads: her face and body, the road she throws up, and the crowd that runs from her. */
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), R = (a, b) => a + Math.random() * (b - a), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const PROF = [[3.66, 0], [3.6, .16], [3.35, .42], [2.7, .74], [1.8, .98], [.9, 1.1], [0, 1.14]], dome = (x, z) => { const r = Math.min(Math.hypot(x, z), 3.66); for (let i = 1; i < PROF.length; i++) if (r >= PROF[i][0]) { const [r1, d1] = PROF[i - 1], [r0, d0] = PROF[i]; return d0 + (d1 - d0) * (r - r0) / (r1 - r0); } return 1.14; };
const LONG = new Set(['ppl1', 'ppl2', 'ppl5', 'ppl6', 'ppl1b', 'ppl2b', 'ppl5b', 'ppl6b', 'ppl6c', 'ppl1c', 'ppl2c', 'ppl5c']);
export const partsOf = (g) => { const N = {}; g.scene.traverse((o) => { if (o.isMesh) { o.material = M.uber; o.castShadow = o.receiveShadow = true; N[o.name] = o; o.frustumCulled = false; } }); return N; };
export class Thindi {
  sy = 8.9;
  constructor(N, scene, fx) {
    this.N = N; this.fx = fx; const g = this.g = new THREE.Group(), t = this.turn = new THREE.Group(), b = this.b = new THREE.Group(); g.add(t); t.rotation.y = Math.PI; t.add(b); b.position.y = 4.05; scene.add(g); const add = (n, p = b, q) => { const o = N[n].clone(); o.position.set(...(q || [0, 0, 0])); p.add(o); return o; };
    add('g_body'); this.lug = add('g_lug'); this.head = new THREE.Group(); b.add(this.head); const h = this.head; add('g_face', h); this.jaw = add('g_jaw', h); this.ring = add('g_ring', b); this.drum = add('g_drum', h, [0, -1.78, 1.02]); this.hat = add('g_hat', b, [.5, 4.02, -1.5]); this.beacon = add('g_beacon', b, [-1.7, 3.72, -1.5]); this.beacon.rotation.z = .42; this.eyes = []; this.arms = [];
    for (const s of [-1, 1]) {
      const x = s * 1.3, z = 1.22, e = new THREE.Group(); e.position.set(x, z, dome(x, z) - .28); e.rotation.set(-.12, s * .2, 0); e.scale.setScalar(1.1); h.add(e); add('g_eye', e); const pu = add('g_pupil', e), lid = add('g_lid', e), brow = add('g_brow', e, [0, 1.28, .72]); this.eyes.push({ s, pu, lid, brow });
      const a = new THREE.Group(); a.position.set(s * 4.35, .2, -1.2); a.scale.setScalar(1.35); b.add(a); add('g_arm', a); const f = new THREE.Group(); f.position.set(0, .58, 1.7); a.add(f); add('g_fore', f); this.arms.push({ s, a, f });
    }
    this.t = 0; this.P = { lx: 0, ly: 0, lid: 0, brow: 0, tilt: 0, jaw: 0, ring: 5, drum: 9, shake: 1, arm: 1, pitch: 0, roll: 0, head: 0, wide: 0 }; this.v = 0; this.hatV = 0; this.hatA = 0; this.blinkT = 2;
  }
  /** Named looks: eyelids, eyebrows, mouth. */
  mood(n, k = 1) { const F = { grin: { lid: .1, brow: .1, tilt: -.12, jaw: .12, wide: 0 }, mad: { lid: .34, brow: -.16, tilt: .34, jaw: .5, wide: 0 }, joy: { lid: 0, brow: .34, tilt: -.22, jaw: .75, wide: .1 }, wait: { lid: .42, brow: .02, tilt: 0, jaw: -.02, wide: 0 }, look: { lid: 0, brow: .3, tilt: -.05, jaw: .05, wide: .06 } }[n]; this.want = F; this.mk = k * 9; }
  update(dt, v = 0) {
    const P = this.P, t = this.t += dt; this.v = v; if (this.want) for (const k in this.want) P[k] = damp(P[k], this.want[k], this.mk, dt); this.blinkT -= dt; if (this.blinkT < -.16) this.blinkT = R(1.6, 3.4); const bl = this.blinkT < 0 ? Math.sin(-this.blinkT / .16 * Math.PI) : 0;
    this.ring.rotation.z += P.ring * dt * .35; this.drum.rotation.x += P.drum * dt; this.lug.position.z = -((this.lz = ((this.lz || 0) - v * dt) % .6 + .6) % .6); const s = P.shake; this.b.position.x = Math.sin(t * 31) * .035 * s; this.b.position.y = 4.05 + (Math.sin(t * 23) * .035 + Math.abs(Math.sin(t * 6.2)) * .12) * s; this.b.rotation.z = Math.sin(t * 6.2) * .018 * s + P.roll; this.b.rotation.x = Math.sin(t * 12.4) * .008 * s + P.pitch; this.head.rotation.y = P.head * .12; this.head.position.y = Math.sin(t * 12.4) * .05 * s;
    this.jaw.position.y = -.62 * P.jaw - Math.abs(Math.sin(t * 9)) * .2 * Math.min(1, s); this.jaw.rotation.x = .1 * P.jaw; for (const e of this.eyes) { e.pu.rotation.set(-P.ly * .55, P.lx * .6, 0); e.pu.scale.setScalar(1); const l = clamp(P.lid + bl * (1.15 - P.lid), 0, 1.15); e.lid.rotation.x = -1.02 + l * 1.42; e.brow.position.y = 1.32 + P.brow; e.brow.rotation.z = e.s * P.tilt * -1; e.brow.rotation.x = -.1; }
    this.hatV += (-this.hatA * 90 - this.hatV * 5) * dt + (Math.random() - .5) * .9 * s; this.hatA += this.hatV * dt; this.hat.rotation.set(.12 + this.hatA * .6, .3, -.16 + this.hatA); this.hat.position.y = 4.02 + Math.abs(Math.sin(t * 6.2)) * .08 * s; this.beacon.rotation.y = t * 7;
    this.arms.forEach((q, i) => { const w = Math.sin(t * 8.5 + i * 2.2) * P.arm; q.a.rotation.set(-.35 - w * .42 + (P.reach || 0), q.s * (.18 + .1 * w), 0); q.f.rotation.set(-.55 + Math.sin(t * 8.5 + i * 2.2 + .9) * .6 * P.arm, 0, 0); });
  }
  put(W, seg, s, x = 0, y = 0) { this.s = s; W.toWorld(seg, s, x, y, this.g.position); this.g.rotation.y = seg.yaw; }
}
/** Broken road: big pieces that fly, bounce and settle. */
export class Slabs {
  constructor(N, scene, n = 46) { this.k = ['slab0', 'slab1', 'slab2', 'slab3', 'slab4', 'slab5', 'clod'].map((k) => { const m = new THREE.InstancedMesh(N[k].geometry, M.uber, n); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.count = n; scene.add(m); return { m, P: Array.from({ length: n }, () => ({ on: 0, p: V(), v: V(), q: new THREE.Quaternion(), w: V(), sc: 1, l: 0 })), i: 0 }; }); for (const k of this.k) k.m.visible = false; this.O = new THREE.Matrix4().makeScale(.001, .001, .001).setPosition(0, -400, 0); this.clear(); }
  clear() { for (const k of this.k) { for (const q of k.P) q.on = 0; } this.update(0); }
  throw(p, v, sc = 1, kind = Math.floor(Math.random() * 7), life = 5) { const k = this.k[kind], q = k.P[k.i = (k.i + 1) % k.P.length]; q.on = 1; q.still = 0; q.p.copy(p); q.v.copy(v); q.sc = sc; q.l = life; q.q.setFromEuler(new THREE.Euler(R(-.5, .5), R(0, 6.28), R(-.5, .5))); q.w.set(R(-6, 6), R(-3, 3), R(-6, 6)); return q; }
  rest(p, e, sc, kind, life = 99) { const q = this.throw(p, V(), sc, kind, life); q.q.setFromEuler(e); q.still = 1; return q; }
  update(dt) { const m4 = new THREE.Matrix4(), s = V(), dq = new THREE.Quaternion(), ax = V(); for (const k of this.k) { let any = 0; k.P.forEach((q, i) => { any |= q.on; if (q.on && dt) { q.l -= dt; if (q.l <= 0) q.on = 0; if (!q.still) { q.v.y -= 15 * dt; q.p.addScaledVector(q.v, dt); if (q.p.y < .16 * q.sc) { q.p.y = .16 * q.sc; if (q.v.y < 0) { q.v.y *= -.28; q.v.x *= .6; q.v.z *= .6; q.w.multiplyScalar(.45); } } const a = q.w.length() * dt; if (a > 1e-5) q.q.premultiply(dq.setFromAxisAngle(ax.copy(q.w).normalize(), a)); } } k.m.setMatrixAt(i, q.on ? m4.compose(q.p, q.q, s.setScalar(q.sc * Math.min(1, q.l * 3))) : this.O); }); if (any || k.any) k.m.instanceMatrix.needsUpdate = true; k.any = any; k.m.visible = !!any; } }
}
/** A painted board: draw(x, w, h) on a canvas, laid on a plane that bends with the road. */
export { LONG };
export const board = (w, h, draw, px = 400) => { const c = document.createElement('canvas'); c.width = w * px; c.height = h * px; draw(c.getContext('2d'), c.width, c.height); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), bent(new THREE.MeshStandardMaterial({ map: t, roughness: .6 }))); m.receiveShadow = true; m.frustumCulled = false; return m; };
