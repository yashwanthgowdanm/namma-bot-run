import * as THREE from 'three';
/** Festival days. Fixed dates come round every year; the others follow the moon, so each year is entered from the state's published list. */
const FIX = { sank: ['01-14', '01-15'], raj: ['11-01', '11-03'], xmas: ['12-20', '12-31'], year: ['01-01', '01-01'] };
const MOON = { 2027: { eid: ['03-09', '03-11'], ugadi: ['04-06', '04-08'], ganesha: ['09-03', '09-06'], dasara: ['09-30', '10-10'], deepa: ['10-28', '10-31'], nuts: ['11-22', '11-24'] } };
export const FEST = {
  sank: { n: 'Sankranti', d: 'Sugar cane, new pots and kites' }, eid: { n: 'Eid', d: 'Strings of stars and crescents' }, ugadi: { n: 'Ugadi', d: 'Mango leaves and marigolds for the new year' },
  ganesha: { n: 'Ganesha Festival', d: 'Banana plants, flowers and lamps' }, dasara: { n: 'Dasara', d: 'Lamps over every street, brightest in Mysuru' }, deepa: { n: 'Deepavali', d: 'Clay lamps, sky lanterns and silent fireworks', fire: 1 },
  raj: { n: 'Kannada Rajyotsava', d: 'Yellow and red flags on every street', fire: 1 }, nuts: { n: 'Kadalekai Parishe', d: 'The groundnut fair fills Basavanagudi' }, xmas: { n: 'Christmas', d: 'Star lanterns over the streets' }, year: { n: 'New Year', d: 'Star lanterns and silent fireworks', fire: 1 },
};
const two = (n) => String(n).padStart(2, '0');
/** The festival on a day by the player's own calendar, or '' when there is none. New Year's Eve belongs to the new year. */
export function festOn(d = new Date()) {
  const k = `${two(d.getMonth() + 1)}-${two(d.getDate())}`; if (k === '12-31') return 'year';
  for (const [f, [a, b]] of [...Object.entries(FIX), ...Object.entries(MOON[d.getFullYear()] || {})]) if (k >= a && k <= b) return f; return '';
}
/** What to show: the player can turn festivals off, or pick one to see on any day. */
export const festNow = (pick, d) => pick === 'off' ? '' : FEST[pick] ? pick : festOn(d);

/** Dress one 20 m piece of street. A(name, x, y, s, ry, scale); R() is that piece's own luck. */
export function dress(f, z, i, s0, A, R) {
  if (z === 'gully') return; const H = Math.PI / 2, old = z === 'mysuru' || z === 'market' || z === 'malles' || z === 'basava', both = (fn) => { fn(1); fn(-1); };
  if (f === 'dasara') { if (z === 'mysuru' || i % 2 === 0) A('fl_lamps', 0, 0, s0 + 2); if (i % (z === 'mysuru' ? 3 : 5) === 1) A('fl_arch', 0, .1, s0 + 14); if (i % 4 === 2) A('fl_dolls', (i % 8 === 2 ? 1 : -1) * 5.9, .16, s0 + 8, i % 8 === 2 ? -H : H, .9); }
  if (f === 'raj') { if (i % 2) A('bunting', 0, .5, s0 + 9); both((q) => A('fl_flag', q * 4.75, .14, s0 + (q > 0 ? 1.5 : 11.5), q > 0 ? 0 : Math.PI)); }
  if (f === 'deepa') { if (i % 2 === 0) A('fl_lantern', 0, 0, s0 + 9); both((q) => { A('fl_diyas', q * 4.42, .15, s0 + 4, H); if (old || i % 2) A('fl_diyas', q * 4.42, .15, s0 + 14, H); }); if (i % 3 === 1) A('rangoli', (R() < .5 ? -1 : 1) * 5.1, .17, s0 + 17, 0, .8); }
  if (f === 'ugadi') { A('fl_mango', 0, 0, s0 + (i % 2 ? 6 : 15)); if (i % 2) A('rangoli', (R() < .5 ? -1 : 1) * 5.1, .17, s0 + 12, 0, .9); if (i % 5 === 3) A('marigoldarch', 0, 0, s0 + 18); }
  if (f === 'sank') { if (i % 2) A('fl_cane', (i % 4 === 1 ? 1 : -1) * 5, .14, s0 + 9, 0); if (i % 3 === 0) A('fl_mango', 0, 0, s0 + 15); for (let k = 0; k < 3; k++) A('pc_kite', (R() < .5 ? -1 : 1) * (3 + R() * 17), 13 + R() * 13, s0 + R() * 20, (R() - .5) * .9, 3 + R() * 1.4); if (i % 4 === 2) A('rangoli', (R() < .5 ? -1 : 1) * 5.1, .17, s0 + 4, 0, .9); }
  if (f === 'ganesha') { if (i % 3 === 1) A('fl_banana', 0, .1, s0 + 14); if (i % 3 === 2) A('fl_lamps', 0, 0, s0 + 5); if (i % 4 === 0) A('fl_mango', 0, 0, s0 + 9); }
  if (f === 'nuts') { const own = z === 'basava', near = z === 'jaya' || z === 'lalbagh' || z === 'market' || z === 'malles'; if (own) { both((q) => { A('fl_nuts', q * 5.75, .15, s0 + (q > 0 ? 3 : 8), q > 0 ? -H : H, .95); A('fl_nuts', q * 5.75, .15, s0 + (q > 0 ? 13 : 18), q > 0 ? -H : H, .95); }); if (i % 2) A('bunting', 0, .4, s0 + 8); else A('fl_lamps', 0, 0, s0 + 17); } else if (near && i % 3 === 0) A('fl_nuts', (i % 2 ? 1 : -1) * 5.75, .15, s0 + 7, i % 2 ? -H : H, .95); }
  if (f === 'xmas' || f === 'year') { if (i % 2 === 0 || z === 'mg' || z === 'church') A('fl_stars', 0, 0, s0 + (i % 2 ? 7 : 15)); }
  if (f === 'eid') { if (i % 2 === 0 || z === 'church' || z === 'market') A('fl_moon', 0, 0, s0 + (i % 2 ? 7 : 15)); }
}
/** Three silent bursts at a time, far behind the rooftops, after dark. */
export class Fireworks {
  constructor(scene) {
    const B = 3, N = 120, dir = new Float32Array(B * N * 3), id = new Float32Array(B * N); for (let i = 0; i < B * N; i++) { const u = Math.random() * 2 - 1, a = Math.random() * 6.283, r = .82 + Math.random() * .18, c = Math.sqrt(1 - u * u); dir.set([r * c * Math.cos(a), r * u, r * c * Math.sin(a)], i * 3); id[i] = Math.floor(i / N) + Math.random() * .99; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(dir, 3)); g.setAttribute('aId', new THREE.BufferAttribute(id, 1));
    this.u = { uP: { value: [0, 1, 2].map(() => new THREE.Vector3(0, -999, 0)) }, uT: { value: [9, 9, 9] }, uC: { value: [0, 1, 2].map(() => new THREE.Color()) }, uS: { value: 1 } };
    this.m = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: 'attribute float aId; uniform vec3 uP[3], uC[3]; uniform float uT[3], uS; varying vec3 vC; void main(){ int b = int(aId); vec3 P = b == 0 ? uP[0] : b == 1 ? uP[1] : uP[2], C = b == 0 ? uC[0] : b == 1 ? uC[1] : uC[2]; float t = b == 0 ? uT[0] : b == 1 ? uT[1] : uT[2], f = fract(aId); vec3 p = P + position * 26. * (1. - exp(-t * 2.1)) - vec3(0., 3.2 * t * t, 0.); float k = clamp(1. - t / (1.9 + f * .9), 0., 1.); vC = mix(C, vec3(1.), .35 * exp(-t * 5.)) * k * (2.4 + 2. * step(.7, fract(f * 37. + t * 6.))); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); gl_PointSize = k > 0. ? uS * (1. + k) : 0.; }',
      fragmentShader: 'varying vec3 vC; void main(){ float d = length(gl_PointCoord - .5); gl_FragColor = vec4(vC * smoothstep(.5, .05, d), 1.); }' }));
    this.m.frustumCulled = false; this.m.visible = false; this.m.renderOrder = 7; scene.add(this.m); this.next = 1; this.k = 0;
  }
  update(dt, on, cam, f, r, px) {
    const T = this.u.uT.value; let live = false; for (let i = 0; i < 3; i++) { T[i] += dt; live ||= T[i] < 3; } this.m.visible = live; this.u.uS.value = 2.4 * px; if (!on || (this.next -= dt) > 0) return;
    const i = this.k = (this.k + 1) % 3, a = 190 + Math.random() * 70, b = (Math.random() - .5) * 150; this.u.uP.value[i].set(cam.x + f.x * a + r.x * b, 62 + Math.random() * 34, cam.z + f.y * a + r.y * b); this.u.uC.value[i].set(['#ffb03a', '#ff4a6a', '#5affa0', '#7ab8ff', '#ffe08a', '#d68aff'][Math.floor(Math.random() * 6)]); T[i] = 0; this.next = Math.random() < .3 ? .35 : 1.2 + Math.random() * 2.6;
  }
}
