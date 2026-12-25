import { Game } from './game.js';
import { save } from './save.js';
const G = new Game(document.getElementById('c')); window.__game = G; G.snd.vol = { music: save.set.music, sfx: save.set.sfx };
G.load((p, t) => G.ui.progress(p, t)).catch((e) => { console.error(e); G.ui.fail('The game could not start. It needs WebGL 2; try an up-to-date Chrome, Edge, Firefox or Safari.'); });
