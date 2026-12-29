/** Real weather for Bengaluru and the towns, from Open-Meteo.com: free, no key, nothing about the player is sent. Without internet the game makes its own weather. */
const KEY = 'namma-bot-run-sky', HOUR = 3600e3;
/** Where to ask: one point for the city and one for each part of the state. */
const AT = { blr: [12.97, 77.59], mysuru: [12.31, 76.65], coast: [12.97, 74.79], north: [14.8, 74.13], ghat: [13.0, 75.6], kodagu: [12.42, 75.74], jog: [14.23, 74.81], hub: [15.36, 75.12], bel: [15.85, 74.5], hampi: [15.33, 76.46], vij: [16.83, 75.71], bid: [17.91, 77.52], cta: [14.23, 76.4], kol: [13.14, 78.13] }, IDS = Object.keys(AT);
const OF = { ram: 'blr', cha: 'mysuru', man: 'mysuru', mdr: 'mysuru', srp: 'mysuru', mysuru: 'mysuru', nel: 'blr', tum: 'cta', chi: 'cta', hos: 'hampi', hampi: 'hampi', has: 'ghat', skl: 'ghat', shi: 'coast', mlr: 'coast', udu: 'coast', mur: 'north', gok: 'north', kar: 'north', yel: 'hub', dav: 'cta', hub: 'hub', dwd: 'hub', bel: 'bel', kolh: 'vij', vij: 'vij', kush: 'mysuru', mad: 'kodagu', blu: 'ghat', ckm: 'ghat', smg: 'jog', jog: 'jog', kus: 'hampi', bad: 'vij', jev: 'vij', klb: 'bid', hum: 'bid', bid: 'bid', dvh: 'blr', nandi: 'blr', hsk: 'blr', kol: 'kol' };
/** The weather service's codes, in the game's four kinds of sky. */
export const kindOf = (code, cloud) => code >= 51 ? 'rainy' : code >= 45 || code === 3 || cloud > 70 ? 'cloudy' : code <= 1 && cloud < 25 ? 'sunny' : 'clear';
let data = null; try { data = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch { /* ignore */ }
const fresh = () => data && Date.now() - data.t < 3 * HOUR;
let busy = null;
export async function look() {
  if (data && Date.now() - data.t < HOUR || busy || navigator.onLine === false) return busy; const q = `latitude=${IDS.map((k) => AT[k][0])}&longitude=${IDS.map((k) => AT[k][1])}&current=temperature_2m,weather_code,cloud_cover`;
  busy = fetch('https://api.open-meteo.com/v1/forecast?' + q, { signal: AbortSignal.timeout?.(9000), referrerPolicy: 'no-referrer', credentials: 'omit' }).then((r) => r.ok ? r.json() : Promise.reject(r.status)).then((r) => { const at = {}; (Array.isArray(r) ? r : [r]).forEach((x, i) => { const c = x.current; if (c && Number.isFinite(c.weather_code)) at[IDS[i]] = [kindOf(c.weather_code, c.cloud_cover ?? 0), Math.round(c.temperature_2m)]; }); if (at.blr) { data = { t: Date.now(), at }; try { localStorage.setItem(KEY, JSON.stringify(data)); } catch { /* ignore */ } } }).catch(() => { /* the game's own weather carries on */ }).finally(() => { busy = null; }); return busy;
}
/** [kind, degrees] for an area right now, or null when it is not known. */
export const skyAt = (z) => fresh() ? data.at[OF[z] || 'blr'] || data.at.blr : null;
export const setSky = (d) => { data = d; };
