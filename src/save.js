const KEY = 'namma-bot-run-1';
const DEF = { coins: 0, tokens: 0, best: 0, bestDist: 0, runs: 0, who: 'kavya', skin: { kavya: 0, kiran: 0 }, owned: { kavya: [0], kiran: [0] }, level: 1, missions: null, ach: {}, stats: {}, set: { q: 'auto', music: .7, sfx: .9, shake: true, film: 'short' }, seen: false };
export const save = structuredClone(DEF);
try { const r = JSON.parse(localStorage.getItem(KEY) || 'null'); if (r) { Object.assign(save, r); save.set = { ...DEF.set, ...r.set }; if (r.set?.intro === false && !r.set.film) save.set.film = 'off'; } } catch { /* private mode: play without saving */ }
export function store() { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* ignore */ } }

// key = stat counted during a run (or best single value for "one" missions)
const T = [
  ['coins', 'Collect {n} Gold Coins', [60, 120, 220, 400]], ['dist', 'Run {n} metres', [800, 2000, 4000, 7000]], ['food', 'Collect {n} Hot Dosas, Idlis or Vadas', [4, 8, 14, 24]], ['battery', 'Pick up {n} Battery Cells', [3, 7, 12, 20]], ['grind', 'Grind {n} Rails', [2, 5, 9, 15]], ['wall', 'Wall-run along {n} Hoardings', [1, 3, 6, 10]], ['turns', 'Take {n} Sharp Turns', [2, 5, 9, 14]], ['jumps', 'Jump {n} times', [20, 45, 80, 140]], ['slides', 'Slide {n} times', [12, 30, 55, 90]], ['tokens', 'Collect {n} Metro Tokens', [15, 40, 80, 150]], ['coffee', 'Grab {n} Filter Coffees', [1, 3, 5, 8]], ['auto', 'Ride {n} Autos', [1, 2, 4, 7]], ['smash', 'Send {n} obstacles flying', [5, 15, 30, 60]], ['sprint', 'Fire the Steam Turbo {n} times', [1, 3, 6, 10]], ['near', 'Pull off {n} Close Shaves', [3, 8, 16, 30]], ['fly', 'Use {n} Jetpacks', [1, 2, 4, 6]],
  ['oneDist', 'Run {n} m in a single run', [600, 1200, 2200, 4000], 1], ['oneCoins', 'Collect {n} Gold Coins in a single run', [50, 110, 200, 350], 1], ['clean', 'Run {n} m without stumbling', [400, 800, 1400, 2200], 1], ['gates', 'Slide under {n} Closing Gates', [1, 2, 4, 7]],
];
/** Mission text, with the plural dropped when the target is one. */
const say = (m) => { let t = T[m.i][1].replace('{n}', m.n.toLocaleString('en-IN')); if (m.n === 1) t = t.replace('1 times', 'once').replace(/(1 (?:\w+ )?\w+?)s\b/, '$1'); return t; };
const mk = (i, lv) => ({ i, n: T[i][2][Math.min(3, lv)], v: 0 });
export function missions() { if (!save.missions) { save.missions = [mk(0, 0), mk(16, 0), mk(6, 0)]; store(); } return save.missions.map((m) => ({ ...m, text: say(m), done: m.v >= m.n })); }
export function missionStat(k, v, one) { missions(); let hit = null; for (const m of save.missions) if (T[m.i][0] === k && m.v < m.n) { m.v = one ? Math.max(m.v, Math.floor(v)) : m.v + v; if (m.v >= m.n) { m.v = m.n; hit = say(m); } } return hit; }
/** After a run: replace finished missions; all three done raises the score multiplier. */
export function settleMissions() { const d = save.missions.filter((m) => m.v >= m.n).length; if (!d) return 0; save.mdone = (save.mdone || 0) + d; const lv = Math.floor((save.level - 1) / 2); const used = new Set(save.missions.map((m) => m.i)); save.missions = save.missions.map((m) => { if (m.v < m.n) return m; let i; do i = Math.floor(Math.random() * T.length); while (used.has(i)); used.add(i); return mk(i, lv); }); const nl = 1 + Math.floor(save.mdone / 3); if (nl > save.level) { save.level = Math.min(30, nl); } store(); return d; }
export const ACH = [
  ['first', 'Namaskara!', 'Finish your first run'], ['all5', 'Bengaluru Darshana', 'Visit eight Bengaluru areas in one run'],
  ['state', 'Karnataka Yatra', 'Run all the way to Mysuru, Hampi or Mangaluru'],
  ['day2', 'Full Day Shift', 'Last 24 hours of game time in one run'], ['k1', 'Morning Walker', 'Run 1,000 m in one run'], ['k3', '10K Hopeful', 'Run 3,000 m in one run'], ['k6', 'Outer Ring Road Survivor', 'Run 6,000 m in one run'], ['c200', 'Golden Touch', 'Collect 200 Gold Coins in one run'], ['grind5', 'Rail Yatri', 'Grind 5 Rails in one run'], ['wall3', 'Hoarding Hero', 'Wall-run 3 times in one run'], ['coffee3', 'By-Two? By-Three!', 'Grab 3 Filter Coffees in one run'], ['rain', 'Malegaala Magic', 'Run 500 m in the rain'], ['stars', 'Five-Star Host', 'Give Dabba five stars'], ['skin', 'New Look', 'Unlock an outfit'], ['clean1', 'No Stumble, No Problem', 'Run 1,000 m without stumbling'], ['near10', 'Swalpa Adjust Maadi', 'Pull off 10 Close Shaves in one run'],
  ['gate', 'Mind the Gate', 'Slide under a closing gate'], ['cancel', 'Order Cancelled', 'Win Beat the Clock'], ['shift', 'Day Shift', 'Win the one-day Day Challenge'], ['long', 'Long Weekend', 'Last three days in the Day Challenge'], ['week', 'All Week Long', 'Last seven days in the Day Challenge'],
];
export function achieve(id) { if (save.ach[id]) return null; save.ach[id] = Date.now(); store(); return ACH.find((a) => a[0] === id); }
