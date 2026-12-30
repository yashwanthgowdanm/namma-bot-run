const KEY = 'namma-bot-run-1';
const DEF = { tour: ['hampi', 'vij', 'kol', 'hub'], tours: {}, chap: 0, chaps: {}, duo: { k: 'race', a: 'kavya', b: 'kiran' }, jobs: {}, job: 'med', pose: 'victory', poses: { victory: 1 }, drill: 'mix', pace: 'slow', drills: {}, coins: 0, tokens: 0, best: 0, bestDist: 0, runs: 0, who: 'kavya', skin: { kavya: 0, kiran: 0, tagadu: 0, gatti: 0 }, owned: { kavya: [0], kiran: [0], tagadu: [0], gatti: [0] }, got: { kavya: 1, kiran: 1, tagadu: 1 }, level: 1, missions: null, ach: {}, stats: {}, set: { q: 'auto', music: .7, sfx: .9, shake: true, film: 'short', look: 'future', diff: 'normal', ghost: true, tune: 'mix', live: true }, seen: false, from: 'mg', reached: { mg: 1 }, stamps: {}, sights: {}, trips: {}, home: {}, dest: 'mysuru', times: {}, daily: null, hwy: 'ram', bestK: 0, bestKD: 0, bestC: 0, bestCD: 0, bestD: 0, bestDD: 0, bestJ: 0, bestJD: 0, jamAt: 'silk', up: {}, tips: {}, ends: {}, dabba: 0, ownedD: [0], otp: null, stepped: 1, cards: 1, last: {}, jamG: {}, calm: 0 };
/** Difficulty: speed, how close together things come, a head start on trickier roads, extra time on the clock, and what points are worth. */
export const DIFF = { easy: { n: 'Easy', v: .94, rows: .92, lv: -.3, time: 1.3, pts: .8 }, normal: { n: 'Normal', v: 1.04, rows: 1.1, lv: .12, time: 1.15, pts: 1 }, hard: { n: 'Hard', v: 1.12, rows: 1.2, lv: .7, time: 1.12, pts: 1.3 }, expert: { n: 'Expert', v: 1.2, rows: 1.3, lv: 1.3, time: 1.1, pts: 1.6 } };
export const diff = () => { if (save.mode === 'daily' || save.mode === 'race') return DIFF.normal; const d = DIFF[save.set.diff] || DIFF.normal; if (['practice', 'duo', 'dabba'].includes(save.mode)) return d; const n = levels(); return n ? { ...d, v: d.v * (1 + .0011 * n), rows: d.rows * (1 + .0016 * n), lv: d.lv + .012 * n, pts: +(d.pts * (1 + .006 * n)).toFixed(2) } : d; };
/** Daily Run: everyone gets the same road on the same date. */
/** Winning poses: name, price, and the moment (seconds in) that makes the best picture. */
export const POSES = { victory: ['Fist in the Air', 0, .65], namaste: ['Namaste', 100, .75], p_star: ['Star Jump', 150, 1.4], p_salute: ['Salute', 200, 1], p_six: ['It\'s a Six!', 250, 1], p_strong: ['Strong Arms', 300, .75], p_bow: ['Take a Bow', 300, .95], p_cross: ['Cool Turn', 400, 1.5], p_hero: ['Hero Landing', 600, 1.6] };
export const pose = () => save.poses[save.pose] ? save.pose : 'victory';
/** Practice: what comes down the road, and how fast. */
export const DRILLS = { mix: 'Everything', jump: 'Jumps', slide: 'Slides', lane: 'Traffic', rail: 'Rails and Walls', turn: 'Turns' }, PACE = { slow: ['Slow', 10.5], normal: ['Normal', 14.5], fast: ['Fast', 20] };
export const dayKey = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
export const hash = (...k) => { let h = 2166136261; for (const c of k.join('|')) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 13; h = Math.imul(h, 1540483477); h ^= h >>> 15; return (h >>> 0) % 2147483645 + 1; };
/** Streak shown today: it breaks after a day without a Daily Run. */
export const streak = () => { const y = new Date(); y.setDate(y.getDate() - 1); const d = save.daily; return d && [dayKey(), dayKey(y)].includes(d.last) ? d.streak : 0; };
/** Beat the Clock runs either stay in the city for two minutes or go to one destination before time runs out. */
export const onTrip = () => save.mode === 'clock' && save.dest !== 'city';
/** A Journey or a story chapter: a fixed route planned from its stops. */
export const onCourse = () => save.mode === 'tour' || save.mode === 'story';
/** Workshop: name, starting value, gain per level, what it says. Five levels each. */
export const UPS = { magnet: ['Coin Magnet', 11, 2.5, (v) => `${v} seconds`], shield: ['Shield', 22, 3, (v, l) => `${v} seconds, ${l > 8 ? 'takes 5 hits' : l > 6 ? 'takes 4 hits' : l > 4 ? 'takes 3 hits' : l > 2 ? 'takes 2 hits' : 'takes 1 hit'}`], fly: ['Jetpack', 8, 1.2, (v) => `${v} seconds`], double: ['Double Score', 13, 3, (v) => `${v} seconds`], coffee: ['Coffee Boost', 5, .8, (v) => `${v} seconds`], auto: ['Auto Ride', 8, 1.4, (v) => `${v} seconds`], sprint: ['Steam Turbo', 6, .9, (v) => `${v} seconds`], battery: ['Bigger Battery', 100, 10, (v) => (v === 100 ? 'normal size' : `${v - 100}% bigger`)] };
/** The four runners, and the one thing each does better than the others: name, starting value, gain per level, what it says. Upgraded in the Workshop like the power-ups. */
export const WHO = {
  kavya: { n: 'Kavya', price: 0, k: 's_reach', s: ['Coin Reach', 1.3, .26, (v) => `Pulls in coins up to ${v} m away`, 'Pulls in nearby coins', (v) => `${v} m away`] },
  kiran: { n: 'Kiran', price: 0, k: 's_combo', s: ['Long Combo', 8.5, 1.1, (v) => `Combos last ${v} seconds, not 7`, 'Keeps a combo alive for longer', (v) => `${v} seconds`] },
  tagadu: { n: 'Buguri', price: 0, k: 's_wind', s: ['Wind-Up Key', 80, -8, (v) => `Adds 30% when the battery is low, once every ${v} seconds`, 'Adds 30% when the battery is low', (v) => `once every ${v} seconds`] },
  gatti: { n: 'Bhadra', price: 1000, k: 's_arms', s: ['Strong Arms', 65, -7, (v) => `Pushes one obstacle aside, once every ${v} seconds`, 'Pushes one obstacle aside', (v) => `once every ${v} seconds`] },
};
export const STR = Object.fromEntries(Object.values(WHO).map((w) => [w.k, w.s]));
/** A runner's strength in this run. In the Daily Run everyone's stays at its starting level, so the day's road is the same test for all. */
export const strength = (who) => WHO[who].s[1] + WHO[who].s[2] * grow(save.mode === 'daily' || save.mode === 'race' ? 0 : save.up[WHO[who].k] || 0);
/** A stronger robot meets a busier city: all Workshop levels together raise the speed, the traffic and the points. */
export const levels = () => Object.values(save.up || {}).reduce((a, n) => a + n, 0);
/** Ten levels. The first five are the big steps; the next five add a little more than half as much each. */
export const COST = [100, 200, 400, 700, 1100, 1600, 2200, 2900, 3700, 4600], TOP = COST.length;
const grow = (l) => Math.min(l, 5) + Math.max(0, l - 5) * .55;
export const worth = (k, l = save.up[k] || 0, u = UPS[k] || STR[k]) => +(u[1] + u[2] * grow(l)).toFixed(k === 's_reach' ? 2 : 1);
const CITY = ['mg', 'church', 'park', 'market', 'majestic', 'malles', 'basava', 'lalbagh', 'koram', 'indira', 'silk', 'tech', 'metro', 'hebbal', 'kia', 'white', 'yesh', 'jaya', 'ecity', 'hsr', 'banner', 'ulsoor', 'raja', 'bell', 'jp'];
export const save = structuredClone(DEF);
try { const r = JSON.parse(localStorage.getItem(KEY) || 'null'); if (r) { Object.assign(save, r); if ((r.stepped === undefined && r.runs > 0) || (!r.cards && r.runs > 12)) save.all = 1; save.cards = 1; if (r.mode === 'practice') save.mode = r.prac || 'endless'; if (r.mode === 'day') save.mode = 'endless'; save.prac = 0; save.last = { ...r.last }; save.jamG = { ...r.jamG }; save.set = { ...DEF.set, ...r.set }; save.up = { ...r.up }; save.poses = { ...r.poses, victory: 1 }; save.drills = { ...r.drills }; save.jobs = { ...r.jobs }; save.duo = { ...DEF.duo, ...r.duo }; for (const k of ['skin', 'owned', 'got']) save[k] = { ...DEF[k], ...r[k] }; if (!save.got[save.who]) save.who = 'kavya'; save.reached = { mg: 1, ...r.reached }; if (r.set?.diff === undefined) { if (r.mode === 'clock') save.dest = 'city'; if (r.mode === 'trip') save.mode = 'clock'; } for (const k of ['stamps', 'trips', 'home', 'times']) save[k] = { ...r[k] }; if (r.hwy === undefined) { if (r.trip) save.hwy = r.trip; if (['mysuru', 'hampi', 'mlr', 'hub', 'bel', 'vij', 'kar', 'udu', 'mur', 'gok', 'dwd'].some((k) => r.reached?.[k])) save.open = 1; for (const k in r.reached) if (!CITY.includes(k)) save.stamps[k] = 1; } save.ends = { ...r.ends }; save.tips = r.tips || ((r.runs || 0) > 4 ? { battery: 1, food: 1, pit: 1, wall: 1, magnet: 1, shield: 1, double: 1, coffee: 1, autokey: 1, jetpack: 1 } : {}); if (r.set?.intro === false && !r.set.film) save.set.film = 'off'; } } catch { /* private mode: play without saving */ }
/** One half of a split screen plays with a copy: nothing it does reaches the player's own progress. */
export const PANE = /[?&]duo=\w+&p=/.test(location.search);
export function store() { if (PANE) return; try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* ignore */ } }

// key = stat counted during a run (or best single value for "one" missions)
const T = [
  ['coins', 'Collect {n} Gold Coins', [60, 120, 220, 400]], ['dist', 'Run {n} metres', [800, 2000, 4000, 7000]], ['food', 'Collect {n} Hot Dosas, Idlis or Vadas', [4, 8, 14, 24]], ['battery', 'Pick up {n} Battery Cells', [3, 7, 12, 20]], ['grind', 'Grind {n} Rails', [2, 5, 9, 15]], ['wall', 'Wall-run along {n} Hoardings', [1, 3, 6, 10]], ['turns', 'Take {n} Sharp Turns', [2, 5, 9, 14]], ['jumps', 'Jump {n} times', [20, 45, 80, 140]], ['slides', 'Slide {n} times', [12, 30, 55, 90]], ['tokens', 'Collect {n} Metro Tokens', [15, 40, 80, 150]], ['coffee', 'Grab {n} Filter Coffees', [1, 3, 5, 8]], ['auto', 'Ride {n} Autos', [1, 2, 4, 7]], ['smash', 'Send {n} obstacles flying', [5, 15, 30, 60]], ['sprint', 'Fire the Steam Turbo {n} times', [1, 3, 6, 10]], ['near', 'Pull off {n} Close Shaves', [3, 8, 16, 30]], ['fly', 'Use {n} Jetpacks', [1, 2, 4, 6]],
  ['oneDist', 'Run {n} m in a single run', [600, 1200, 2200, 4000], 1], ['oneCoins', 'Collect {n} Gold Coins in a single run', [50, 110, 200, 350], 1], ['clean', 'Run {n} m without stumbling', [400, 800, 1400, 2200], 1], ['gates', 'Slide under {n} Closing Gates', [1, 2, 4, 7]], ['tricks', 'Land {n} Tricks in the Air', [3, 8, 16, 30]],
];
/** Mission text, with the plural dropped when the target is one. */
const say = (m) => { let t = T[m.i][1].replace('{n}', m.n.toLocaleString('en-IN')); if (m.n === 1) t = t.replace('1 times', 'once').replace(/(1 (?:\w+ )?\w+?)s\b/, '$1'); return t; };
const mk = (i, lv) => ({ i, n: T[i][2][Math.min(3, lv)], v: 0 });
export function missions() { if (!save.missions) { save.missions = [mk(0, 0), mk(16, 0), mk(6, 0)]; store(); } return save.missions.map((m) => ({ ...m, text: say(m), done: m.v >= m.n })); }
export function missionStat(k, v, one) { missions(); let hit = null; for (const m of save.missions) if (T[m.i][0] === k && m.v < m.n) { m.v = one ? Math.max(m.v, Math.floor(v)) : m.v + v; if (m.v >= m.n) { m.v = m.n; hit = say(m); } } return hit; }
/** After a run: replace finished missions; all three done raises the score multiplier. */
export function settleMissions() { missions(); const d = save.missions.filter((m) => m.v >= m.n).length; if (!d) return 0; save.mdone = (save.mdone || 0) + d; const lv = Math.floor((save.level - 1) / 2); const used = new Set(save.missions.map((m) => m.i)); save.missions = save.missions.map((m) => { if (m.v < m.n) return m; let i; do i = Math.floor(Math.random() * T.length); while (used.has(i)); used.add(i); return mk(i, lv); }); const nl = 1 + Math.floor(save.mdone / 3); if (nl > save.level) { save.level = Math.min(30, nl); } store(); return d; }
export const ACH = [
  ['story', 'The Last Delivery', 'Finish the story'], ['ride', 'Two Wheels or None', 'Ride an electric cycle or a hoverboard'], ['gully', 'Local Knowledge', 'Take a side street'],
  ['first', 'Namaskara!', 'Finish your first run'], ['all5', 'Bengaluru Darshana', 'Visit eight Bengaluru areas in one run'],
  ['pass', 'Full Passport', 'Collect every passport stamp outside Bengaluru'],
  ['state', 'Karnataka Yatra', 'Reach any far city or the coast'],
  ['day2', 'Full Day Shift', 'Last 24 hours of game time in one run'], ['k1', 'Morning Walker', 'Run 1,000 m in one run'], ['k3', '10K Hopeful', 'Run 3,000 m in one run'], ['k6', 'Outer Ring Road Survivor', 'Run 6,000 m in one run'], ['c200', 'Golden Touch', 'Collect 200 Gold Coins in one run'], ['grind5', 'Rail Yatri', 'Grind 5 Rails in one run'], ['wall3', 'Hoarding Hero', 'Wall-run 3 times in one run'], ['coffee3', 'By-Two? By-Three!', 'Grab 3 Filter Coffees in one run'], ['rain', 'Malegaala Magic', 'Run 500 m in the rain'], ['otp', 'The Right Number', 'Guess the four-digit OTP'], ['six', 'Safe Hands', 'Catch a big hit in the cricket stadium'], ['roof', 'Roof Runner', 'Run along the top of a metro train'], ['ticket', 'Window Seat', 'Start a run with a ticket'], ['shop', 'Fully Tuned', 'Take one workshop upgrade to level 5'], ['skin', 'New Look', 'Unlock an outfit'], ['clean1', 'No Stumble, No Problem', 'Run 1,000 m without stumbling'], ['near10', 'Swalpa Adjust Maadi', 'Pull off 10 Close Shaves in one run'],
  ['boss', 'Not Today, Dabba', 'Get through one of Dabba\'s big chases'], ['daily7', 'Seven in a Row', 'Finish the Daily Run seven days running'],
  ['tricks', 'Air Show', 'Land 10 tricks in one run'], ['rescue', 'Handle with Care', 'Finish a rescue with three stars'],
  ['gate', 'Mind the Gate', 'Slide under a closing gate'], ['cancel', 'Order Cancelled', 'Finish a Road Trip in time'], ['shift', 'Day Shift', 'Last one day in the Day Challenge'], ['long', 'Long Weekend', 'Last three days in the Day Challenge'], ['week', 'All Week Long', 'Last seven days in the Day Challenge'],
  ['jam', 'Local Legend', 'Finish all fifteen goals in Bengaluru Traffic'],
];
export function achieve(id) { if (save.ach[id]) return null; save.ach[id] = Date.now(); store(); return ACH.find((a) => a[0] === id); }

/** The secret OTP. One guess after each run; colours show how close it was, so it can be worked out in a few runs. */
export function otp() { if (!save.otp) { save.otp = { code: String(Math.floor(Math.random() * 10000)).padStart(4, '0'), tries: [], won: 0 }; store(); } return save.otp; }
export function guessOtp(g) { const o = otp(), c = [...o.code], r = Array(4).fill(0); [...g].forEach((d, i) => { if (d === c[i]) { r[i] = 2; c[i] = null; } }); [...g].forEach((d, i) => { if (!r[i]) { const k = c.indexOf(d); if (k >= 0) { r[i] = 1; c[k] = null; } } }); const ok = r.every((x) => x === 2); o.tries.push([g, r.join('')]); if (ok) { save.coins += 1000; save.otp = { code: String(Math.floor(Math.random() * 10000)).padStart(4, '0'), tries: [], won: o.won + 1 }; } else if (o.tries.length > 12) o.tries.shift(); store(); return { ok, r }; }
