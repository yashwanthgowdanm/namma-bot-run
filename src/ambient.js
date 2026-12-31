/** The sound of each place: now and then a bell, a bird, a train. Everything is quiet, comes from one side, and keeps out of the way of warnings. */
import { isRoad } from './areas.js';
const rand = (a, b) => a + Math.random() * (b - a), pick = (a) => a[Math.floor(Math.random() * a.length)];
/** name: [loudness, when: d day, n night, both when empty, lowest and highest pitch] */
const S = { tbell: [.2, '', .9, 1.1], koel: [.2, 'd', .94, 1.06], crow: [.16, 'd', .9, 1.1], sparrow: [.13, 'd', .9, 1.2], thorn: [.2, '', .95, 1.02], train: [.3, '', .9, 1], chime: [.2, '', 1, 1], cbell: [.2, '', .92, 1.08], nada: [.17, '', 1, 1], cooker: [.13, '', .95, 1.05], plane: [.4, '', .9, 1.05], horn: [.1, '', .8, 1.1], beep: [.12, '', .85, 1.15], bark: [.1, 'n', .8, 1.1], moo: [.14, 'd', .85, 1.1] };
const TOWN = ['cbell', 'crow', 'beep', 'cooker', 'sparrow', 'bark'], TREES = ['koel', 'sparrow', 'crow'], WILD = ['koel', 'koel', 'sparrow'], HWY = ['horn', 'crow', 'sparrow', 'moo'], TEMPLE = ['tbell', 'tbell', 'nada', 'cbell', 'crow'], TECH = ['beep', 'horn', 'sparrow'];
const AT = {
  vvp: ['cooker', 'cbell', 'tbell', 'beep'], comm: ['beep', 'cbell', 'chime', 'horn'], chick: ['tbell', 'cbell', 'horn', 'crow'], bana: ['tbell', 'nada', 'cbell', 'beep'], yela: ['plane', 'sparrow', 'koel', 'beep'],
  mg: ['chime', 'beep', 'crow', 'horn'], church: ['cbell', 'beep', 'sparrow'], park: [...TREES, 'koel', 'cbell'], market: ['tbell', 'beep', 'crow', 'cbell', 'horn'], majestic: ['thorn', 'horn', 'train', 'beep'], malles: ['nada', 'cooker', 'koel', 'tbell'], basava: ['tbell', 'nada', 'koel', 'cooker'], lalbagh: [...TREES, 'koel'], koram: TOWN, indira: [...TOWN, 'chime'], silk: ['horn', 'beep', 'horn'], tech: TECH, metro: ['chime', 'train', 'chime'], tube: ['chime', 'train', 'chime'], hebbal: ['plane', 'horn', 'sparrow'], kia: ['plane', 'chime'], white: [...TECH, 'chime'], yesh: ['thorn', 'train', 'beep'], jaya: ['koel', 'cooker', 'cbell'], ecity: TECH, hsr: TOWN, banner: [...WILD, 'crow'], ulsoor: ['tbell', 'nada', 'cbell'], raja: ['tbell', 'cbell', 'beep'], bell: [...TECH, 'crow'], jp: TOWN,
  mysuru: ['cbell', 'nada', 'koel'], hampi: ['tbell', 'nada', 'crow'], srp: ['tbell', 'koel'], mdr: ['train', 'koel', 'moo'], udu: TEMPLE, mur: ['tbell', 'nada'], gok: ['tbell', 'crow'], mlr: ['crow'], kar: ['horn', 'crow'], hub: ['thorn', 'train', 'chime', 'beep'], dwd: ['koel', 'cbell'], kol: TEMPLE, has: ['tbell', 'koel', 'moo'], blu: TEMPLE, kush: ['tbell', 'koel'], shi: WILD, skl: WILD, yel: WILD, mad: WILD, ckm: WILD, jog: ['koel', 'sparrow'], nandi: WILD, bad: ['crow', 'koel'], vij: ['cbell', 'crow'], klb: ['cbell', 'crow'], bid: ['cbell', 'crow'] };
/** Sounds that never stop while you are there: name, loudness, when. */
const BED = { mlr: ['waves', .3], mur: ['waves', .28], gok: ['waves', .28], kar: ['waves', .28], udu: ['murmur', .14], market: ['murmur', .24, 'd'], majestic: ['murmur', .2], hub: ['murmur', .2], kia: ['murmur', .14], metro: ['murmur', .1], tube: ['murmur', .16], church: ['murmur', .13], mg: ['murmur', .08], jog: ['waves', .34], indira: ['murmur', .1, 'n'], koram: ['murmur', .1, 'n'] };
const QUIET = new Set(['park', 'lalbagh', 'banner', 'raja', 'jaya', 'malles', 'basava', 'nandi', 'shi', 'skl', 'yel', 'mad', 'ckm', 'jog', 'hampi', 'bad', 'kush', 'jp', 'bell']);
export class Ambient {
  constructor(G) { this.G = G; this.t = 3; this.log = []; }
  /** Sounds for this place at this hour. */
  list(z, day, wet) { return (AT[z] || (isRoad(z) ? HWY : TOWN)).filter((n) => (!S[n][1] || (S[n][1] === 'd') === day) && !(wet && ['koel', 'sparrow', 'crow', 'plane'].includes(n))); }
  tick(dt) {
    const G = this.G, snd = G.snd, on = snd.on && ['run', 'intro', 'menu'].includes(G.state); if (!on) { this.stop(); return; }
    const z = G.world.seg.zone, day = G.sky.isDay, wet = G.sky.w.rainy > .4, night = G.gfx.cur.night > .6, st = G.world.seg.stad && G.world.seg.match && G.p.s > 90 && G.p.s < 290, b = st ? ['murmur', .5] : BED[z], bed = b && (!b[2] || (b[2] === 'd') === day) && !(wet && b[0] === 'murmur') ? b : night && !wet && (QUIET.has(z) || isRoad(z)) ? ['cricket', .05] : null;
    if (this.bn !== (bed ? bed[0] : '')) { this.bed?.stop(1.2); this.bed = bed ? snd.play(bed[0], { vol: 0, loop: true }) : null; this.bn = bed ? bed[0] : ''; this.bv = -1; } const k = (G.state === 'menu' ? .6 : 1) * (bed?.[1] || 0); if (this.bed && this.bv !== k) { this.bed.vol(k, 1); this.bv = k; }
    if ((this.t -= dt) > 0) return; this.t = rand(4.5, 10); if (G.boss?.on || G.busy()) return; const L = this.list(z, day, wet).filter((n) => n !== this.was); if (!L.length) return; const n = this.was = pick(L), [v, , a, c] = S[n], side = Math.random() < .5 ? -1 : 1; if (G.test) this.log.push([z, n]);
    snd.play(n, { vol: v * rand(.7, 1) * (G.state === 'menu' ? .6 : 1), rate: rand(a, c), pan: side * rand(.35, .85) });
  }
  stop() { if (this.bed) { this.bed.stop(.6); this.bed = null; } this.bn = ''; }
}
