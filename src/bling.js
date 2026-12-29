/** The bright moments: coins, power-ups, close shaves and arriving somewhere new. Everything here is light and lasts under two seconds. */
import * as THREE from 'three';
import { U, BEND } from './materials.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), rnd = (a, b) => a + Math.random() * (b - a);
/** Light and colour of each power-up. */
export const GLOWS = { magnet: [2.6, .5, .5], shield: [.4, 1.7, 2.8], double: [2.8, 1.9, .3], coffee: [2.4, 1.1, .4], auto: [2.6, 2.1, .3], fly: [1.1, 1.5, 2.8], cycle: [.5, 2.5, .9], board: [2.2, .6, 2.6], sprint: [2.8, 1.4, .3] };
export class Bling {
  constructor(G) {
    this.G = G; const geo = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2);
    // a ring of light that runs out over the road
    this.rings = [0, 1, 2].map(() => { const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { ...U, uT: { value: 1 }, uC: { value: new THREE.Color() } }, vertexShader: `${BEND} varying vec2 vU; void main(){ vU = uv * 2. - 1.; vec4 p = modelMatrix * vec4(position, 1.); p.xyz = bendWorld(p.xyz); gl_Position = projectionMatrix * viewMatrix * p; }`, fragmentShader: 'varying vec2 vU; uniform float uT; uniform vec3 uC; void main(){ float r = length(vU), k = 1. - uT, e = sqrt(uT); float a = smoothstep(.16 * k + .02, 0., abs(r - e * .92)) + .28 * smoothstep(e, 0., r) * k; gl_FragColor = vec4(uC * a * k * k * smoothstep(1., .9, r), a); }' })); m.frustumCulled = false; m.visible = false; m.renderOrder = 8; m.userData = { t: 1, r: 3, d: .6 }; G.gfx.scene.add(m); G.gfx.noReflect.push(m); return m; }); this.ri = 0; this.rain = 0; this.pulse = 0; this.row = 0;
  }
  get few() { return this.G.gfx.Q.parts < .35 ? .45 : 1; }
  ring(p, col, r = 3, d = .6) { const m = this.rings[this.ri = (this.ri + 1) % 3]; m.userData = { t: 0, r, d }; m.material.uniforms.uC.value.setRGB(...col); m.position.set(p.x, .045, p.z); m.scale.setScalar(r); m.visible = true; }
  /** One coin. A long unbroken row glows warmer and warmer; every tenth coin throws a small golden fan. */
  coin(q, n, tok) {
    const G = this.G, f = G.world.seg.f, v = G.v, hot = Math.min(1, n / 12), c = tok ? [1.4, .6, 2.6] : [2.2 + hot, 1.5 + .2 * hot, .35]; const go = { x: f.x * v * .82, z: f.y * v * .82 };
    G.fx.emit(q, V(go.x, .4, go.z), { life: .26, size: .16, grow: .5 + .25 * hot, col: c, type: 3, add: true, a: .9 }); for (let i = 0, k = Math.round((3 + 3 * hot) * this.few); i < k; i++) { const a = Math.random() * 6.28; G.fx.emit(q, V(go.x + Math.cos(a) * 1.6, rnd(.8, 2.8), go.z + Math.sin(a) * 1.6), { life: rnd(.25, .45), size: rnd(.05, .09), col: c, type: 1, grav: 7, add: true }); }
    if (n && n % 10 === 9) { for (let i = 0, k = Math.round(18 * this.few); i < k; i++) { const a = (i / k - .5) * 2.6; G.fx.emit(q, V(go.x - f.y * Math.sin(a) * 3.4, Math.cos(a) * 4.4, go.z + f.x * Math.sin(a) * 3.4), { life: .7, size: .1, col: [3, 2.1, .5], type: 1, grav: 8, add: true }); } G.snd.play('star', { vol: .35, rate: 1.2 }); G.ui.hop?.(); }
  }
  /** A power-up: a ring over the road and a spiral of light that climbs round the runner. */
  power(k) { const G = this.G, c = GLOWS[k] || [2, 2, 2], p = G.R.g.position; this.ring(p, c, 4.6, .75); this.spin = { t: 0, c }; this.pulse = 1; }
  /** Something heavy went by a hand's width away: the air it pushed, on that side. side is -1 or 1 across the road. */
  shave(side) { const G = this.G, p = G.R.g.position, f = G.world.seg.f, v = G.v; for (let i = 0, k = Math.round(16 * this.few); i < k; i++) { const u = rnd(.55, 1.15) * side; G.fx.emit(V(p.x - f.y * u + f.x * rnd(-1, 2.4), rnd(.2, 1.9), p.z + f.x * u + f.y * rnd(-1, 2.4)), V(f.x * v * .35, 0, f.y * v * .35), { life: rnd(.16, .34), size: rnd(.5, 1), col: i % 4 ? [1.1, 1.3, 1.6] : [2.6, 1.8, .7], type: 1, a: .5, add: true }); } this.wind = 1; }
  /** Somewhere new: petals in the colour of the place drift over the street, and the light swells once. */
  arrive(col) { this.rain = 1.6; this.pc = new THREE.Color(col); this.pulse = .8; }
  /** A landmark seen for the first time: gold glints rise in front of it. */
  sight(q) { const G = this.G, s = G.world.seg; for (let i = 0, k = Math.round(34 * this.few); i < k; i++) { const p = G.world.toWorld(s, q.a + Math.random() * (q.b - q.a), q.sd * (q.in - rnd(0, 1.4)), rnd(.3, 7), V()); G.fx.emit(p, V(0, rnd(.4, 1.6), 0), { life: rnd(.9, 2), size: rnd(.09, .2), col: [3, 2.2, .8], type: i % 3 ? 0 : 1, add: true }); } this.pulse = 1; G.snd.play('star', { vol: .28, rate: .75 }); }
  update(dt) {
    const G = this.G; if (dt <= 0) return; for (const m of this.rings) { if (!m.visible) continue; const u = m.userData; u.t += dt / u.d; if (u.t >= 1) { m.visible = false; continue; } m.material.uniforms.uT.value = u.t; const p = G.R.g.position; m.position.x = p.x; m.position.z = p.z; }
    this.pulse = Math.max(0, this.pulse - dt * 1.7); this.wind = Math.max(0, (this.wind || 0) - dt * 4); G.gfx.fx.swell = this.pulse * this.pulse; G.gfx.fx.ca2 = .006 * this.wind;
    const S = this.spin; if (S) { S.t += dt; if (S.t > .55) this.spin = null; else { const p = G.R.g.position, f = G.world.seg.f; for (let i = 0; i < 2; i++) { const a = S.t * 21 + i * Math.PI, h = S.t / .55 * 2.1; G.fx.emit(V(p.x + Math.cos(a) * .7, p.y + h, p.z + Math.sin(a) * .7), V(f.x * G.v * .94, .5, f.y * G.v * .94), { life: .4, size: .14, col: S.c, add: true }); } } }
    // a few sparks stay with the runner while a power-up lasts, and flicker in its last two seconds
    if (G.state === 'run') for (const k of ['magnet', 'shield', 'double']) { const l = G.pw?.[k]; if (l > 0 && Math.random() < dt * 9 * this.few && (l > 2 || Math.sin(l * 24) > 0)) { const p = G.R.g.position, a = Math.random() * 6.28, f = G.world.seg.f; G.fx.emit(V(p.x + Math.cos(a) * .55, p.y + rnd(.1, 1.7), p.z + Math.sin(a) * .55), V(f.x * G.v * .9, rnd(.2, .9), f.y * G.v * .9), { life: .5, size: .07, col: GLOWS[k], add: true }); } }
    if (this.rain > 0) { this.rain -= dt; const p = G.R.g.position, f = G.world.seg.f, c = this.pc; for (let i = 0, k = dt * 130 * this.few; i < k; i++) if (Math.random() < Math.min(1, k)) { const x = rnd(-4.5, 4.5), z = rnd(3, 19), g = rnd(.7, 1.15); G.fx.emit(V(p.x + f.x * z - f.y * x, rnd(2.4, 6), p.z + f.y * z + f.x * x), V(rnd(-.7, .7), rnd(-1.8, -.7), rnd(-.7, .7)), { life: 2.2, size: rnd(.13, .24), col: [c.r * g, c.g * g, c.b * g], type: 2, a: .95 }); } }
  }
}
