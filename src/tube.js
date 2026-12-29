/** The Green Line under the old city, between Majestic and KR Market by way of Chickpete. Stairs lead down from the street, through a ticket hall, along the platforms and into the tunnel, and up again at the other end.
 *  Everything here is laid out in blocks of twenty metres: which block is what, how it looks, and what comes along the track. */
export const N = 31, CH = 20, LANE = 2.4;
/** First and last block of each part. */
export const PARTS = [['ugs', 2, 3], ['ugh', 4, 6], ['ugp', 7, 9], ['ugt', 10, 16], ['ugp', 17, 19], ['ugt', 20, 22], ['ugp', 23, 24], ['ugs', 25, 26]];
/** How deep the line lies, and where the stairs go down and up again. */
export const DEEP = -7.4, DOWN = [39, 81], UP = [499, 541];
/** The part of the tunnel where the power fails. */
export const DARK = [272, 330];
export const under = (s) => s > 41 && s < 539;
/** Metres of roof left overhead, near 0 at the doors: how much of the daylight has gone. */
export const shade = (s) => Math.max(0, Math.min(1, (s - 34) / 26, (546 - s) / 26));
const BOARD = { majestic: 'ug_bmaj', market: 'ug_bkrm' }, OTHER = { majestic: 'market', market: 'majestic' };
export const from = (g) => OTHER[g.from] ? g.from : 'majestic';
export const to = (g) => OTHER[from(g)];
/** Two ways on at the far end: up into the area above, or one more stop along the line, where it comes out into the open. */
export const WAYS = { majestic: ['market', 'basava'], market: ['majestic', 'malles'] };

/** Build one block. A(name, x, y, s, ry, sc) places a model; houses stand along the street at both ends. */
export function build(W, g, i, s0, A, R, BLD) {
  const row = (sd, x, y, set, key) => { while (g[key] < s0 + CH) { const [n, w] = set[Math.floor(R() * set.length)]; if (n === g['l' + key]) continue; if (g[key] + w > (i < 3 ? 40 : g.L - 15)) { g[key] = i < 3 ? 40 : 1e9; break; } g['l' + key] = n; A(n, sd * x, y, g[key] + w / 2, -sd * Math.PI / 2); g[key] += w + .3; } };
  const c = s0 + 10, H = Math.PI / 2, kind = PARTS.find(([, a, b]) => i >= a && i <= b), k = kind?.[0], a = kind?.[1], b = kind?.[2], ppl = (n, x0, x1, y, turn = 0) => { for (let q = 0; q < n; q++) { const sd = R() < .5 ? 1 : -1; A('ppl' + (1 + Math.floor(R() * 14)) + '~', sd * (x0 + R() * (x1 - x0)), y, s0 + 1 + R() * 18, -sd * H + turn * sd + (R() - .5) * .9, .95 + R() * .1); } };
  const mouth = (s, ry = 0) => A('ug_mouth', 0, 0, s, ry);
  if (!k) {   // the street at either end
    const z = i < 2 ? from(g) : to(g); A('g_mg', 0, -.02 * g.par, c); if (i > 0 && i < 2 || i > 27) { row(1, 9.3, .16, BLD[z], 'br'); row(-1, 9.3, .16, BLD[z], 'bl'); } if (i > 26) { A('lamp', -4.8, .16, s0 + 3, H); A('lamp', 4.8, .16, s0 + 13, -H); if (i % 2) A(i % 4 === 1 ? 'gulmohar' : 'raintree', 6.6, .16, s0 + 9, i, .7); } ppl(4, 5, 7.4, .17); return;
  }
  (g.over ||= []).push({ s: c, h: 3.4, d: 10, in: 1 }); g.br = g.bl = Math.max(g.br, s0 + CH);
  if (k === 'ugs') { A('ug_stairs', 0, 0, c, i > 20 ? Math.PI : 0); if (i === 2) { A('ug_entry', 0, 0, s0 + .4); A(BOARD[from(g)], 0, 4.72, s0 - 2.6); } if (i === b && i < 20) mouth(s0 + 19.7); if (i === 25) { mouth(s0 + .3); A('ug_bexit', 0, 5.05, s0 - 1.2); } if (i === 26) A('ug_entry', 0, 0, s0 + 19.6, Math.PI); return; }
  if (k === 'ugh') { A('ug_hall' + (1 + i % 2), 0, 0, c); if (i === b) { mouth(s0 + 19.7); A(BOARD[from(g)], 0, 4.7, s0 + 10); } else if (i === a) A('ug_bexit', -6, 4.6, s0 + 3); ppl(5, 4.9, 8.4, .02, i === a ? .4 : 0); if (R() < .6) A('luggage', (R() < .5 ? 1 : -1) * 5, .02, s0 + 6 + R() * 8, R() * 6); return; }
  if (k === 'ugp') {
    A('ug_plat' + (1 + i % 2), 0, 0, c); if (i === a && a > 7) mouth(s0 + .3); if (i === b && b !== 24) mouth(s0 + 19.7, Math.PI); const n = a === 7 ? BOARD[from(g)] : a === 17 ? 'ug_bckp' : BOARD[to(g)];
    for (const sd of [1, -1]) A(n, sd * 7, 4.9, s0 + (i % 2 ? 4.5 : 15.5)); A(n, 0, 6.05, s0 + 2.5); ppl(8, 5.6, 9, 1.0); return;
  }
  A('ug_tun' + (1 + i % 2), 0, 0, c);
}

/** What comes next along the way. Every pattern leaves a free lane, or one that can be jumped or slid through. */
export function rows(W, g) {
  const R = () => W.rnd(), s = g.row, v = Math.max(12, W.speed || 12), lanes = [-1, 0, 1].sort(() => R() - .5), hard = Math.min(1, (W.lv || 0) * .3 + (W.turns || 0) * .05), i = Math.floor((s + 4) / CH), kind = PARTS.find(([, a, b]) => i >= a && i <= b), k = kind?.[0], end = kind ? (kind[2] + 1) * CH : 1e9;
  const ob = (n, l, q, x = {}) => W.ob(g, n, l, q, x), obs = (o) => { g.obs.push(o); return o; }, arc = (t) => .9 + Math.sin(t * Math.PI) * 1.55, JUMP = ['trackbox', 'trackbox', 'luggage', 'barricade'], go = (a) => { g.row += a; g.batt -= a; g.food -= a; g.power -= a; const x = lanes[2] * LANE, q = g.row - 7; if (g.batt < 0) { W.item(g, 'battery', x, 1, q); g.batt = 105 + R() * 45; } else if (g.food < 0) { W.item(g, W.pick(['dosa', 'idli', 'vada']), x, 1, q); g.food = 60 + R() * 40; } else if (g.power < 0) { W.item(g, W.pick(['magnet', 'shield', 'double', 'coffee']), x, 1.1, q); g.power = 180 + R() * 80; } };
  const train = (l, q, cars, o = {}) => { for (let c = 0; c < cars; c++) { const e = ob('metro_front', l, q + c * 12.3, { v: 0, ry: 0, ...o }); if (!e) return; if (c) { W.del(e.h); e.name = 'metro_mid'; e.h = W.add(null, g, 'metro_mid', e.x, 0, e.s); } } };
  if (s < 42) { W.coins(g, 0, 40, 5); g.row = 46; return; }
  if (k === 'ugs') {   // down the stairs: the handrail in the middle is there to slide on
    const c = kind[1] * CH + 21, l = lanes[0]; if (i > kind[1] + 0 && g.rail === kind[1]) { g.row = end + 4; return; } g.rail = kind[1]; obs({ name: 'rail', t: 'rail', lane: l, x: l * LANE, s: c, d: 8.6, h: W.add(null, g, 'rail', l * LANE, 0, c) }); W.coins(g, l, c - 6.5, 8, 1.75, 1.75); W.coins(g, lanes[1], c + 1, 6); g.row = end + 4; return;
  }
  if (k === 'ugh') {
    if (!g.gates) { g.gates = 1; const q = kind[1] * CH + 17, open = lanes[0]; for (const l of [-1, 0, 1]) { const o = { name: 'ug_gate' + (l === open ? 1 : 0), t: l === open ? 'none' : 'jump', lane: l, x: l * LANE, s: q, d: .2, ht: .98, hw: 1, ry: 0, h: W.add(null, g, 'ug_gate' + (l === open ? 1 : 0), l * LANE, 0, q) }; obs(o); } W.coins(g, open, q - 7, 6); g.row = q + Math.max(20, v * 1.6); return; }
    if (s > end - 8) { g.row = end + 8; return; } ob('kiosk', lanes[0], s + 2, { v: 0 }); ob('luggage', lanes[1], s + 2); W.coins(g, lanes[2], s - 3, 6); go(v * 1.4); return;
  }
  if (k === 'ugp') {   // a station: a strip of platform reaches into one lane, trains stand or pass in another
    const a = kind[1] * CH, len = Math.min(3, kind[2] - kind[1]) * 2 - 0; if (g.plat !== a) {
      g.plat = a; const sd = R() < .5 ? 1 : -1, r0 = a + 9, n = Math.max(2, len), x = sd * LANE, ry = sd > 0 ? 0 : Math.PI; obs({ name: 'ug_ramp', t: 'ramp', lane: sd, x, s: r0, d: 2, ht: 1, hw: 1.2, ry: 0, h: W.add(null, g, 'ug_ramp', x, 0, r0, 0, sd > 0 ? 1 : [-1, 1, 1]) });
      for (let q = 0; q < n; q++) obs({ name: 'ug_slab', t: 'block', lane: sd, x, s: r0 + 7 + q * 10, d: 5, ht: 1, hw: 1.16, flat: 1, ry, h: W.add(null, g, 'ug_slab', x, 0, r0 + 7 + q * 10, ry) }); W.coins(g, sd, r0 + 3, Math.min(14, n * 5), 1.9, 1.9);
      const f = R() < .5; if (f) { train(-sd, r0 + 17, 2); ob(W.pick(JUMP), 0, r0 + 11); if (n > 3) ob('pipe', 0, r0 + 14 + v * 1.1); } else { const o = ob('metro_front', -sd, r0 + 34, { v: 8 + hard * 2, ry: 0 }); if (o) o.kind = 'rail'; ob(W.pick(JUMP), 0, r0 + 8); train(0, r0 + 14 + v * 1.1, 1); }
      g.row = Math.max(end + 6, r0 + 12 + n * 10); return; }
    g.row = end + 6; return;
  }
  if (k === 'ugt') {
    const dark = s > DARK[0] - 16 && s < DARK[1]; if (s > end - 26) { W.coins(g, lanes[0], s, 5); g.row = end + 2; return; }
    if (dark) {   // no lights: one thing at a time, and more road between them
      const e = R() < .5; ob(e ? 'trackbox' : 'ug_drum', lanes[0], s + 4, { v: 0 }); ob(e ? 'ug_cart' : 'trackbox', lanes[1], s + 4, { v: 0 }); W.coins(g, lanes[2], s - 2, 6); go(v * 1.75); return; }
    const left = end - s, r = R(); if (left > 104 && g.roof !== end && r < .8) {   // run up on to a train
      g.roof = end; const l = lanes[0], r0 = s + 6, ramp = obs({ name: 'rooframp', t: 'ramp', lane: l, x: l * LANE, s: r0, d: 4, ht: 3.62, hw: 1.05, ry: 0, tv: 4, go0: r0, h: W.add(null, g, 'rooframp', l * LANE, 0, r0) }); for (let c = 0; c < 2; c++) { const q = r0 + 10.2 + c * 12.35; obs({ name: 'metro_mid', t: 'block', lane: l, x: l * LANE, s: q, d: 6.15, ht: 3.6, hw: 1.25, ry: 0, tv: 4, go0: r0, y: W.lift, h: W.add(null, g, 'metro_mid', l * LANE, W.lift, q) }); } for (let c = 0; c < 13; c++) { const it = W.item(g, 'token', l * LANE, 4.5, r0 + 6 + c * 1.8); if (it) it.tv = ramp; } ob(W.pick(JUMP), lanes[1], s + 8); ob('pipe', lanes[2], s + 20); go(66 + v * .5); return; }
    if (r < .45) { const o = ob('metro_front', lanes[0], s + 26, { v: 9, ry: 0 }); if (o) o.kind = 'rail'; if (hard > .3) ob('trackbox', lanes[1], s + 4); W.coins(g, lanes[2], s, 7); go(v * 1.5 + 12); return; }
    if (r < .72) { ob('ug_cart', lanes[0], s, { v: 0 }); ob(R() < .5 ? 'ug_drum' : 'pipe', lanes[1], s + 1, { v: 0 }); W.coins(g, lanes[2], s - 5, 7); go(v * 1.45); return; }
    const n = R() < .5 ? 'pipe' : 'trackbox'; for (const l of [-1, 0, 1]) ob(n, l, s); if (n === 'pipe') W.coins(g, lanes[0], s - 2.6, 4, .5, 1.7); else W.coins(g, lanes[0], s - 4.2, 6, arc, 1.7); go(v * 1.5); return;
  }
  // back on the street
  if (s > g.L - 96) { W.coins(g, lanes[0], s, 5); g.row = g.L; return; } ob('barricade', lanes[0], s + 4); ob('jersey', lanes[1], s + 4, { v: 0 }); W.coins(g, lanes[2], s, 6); go(v * 1.7);
}
