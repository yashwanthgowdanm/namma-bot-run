/** Reasons to come back: a gift every day, three small tasks, a reward for a good week, a place of the month, and sets of landmarks that end in an outfit. Nothing here can be lost by missing a day or two. */
import { save, store, dayKey, hash } from './save.js';
import { SITE } from './sights.js';
/** Seven gifts, one a day, then round again: [coins, tokens]. */
export const GIFTS = [[50, 0], [0, 5], [100, 0], [0, 8], [150, 0], [0, 12], [400, 10]];
const DAY = 864e5, num = (k) => { const [y, m, d] = k.split('-').map(Number); return Math.round(Date.UTC(y, m - 1, d) / DAY); };
const box = () => save.gift || (save.gift = { last: '', n: 0, spare: 1 });
/** How the row of days stands today. The first missed day is forgiven; a spare day comes back with every seventh gift. */
export function giftDay() { const g = box(), t = dayKey(), gap = g.last ? num(t) - num(g.last) : 99; if (g.last && gap <= 0) return { ready: false, n: g.n, spare: g.spare }; const ok = gap === 1 || (gap === 2 && g.spare > 0); return { ready: true, n: ok ? g.n + 1 : 1, spare: gap === 1 ? g.spare : gap === 2 && g.spare > 0 ? 0 : 1, used: gap === 2 && g.spare > 0 && g.n > 0, fresh: !g.last }; }
export function openGift() { const q = giftDay(); if (!q.ready) return null; const g = box(), [c, k] = GIFTS[(q.n - 1) % 7]; g.last = dayKey(); g.n = q.n; g.spare = q.n % 7 === 0 ? 1 : q.spare; g.top = Math.max(g.top || 0, g.n); save.coins += c; save.tokens += k; store(); return { coins: c, tokens: k, n: q.n }; }

/** Three tasks a day, the same for everyone: one easy, one to look out for, one with a little skill. [stat, words, how many] */
const EASY = [['coins', 'Collect {n} Gold Coins', 60], ['dist', 'Run {n} metres', 900], ['jumps', 'Jump {n} times', 15], ['slides', 'Slide {n} times', 10], ['coins', 'Collect {n} Gold Coins', 90], ['dist', 'Run {n} metres', 1200]],
  LOOK = [['food', 'Collect {n} Hot Dosas, Idlis or Vadas', 3], ['battery', 'Pick up {n} Battery Cells', 2], ['turns', 'Take {n} Sharp Turns', 2], ['tokens', 'Collect {n} Metro Tokens', 8], ['food', 'Collect {n} Hot Dosas, Idlis or Vadas', 5]],
  SKILL = [['near', 'Pull off {n} Close Shaves', 2], ['grind', 'Grind {n} Rails', 2], ['tricks', 'Land {n} Tricks in the Air', 3], ['wall', 'Wall-run along {n} Hoardings', 2], ['smash', 'Send {n} obstacles flying', 3], ['near', 'Pull off {n} Close Shaves', 4]];
export const TASKPAY = 40, WEEKPAY = [[3, 150, 0], [5, 500, 15]];
const pickOf = (L, k, d) => L[hash(k, d) % L.length];
export function tasks() { const d = dayKey(); if (save.today?.d !== d) { save.today = { d, t: [pickOf(EASY, 'e', d), pickOf(LOOK, 'l', d), pickOf(SKILL, 's', d)].map((q) => ({ k: q[0], w: q[1], n: q[2], v: 0 })) }; store(); } return save.today.t.map((q) => ({ ...q, text: q.w.replace('{n}', q.n.toLocaleString('en-IN')), done: q.v >= q.n })); }
/** Weeks run from Monday to Sunday by the player's own calendar. */
export const week = () => { const n = num(dayKey()), k = Math.floor((n - 4) / 7); if (save.wk?.k !== k) save.wk = { k, d: [], paid: 0 }; return { ...save.wk, now: (n - 4) - k * 7 }; };
/** Counts what happens in a run. Returns the words of a task that has just been finished. */
export function taskStat(k, v) {
  tasks(); let hit = null, all; for (const q of save.today.t) if (q.k === k && q.v < q.n) { q.v = Math.min(q.n, q.v + v); if (q.v >= q.n) { hit = q.w.replace('{n}', q.n.toLocaleString('en-IN')); save.coins += TASKPAY; } }
  all = hit && save.today.t.every((q) => q.v >= q.n); if (!all) return hit && { hit, pay: 0 }; const w = week(); if (!save.wk.d.includes(w.now)) save.wk.d.push(w.now); let c = 0, t = 0; while (save.wk.paid < WEEKPAY.length && save.wk.d.length >= WEEKPAY[save.wk.paid][0]) { const [, a, b] = WEEKPAY[save.wk.paid++]; c += a; t += b; } save.coins += c; save.tokens += t; store(); return { hit, all: 1, pay: c, tok: t };
}

/** The place of the month and the festival or season it is loved for. fest: how its street is dressed that month. */
export const MONTHS = [['mdr', 'Sankranti', 'The harvest is in: sugar cane, fresh jaggery and storks nesting over the village.', 'sank'], ['hampi', 'Hampi Utsava', 'Music and lights among the ruins.', 'dasara'], ['jaya', 'Pink Trumpet Season', 'The tabebuia trees are in full bloom.', ''], ['malles', 'Ugadi', 'Mango leaves over every door for the new year.', 'ugadi'], ['kol', 'Mango Season', 'Kolar sends its mangoes to the whole country.', ''], ['jog', 'First Rains', 'The four falls are waking up.', ''], ['mad', 'Monsoon in Coorg', 'Mist, coffee and full streams.', ''], ['lalbagh', 'Flower Show', 'The Glass House fills with flowers for Independence Day.', ''], ['basava', 'Ganesha Festival', 'Music every evening, and lamps down the whole street.', 'ganesha'], ['mysuru', 'Dasara', 'The palace is lit with a hundred thousand lamps.', 'dasara'], ['bel', 'Kannada Rajyotsava', 'Yellow and red flags on every street.', 'raj'], ['church', 'Christmas', 'Star lanterns over the cafes and bookshops.', 'xmas']];
export const monthNow = (d = new Date()) => { const q = MONTHS[d.getMonth()]; return { z: q[0], n: q[1], d: q[2], f: q[3], key: `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}` }; };
export const monthDays = (d = new Date()) => new Date(d.getFullYear(), d.getMonth() + 1, 0).getDate() - d.getDate() + 1;
export const MONTHPAY = 200;
/** Reached the place of the month: once a month it pays, and it leaves a mark in the Passport. */
export function monthDone(z) { const m = monthNow(); if (m.z !== z || save.months?.[m.key]) return null; (save.months ||= {})[m.key] = 1; save.coins += MONTHPAY; store(); return m; }

/** Sets of landmarks. See them all and an outfit that cannot be bought is yours. [name, landmarks, runner, outfit id] */
export const SETS = { stone: ['Temples in Stone', ['a_belur', 'a_halebidu', 'a_vittala', 'a_aihole', 'a_pattad', 'a_lakkundi', 'a_somnath'], 'kavya', 'stone'], fort: ['Forts and Domes', ['a_gawan', 'a_ashtur', 'a_bandenawaz', 'a_barakaman', 'a_jod', 'a_mirjan', 'a_kittur'], 'kiran', 'bidri'], sea: ['By the Sea', ['a_kaup', 'a_panambur', 'a_sultan', 'a_mahabal', 'a_idagunji', 'a_sadashiv'], 'tagadu', 'boat'], hills: ['Hills and Falls', ['a_abbey', 'a_talakaveri', 'a_hebbe', 'a_manjara', 'a_kavale', 'a_magod', 'a_sathodi'], 'gatti', 'estate'], blr: ['Old Bengaluru', ['a_fort', 'a_kgtower', 'a_kadu', 'a_ganesha', 'a_govmus', 'a_trinity', 'a_gavi'], 'kavya', 'bloom'] };
export const setOf = (k) => { const [n, L, who, id] = SETS[k]; const M = L.map((q) => ({ id: q, n: SITE[q][2], z: SITE[q][1][0], seen: !!save.sights[q] })); return { n, who, id, M, got: M.filter((q) => q.seen).length, of: M.length }; };
export const setDone = (k) => { const s = setOf(k); return s.got >= s.of; };

/** Seven cards, each a small family of modes: [name, modes]. A card remembers which of its modes was played last. */
export const CARDS = { endless: ['Endless', ['endless', 'state']], jam: ['Bengaluru Traffic', ['jam']], story: ['Story', ['story', 'dabba']], today: ['Today', ['daily', 'week']], trip: ['Road Trip', ['clock', 'tour']], rescue: ['Rescue', ['rescue']], friends: ['Friends', ['race', 'duo']] };
/** The cards open one after another, one more with each finished run, so that the first minute has a single button. After six runs everything is open. Anyone who has played before keeps everything. */
export const ORDER = Object.keys(CARDS);
export const cardOf = (md) => ORDER.find((k) => CARDS[k][1].includes(md)) || 'endless';
export const openAll = () => save.all || save.runs >= ORDER.length - 1;
/** Is this card open, or the card that holds this mode? */
export const isOpen = (k) => openAll() || ORDER.indexOf(CARDS[k] ? k : cardOf(k)) <= save.runs;
/** What a player with this many runs behind them sees on the home page. */
export const step = () => openAll() ? 9 : save.runs;
export const nextOpen = () => openAll() ? null : ORDER[save.runs + 1];
/** Driving Dabba is a reward for the first five chapters of the story. */
export const DABBA = 5;
export const dabbaOpen = () => !!(save.all || save.hunt > 0 || save.chaps['c' + DABBA]);

/** The Day Challenge: how many days to last in one Endless run, and what it pays, once each. A day is six minutes. */
export const DAYS = [[1, 300, 'shift'], [3, 1000, 'long'], [7, 3000, 'week']];
/** Called while an Endless run goes on, with its time in seconds. Returns the step that has just been reached. */
export function dayDone(el) { const q = DAYS.find(([d]) => (save.days || 0) < d); if (!q || el < q[0] * 360) return null; save.days = q[0]; save.coins += q[1]; store(); return q; }
