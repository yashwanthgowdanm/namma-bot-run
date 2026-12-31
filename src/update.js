// Keeps the copy saved on this device up to date. New versions download in the background and start the next time the game opens,
// or at once when the player says so. Nothing here ever interrupts a run.
import NEWS from '../tools/news.json';
const MINE = typeof BUILD === 'string' ? BUILD : ''; // eslint-disable-line no-undef
const CACHE = 'namma-bot-run', base = new URL('./', location.href.split(/[?#]/)[0]).href, CUR = base + '?current', NEXT = base + '?next', KEY = 'oota-aayta-updates', BIG = 2e6;
const key = (f, h) => base + f + '?h=' + h, read = async (c, k) => { const r = await c.match(k); return r ? r.json() : null; };
const able = false && 'serviceWorker' in navigator && 'caches' in window && !!crypto.subtle && (location.protocol === 'https:' || /[?&]sw\b/.test(location.search));
let rec = {}; try { rec = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch { /* private mode */ } const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(rec)); } catch { /* ignore */ } };
/** state: idle, checking, ask, saving, ready, latest, offline, failed */
export const up = {
  able, n: NEWS.n, news: NEWS.news, state: 'idle', pct: 0, size: 0, next: null, saved: false, later: false, shown: false, on: () => {},
  get checked() { return rec.checked || 0; }, get offline() { return !navigator.onLine || this.state === 'offline'; },
  /** What's New is for people who have played before; new players start with the newest version anyway. */
  fresh(played) { if (!played) { rec.seen = NEWS.n; keep(); } return (rec.seen || 0) < NEWS.n; }, seen() { rec.seen = NEWS.n; keep(); },
  /** News since the version this player last saw: the latest first, five lines at most. */
  list() { const L = [...NEWS.news]; for (const n of Object.keys(NEWS.before || {}).sort((a, b) => b - a)) if (+n > (rec.seen || 0)) L.push(...NEWS.before[n]); return L.slice(0, 5); },
  /** The menu has appeared, so this version works. Some browsers block offline play; the game promises nothing there. */
  async start() { if (!able) return; try { const g = await navigator.serviceWorker.register('sw.js'); g.update().catch(() => {}); await Promise.race([navigator.serviceWorker.ready, new Promise((_, no) => setTimeout(() => no(new Error('blocked')), 2e4))]); } catch { this.able = false; this.set('idle'); return; } try { await (await caches.open(CACHE)).delete(base + '?trying'); } catch { return; } addEventListener('online', () => this.check()); addEventListener('offline', () => this.set('offline')); document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && Date.now() - (this.last || 0) > 6e4) this.check(); }); await this.check(); this.tidy().catch(() => {}); },
  set(s) { this.state = s; this.on(s); },
  check(yes) { return this.busy || (this.busy = this.look(yes).catch(() => this.set(navigator.onLine ? 'failed' : 'offline')).finally(() => { this.busy = null; })); },
  async look(yes) {
    if (!this.able) return; this.last = Date.now(); this.set('checking'); const c = await caches.open(CACHE), cur = await read(c, CUR), wait = await read(c, NEXT); this.saved = !!cur && !(await this.lack(c, cur)).length; let v;
    try { const r = await fetch(`${base}version.json?t=${Date.now()}`, { cache: 'no-store', signal: AbortSignal.timeout?.(8000) }); if (!r.ok) throw new Error(r.status); v = await r.json(); } catch { if (wait && wait.build !== MINE) { this.next = wait; this.set('ready'); } else this.set('offline'); return; }
    rec.checked = Date.now(); keep(); if (cur && v.t < cur.t) v = cur; if (wait && wait.t >= v.t) v = wait; const L = await this.lack(c, v); this.size = L.reduce((a, [, , b]) => a + b, 0); this.next = v;
    if (L.length && cur && this.size > BIG && this.metered() && !yes) { this.set('ask'); return; }
    if (L.length) await this.fetchAll(c, v, L); if (v.build !== cur?.build) await c.put(cur ? NEXT : CUR, new Response(JSON.stringify(v))); this.saved = true; if (matchMedia('(display-mode: standalone), (display-mode: fullscreen)').matches) navigator.storage?.persist?.().catch(() => {}); this.set(v.build !== MINE ? 'ready' : 'latest');
  },
  /** Mobile data, or a phone set to save data. Only some browsers tell. */
  metered() { const n = navigator.connection; return !!n && (n.saveData === true || n.type === 'cellular'); },
  async lack(c, v) { const have = new Set((await c.keys()).map((r) => r.url)), out = []; for (const f in v.files) if (!have.has(new URL(key(f, v.files[f][0])).href)) out.push([f, ...v.files[f]]); return out; },
  /** Three files at a time. Every file is checked, so a half-finished or mixed download is never used; what is already here is kept for the next try. */
  async fetchAll(c, v, L) {
    this.pct = 0; this.set('saving'); let done = 0; const q = [...L], one = async () => { for (let it; (it = q.shift());) { const [f, h, size] = it; let ok = false;
      for (const cache of ['default', 'reload']) { const r = await fetch(`${base}${f}?v=${v.build}`, { cache }); if (!r.ok) throw new Error(f); const b = await r.arrayBuffer(), s = [...new Uint8Array(await crypto.subtle.digest('SHA-1', b))].map((x) => x.toString(16).padStart(2, '0')).join('').slice(0, 10); if (s !== h) continue; await c.put(key(f, h), new Response(b, { headers: { 'content-type': r.headers.get('content-type') || 'application/octet-stream' } })); ok = true; break; }
      if (!ok) throw new Error('changed ' + f); done += size; this.pct = Math.round(done / this.size * 100); this.on('saving'); } };
    await Promise.all([one(), one(), one()]);
  },
  /** Drop files that belong to neither the saved version nor the next one, once the worker that knows about versions is in charge. */
  async tidy() { if (!navigator.serviceWorker.controller || !(await (await fetch(base + 'offline-check')).text()).includes(', version ')) return; const c = await caches.open(CACHE), cur = await read(c, CUR), next = await read(c, NEXT); if (!cur || cur.build !== MINE) return; const ok = new Set([CUR, NEXT, base + '?trying']); for (const v of [cur, next]) if (v) for (const f in v.files) ok.add(new URL(key(f, v.files[f][0])).href); for (const r of await c.keys()) if (!ok.has(r.url)) await c.delete(r); },
  use() { location.reload(); },
};
