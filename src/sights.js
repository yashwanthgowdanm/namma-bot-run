/** Which landmarks stand along a street, and where. Each street shows the next few of its area, so that running through a place again shows different ones. */
import { SITES } from './sites.js';
import { stretch } from './areas.js';
const BY = {}; for (const q of SITES) for (const z of q[1]) (BY[z] ||= []).push(q);
export const AREA = BY, SITE = Object.fromEntries(SITES.map((q) => [q[0], q]));
/** One side only: a metro line, a flyover or the sea is on the other. */
const ONE = { mg: 1, indira: 1, white: 1, ulsoor: 1, bell: 1, tech: 1, mlr: 1, udu: 1, mur: 1, gok: 1, kar: 1, yel: 1, mad: 1, ckm: 1, jog: 1, nandi: 1, shi: 1, skl: 1, mysuru: 1 };
/** How far the front of a landmark stands from the middle of the road. The others start 9.6 m out. */
const FROM = { mg: 10.4, church: 8.6, market: 8.4, indira: 10.4, ulsoor: 10.4, park: 11.5, lalbagh: 11.5, white: 13, bell: 13, banner: 11, mlr: 10.6, udu: 10.6, mur: 10.6, gok: 10.6, kar: 10.6 };
/** Blocks that an older landmark already uses: [side, first, last]. */
const TAKEN = { park: [[1, 4, 7]], lalbagh: [[-1, 3, 4], [1, 6, 6]], majestic: [[-1, 3, 6]], market: [[1, 3, 4]], basava: [[-1, 6, 7]], malles: [[-1, 4, 5]], ulsoor: [[-1, 3, 5]], hampi: [], kush: [[1, 3, 4]], kol: [[-1, 3, 4]], bad: [[-1, 3, 5]], vij: [[-1, 3, 5], [1, 6, 8]], klb: [[-1, 3, 5]], bid: [[-1, 3, 5]], hub: [[1, 3, 5]], dwd: [[-1, 3, 5]], bel: [[-1, 3, 5]], mad: [[1, 4, 6]], raja: [[1, 5, 6]], jaya: [[1, 3, 4]], yesh: [[1, 3, 4], [1, 7, 8]], white: [[1, 3, 5]], ckm: [], udu: [[1, 3, 4]] };
const GAP = 34, LEAD = 13;   // open ground before each one, so that it is seen in time
const WEST = ['a_utility', 'a_mayo', 'a_trinity'];   // MG Road after the stadium, from Cubbon Park towards Trinity Circle
const OPEN = new Set(['park', 'lalbagh', 'banner', 'hampi', 'bad']);
/** from: where to start in the list of this area. Returns the places, in order along the street. */
export function planSights(g, from = 0) {
  const L = BY[g.zone]?.filter((q) => q[0] !== 'stadium'); g.keep = []; if (!L || g.plain) return 0; const out = [], b1 = g.L - 62, dip = g.P?.ramp?.k < 0 ? g.P.ramp : null; const road = g.P?.ramp?.stad; if (road) L.sort((a, b) => WEST.indexOf(a[0]) - WEST.indexOf(b[0])); let s = road ? 294 : g.first ? 66 : 64, k = road ? 0 : from, sd = ONE[g.zone] || ((g.ix + from) % 2 ? 1 : -1), miss = 0;
  while (s < b1 && miss < L.length + 2 && out.length < Math.min(4, L.length)) {
    const q = L[k % L.length], [x0, x1, y0, y1] = q[4], w = x1 - x0 + 2, sides = q[0] === 'a_kaup' ? [-1] : ONE[g.zone] ? [ONE[g.zone]] : [sd, -sd]; let put = false;
    for (let a = Math.ceil(s); a + w < b1 && a < s + 190 && !put; a += 4) for (const d of sides) { if (dip && a < dip.e && a + w > dip.s) continue; let ok = true; for (let i = Math.floor((a - 4) / 20); i <= Math.floor((a + w + 4) / 20) && ok; i++) if ((stretch(g, i) || 'beach') !== 'beach' || (TAKEN[g.zone] || []).some(([e, p, r]) => e === d && i >= p && i <= r)) ok = false; if (!ok) continue;
      const x = (d < 0 && ONE[g.zone] ? 14 : FROM[g.zone] || 9.6) - Math.min(0, y0); out.push({ n: q[0], sd: d, x: d * x, s: a + 1 - (d > 0 ? x0 : -x1), a, b: a + w, l: OPEN.has(g.zone) ? 0 : Math.min(LEAD, a - (g.first ? 50 : 58)), in: x + Math.min(0, y0) - .5, out: x + y1 + 1 }); s = a + w + GAP; sd = -d; put = true; break; }
    k++; if (!put) miss++; }
  g.keep = out; return k - from;
}
/** Is a thing of this radius standing on ground that belongs to a landmark? */
export const onSite = (g, x, s, r) => { for (const q of g.keep) if (x * q.sd > 0 && Math.abs(x) + r > q.in && Math.abs(x) - r < q.out && s + r > q.a && s - r < q.b) return q; return null; };
