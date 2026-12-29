/** Kannada for the whole game. The screens are written in English; here every piece of text that reaches the page is looked up and replaced.
 *  The words live in src/kn/*.txt, one "English|Kannada" pair on each line, with # for any number. */
import { ZONES } from './areas.js';
let D = null, on = false; const memo = new Map(), NUM = /\d+(?:,\d+)*(?:\.\d+)?(?::\d\d)*/g;
const P = {}; for (const k in ZONES) { const z = ZONES[k]; P[z.name] = z.kn; } Object.assign(P, { Mysuru: 'ಮೈಸೂರು', Hampi: 'ಹಂಪಿ', Coorg: 'ಕೊಡಗು', Mangaluru: 'ಮಂಗಳೂರು', 'Church St': 'ಚರ್ಚ್ ಸ್ಟ್ರೀಟ್', 'Ring Road': 'ರಿಂಗ್ ರೋಡ್', Airport: 'ವಿಮಾನ ನಿಲ್ದಾಣ', Shiradi: 'ಶಿರಾಡಿ', Yellapura: 'ಯಲ್ಲಾಪುರ', Bengaluru: 'ಬೆಂಗಳೂರು' });
const M = { Jan: 'ಜನವರಿ', Feb: 'ಫೆಬ್ರವರಿ', Mar: 'ಮಾರ್ಚ್', Apr: 'ಏಪ್ರಿಲ್', May: 'ಮೇ', Jun: 'ಜೂನ್', Jul: 'ಜುಲೈ', Aug: 'ಆಗಸ್ಟ್', Sep: 'ಸೆಪ್ಟೆಂಬರ್', Sept: 'ಸೆಪ್ಟೆಂಬರ್', Oct: 'ಅಕ್ಟೋಬರ್', Nov: 'ನವೆಂಬರ್', Dec: 'ಡಿಸೆಂಬರ್' };

/** Sentences with names or places inside them. t() translates a part; a part that is unknown leaves the sentence in English. */
const R = [
  [/^(\d+:\d\d) (AM|PM)$/, (t, c, h) => { const n = +c.split(':')[0] % 12; return `${h === 'AM' ? (n < 4 ? 'ರಾತ್ರಿ' : 'ಬೆಳಿಗ್ಗೆ') : n < 4 ? 'ಮಧ್ಯಾಹ್ನ' : n < 7 ? 'ಸಂಜೆ' : 'ರಾತ್ರಿ'} ${c}`; }],
  [/^(\d+) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)$/, (t, d, m) => `${d} ${M[m]}`],
  [/^(\d+)\. (.+)$/, (t, n, x) => t(x) && `${n}. ${t(x)}`], [/^(\d+), locked$/, (t, n) => `${n}, ಬೀಗ ಹಾಕಿದೆ`],
  [/^from (.+)$/, (t, x) => t(x) && `ಶುರು: ${t(x)}`], [/^to (.+)$/, (t, x) => { const y = t(x) || t(x.replace(/^the /, 'The ')); return y && `${y} ಕಡೆಗೆ`; }], [/^two minutes from (.+)$/, (t, x) => t(x) && `ಎರಡು ನಿಮಿಷ, ${t(x)}`],
  [/^(.+) today$/, (t, x) => t(x) && (/^ಇಂದಿನ/.test(t(x)) ? t(x) : `ಇಂದು ${t(x)}`)], [/^order (\d+)$/, (t, n) => `ಆರ್ಡರ್ ${n}`], [/^after (Kavya|Kiran|Buguri|Bhadra)$/, (t, x) => `${t(x)} ಹಿಂದೆ`],
  [/^Road Trip to (.+)$/, (t, x) => t(x) && `${t(x)} ಕಡೆಗೆ ಪ್ರಯಾಣ`], [/^Next: (.+)$/, (t, x) => t(x) && `ಮುಂದೆ: ${t(x)}`], [/^Welcome to (.+?)(!?)$/, (t, x, e) => t(x) && `ಸ್ವಾಗತ, ${t(x)}${e}`], [/^You Reached (.+)!$/, (t, x) => t(x) && `${t(x)} ತಲುಪಿದಿರಿ!`],
  [/^Caught on the Way to (.+)$/, (t, x) => t(x) && `${t(x)} ದಾರಿಯಲ್ಲಿ ಸಿಕ್ಕಿಬಿದ್ದಿರಿ`], [/^Caught on the Way Home$/, () => 'ಮನೆಯ ದಾರಿಯಲ್ಲಿ ಸಿಕ್ಕಿಬಿದ್ದಿರಿ'], [/^Caught Near (.+)$/, (t, x) => t(x) && `${t(x)} ಹತ್ತಿರ ಸಿಕ್ಕಿಬಿದ್ದಿರಿ`],
  [/^(.+) at (.+), (\d+) of (\d+) towns done$/, (t, w, p, a, b) => t(w) && t(p) && `${t(p)}: ${t(w)}, ${b} ರಲ್ಲಿ ${a} ಊರು ಮುಗಿದವು`], [/^(.+) at (.+), after ([\d,]+) of ([\d,]+) km$/, (t, w, p, a, b) => t(w) && t(p) && `${t(p)}: ${t(w)}, ${b} ರಲ್ಲಿ ${a} ಕಿ.ಮೀ ಆಗಿತ್ತು`],
  [/^(Stopped by .+|Stumbled .+|Missed a turn|You quit|Too low .+|Stopped to .+) at (.+)$/, (t, w, p) => t(w) && t(p) && `${t(p)}: ${t(w)}`], [/^Your (.+) reward is safe$/, (t, x) => t(x) && `${t(x)} ಬಹುಮಾನ ಜೋಪಾನವಾಗಿದೆ`],
  [/^(.+) is still waiting\.?$/, (t, x) => t(x) && `${t(x)} ಇನ್ನೂ ಕಾಯುತ್ತಿದೆ.`], [/^(.+) has it, (\d+)% unshaken(, but you were late)?\.$/, (t, w, n, l) => t(w) && `${t(w)} ಪಡೆದರು, ${n}% ಜೋಪಾನವಾಗಿದೆ${l ? ', ಆದರೆ ತಡವಾಯಿತು' : ''}.`],
  [/^You earned ([\d,]+) coins, and the next rescue is open: (.+)\.$/, (t, n, x) => t(x) && `${n} ನಾಣ್ಯ ಗಳಿಸಿದಿರಿ, ಮುಂದಿನ ನೆರವು ತೆರೆದಿದೆ: ${t(x)}.`], [/^([\d,]+) km through (\d+) places in ([\d:]+)\.$/, (t, k, n, c) => `${n} ಜಾಗಗಳ ಮೂಲಕ ${k} ಕಿ.ಮೀ, ${c} ಸಮಯದಲ್ಲಿ.`],
  [/^(.+) does this after a win and on your result picture\.$/, (t, x) => t(x) && `ಗೆದ್ದ ಮೇಲೆ ಮತ್ತು ಫಲಿತಾಂಶದ ಚಿತ್ರದಲ್ಲಿ ${t(x)} ಹೀಗೆ ಮಾಡುತ್ತಾರೆ.`], [/^(Kavya|Kiran|Buguri|Bhadra) for$/, (t, x) => `${t(x)}, ಬೆಲೆ`], [/^Unlock (.+)$/, (t, x) => t(x) && `${t(x)} ಬೀಗ ತೆರೆಯಿರಿ`],
  [/^Run Again uses a ticket to (.+), ([\d,]+) coins\.$/, (t, x, n) => t(x) && `ಮತ್ತೆ ಓಡಿದರೆ ${t(x)} ಟಿಕೆಟ್ ಬಳಕೆಯಾಗುತ್ತದೆ, ${n} ನಾಣ್ಯ.`], [/^Showing (.+) every day$/, (t, x) => t(x) && `ಪ್ರತಿದಿನ ${t(x)} ತೋರಿಸುತ್ತಿದೆ`], [/^Today: (.+)$/, (t, x) => t(x) && `ಇಂದು: ${t(x)}`],
  [/^Bengaluru now: (-?\d+)°, (\w+)$/, (t, n, x) => t(x) && `ಬೆಂಗಳೂರಿನಲ್ಲಿ ಈಗ: ${n}°, ${t(x)}`], [/^From$/, () => 'ಮಾಹಿತಿ:'], [/^Graphics, now (.+), (\d+)% sharpness$/, (t, x, n) => t(x) && `ಚಿತ್ರದ ಗುಣಮಟ್ಟ, ಈಗ ${t(x)}, ${n}% ಸ್ಪಷ್ಟತೆ`],
  [/^Digits found: (.+)$/, (t, x) => `ಸಿಕ್ಕ ಅಂಕಿಗಳು: ${x.replace(/blank/g, 'ಖಾಲಿ')}`], [/^(\d+) in a row now(?:, (\d+) at best)?\.$/, (t, a, b) => `ಈಗ ಸತತ ${a}${b ? `, ಅತ್ಯುತ್ತಮ ${b}` : ''}.`], [/^(\d) of 3 clues$/, (t, a) => `3 ರಲ್ಲಿ ${a} ಸುಳಿವು`],
  [/^Most orders cancelled in one run: (\d+)\.$/, (t, n) => `ಒಂದೇ ಓಟದಲ್ಲಿ ಅತಿ ಹೆಚ್ಚು ರದ್ದಾದ ಆರ್ಡರ್: ${n}.`], [/^Longest win: (\d+) days?\.$/, (t, n) => `ಅತಿ ಉದ್ದದ ಗೆಲುವು: ${n} ದಿನ.`], [/^Last checked (.+)$/, (t, x) => `ಕೊನೆಯ ಬಾರಿ ನೋಡಿದ್ದು ${x}`],
  [/^Unlock (.+) for ([\d,]+)$/, (t, x, n) => t(x) && `${t(x)} ಬೀಗ ತೆರೆಯಿರಿ, ${n}`], [/^Streak (\d+) days?, ([\d,]+) coins$/, (t, a, n) => `ಸರಣಿ ${a} ದಿನ, ${n} ನಾಣ್ಯ`], [/^(.+ Week): goal reached, ([\d,]+) coins$/, (t, x, n) => t(x) && `${t(x)}: ಗುರಿ ತಲುಪಿದಿರಿ, ${n} ನಾಣ್ಯ`],
  [/^against (.+)$/, (t, x) => `ಎದುರಾಳಿ: ${x}`], [/^Next: (.+), after one more run$/, (t, x) => t(x) && `ಮುಂದೆ: ${t(x)}, ಇನ್ನೊಂದು ಓಟದ ನಂತರ`], [/^The same road, and a see-through (.+) who runs as your friend did\.$/, (t, x) => t(x) && `ಅದೇ ದಾರಿ, ನಿಮ್ಮ ಗೆಳೆಯರಂತೆಯೇ ಓಡುವ ನೆರಳಿನ ${t(x)}.`], [/^See every landmark of (.+) to earn this outfit\.$/, (t, x) => t(x) && `ಈ ಉಡುಪಿಗಾಗಿ ‘${t(x)}’ ಗುಚ್ಛದ ಎಲ್ಲ ಹೆಗ್ಗುರುತುಗಳನ್ನು ನೋಡಿ.`],
  [/^(.+)'s goal$/, (t, x) => t(x)], [/^Badge Earned: (.+)$/, (t, x) => t(x) && `ಪದಕ ಸಿಕ್ಕಿತು: ${t(x)}`], [/^Streak (\d+) days?$/, (t, n) => `ಸರಣಿ ${n} ದಿನ`], [/^(\d+) turns? to the finish$/, (t, n) => `ಇನ್ನು ${n} ತಿರುವು`],
  [/^(.+), (\d+) km from (.+)$/, (t, a, n, b) => t(a) && t(b) && `${t(a)}, ${t(b)}ಿಂದ ${n} ಕಿ.ಮೀ`.replace('ುಿಂದ', 'ಿನಿಂದ')], [/^(.+), (\d+) km to (.+)$/, (t, a, n, b) => t(a) && t(b) && `${t(a)}, ${t(b)} ${n} ಕಿ.ಮೀ`], [/^([\d,]+) km to (.+)$/, (t, n, b) => t(b) && `${t(b)} ${n} ಕಿ.ಮೀ`], [/^(.+) to (.+), (\d+) areas, about ([\d.]+) km(.*)$/, (t, a, b, n, k, e) => t(a) && t(b) && `${t(a)} – ${t(b)}, ${n} ಪ್ರದೇಶ, ಸುಮಾರು ${k} ಕಿ.ಮೀ${e === '.' ? '.' : ''}`],
  [/^(.+) and Back$/, (t, x) => t(x) && `${t(x)}, ಹೋಗಿ ಬಂದಿರಿ`], [/^Reached (.+)$/, (t, x) => t(x) && `${t(x)} ತಲುಪಿದಿರಿ`], [/^Drop-Off Point: (.+)$/, (t, x) => t(x) && `ತಲುಪಿಸುವ ಜಾಗ: ${t(x)}`], [/^(.+), Chapter (\d+) of (\d+)$/, (t, x, a, b) => t(x) && `${t(x)}, ಅಧ್ಯಾಯ ${a}/${b}`], [/^(.+), ready$/, (t, x) => t(x) && `${t(x)}, ಸಿದ್ಧ`], [/^(.+) today, (.+)$/, (t, x, y) => t(x) && t(y) && `${/^ಇಂದಿನ/.test(t(x)) ? '' : 'ಇಂದು '}${t(x)}, ${t(y)}`],
  [/^(.+), from (.+)$/, (t, a, b) => t(a) && t(b) && `${t(a)}, ಶುರು: ${t(b)}`], [/^(.+): (.+)$/, (t, a, b) => t(a) && t(b) && `${t(a)}: ${t(b)}`],
  [/^(.+) to (.+)$/, (t, a, b) => P[a] && P[b] && `${P[a]} – ${P[b]}`], [/^(.+)[!]$/, (t, x) => D[x] && `${D[x]}!`],
];
const look = (s) => { if (s in D) return D[s]; if (P[s]) return P[s]; const n = s.match(NUM); if (!n) return null; const k = s.replace(NUM, '#'), v = D[k]; if (!v) return null; let i = 0; return v.replace(/#(\d)?/g, (m, d) => d ? n[d - 1] ?? '' : n[i++] ?? ''); };
/** English to Kannada, or null when some part of it is unknown. */
export function kn(s) {
  if (!D || !s) return null; if (memo.has(s)) return memo.get(s); memo.set(s, null); let v = look(s) || (/^[-+]?[\d,.]+ m$/.test(s) ? s.slice(0, -1) + 'ಮೀ' : null); if (!v && !/[A-Za-z]{2}/.test(s)) v = s;
  if (!v) for (const [re, f] of R) { const m = re.exec(s); if (m) { v = f((x) => kn(x), ...m.slice(1)); if (v) break; } }
  if (!v && /[.!?] \S/.test(s)) { const p = s.split(/(?<=[.!?]) (?=\S)/).map((x) => kn(x) || (/\.$/.test(x) && kn(x.slice(0, -1)) ? kn(x.slice(0, -1)) + '.' : null)); if (p.every(Boolean)) v = p.join(' '); }
  if (!v && /\.$/.test(s)) { const x = kn(s.slice(0, -1)); if (x) v = x + '.'; }
  if (!v && s.includes(', ')) { const p = s.split(', '), a = []; let i = 0; while (i < p.length) { let j = p.length, w = null; for (; j > i; j--) { if (i === 0 && j === p.length) continue; const q = p.slice(i, j).join(', '); w = look(q) || (j === i + 1 ? kn(q) : null); if (w) break; } if (!w) { a.length = 0; break; } a.push(w); i = j; } if (a.length) v = a.join(', '); }
  if (memo.size > 6000) memo.clear(); memo.set(s, v || null); return v || null;
}
/** For text that is painted rather than written on the page, like the result card. */
export const tr = (s) => on ? kn(String(s)) || s : s;
const SKIP = 'script,style,bdi,button[lang],#zone small,#turn small,.stp b,.stp i', was = new WeakMap();
function text(n) { if (!on) return; const raw = n.data; if (raw === n._kn) return; const s = raw.replace(/\s+/g, ' ').trim(); if (!/[A-Za-z]{2}|\d m\b/.test(s) || n.parentElement?.closest(SKIP)) return; const v = kn(s); if (!v) { if (globalThis.__miss && !/^(OTP|KA 01.*)$/.test(s)) globalThis.__miss.add(s); return; } n._kn = raw.replace(raw.trim(), v); n._en = raw; n.data = n._kn; }
function attr(e) { for (const k of ['aria-label', 'title']) { const v = e.getAttribute(k); if (!v || !/[A-Za-z]{2}/.test(v)) continue; const w = kn(v); if (w) { const o = was.get(e) || {}; o[k] = [v, w]; was.set(e, o); e.setAttribute(k, w); } else globalThis.__miss?.add('@' + v); } }
function sweep(root) { if (root.nodeType === 3) { text(root); return; } if (root.nodeType !== 1 || root.matches(SKIP)) return; attr(root); const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); while (w.nextNode()) text(w.currentNode); for (const e of root.querySelectorAll('[aria-label],[title]')) attr(e); }
let eye = null;
/** Change the language of the page now, with no reload. The words are fetched the first time Kannada is chosen. */
export async function speak(lang, url = 'assets/kn.json') {
  if (lang !== 'kn') { if (!on) return true; on = false; document.documentElement.lang = 'en'; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); while (w.nextNode()) { const n = w.currentNode; if (n._kn !== undefined && n.data === n._kn) n.data = n._en; n._kn = undefined; } for (const e of document.querySelectorAll('[aria-label],[title]')) { const o = was.get(e); for (const k in o || {}) if (e.getAttribute(k) === o[k][1]) e.setAttribute(k, o[k][0]); } return true; }
  if (!D) try { const r = await fetch(url); if (!r.ok) return false; D = await r.json(); } catch { return false; } on = true; document.documentElement.lang = 'kn'; sweep(document.body);
  eye ||= new MutationObserver((L) => { if (!on) return; for (const m of L) { if (m.type === 'characterData') text(m.target); else if (m.type === 'attributes') attr(m.target); else for (const n of m.addedNodes) sweep(n); } }); eye.observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['aria-label', 'title'] }); return true;
}
export const isKn = () => on;
/** For the checks. */
export const teach = (d) => { D = d; on = true; memo.clear(); };
