import { open } from './play.mjs';
const w = +(process.env.W || 960), h = +(process.env.H || 540), when = process.env.T || 'noon', zs = (process.env.Z || 'vvp,comm,chick,bana,yela').split(','), at = (process.env.S || '70,190').split(',').map(Number);
const g = await open({ w, h, q: process.env.Q || 'high', mobile: h > w });
for (const z of zs) { const r = await g.ev((z, when) => { const G = __game; G.toMenu(); G.fixedSeed = 41; G.start(); if (G.state === 'intro') G.go(); G.reset(z, when); G.go?.(); G.adv(5); return [G.state, G.world.seg.zone, G.world.seg.L | 0, G.gfx.renderer?.info?.render?.triangles]; }, z, when); console.log(z, JSON.stringify(r));
  for (const s of at) { const i = await g.ev((s) => { const G = __game; G.p.s = Math.min(s, G.world.seg.L - 30); G.p.inv = 9; G.battery = 100; G.adv(12); return [G.p.s | 0, G.state]; }, s); await g.shot(`/tmp/s/${process.env.N || ''}${z}_${s}.png`, 2); const t = await g.ev(() => { const i = (__game.gfx.r || __game.gfx.renderer).info.render; return [i.triangles, i.calls]; }).catch(() => 0); console.log(' ', s, i.join(), JSON.stringify(t)); } }
console.log(g.logs.slice(0, 12).join('\n')); await g.end();
