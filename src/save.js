const KEY = 'namma-bot-run-1';
const DEF = { coins: 0, tokens: 0, best: 0, bestDist: 0, runs: 0, who: 'kavya', skin: { kavya: 0, kiran: 0 }, owned: { kavya: [0], kiran: [0] }, level: 1, missions: null, ach: {}, stats: {}, set: { q: 'auto', music: .7, sfx: .9, shake: true, intro: true }, seen: false };
export const save = structuredClone(DEF);
try { const r = JSON.parse(localStorage.getItem(KEY) || 'null'); if (r) { Object.assign(save, r); save.set = { ...DEF.set, ...r.set }; } } catch { /* private mode: play without saving */ }
export function store() { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* ignore */ } }

// key = stat counted during a run (or best single value for "one" missions)
const T = [
  ['coins', 'Collect {n} gold coins', [60, 120, 220, 400]], ['dist', 'Run {n} metres', [800, 2000, 4000, 7000]], ['food', 'Eat {n} dosas, idlis or vadas', [4, 8, 14, 24]], ['battery', 'Pick up {n} battery cells', [3, 7, 12, 20]], ['grind', 'Grind {n} rails', [2, 5, 9, 15]], ['wall', 'Wall-run {n} hoardings', [1, 3, 6, 10]], ['turns', 'Take {n} sharp turns', [2, 5, 9, 14]], ['jumps', 'Jump {n} times', [20, 45, 80, 140]], ['slides', 'Slide {n} times', [12, 30, 55, 90]], ['tokens', 'Collect {n} metro tokens', [15, 40, 80, 150]], ['coffee', 'Drink {n} filter coffees', [1, 3, 5, 8]], ['auto', 'Ride {n} autos', [1, 2, 4, 7]], ['smash', 'Knock {n} obstacles flying', [5, 15, 30, 60]], ['sprint', 'Use {n} dosa sprints', [1, 3, 6, 10]], ['near', 'Pull off {n} close shaves', [3, 8, 16, 30]], ['fly', 'Use {n} jetpacks', [1, 2, 4, 6]],
  ['oneDist', 'Run {n} m in a single run', [600, 1200, 2200, 4000], 1], ['oneCoins', 'Get {n} coins in a single run', [50, 110, 200, 350], 1], ['clean', 'Run {n} m without stumbling', [400, 800, 1400, 2200], 1],
];
const mk = (i, lv) => ({ i, n: T[i][2][Math.min(3, lv)], v: 0 });
export function missions() { if (!save.missions) { save.missions = [mk(0, 0), mk(16, 0), mk(6, 0)]; store(); } return save.missions.map((m) => ({ ...m, text: T[m.i][1].replace('{n}', m.n.toLocaleString('en-IN')), done: m.v >= m.n })); }
export function missionStat(k, v, one) { missions(); let hit = null; for (const m of save.missions) if (T[m.i][0] === k && m.v < m.n) { m.v = one ? Math.max(m.v, Math.floor(v)) : m.v + v; if (m.v >= m.n) { m.v = m.n; hit = T[m.i][1].replace('{n}', m.n); } } return hit; }
/** After a run: replace finished missions; all three done raises the score multiplier. */
export function settleMissions() { const d = save.missions.filter((m) => m.v >= m.n).length; if (!d) return 0; save.mdone = (save.mdone || 0) + d; const lv = Math.floor((save.level - 1) / 2); const used = new Set(save.missions.map((m) => m.i)); save.missions = save.missions.map((m) => { if (m.v < m.n) return m; let i; do i = Math.floor(Math.random() * T.length); while (used.has(i)); used.add(i); return mk(i, lv); }); const nl = 1 + Math.floor(save.mdone / 3); if (nl > save.level) { save.level = Math.min(30, nl); } store(); return d; }
export const ACH = [
  ['first', 'Namaskara!', 'Finish your first run'], ['all5', 'Bengaluru Darshana', 'Visit all five areas in one run'], ['k1', 'Morning walker', 'Run 1,000 m in one run'], ['k3', 'TCS 10K hopeful', 'Run 3,000 m in one run'], ['k6', 'Outer Ring Road survivor', 'Run 6,000 m in one run'], ['c200', 'Chinna magu', 'Collect 200 coins in one run'], ['grind5', 'Rail yatri', 'Grind 5 rails in one run'], ['wall3', 'Hoarding hero', 'Wall-run 3 times in one run'], ['coffee3', 'By-two? No, by-three', 'Drink 3 filter coffees in one run'], ['rain', 'Malegaala magic', 'Run 500 m in monsoon rain'], ['stars', 'Rating gowdru', 'Give Dabba five stars'], ['skin', 'New look', 'Unlock an outfit'], ['clean1', 'No stumble, no problem', 'Run 1,000 m without stumbling'], ['near10', 'Swalpa adjust', '10 close shaves in one run'],
];
export function achieve(id) { if (save.ach[id]) return null; save.ach[id] = Date.now(); store(); return ACH.find((a) => a[0] === id); }
