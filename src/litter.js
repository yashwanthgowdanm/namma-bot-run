import * as THREE from 'three';
import { M, U } from './materials.js';
import { moodName, dust } from './moods.js';
import { ZONES, stretch, INSIDE } from './areas.js';
/* What lies on the ground: leaves blown against the kerb, a carpet of petals under every flowering tree, twigs, pebbles, shells on the sand, and weeds in the cracks.
   All of it is flat or ankle-high and keeps to the edges, so it never looks like something to jump over. */
const CH = 10, N = 8, PER = { leaf: 230, stone: 90, weed: 170, twig: 20 };
/** How high the footpath of each kind of street is, and where it ends. */
const PATH = { g_mg: [.16, 9.1], g_park: [.12, 7], g_market: [.14, 7], g_maj: [.16, 9], g_old: [.14, 8.2], g_church: [.06, 7.6], g_tech: [.16, 8.5], g_hwy: [-.01, 4.4], g_ghat: [-.01, 4.4], g_hampi: [.1, 7.5], g_mlr: [.16, 7.5], g_mysuru: [.14, 8.4] };
/** Which petals fall from which tree. The others drop leaves. */
const TREE = { gulmohar: ['#e2401c', '#f0641e', '#c8281a'], jacaranda: ['#8a7ae0', '#a596ee', '#7060c8'], tabebuia: ['#f2a0c8', '#f8bcd8', '#e884b4'], raintree: ['#8a7a34', '#6f7a34', '#b08a3a'], neem: ['#a8a040', '#7a8a3c', '#c2a848'], peepal: ['#b89a3e', '#8a8a3a', '#a06a30'], mango: ['#9a6a34', '#7a7a38', '#b4843c'], ashoka: ['#a88a3c', '#6f7a34'], marigoldarch: ['#f09a18', '#f6bc2a', '#e87a12'], flowerstall: ['#f09a18', '#f4f0e4', '#e2507a'] };
const DRY = ['#9a7638', '#8a6230', '#b48a42', '#7a6a34', '#6c7434'];
//            leaves, stones, weeds by the kerb, grass beyond, twigs, petals of its own
const A = { plain: [.35, .4, .35, .3, .3], cafe: [.3, .2, .25, 0, .2, ['#f6a8c4', '#f8c4d8']], garden: [1, .4, .5, 1, 1], leafy: [.9, .4, .7, .2, .8], bazaar: [.5, .3, .15, 0, .2, ['#f09a18', '#f6bc2a', '#e2507a', '#f4f0e4']], rails: [.25, .7, .3, 0, .2], neon: [.35, .2, .3, 0, .2], glass: [.2, .2, .15, .2, .1], rush: [.2, .7, .4, 0, .2], lake: [.6, .4, .6, .7, .5], runway: [.05, .2, .1, .5, 0], gold: [.35, 1, .5, .3, .3], ochre: [.25, 1, .4, .3, .3], sand: [.3, .9, .4, .3, .3], royal: [.5, .3, .25, .2, .3, ['#f09a18', '#f6bc2a']], coast: [.3, .9, .15, .3, .6], ghat: [1, .8, 1, 1, 1], summit: [.6, 1, .8, 1, .6], cane: [.6, .7, .9, 1, .7], rocky: [.35, 1, .7, .7, .5] };
const col = (g, n, f) => { const a = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const c = f(i); a.set([c, c, c, 1], i * 4); } g.setAttribute('color', new THREE.BufferAttribute(a, 4)); return g; };
const make = (P, I, UV, shade) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(UV), 2)); g.setIndex(I); g.computeVertexNormals(); return col(g, P.length / 3, shade); };
/** A small leaf, folded along its middle and curled at the tip. */
function leafGeo() { const P = [0, 0, -.5, .26, .11, -.08, -.26, .11, -.08, 0, .015, -.05, .2, .13, .24, -.2, .13, .24, 0, .05, .22, 0, .16, .52], I = [0, 3, 1, 0, 2, 3, 3, 4, 1, 3, 6, 4, 3, 2, 5, 3, 5, 6, 6, 7, 4, 6, 5, 7]; const g = make(P, I, Array.from({ length: 16 }, () => 0), (i) => [0, 3, 6].includes(i) ? .8 : 1); const n = g.attributes.normal; for (let i = 0; i < n.count; i++) if (n.getY(i) < 0) n.setXYZ(i, -n.getX(i), -n.getY(i), -n.getZ(i)); return g; }
/** A tuft of bent blades: dark at the root, pale at the tip. */
function weedGeo() {
  const P = [], I = [], T = [], S = []; let s = 5; const R = () => (s = (s * 48271) % 2147483647) / 2147483647; for (let b = 0; b < 9; b++) { const a = b * 2.4 + R(), h = .55 + R() * .5, o = .06 + R() * .1, lean = .16 + R() * .42, w = .034 + R() * .022, c = Math.cos(a), d = Math.sin(a), k = P.length / 3; for (let j = 0; j < 4; j++) { const t = j / 3, r = o + lean * t * t, y = h * (t - .18 * t * t * lean * 2), q = w * (1 - t * t); for (const e of j < 3 ? [-1, 1] : [0]) { P.push(c * r - d * q * e, y, d * r + c * q * e); T.push(t * t * .22, R()); S.push(.42 + .75 * t); } } for (const [x, y, z] of [[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4], [4, 5, 6]]) I.push(k + x, k + y, k + z); }
  const g = make(P, I, T, (i) => S[i]), n = g.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, n.getX(i) * .3, .95, n.getZ(i) * .3); return g; }
function stoneGeo() { const q = new THREE.IcosahedronGeometry(.5, 1), p = q.attributes.position, P = []; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 1 + .22 * Math.sin(x * 7 + 1) * Math.cos(z * 6) + .12 * Math.sin(y * 9 + z * 5); P.push(x * k * 1.15, y * k * .62 + .16, z * k * .9); } return make(P, P.map((_, i) => i).filter((i) => i < P.length / 3), Array.from({ length: P.length / 3 * 2 }, (_, i) => i % 2 ? 0 : .93), (i) => .75 + .5 * P[i * 3 + 1]); }
function twigGeo() { const P = [], I = [], W = [[0, 0, .013], [.35, .03, .011], [.62, -.02, .009], [1, .05, .004]]; for (const [z, x, r] of W) for (let i = 0; i < 3; i++) P.push(x + Math.cos(i * 2.09) * r, .012 + Math.sin(i * 2.09) * r, z - .5); for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) { const a = j * 3 + i, b = j * 3 + (i + 1) % 3; I.push(a, b, a + 3, b, b + 3, a + 3); } return make(P, I, Array.from({ length: 24 }, (_, i) => i % 2 ? 0 : .92), () => 1); }
const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), e3 = new THREE.Euler(), p3 = new THREE.Vector3(), s3 = new THREE.Vector3(), c3 = new THREE.Color(), ZERO = new THREE.Matrix4().makeScale(.001, .001, .001).setPosition(0, -400, 0);   // kept out of sight below; a size of nothing at all has no direction, and one such point can white out the whole picture
export class Litter {
  constructor(scene, gfx, world) {
    this.W = world; this.gfx = gfx; this.im = {}; this.slot = Array(N).fill(null); const G = { leaf: [leafGeo(), M.leaf], weed: [weedGeo(), M.leaf], stone: [stoneGeo(), M.uber], twig: [twigGeo(), M.uber] };
    for (const k in G) { const m = this.im[k] = new THREE.InstancedMesh(G[k][0], G[k][1], PER[k] * N); m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(PER[k] * N * 3).fill(1), 3); for (let i = 0; i < m.count; i++) m.setMatrixAt(i, ZERO); m.frustumCulled = false; m.receiveShadow = true; m.castShadow = false; scene.add(m); gfx.noReflect.push(m); }
  }
  clear() { this.slot.fill(null); this.seg = null; for (const k in this.im) { const m = this.im[k]; const a = m.instanceMatrix; for (let i = 0; i < PER[k] * N; i++) m.setMatrixAt(i, ZERO); a.addUpdateRange(0, a.array.length); a.needsUpdate = true; } }
  /** Leaves and petals under the runner's feet, or nothing. */
  at(x, s) { const L = this.W.seg.trees; if (L) for (const t of L) if (Math.abs(t[1] - s) < 3.6 && Math.abs(t[0] - x) < 5) return TREE[t[2]]; return null; }
  update(s) {
    const q = this.gfx.Q.parts, on = q > .3 && !this.W.jam && !['metro', 'tube'].includes(this.W.seg.zone); if (on !== this.on || q !== this.q) { this.on = on; this.q = q; this.clear(); this.per = {}; for (const k in this.im) { const m = this.im[k]; m.visible = on; this.per[k] = Math.ceil(PER[k] * Math.min(1, q * 1.15)); m.count = this.per[k] * N; } this.im.weed.geometry.setDrawRange(0, q < .65 ? 90 : Infinity); } if (!on) return;
    const g = this.W.seg, c0 = Math.floor(s / CH) - 1; let n = this.seg ? 2 : N; if (!this.seg) this.seg = 1;   // a new street is laid out a little at a time, the nearest first
    for (let c = c0; c < c0 + N && n; c++) { if (c < 0) continue; const i = c % N, h = this.slot[i]; if (h && h[0] === g && h[1] === c) continue; this.slot[i] = [g, c]; this.lay(g, c, i); n--; }
  }
  put(k, i, g, x, y, s, ry, sc, color, tilt = 0) { const j = this.use[k]; if (j >= this.per[k]) return; this.use[k]++; const m = this.im[k], a = i * this.per[k] + j; m4.compose(p3.set(x, y, -s), q4.setFromEuler(e3.set(tilt, ry, 0)), typeof sc === 'number' ? s3.set(sc, sc, sc) : s3.set(...sc)).premultiply(g.M); m.setMatrixAt(a, m4); m.setColorAt(a, color); }
  lay(g, c, i) {
    let sd = (Math.abs(Math.round(g.ox * 7 + g.oz * 13)) + c * 7919 + 11) % 2147483646 + 1; const R = () => (sd = (sd * 48271) % 2147483647) / 2147483647; R(); R(); const mood = moodName(g.zone), K = A[mood] || A.plain, [y1, x1] = PATH[ZONES[g.zone]?.ground] || [.14, 8], st = stretch(g, Math.floor((c * CH + 5) / 20)), beach = st === 'beach', kerb = x1 > 4.5, D = dust(g.zone)[0], q = Math.min(1, this.q * 1.15), s0 = c * CH; this.use = { leaf: 0, stone: 0, weed: 0, twig: 0 };
    const ok = !(INSIDE[st] || st && !beach || g.stad && s0 > 60 && s0 < 300) && s0 < g.L + 2, C = (h, k = .3) => c3.set(h).multiplyScalar(1 - k / 2 + R() * k), ground = (x) => beach ? .012 : Math.abs(x) < 4.09 ? .012 : Math.abs(x) < x1 ? y1 + .012 : kerb ? y1 * .4 + .03 : 0, side = () => R() < .5 ? -1 : 1, S = () => s0 + R() * CH;
    if (ok) {
      const kerbX = () => side() * (R() < .6 ? 4.03 - Math.pow(R(), 2.2) * 1.1 : 4.4 + Math.pow(R(), 1.4) * (x1 - 4.6 + (kerb ? 0 : 3)));
      for (const t of g.trees || []) if (t[1] > s0 - 3 && t[1] < s0 + CH + 3) { const L = TREE[t[2]], n = (/gul|jac|tab/.test(t[2]) ? 170 : /mari|stall/.test(t[2]) ? 50 : 80) * q; for (let j = 0; j < n; j++) { const a = R() * 6.28, r = Math.sqrt(R()) * 4.4, x = t[0] + Math.cos(a) * r, s = t[1] + Math.sin(a) * r; if (s < s0 || s >= s0 + CH || Math.abs(x) > x1 + 3 || Math.abs(x) < 3.3 && R() < .55) continue; const pet = /gul|jac|tab|mari|stall/.test(t[2]); this.put('leaf', i, g, x, ground(x), s, R() * 6.28, pet ? .1 + R() * .07 : .15 + R() * .11, C(L[j % L.length]), (R() - .5) * .5); } }
      for (let j = 0; j < 105 * K[0] * q; j++) { const x = kerbX(), own = K[5] && R() < .7; this.put('leaf', i, g, x, ground(x), S(), R() * 6.28, own ? .1 + R() * .07 : .14 + R() * .12, C(own ? K[5][j % K[5].length] : DRY[j % DRY.length]), (R() - .5) * .7); }
      for (let j = 0; j < 7 * K[0] * q; j++) { const x = (R() * 2 - 1) * 3.4; this.put('leaf', i, g, x, .012, S(), R() * 6.28, .12 + R() * .09, C(DRY[j % DRY.length]), (R() - .5) * .4); }
      for (let j = 0; j < 90 * K[1] * q; j++) { const shell = mood === 'coast' && R() < .45, x = kerb && !beach ? side() * (4.05 - Math.pow(R(), 2.5) * .8) : side() * (4.1 + Math.pow(R(), 1.3) * 5), z = shell ? .06 + R() * .05 : .03 + Math.pow(R(), 2.5) * (kerb && !beach ? .06 : .14); c3.setRGB(...D).multiplyScalar(.7 + R() * .7).lerp(m1.setRGB(.3, .29, .27), R() * .7); if (shell) C(['#f4e6d6', '#eec8b4', '#d8b8a0'][j % 3]); this.put('stone', i, g, x, ground(x) - .012, S(), R() * 6.28, z, c3); }
      if (!beach) {
        for (let j = 0; j < 11 * K[2] * q; j++) { const sdq = side(), s = S(), at = kerb ? R() < .5 ? 4.06 : x1 - .12 : 4.7 + R() * .8, hue = R(); for (let e = 0; e < 3 + R() * 4; e++) { const x = sdq * (at + (R() - .5) * .1); this.put('weed', i, g, x, ground(kerb ? x : x) - .02, s + (R() - .5) * 1.1, R() * 6.28, .16 + R() * .22, C(hue < .6 ? '#5f8a34' : hue < .85 ? '#7f8f3c' : '#a08f48')); } }   // clumps in the joints of the kerb and along the walls
        const far = kerb ? x1 + .15 : 5.1; for (let j = 0; j < 120 * K[3] * q; j++) { const x = side() * (far + Math.pow(R(), 1.6) * 5.5), dry = ['gold', 'ochre', 'sand', 'rocky'].includes(mood); this.put('weed', i, g, x, ground(x) - .02, S(), R() * 6.28, .26 + R() * .34, C(dry ? ['#a8944a', '#8f8a42', '#c0a45a'][j % 3] : ['#4f8a30', '#6a9a3a', '#86a044'][j % 3])); }
      }
      for (let j = 0; j < 20 * K[4] * q; j++) { const x = kerbX(); this.put('twig', i, g, x, ground(x), S(), R() * 6.28, .24 + R() * .36, C(['#5a4028', '#6f5236', '#8a7050'][j % 3])); }
    }
    for (const k in this.im) { const m = this.im[k], n = this.per[k]; for (let j = this.use[k]; j < n; j++) m.setMatrixAt(i * n + j, ZERO); for (const [a, w] of [[m.instanceMatrix, 16], [m.instanceColor, 3]]) { a.addUpdateRange(i * n * w, n * w); a.needsUpdate = true; } }
  }
}
const m1 = new THREE.Color();
export const isTree = (n) => TREE[n] ? n : null;
