/** Routes between any two places, along the real roads. Used by Journeys, by the story and by the maps. */
import { ROADNET, ZONES, KM, HOME, GATEWAY } from './areas.js';
/** Road distances that are not simply the difference between two distances to Bengaluru. */
const FAR = { 'hos,hub': 145, 'kus,vij': 140, 'jev,vij': 122, 'bad,hub': 105, 'bad,bel': 145, 'chi,smg': 107, 'smg,udu': 147, 'has,mysuru': 118, 'jog,mur': 87, 'mad,mlr': 137, 'bad,vij': 125, 'gok,kar': 60, 'kol,nandi': 75, 'ckm,smg': 95 };
export const kmOf = (a, b) => FAR[[a, b].sort().join()] ?? (HOME.includes(a) || HOME.includes(b) ? (KM[a] || KM[b] || 6) : Math.max(8, Math.abs(KM[a] - KM[b])));
/** The shortest way by road. 'blr' stands for the edge of Bengaluru nearest to the other end. */
export function path(a, b) {
  if (a === b) return [a]; const D = {}, P = {}, open = new Set(); const put = (z, d, p) => { if (d < (D[z] ?? 1e9)) { D[z] = d; P[z] = p; open.add(z); } }; const END = ['market', 'malles', 'hebbal', 'indira'], goal = (z) => b === 'blr' ? END.includes(z) : z === b;
  if (a === 'blr') END.forEach((z) => put(z, 0, null)); else put(a, 0, null);
  while (open.size) { let z = null; for (const k of open) if (z === null || D[k] < D[z]) z = k; open.delete(z); if (goal(z)) { const R = []; for (let k = z; k; k = P[k]) R.unshift(k); return R; } for (const k of ROADNET[z] || []) put(k, D[z] + kmOf(z, k), z); } return null;
}
/** Join the stops of a journey: the whole route, the distance at each place, and where each stop sits on it. */
export function join(stops) {
  let R = [], at = [0]; for (let i = 1; i < stops.length; i++) { const from = R.length ? R[R.length - 1] : stops[0], p = path(from, stops[i]); if (!p) return null; R = R.length ? [...R, ...p.slice(1)] : p; at.push(R.length - 1); } if (R.length < 2) return null;
  const km = [0]; for (let i = 1; i < R.length; i++) km.push(km[i - 1] + kmOf(R[i - 1], R[i])); return { route: R, km, at, total: km[km.length - 1], dest: R[R.length - 1] };
}
/** A route given place by place, as the story does. */
export function along(R) { const km = [0]; for (let i = 1; i < R.length; i++) km.push(km[i - 1] + kmOf(R[i - 1], R[i])); return { route: R, km, at: [0, R.length - 1], total: km[km.length - 1], dest: R[R.length - 1] }; }
export const minsFor = (km) => Math.min(10, 1.3 + .0054 * km);
export const payFor = (km) => Math.round((km * .7 + 60) / 10) * 10;
const ROOM = { smg: 13, srp: 13, kolh: 13, hub: 16, udu: 15, mur: 15, gok: 14, kar: 17, bel: 14, kia: 13, ecity: 12 };
/** Length of each leg in 20 m blocks: half shared out equally, half by real distance. */
export function legsFor(C, mins = minsFor(C.total)) {
  const n = C.route.length, want = mins * 60 * (14.2 + .55 * mins) / 20 - n * 1.5, d = C.route.map((z, i) => i ? C.km[i] - C.km[i - 1] : C.km[1] * .4), sum = d.reduce((a, b) => a + b, 0);
  return C.route.map((z, i) => Math.max(ROOM[z] || (i === n - 1 ? 12 : i ? 9 : 8), Math.round(want * (.45 / n + .55 * d[i] / sum))));
}
/** Where the real roads bend: the towns between two dots on the map. */
export const BENDS = {
  'chi,tum': [[13.74, 76.9], [13.94, 76.62]], 'has,nel': [[13.02, 77.03], [12.9, 76.39]], 'smg,tum': [[13.26, 76.48], [13.31, 76.26], [13.55, 76.01], [13.85, 75.7]], 'chi,hos': [[14.55, 76.35], [14.9, 76.39]], 'dav,hub': [[14.62, 75.63], [14.79, 75.4]], 'hub,kolh': [[15.57, 75.37], [15.72, 75.38], [16.01, 75.55]], 'bel,dwd': [[15.6, 74.79]],
  'hos,hub': [[15.35, 76.15], [15.43, 75.63]], 'kus,vij': [[15.96, 76.13], [16.06, 76.05], [16.36, 75.92]], 'jev,vij': [[16.92, 76.23]], 'jev,kus': [[16.16, 76.52], [16.52, 76.76]], 'bad,hub': [[15.72, 75.42]], 'bad,bel': [[15.95, 75.3], [15.78, 74.95]], 'bad,kus': [[15.88, 75.93]], 'bad,vij': [[16.18, 75.7]],
  'mlr,shi': [[12.84, 75.25], [12.88, 75.02]], 'mad,mlr': [[12.56, 75.39], [12.76, 75.2], [12.87, 74.9]], 'hub,yel': [[15.18, 74.97]], 'kar,yel': [[14.7, 74.36]], 'gok,yel': [[14.72, 74.42]], 'gok,mur': [[14.28, 74.44], [14.43, 74.42]], 'mur,udu': [[13.63, 74.69], [13.98, 74.56]], 'jog,mur': [[14.28, 74.5]], 'jog,smg': [[14.17, 75.03]], 'smg,udu': [[13.69, 75.24], [13.5, 75.09]], 'chi,smg': [[14.04, 76.18]], 'ckm,smg': [[13.55, 75.82]], 'has,mysuru': [[12.44, 76.38], [12.78, 76.24]], 'kol,nandi': [[13.4, 78.06], [13.43, 77.76]], 'dvh,hebbal': [], 'klb,hum': [[17.58, 77.05]], 'bid,hum': [[17.85, 77.3]], 'kush,mysuru': [[12.3, 76.3]], 'has,skl': [], 'gok,kar': [[14.67, 74.3]],
};
void ZONES; void GATEWAY;
