// Bundle src/ to docs/game.js and stamp every file address with a content hash, so browsers never mix old and new files.
import { build } from 'esbuild'; import fs from 'fs'; import crypto from 'crypto'; import path from 'path'; import { words } from './kn.mjs';
const K = words(); if (K.bad.length) { console.error(K.bad.join('\n')); process.exit(1); } fs.writeFileSync('docs/assets/kn.json', JSON.stringify(K.D));
const h = crypto.createHash('sha1'); const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => a.name < b.name ? -1 : 1).forEach((e) => { const f = path.join(d, e.name); e.isDirectory() ? walk(f) : h.update(e.name).update(fs.readFileSync(f)); });
walk('src'); walk('docs/assets'); h.update(fs.readFileSync('docs/style.css')); h.update(fs.readFileSync('tools/news.json')); const v = h.digest('hex').slice(0, 8);
await build({ entryPoints: ['src/main.js'], bundle: true, minify: true, format: 'esm', target: 'es2022', outfile: 'docs/game.js', define: { BUILD: JSON.stringify(v) }, logLevel: 'warning' });
let t = fs.readFileSync('docs/index.html', 'utf8'); t = t.replace(/style\.css(\?v=\w+)?"/, `style.css?v=${v}"`).replace(/game\.js(\?v=\w+)?"/, `game.js?v=${v}"`); fs.writeFileSync('docs/index.html', t); console.log('build', v, (fs.statSync('docs/game.js').size / 1024 | 0) + ' KB');

// version.json lists every file with its content hash and size. The game compares it with what is saved on the device and downloads only what changed.
const list = {}; const add = (f) => { const b = fs.readFileSync('docs/' + f); list[f] = [crypto.createHash('sha1').update(b).digest('hex').slice(0, 10), b.length]; }; const each = (d) => fs.readdirSync('docs/' + d, { withFileTypes: true }).forEach((e) => { const f = d + '/' + e.name; e.isDirectory() ? each(f) : /\.glb$|icon-mask|icon-512/.test(f) || add(f); }); add('index.html'); add('game.js'); add('style.css'); each('assets');
const N = JSON.parse(fs.readFileSync('tools/news.json', 'utf8')), old = fs.existsSync('docs/version.json') ? JSON.parse(fs.readFileSync('docs/version.json', 'utf8')) : {}; fs.writeFileSync('docs/version.json', JSON.stringify({ build: v, n: N.n, t: old.build === v ? old.t : Date.now(), news: N.news, files: list }));
fs.copyFileSync('tools/sw.js', 'docs/sw.js');
