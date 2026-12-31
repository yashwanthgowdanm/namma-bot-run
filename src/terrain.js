/** The lie of the land: curves, slopes, flyovers and underpasses.
 *  The game itself runs on straight streets, so turning and collisions stay exact. Each street has a profile: how far the road has swung sideways, how high it has climbed,
 *  and how far the ground beside it lies below the road. The graphics chip moves everything by the difference between where it stands and where the runner is.
 *  The first and last metres of every street are straight and level, so that corners always meet. */
import { ZONES, isRoad, stretch, INSIDE } from './areas.js';
const TAU = Math.PI * 2, sm = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * k * (k * (k * 6 - 15) + 10); };
/** c: sideways swing in metres, w: metres from one bend to the next, h: rise and fall in metres, wh: metres from hill to hill, up: a steady climb in metres over the street,
 *  fly / dip: chance of a flyover / an underpass. Bengaluru lies on a ridge with gentle slopes; the ghats twist and climb; the coast is flat. */
const CITY = { c: 5, w: 230, h: 1.6, wh: 210 }, HWY = { c: 9, w: 260, h: 3, wh: 240 }, GHAT = { c: 15, w: 150, h: 3.4, wh: 170, up: 26 };
export const LAND = {
  tube: { c: 5, w: 210, h: 0, wh: 200 },
  mg: { c: 3, w: 300, h: 1.2, wh: 260 }, church: { c: 3.5, w: 190, h: 1, wh: 200 }, park: { c: 9, w: 190, h: 2.6, wh: 170 }, market: { c: 4, w: 170, h: 1, wh: 200, fly: .5 }, majestic: { c: 4, w: 240, h: 1.6, wh: 200, dip: .5 }, malles: { c: 3, w: 200, h: 4, wh: 170 }, basava: { c: 4, w: 180, h: 3.6, wh: 180 }, lalbagh: { c: 10, w: 180, h: 3.4, wh: 160 },
  koram: { c: 5, w: 220, h: 1.4, wh: 220, fly: .35 }, indira: { c: 4, w: 260, h: 1.6, wh: 220, fly: .5 }, silk: { c: 5, w: 300, h: 1, wh: 260, fly: .7 }, tech: { c: 8, w: 240, h: 2, wh: 220, dip: .5 }, metro: { c: 7, w: 220, h: 2.4, wh: 200 }, hebbal: { c: 7, w: 280, h: 1.4, wh: 260, fly: .7 }, kia: { c: 8, w: 280, h: 1.4, wh: 260 }, white: { c: 5, w: 250, h: 2, wh: 220 }, yesh: { c: 4, w: 220, h: 1.6, wh: 200, fly: .6 }, jaya: { c: 3, w: 240, h: 2, wh: 200 },
  ecity: { c: 5, w: 300, h: 1, wh: 280 }, hsr: { c: 4, w: 220, h: 1.4, wh: 220 }, banner: { c: 11, w: 190, h: 4, wh: 170 }, ulsoor: { c: 9, w: 200, h: 1.6, wh: 200 }, raja: { c: 4, w: 210, h: 3, wh: 180, dip: .3 }, gully: { c: 0, w: 200, h: .6, wh: 120 }, bell: { c: 7, w: 260, h: 1.4, wh: 240, fly: .5, dip: .4 }, jp: { c: 5, w: 210, h: 2.6, wh: 190, dip: .3 }, vvp: { c: 3, w: 200, h: 1.6, wh: 190 }, comm: { c: 3.5, w: 190, h: 1, wh: 200 }, chick: { c: 4, w: 160, h: 1, wh: 200 }, bana: { c: 4, w: 230, h: 3, wh: 190, fly: .3 }, yela: { c: 8, w: 260, h: 1.8, wh: 240 },
  ram: { c: 9, w: 220, h: 5, wh: 200 }, srp: { c: 9, w: 230, h: 1.4, wh: 240 }, chi: { c: 9, w: 200, h: 6, wh: 180 }, hos: { c: 9, w: 230, h: 4, wh: 190 }, hampi: { c: 12, w: 180, h: 4.6, wh: 150 }, bad: { c: 11, w: 180, h: 5, wh: 160 }, mysuru: { c: 4, w: 260, h: 1.8, wh: 240 }, skl: { ...GHAT, up: 10 }, shi: { ...GHAT, up: -30 }, yel: { ...GHAT, up: -26 }, mad: { ...GHAT, up: 24 }, ckm: { ...GHAT, up: 28 }, jog: { ...GHAT, c: 13, up: -14 }, nandi: { c: 17, w: 125, h: 2.4, wh: 160, up: 40 }, blu: { c: 8, w: 220, h: 4, wh: 190 },
  mlr: { c: 7, w: 230, h: 4, wh: 180 }, udu: { c: 8, w: 240, h: 1.4, wh: 220 }, mur: { c: 9, w: 230, h: 2.4, wh: 200 }, gok: { c: 11, w: 190, h: 5, wh: 170 }, kar: { c: 10, w: 220, h: 3.4, wh: 200 }, hub: { c: 4, w: 240, h: 1.6, wh: 220 }, dwd: { c: 5, w: 200, h: 4, wh: 180 }, bel: { c: 5, w: 220, h: 3, wh: 200 }, kolh: { c: 6, w: 280, h: 1.4, wh: 260 }, vij: { c: 4, w: 260, h: 1, wh: 260 }, klb: { c: 4, w: 260, h: 1.2, wh: 240 }, bid: { c: 5, w: 240, h: 2.4, wh: 220 }, dav: { c: 5, w: 250, h: 1, wh: 250 }, smg: { c: 8, w: 220, h: 2.4, wh: 210 }, kush: { c: 9, w: 220, h: 3, wh: 200 }, kol: { c: 7, w: 230, h: 4, wh: 180 },
};
import { DEEP, DOWN, UP } from './tube.js'; import { RISE } from './stadium.js';
const FLY = 6.4, DIP = -5.2;
/** Work out the profile of a street once, from its own number, so that a Daily Run is the same for everyone. */
export function survey(g, seed = 1) {
  const D = LAND[g.zone] || (isRoad(g.zone) ? HWY : ZONES[g.zone]?.bends ? GHAT : CITY); let r = Math.abs(Math.floor(seed * 7919 + g.ix * 104729 + g.zone.charCodeAt(0) * 31 + g.zone.length * 977)) % 2147483646 + 1; const R = () => (r = (r * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 4; i++) R(); const L = g.L, a = g.first ? 40 : 34, b = L - 66, P = { L, a, b, ok: b - a > 90, D, p1: R() * TAU, p2: R() * TAU, p3: R() * TAU, p4: R() * TAU, tube: g.zone === 'tube', k: .8 + R() * .4, sg: R() < .5 ? 1 : -1, cut: [], ramp: null };
  // a street that passes through a building or a station, or over a real bridge, is straight and level there
  for (let i = 0; i <= g.n; i++) { const k = stretch(g, i); if (k && (INSIDE[k] || k === 'plat' || k === 'bridge' || k === 'stand' || k === 'stin')) { const c = P.cut[P.cut.length - 1]; if (c && c[1] >= i * 20 - 1) c[1] = (i + 1) * 20; else P.cut.push([i * 20, (i + 1) * 20]); } }
  if (P.tube) { P.a = 120; P.b = 495; P.cut = []; return P; }   // straight on the stairs and in the hall, gentle bends in the tunnel
  if (stretch(g, 7) === 'stand') { P.ramp = RISE; return P; }   // up the steps to the walkway between the crowd, and down again
  const q = R(), kind = q < (D.fly || 0) ? 1 : q < (D.fly || 0) + (D.dip || 0) ? -1 : 0; if (kind && !g.plain) { const rp = kind > 0 ? 66 : 52, top = kind > 0 ? 46 : 22, len = rp * 2 + top, free = b - 24 - (a + 16) - len; if (free > 0) { const s = Math.round((a + 16 + R() * free) / 20) * 20; if (!P.cut.some(([x, y]) => x < s + len + 20 && y > s - 20)) P.ramp = { s, e: s + len, rp, k: kind, y: kind > 0 ? FLY : DIP }; } }
  return P;
}
const env = (P, s) => { if (!P.ok) return 0; let e = sm(P.a, P.a + 90, s) * (1 - sm(P.b - 90, P.b, s)); for (const [x, y] of P.cut) e *= 1 - sm(x - 80, x - 8, s) * (1 - sm(y + 8, y + 80, s)); return e; };
/** How far the ground beside the road lies below it: up on a flyover, or negative in an underpass. */
export const sinkAt = (P, s) => { const q = P && P.ramp; return q ? q.y * sm(q.s, q.s + q.rp, s) * (1 - sm(q.e - q.rp, q.e, s)) : 0; };
export const swingAt = (P, s) => { const e = env(P, s), D = P.D; return e ? e * D.c * P.sg * (Math.sin(TAU * s / (D.w * P.k) + P.p1) * .75 + Math.sin(TAU * s / (D.w * P.k * 1.73) + P.p2) * .45) : 0; };
export const riseAt = (P, s) => { const e = env(P, s), D = P.D; return (e ? e * D.h * (Math.sin(TAU * s / (D.wh * P.k) + P.p3) * .7 + Math.sin(TAU * s / (D.wh * P.k * .61) + P.p4) * .3) : 0) + (D.up && P.ok ? D.up * sm(P.a, P.b, s) : 0) + sinkAt(P, s) + (P.tube ? DEEP * ease(DOWN[0], DOWN[1], s) * (1 - ease(UP[0], UP[1], s)) : 0); };
/** An even slope with soft ends, for stairs. */
const ease = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))), e = .16; return k < e ? k * k / (2 * e * (1 - e)) : k > 1 - e ? 1 - (1 - k) * (1 - k) / (2 * e * (1 - e)) : (k - e / 2) / (1 - e); };
export const KNOTS = 28, STEP = 9, BACK = 3;   // the profile is handed over at 28 points, 9 metres apart, starting 27 metres behind the runner
/** Fill the table for the graphics chip, seen from the runner at s. Straight ahead always means along the road, as it does for a driver. Returns what the camera needs. */
export function lay(P, s, out, amount = 1) {
  const x0 = swingAt(P, s), y0 = riseAt(P, s), e = 1.5, gx = (swingAt(P, s + e) - swingAt(P, s - e)) / (2 * e), gy = (riseAt(P, s + e) - riseAt(P, s - e)) / (2 * e); let wide = 0, tall = 0;
  for (let i = 0; i < KNOTS; i++) { const d = (i - BACK) * STEP, q = s + d, v = out[i]; v.x = (swingAt(P, q) - x0 - gx * d) * amount; v.y = (riseAt(P, q) - y0 - gy * d * .82) * amount; v.z = sinkAt(P, q) * amount; if (d > 20) { wide = Math.max(wide, Math.abs(v.x) / d); tall = Math.max(tall, Math.abs(v.y) / d); } }
  const gx2 = (swingAt(P, s + 12) - swingAt(P, s + 9)) / 3; return { slope: gy * amount, bank: (gx2 - gx) * amount, wide, tall, sink: sinkAt(P, s) };
}
