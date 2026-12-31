/** Every area has its own air: the colour of its haze, its light, what drifts through it, and the weather it is known for. Laid gently over the time of day, so noon is still noon. */
import { Color } from 'three';
const C = (h) => { const c = new Color(h); return [c.r, c.g, c.b]; };
// f haze colour and strength, s sky near the horizon, h light from above, t tint of the picture, d thickness of the haze, sat colour, shd and hil shift the darks and the lights, ray sunbeams,
// n the same for the night, mist [from, to, how much] an early morning haze, p what drifts by day, pn by night: [kind, colour, how much], wx weather by day, wn by night
const M = {
  plain: { t: '#ffffff', d: 1, p: [0, '#ffe7bf', .35], pn: [0, '#d8ff6a', .35] },
  cafe: { f: ['#f2cfa6', .32], s: ['#ffd9ae', .34], h: ['#ffe9cf', .3], t: '#fff7ea', d: 1.1, sat: .04, hil: [.02, .008, -.014], n: { f: ['#5b3f78', .42], s: ['#b0608a', .4], h: ['#c79bd6', .3] }, p: [1, '#ff9ecb', .9], pn: [0, '#ffd08a', .5] },
  garden: { f: ['#a8d6a0', .5], s: ['#cfeab0', .4], h: ['#d6f2c4', .4], t: '#f6fff0', d: 1.45, sat: .08, shd: [-.012, .016, -.004], hil: [.014, .014, -.014], ray: .4, n: { f: ['#1c4a44', .5], s: ['#2f6a62', .4], h: ['#6fb8a0', .3] }, mist: [5.2, 9.6, 1.9], p: [1, '#ff7a4a', .9], pn: [2, '#d8ff6a', .9] },
  leafy: { f: ['#a6dcb0', .7], s: ['#cdeec2', .62], h: ['#cff2c8', .46], t: '#f5fff4', d: 1.35, sat: .04, shd: [-.012, .013, .004], hil: [.012, .012, -.01], ray: .28, n: { f: ['#1f4650', .45], s: ['#3a6a70', .36], h: ['#7fb4b4', .28] }, mist: [5.2, 10.2, 2.6], p: [1, '#8fd06a', .55], pn: [2, '#d8ff6a', .5], wx: 'cloudy' },
  bazaar: { f: ['#ffc27a', .42], s: ['#ffd08c', .4], h: ['#ffe2b4', .36], t: '#fff3df', d: 1.7, sat: .08, shd: [.012, -.002, -.012], hil: [.03, .012, -.03], ray: .3, n: { f: ['#7a4424', .42], s: ['#c8743a', .4], h: ['#ffb878', .3] }, p: [1, '#ffa21e', .95], pn: [0, '#ffc46a', .7] },
  rails: { f: ['#d9b48a', .4], s: ['#f0cfa0', .36], h: ['#f4e0c4', .3], t: '#fff6e8', d: 1.55, sat: .02, hil: [.022, .008, -.02], n: { f: ['#5a4a5c', .4], s: ['#a87858', .34], h: ['#d6b49a', .24] }, p: [0, '#ffe0a8', .7], pn: [0, '#ffc98a', .5] },
  neon: { f: ['#b7bfe6', .34], s: ['#e2c2e6', .36], h: ['#dcd6fa', .3], t: '#fbf5ff', d: 1.2, sat: .1, shd: [.012, -.008, .03], hil: [.016, -.004, .014], n: { f: ['#5a2470', .55], s: ['#d13a94', .5], h: ['#b06ae6', .4], bloom: .25, wet: .55 }, p: [0, '#f0d0ff', .4], pn: [0, '#ff8ad6', .6], wx: 'rainy', wn: 'rainy' },
  glass: { f: ['#a8d8e2', .42], s: ['#cdeff2', .36], h: ['#d4f0f6', .32], t: '#f1fdff', d: .9, sat: .05, shd: [-.012, .008, .016], hil: [-.004, .01, .008], n: { f: ['#144a68', .5], s: ['#2a86a8', .42], h: ['#6ab8e0', .34], bloom: .15 }, p: [0, '#dffaff', .35], pn: [0, '#8ae6ff', .5] },
  rush: { f: ['#f2b78e', .42], s: ['#ffca94', .4], h: ['#ffe0c2', .3], t: '#fff4ea', d: 1.75, sat: .04, hil: [.028, .008, -.02], n: { f: ['#7a3a34', .44], s: ['#d4623e', .4], h: ['#ff9a78', .26], bloom: .15 }, p: [0, '#ffd7a8', .7], pn: [0, '#ff9a5a', .6] },
  lake: { f: ['#a6cfe6', .5], s: ['#d8e8ee', .42], h: ['#d6ebf6', .36], t: '#f4fbff', d: 1.4, sat: .03, shd: [-.01, .004, .016], n: { f: ['#223a68', .45], s: ['#4a6aa0', .4], h: ['#86a6e0', .3] }, mist: [5.2, 9.4, 2.2], p: [0, '#ffffff', .4], pn: [2, '#c8ffb0', .4] },
  runway: { f: ['#c2e2fa', .4], s: ['#e6f4ff', .4], h: ['#e0f1ff', .3], t: '#fbfdff', d: .7, sat: .08, shd: [-.008, 0, .014], n: { f: ['#24406e', .4], s: ['#5a78b0', .34] }, wx: 'sunny' },
  gold: { f: ['#ffcf80', .56], s: ['#ffdc9c', .54], h: ['#ffebc4', .4], t: '#fff8e4', d: 1.9, sat: .04, shd: [.012, .002, -.012], hil: [.026, .013, -.026], ray: .5, n: { f: ['#5a4a4c', .4], s: ['#a88460', .38], h: ['#e0c090', .28] }, p: [0, '#ffd98a', 1.6], pn: [0, '#ffd08a', .7], wx: 'sunny' },
  ochre: { f: ['#f0a878', .55], s: ['#ffc49a', .5], h: ['#ffd8bc', .4], t: '#fff0e4', d: 1.6, sat: .06, shd: [.02, -.002, -.012], hil: [.034, .008, -.03], ray: .3, n: { f: ['#5a3a48', .42], s: ['#a8605a', .36], h: ['#e0a890', .26] }, p: [0, '#ffc89a', 1.2], pn: [0, '#ffb88a', .5], wx: 'sunny' },
  sand: { f: ['#eed2a2', .5], s: ['#f8e0b6', .45], h: ['#fbecd0', .36], t: '#fff7e6', d: 1.35, sat: .02, hil: [.026, .014, -.024], n: { f: ['#46465e', .36], s: ['#8a7a70', .32], h: ['#c8b89c', .22] }, p: [0, '#f8dca8', 1.1], pn: [0, '#ffe0a8', .4], wx: 'sunny' },
  royal: { f: ['#ffd6a0', .42], s: ['#ffe0a8', .44], h: ['#ffeccc', .36], t: '#fff6e2', d: 1.15, sat: .08, shd: [.006, -.004, .008], hil: [.028, .016, -.026], n: { f: ['#5a3f3a', .4], s: ['#d49a48', .46], h: ['#ffd28a', .34], bloom: .2 }, p: [1, '#ffc22e', .5], pn: [0, '#ffe08a', .9] },
  coast: { f: ['#aee6e6', .5], s: ['#e2f8ee', .46], h: ['#d8f7fb', .4], t: '#f6fffd', d: 1.1, sat: .12, shd: [-.016, .008, .016], hil: [.014, .012, -.006], n: { f: ['#12465a', .46], s: ['#2f8090', .4], h: ['#6ac0d0', .3] }, p: [0, '#ffffff', .6], pn: [0, '#a8f0ff', .4] },
  ghat: { f: ['#b9d4c6', .6], s: ['#d9e8dc', .55], h: ['#d2ead8', .42], t: '#f0fbf5', d: 2.9, fm: .9, sat: .05, shd: [-.014, .01, .008], n: { f: ['#1a3a44', .5], s: ['#34606a', .4], h: ['#6a9ca8', .28] }, mist: [5, 10.5, 1.5], p: [1, '#7fc25a', .5], pn: [2, '#d8ff6a', 1], wx: 'cloudy', wn: 'rainy' },
  summit: { f: ['#f0dce6', .55], s: ['#ffe2d6', .5], h: ['#f2e6f2', .36], t: '#fff9fa', d: 2.6, fm: .9, sat: .02, hil: [.02, .006, .004], n: { f: ['#2c3866', .46], s: ['#5a6aa8', .4] }, mist: [5, 9.5, 1.8], p: [0, '#ffffff', .6], pn: [0, '#dfe8ff', .4] },
  cane: { f: ['#cfe6a0', .45], s: ['#e9f2bc', .42], h: ['#e8f7cc', .36], t: '#fbffee', d: 1.15, sat: .09, shd: [-.006, .012, -.008], hil: [.018, .018, -.022], n: { f: ['#24423e', .42], s: ['#4a705c', .34] }, mist: [5.2, 9, 1.7], p: [1, '#e2d25a', .4], pn: [2, '#d8ff6a', .8] },
  rocky: { f: ['#e8c4a0', .42], s: ['#f8d8b4', .4], h: ['#f6e2cc', .3], t: '#fff7ec', d: 1.2, sat: .04, hil: [.02, .008, -.018], n: { f: ['#3e3c58', .36], s: ['#806a74', .3] }, p: [0, '#ffe0b0', .7] },
};
const OF = { cafe: 'mg church comm', garden: 'park lalbagh banner', leafy: 'malles basava jaya raja jp gully bana', bazaar: 'market vvp chick', rails: 'majestic yesh hub dav', neon: 'koram indira hsr', glass: 'tech white ecity bell', rush: 'silk', lake: 'ulsoor hebbal yela', runway: 'kia dvh', gold: 'hampi hos', ochre: 'bad kus jev', sand: 'vij klb bid hum kolh', royal: 'mysuru srp', coast: 'mlr udu mur gok kar', ghat: 'shi skl yel mad ckm jog', summit: 'nandi', cane: 'man mdr cha kush', rocky: 'ram nel tum chi hsk kol has blu smg dwd bel' };
const AT = {}; for (const k in OF) for (const z of OF[k].split(' ')) AT[z] = k;
export const moodName = (z) => AT[z] || 'plain';
const ONE = [1, 1, 1], NO = [0, 0, 0], sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
for (const k in M) { const q = M[k]; for (const o of [q, q.n || (q.n = {})]) for (const a of ['f', 's', 'h']) o[a] = o[a] ? [C(o[a][0]), o[a][1]] : [ONE, 0]; q.t = C(q.t); q.shd ||= NO; q.hil ||= NO; }
/** Blends from one area's air to the next. v holds what is in force now, as plain numbers. */
export class Mood {
  constructor() { this.v = null; }
  /** z: the area, h: the hour, night 0 to 1. Returns the numbers for this moment. */
  want(z, h, night) {
    const q = M[moodName(z)], n = q.n, a = 1 - night, o = []; for (const k of ['f', 's', 'h']) { const D = q[k], N = n[k], w = D[1] * a + N[1] * night, u = w > 1e-4 ? N[1] * night / w : 0; o.push(D[0][0] * (1 - u) + N[0][0] * u, D[0][1] * (1 - u) + N[0][1] * u, D[0][2] * (1 - u) + N[0][2] * u, w); }
    const m = q.mist ? q.mist[2] * sm(q.mist[0] - .6, q.mist[0] + .3, h) * (1 - sm(q.mist[1] - 2.4, q.mist[1], h)) : 0;
    o.push(1 + (q.t[0] - 1) * a, 1 + (q.t[1] - 1) * a, 1 + (q.t[2] - 1) * a, (q.d - 1) * (a + night * .5) + m, q.fm || 0, q.sat || 0, (q.ray || 0) * a, ...q.shd, ...q.hil, (n.bloom || 0) * night, (n.wet || 0) * night, m); return o;
  }
  step(z, h, night, dt) { const w = this.want(z, h, night); if (!this.v || dt === null) this.v = w; else { const k = 1 - Math.exp(-dt * .9); for (let i = 0; i < w.length; i++) this.v[i] += (w[i] - this.v[i]) * k; } return this.v; }
  /** Lay it over the palette c of this moment. In heavy rain the rain wins. */
  lay(c, rain) {
    const v = this.v, w = 1 - .55 * rain, mix = (q, i, k = 1) => { const a = v[i + 3] * w * k, l = q.r * .3 + q.g * .59 + q.b * .11, m = v[i] * .3 + v[i + 1] * .59 + v[i + 2] * .11, s = .35 + .65 * l / Math.max(.02, m); q.r += (v[i] * s - q.r) * a; q.g += (v[i + 1] * s - q.g) * a; q.b += (v[i + 2] * s - q.b) * a; };   // keeps how bright the haze was, and changes mostly its colour
    mix(c.fog, 0); mix(c.fogS, 0, .7); mix(c.hor, 4); mix(c.mid, 4, .4); mix(c.hemi, 8); c.tint.r *= v[12]; c.tint.g *= v[13]; c.tint.b *= v[14]; c.fd *= 1 + v[15] * w; c.fh *= 1 / (1 + .35 * v[27]); if (v[16]) c.fm = Math.max(c.fm, v[16]); c.sat += v[17]; c.ray += v[18] * w; c.shd = [v[19], v[20], v[21]]; c.hil = [v[22], v[23], v[24]]; c.bloom += v[25] || 0; c.wet = Math.max(c.wet, (v[26] || 0) * (c.damp ?? 0));   // the neon streets shine only after rain: a dry road is never a mirror
   
  }
}
/** What drifts through the air here: [kind, colour, how much]. */
export const drift = (z, night) => { const q = M[moodName(z)]; return night && q.pn || q.p || M.plain.p; };
/** The weather a place is known for, or nothing. */
export const known = (z, day) => { const q = M[moodName(z)]; return day ? q.wx : q.wn; };
/** What hangs in the air of each area: kind, colour (0 = its own), unused, how much, sun between the leaves, and how much of the mist stays all day. */
const AIR = {
  garden: ['mist', 0, 0, .57, .9, .12],
  leafy: ['mist', 0, 0, .38, .75, .05],
  bazaar: ['smoke', '#e6dccd', 0, .65, .3, 0],
  rails: ['haze', '#d8c3a6', 0, .23, 0, 0],
  neon: ['smoke', '#d9c4ea', 0, .49, 0, 0],
  rush: ['haze', '#cbb29c', 0, .38, 0, 0],
  lake: ['mist', 0, 0, .57, .3, .15],
  gold: ['dust', '#efc78c', 0, .57, .2, 0],
  ochre: ['dust', '#e9a87c', 0, .57, 0, 0],
  sand: ['dust', '#ecd0a0', 0, .46, 0, 0],
  royal: ['smoke', '#efe2c8', 0, .30, .4, 0],
  coast: ['spray', 0, 0, .46, .15, 0],
  ghat: ['mist', 0, 0, .80, .9, .5],
  summit: ['mist', 0, 0, .87, .4, .55],
  cane: ['mist', 0, 0, .57, .5, .1],
  rocky: ['dust', '#e2c09a', 0, .30, 0, 0],
  cafe: ['smoke', '#efe6de', 0, .23, .5, 0],
  none: ['none', 0, 0, 0, 0, 0],
};
export const air = (z) => AIR[moodName(z)] || AIR.none;
/** The dust of each area: its colour, how much of it lies along the edges, whether the road has manhole covers (towns), and moss between the stones. */
const DUST = { plain: ['#a08c74', .5, 1, .3], cafe: ['#a08c74', .4, 1, .3], garden: ['#86704c', .6, 0, .9], leafy: ['#86704c', .6, 1, .9], bazaar: ['#a98a64', .75, 1, .2], rails: ['#9c8468', .65, 1, .1], neon: ['#938676', .45, 1, .3], glass: ['#9d968a', .35, 1, .1], rush: ['#a08468', .65, 1, 0], lake: ['#8f7d5e', .5, 1, .7], runway: ['#a39c90', .3, 0, 0], gold: ['#c48d58', .85, 0, 0], ochre: ['#b9683c', .85, 0, 0], sand: ['#c9a474', .85, 0, 0], royal: ['#b08f66', .5, 1, .2], coast: ['#dcc492', .9, 0, .2], ghat: ['#8c4c2c', .8, 0, 1], summit: ['#9a6a48', .7, 0, .6], cane: ['#a05c34', .85, 0, .3], rocky: ['#ab6c42', .85, 0, .1] };
for (const k in DUST) DUST[k][0] = C(DUST[k][0]);
export const dust = (z) => DUST[moodName(z)] || DUST.plain;
