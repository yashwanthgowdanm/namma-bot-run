// Built by tools/build.mjs. Makes the game installable and playable without internet.
const BUILD = __BUILD__, FILES = __FILES__, CACHE = 'namma-bot-run', PAGE = './';
const base = self.registration.scope, key = (f) => new Request(base + f + '?h=' + FILES[f]);
self.addEventListener('install', (e) => { self.skipWaiting(); e.waitUntil((async () => {
  const c = await caches.open(CACHE); const page = await fetch(base, { cache: 'no-cache' }); if (page.ok) await c.put(base, page);
  for (const f in FILES) if (!(await c.match(key(f)))) { const r = await fetch(base + f + '?v=' + BUILD); if (!r.ok) throw new Error(f); await c.put(key(f), r); }
})()); });
self.addEventListener('activate', (e) => e.waitUntil((async () => { const c = await caches.open(CACHE), keep = new Set([base, ...Object.keys(FILES).map((f) => key(f).url)]); for (const r of await c.keys()) if (!keep.has(r.url)) await c.delete(r); await self.clients.claim(); })()));
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || !u.href.startsWith(base)) return; const f = u.href.slice(base.length).split(/[?#]/)[0];
  if (f === 'offline-check') { e.respondWith((async () => { const c = await caches.open(CACHE); let n = 0; for (const k in FILES) if (await c.match(key(k))) n++; return new Response(`<title>Offline check</title><p>Offline copy: ${n} of ${Object.keys(FILES).length} files, page ${await c.match(base) ? 'saved' : 'missing'}, build ${BUILD}</p>`, { headers: { 'content-type': 'text/html' } }); })()); return; }
  if (e.request.mode === 'navigate') { e.respondWith((async () => { const c = await caches.open(CACHE); try { const r = await Promise.race([fetch(f ? e.request : base, f ? {} : { cache: 'no-cache' }), new Promise((_, no) => setTimeout(no, 5000))]); if (r.ok && !f) c.put(base, r.clone()); return r; } catch { return (await c.match(base)) || fetch(e.request); } })()); return; }   // the page itself: newest first
  if (!(f in FILES)) return; const v = u.searchParams.get('v'); if (v && v !== BUILD) { e.respondWith(fetch(e.request).catch(async () => (await (await caches.open(CACHE)).match(key(f))) || Response.error())); return; }   // a newer page asks for newer files
  e.respondWith((async () => (await (await caches.open(CACHE)).match(key(f))) || fetch(e.request))());
});
