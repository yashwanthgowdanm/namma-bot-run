import { Game } from './game.js';
addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); window.__install = e; const u = window.__game?.ui; if (u?.cur === 'menu') u.r_menu(); }); addEventListener('appinstalled', () => { window.__install = null; });
if ('serviceWorker' in navigator && location.protocol === 'https:') addEventListener('load', () => setTimeout(() => navigator.serviceWorker.register('sw.js').catch(() => {}), 1500));
import { save } from './save.js';
const NO3D = 'This game needs 3D graphics (WebGL 2), and this browser has it switched off or does not have it. Try an up-to-date Chrome, Edge, Firefox or Safari, and make sure graphics acceleration is on in its settings.';
const make = () => { try { return new Game(document.getElementById('c')); } catch (e) { console.error(e); document.getElementById('ui').innerHTML = `<div class="scr on" id="load"><div class="bx"><div class="logo"><small>ನಮ್ಮ ಬಾಟ್ ರನ್</small>Namma Bot Run</div><p>${NO3D}</p></div></div>`; throw e; } };
const G = make(); window.__game = G; G.save = save; G.snd.vol = { music: save.set.music, sfx: save.set.sfx };
G.load((p, t) => G.ui.progress(p, t)).catch((e) => { console.error(e); G.ui.fail('The game could not start. It needs WebGL 2; try an up-to-date Chrome, Edge, Firefox or Safari.'); });

