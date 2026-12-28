const V_ = typeof BUILD === 'string' ? '?v=' + BUILD : ''; // eslint-disable-line no-undef
/** Four kinds of music. Each lists its own tracks and how loud they are for what the game asks for (w). Only the chosen kind is unpacked, to save memory. */
export const STYLES = {
  mix: ['Namma Mix', (w) => w],
  carnatic: ['Carnatic', (w) => ({ drone: w.drone, mridangam: (w.mridangam || 0) * 1.05, lead: (w.lead || 0) * 1.05, carn: w.mridangam ? .16 + (w.drums || 0) * .3 : 0 })],
  folk: ['Folk', (w) => ({ drone: (w.drone || 0) * .45, reed: (w.lead || 0) * .42, folk: Math.min(.5, (w.mridangam || 0) * .22 + (w.drums || 0) * .3) })],
  none: ['', () => ({})],
  electronic: ['Electronic', (w) => ({ drone: (w.drone || 0) * .4, synth: (w.lead || 0) * .42, bass: w.bass || 0, drums: Math.max(w.drums || 0, (w.mridangam || 0) * .45) })],
};
const NEED = { none: [], mix: ['drone', 'mridangam', 'bass', 'drums', 'lead'], carnatic: ['drone', 'mridangam', 'lead', 'carn'], folk: ['drone', 'reed', 'folk'], electronic: ['drone', 'synth', 'bass', 'drums'] }, ALL = [...new Set(Object.values(NEED).flat())];
export class Sound {
  constructor() { this.on = false; this.vol = { music: .7, sfx: .9 }; this.stems = {}; this.g = {}; this.want = {}; this.kind = 'mix'; }
  async load(base) { this.base = base; try { this.meta = await (await fetch(base + 'audio.json' + V_)).json(); this.raw = await Promise.all([...ALL, 'sfx'].map(async (n) => [n, await (await fetch(base + (n === 'sfx' ? 'sfx' : 'm_' + n) + '.mp3' + V_)).arrayBuffer()])); } catch (e) { console.warn('audio unavailable', e); } }
  async start() {   // must follow a user gesture
    if (this.ctx) { this.ctx.resume(); return; } if (!this.raw) return; const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; const c = this.ctx = new AC(); this.master = c.createDynamicsCompressor(); this.master.threshold.value = -12; this.master.ratio.value = 5; this.out(c, this.master).connect(c.destination);
    this.mus = c.createGain(); this.lp = c.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 18000; this.mus.connect(this.lp).connect(this.master); this.sf = c.createGain(); this.sf.connect(this.master); this.setVol(); this.raw = Object.fromEntries(this.raw); this.sfx = await c.decodeAudioData(this.raw.sfx); this.on = true; await this.style(this.kind);
  }
  /** Change the kind of music. The new tracks join on the same beat, then the old ones are let go. */
  async style(k) {
    this.kind = NEED[k] ? k : 'mix'; if (!this.on) return; const c = this.ctx, mine = this.kind, need = NEED[mine], add = need.filter((n) => !this.g[n]); const bufs = await Promise.all(add.map(async (n) => [n, await c.decodeAudioData(this.raw[n].slice(0))])); if (this.kind !== mine) return; const t0 = c.currentTime + .06; this.t0 ??= t0;
    for (const [n, b] of bufs) { if (this.g[n]) continue; const s = c.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = .2; s.loopEnd = .2 + this.meta.loop; const g = c.createGain(); g.gain.value = 0; s.connect(g).connect(this.mus); let at = (t0 - this.t0) % this.meta.loop; if (at < .2 && this.t0 !== t0) at += this.meta.loop; s.start(t0, at); g.src = s; this.g[n] = g; }
    for (const n in this.g) if (!need.includes(n)) { const g = this.g[n]; g.gain.setTargetAtTime(0, t0, .25); g.src.stop(t0 + 1.6); delete this.g[n]; } this.layers(this.want, .4);
  }
  /** Last stage: a little quieter, then a gentle curve that rounds off peaks, so the busiest moments never crackle. */
  out(c, from) { const g = c.createGain(), w = c.createWaveShaper(), n = 4097, k = new Float32Array(n), knee = .7; g.gain.value = .5; for (let i = 0; i < n; i++) { const x = (i / (n - 1) * 2 - 1) * 2, a = Math.abs(x); k[i] = Math.sign(x) * (a < knee ? a : knee + (1 - knee) * Math.tanh((a - knee) / (1 - knee))) * .98; } w.curve = k; from.connect(g).connect(w); return w; }
  setVol(v = this.vol) { this.vol = v; if (!this.ctx) return; this.mus.gain.setTargetAtTime(v.music * .85, this.ctx.currentTime, .1); this.sf.gain.setTargetAtTime(v.sfx, this.ctx.currentTime, .05); }
  layers(w, tc = .8) { this.want = w; if (!this.on) return; const v = STYLES[this.kind][1](w); for (const n in this.g) this.g[n].gain.setTargetAtTime(v[n] ?? 0, this.ctx.currentTime, tc); }
  muffle(f) { if (this.on) this.lp.frequency.setTargetAtTime(f, this.ctx.currentTime, .15); }
  play(n, { vol = 1, rate = 1, pan = 0, loop = false } = {}) { if (!this.on || !this.sfx) return null; const m = this.meta.sfx[n]; if (!m) return null; const c = this.ctx, s = c.createBufferSource(); s.buffer = this.sfx; s.playbackRate.value = rate; const g = c.createGain(); g.gain.value = vol; let o = g; if (pan && c.createStereoPanner) { const p = c.createStereoPanner(); p.pan.value = pan; g.connect(p); o = p; } s.connect(g); o.connect(this.sf); if (loop) { s.loop = true; s.loopStart = m[0] + .03; s.loopEnd = m[0] + m[1] - .02; s.start(0, m[0] + .03); } else s.start(0, Math.max(0, m[0] - .02), m[1] + .07); return { stop: (t = .2) => { g.gain.setTargetAtTime(0, c.currentTime, t / 3); s.stop(c.currentTime + t * 2); }, vol: (v, tc = .1) => g.gain.setTargetAtTime(v, c.currentTime, tc), rate: (r) => s.playbackRate.setTargetAtTime(r, c.currentTime, .1) }; }
  suspend(b) { if (this.ctx) b ? this.ctx.suspend() : this.ctx.resume(); }
}
