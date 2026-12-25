// Bundle src/ to docs/game.js and stamp every file address with a content hash, so browsers never mix old and new files.
import { build } from 'esbuild'; import fs from 'fs'; import crypto from 'crypto'; import path from 'path';
const h = crypto.createHash('sha1'); const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => a.name < b.name ? -1 : 1).forEach((e) => { const f = path.join(d, e.name); e.isDirectory() ? walk(f) : h.update(e.name).update(fs.readFileSync(f)); });
walk('src'); walk('docs/assets'); h.update(fs.readFileSync('docs/style.css')); const v = h.digest('hex').slice(0, 8);
await build({ entryPoints: ['src/main.js'], bundle: true, minify: true, format: 'esm', target: 'es2022', outfile: 'docs/game.js', define: { BUILD: JSON.stringify(v) }, logLevel: 'warning' });
let t = fs.readFileSync('docs/index.html', 'utf8'); t = t.replace(/style\.css(\?v=\w+)?"/, `style.css?v=${v}"`).replace(/game\.js(\?v=\w+)?"/, `game.js?v=${v}"`); fs.writeFileSync('docs/index.html', t); console.log('build', v, (fs.statSync('docs/game.js').size / 1024 | 0) + ' KB');

// Offline play: the service worker keeps one copy of every file and, after an update, fetches only the files that changed.
const list = {}; const add = (f) => (list[f] = crypto.createHash('sha1').update(fs.readFileSync('docs/' + f)).digest('hex').slice(0, 10)); const each = (d) => fs.readdirSync('docs/' + d, { withFileTypes: true }).forEach((e) => { const f = d + '/' + e.name; e.isDirectory() ? each(f) : /\.glb$|icon-mask|icon-512/.test(f) || add(f); }); add('game.js'); add('style.css'); each('assets');
fs.writeFileSync('docs/sw.js', fs.readFileSync('tools/sw.js', 'utf8').replace('__BUILD__', JSON.stringify(v)).replace('__FILES__', JSON.stringify(list)));
