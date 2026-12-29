// The ghost of your best run: a see-through runner that is always as far along as your best run was at this second.
import * as THREE from 'three';
import { Runner } from './actors.js';
import { bent } from './materials.js';
import { save } from './save.js';
const KEY = 'namma-bot-run-ghosts', HZ = 5, MAX = HZ * 60 * 12, ST = ['run', 'jump_star', 'slide', 'grind', 'wallrun_L', 'fly', 'hidden'];
let all = null; const load = () => { if (!all) { try { all = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch { all = {}; } } return all; };
const pack = (a) => { let s = ''; for (let i = 0; i < a.length; i += 4000) s += String.fromCharCode(...a.subarray(i, i + 4000)); return btoa(s); }, unpack = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
/** A ghost that came from somewhere else: a friend's. */
export const putGhost = (k, g) => { load()[k] = g; try { localStorage.setItem(KEY, JSON.stringify(all)); } catch { /* it still runs until the page is closed */ } };
export class Ghost {
  constructor(G) { this.G = G; this.r = {}; this.mat = bent(new THREE.MeshBasicMaterial({ color: new THREE.Color(.16, .75, 1), transparent: true, opacity: .3, blending: THREE.AdditiveBlending, depthWrite: false })); }
  runner(who) { if (!this.r[who]) { const r = new Runner(this.G.md[who], who); r.skin(0); r.detail(false); r.root.traverse((o) => { if (o.isMesh) { o.material = this.mat; o.castShadow = o.receiveShadow = false; o.renderOrder = 8; } }); r.g.visible = false; this.G.gfx.scene.add(r.g); this.G.gfx.noReflect.push(r.g); this.r[who] = r; } return this.r[who]; }
  /** Begin a run: load the ghost for this kind of run, start recording a new one. */
  start(key, day) { this.hide(); this.key = key; this.day = day; this.t0 = this.G.el; this.m0 = this.G.total; this.rec = new Uint8Array(MAX * 4); this.n = 0; this.last = 0; this.passed = 0; const g = load()[key]; this.g = null; if (g && this.G.md[g.who] && this.G.runners[g.who] && (!day || g.day === day)) try { const a = unpack(g.a), n = a.length / 4, d = new Float32Array(n + 1); for (let i = 0; i < n; i++) d[i + 1] = d[i] + a[i * 4] / 10; this.g = { ...g, a, d, n }; } catch { /* damaged */ } if (this.g && this.G.ghostOn) { this.run = this.runner(this.g.who); this.run.play('run', 0); this.st = 'run'; } else this.run = null; }
  hide() { for (const k in this.r) this.r[k].g.visible = false; this.gap = null; }
  /** Metres the best run had covered after t seconds. */
  at(t) { const g = this.g, i = Math.min(g.n, t * HZ), k = Math.floor(i); return k >= g.n ? g.d[g.n] : g.d[k] + (g.d[k + 1] - g.d[k]) * (i - k); }
  step(dt) {
    const G = this.G, p = G.p, el = G.el - this.t0, total = G.total - this.m0; if (!this.rec) return; while (this.n < MAX && el * HZ >= this.n) { const i = this.n * 4, m = total; this.rec[i] = Math.max(0, Math.min(255, Math.round((m - this.last) * 10))); this.last += this.rec[i] / 10; this.rec[i + 1] = Math.max(0, Math.min(255, Math.round(p.x * 25 + 128))); this.rec[i + 2] = Math.min(255, Math.round(p.y * 25)); this.rec[i + 3] = p.arc ? 0 : p.st === 'air' ? 1 : p.st === 'slide' ? 2 : p.st === 'grind' ? 3 : p.st === 'wall' ? 4 : p.st === 'fly' ? 5 : 0; this.n++; }
    const g = this.g, R = this.run; if (!g || !R) return; const d = this.at(el), over = el * HZ > g.n; this.gap = Math.round(total - d); if (over && !this.passed && total > g.d[g.n]) { this.passed = 1; this.gap = null; G.ui.toast(this.key === 'race' && save.race?.name ? 'Ahead of Your Friend' : 'Ahead of Your Best Run', `Past ${Math.round(g.d[g.n]).toLocaleString('en-IN')} m`); G.snd.play('star', { vol: .6 }); }
    const off = d - total, seg = G.world.seg, s = p.s + off, k = Math.min(g.n - 1, Math.floor(el * HZ)), show = !over && !p.arc && off > -2.4 && off < 75 && s > 0 && s < seg.L - 3; R.g.visible = show; if (!show) return;
    const x = (g.a[k * 4 + 1] - 128) / 25, y = g.a[k * 4 + 2] / 25; this.x = R.wasOn ? this.x + (x - this.x) * Math.min(1, dt * 12) : x; this.y = R.wasOn ? this.y + (y - this.y) * Math.min(1, dt * 14) : y; R.wasOn = 1; G.world.toWorld(seg, s, this.x, this.y, R.g.position); R.g.rotation.y = seg.yaw; this.mat.opacity = .3 * (off < 0 ? .25 * (1 + off / 2.4) : Math.min(1, .25 + off / 6));   // behind the runner it would stand between them and the camera, so there it melts away
    const st = ST[g.a[k * 4 + 3]] || 'run'; if (st !== this.st) { this.st = st; R.play(st === 'fly' ? 'run' : st, .12, { once: st === 'jump_star', restart: true }); } R.mixer.update(dt); R.g.updateMatrixWorld(true);
  }
  /** Keep this run if it beats the old one: by time on a trip that was finished, otherwise by score. */
  end(score, done) { this.hide(); const A = load(), o = A[this.key], day = this.day; this.mine = null; if (!this.rec || this.n < HZ * 8) return; const rec = this.rec; this.rec = null; if (this.key === 'race') { this.mine = pack(rec.subarray(0, this.n * 4)); this.mineWho = this.G.R.who; if (save.race?.name) return; } const same = o && (!day || o.day === day); if (same && (o.done && !done || (done && o.done ? this.G.el - this.t0 >= o.t : !(done && !o.done) && score <= o.s))) return; A[this.key] = { a: pack(rec.subarray(0, this.n * 4)), s: score, t: +(this.G.el - this.t0).toFixed(1), who: this.G.R.who, done: done ? 1 : 0, ...(day && { day }) }; try { localStorage.setItem(KEY, JSON.stringify(A)); } catch { delete A[this.key]; } }
}
