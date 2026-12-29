/** Race a friend without any server: the link itself carries the road, the score and the ghost. Everything in a link is checked, because anyone can write one. */
import { save, store, WHO } from './save.js';
import { HOME } from './areas.js';
import { putGhost } from './ghost.js';
const b64 = (a) => { let s = ''; for (let i = 0; i < a.length; i += 4000) s += String.fromCharCode(...a.subarray(i, i + 4000)); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }, un64 = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), (c) => c.charCodeAt(0));
const pipe = async (a, S) => new Uint8Array(await new Response(new Blob([a]).stream().pipeThrough(S)).arrayBuffer());
/** Letters, digits and spaces of any language, twelve at most. */
export const clean = (s) => String(s || '').replace(/[^\p{L}\p{M}\p{N} ]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 12);
export const PLACES = HOME.filter((z) => z !== 'metro' && z !== 'kia');
export const newSeed = () => 1 + Math.floor(Math.random() * 2e9);
/** ghost bytes: metres since the last sample, place across the road, height, move; five times a second. The link keeps every second one, at most four minutes. */
function thin(a) { const n = Math.min(600, Math.floor(a.length / 8)), o = new Uint8Array(n * 4); let p = [0, 0, 0]; for (let i = 0; i < n; i++) { const j = i * 8, d = Math.min(255, a[j] + a[j + 4]), q = [d, a[j + 1], a[j + 2]]; for (let c = 0; c < 3; c++) o[c * n + i] = q[c] - p[c]; o[3 * n + i] = a[j + 3]; p = q; } return o; }
function thick(o) { const n = o.length >> 2, a = new Uint8Array(n * 8); let p = [0, 0, 0]; for (let i = 0; i < n; i++) { const q = [0, 1, 2].map((c) => (p[c] + o[c * n + i]) & 255), j = i * 8, h = q[0] >> 1; a[j] = h; a[j + 4] = q[0] - h; a[j + 1] = a[j + 5] = q[1]; a[j + 2] = a[j + 6] = q[2]; a[j + 3] = a[j + 7] = o[3 * n + i]; p = q; } return a; }
/** Make a link: r = { seed, z, who, s (score), m (metres), a (ghost, base 64) }. */
export async function link(r) { const g = thin(un64(r.a)), head = [1, r.seed, r.z, r.who, r.s, r.m, clean(save.name) || 'A friend'].map(encodeURIComponent).join('~'); let z = 0, d = g; try { d = await pipe(g, new CompressionStream('deflate-raw')); z = 1; } catch { /* sent as it is */ } return `${location.origin}${location.pathname}#race=${head}~${z}~${b64(d)}`; }
/** Read a link, or any text that has one in it. Returns null for anything that is not a proper race. */
export async function read(text) {
  try {
    const m = /#race=([^\s#]{20,9000})/.exec(String(text)); if (!m) return null; const p = m[1].split('~'); if (p.length !== 9 || p[0] !== '1') return null; const [, seed, z, who, s, dist, name] = p.map(decodeURIComponent), int = (v, hi) => { const n = Math.floor(Number(v)); return n >= 0 && n <= hi ? n : NaN; };
    const R = { seed: int(seed, 2e9 + 1), z, who, s: int(s, 9e7), m: int(dist, 2e5), name: clean(name) || 'A friend' }; if (![R.seed, R.s, R.m].every(Number.isFinite) || !R.seed || !PLACES.includes(z) || !Object.hasOwn(WHO, who)) return null;
    let g = un64(p[8]); if (g.length > 6000) return null; if (p[7] === '1') g = await pipe(g, new DecompressionStream('deflate-raw')); if (g.length < 40 || g.length > 2400 || g.length % 4) return null; const a = thick(g); R.a = btoa(String.fromCharCode(...a)); return R;
  } catch { return null; }
}
/** Keep the friend's run as the ghost of the race mode. */
export function accept(r) { save.race = { seed: r.seed, z: r.z, name: r.name, s: r.s, m: r.m, who: r.who }; save.mode = 'race'; store(); putGhost('race', { a: r.a, s: r.s, t: 0, who: r.who, done: 0, day: 'race' + r.seed }); }
/** Results against each friend stay on this device. */
export function note(name, won) { const P = save.pals ||= {}, q = P[name] ||= [0, 0]; q[won ? 0 : 1]++; const k = Object.keys(P); if (k.length > 30) delete P[k[0]]; store(); }
