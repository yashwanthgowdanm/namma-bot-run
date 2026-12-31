import * as THREE from 'three';
import { M, U, BEND, ghostly } from './materials.js';
/* A bus or a truck beside the camera hides half the street. While it does, a see-through twin takes its place, so the road behind it can be seen and the bus still shows where it is.
   The twin borrows the models already on the graphics chip. Making the shared material see-through itself would slow down every wall and lamp post in the picture. */
const MAX = 10, CLEAR = .3, _m = new THREE.Matrix4();
export class Peek {
  constructor(gfx, world) {
    this.gfx = gfx; this.W = world; this.on = new Map(); this.pool = []; const S = gfx.scene, kinds = ['uber', 'sign', 'window', 'tex', 'leaf'];
    this.dm = new THREE.ShaderMaterial({ uniforms: U, colorWrite: false, transparent: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2, vertexShader: `${BEND} void main(){ vec4 p = modelMatrix * vec4(position, 1.); p.xyz = bendWorld(p.xyz); gl_Position = projectionMatrix * viewMatrix * p; }`, fragmentShader: 'void main(){ gl_FragColor = vec4(0.); }' });
    this.em = new THREE.ShaderMaterial({ uniforms: U, colorWrite: false, transparent: true, side: THREE.DoubleSide, vertexShader: `${BEND} void main(){ vec4 p = modelMatrix * vec4(position, 1.); p.xyz = bendWorld(p.xyz); gl_Position = projectionMatrix * viewMatrix * p; }`, fragmentShader: 'void main(){ gl_FragColor = vec4(0.); gl_FragDepth = .99999; }' });   // and afterwards its distance is wiped again, or the speed blur would smear the street behind it
    this.geo = Object.fromEntries(kinds.map((k) => [k, world.batch[k]]).filter((x) => x[1]).map(([k, b]) => { const g = new THREE.BufferGeometry(); for (const a in b.geometry.attributes) g.setAttribute(a, b.geometry.attributes[a]); g.setIndex(b.geometry.index); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e9); g.setDrawRange(0, 3); return [k, g]; }));
    for (let i = 0; i < MAX; i++) { const k = kinds[i % 2 ? i >> 1 : 0]; if (this.geo[k]) this.make(k, S); }
  }
  /** One twin: its shape first, so nothing inside shines through, then its colours. */
  make(k, S = this.gfx.scene) {
    const g = this.geo[k].clone ? Object.assign(new THREE.BufferGeometry(), { attributes: this.geo[k].attributes, index: this.geo[k].index, boundingSphere: this.geo[k].boundingSphere }) : 0; g.setDrawRange(0, 3);
    const q = { k, g, d: new THREE.Mesh(g, this.dm), c: new THREE.Mesh(g, ghostly(k)), e: new THREE.Mesh(g, this.em), free: true, u: { value: 1 } }; q.d.renderOrder = 6; q.c.renderOrder = 7; q.e.renderOrder = 8;
    q.c.onBeforeRender = () => { q.c.material.opacity = q.a ?? 1; }; for (const m of [q.d, q.c, q.e]) { m.matrixAutoUpdate = false; m.frustumCulled = false; m.visible = false; S.add(m); this.gfx.noReflect.push(m); } this.pool.push(q); return q;
  }
  take(k) { let q = this.pool.find((x) => x.free && x.k === k); if (!q) { if (this.pool.length > 24) return null; q = this.make(k); } q.free = false; return q; }
  /** Is this one in the way? Only what stands taller than the camera, in a lane beside it, from just before its near end until the camera has passed it. */
  blocks(o, cs, cx, ch) { return o.veh && o.h && !o.h.dead && !o.fly && (o.ht || 0) > 1.5 && ch < o.ht + .5 && cs > o.s - o.d - 1.4 && cs < o.s + o.d + .4 && Math.abs(o.x - cx) > (o.hw || 1) * .6; }
  update(dt, run, cs, cx, ch) {
    if (run) for (const o of this.W.seg.obs) if (!this.on.has(o) && this.blocks(o, cs, cx, ch)) this.on.set(o, { h: o.h, a: 1, q: [] });
    for (const [o, e] of this.on) {
      const h = e.h, gone = h.dead || o.fly || o.h !== h || !run, want = !gone && this.blocks(o, cs, cx, ch) ? CLEAR : 1; e.a += Math.sign(want - e.a) * Math.min(Math.abs(want - e.a), dt * (want < 1 ? 4.6 : 7));
      if (gone || (want === 1 && e.a >= .999)) { this.drop(e); this.on.delete(o); continue; }
      h.b.forEach(([b, id, p], i) => {
        const k = p.mat, gi = p.ids[h.lv ?? 0]; if (!this.geo[k]) return; const q = e.q[i] || (e.q[i] = this.take(k)); if (!q) return; if (!(gi >= 0)) { q.d.visible = q.c.visible = q.e.visible = false; return; }
        const I = b._geometryInfo[b._instanceInfo[id].geometryIndex]; q.g.setDrawRange(I.start, I.count); b.getMatrixAt(id, _m); _m.elements[3] = 0; q.d.matrix.copy(_m); q.c.matrix.copy(_m); q.e.matrix.copy(_m); q.e.matrixWorldNeedsUpdate = q.d.matrixWorldNeedsUpdate = q.c.matrixWorldNeedsUpdate = true; q.a = e.a; q.c.visible = true; q.d.visible = q.e.visible = true;if (b.getVisibleAt(id)) b.setVisibleAt(id, false);
      });
    }
  }
  drop(e) { e.q.forEach((q) => { if (q) { q.free = true; q.d.visible = q.c.visible = q.e.visible = false; } }); const h = e.h; if (!h.dead) for (const [b, id, p] of h.b) b.setVisibleAt(id, p.ids[h.lv ?? 0] >= 0); }
  clear() { for (const e of this.on.values()) this.drop(e); this.on.clear(); }
}
