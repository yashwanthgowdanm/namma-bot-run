import * as THREE from 'three';

const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion(), I = new THREE.Quaternion();
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
const clamp = THREE.MathUtils.clamp;
/** A damped spring: k = how stiff, c = how quickly it settles. Pushes add speed, so everything has weight. */
export class Spring { constructor(k, c) { this.k = k; this.c = c; this.x = 0; this.v = 0; } to(g, dt) { for (let n = Math.ceil(dt / .012), h = dt / n, i = 0; i < n; i++) { this.v += (this.k * (g - this.x) - this.c * this.v) * h; this.x += this.v * h; } return this.x; } zero() { this.x = this.v = 0; } }

const BONES = ['root', 'hips', 'spine', 'chest', 'neck', 'head', 'shoulderL', 'shoulderR', 'armL', 'armR', 'foreL', 'foreR', 'handL', 'handR', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR', 'toeL', 'toeR'];
/**
 * Everything between the authored clips and the drawn body.
 * 1. A new clip never cross-fades: it starts at once, and the difference from the last drawn pose melts away. No snapping, no floating.
 * 2. Springs lean the body with speed, lane changes and hits, and bend the knees on landing.
 * 3. The feet stay where they were while the hips sink.
 */
export class Body {
  constructor(root) {
    this.b = BONES.map((n) => root.getObjectByName(n)).filter(Boolean); this.at = Object.fromEntries(this.b.map((b) => [b.name, b])); const n = this.b.length;
    this.q = [...Array(n)].map(Q); this.o = [...Array(n)].map(Q); this.p = [V(), V()]; this.rq = this.b.map((b) => b.quaternion.clone()); this.rp = [this.b[0].position.clone(), this.b[1].position.clone()]; this.op = [V(), V()]; this.t = 1; this.d = 1; this.pend = false; this.ready = false;
    this.pitch = new Spring(70, 13); this.roll = new Spring(110, 13); this.yaw = new Spring(60, 14); this.sink = new Spring(190, 19); this.jolt = new Spring(130, 12); this.side = new Spring(130, 12); this.in = { ax: 0, vx: 0, look: 0, v: 0, tilt: 0, on: 0 }; this.w = 0; this.time = 0;
    this.leg = ['L', 'R'].map((s) => ['thigh', 'shin', 'foot'].map((k) => this.at[k + s])); this.F = [V(), V()]; this.FQ = [Q(), Q()];
  }
  /** Called just before the clip changes. */
  begin(d) { if (!this.ready) return; this.t = 0; this.d = d; this.pend = true; }
  reset() { this.ready = false; this.t = this.d = 1; this.pend = false; for (const k of ['pitch', 'roll', 'yaw', 'sink', 'jolt', 'side']) this[k].zero(); this.w = 0; }
  land(vy) { this.sink.v -= clamp(-vy * .17, .5, 3.1); this.jolt.v += clamp(-vy * .14, .4, 2.4); }
  hit(f, s = 0) { this.jolt.v += f; this.side.v += s; }
  /** Take the pose as it is on screen now, wherever it came from: the next clip starts from there. */
  take() { const B = this.b; for (let i = 0; i < B.length; i++) this.q[i].copy(B[i].quaternion); this.p[0].copy(B[0].position); this.p[1].copy(B[1].position); this.ready = true; for (const k of ['pitch', 'roll', 'yaw', 'sink', 'jolt', 'side']) this[k].zero(); }
  /** Give the clip its own clean pose back: it only rewrites the bones that it moves, so additions would pile up. */
  restore() { if (this.fresh) { this.fresh = false; return; }   // a new clip has just put every bone in its rest place, and it does not write a bone that stays there: bringing the old pose back here left a standing runner leaning
    const B = this.b; for (let i = 0; i < B.length; i++) B[i].quaternion.copy(this.rq[i]); B[0].position.copy(this.rp[0]); B[1].position.copy(this.rp[1]); }
  update(dt) {
    const B = this.b, n = B.length; for (let i = 0; i < n; i++) this.rq[i].copy(B[i].quaternion); this.rp[0].copy(B[0].position); this.rp[1].copy(B[1].position); if (dt <= 0) return;
    if (this.pend) { this.pend = false; for (let i = 0; i < n; i++) { const o = this.o[i].copy(B[i].quaternion).invert().premultiply(this.q[i]); if (o.w < 0) o.set(-o.x, -o.y, -o.z, -o.w); } for (let i = 0; i < 2; i++) this.op[i].copy(this.p[i]).sub(B[i].position); }
    if (this.t < this.d) { this.t += dt; const x = Math.min(1, this.t / this.d), k = 1 - x * x * x * (x * (x * 6 - 15) + 10); if (k > .001) { for (let i = 0; i < n; i++) B[i].quaternion.premultiply(q1.copy(I).slerp(this.o[i], k)); for (let i = 0; i < 2; i++) B[i].position.addScaledVector(this.op[i], k); } }
    for (let i = 0; i < n; i++) this.q[i].copy(B[i].quaternion); this.p[0].copy(B[0].position); this.p[1].copy(B[1].position); this.ready = true;
    // springs
    const g = this.in, a = this.at; this.time += dt; this.w += (g.on - this.w) * Math.min(1, dt * 9); const w = this.w, t = this.time;
    const pitch = this.pitch.to(clamp(g.ax * .02, -.16, .16) + clamp((g.v - 12) * .008, 0, .1), dt) * w + this.jolt.to(0, dt), roll = this.roll.to(clamp(-g.vx * .03, -.24, .24), dt) * w + this.side.to(0, dt), yaw = this.yaw.to(clamp(g.look, -.7, .7), dt) * w, nz = w * (.6 + g.v * .02);
    const wob = Math.sin(t * 1.7) * .014 * nz + Math.sin(t * 2.9 + 1) * .009 * nz, rx = (b, v) => a[b].quaternion.multiply(q1.setFromAxisAngle(X, v)), ry = (b, v) => a[b].quaternion.multiply(q1.setFromAxisAngle(Y, v)), rz = (b, v) => a[b].quaternion.multiply(q1.setFromAxisAngle(Z, v));
    if (Math.abs(pitch) > 1e-4) { rx('spine', pitch * .5); rx('chest', pitch * .5); rx('neck', -pitch * .35); rx('head', -pitch * .4); }
    rz('spine', roll * .4); rz('chest', roll * .5 + wob * .6); ry('chest', yaw * .22 + wob); ry('neck', yaw * .3); ry('head', yaw * .45 - wob * .8);
    if (Math.abs(g.hang || 0) > .004) { rx('chest', g.hang * .6); rx('neck', g.hang * .5); rx('head', g.hang * .6); }   // tired or proud: the head sinks or lifts
    // the head stays level while the body banks
    rz('neck', (g.tilt * .4 - roll * .35) * w); rz('head', (g.tilt * .4 - roll * .35) * w);
    const s = clamp(this.sink.to(0, dt), -.2, .035); this.low = s;
  }
  /** Lower the hips and solve both legs so the feet stay put. Needs world matrices of the pose above. */
  /** On the ground means on the ground: after a stumble or a landing, the lowest part of the body comes down to the road. A run keeps its small hops. */
  settle(dt, floor, slack) {
    const L = this.lowest ||= ['footL', 'footR', 'toeL', 'toeR', 'shinL', 'shinR', 'hips', 'head', 'handL', 'handR'].map((n) => this.at[n]).filter(Boolean); let y = 9; if (this.ground) for (const b of L) y = Math.min(y, b.matrixWorld.elements[13]); const over = this.ground ? clamp(y - floor - slack, 0, .8) : 0; this.dn = (this.dn || 0) + (over - (this.dn || 0)) * Math.min(1, dt * 22); if (this.dn < .004) return;
    const H = this.at.hips; H.parent.matrixWorld.decompose(v2, q1, v3); H.position.add(v1.set(0, -this.dn, 0).applyQuaternion(q1.invert()).divide(v3)); H.updateMatrixWorld(true);
  }
  plant() {
    const s = this.low; if (!s || Math.abs(s) < .004) return; const H = this.at.hips, L = this.leg, up = v1.set(0, s, 0);
    for (let i = 0; i < 2; i++) { this.F[i].setFromMatrixPosition(L[i][2].matrixWorld); L[i][2].matrixWorld.decompose(v2, this.FQ[i], v3); }
    H.parent.matrixWorld.decompose(v2, q1, v3); H.position.add(up.applyQuaternion(q1.invert()).divide(v3)); H.updateMatrixWorld(true);
    for (let i = 0; i < 2; i++) { const [T, S, F] = L[i], A = v1.setFromMatrixPosition(T.matrixWorld), K = v2.setFromMatrixPosition(S.matrixWorld), E = v3.setFromMatrixPosition(F.matrixWorld), G = this.F[i]; const la = A.distanceTo(K), lb = K.distanceTo(E), d = v4.copy(G).sub(A), c = clamp(d.length(), Math.abs(la - lb) + .01, la + lb - .002); d.normalize();
      const pole = v5.copy(K).sub(A); pole.addScaledVector(d, -pole.dot(d)); if (pole.lengthSq() < 1e-5) { pole.set(0, 0, 1).applyQuaternion(q2.setFromRotationMatrix(T.matrixWorld)); pole.addScaledVector(d, -pole.dot(d)); } pole.normalize();
      const ca = clamp((la * la + c * c - lb * lb) / (2 * la * c), -1, 1), k2 = v6.copy(A).addScaledVector(d, la * ca).addScaledVector(pole, la * Math.sqrt(1 - ca * ca)), e2 = v7.copy(A).addScaledVector(d, c);
      turn(T, v8.copy(K).sub(A), v9.copy(k2).sub(A)); const K2 = v2.setFromMatrixPosition(S.matrixWorld); E.setFromMatrixPosition(F.matrixWorld); turn(S, v8.copy(E).sub(K2), v9.copy(e2).sub(K2)); F.parent.matrixWorld.decompose(v8, q1, v9); F.quaternion.copy(q1.invert().multiply(this.FQ[i])); F.updateMatrixWorld(true); }
  }
}
/** Rotate a bone in the world so that direction a becomes direction b. */
function turn(b, u, v) { q2.setFromUnitVectors(u.normalize(), v.normalize()); b.matrixWorld.decompose(v10, q3, v11); q2.multiply(q3); b.parent.matrixWorld.decompose(v10, q3, v11); b.quaternion.copy(q3.invert().multiply(q2)); b.updateMatrixWorld(true); }
const q1 = Q(), q2 = Q(), q3 = Q(), [v1, v2, v3, v4, v5, v6, v7, v8, v9, v10, v11] = [...Array(11)].map(V);
