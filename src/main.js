import { Game } from './game.js';
addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); window.__install = e; const u = window.__game?.ui; if (u?.cur === 'menu') u.r_menu(); }); addEventListener('appinstalled', () => { window.__install = null; });
import { save } from './save.js'; import { up } from './update.js'; import { host } from './duo.js';
import { speak } from './i18n.js'; import { read } from './race.js';
const spoke = save.set.lang === 'kn' ? speak('kn', `assets/kn.json?v=${BUILD}`) : null;
const Q = new URLSearchParams(location.search), DUO = Q.get('duo'), PART = Q.get('p');
if (DUO && !PART) { host(Q); up.start().catch(() => {}); } else {
const NO3D = 'This game needs 3D graphics (WebGL 2), and this browser has it switched off or does not have it. Try an up-to-date Chrome, Edge, Firefox or Safari, and make sure graphics acceleration is on in its settings.';
const make = () => { try { return new Game(document.getElementById('c')); } catch (e) { console.error(e); document.getElementById('ui').innerHTML = `<div class="scr on" id="load"><div class="bx"><div class="logo"><small>ನಮ್ಮ ಬಾಟ್ ರನ್</small>Namma Bot Run</div><p>${NO3D}</p></div></div>`; if (spoke) spoke.then(() => speak('kn')); throw e; } };
const G = make(); window.__game = G; G.save = save; G.snd.vol = { music: save.set.mute ? 0 : save.set.music, sfx: save.set.sfx };
up.on = () => G.ui.updated(); if (PART) { document.body.classList.add('duopart'); G.duo = { p: +PART - 1 }; const w = Q.get('who'); if (save.skin[w] !== undefined) { save.who = w; save.got[w] = 1; save.skin[w] = +Q.get('skin') || 0; } save.mode = 'duo'; save.set.q = save.set.q === 'auto' ? 'auto' : save.set.q === 'ultra' ? 'high' : save.set.q; if (PART === '2') save.set.tune = 'none'; }
G.load((p, t) => G.ui.progress(p, t)).then(() => { if (PART) { G.ui.show('none'); G.duoReady = 1; } else { setTimeout(() => up.start(), 1200); if (location.hash.startsWith('#race=')) { const h = location.hash; history.replaceState(null, '', location.pathname + location.search); read(h).then((r) => { if (r && G.state === 'menu') G.ui.dare(r); }); } } }).catch((e) => { console.error(e); G.ui.fail('The game could not start. It needs WebGL 2; try an up-to-date Chrome, Edge, Firefox or Safari.'); });
}
