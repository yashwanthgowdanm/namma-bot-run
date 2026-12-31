/** Instant replay: the last seconds of a run, watched again from beside the road and slowed down at the moment that mattered. A clip can be saved. */
import * as THREE from 'three';
import { U } from './materials.js';
const HZ = 30, MAX = HZ * 9, KEEP = 80;   // seconds remembered, and metres of road kept behind the runner for it
const nodesOf = (g) => { const l = []; g.traverse((o) => { if (!o.isMesh || o === g) l.push(o); }); return l; };
const q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), m0 = new THREE.Matrix4(), v = new THREE.Vector3(), w = new THREE.Vector3();
const mix = (a, b, k) => a + (b - a) * k, ease = (k) => k * k * (3 - 2 * k), clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export class Replay {
  constructor(G) { this.G = G; this.F = []; this.n = 0; this.t = 0; this.on = false; }
  /** Only on devices that draw the full street, and only for one runner on a normal run. */
  get able() { const G = this.G; return !G.hunt.on && !G.duo?.on && !G.drill && !G.world.dig && G.gfx.Q.view >= .7; }
  reset() { this.n = 0; this.t = 0; this.hit = -1; this.R = this.G.R; this.A = null; this.G.world.back = this.able ? KEEP : 0; this.G.world.log = null; }
  /** Before the world moves: is this a frame to remember? */
  begin(dt) { const G = this.G, s = G.state, on = this.able && dt > 0 && (s === 'run' || ((s === 'caught' || s === 'won') && G.cin < 2.3)); this.due = false; G.world.log = null; if (!on) return; this.t += dt; if (this.t < 1 / HZ) return; this.t %= 1 / HZ; this.due = true; const f = this.F[this.n % MAX] || (this.F[this.n % MAX] = { h: [], m: new Float32Array(16 * 160) }); f.h.length = 0; G.world.log = f; }
  /** After everything has been posed: write it down. */
  take() {
    if (!this.due) return; this.due = false; const G = this.G, f = G.world.log; G.world.log = null; if (this.A?.R !== G.R) { this.A = { R: G.R, a: nodesOf(G.R.g), b: nodesOf(G.dabba.g) }; this.n = 0; }
    const A = this.A, na = A.a.length, L = (na + A.b.length) * 7; if (f.p?.length !== L) f.p = new Float32Array(L); let i = 0; for (const l of [A.a, A.b]) for (const o of l) { const p = o.position, q = o.quaternion; f.p[i++] = p.x; f.p[i++] = p.y; f.p[i++] = p.z; f.p[i++] = q.x; f.p[i++] = q.y; f.p[i++] = q.z; f.p[i++] = q.w; }
    f.see = G.dabba.g.visible; f.yaw = G.camYaw; f.x = G.p.x; f.seg = G.world.seg; f.s = G.p.s; f.v = G.v; f.run = G.state === 'run'; f.sk = G.R.skirt; if (!f.run && this.hit < 0) this.hit = this.n; this.n++;
  }
  /** Frames that can be shown: not from before a corner whose street has already gone. */
  span() { const n = this.n, a0 = Math.max(0, n - MAX + 2); let a = n - 1; const seg = this.F[(n - 1) % MAX]?.seg; while (a > a0) { const f = this.F[(a - 1) % MAX]; if (f.seg !== seg && !this.G.world.old) break; if (f.seg === seg && this.G.p.s - f.s > KEEP - 14) break; a--; } return [a, n - 1]; }
  get ok() { if (this.n < 3 || !this.A || this.A.R !== this.G.R) return false; const [a, b] = this.span(); return b - a > HZ * 1.6; }
  open() { const G = this.G; if (!this.ok) return false; this.was = G.state; [this.a, this.b] = this.span(); this.at = this.a; this.on = true; this.done = false; this.end = this.snap(); G.state = 'replay'; G.gfx.cam.clearViewOffset(); this.fov = G.gfx.cam.fov; this.side = (this.F[this.b % MAX].x > 0 ? -1 : 1); this.shown(true); for (const k of ['bubble']) { this[k] = G[k].visible; G[k].visible = false; } return true; }
  /** The ending's own props go out of sight, and what it cleared away comes back. */
  shown(on) { const W = this.G.world; for (const h of this.G.set || []) if (!h.dead) W.hide(h, on); for (const o of W.seg.past || []) if (o.hid && !o.h.dead) W.hide(o.h, !on); if (this.G.recv && !this.G.recv.dead && this.hit < 0) W.hide(this.G.recv, on); }
  /** Everything as it stands now, to put back afterwards. */
  snap() { const o = []; for (const l of [this.A.a, this.A.b]) for (const n of l) o.push(n.position.clone(), n.quaternion.clone()); const H = new Map(); for (let k = this.a; k <= this.b; k++) for (const h of this.F[k % MAX].h) if (!h.dead && !H.has(h)) { const [b, id] = h.b[0] || []; if (b) H.set(h, b.getMatrixAt(id, new THREE.Matrix4())); } return { o, H, see: this.G.dabba.g.visible, cam: this.G.gfx.cam.position.clone(), q: this.G.gfx.cam.quaternion.clone() }; }
  close() { if (!this.on) return; const G = this.G, E = this.end; this.stopClip(); let i = 0; for (const l of [this.A.a, this.A.b]) for (const n of l) { n.position.copy(E.o[i++]); n.quaternion.copy(E.o[i++]); } for (const [h, m] of E.H) if (!h.dead) for (const [b, id] of h.b) b.setMatrixAt(id, m); this.shown(false); G.dabba.g.visible = E.see; G.bubble.visible = this.bubble; G.gfx.cam.fov = this.fov; G.gfx.cam.position.copy(E.cam); G.gfx.cam.quaternion.copy(E.q); G.gfx.cam.updateProjectionMatrix(); this.on = false; G.state = this.was; }
  /** Slow at the moment of the crash, or of arriving. */
  speed() { const m = this.hit >= this.a ? this.hit : this.b - 20, d = (this.at - m) / HZ; return d > -.55 && d < .5 ? .28 : d > -1.1 && d <= -.55 ? mix(1, .28, (d + 1.1) / .55) : d >= .5 ? .55 : 1; }
  step(dt) {
    const G = this.G; if (!this.done) { this.at += dt * HZ * this.speed(); if (this.at >= this.b - .01) { this.at = this.b - .01; this.done = true; this.finish(); } }
    const i = Math.floor(this.at), k = this.at - i, f = this.F[i % MAX], g = this.F[Math.min(this.b, i + 1) % MAX], P = f.p, Q = g.p, jump = f.seg !== g.seg; let j = 0;
    for (const l of [this.A.a, this.A.b]) for (const o of l) { const kk = jump ? 0 : k; o.position.set(mix(P[j], Q[j], kk), mix(P[j + 1], Q[j + 1], kk), mix(P[j + 2], Q[j + 2], kk)); q0.set(P[j + 3], P[j + 4], P[j + 5], P[j + 6]); q1.set(Q[j + 3], Q[j + 4], Q[j + 5], Q[j + 6]); o.quaternion.copy(q0.slerp(q1, kk)); j += 7; }
    G.dabba.g.visible = f.see; const T = new Map(); for (let a = 0; a < g.h.length; a++) T.set(g.h[a], a); for (let a = 0; a < f.h.length; a++) { const h = f.h[a]; if (h.dead) continue; const b = T.get(h); for (let e = 0; e < 16; e++) m0.elements[e] = b === undefined ? f.m[a * 16 + e] : mix(f.m[a * 16 + e], g.m[b * 16 + e], k); for (const [B, id] of h.b) B.setMatrixAt(id, m0); }
    // three ways of looking: from ahead with Dabba behind, from the side, and close behind for the finish
    const u = (this.at - this.a) / Math.max(1, this.b - this.a), y = mix(f.yaw, jump ? f.yaw : g.yaw, k), fx = -Math.sin(y), fz = -Math.cos(y), rx = Math.cos(y), rz = -Math.sin(y), p = (G.R.g.updateMatrixWorld(true), (this.hip ||= {}).R !== G.R && (this.hip = { R: G.R, b: G.R.root.getObjectByName('hips') || G.R.g }), this.hip.b.getWorldPosition(this.pp ||= new THREE.Vector3())), x = mix(f.x, g.x, k), sd = this.side, off = (d) => clamp(x + d, -3.7, 3.7) - x, c = G.gfx.cam; let F, S, H, tf, ts, th, fv;
    if (u < .4) { const e = ease(u / .4); F = mix(6.2, 4.4, e); S = off(sd * mix(2.6, 1.7, e)); H = mix(.75, 1.35, e); tf = -1.6; ts = 0; th = 1; fv = 50; } else if (u < .68) { const e = ease((u - .4) / .28); F = mix(-.6, 2.2, e); S = off(sd * 3.6); H = mix(1.5, 1.1, e); tf = .9; ts = 0; th = .95; fv = 58; } else { const e = ease((u - .68) / .32); F = mix(-4.6, -3.4, e); S = off(-sd * mix(1.2, 2.6, e)); H = mix(2.1, 1.7, e); tf = mix(2.2, .5, e); ts = 0; th = mix(.9, .45, e); fv = 56; }
    v.set(p.x + fx * F + rx * S, H + Math.max(0, G.R.g.position.y) * .75, p.z + fz * F + rz * S); w.set(p.x + fx * tf + rx * ts, th + Math.max(0, G.R.g.position.y) * .85, p.z + fz * tf + rz * ts); c.position.copy(v); c.fov = c.aspect < .8 ? fv + 14 : fv; c.updateProjectionMatrix(); c.up.set(0, 1, 0); c.lookAt(w); c.updateMatrixWorld(true);
    U.uOrigin.value.set(p.x, p.z); U.uFwd.value.set(fx, fz); this.fwd = [fx, fz]; return p;
  }
  again() { this.at = this.a; this.done = false; }
  finish() { if (this.rec) setTimeout(() => this.stopClip(true), 500); this.onDone?.(); }
  // ---- a clip of it
  get clips() { return typeof MediaRecorder !== 'undefined' && !!this.G.canvas.captureStream; }
  clip(done) { if (!this.clips || this.rec) return; const T = ['video/mp4;codecs=avc3.42E01E', 'video/mp4;codecs=avc1.42E01E', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm'].find((t) => MediaRecorder.isTypeSupported(t)) || ''; const S = this.G.canvas.captureStream(30), R = this.rec = new MediaRecorder(S, { ...(T ? { mimeType: T } : {}), videoBitsPerSecond: 8e6 }), parts = []; R.ondataavailable = (e) => e.data.size && parts.push(e.data); R.onstop = () => { S.getTracks().forEach((t) => t.stop()); if (this.keep) done(new Blob(parts, { type: R.mimeType || 'video/webm' })); else done(null); }; R.onerror = () => { this.rec = null; done(null); }; this.keep = false; R.start(250); this.again(); }
  stopClip(keep) { const R = this.rec; if (!R) return; this.rec = null; this.keep = !!keep; if (R.state !== 'inactive') R.stop(); }
}
