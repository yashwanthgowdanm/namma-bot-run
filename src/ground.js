import { U } from './materials.js';
import { stretch, INSIDE } from './areas.js';
/* Sounds of the ground, worked out in the browser when the sound starts, so there is nothing more to download: a different step for every surface, the rush of air at speed, and the ring of a closed place. */
const bp = (x, sr, f, q) => { const w = 2 * Math.PI * f / sr, a = Math.sin(w) / (2 * q), b0 = a, a0 = 1 + a, a1 = -2 * Math.cos(w), a2 = 1 - a, y = new Float32Array(x.length); let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < x.length; i++) { const v = (b0 * x[i] - b0 * x2 - a1 * y1 - a2 * y2) / a0; x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v; } return y; };
const noise = (n, R) => { const a = new Float32Array(n); for (let i = 0; i < n; i++) a[i] = R() * 2 - 1; return a; };
/** One step on a surface: kind, sample rate, and which of its variations. */
export function step(kind, sr, k) {
  let s = 77 + k * 1013 + kind.length * 131; const R = () => (s = (s * 48271) % 2147483647) / 2147483647, n = Math.round(sr * .26), o = new Float32Array(n), N = noise(n, R); R();
  const add = (x, g, a, d, at = 0) => { const t0 = Math.round(at * sr); for (let i = t0; i < n; i++) { const t = (i - t0) / sr; o[i] += x[i] * g * Math.min(1, t / a) * Math.exp(-t / d); } }, tone = (f, g, d, fall = 0) => { let p = 0; for (let i = 0; i < n; i++) { const t = i / sr; p += 2 * Math.PI * f * (1 - fall * Math.min(1, t * 18)) / sr; o[i] += Math.sin(p) * g * Math.min(1, t / .001) * Math.exp(-t / d); } }, v = .92 + .16 * R();
  if (kind === 'road') { tone(118 * v, .5, .028, .35); add(bp(N, sr, 1900 * v, .8), 1.1, .001, .013); add(bp(N, sr, 3600, .7), .5, .004, .03, .018); }
  else if (kind === 'stone') { tone(170 * v, .42, .022, .2); tone(980 * v, .16, .014); add(bp(N, sr, 2600 * v, 1), 1.2, .0008, .01); add(bp(N, sr, 5200, .8), .35, .003, .018, .02); }
  else if (kind === 'sand') { tone(80 * v, .35, .04, .3); add(bp(N, sr, 1300 * v, .5), .75, .02, .045); add(bp(N, sr, 4200, .5), .4, .03, .05, .02); }
  else if (kind === 'leaf') { tone(105 * v, .35, .03, .3); for (let j = 0; j < 9; j++) add(bp(N, sr, 2600 + R() * 4200, 2.2), .55 + R() * .5, .001, .004 + R() * .008, .002 + R() * .1); add(bp(N, sr, 5200, .6), .3, .012, .04); }
  else if (kind === 'wet') { tone(130 * v, .35, .025, .3); add(bp(N, sr, 1500 * v, .7), .9, .003, .03); for (let j = 0; j < 5; j++) { const at = .015 + R() * .09, f = 900 + R() * 1500, t0 = Math.round(at * sr); for (let i = t0; i < n; i++) { const t = (i - t0) / sr; o[i] += Math.sin(2 * Math.PI * (f + 5200 * t) * t) * .1 * Math.exp(-t / .012); } } add(bp(N, sr, 6000, .6), .4, .01, .045, .01); }
  else { tone(92 * v, .5, .05, .15); tone(431 * v, .2, .06); tone(1130 * v, .09, .045); tone(1777 * v, .05, .03); add(bp(N, sr, 2400, .8), .7, .001, .01); }   // sheet metal: a roof
  let m = 0; for (const x of o) m += x * x; m = Math.sqrt(.0016 / (m / sr)); for (let i = 0; i < n; i++) o[i] *= m * Math.min(1, (n - i) / (sr * .02)); return o;
}
export const KINDS = ['road', 'stone', 'sand', 'leaf', 'wet', 'metal'];
/** Four seconds of moving air whose end runs into its beginning. */
export function windLoop(sr) { let s = 4242; const R = () => (s = (s * 48271) % 2147483647) / 2147483647, n = sr * 4, x = noise(n + sr, R), a = bp(x, sr, 420, .45), b = bp(x, sr, 1250, .5), o = new Float32Array(n), f = sr; for (let i = 0; i < n; i++) { const g = (j) => (a[j] * (.75 + .25 * Math.sin(j / sr * 2 * Math.PI * .5)) + b[j] * .35 * (.6 + .4 * Math.sin(j / sr * 2 * Math.PI * .75 + 1))) * 1.6; const k = i < f ? i / f : 1; o[i] = g(i) * Math.sqrt(k) + (k < 1 ? g(n + i) * Math.sqrt(1 - k) : 0); } return o; }
/** How a tiled tunnel answers: noise that dies away and grows dull, a little different in each ear. */
export function ring(sr, ch) { let s = 99 + ch * 555; const R = () => (s = (s * 48271) % 2147483647) / 2147483647, n = Math.round(sr * 1.15), o = new Float32Array(n); let l = 0; for (let i = 0; i < n; i++) { const t = i / sr, k = .55 * Math.exp(-t * 1.9) + .06; l += ((R() * 2 - 1) - l) * k; o[i] = t < .012 ? 0 : l * Math.exp(-t * 4.6); } return o; }
/** What the runner's foot meets just now. */
export function under(G) {
  const p = G.p, g = G.world.seg, z = g.zone, st = stretch(g, Math.floor(p.s / 20)); if (p.floor > 1.2) return 'metal'; if (z === 'metro' || z === 'tube') return 'stone'; if (U.uWet.value > .3 && !INSIDE[st]) return 'wet'; if (st === 'beach') return 'sand'; if (G.litter?.on && G.litter.at(p.x, p.s)) return 'leaf';
  return INSIDE[st] || st === 'stin' || ['market', 'church', 'hampi'].includes(z) || g.stad && p.s > 60 && p.s < 300 ? 'stone' : 'road';
}
/** How much a place rings: tunnels most, halls less, open streets not at all. */
export function closed(G) { const g = G.world.seg, st = stretch(g, Math.floor(G.p.s / 20)); return g.zone === 'tube' ? .8 : st === 'stin' ? 1 : g.zone === 'metro' && [3, 4].includes(Math.floor(G.p.s / 20) % 6) ? .5 : INSIDE[st] ? .45 : 0; }
