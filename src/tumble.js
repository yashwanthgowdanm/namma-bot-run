import * as THREE from 'three';
/** Real falls. For a robot: fifteen weighted points held together like a skeleton, thrown by the crash and stopped by the road.
 *  For things: a solid box that spins, bounces on its corners and comes to rest. */
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), clamp = THREE.MathUtils.clamp;
const P = ['hips', 'chest', 'head', 'armL', 'armR', 'foreL', 'foreR', 'handL', 'handR', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR'];
const I = Object.fromEntries(P.map((n, i) => [n, i]));
//              hips chest head  shoulders  elbows    hands     hips      knees     ankles
const RAD =    [.13, .15, .13, .08, .08, .05, .05, .05, .05, .1, .1, .06, .06, .06, .06];
const INV =    [.5, .5, .8, .8, .8, 1.5, 1.5, 2, 2, .7, .7, 1.1, 1.1, 1.4, 1.4];
const RIGID = ['hips', 'chest', 'armL', 'armR', 'thighL', 'thighR'], STICK = [['armL', 'foreL'], ['foreL', 'handL'], ['armR', 'foreR'], ['foreR', 'handR'], ['thighL', 'shinL'], ['shinL', 'footL'], ['thighR', 'shinR'], ['shinR', 'footR'], ['chest', 'head'], ['armL', 'head'], ['armR', 'head']];
//  joints that must not fold up completely, or pass through the body: [a, b, share of the straight length]
const APART = [['armL', 'handL', .45], ['armR', 'handR', .45], ['thighL', 'footL', .5], ['thighR', 'footR', .5], ['shinL', 'shinR', .14, 1], ['footL', 'footR', .13, 1], ['handL', 'hips', .2, 1], ['handR', 'hips', .2, 1], ['foreL', 'chest', .19, 1], ['foreR', 'chest', .19, 1], ['shinL', 'chest', .34, 1], ['shinR', 'chest', .34, 1], ['head', 'hips', .5, 1]];
const G = -17;   // a little stronger than Earth's: a fall that reads as heavy at this size

export class Tumble {
  constructor(root) { this.root = root; this.b = P.map((n) => root.getObjectByName(n)); this.ok = this.b.every(Boolean) && ['spine', 'neck', 'footL'].every((n) => root.getObjectByName(n)); if (!this.ok) return; this.on = false; this.p = P.map(() => V()); this.o = P.map(() => V()); this.all = []; root.getObjectByName('hips').traverse((b) => { if (b.isBone && !/^(sk\d|tail|braid|ear|eye|card)/.test(b.name)) this.all.push(b); }); this.q0 = this.all.map(Q); this.pq = Q(); }
  /** Let go of the body. vel and spin are in world axes, floor is the height of the road, wall(point, radius) pushes a point out of whatever was hit. */
  start(vel, spin, floor, wall) {
    this.on = true; this.t = 0; this.floor = floor; this.wall = wall; this.still = 0; this.hit = 0; this.root.updateWorldMatrix(true, true); const p = this.p, c = V(); this.b.forEach((b, i) => { p[i].setFromMatrixPosition(b.matrixWorld); }); p[I.head].y += .06; p[I.chest].y += .1; c.copy(p[0]).add(p[1]).multiplyScalar(.5);
    this.len = STICK.map(([a, b]) => p[I[a]].distanceTo(p[I[b]])); this.rig = []; for (let i = 0; i < 6; i++) for (let j = i + 1; j < 6; j++) { const a = I[RIGID[i]], b = I[RIGID[j]]; this.rig.push([a, b, p[a].distanceTo(p[b])]); }
    const full = (a, m, b) => p[I[a]].distanceTo(p[I[m]]) + p[I[m]].distanceTo(p[I[b]]); this.far = [full('armL', 'foreL', 'handL'), full('armR', 'foreR', 'handR'), full('thighL', 'shinL', 'footL'), full('thighR', 'shinR', 'footR')];
    const w = V(), r = V(); this.v0 = p.map((q) => { r.copy(q).sub(c); w.copy(spin).cross(r); return w.clone().add(vel); }); this.first = true; this.all.forEach((b, i) => b.getWorldQuaternion(this.q0[i])); this.F0 = this.frame(Q()); this.d0 = {}; for (const [a, b] of STICK.slice(0, 8)) this.d0[a] = p[I[b]].clone().sub(p[I[a]]).normalize(); this.d0.head = p[I.head].clone().sub(p[I.chest]).normalize();
  }
  /** Which way the trunk faces now. */
  frame(q) { const p = this.p, up = V().copy(p[I.chest]).sub(p[I.hips]).normalize(), rt = V().copy(p[I.armL]).sub(p[I.armR]).add(V().copy(p[I.thighL]).sub(p[I.thighR])); rt.addScaledVector(up, -rt.dot(up)).normalize(); const f = V().copy(rt).cross(up); return q.setFromRotationMatrix(new THREE.Matrix4().makeBasis(rt, up, f)); }
  step(dt) {
    if (!this.on || dt <= 0) return 0; const p = this.p, o = this.o, n = Math.max(1, Math.ceil(dt / .008)), h = dt / n, d = V(); let thud = 0; if (this.first) { this.first = false; for (let i = 0; i < 15; i++) o[i].copy(p[i]).addScaledVector(this.v0[i], -h); this.h = h; }
    for (let s = 0; s < n; s++) {
      const k = h / this.h; this.h = h; for (let i = 0; i < 15; i++) { d.copy(p[i]).sub(o[i]).multiplyScalar(k * (1 - .25 * h)); if (d.length() > 14 * h) d.setLength(14 * h); o[i].copy(p[i]); p[i].add(d); p[i].y += G * h * h; }
      for (let it = 0; it < 7; it++) {
        for (const [a, b, l] of this.rig) this.link(a, b, l, 1); STICK.forEach(([a, b], i) => this.link(I[a], I[b], this.len[i], 1));
        APART.forEach(([a, b, l, abs], i) => { const m = abs ? l : this.far[i] * l, x = I[a], y = I[b]; if (p[x].distanceToSquared(p[y]) < m * m) this.link(x, y, m, .6); });
        for (let i = 0; i < 15; i++) { const y = this.floor + RAD[i]; if (p[i].y < y) { const vy = (o[i].y - p[i].y) / h; if (it === 0 && vy > 1.6) thud = Math.max(thud, vy); p[i].y = y; if (it === 6) { const f = Math.min(1, 9 * h + (vy > 0 ? .1 : 0)); o[i].x += (p[i].x - o[i].x) * f; o[i].z += (p[i].z - o[i].z) * f; o[i].y = y - Math.max(0, vy) * .22 * h; } } if (this.wall) this.wall(p[i], RAD[i], o[i]); }
      }
    }
    this.t += dt; let e = 0; for (let i = 0; i < 15; i++) e = Math.max(e, p[i].distanceToSquared(o[i])); this.still = Math.sqrt(e) / this.h < .25 ? this.still + dt : 0; return thud;
  }
  link(a, b, l, k) { const p = this.p, d = tA.copy(p[b]).sub(p[a]), m = d.length() || 1e-4, w = INV[a] + INV[b], f = (m - l) / m / w * k; p[a].addScaledVector(d, f * INV[a]); p[b].addScaledVector(d, -f * INV[b]); }
  /** Turn the bones to follow the points. */
  apply() {
    if (!this.on) return; const p = this.p, dR = this.frame(tQ).multiply(tR.copy(this.F0).invert()), D = {}; const arc = (key, a, b, from) => { const dir = tA.copy(p[I[b]]).sub(p[I[a]]).normalize(), was = tB.copy(this.d0[key]).applyQuaternion(from); return Q().setFromUnitVectors(was, dir).multiply(from); };
    const trunk = dR.clone(); for (const s of ['L', 'R']) { D['arm' + s] = arc('arm' + s, 'arm' + s, 'fore' + s, trunk); D['fore' + s] = D['hand' + s] = arc('fore' + s, 'fore' + s, 'hand' + s, D['arm' + s]); D['thigh' + s] = arc('thigh' + s, 'thigh' + s, 'shin' + s, trunk); D['shin' + s] = D['foot' + s] = D['toe' + s] = arc('shin' + s, 'shin' + s, 'foot' + s, D['thigh' + s]); } D.head = arc('head', 'chest', 'head', trunk); D.neck = trunk.clone().slerp(D.head, .5);
    const hb = this.b[0]; hb.parent.updateWorldMatrix(true, false); hb.position.copy(p[0]).applyMatrix4(tM.copy(hb.parent.matrixWorld).invert());
    this.all.forEach((b, i) => { const w = tS.copy(D[b.name] || trunk).multiply(this.q0[i]); b.parent.getWorldQuaternion(tR); b.quaternion.copy(tR.invert().multiply(w)); b.updateMatrixWorld(false); });
  }
  get hips() { return this.p[0]; }
  stop() { this.on = false; }
}

/** A thing that has been knocked loose. Position is its middle, in metres along the street: x across, y up, z = -distance. */
export class Loose {
  constructor(hx, hy, hz, x, y, s, ry, v, w) { this.h = V(hx, hy, hz); this.p = V(x, y + hy, -s); this.q = Q().setFromAxisAngle(UPV, ry); this.v = v; this.w = w; this.i = 3 / (hx * hx + hy * hy + hz * hz); this.t = 0; this.rest = 0; this.hits = 0; }
  step(dt) {
    this.t += dt; if (this.rest > .25) return 0; let thud = 0; const n = Math.max(1, Math.ceil(dt / .012)), h = dt / n, c = tA, r = tB, u = tC;
    for (let s = 0; s < n; s++) { this.v.y += G * h; this.p.addScaledVector(this.v, h); const wl = this.w.length(); if (wl > 1e-3) this.q.premultiply(tQ.setFromAxisAngle(u.copy(this.w).divideScalar(wl), wl * h)); this.q.normalize();
      let low = 0; for (let k = 0; k < 8; k++) { r.set(k & 1 ? this.h.x : -this.h.x, k & 2 ? this.h.y : -this.h.y, k & 4 ? this.h.z : -this.h.z).applyQuaternion(this.q); const y = this.p.y + r.y; if (y >= 0) continue; low = Math.min(low, y); c.copy(this.w).cross(r).add(this.v); if (c.y < 0) { const j = -(1 + (c.y < -1.5 ? .32 : 0)) * c.y / (1 + this.i * (r.x * r.x + r.z * r.z)) * .5; thud = Math.max(thud, -c.y); const tx = -c.x, tz = -c.z, tl = Math.hypot(tx, tz) || 1, jf = Math.min(.55 * j, tl * .3); u.set(tx / tl * jf, j, tz / tl * jf); this.v.add(u); this.w.addScaledVector(tD.copy(r).cross(u), this.i); } }
      if (low < 0) { this.p.y -= low * .7; this.w.multiplyScalar(1 - 2.2 * h); } }
    this.rest = this.v.lengthSq() < .12 && this.w.lengthSq() < .25 ? this.rest + dt : 0; if (thud > 1.2) this.hits++; return thud;
  }
  /** Where the model's own foot goes, for drawing. */
  foot(out) { return out.set(0, -this.h.y, 0).applyQuaternion(this.q).add(this.p); }
}
const UPV = V(0, 1, 0), tA = V(), tB = V(), tC = V(), tD = V(), tQ = Q(), tR = Q(), tS = Q(), tM = new THREE.Matrix4();
