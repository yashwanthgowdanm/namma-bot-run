// Headless check: node tools/play.mjs <script.json-ish js file>  - steps the clock without drawing, then draws only the frames to look at.
import puppeteer from 'puppeteer-core'; import http from 'http'; import fs from 'fs'; import path from 'path';
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.png': 'image/png', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.woff2': 'font/woff2', '.mp3': 'audio/mpeg', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary' };
const srv = http.createServer((q, r) => { const f = path.join('docs', decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); if (!fs.existsSync(f)) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0); const port = srv.address().port;
export async function open({ w = 960, h = 540, q = 'high', mobile = false } = {}) {
  const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'], protocolTimeout: 900000 });
  const p = await b.newPage(); await p.setViewport({ width: w, height: h, hasTouch: mobile, isMobile: mobile }); const logs = []; p.on('console', (m) => { if (['error', 'warn'].includes(m.type())) logs.push(m.type() + ': ' + m.text().slice(0, 900)); }); p.on('pageerror', (e) => logs.push('PAGEERROR ' + (e.stack || e).slice(0, 900)));
  await p.evaluateOnNewDocument((q, LOOK) => { try { localStorage.setItem('namma-bot-run-updates', '{"seen":999}'); if (!localStorage.getItem('namma-bot-run-1')) localStorage.setItem('namma-bot-run-1', JSON.stringify({ set: { q, look: LOOK, music: .7, sfx: .9, shake: true, intro: true }, seen: true, coins: 1500 })); } catch {} }, q, process.env.LOOK || 'future');
  await p.evaluateOnNewDocument(() => { const f = window.fetch.bind(window); window.fetch = (u, o) => String(u).includes('open-meteo') ? (window.__asked = (window.__asked || 0) + 1, Promise.resolve(new Response(JSON.stringify(Array.from({ length: 14 }, (_, i) => ({ current: { temperature_2m: 20 + i, weather_code: [63, 3, 0][i % 3], cloud_cover: [90, 90, 5][i % 3] } })))))) : f(u, o); });   // a made-up sky, so tests need no internet
  await p.evaluateOnNewDocument(() => {
    // find a control wherever the home page now keeps it: on the page itself, in Mode or in More
    window.$m = (q) => { const u = __game.ui, on = /=(show|shop|missions|play|swap|modes|more)\]/.test(q) ? 'menu' : /=(settings|help|install|gpu)\]/.test(q) ? 'more' : 'modes'; if (u.cur !== on) u.show(on); return [...document.querySelectorAll('#' + on + ' ' + q)].find((e) => e.offsetParent !== null) || null; };
  });
  if (process.env.GEO) await p.evaluateOnNewDocument(() => { globalThis.__geo = {}; });
  await p.goto(`http://localhost:${port}/${process.env.QS || ''}`); await p.waitForFunction(() => (window.__game && window.__game.ui?.cur === 'menu') || /could not/.test(document.querySelector('#ltxt')?.textContent), { timeout: 240000 });
  await p.evaluate(() => { const G = window.__game; G.hold = true; G.test = true; const R = G.gfx.render.bind(G.gfx); G.adv = (n, dt = 1 / 30) => { G.gfx.render = () => {}; for (let i = 0; i < n; i++) G.frame(dt); G.gfx.render = R; }; G.draw = () => { G.frame(1 / 60); }; });
  const shot = async (f, n = 1) => { await p.evaluate((n) => { for (let i = 0; i < n; i++) window.__game.draw(); }, n); await p.screenshot({ path: f }); };
  return { b, p, logs, port, shot, ev: (f, ...a) => p.evaluate(f, ...a), end: async () => { await b.close(); srv.close(); } };
}
