/** What makes a street part of a city: ramps up to a flyover and down to an underpass, the row of buildings behind, signals that work, circles, and traffic that crosses ahead. */
import { HOME, isRoad } from './areas.js';
import { sinkAt } from './terrain.js';
const H = Math.PI / 2;
/** Towns with signals and circles, besides Bengaluru. */
const TOWN = new Set([...HOME.filter((z) => !['metro'].includes(z)), 'mysuru', 'mlr', 'hub', 'dwd', 'bel', 'vij', 'klb', 'bid', 'kol']);
/** Where a second row of buildings can stand: [right, left] distance from the middle of the road, 0 for none; and which buildings suit the place. */
const LOW = ['bk1', 'bk4', 'bk7', 'bk1', 'bk7'], MID = ['bk1', 'bk2', 'bk3', 'bk4', 'bk7', 'bk8'], TALL = ['bk2', 'bk3', 'bk5', 'bk6', 'bk8', 'bk5'];
const BEHIND = { mg: [24, 0, TALL], church: [22, 22, MID], market: [21, 21, LOW], majestic: [24, 25, MID], malles: [22, 22, MID], basava: [22, 22, LOW], koram: [22, 22, MID], indira: [24, 0, MID], silk: [30, 0, TALL], tech: [32, 0, TALL], hebbal: [32, 0, TALL], white: [32, 0, TALL], yesh: [22, 22, MID], jaya: [22, 22, MID], ecity: [0, 0, TALL], hsr: [22, 22, MID], ulsoor: [24, 0, MID], raja: [22, 22, MID], bell: [32, 0, TALL], jp: [22, 22, MID], vvp: [23, 23, LOW], comm: [22, 22, MID], chick: [21, 21, LOW], bana: [24, 0, MID], yela: [24, 0, MID], mysuru: [23, 0, LOW], mlr: [24, 0, LOW], udu: [24, 0, LOW], hub: [24, 24, LOW], dwd: [22, 22, LOW], bel: [22, 22, LOW], vij: [22, 22, LOW], klb: [23, 23, LOW], bid: [22, 22, LOW], kol: [22, 22, LOW] };
/** One block of street. A places a model. */
const HERD = { ram: ['goat1', 'goat2', 'kidgoat'], man: ['buffalo', 'egret', 'egret'], mdr: ['egret', 'buffalo', 'egret'], cha: ['hen1', 'hen2', 'hen1'], nel: ['goat2', 'goat1'], tum: ['goat1', 'hen1', 'hen2'], chi: ['sheep', 'sheep', 'sheep', 'goat1'], hos: ['sheep', 'sheep', 'goat1'], has: ['buffalo', 'egret', 'egret'], dav: ['buffalo', 'egret'], kolh: ['sheep', 'sheep', 'sheep'], kus: ['sheep', 'goat1', 'sheep'], jev: ['goat1', 'goat2', 'buffalo'], hum: ['sheep', 'sheep', 'goat2'], kush: ['buffalo', 'egret', 'egret'], blu: ['buffalo', 'egret'], smg: ['egret', 'buffalo', 'egret'], dvh: ['goat1', 'goat2', 'kidgoat'], hsk: ['sheep', 'goat1', 'sheep'], srp: ['egret', 'egret', 'buffalo'],
  hampi: ['monkey', 'monkey', 'goat1'], bad: ['monkey', 'monkey', 'monkey'], nandi: ['monkey', 'monkey'], banner: ['peacock'], lalbagh: ['myna', 'myna', 'pigeon'], park: ['pigeon', 'pigeon', 'myna'], market: ['pigeon', 'pigeon', 'pigeon', 'cat'], mysuru: ['pigeon', 'pigeon'], ulsoor: ['egret'], yela: ['egret', 'egret'], chick: ['pigeon', 'pigeon', 'pigeon'], bana: ['cat', 'myna'], vvp: ['cat', 'crow'], malles: ['cat'], basava: ['cat', 'myna'], mlr: ['egret', 'crow'], udu: ['crow', 'egret'], mur: ['crow', 'crow'], gok: ['crow', 'egret'], kar: ['crow', 'egret'], mad: ['myna', 'peacock'], ckm: ['peacock', 'myna'], skl: ['myna'], jog: ['egret', 'myna'], kol: ['goat2', 'hen1'], bel: ['goat1'], dwd: ['cat', 'hen2'], hub: ['pigeon', 'pigeon'], vij: ['pigeon', 'pigeon', 'goat2'], bid: ['pigeon', 'goat1'], klb: ['goat1', 'pigeon'] };
const WING = /^(pigeon|myna|crow|hen|cat|monkey)/;
export function streetDecor(W, g, i, s0, A, near, kind, R) {
  const flock = HERD[g.zone]; if (flock && !near && (!kind || kind === 'beach') && (i * 7 + g.ix * 3) % 5 < 2) { const sd = (i + g.ix) % 2 ? 1 : -1, s = s0 + 5 + (i * 37 % 11), small = WING.test(flock[0]); if (!small || !g.P?.ramp) flock.forEach((n, k) => A(n, sd * ((WING.test(n) ? 5.5 : 7.2) + (k * 7 % 5) * .42), WING.test(n) && !isRoad(g.zone) ? .15 : .03, s + (k * 3 % 4) * .8, k * 2.4 + i)); }
  const P = g.P, q = P?.ramp, z = g.zone;
  if (q && !q.stad && s0 + 20 > q.s && s0 < q.e) {
    for (const c of [s0 + 5, s0 + 15]) { if (c < q.s + 5 || c > q.e - 5) continue; const y = Math.abs(sinkAt(P, c)); if (q.k > 0) { A(y > 4.4 ? 'rw_deck' : 'rw_wall', 0, 0, c); if (y > 6 && c === s0 + 5) A('rw_pier', 0, 0, s0 + 10); } else { A('rw_dip', 0, 0, c); if (y > 3.1) A(i % 2 ? 'rw_mural1' : 'rw_mural2', 0, 0, c); } }
    const m = (q.s + q.e) / 2; if (q.k < 0 && m >= s0 && m < s0 + 20) { A('rw_slab', 0, 0, m); (g.over = g.over || []).push({ s: m, h: 3.2, d: 10, in: 1 }); }
    if (q.k > 0) for (const sd of [1, -1]) if (Math.abs(sinkAt(P, s0 + 10)) > 3) A(['auto', 'car', 'taxi', 'bus', 'scooter', 'car'][Math.floor(R() * 6)], sd * (7.2 + R() * 1.2), .16, s0 + 4 + R() * 12, sd > 0 ? 0 : Math.PI);
  }
  const B = BEHIND[z]; if (B && !kind) { for (const [k, sd] of [[0, 1], [1, -1]]) if (B[k] && s0 < g.L - 46 && (s0 > 30 || g.first) && R() < .8) A(B[2][Math.floor(R() * B[2].length)], sd * (B[k] + R() * 5), 0, s0 + 7 + R() * 6, -sd * H); }
  if (near || kind || q && s0 + 20 > q.s && s0 < q.e) return;
  if (TOWN.has(z) && !['park', 'lalbagh', 'kia', 'banner'].includes(z)) { const sd = (i + g.ix) % 2 ? 1 : -1; if (i % 7 === 2) A('xform', sd * 5.5, .14, s0 + 11, H); if (i % 5 === 3) A('ebbox', sd * 6.9, .14, s0 + 2, -sd * H); if (i % 6 === 5) A('cyclestand', -sd * 6.7, .14, s0 + 16, sd * H); if (i % 4 === 1) A('bikes', sd * 6.6, .14, s0 + 17, -sd * H + .2); }
  if (isRoad(z) && i % 5 === 2) A('cw' + (1 + i % 3), (i % 2 ? 1 : -1) * 11.5, 0, s0 + 10, -(i % 2 ? 1 : -1) * H);
}
const CORE = ['cr_fountain', 'cr_canopy', 'cr_clock', 'cr_lamp', 'cr_nandi'], RIDE = ['auto', 'car', 'taxi', 'scooter', 'auto', 'car'], RING = 21, RAD = 9.6;
/** Is there a circle at the end of this street? */
export const circleAt = (W, g) => W.pre.g_ring && TOWN.has(g.zone) && (Math.abs(Math.floor((g.P?.p1 || 0) * 1e4)) + g.ix * 7) % 20 < 9;
export function circle(W, g, A, pal, L) {
  A('g_ring', 0, 0, L + RING); const n = CORE[(g.ix * 3 + g.zone.charCodeAt(0) + g.zone.length) % 5]; A(n, 0, .17, L + RING); g.ring = { n: 5, a: g.ix };
  A(pal[0], -15, .16, L + 37); A(pal[1], 0, .16, L + 37); A(pal[2], 15.5, .16, L + 37); A(pal[1], -30, .16, L + 37); A(pal[0], 30, .16, L + 37); for (const [n2, x] of [['bk5', -22], ['bk6', -6], ['bk8', 9], ['bk3', 25]]) A(n2, x, 0, L + 52);
  for (const x of [-19, 19]) A('lamp', x, .16, L + 10, 0); for (const x of [-24, -16, 16, 24]) A(x % 3 ? 'gulmohar' : 'raintree', x, .16, L + 22 + (x & 3), x, .9); for (let k = 0; k < 8; k++) A('ppl' + (1 + k % 14), -14 + k * 4, .16, L + 35.4, k);
}
export function signals(W, g, A, L) {
  if (!TOWN.has(g.zone) || !W.pre.sig) return; g.sig = { k: '', h: {} }; A('booth', -6.9, .16, L - 7.2, .4);
  for (const [x, s, m] of [[5, L - 8.6, 1], [-5.3, L + 5.3, -1]]) { A('sig', x, .16, s, 0, [m, 1, 1]); } g.sig.at = [[5, L - 8.6, 1], [-5.3, L + 5.3, -1]]; (g.over = g.over || []).push({ s: L - 8.6, h: 6.4 }); g.xt = [];
}
/** Lamps, the ring road, and vehicles crossing from arm to arm. The last of them is through well before the runner arrives. */
export function streetUpdate(W, g, s, dt, speed) {
  const L = g.L, d = L - s, t = d / Math.max(9, speed); if (d > 190) return;
  if (g.ring && !g.fin) { const Q = g.ring; if (!Q.v) Q.v = Array.from({ length: Q.n }, (_, i) => ({ h: W.add(null, g, RIDE[(i + g.ix) % 6], 0, -60, L), a: Q.a + i * Math.PI * 2 / Q.n + (i % 2) * .2, w: -.58 })); for (const v of Q.v) { v.a += v.w * dt; W.move(v.h, g, RAD * Math.cos(v.a), .175, L + RING + RAD * Math.sin(v.a), v.a); } }
  const S = g.sig; if (!S) return; const both = g.opt?.[0] && g.opt?.[1] && !g.opt.includes('gully'), k = !both ? 'G' : t > 3.4 ? 'R' : t > 2.7 ? 'A' : 'G';
  if (k !== S.k) { S.k = k; for (const h of S.h.now || []) W.del(h); S.h.now = S.at.map(([x, q, m]) => { const h = W.add(null, g, 'sig' + k, x, .16, q, 0, [m, 1, 1]); return h; }); }
  if (!both) return; const X = g.xt, sp = 11; S.wait = (S.wait || 0) - dt;
  if (S.wait < 0 && t > 98 / sp + 1.2 && X.length < 7 && d < 185) { S.wait = .8 + W.life() * 1.3; const dir = W.life() < .5 ? 1 : -1; if (!X.some((v) => v.dir === dir && Math.abs(v.x + dir * 49) < 9)) X.push({ h: W.add(null, g, [...RIDE, 'bus'][Math.floor(W.life() * 7)], 0, -60, L), x: -dir * 49, dir, v: sp * (.94 + W.life() * .12) }); }
  for (let i = X.length - 1; i >= 0; i--) { const v = X[i]; v.x += v.dir * v.v * dt * (t < 1.5 ? 2.2 : 1); W.move(v.h, g, v.x, 0, L + v.dir * 2.1, v.dir * CROSSTURN); if (Math.abs(v.x) > 50 && v.x * v.dir > 0 || d < 13) { W.del(v.h); X.splice(i, 1); } }
}
const CROSSTURN = Math.PI / 2;
export function streetEnd(W, g) { for (const v of g.ring?.v || []) W.del(v.h); for (const v of g.xt || []) W.del(v.h); for (const h of g.sig?.h.now || []) W.del(h); if (g.ring) g.ring.v = null; g.xt = []; if (g.sig) { g.sig.h = {}; g.sig.k = ''; } }
