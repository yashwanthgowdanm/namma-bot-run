import * as THREE from 'three';
import { save } from './save.js';
import { Mood, known } from './moods.js';
/** Continuous clock plus random weather. Everything visual is a blend of these palettes.
 *  Day (6:00 to 18:00): sunny, clear, cloudy or rainy. Night: clear, cloudy or rainy. */
const C = (h) => new THREE.Color(h);
const K = (o) => { for (const k in o) if (typeof o[k] === 'string') o[k] = C(o[k]); return o; };
const NIGHT = K({ top: '#060a1e', mid: '#141b42', hor: '#3f3560', gnd: '#15131f', sun: '#8ea6ff', sunI: 1.0, hemi: '#5a6cc0', hemiG: '#4a3340', hemiI: 1.0, env: .8, fog: '#2a2450', fogS: '#45407c', fd: .0052, fm: .93, fh: .015, night: 1, wet: 0, rain: 0, wind: .4, exp: 1.32, cloud: .22, cloudC: '#3a3a68', cloudD: '#15183a', star: 1, bloom: .72, ray: 0, sat: 1.14, tint: '#f4f0ff' });
const DAWN = K({ top: '#5f7fb8', mid: '#e9b7a0', hor: '#ffdcb4', gnd: '#8a7a6c', sun: '#ffd2a0', sunI: 2.3, hemi: '#e6dbe6', hemiG: '#7d6f66', hemiI: 1.0, env: .9, fog: '#dcc7c0', fogS: '#ffe0b8', fd: .0085, fm: .95, fh: .045, night: .3, wet: .1, rain: 0, wind: .25, exp: 1.02, cloud: .45, cloudC: '#ffe3cf', cloudD: '#a990a6', star: 0, bloom: .3, ray: .5, sat: 1.05, tint: '#fff8f0' });
const NOON = K({ top: '#2f7fd6', mid: '#86bdee', hor: '#d8ecf7', gnd: '#8c8a80', sun: '#fff3dc', sunI: 4.3, hemi: '#cfe6fb', hemiG: '#8a8474', hemiI: 1.05, env: 1.0, fog: '#c3dbea', fogS: '#e9f1f2', fd: .0032, fm: .85, fh: .02, night: 0, wet: 0, rain: 0, wind: .5, exp: .98, cloud: .3, cloudC: '#ffffff', cloudD: '#a9bfd4', star: 0, bloom: .2, ray: .15, sat: 1.12, tint: '#fffdf8' });
const DUSK = K({ top: '#3f6fb5', mid: '#f3a672', hor: '#ffd9a0', gnd: '#8a6a55', sun: '#ffb869', sunI: 4.2, hemi: '#ffd9b8', hemiG: '#7a5a48', hemiI: 1.05, env: 1.0, fog: '#e9b48c', fogS: '#ffc987', fd: .0042, fm: .9, fh: .02, night: .3, wet: 0, rain: 0, wind: .5, exp: 1.02, cloud: .5, cloudC: '#ffd2b0', cloudD: '#b0707a', star: 0, bloom: .38, ray: .55, sat: 1.1, tint: '#fff4e6' });
const BLUE = K({ top: '#1d2a5c', mid: '#5d4f8f', hor: '#e08a78', gnd: '#3a2f45', sun: '#ff9a70', sunI: .25, hemi: '#8f86c8', hemiG: '#5c4552', hemiI: 1.05, env: .85, fog: '#6e5a86', fogS: '#d98a7c', fd: .005, fm: .92, fh: .02, night: .85, wet: 0, rain: 0, wind: .4, exp: 1.1, cloud: .4, cloudC: '#d98a90', cloudD: '#3f3a6c', star: .25, bloom: .6, ray: 0, sat: 1.12, tint: '#fbf2ff' });
const CLOUD_D = K({ top: '#7f93a8', mid: '#a9b8c4', hor: '#ccd5d8', gnd: '#7a7c78', sun: '#f3efe6', sunI: 1.5, hemi: '#d6e0e8', hemiG: '#7d7c74', hemiI: 1.35, env: 1.0, fog: '#b9c5cb', fogS: '#ced5d6', fd: .0052, fm: .92, fh: .015, night: .1, wet: 0, rain: 0, wind: .9, exp: 1.0, cloud: 1, cloudC: '#dfe5e8', cloudD: '#8696a4', star: 0, bloom: .22, ray: 0, sat: 1.05, tint: '#fbfcff' });
const RAIN_D = K({ top: '#465463', mid: '#77858f', hor: '#a9b5b8', gnd: '#4d5355', sun: '#cfdbe6', sunI: 1.1, hemi: '#c3d2dc', hemiG: '#565a58', hemiI: 1.15, env: .8, fog: '#8b9aa3', fogS: '#a8b6bd', fd: .0088, fm: .97, fh: .008, night: .55, wet: 1, rain: 1, wind: 1.7, exp: 1.0, cloud: 1, cloudC: '#95a2aa', cloudD: '#4a5560', star: 0, bloom: .45, ray: 0, sat: 1.04, tint: '#eef6ff' });
const CLOUD_N = K({ ...NIGHT, top: C('#0d1024'), mid: C('#1d2138'), hor: C('#40364f'), sunI: .45, cloud: 1, cloudC: C('#4d4660'), cloudD: C('#1a1a2c'), star: .12, fog: C('#2c2840'), fogS: C('#3a3450'), fd: .0068, hemiI: 1.1, wind: .8 });
const RAIN_N = K({ ...CLOUD_N, wet: 1, rain: 1, fd: .0095, fm: .96, wind: 1.6, fog: C('#262838'), hemi: C('#7080b8'), hemiI: 1.05, sunI: .4, bloom: .8 });
// Bengaluru, 2050: clean air. Clear blue days with a hint of green, warm evenings, deep blue nights. Classic keeps the first palette.
if (save.set.look !== 'classic') {
  const set = (o, v) => { for (const k in v) if (typeof v[k] === 'string') o[k] = C(v[k]); else o[k] = v[k]; };
  set(NIGHT, { top: '#050d20', mid: '#12254a', hor: '#4a5680', gnd: '#10161f', sun: '#a9c4ff', sunI: 1.1, hemi: '#7186d8', hemiG: '#4c4a54', hemiI: 1.45, fog: '#1f3054', fogS: '#48658a', fd: .0056, sat: 1.16, bloom: .72, tint: '#f6f6ff', exp: 1.36 });
  set(CLOUD_N, { top: '#0b1428', mid: '#1c2b48', hor: '#4a5270', fog: '#263550', fogS: '#435a78', cloudC: '#56607e', cloudD: '#18213a', hemiI: 1.45 });
  set(RAIN_N, { top: '#0a1222', mid: '#1a2740', hor: '#42506a', fog: '#233146', fogS: '#3d5670', cloudC: '#4a566e', cloudD: '#151d30', hemiI: 1.4, bloom: .8 });
  set(NOON, { top: '#1f86dc', mid: '#86cdf0', hor: '#e9f7ee', gnd: '#8f9a84', fog: '#cdeae6', fogS: '#f3faea', fd: .003, sun: '#fff5de', sunI: 4.45, sat: 1.16 });
  set(DUSK, { top: '#3b68b4', mid: '#ef9c74', hor: '#ffdca0', fog: '#e6b496', fogS: '#ffcf92', bloom: .44, night: .36 });
  set(BLUE, { top: '#1a2c62', mid: '#5a5c98', hor: '#e8967c', fog: '#68658e', fogS: '#dc9a84' });
}
const KEYS = [[0, NIGHT], [4.8, NIGHT], [5.7, BLUE], [6.5, DAWN], [8.2, NOON], [15.2, NOON], [16.9, DUSK], [17.9, DUSK], [18.6, BLUE], [19.4, NIGHT], [24, NIGHT]];
export const ENV_KEYS = { night: NIGHT, dawn: DAWN, noon: NOON, dusk: DUSK, blue: BLUE, cloudD: CLOUD_D, rainD: RAIN_D, cloudN: CLOUD_N, rainN: RAIN_N };
const nameOf = new Map(Object.entries(ENV_KEYS).map(([k, v]) => [v, k]));
export const WEATHER = { sunny: 'Sunny', clear: 'Clear', cloudy: 'Cloudy', rainy: 'Rainy' };
const LEAD = 1.3;             // seconds between the notice and the first change in the sky
const DAY_SECONDS = 360;      // three minutes of day (6:00 to 18:00), three of night
const smooth = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };

export class DayNight {
  constructor(hour = 16.8) { this.h = hour; this.w = { cloudy: 0, rainy: 0, sunny: 0 }; this.kind = 'clear'; this.left = 40; this.cur = {}; for (const k in NOON) this.cur[k] = NOON[k].isColor ? NOON[k].clone() : NOON[k]; this.dir = new THREE.Vector3(0, 1, 0); this.moon = false; this.envW = []; this.wetT = 0; this.air = new Mood(); this.zone = 'mg'; this.update(0); }
  /** The Daily Run gives everyone the same weather: a seed set from the date takes the place of chance. */
  luck() { if (!this.seed) return Math.random(); this.seed = this.seed * 16807 % 2147483647; return this.seed / 2147483647; }
  get isDay() { return this.h >= 6 && this.h < 18; }
  label() { return WEATHER[this.kind]; }
  clock() { const m = Math.floor(this.h * 60 / 5) * 5, H = Math.floor(m / 60) % 24, M = m % 60; return `${H % 12 || 12}:${String(M).padStart(2, '0')} ${H < 12 ? 'AM' : 'PM'}`; }
  options() { return this.isDay ? ['sunny', 'clear', 'cloudy', 'rainy'] : ['clear', 'cloudy', 'rainy']; }
  setWeather(k, now) { if (k === 'sunny' && !this.isDay) k = 'clear'; const ch = k !== this.kind; this.kind = k; this.soon = null; this.left = 34 + this.luck() * 34; if (this.live?.() === k) this.left *= 1.7; if (now) { this.w = { cloudy: +(k === 'cloudy'), rainy: +(k === 'rainy'), sunny: +(k === 'sunny') }; this.wetT = +(k === 'rainy'); } return ch; }
  next() { const W = !this.seed && known(this.zone, this.isDay); if (W && W !== this.kind && this.options().includes(W) && this.luck() < .5) return W; const L = this.live?.(); if (L && L !== this.kind && this.options().includes(L) && this.luck() < .75) return L; const o = this.options().filter((k) => k !== this.kind); return o[Math.floor(this.luck() * o.length)]; }
  /** returns true a moment before the weather changes; `soon` says what is coming */
  update(dt) {
    this.h = (this.h + dt * 24 / DAY_SECONDS ) % 24; let ch = false; this.left -= dt; if (this.left <= LEAD && !this.soon) { this.soon = this.next(); ch = true; } if (this.left <= 0) this.setWeather(this.soon); if (this.kind === 'sunny' && !this.isDay) this.kind = 'clear';
    for (const k in this.w) { const t = +(k === this.kind); const s = dt / 5; this.w[k] += Math.max(-s, Math.min(s, t - this.w[k])); } const R = this.w.rainy; this.wetT += (Math.max(R, 0) > this.wetT ? dt / 7 : -dt / 26); this.wetT = Math.min(1, Math.max(this.wetT, R));   // roads dry slowly
    const h = this.h; let i = 0; while (KEYS[i + 1][0] < h) i++; const [h0, A] = KEYS[i], [h1, B] = KEYS[i + 1], t = smooth(h0, h1, h), c = this.cur; const day = smooth(5.4, 6.8, h) * (1 - smooth(17.5, 18.9, h)); const cw = smooth(0, 1, this.w.cloudy), rw = smooth(0, 1, this.w.rainy);
    const W = []; const put = (p, w) => { if (w > .001) { const e = W.find((q) => q[0] === p); if (e) e[1] += w; else W.push([p, w]); } }; const base = (1 - cw) * (1 - rw); put(A, base * (1 - t)); put(B, base * t); put(CLOUD_D, cw * (1 - rw) * day); put(CLOUD_N, cw * (1 - rw) * (1 - day)); put(RAIN_D, rw * day); put(RAIN_N, rw * (1 - day));
    let tot = 0; for (const e of W) tot += e[1]; for (const k in c) { if (c[k].isColor) { c[k].setRGB(0, 0, 0); for (const [p, w] of W) { c[k].r += p[k].r * w / tot; c[k].g += p[k].g * w / tot; c[k].b += p[k].b * w / tot; } } else { c[k] = 0; for (const [p, w] of W) c[k] += p[k] * w / tot; } }
    c.wet = Math.max(c.wet * .4, this.wetT * .98, .3 * (1 - day) * smooth(.02, .2, this.wetT)); c.damp = smooth(.02, .3, this.wetT); const sn = smooth(0, 1, this.w.sunny) * day; c.sunI *= 1 + .16 * sn; c.cloud *= 1 - .9 * sn; c.sat += .05 * sn; c.exp += .03 * sn; if (rw > .3) c.wet = Math.max(c.wet, rw);
    // sun from east to west, then the moon; light fades out while they swap at the horizon
    const sd = (h - 5.9) / (18.2 - 5.9), sun = sd > -.03 && sd < 1.03; const p = sun ? sd : ((h - 18.57 + 24) % 24) / 10.96; const el = (sun ? 62 : 48) * Math.sin(Math.PI * Math.min(1, Math.max(0, p))), az = (sun ? -78 + 156 * p : -60 + 120 * p) * Math.PI / 180, e = Math.max(sun ? 3 : 7, el) * Math.PI / 180;
    this.dir.set(Math.sin(az) * Math.cos(e), Math.sin(e), -Math.cos(az) * Math.cos(e)); this.moon = !sun; const fade = sun ? smooth(-.03, .05, sd) * (1 - smooth(.95, 1.03, sd)) : smooth(0, .06, p) * (1 - smooth(.94, 1, p)); c.sunI *= fade; this.air.step(this.zone, h, Math.min(1, c.night), dt || null); this.air.lay(c, rw); c.disc = sun ? smooth(-.03, .02, sd) * (1 - smooth(.985, 1.03, sd)) : fade; c.moon = this.moon ? 1 : 0;
    this.envW = W.map(([p, w]) => [nameOf.get(p), w / tot]).sort((a, b) => b[1] - a[1]).slice(0, 4); return ch;
  }
}
