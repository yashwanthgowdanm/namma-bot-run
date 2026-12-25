// Built from tools/sw.js. Serves the copy of the game saved on this device; src/update.js fetches and saves new versions.
// "?current" is the list of files of the saved version, "?next" a newer version that is fully saved and waits for the next opening.
const CACHE = 'namma-bot-run', base = self.registration.scope, CUR = base + '?current', NEXT = base + '?next', TRY = base + '?trying', key = (f, h) => base + f + '?h=' + h;
let memo; const read = async (c, k) => { const r = await c.match(k); return r ? r.json() : null; };
self.addEventListener('install', () => self.skipWaiting()); self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
const soon = (p) => Promise.race([p, new Promise((_, no) => setTimeout(() => no(new Error('slow')), 5000))]);
async function page(req) {
  const c = await caches.open(CACHE); let cur = await read(c, CUR); const next = await read(c, NEXT); if (next) { await c.put(CUR, new Response(JSON.stringify(next))); await c.delete(NEXT); cur = next; } memo = cur;
  const stuck = await c.match(TRY); await c.put(TRY, new Response('1')); const mine = cur && await c.match(key('index.html', cur.files['index.html'][0]));   // the game deletes "?trying" when its menu appears
  if (mine && !stuck) return mine; try { const r = await soon(fetch(base, { cache: 'no-cache' })); if (r.ok) return r; throw new Error(r.status); } catch { return mine || (await c.match(base)) || fetch(req); }
}
async function file(req, f, v) {
  const c = await caches.open(CACHE), cur = memo || (memo = await read(c, CUR)), any = async () => { for (const k of await c.keys()) if (k.url.split('?')[0] === base + f) return c.match(k); return Response.error(); };
  if (!cur) return fetch(req).catch(any); if (!cur.files[f]) return fetch(req); if (v && v !== cur.build) return fetch(req).catch(any);   // a page of another version asks for its own files
  return (await c.match(key(f, cur.files[f][0]))) || fetch(req).catch(any);
}
async function report() { const c = await caches.open(CACHE), cur = await read(c, CUR); let n = 0; const L = Object.entries(cur?.files || {}); for (const [f, [h]] of L) if (await c.match(key(f, h))) n++; return new Response(`<title>Offline check</title><p>Offline copy: ${n} of ${L.length} files, build ${cur?.build || 'none'}, version ${cur?.n || '-'}</p>`, { headers: { 'content-type': 'text/html' } }); }
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || !u.href.startsWith(base)) return; const f = u.href.slice(base.length).split(/[?#]/)[0];
  if (f === 'version.json' || f === 'sw.js') return; if (f === 'offline-check') { e.respondWith(report()); return; }
  if (e.request.mode === 'navigate') { if (!f || f === 'index.html') e.respondWith(page(e.request)); return; } e.respondWith(file(e.request, f, u.searchParams.get('v')));
});
