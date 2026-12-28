"""Original soundtrack and sound effects, fully synthesised. Raga Hamsadhwani (S R2 G3 P N3), Adi tala, 126 bpm."""
import numpy as np, os, json, subprocess
from scipy.signal import fftconvolve, butter, sosfilt
SR = 44100; BPM = 126.; B = 60 / BPM; BEATS = 128; N = int(round(BEATS * B * SR)); rng = np.random.default_rng(7)
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs', 'assets'); SA = 146.83
SC = [0, 2, 4, 7, 11]
def hz(d, o=0): return SA * 2 ** (o + d // 5 + SC[d % 5] / 12)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def T(d): return np.arange(int(d * SR)) / SR
IR = [rng.standard_normal(int(2.2 * SR)) * np.exp(-T(2.2) * 3.4) for _ in 'LR']; IR = [hp(lp(i, 5200), 260) / np.sqrt(np.sum(i ** 2)) * 1.0 for i in IR]
class Stem:
    def __init__(s): s.d = np.zeros((2, N + SR * 6)); s.w = np.zeros((2, N + SR * 6))
    def add(s, x, t, g=1., pan=0., wet=.2):
        i = int(t * SR) % N; x = x[:s.d.shape[1] - i]; l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
        s.d[0, i:i + len(x)] += x * g * l; s.d[1, i:i + len(x)] += x * g * r; s.w[0, i:i + len(x)] += x * g * wet * l; s.w[1, i:i + len(x)] += x * g * wet * r
    def out(s):
        y = s.d + np.stack([fftconvolve(s.w[c], IR[c])[:s.d.shape[1]] for c in (0, 1)]); z = y[:, :N].copy(); tail = y[:, N:]; z[:, :tail.shape[1]] += tail; return z
def veena(f0, dur, vel=1., slide=None, vib=0., bright=1.):
    t = T(dur + 1.1); f = np.full(len(t), f0)
    if slide: f = f0 + (slide - f0) * np.exp(-t / .045)          # gamaka: arrive from a neighbouring swara
    if vib: f = f * 2 ** (vib / 12 * np.sin(2 * np.pi * 5.6 * t) * np.clip((t - .1) * 5, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR; y = np.zeros(len(t))
    for n in range(1, 17):
        if f0 * n > 15000: break
        a = (1 / n ** .85) * abs(np.sin(n * np.pi * .13)) * (1.25 if n in (3, 4, 5, 6) else 1) * bright ** (n / 6); y += a * np.sin(n * ph * (1 + .00004 * n * n) + n) * np.exp(-t * (1.5 + n * .42) * (1 + f0 / 900))
    y += .06 * hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 90); y *= np.minimum(1, t / .0015); e = np.ones(len(t)); r = int(dur * SR); e[r:] = np.exp(-np.arange(len(t) - r) / SR * 9); return np.tanh(y * 1.3) * e * vel
def flute(f0, dur, vel=1., slide=None):
    t = T(dur + .16); f = np.full(len(t), f0); f = f0 + ((slide or f0) - f0) * np.exp(-t / .07); f *= 2 ** (.28 / 12 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .18) * 4, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + .34 * np.sin(2 * ph) + .17 * np.sin(3 * ph) + .05 * np.sin(4 * ph) + .09 * bp(rng.standard_normal(len(t)), f0 * .9, min(f0 * 3, 15000)); return y * np.clip(t / .05, 0, 1) * np.clip((dur + .16 - t) / .14, 0, 1) * vel * .5
def tanpura(f0, dur):
    t = T(dur); y = np.zeros(len(t))
    for n in range(1, 26):
        if f0 * n > 9000: break
        y += np.sin(2 * np.pi * f0 * n * t + n * n) / n ** .7 * np.exp(-((t - .12 - n * .045) ** 2) / (.18 + .03 * n)) * .8 + np.sin(2 * np.pi * f0 * n * t) / n ** 1.2 * np.exp(-t * (.8 + n * .1))
    return y * np.clip(t / .01, 0, 1) * np.clip((dur - t) / .4, 0, 1) * .3
def thom(v=1.): t = T(.5); f = 68 + 46 * np.exp(-t * 26); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5) * v + .1 * lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 60) * v
def nam(v=1., f=293.66, d=8.): t = T(.42); return (sum(a * np.sin(2 * np.pi * f * n * t) * np.exp(-t * (d + n * 3)) for n, a in ((1, .55), (2, 1.), (3, .5), (4, .22))) * .55 + .35 * hp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 150)) * v
def ta(v=1.): t = T(.09); return (bp(rng.standard_normal(len(t)), 700, 5200) * np.exp(-t * 75) * 1.5 + .5 * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 60)) * v
def ki(v=1.): t = T(.06); return bp(rng.standard_normal(len(t)), 350, 2300) * np.exp(-t * 95) * v * 1.5
def ghatam(v=1., hi=False): t = T(.2); f = 930 if hi else 560; return (np.sin(2 * np.pi * f * t) * np.exp(-t * 34) + .5 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 55) + .3 * hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 130)) * v * .6
def kick(v=1.): t = T(.36); f = 46 + 128 * np.exp(-t * 42); return np.tanh((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + .2 * hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 260)) * 1.7) * v
def clap(v=1.): t = T(.28); n = bp(rng.standard_normal(len(t)), 900, 7500); e = sum(np.exp(-np.maximum(t - q, 0) * (190 if i < 2 else 21)) * (t >= q) for i, q in enumerate((0, .011, .023))); return n * e * v * .55
def hat(v=1., o=False): t = T(.3 if o else .06); return hp(rng.standard_normal(len(t)), 7600, 3) * np.exp(-t * (13 if o else 78)) * v * .4
def cym(v=1.): t = T(.5); return sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((2093, 3171, 4630, 6120, 7411))) * np.exp(-t * 7) * v * .09
def saw(f0, t, cut):
    """Bright synth wave whose filter closes along cut(t)."""
    n = np.arange(1, max(2, int(9000 / f0)))[:46]; return sum(np.sin(2 * np.pi * f0 * k * t + k * .7) / k * np.exp(-(f0 * k / cut) ** 2) for k in n)
def bass(f0, dur, v=1.):
    t = T(dur + .05); cut = 260 + 2300 * np.exp(-t * 15); y = saw(f0 * .996, t, cut) + saw(f0 * 1.004, t, cut) + 1.1 * np.sin(2 * np.pi * f0 * t); return np.tanh(y * .9) * np.clip(t / .003, 0, 1) * np.clip((dur + .05 - t) / .05, 0, 1) * v * .5
def pluck(f0, dur, v=1., open_=1.):
    t = T(dur + .22); cut = 500 + 4200 * open_ * np.exp(-t * 11); return (saw(f0 * .997, t, cut) + saw(f0 * 1.003, t, cut)) * np.exp(-t * 7.5) * np.clip(t / .002, 0, 1) * v * .3
def swell(f0, dur):
    t = T(dur); cut = 300 + 2600 * (t / dur) ** 2; return sum(saw(f0 * 2 ** (d / 1200), t, cut) for d in (-11, 0, 9)) * np.clip(t / .5, 0, 1) * np.clip((dur - t) / .06, 0, 1) * .14

drone, drums, mrid, bas, lead = (Stem() for _ in range(5))
# drone: tanpura (P S' S' S) and a soft pad that follows the harmony
for i in range(BEATS // 4): [drone.add(tanpura(f, 3.2), (i * 4 + j) * B, .5, [-.4, .3, -.1, .2][j], .35) for j, f in enumerate((SA * 1.5 / 1, SA * 2, SA * 2, SA))]
CH = [(0, 2, 3), (0, 2, 3), (3, 4, 6), (0, 2, 3), (4, 6, 7), (3, 4, 6), (0, 2, 3), (3, 4, 6)] * 2; ROOT = [0, 0, 3, 0, 4, 3, 0, 3] * 2
for i, c in enumerate(CH):
    t = T(8 * B + .8); env = np.clip(t / .7, 0, 1) * np.clip((8 * B + .8 - t) / .8, 0, 1); trem = .72 + .28 * np.sin(2 * np.pi * t / (B / 1.) - .5) 
    for q in c:
        f = hz(q, 0)
        for k, p in ((-.5, -.8), (.5, .8), (0, 0)): f2 = f * 2 ** (k * .11 / 12); drone.add(lp(sum(np.sin(2 * np.pi * f2 * n * t + k * n) / n for n in range(1, 8)), 1500) * env * trem, i * 8 * B, .05, p, .5)
# mridangam: sarva-laghu with fills, ghatam answers, korvai at the end of every eighth bar
S16 = B / 4; pats = ["O.t.N.tkO.tkN.t.", "O.t.N.t.O.tkN.tk", "Otk.N.tkO.O.N.tk", "O.tkN.O.t.tkNtkt"]; kor = "O.tkNtk.O.tkNtk.O.tkNtk.OtkNOtkNOtkNOtkNOONNOtk"
def stroke(c, t, v): 
    if c == 'O': mrid.add(thom(v), t, .95, -.08, .06); mrid.add(ta(v * .5), t, .3, .1, .1)
    if c == 'N': mrid.add(nam(v), t, .5, .18, .16)
    if c == 't': mrid.add(ta(v), t, .42, .1, .12)
    if c == 'k': mrid.add(ki(v), t, .5, .02, .1)
for bar in range(BEATS // 4):
    if bar % 8 in (5, 6, 7) and bar % 16 > 8: continue
    for i, c in enumerate(pats[bar % 4]): stroke(c, (bar * 4) * B + i * S16 + rng.normal(0, .002), (.95 if i % 4 == 0 else .68) * rng.uniform(.88, 1.05))
for b8 in (1, 3):
    s0 = (b8 * 32 + 20) * B
    for i, c in enumerate(kor): stroke(c, s0 + i * S16, .75 + .25 * i / 48)
for bar in range(BEATS // 4): [mrid.add(ghatam(.8 if i % 3 else 1, h), (bar * 4 + i / 4) * B, .3, -.45, .2) for i, h in ((2, 0), (3, 1), (6, 0), (9, 1), (10, 0), (13, 0), (14, 1), (15, 1))]; mrid.add(cym(), (bar * 4) * B, .5, .5, .3); mrid.add(cym(.6), (bar * 4 + 2) * B, .4, .5, .3)
# electronic kit
for bt in range(BEATS):
    drums.add(kick(), bt * B, .95, 0, .02); [drums.add(hat(.55 + .3 * (k == 2), k == 2 and bt % 2), (bt + k / 4) * B, .6, .25 if k % 2 else -.2, .05) for k in range(4)]
    if bt % 2: drums.add(clap(), bt * B, .55, 0, .16)
    if bt % 32 > 27: [drums.add(clap(.35 + .12 * k), (bt + k / 4) * B, .5, .1, .12) for k in range(4)]
for b4 in range(4): t = T(3.0); drums.add(hp(rng.standard_normal(len(t)), 3500) * np.exp(-t * 1.6), b4 * 32 * B, .16, 0, .4); t = T(4 * B); drums.add(bp(rng.standard_normal(len(t)), 800, 9000) * (t / t[-1]) ** 2.4, (b4 * 32 + 28) * B, .2, 0, .3)
# bass: off-beat drive with octave jumps
for i, r in enumerate(ROOT):
    for bt in range(8): [bas.add(bass(hz(r, -2) * (2 if o else 1), d * B, .95), (i * 8 + bt + p) * B, .62, 0, .02) for p, d, o in (((.0, .2, 0), (.5, .22, 0), (.75, .2, 1)) if bt % 4 != 3 else ((0, .2, 0), (.25, .2, 0), (.5, .2, 1), (.75, .2, 0)))]
# arpeggio in the raga's own notes, passing left and right, opening up as each part builds
for i, c in enumerate(CH):
    up = [c[0], c[1], c[2], c[0] + 5, c[2], c[1] + 5, c[2], c[1]]
    for q in range(32): bas.add(pluck(hz(up[q % 8], 1 if (i // 2) % 2 else 0), S16, .9 if q % 4 == 0 else .62, .35 + .65 * ((i % 4) / 3)), (i * 8 + q / 4) * B, .15, .62 if q % 2 else -.62, .42)
for b4 in range(4): [bas.add(swell(hz(d, -1), 4 * B), (b4 * 32 + 28) * B, .3, p_, .35) for d, p_ in ((0, -.4), (2, .4), (3, 0))]
# lead line: (degree, beats); '-' rests. Degrees 0..4 = S R G P N, 5 = upper S
A = [(5, 1), (4, .5), (5, .5), (6, 1), (5, 1), (4, .5), (3, .5), (4, 1), (3, .5), (2, .5), (3, 1), (2, .5), (3, .5), (4, 1), (5, 1.5), ('-', .5), (5, .5), (6, .5), (7, 1), (6, .5), (5, .5), (4, 1), (5, .5), (4, .5), (3, 1), (2, .5), (1, .5), (2, .75), (3, .25), (2, .5), (1, .5), (0, 1.5), ('-', .5)]
A2 = [(7, 1), (6, .5), (7, .5), (8, 1), (7, .5), (6, .5), (7, .5), (6, .5), (5, 1), (4, .5), (5, .5), (6, 1), (5, .25), (6, .25), (7, .25), (6, .25), (5, .5), (4, .5), (5, 1.5), ('-', .5), (3, .5), (4, .5), (5, .5), (6, .5), (7, .75), (8, .25), (7, .5), (6, .5), (5, .5), (6, .25), (5, .25), (4, .5), (3, .5), (4, .5), (3, .5), (2, .5), (1, .5), (0, 1.5), ('-', .5)]
run = lambda s, k: [(d, .25) for d in s] * k
C_ = run([0, 1, 2, 3, 2, 3, 4, 5], 1) + run([4, 5, 6, 7, 6, 5, 4, 3], 1) + [(5, 1), (7, 1), (6, .5), (5, .5), (4, 1)] + run([5, 4, 3, 2, 3, 4, 5, 6], 1) + run([7, 6, 5, 4, 5, 4, 3, 2], 1) + [(3, .75), (4, .75), (5, .5), (5, 2)] + run([2, 3, 4, 3, 4, 5, 4, 5, 6, 5, 6, 7, 6, 7, 8, 7], 1) + [(8, 1), (7, .5), (6, .5), (5, 1), (4, .5), (3, .5)] + run([5, 5, 4, 5, 3, 5, 2, 5], 1) + [(1, .5), (2, .5), (0, 1)]
def play(seq, t0, inst, o, g, pan, w, trans=0):
    t = t0; prev = None
    for d, b in seq:
        if d != '-':
            f = hz(d, o); sl = hz(prev, o) if prev is not None and abs(prev - d) == 1 and b >= .5 else None; vel = .82 + .18 * (abs((t / B) % 1) < .05)
            y = inst(f, b * B * .97, vel, sl, .34 if b >= 1 else 0) if inst is veena else inst(f, b * B * .97, vel, sl); lead.add(y, t, g, pan, w); prev = d
        else: prev = None
        t += b * B
    return (t - t0) / B
print('phrase beats', [sum(b for _, b in q) for q in (A, A2, C_)])
play(A, 0, veena, 0, .34, -.12, .3); play(A2, 24 * B, veena, 0, .34, -.12, .3) if False else None
play(A2, 32 * B, veena, 0, .34, -.12, .3); play(A2, 32 * B, flute, 1, .1, .35, .45); play(C_, 64 * B, veena, 0, .33, -.12, .28); play(A, 96 * B, flute, 1, .2, .25, .5); play(A, 96 * B, veena, 0, .26, -.2, .3)
def save(x, fn, br='128k', ch=2):
    raw = (np.clip(x, -1, 1) * 32000).astype('<i2').T.tobytes(); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-b:a', br, os.path.join(OUT, fn)], input=raw, check=True)
stems = {n: s.out() for n, s in dict(drone=drone, drums=drums, mridangam=mrid, bass=bas, lead=lead).items()}; stems['lead'] *= 1.5; mix = sum(stems.values()); k = .82 / np.abs(mix).max() * 1.35; 
for n, x in stems.items(): y = np.tanh(x * k * 1.05); save(np.concatenate([y, y[:, :SR]], 1), f'm_{n}.mp3', '112k')
save(np.tanh(mix * k), '../../build/mix_preview.mp3', '160k'); print('loop seconds', N / SR, 'rms', {n: round(float(np.sqrt(np.mean((x * k) ** 2))), 3) for n, x in stems.items()})

# ------------------------------------------------------------------ sound effects sprite
E = {}
def env(t, a, d): return np.clip(t / a, 0, 1) * np.exp(-t * d)
def sweep(f0, f1, d, k=6): t = T(d); return np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * k)) / SR)
t = T(.3); E['jump'] = (sweep(240, 760, .3, 9) * env(t, .01, 11) * .4 + bp(rng.standard_normal(len(t)), 500, 3200) * env(t, .03, 14) * .5)
t = T(.22); E['land'] = lp(rng.standard_normal(len(t)), 700) * env(t, .002, 24) * 1.2 + np.sin(2 * np.pi * 82 * t) * env(t, .002, 22) * .8
t = T(.55); E['slide'] = bp(rng.standard_normal(len(t)), 900, 5200) * env(t, .04, 5) * .6
t = T(.2); E['lane'] = bp(rng.standard_normal(len(t)), 700, 2600) * np.sin(np.pi * t / .2) ** 2 * .55
t = T(.45); E['coin'] = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in ((1174.7, 9, .5), (2349.3, 12, .32), (3530, 17, .18), (5210, 25, .1)))
t = T(.5); E['token'] = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in ((880, 7, .5), (1318.5, 8, .4), (2637, 14, .2)))
c = np.zeros(int(.5 * SR)); [c.__setitem__(slice(i, i + 2600), c[i:i + 2600] + bp(rng.standard_normal(2600), 1200, 7500) * np.exp(-np.arange(2600) / SR * 55) * g) for i, g in ((0, 1), (3900, .7), (6500, .85), (10400, .5))]; t = T(.5); E['food'] = c + np.sin(2 * np.pi * np.cumsum(523 + 260 * (t > .16) + 260 * (t > .28)) / SR) * env(t, .01, 4) * .2
t = T(.75); E['steam'] = hp(bp(rng.standard_normal(len(t)), 1800, 9000), 1500) * np.clip(t / .16, 0, 1) * np.exp(-np.maximum(t - .2, 0) * 7) * .7 + sweep(300, 1250, .75, 3.2) * env(t, .12, 4.5) * .3
t = T(.7); E['battery'] = sum(np.sin(2 * np.pi * f * np.maximum(t - q, 0)) * np.exp(-np.maximum(t - q, 0) * 7) * (t >= q) for f, q in ((587, 0), (880, .08), (1174, .16), (1760, .24))) * .3 + sweep(120, 900, .7, 4) * env(t, .1, 5) * .18
t = T(1.0); E['power'] = sum(np.sin(2 * np.pi * f * np.maximum(t - q, 0) + .6 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-np.maximum(t - q, 0) * 4.4) * (t >= q) for f, q in ((587.3, 0), (740, .07), (880, .14), (1108.7, .21), (1174.7, .28), (1480, .35))) * .22
t = T(1.1); E['boost'] = bp(rng.standard_normal(len(t)), 300, 6000) * np.clip(t / .12, 0, 1) * np.exp(-t * 2.6) * .7 + np.tanh(3 * sweep(70, 320, 1.1, 3)) * env(t, .04, 3) * .28
t = T(.9); E['crash'] = np.tanh((lp(rng.standard_normal(len(t)), 2600) * env(t, .001, 7) * 2 + sweep(190, 42, .9, 12) * env(t, .001, 6) * 1.2 + sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * 8) for f in (613, 947, 1411, 2203)) * .16))
t = T(.45); E['stumble'] = np.tanh(lp(rng.standard_normal(len(t)), 1500) * env(t, .001, 17) * 1.5 + sweep(330, 110, .45, 9) * env(t, .002, 10) * .7)
def horn(fs, d, r=9): t = T(d); y = sum(np.tanh(2.6 * np.sin(2 * np.pi * f * t * (1 + .003 * np.sin(2 * np.pi * 31 * t)))) for f in fs); return bp(y, 260, 3600) * np.clip(t / .012, 0, 1) * np.clip((d - t) / .03, 0, 1) * .45
E['horn'] = np.concatenate([horn((392, 494), .13), np.zeros(int(.05 * SR)), horn((392, 494), .3)])
t = T(.34); f = 250 + 90 * np.exp(-t * 30) - 70 * np.clip(t - .2, 0, 1) * 6; ph = 2 * np.pi * np.cumsum(f) / SR; pk = bp(np.tanh(4 * np.sin(ph)) + .5 * np.sin(2 * ph), 300, 2400) * np.clip(t / .015, 0, 1) * np.clip((.34 - t) / .06, 0, 1) * .8; E['ponk'] = np.concatenate([pk, np.zeros(1800), pk * .9])
def babble(notes, d=.085):
    o = []
    for f in notes: t = T(d * rng.uniform(.8, 1.3)); g = f * (1 + .12 * np.sin(2 * np.pi * rng.uniform(4, 9) * t + rng.random() * 6)); ph = 2 * np.pi * np.cumsum(g) / SR; s = np.tanh(1.8 * np.sin(ph) + .8 * np.sin(2 * ph)); fm = rng.choice([700, 1000, 1500, 2200]); o.append((bp(s, fm * .6, fm * 1.5) * 1.4 + s * .16) * np.clip(t / .008, 0, 1) * np.clip((t[-1] - t) / .02, 0, 1)); o.append(np.zeros(int(.012 * SR)))
    return np.concatenate(o) * .7
E['say1'] = babble([420, 520, 480, 640, 760]); E['say2'] = babble([700, 560, 620, 470, 380, 420]); E['say3'] = babble([380, 380, 540, 820, 880, 700]); E['sad'] = babble([620, 540, 430, 330, 260], .15); E['happy'] = babble([520, 660, 780, 660, 880, 1040, 1180], .08)
t = T(1.1); cl = np.zeros(len(t)); 
for i in range(11): j = int(rng.uniform(0, .75) ** 1.3 * SR); q = T(.25); f = rng.uniform(500, 2600); cl[j:j + len(q)] += (np.sin(2 * np.pi * f * q) * np.exp(-q * 22) + .5 * np.sin(2 * np.pi * f * 2.76 * q) * np.exp(-q * 30) + .4 * lp(rng.standard_normal(len(q)), 2500) * np.exp(-q * 60)) * rng.uniform(.2, .6)
E['clatter'] = np.tanh(cl)
t = T(.8); E['splash'] = bp(rng.standard_normal(len(t)), 500, 6500) * env(t, .01, 6) * .9 + sum(np.sin(2 * np.pi * np.cumsum(rng.uniform(400, 1200) * (1 + 2 * np.maximum(t - q, 0))) / SR) * np.exp(-np.maximum(t - q, 0) * 35) * (t >= q) for q in rng.uniform(.05, .4, 7)) * .12
t = T(1.0); w = .5 - .5 * np.cos(2 * np.pi * np.arange(len(t)) / len(t)); g_ = bp(rng.standard_normal(len(t)), 2200, 8000) * .5 + sum(np.sin(2 * np.pi * f * t) for f in (1850, 2790, 4100)) * .1 * (1 + .5 * np.sin(2 * np.pi * 23 * t)); E['grind'] = g_ * .6
t = T(3.2); E['thunder'] = np.tanh(lp(rng.standard_normal(len(t)), 190, 3) * 7 * (np.exp(-t * 1.3) * (1 + .8 * np.sin(2 * np.pi * 2.3 * t + 1) * np.exp(-t))) + bp(rng.standard_normal(len(t)), 300, 2000) * np.exp(-t * 14) * .9) * np.clip((3.2 - t) / .8, 0, 1)
t = T(3.0); n = rng.standard_normal(len(t) + 8820); r_ = bp(n, 700, 9000) * .3 + lp(n, 500) * .3; f_ = np.linspace(0, 1, 8820); r_[8820 + len(t) - 8820 - 0:][:8820] = r_[len(t):len(t) + 8820] * np.sqrt(1 - f_) + r_[:8820] * np.sqrt(f_) if len(r_[len(t):len(t) + 8820]) == 8820 else 0; E['rain'] = r_[8820:8820 + len(t)]
t = T(.5); E['turn'] = bp(rng.standard_normal(len(t)), 300, 4200) * np.sin(np.pi * t / .5) ** 1.5 * .9 + sweep(180, 540, .5, 5) * np.sin(np.pi * t / .5) * .15
t = T(.07); E['click'] = np.sin(2 * np.pi * 1320 * t) * env(t, .002, 70) * .6 + ki(.3)[:len(t)][:len(t)].copy().__add__(0) if len(ki(.3)) >= len(t) else np.sin(2 * np.pi * 1320 * t) * env(t, .002, 70) * .7
fan = np.zeros(int(1.9 * SR)); [fan.__setitem__(slice(int(q * SR), int(q * SR) + len(y)), fan[int(q * SR):int(q * SR) + len(y)] + y) for q, y in ((q, veena(hz(d, 1), .3, .5)[:int(.9 * SR)]) for d, q in ((0, 0), (2, .1), (3, .2), (4, .3), (5, .4), (7, .52), (5, .52)))]; E['fanfare'] = fan
t = T(2.6); E['train'] = (lp(rng.standard_normal(len(t)), 420) * 1.6 + bp(rng.standard_normal(len(t)), 900, 3000) * .25 + .2 * np.sin(2 * np.pi * np.cumsum(620 - 90 * t / 2.6) / SR)) * np.sin(np.pi * t / 2.6) ** 1.5 * (.8 + .2 * np.sin(2 * np.pi * 5 * t))
t = T(1.3); f = 128 + 34 * np.sin(np.pi * np.clip(t / 1.2, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(n * ph) / n for n in range(1, 18)); E['moo'] = (bp(y, 220, 620) * 1.3 + bp(y, 900, 1300) * .3) * np.sin(np.pi * np.clip(t / 1.3, 0, 1)) ** .7 * .8
def bark(f0): t = T(.16); f = f0 * (1 + .7 * np.exp(-((t - .03) / .03) ** 2)); ph = 2 * np.pi * np.cumsum(f) / SR; return (bp(sum(np.sin(n * ph) / n for n in range(1, 12)), 500, 2300) + .4 * bp(rng.standard_normal(len(t)), 700, 3000)) * np.sin(np.pi * t / .16) ** .6
E['bark'] = np.concatenate([bark(330), np.zeros(4000), bark(300)])
t = T(.9); E['star'] = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 5) for f in (1174.7, 1480, 1760, 2349)) * .2
t = T(.9); E['down'] = np.tanh(2 * sweep(520, 95, .9, 3)) * env(t, .01, 3) * .35
t = T(.12); E['step'] = lp(rng.standard_normal(len(t)), 1300) * env(t, .001, 50) * .8 + np.sin(2 * np.pi * 130 * t) * env(t, .001, 48) * .3
# "ayyo!" from somebody on the footpath: a voice made of a buzzing source and four moving mouth shapes, a - i - o
t = T(.52); f = 215 * (1 + .22 * np.sin(np.pi * np.clip(t / .2, 0, 1)) - .26 * np.clip((t - .24) / .28, 0, 1)) * (1 + .012 * np.sin(2 * np.pi * 6 * t)); ph = np.cumsum(f) / SR % 1; src = (np.where(ph < .6, np.sin(np.pi * ph / .6) ** 2, 0) - .3) + .05 * rng.standard_normal(len(t)); src = np.diff(src, prepend=0) * 6
def mouth(x, F, B):   # formants that move through the word, filtered in short overlapping frames
    n = 512; h = n // 2; w = np.hanning(n); y = np.zeros(len(x) + n); fr = np.fft.rfftfreq(n * 4, 1 / SR)
    for i in range(0, len(x) - n, h):
        k = i / len(x); H = sum(g / (1 + ((fr - np.interp(k, [q[0] for q in F], [q[1][j] for q in F])) / (B[j] / 2)) ** 2) for j, g in enumerate((1., .7, .28, .14))); y[i:i + n] += np.fft.irfft(np.fft.rfft(x[i:i + n] * w, n * 4) * H, n * 4)[:n]
    return y[:len(x)]
y = mouth(src, [(0, (780, 1250, 2550, 3500)), (.2, (760, 1350, 2550, 3500)), (.36, (330, 2250, 2950, 3600)), (.5, (420, 1500, 2600, 3400)), (.66, (520, 920, 2450, 3300)), (1, (430, 800, 2400, 3300))], (110, 130, 190, 260)); E['ayyo'] = y * np.clip(t / .025, 0, 1) * np.clip((.52 - t) / .14, 0, 1) * (1 - .35 * np.exp(-((t - .19) / .035) ** 2))
def spoken(n, f0=1.):   # words made from Kannada phonetics (audio/say.py), so that they are said the Kannada way: short a, a held yy, long o
    x = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice', n + '.npy')).astype(float) / 32768; i = np.arange(0, len(x) - 1, .5 * f0); return bp(np.interp(i, np.arange(len(x)), x), 110, 8200) * 1.2
E['ayyo'] = spoken('ayyo')
E['beep'] = np.concatenate([horn((622, 784), .07), np.zeros(int(.045 * SR)), horn((622, 784), .16)])   # autos and scooters
t = T(.34); E['thump'] = np.tanh(2.2 * sweep(118, 46, .34, 13) * np.exp(-t * 15)) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 34) * 1.1 + bp(rng.standard_normal(len(t)), 1800, 5200) * np.exp(-t * 60) * .22   # a metal body meets the road
# ---- sounds of each area, each made with its own dice so the older effects never change
r2 = np.random.default_rng(21)
def nz(t): return r2.standard_normal(len(t))
def ring(x, n):   # make a texture loop without a seam: its end fades into its own beginning
    f = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(f) + x[-n:] * np.sqrt(1 - f); return y
def tone(f, t, a=.012, r=.03): return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(t / a, 0, 1) * np.clip((t[-1] - t) / r, 0, 1)
def gap(d): return np.zeros(int(d * SR))
t = T(2.8); E['tbell'] = sum(a * np.sin(2 * np.pi * 523 * m * t + i) * np.exp(-t * d) for i, (m, a, d) in enumerate(((.5, .5, 1.1), (1, 1, 1.5), (1.19, .55, 2), (1.5, .4, 2.6), (2.01, .5, 3), (2.74, .28, 4.4), (3.76, .16, 6), (5.4, .1, 9)))) + .3 * hp(nz(t), 3000) * np.exp(-t * 140)
def koo(k): t = T(.42); x = t / .42; return tone(np.where(x < .3, 760 + 60 * x, 780 + (720 + 90 * k) * np.clip((x - .3) / .55, 0, 1) ** .7), t, .03, .08) * (.55 + .45 * x)
E['koel'] = np.concatenate([q for k in range(4) for q in (koo(k) * (.6 + .13 * k), gap(.24))])   # the koel climbs a little with every call
def caw(): t = T(.33); f = (470 + 130 * np.sin(np.pi * t / .33)) * (1 + .05 * lp(nz(t), 90) * 3); ph = 2 * np.pi * np.cumsum(f) / SR; return bp(np.tanh(3 * np.sin(ph)) * (1 + .7 * np.sin(2 * np.pi * 63 * t)) + .5 * nz(t), 800, 3200) * np.sin(np.pi * t / .33) ** .6
E['crow'] = np.concatenate([caw(), gap(.2), caw(), gap(.17), caw() * .8])
def chirp(f0, f1, d): t = T(d); return tone(f0 + (f1 - f0) * (t / d) ** 2 + 260 * np.sin(2 * np.pi * 34 * t), t, .006, .02)
E['sparrow'] = np.concatenate([q for f, g_, d, w in ((3600, 4700, .07, .05), (4300, 3500, .06, .09), (3700, 4900, .08, .04), (4600, 3600, .06, .16), (3500, 4400, .07, .05), (4200, 3300, .08, .02)) for q in (chirp(f, g_, d), gap(w))])
t = T(2.0); E['cricket'] = sum(a * np.sin(2 * np.pi * f * t) * np.clip(np.sin(2 * np.pi * p * t) * 3, 0, 1) * (np.sin(2 * np.pi * q * t + o) > -.25) for f, p, q, o, a in ((4300, 30, 1.5, 0, 1), (4720, 36, 2, 2, .6), (3910, 28, 1, 4, .5)))
t = T(2.4); f = np.interp(t, (0, 1.1, 1.5, 2.4), (1, 1, .94, .93)); E['thorn'] = np.tanh(sum(lp(np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(k * f) / SR)), 2600) for k in (277, 330, 415, 554)) * .7) * np.clip(t / .09, 0, 1) * np.clip((2.4 - t) / .7, 0, 1) * (1 - .55 * np.clip((t - 1.3) / .5, 0, 1))
E['chime'] = np.concatenate([sum(np.sin(2 * np.pi * k * m * T(.42)) * np.exp(-T(.42) * (5 + m)) * a for m, a in ((1, 1), (2, .3), (3, .12))) for k in (880, 1108.7, 1318.5)] + [sum(np.sin(2 * np.pi * 1760 * m * T(.8)) * np.exp(-T(.8) * (4 + m)) * a for m, a in ((1, 1), (2, .2)))])
def voice(f, t):   # a throat: buzz, a little breath, a little shake
    f = f * (1 + .013 * np.sin(2 * np.pi * 5.8 * t) + .004 * lp(nz(t), 30) * 8); ph = np.cumsum(f) / SR % 1; return np.where(ph < .6, np.sin(np.pi * ph / .6) ** 2, 0) - .3 + .04 * nz(t)
AA, OO, UU, II = (760, 1200, 2550, 3500), (480, 880, 2500, 3350), (330, 760, 2300, 3300), (310, 2300, 2950, 3600); BW = (100, 120, 180, 240)
def word(d, f, F, on=.03, off=.07): t = T(d); return mouth(voice(np.interp(t / d, [q[0] for q in f], [q[1] for q in f]), t), F, BW) * np.clip(t / on, 0, 1) * np.clip((d - t) / off, 0, 1)
def pop(lo, hi, d=.03): t = T(d); return bp(nz(t), lo, hi) * np.exp(-t * 90) * .5
E['hoovu'] = np.concatenate([spoken('hoovu'), gap(.22), spoken('hoovu', 1.05), gap(.05)])   # "hoovu!", flowers
kp = lambda f: np.concatenate([pop(900, 2600), word(.27, [(0, f), (.6, f * 1.12), (1, f * 1.05)], [(0, AA), (1, AA)], .012, .03), gap(.05), pop(500, 1500, .02), word(.17, [(0, f * 1.18), (1, f * .94)], [(0, II), (1, II)], .012, .05)])
E['kaapi'] = np.concatenate([spoken('kaapi'), gap(.1), spoken('kaapi', 1.04), gap(.12), spoken('kaapi', .95), gap(.05)])   # "kaapi, kaapi, kaapi!"
def ding(): t = T(.16); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 16) for f in (2480, 3720, 5230))
E['cbell'] = np.concatenate([ding(), ding(), ding(), gap(.12), ding(), ding(), ding() * .8])
t = T(6.4); E['waves'] = ring(lp(nz(t), 900) * (.25 + np.sin(np.pi * (t % 3.0) / 3.0) ** 3) + hp(lp(nz(t), 6000), 1400) * .3 * np.exp(-((t % 3.0 - 1.7) / .55) ** 2), int(.4 * SR))
def crowd(d, n, seed):
    q = np.random.default_rng(seed); y = np.zeros(int(d * SR))
    for _ in range(n):
        L = q.uniform(.14, .5); t = T(L); f = q.choice([118, 135, 150, 205, 230, 255]) * q.uniform(.9, 1.1); a, b = (((760, 1200, 2550, 3500), (480, 880, 2500, 3350), (330, 760, 2300, 3300), (310, 2300, 2950, 3600), (520, 1700, 2500, 3500))[i] for i in q.integers(0, 5, 2)); x = mouth(voice(np.linspace(f, f * q.uniform(.85, 1.15), len(t)), t), [(0, a), (1, b)], BW) * np.sin(np.pi * t / L) ** .5; j = int(q.uniform(0, d - L) * SR); y[j:j + len(x)] += x / max(1e-6, np.abs(x).max()) * q.uniform(.2, 1)
    return y
E['murmur'] = ring(lp(crowd(4.4, 120, 5), 2300) + lp(nz(T(4.4)), 500) * .12, int(.4 * SR))
def reed(f, d, sl=None): t = T(d); g = np.full(len(t), float(f)); g = f + ((sl or f) - f) * np.exp(-t / .05); g = g * 2 ** (.35 / 12 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - .12) * 6, 0, 1)); ph = 2 * np.pi * np.cumsum(g) / SR; y = sum(a * np.sin(n * ph) for n, a in enumerate((.6, .9, 1, .8, .62, .45, .33, .22, .15, .1), 1)); return (y + .05 * bp(nz(t), 1500, 6000)) * np.clip(t / .025, 0, 1) * np.clip((d - t) / .05, 0, 1) * .2
E['nada'] = lp(np.concatenate([reed(hz(d, 1), b, hz(p, 1)) for d, b, p in ((4, .22, 3), (5, .5, 4), (6, .18, 5), (5, .18, 6), (4, .3, 5), (3, .22, 4), (4, .22, 3), (5, .9, 4))]), 3400)
t = T(1.9); E['cooker'] = (bp(nz(t), 2200, 9000) * .5 + np.sin(2 * np.pi * np.cumsum(2650 + 160 * np.clip(t / .3, 0, 1) + 40 * np.sin(2 * np.pi * 17 * t)) / SR) * .5) * np.clip(t / .25, 0, 1) * np.clip((1.9 - t) / .5, 0, 1)
t = T(5.0); E['plane'] = (lp(nz(t), 420) * 2.2 + bp(nz(t), 500, 2200) * .5 + .12 * np.sin(2 * np.pi * np.cumsum(1500 - 620 * t / 5) / SR)) * np.sin(np.pi * t / 5) ** 2
t = T(.62); E['tick'] = np.concatenate([tone(np.full(int(.07 * SR), 1568.), T(.07), .004, .03), gap(.05), tone(np.full(int(.16 * SR), 2093.), T(.16), .004, .1)])
E['ayyayyo'] = spoken('ayyayyo')
pos = .1; idx = {}; out = [np.zeros(int(.1 * SR))]
for n_, x in E.items(): x = np.nan_to_num(np.asarray(x, float)); x = x / max(1e-6, np.abs(x).max()) * .85; idx[n_] = [round(pos, 4), round(len(x) / SR, 4)]; out += [x, np.zeros(int(.09 * SR))]; pos += len(x) / SR + int(.09 * SR) / SR
save(np.concatenate(out)[None], 'sfx.mp3', '96k', 1); json.dump(dict(loop=N / SR, sfx=idx), open(os.path.join(OUT, 'audio.json'), 'w')); print(len(E), 'effects', round(pos, 1), 's')

# ------------------------------------------------------------------ three more kinds of music, same length and key, to choose in Settings
rng = r2; carn, folk, reedS, syn = (Stem() for _ in range(4))
def violin(f0, d, v=1., sl=None):
    t = T(d + .1); f = f0 + ((sl or f0) - f0) * np.exp(-t / .06); f = f * 2 ** (.26 / 12 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - .15) * 5, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(n * ph + n) / n ** .95 * (1.5 if n in (2, 3, 5) else 1) for n in range(1, 20) if f0 * n < 11000); y = bp(y, 260, 5200) + .035 * bp(nz(t), 1500, 6000); return y * np.clip(t / .045, 0, 1) * np.clip((d + .1 - t) / .09, 0, 1) * v * .3
def morsing(v, k): t = T(.24); y = saw(SA, t, 5200.); c = 700 + 1500 * k; return bp(y, c * .8, c * 1.35) * np.exp(-t * 11) * v
def kanjira(v=1.): t = T(.22); f = 95 + 90 * np.exp(-t * 14); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 13) + .28 * hp(nz(t), 6000) * np.exp(-t * 26)) * v
def tune(stem, seq, t0, inst, o, g, pan, w):
    t = t0; prev = None
    for d, b in seq:
        if d != '-': stem.add(inst(hz(d, o), b * B * .96, .85 + .15 * (abs((t / B) % 1) < .05), hz(prev, o) if prev is not None and 0 < abs(prev - d) <= 2 else None), t, g, pan, w); prev = d
        else: prev = None
        t += b * B
# Carnatic: a violin that shadows the veena a third away and answers it, with morsing and kanjira keeping time
sh = lambda q, k: [(d if d == '-' else max(0, d - k), b) for d, b in q]
tune(carn, sh(A, 0), 0, violin, 0, .2, .4, .35); tune(carn, sh(A2, 2), 32 * B, violin, 0, .24, .4, .35); tune(carn, sh(C_, 0), 64 * B, violin, 0, .2, .4, .3); tune(carn, sh(A, 0), 96 * B, violin, 1, .15, .4, .4)
for bar in range(BEATS // 4):
    for i, c in enumerate('x.xxx.x.xx.xx.xx' if bar % 2 else 'x..xx.x.x..xx.x.'):
        if c == 'x': carn.add(morsing(.9 if i % 4 == 0 else .55, (i * 5 % 7) / 7), (bar * 4 + i / 4) * B, .2, -.5, .15)
    for i in ((0, 6, 8, 14) if bar % 4 < 3 else (0, 3, 6, 8, 10, 12, 13, 14, 15)): carn.add(kanjira(1 if i % 8 == 0 else .7), (bar * 4 + i / 4) * B, .5, .3, .15)
# Folk: big dollu drums, tamate, brass cymbals and claps in a rolling three; a reed pipe sings a tune in Mohana with a harmonium under it
MO = [0, 2, 4, 7, 9]; mz = lambda d, o=0: SA * 2 ** (o + d // 5 + MO[d % 5] / 12)
def dollu(v=1.): t = T(.62); f = 62 + 58 * np.exp(-t * 30); return np.tanh((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.2) * 1.5 + lp(nz(t), 1200) * np.exp(-t * 46) * .8) * 1.3) * v
def rim(v=1.): t = T(.12); return (bp(nz(t), 900, 4200) * np.exp(-t * 60) + .6 * np.sin(2 * np.pi * 330 * t) * np.exp(-t * 48)) * v
def tamate(v=1.): t = T(.2); return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((262, 22), (431, 30), (668, 40))) * .5 + hp(nz(t), 1500) * np.exp(-t * 55) * .6) * v
def jhanj(v=1., d=9): t = T(.6); return (sum(np.sin(2 * np.pi * f * t + f) for f in (3120, 4270, 5330, 6810, 8150)) * .16 + hp(nz(t), 6000) * .35) * np.exp(-t * d) * v
for bt in range(BEATS):
    q8 = bt % 8; tr = lambda k: (bt + k / 3) * B
    folk.add(dollu(1 if q8 % 2 == 0 else .75), tr(0), .85, -.15, .12)
    if q8 in (1, 3, 5): folk.add(dollu(.6), tr(2), .8, .15, .12)
    if q8 in (6, 7): [folk.add(dollu(.55 + .12 * k), tr(k), .7, .2, .12) for k in (1, 2)]
    [folk.add(rim(.8 if k else 1), tr(k), .4, .4, .1) for k in ((0, 2) if q8 % 2 else (1, 2))]
    if bt % 32 >= 4: [folk.add(tamate(1 if k == 0 else .6), tr(k), .32, -.55, .15) for k in ((0, 1, 2) if q8 in (3, 7) else (0, 2))]
    folk.add(jhanj(.8 if bt % 2 else .45), tr(0), .3, .55, .2)
    if bt % 2 and bt % 64 >= 32: folk.add(clap(1), tr(0), .5, -.2, .25)
F1 = [(5, 1), (5, 2 / 3), (6, 1 / 3), (7, 1), (6, 2 / 3), (5, 1 / 3), (4, 1), (5, 2 / 3), (4, 1 / 3), (3, 2), (3, 1), (3, 2 / 3), (4, 1 / 3), (5, 1), (4, 2 / 3), (3, 1 / 3), (2, 2 / 3), (3, 1 / 3), (4, 2 / 3), (2, 1 / 3), (3, 2)]
F2 = [(7, 1), (8, 2 / 3), (7, 1 / 3), (8, 1), (10, 1), (8, 2 / 3), (7, 1 / 3), (6, 2 / 3), (7, 1 / 3), (5, 2), (5, 2 / 3), (6, 1 / 3), (7, 2 / 3), (6, 1 / 3), (5, 1), (4, 1), (3, 2 / 3), (4, 1 / 3), (5, 2 / 3), (4, 1 / 3), (3, 2)]
def ftune(seq, t0, f, g, pan, w, o):
    t = t0; prev = None
    for d, b in seq: y = f(mz(d, o), b * B * .94, mz(prev, o) if prev is not None and prev != d else None); reedS.add(y, t, g, pan, w); prev = d; t += b * B
def pipe(f, d, sl): return flute(f, d, 1.2, sl)
for i, (s_, w_) in enumerate(((F1, 0), (F1, 0), (F2, 0), (F1, 1), (F2, 1), (F2, 2), (F1, 2), (F1, 0))):
    if w_ != 1: ftune(s_, i * 16 * B, reed, .52, -.1, .3, 0)
    if w_: ftune(s_, i * 16 * B, pipe, .5, .35, .4, 1)
def harm(f0, d): t = T(d); return sum(sum(np.sin(2 * np.pi * f0 * k * n * t + n) / n for n in range(1, 9)) for k in (1, 1.004, 2.002)) * np.clip(t / .06, 0, 1) * np.clip((d - t) / .08, 0, 1) * (.8 + .2 * np.sin(2 * np.pi * 5 * t)) * .1
for i in range(BEATS // 4):
    c = [(0, 2, 3), (0, 2, 3), (3, 4, 6), (0, 2, 3)][i // 2 % 4]
    for d in c: reedS.add(lp(harm(mz(d, 0), 3.7 * B), 2400), i * 4 * B, .16, .2 * (d % 3 - 1), .25)
    reedS.add(lp(harm(mz(c[0], -1), 3.7 * B), 900), i * 4 * B, .3, 0, .1)
# Electronic: a wide synth lead with echoes, chords that breathe with the kick drum, and a high sparkle
def sup(f0, d, v=1., sl=None):
    t = T(d + .12); cut = 1500 + 3600 * np.exp(-t * 5); f = f0; y = sum(saw(f * 2 ** (c / 1200), t, cut) for c in (-14, -5, 6, 13)); return y * np.clip(t / .008, 0, 1) * np.clip((d + .12 - t) / .11, 0, 1) * v * .16
for seq, t0, o, g in ((A, 32, 0, .5), (A2, 64, 0, .5), (C_, 96, 0, .42)):
    for k, (e, gg) in enumerate(((0, 1), (.75, .34), (1.5, .16))): tune(syn, seq, (t0 + e) * B, sup, o, g * gg, (0, .6, -.6)[k], .25)
for i, c in enumerate(CH):
    t = T(8 * B); duck = .18 + .82 * np.clip((t % B) / (B * .55), 0, 1) ** 1.4; op = 900 + 1700 * ((i % 4) / 3)
    for d in c: syn.add(sum(saw(hz(d, 0) * 2 ** (k / 1200), t, op) for k in (-9, 8)) * duck * np.clip((8 * B - t) / .05, 0, 1) * .11, i * 8 * B, 1, (d % 3 - 1) * .5, .3)
    if i % 4 > 1: [syn.add(pluck(hz(c[k % 3] + (5 if k % 4 == 3 else 0), 2), B / 4, .7, 1), (i * 8 + k / 4) * B, .1, .7 if k % 2 else -.7, .5) for k in range(32)]
for n, x, k in (('carn', carn, .5), ('folk', folk, .62), ('reed', reedS, .62), ('synth', syn, .62)):
    x = x.out(); y = np.tanh(x * k / np.sqrt(np.mean(x ** 2)) * .24 / .62 * 1.05); print(n, 'rms', round(float(np.sqrt(np.mean(y ** 2))), 3), 'peak', round(float(np.abs(y).max()), 2)); save(np.concatenate([y, y[:, :SR]], 1), f'm_{n}.mp3', '112k')
