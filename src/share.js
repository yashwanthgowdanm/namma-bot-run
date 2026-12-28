// A picture to send after a run: the runner in their outfit, with the result written underneath.
const N = (v) => Math.round(v).toLocaleString('en-IN');
import { tr } from './i18n.js';
export async function card(shot, r) {
  const W = 1080, H = 1350, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'), F = getComputedStyle(document.body).fontFamily; await document.fonts.ready;
  x.imageSmoothingQuality = 'high'; x.drawImage(shot, 0, 0, W, H);   // the frame was drawn for this shape and squeezed into the screen's
  let g = x.createLinearGradient(0, 610, 0, H); g.addColorStop(0, 'rgba(28,10,46,0)'); g.addColorStop(.3, 'rgba(28,10,46,.88)'); g.addColorStop(1, 'rgba(28,10,46,.97)'); x.fillStyle = g; x.fillRect(0, 0, W, H); g = x.createLinearGradient(0, 0, 0, 330); g.addColorStop(0, 'rgba(28,10,46,.8)'); g.addColorStop(1, 'rgba(28,10,46,0)'); x.fillStyle = g; x.fillRect(0, 0, W, 330);
  const t = (s, X, Y, px, wt, col, al = 'left', max = W - 140) => { s = tr(s); x.font = `${wt} ${px}px ${F}`; while (x.measureText(s).width > max && px > 20) x.font = `${wt} ${--px}px ${F}`; x.fillStyle = col; x.textAlign = al; x.fillText(s, X, Y); };
  t('Namma Bot Run', 70, 132, 74, 800, '#ffc800'); t(r.mode, 70, 188, 36, 500, '#fff');
  t(r.title, 70, 880, 62, 800, '#fff'); t(N(r.score), 66, 1032, 158, 800, '#ffc800'); const cols = [['Distance', `${N(r.dist)} m`], ['Coins', N(r.coins)], ['Difficulty', r.diff]]; cols.forEach(([a, b], i) => { const X = 70 + i * 320; t(a, X, 1118, 32, 500, '#cdbfe0', 'left', 300); t(b, X, 1168, 48, 800, '#fff', 'left', 300); });
  x.fillStyle = '#ffc800'; x.fillRect(70, 1216, W - 140, 4); t('Can you beat it?', 70, 1282, 40, 800, '#fff', 'left', 420); t(location.host + location.pathname.replace(/\/$/, ''), W - 70, 1280, 28, 500, '#cdbfe0', 'right', 520); return new Promise((ok) => c.toBlob(ok, 'image/png'));
}
/** Phones open their share sheet; elsewhere the picture is saved. */
export async function send(blob, text, name = 'namma-bot-run.png') {
  const f = new File([blob], name, { type: blob.type || 'image/png' }); if (navigator.canShare?.({ files: [f] })) { try { await navigator.share({ files: [f], text }); return 'shared'; } catch (e) { if (e.name === 'AbortError') return 'closed'; } }
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = f.name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); return 'saved';
}
