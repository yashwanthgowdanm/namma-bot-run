import * as THREE from 'three';
import { U, BEND, FOG } from './materials.js';
import { air, dust } from './moods.js';
/* Light you can see in the air: beams under lamps, from headlights, floodlights and through leaves; and the air itself: mist, dust, spray, smoke.
   Beams are flat strips that always turn towards the camera, all drawn in one go. */
const N = 90, X = 48, ALL = N + X, _v = new THREE.Vector3(), _w = new THREE.Vector3(), SUN = new THREE.Color();
const strip = () => { const g = new THREE.InstancedBufferGeometry(), p = new THREE.PlaneGeometry(1, 1, 1, 4); g.index = p.index; g.setAttribute('position', p.attributes.position); return g; };
export class Beams {
  constructor(scene) {
    const g = strip(); this.a = {}; for (const k of ['iO', 'iD', 'iC']) { const a = this.a[k] = new THREE.InstancedBufferAttribute(new Float32Array(ALL * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); } g.instanceCount = ALL; this.n = 0; this.last = 0;
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: U, vertexShader: `attribute vec4 iO, iD, iC; ${BEND} uniform float uNight, uHaze, uGrid; varying vec3 vC, vP; varying vec2 vU;
      void main(){ vC = vec3(0.); vU = vec2(0.); vP = vec3(0.); float amt = (iC.a < .5 ? smoothstep(.35, 1., uNight) * uGrid * (.16 + uHaze) : iC.a < 1.5 ? smoothstep(.3, .9, uNight) * (.22 + uHaze) : 1.); if (iO.w <= 0. || amt < .004) { gl_Position = vec4(2., 2., 2., 1.); return; }
        float t = position.y + .5; vec3 a = bendWorld(iO.xyz), b = bendWorld(iO.xyz + iD.xyz), ax = normalize(b - a), mid = mix(a, b, t), vw = cameraPosition - mid; float d = length(vw); vw /= d; vec3 sd = cross(ax, vw); float sn = length(sd); sd /= max(sn, .001);
        float w = mix(iO.w, iD.w, t); vec3 p = mid + sd * position.x * 2. * w; vU = vec2(position.x * 2., t); vP = p; vC = iC.rgb * amt * smoothstep(.12, .6, sn) * smoothstep(1.6, 6., d) * smoothstep(95., 60., d * (iC.a > 1.5 ? .4 : 1.)); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
      fragmentShader: `${FOG} uniform sampler2D uNoise; uniform float uTime; varying vec3 vC, vP; varying vec2 vU; void main(){ float e = 1. - vU.x * vU.x; float n = textureLod(uNoise, vec2(vP.x + vP.z, vP.y * .8) * .045 + uTime * vec2(.011, -.006), 0.).g; float k = e * e * pow(max(1. - vU.y, 0.), 1.35) * smoothstep(0., .03, vU.y) * (.68 + .64 * n); float tr = applyFog(vec3(1.), vP).r - applyFog(vec3(0.), vP).r; gl_FragColor = vec4(vC * k * (.35 + .65 * tr), 1.); }` });
    this.m = new THREE.Mesh(g, m); this.m.frustumCulled = false; this.m.renderOrder = 19; scene.add(this.m);
  }
  put(i, o, d, w0, w1, c, k, kind) { const j = i * 4, A = this.a.iO.array, D = this.a.iD.array, K = this.a.iC.array; A[j] = o.x; A[j + 1] = o.y; A[j + 2] = o.z; A[j + 3] = w0; D[j] = d.x; D[j + 1] = d.y; D[j + 2] = d.z; D[j + 3] = w1; K[j] = c[0] * k; K[j + 1] = c[1] * k; K[j + 2] = c[2] * k; K[j + 3] = kind; this.dirty = true; }
  /** The lamp whose pool of light on the road has number i. */
  lamp(i, p, old) { this.put(i, _v.copy(p).setY(p.y + (old ? 3.3 : 7.4)), _w.set(0, old ? -3.2 : -7.3, 0), old ? .1 : .16, old ? 1.1 : 2.7, old ? [1, .62, .3] : [1, .72, .42], old ? .34 : .5, 0); }
  off(i) { this.a.iO.array[i * 4 + 3] = 0; this.dirty = true; }
  extra(o, d, w0, w1, c, k, kind = 2) { if (this.n < this.max) this.put(N + this.n++, o, d, w0, w1, c, k, kind); }
  /** Beams that move: headlights, Dabba's lamps, floodlights, tunnel lamps, and morning sun between the trees. */
  update(G, on) {
    const W = G.world, g = W.seg, p = G.p, Q = G.gfx.Q, c = G.gfx.cur; this.m.visible = on = on && Q.parts > .4; if (!on) return; this.max = Math.round(X * (Q.parts > .65 ? 1 : .6)); this.n = 0; const ni = U.uNight.value, live = ['run', 'intro', 'photo', 'caught', 'pause'].includes(G.state), tube = g.zone === 'tube';
    if (live && ni > .3 && !G.gfx.flood) {
      for (const o of g.obs) { if (this.n > 26) break; if (!o.veh || !o.h || o.h.dead || o.gone || o.s < p.s - 3 || o.s > p.s + 75) continue; const f = Math.cos(o.ry) > 0 ? -1 : 1; if (f > 0 && o.s < p.s + 4) continue; const hw = Math.min(.8, (o.hw || .9) * .72); for (const e of o.name.includes('auto') || o.name.includes('bike') || o.name.includes('scoot') ? [0] : [-hw, hw]) this.extra(W.toWorld(g, o.s + f * o.d, o.x + e, Math.min(1, .55 + (o.ht || 1.5) * .12), _v), W.toWorld(g, o.s + f * (o.d + 7), o.x + e * 1.3, .15, _w).sub(_v), .1, 1.05, [1, .93, .76], .3, 1); }
      if (G.dabba.g.visible && G.chase < 7) { const D = G.dabba.g, q = D.quaternion; for (const e of [-.3, .3]) { _v.set(e, .62, -.62).applyQuaternion(q).add(D.position); _w.set(e * 1.5, -.42, -6.5).applyQuaternion(q); this.extra(_v, _w, .07, .9, [.62, 1, .95], .3, 1); } }
    }
    if (live && G.gfx.flood > .05) for (const [x, y] of [[33.9, -86.4], [33.9, 86.4], [107, -54.8], [107, 54.8]]) for (const e of [-1, 1]) this.extra(W.toWorld(g, 180 + y + e * 2.5, x, 38.5, _v), W.toWorld(g, 180 + y * .2 + e * 16, 51 + e * 6, 1, _w).sub(_v), 3.4, 13, [.8, .9, 1], .34 * G.gfx.flood);
    if (live && tube && G.gfx.deep > .2) { const s0 = Math.floor(p.s / 10); for (let i = 0; i < 7; i++) { const s = (s0 + i) * 10 + 3, e = (s0 + i) % 2 ? 1 : -1; this.extra(W.toWorld(g, s, e * 4.1, 4.5, _v), W.toWorld(g, s, e * 2.2, .2, _w).sub(_v), .22, 1.5, [.78, .95, .92], .2 * G.gfx.deep * U.uGrid.value); } }
    const sh = live && !tube && !G.gfx.flood ? air(g.zone)[4] * c.sunI * .2 * (1 - U.uRain.value) * (1 - ni) * Math.max(0, 1 - Math.abs(U.uSunDir.value.y - .34) / .34) : 0;   // low sun between the leaves
    if (sh > .02) { const L = G.gfx.ld, s0 = Math.floor(p.s / 7); SUN.copy(c.sun); for (let i = 1; i < 9; i++) for (const e of [-1, 1]) { const r = Math.abs(Math.sin((s0 + i) * 91.7 + e * 13.1) * 43758.5) % 1, r2 = (r * 97.3) % 1; if (r < .3) continue; const fl = Math.min(1, ((s0 + i) * 7 - p.s) / 9); W.toWorld(g, (s0 + i) * 7 + r2 * 5, e * (5.4 + r * 3.6), .1, _w); _v.copy(_w).addScaledVector(L, 8.5 / Math.max(.3, L.y)); _w.sub(_v); this.extra(_v, _w, .25 + r2 * .3, .55 + r * .7, [SUN.r, SUN.g, SUN.b], sh * fl * (.5 + .5 * r2)); } }
    for (let i = this.n; i < this.last; i++) this.off(N + i); if (this.n || this.last) this.dirty = true; this.last = this.n; if (this.dirty) { this.dirty = false; for (const k in this.a) this.a[k].needsUpdate = true; }
  }
}

/** The air of a place: mist in the hills, dust over old stone, spray by the sea, smoke in the bazaar. Big soft clouds close to the ground, thin over the road so nothing is hidden. */
const PUFF = 64;
export class Air {
  constructor(scene) {
    const g = new THREE.InstancedBufferGeometry(), p = new THREE.PlaneGeometry(1, 1); g.index = p.index; g.setAttribute('position', p.attributes.position); g.setAttribute('iS', new THREE.InstancedBufferAttribute(new Float32Array(PUFF * 4).map(() => Math.random()), 4)); g.instanceCount = PUFF;
    this.u = { ...U, uAmt: { value: 0 }, uCam: { value: new THREE.Vector3() }, uCol: { value: new THREE.Color('#fff') }, uK: { value: new THREE.Vector4(5, 1, 2, 0) }, uLit: { value: 1 }, uSide: { value: new THREE.Vector2(3.4, 7) } };
    this.m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: this.u, vertexShader: `attribute vec4 iS; ${BEND} uniform float uTime, uAmt, uWind; uniform vec3 uCam; uniform vec4 uK; uniform vec2 uSide; varying float vA, vR; varying vec2 vU; varying vec3 vP; void main(){ vU = position.xy * 2.; vR = iS.w; vec3 b = vec3(34., 1., 58.);
        vec3 v = vec3(uK.y * (.6 + .8 * iS.w), 0., uK.y * .25), q = vec3(iS.x * b.x, 0., iS.z * b.z) + v * uTime; q = mod(q - uCam, b) - b * .5; vec2 f = uFwd, r = vec2(-f.y, f.x); vec3 c = vec3(uCam.x, 0., uCam.z) + vec3(q.x, 0., q.z) + vec3(f.x, 0., f.y) * 22.;
        float cy = fract(iS.y + uTime * uK.w * .06), sz = uK.x * (.6 + .8 * iS.w) * (uK.w > .01 ? .5 + cy : 1.); c.y = mix(iS.y * uK.z, cy * uK.z, step(.01, uK.w)) + sz * .22; float lat = abs(dot(c.xz - uRo, vec2(-uRf.y, uRf.x))), dd = length(c - cameraPosition);
        vA = uAmt * mix(.22, 1., smoothstep(uSide.x, uSide.y, lat)) * smoothstep(4., 13., dd) * smoothstep(52., 34., dd) * (uK.w > .01 ? smoothstep(0., .15, cy) * smoothstep(1., .5, cy) : 1.);
        vec4 m = viewMatrix * vec4(bendWorld(c), 1.); m.xy += position.xy * vec2(1.7, 1.) * sz; vP = (vec4(m.xyz - viewMatrix[3].xyz, 0.) * viewMatrix).xyz; gl_Position = vA < .003 ? vec4(2., 2., 2., 1.) : projectionMatrix * m; }`,
      fragmentShader: `${FOG} uniform sampler2D uNoise; uniform vec3 uCol, uSunCol; uniform float uTime, uLit; varying float vA, vR; varying vec2 vU; varying vec3 vP; void main(){ float r = length(vU); if (r > 1.) discard; vec2 q = vU * vec2(.09, .055) + vR * 7.; float n = textureLod(uNoise, q + uTime * vec2(.006, .003), 0.).r * .6 + textureLod(uNoise, q * 3. - uTime * .008, 0.).g * .4; float a = smoothstep(1., .15, r) * smoothstep(.3, .72, n) * vA; vec3 v = normalize(vP - cameraPosition); float s = pow(max(dot(v, uSunDir), 0.), 4.); vec3 c = uCol * uLit + uSunCol * s * .35; gl_FragColor = vec4(mix(c, uFogCol, .25), a); }` }));
    this.m.frustumCulled = false; this.m.renderOrder = 17; scene.add(this.m);
  }
  update(dt, G, on) {
    const Q = G.gfx.Q, u = this.u, z = G.world.seg.zone, A = air(z), c = G.gfx.cur, h = G.sky.h, key = A[0]; this.m.geometry.instanceCount = Math.round(PUFF * (this.part = Q.parts > .65 ? Math.min(1, Q.parts * 1.2) : Q.parts > .4 ? .5 : .22)); u.uCam.value.copy(G.gfx.cam.position);
    let want = on ? A[3] : 0; if (key === 'mist') { const m = Math.max(0, 1 - Math.abs(h - 7.2) / 3.4); want *= A[5] + (1 - A[5]) * m; } else if (key === 'dust') want *= 1 - Math.min(1, c.wet * 1.6); want *= 1 - .5 * U.uRain.value;
    { const D = dust(z), q = U.uDust.value, k = this.dz ? Math.min(1, dt * .6) : 1; this.dz = 1; q.x += (D[0][0] - q.x) * k; q.y += (D[0][1] - q.y) * k; q.z += (D[0][2] - q.z) * k; q.w += (D[1] - q.w) * k; U.uTown.value = D[2]; U.uMoss.value += (D[3] - U.uMoss.value) * k; }
    if (this.key !== key) { this.v = Math.max(0, (this.v || 0) - dt * .25); if (this.v <= 0) { this.key = key; const K = KIND[key]; u.uCol.value.set(A[1] || K.c); u.uK.value.set(K.size, K.wind, K.high, K.rise); u.uSide.value.set(...K.side); } } else this.v = (this.v || 0) + (want - (this.v || 0)) * Math.min(1, dt * .8);
    u.uAmt.value = this.v * (this.part === .5 ? 1.25 : 1); const e = c.hemi, s = c.sun; u.uLit.value = Math.min(1.15, (e.r * .3 + e.g * .59 + e.b * .11) * c.hemiI * .42 + (s.r * .3 + s.g * .59 + s.b * .11) * c.sunI * .13); this.m.visible = this.v > .004 && Q.parts > .25;
  }
}
// how big the clouds are, how fast they drift, how high they reach, whether they rise, and where beside the road they thicken
const KIND = { none: { c: '#fff', size: 4, wind: .5, high: 1, rise: 0, side: [3.4, 7] }, mist: { c: '#f2f7f6', size: 8, wind: .55, high: 2.2, rise: 0, side: [3, 8] }, dust: { c: '#e8c08c', size: 5, wind: 3.2, high: .9, rise: 0, side: [2.6, 6] }, spray: { c: '#f4fdff', size: 5.5, wind: 2.6, high: 1.8, rise: 0, side: [4.4, 9] }, smoke: { c: '#d9dbe2', size: 1.7, wind: .25, high: 3.4, rise: 1.4, side: [4.6, 6] }, haze: { c: '#c9b7a4', size: 6, wind: .8, high: 1.2, rise: 0, side: [3.4, 7] } };
