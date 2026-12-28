"""Sixteen surfaces that repeat without a seam, painted by code. Each is one square picture:
   red = light and dark, green = height (for bumps), blue = where the second colour goes (mortar, moss, stains, gilding)."""
import numpy as np, os, sys
from PIL import Image
N = 1024
Y, X = np.mgrid[0:N, 0:N] / N
def noise(seed, beta=2., lo=1, hi=512, ax=1., ay=1.):
    """Noise with a chosen roughness that wraps round at the edges."""
    r = np.random.default_rng(seed); f = np.fft.fftfreq(N) * N; fx, fy = np.meshgrid(f * ax, f * ay); k = np.hypot(fx, fy); k[0, 0] = 1
    a = np.where((k >= lo) & (k <= hi), k ** (-beta / 2), 0); z = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) * a).real; z -= z.mean(); return z / z.std()
def n01(z, k=.25): return np.clip(.5 + z * k, 0, 1)
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cells(nx, ny, off=0., jx=0., jy=0., seed=1):
    """Courses of blocks: distance to the nearest joint, and a number for each block. off shifts every other course."""
    r = np.random.default_rng(seed); wx = np.cumsum(np.r_[0, 1 + (r.random((ny, nx)) - .5).T.reshape(nx, ny).T[0] * 0]) if False else None
    v = Y * ny; row = np.floor(v).astype(int); fy = v - row; hw = 1 + (r.random(ny) - .5) * jy; u = X * nx + (row % 2) * off + r.random(ny)[row] * (jx > 0); col = np.floor(u).astype(int); fx = u - col
    if jx:   # joints that wander from block to block
        J = (r.random((ny, nx)) - .5) * jx; a = J[row, col % nx]; b = J[row, (col + 1) % nx]; left = fx < a; right = fx >= 1 + b; col2 = np.where(left, col - 1, np.where(right, col + 1, col)); a2 = J[row, col2 % nx]; b2 = J[row, (col2 + 1) % nx]; fx = u - col2; dl, dr = fx - a2, 1 + b2 - fx; col = col2
    else: dl, dr = fx, 1 - fx
    d = np.minimum(np.minimum(dl, dr) / nx, np.minimum(fy, 1 - fy) / ny); idn = r.random((ny, nx))[row, col % nx]; return d, idn, dl / nx, fy / ny, row, col % nx
def voro(n, seed, sx=1., k=2, jitter=.9):
    """Rounded stones: distance to the first and second nearest of n*n scattered points."""
    r = np.random.default_rng(seed); g = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1) + .5 + (r.random((n, n, 2)) - .5) * jitter) / n; val = r.random((n, n)); cx, cy = (X * n).astype(int), (Y * n).astype(int); D = []; V = []
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            ix, iy = (cx + dx) % n, (cy + dy) % n; p = g[iy, ix]; ux = X - p[..., 0]; uy = Y - p[..., 1]; ux -= np.round(ux); uy -= np.round(uy); D.append(np.hypot(ux * sx, uy)); V.append(val[iy, ix])
    D = np.stack(D); V = np.stack(V); o = np.argsort(D, 0)[:2]; d = np.take_along_axis(D, o, 0); return d[0] * n, d[1] * n, np.take_along_axis(V, o[:1], 0)[0]
def drips(seed, k=1.): return n01(noise(seed, 1.6, 2, 120, 1., 9.), .3 * k)    # rain marks: long up and down, narrow across
fine = noise(3, .6, 60, 500)

def plaster():
    big, mid = noise(11, 2.6, 1, 30), noise(12, 1.8, 6, 90); patch = st(1.25, 1.5, noise(13, 2.8, 2, 60)); crack = st(.035, 0, abs(noise(14, 2.6, 3, 70))) * st(.7, 1.3, noise(15, 2.4, 1, 12))
    lum = .62 + .035 * big + .03 * mid + .018 * fine - .07 * patch - .16 * crack; return lum, .5 + .05 * mid + .035 * fine - .12 * patch - .3 * crack, np.clip(.55 * st(.5, 1., drips(16)) * n01(big) + .55 * patch + .4 * crack, 0, 1)
def brick():
    d, i, *_ = cells(10, 24, .5, .0, seed=2); d = d + noise(21, 1.2, 8, 200) * .0007; m = st(.0052, .0022, d); lum = .5 + .2 * i + .03 * noise(22, 1.2, 10, 300) + .02 * fine + .1 * (i > .86); return np.where(m > .5, .72 + .03 * fine, lum), (1 - m) * .5 + .25 + .05 * noise(23, 1.2, 10, 300), m
def ashlar():
    d, i, *_ = cells(5, 8, .5, .35, seed=3); d = d + noise(31, 1.4, 6, 200) * .0009; m = st(.0055, .0015, d); lum = .5 + .16 * i + .045 * noise(32, 1.4, 6, 300) + .035 * fine; h = st(.001, .012, d) * .55 + .2 + .05 * noise(33, 1.1, 10, 400); return lum - .2 * m, h, np.clip(m * .7 + .5 * st(.45, .95, drips(34)) * n01(noise(35, 2.5, 1, 20)), 0, 1)
def rubble():
    a, b, i = voro(11, 4, .8); e = b - a + noise(41, 1.4, 8, 200) * .02; m = st(.16, .05, e); lum = .46 + .24 * i + .06 * noise(42, 1.6, 6, 300) + .03 * fine; return np.where(m > .5, .74 + .03 * fine, lum), st(.02, .5, e) * .7 + .1 + .04 * noise(43, 1.2, 12, 400), m
def concrete():
    d, i, dx, dy, *_ = cells(2, 2, 0, seed=5); j = st(.0032, .001, d); hx, hy = (X * 4 % 1 - .5) / 4, (Y * 4 % 1 - .5) / 4; hole = st(.006, .0035, np.hypot(hx, hy)); pores = st(1.9, 2.4, noise(51, .8, 40, 300)); lum = .6 + .05 * i + .045 * noise(52, 2.4, 1, 60) + .02 * fine - .2 * j - .3 * hole - .16 * pores
    return lum, .55 - .35 * j - .4 * hole - .2 * pores + .04 * noise(53, 1.6, 4, 100), np.clip(st(.4, .95, drips(54)) * n01(noise(55, 2.6, 1, 16), .4), 0, 1)
def planks():
    k = 8; u = X * k; c = np.floor(u).astype(int); f = u - c; r = np.random.default_rng(6); s = r.random(k)[c]; g = noise(61, 1.5, 3, 300, .09, 1); ring = np.sin((g * 1.3 + s * 9 + f * 3) * 5); e = np.minimum(f, 1 - f) / k; end = np.minimum(abs((Y + s) % .5), .5 - abs((Y + s) % .5)); m = st(.004, .001, np.minimum(e, end)); lum = .5 + .15 * s + .07 * ring + .05 * g + .02 * fine; return lum - .28 * m, .6 - .5 * m + .06 * ring + .05 * g, m
def tiles():
    nx, ny = 8, 7; v = Y * ny; row = np.floor(v).astype(int); fy = v - row; u = X * nx; col = np.floor(u).astype(int); f = u - col; i = np.random.default_rng(7).random((ny, nx))[row, col]; wave = .5 + .5 * np.cos((f - .28) * 2 * np.pi); rib = np.exp(-((f - .8) / .06) ** 2); lap = st(.16, .0, fy); moss = st(.7, 1.5, noise(71, 2.2, 2, 80))
    return .46 + .2 * i + .12 * wave - .3 * lap - .12 * st(.05, 0, f) + .03 * fine + .02 * noise(72, 1.5, 6, 200), .25 + .4 * wave + .2 * rib + .25 * fy - .2 * lap, np.clip(moss * .8 + .15 * lap, 0, 1)
def shutter():
    s = Y * 16 % 1; w = .5 + .5 * np.cos((s - .35) * 2 * np.pi); rust = st(1.2, 2., noise(81, 2., 2, 120)); scr = st(2.2, 2.8, noise(82, 1., 20, 400, .1, 1)); return .5 + .2 * w - .2 * st(.1, 0, s) + .015 * fine + .1 * scr, .2 + .7 * w, np.clip(rust * .8 + .3 * st(.6, 1, drips(83)), 0, 1)
def rock():
    a, b, i = voro(4, 9, .9); big = noise(91, 2.5, 1, 40); cr = st(.05, 0, abs(noise(92, 2.7, 1, 60))) * .8; lay = np.sin((Y * 7 + .5 * noise(93, 2.8, 1, 8) * .12) * 2 * np.pi) * .5; lich = st(1.1, 1.9, noise(94, 1.8, 3, 160)); spot = noise(95, .7, 50, 420)
    return .56 + .07 * big + .035 * spot - .2 * cr + .025 * lay, .5 + .14 * big - .35 * cr + .05 * spot + .05 * noise(96, 1.4, 8, 200), np.clip(lich * .7 + .6 * st(.62, 1., drips(97, 1.2)) * n01(big), 0, 1)
def bark():
    a = noise(101, 1.7, 2, 260, .22, 1.6); r = 1 - abs(a) * .8; g = st(.35, .95, r); return .34 + .34 * n01(a, .33) + .02 * fine - .1 * g, .15 + .7 * n01(a, .33), np.clip(st(1., 1.9, noise(102, 2.1, 2, 70)), 0, 1)
def frieze():
    """Temple walls: bands of lotus petals, a row of figures in niches, and beads."""
    h = np.full((N, N), .35); v = Y * 2 % 1; cols = 7; u = X * cols; f = u - np.floor(u) - .5; q = v
    def band(a, b): return (q >= a) & (q < b)
    def loc(a, b): return (q - a) / (b - a)
    t = loc(0, .1); h = np.where(band(0, .1), .62 + .25 * np.sin(t * np.pi), h)                                     # base mould
    t = loc(.1, .2); p = abs((X * 21) % 1 - .5) * 2; h = np.where(band(.1, .2), .3 + .5 * st(0, .25, (1 - p ** 2.2) * .95 - t + .05), h)      # lotus petals
    t = loc(.2, .74); bx = abs(f); pil = st(.36, .39, bx); topa = .82 - .35 * bx ** 2 * 4; niche = st(.0, .03, .35 - bx) * st(0, .03, topa - t); body = np.maximum.reduce([st(1, .6, np.hypot(f / .06, (t - .70) / .055)), st(1, .7, np.hypot(f / .10, (t - .50) / .15)), st(1, .7, np.hypot((f + .045) / .04, (t - .2) / .2)), st(1, .7, np.hypot((f - .05) / .04, (t - .2) / .2)), st(1, .6, np.hypot((abs(f) - .13) / .035, (t - .5) / .1)), st(1, .7, np.hypot(f / .13, (t - .05) / .045)), st(1, .8, np.hypot(f / .045, (t - .775) / .035))])
    h = np.where(band(.2, .74), .55 + .22 * pil - .42 * niche + .55 * body * niche, h)
    t = loc(.74, .84); h = np.where(band(.74, .84), .4 + .45 * st(1, .3, np.hypot(((X * 28) % 1 - .5) * 2, (t - .5) * 2)), h)                    # beads
    t = loc(.84, 1); a = abs((X * 14) % 1 - .5) * 2; h = np.where(band(.84, 1), .72 - .35 * st(.6, .9, np.hypot(a, t * 1.2)), h)                   # little arches
    h = np.clip(h + .03 * noise(111, 1.5, 6, 200) + .02 * fine, 0, 1); gy, gx = np.gradient(h); return np.clip(.3 + .42 * h + (gy * 5) + .03 * noise(112, 1.8, 4, 160), 0, 1), h, np.clip(st(.45, .15, h) * .8 + .4 * st(.5, 1, drips(113)), 0, 1)
def tilefloor():
    d, i, *_ = cells(4, 4, 0, seed=12); m = st(.0035, .0012, d); v = abs(noise(121, 2.4, 1, 60)); return .62 + .08 * i - .05 * st(.12, 0, v) - .22 * m + .008 * fine, .6 - .4 * m, m
def panel():
    d, i, *_ = cells(2, 2, 0, seed=13); m = st(.005, .0025, d); return .62 + .04 * i - .4 * m + .012 * noise(131, 2.6, 1, 20), .6 - .5 * m, np.clip(.5 * st(.6, 1, drips(132)), 0, 1)
def laterite():
    d, i, *_ = cells(5, 11, .5, .25, seed=14); m = st(.006, .002, d); pit = st(1.1, 1.9, noise(141, 1.1, 24, 240)); lum = .5 + .16 * i + .05 * noise(142, 1.6, 4, 200) + .03 * fine - .22 * pit; return np.where(m > .5, .6 + .03 * fine, lum), .6 - .45 * m - .3 * pit + .05 * fine, np.clip(m * .8 + .5 * st(.8, 1.6, noise(143, 2.2, 2, 60)), 0, 1)
def straw():
    a = noise(151, .9, 6, 400, .12, 1.4); b = noise(152, 1., 6, 400, .1, 1.2); lay = Y * 8 % 1; return .5 + .11 * a + .08 * b - .2 * st(.12, 0, lay), .4 + .2 * a + .3 * lay * .5, np.clip(st(1., 2., noise(153, 2, 2, 60)), 0, 1)
def turf():
    a = noise(161, 1.2, 12, 420, 1.2, .7); b = noise(162, 2.4, 2, 60); s = st(.9, 1.6, noise(163, 2.2, 3, 90)); return .5 + .12 * a + .06 * b, .5 + .22 * a, np.clip(s, 0, 1)
ORDER = ['plaster', 'brick', 'ashlar', 'rubble', 'concrete', 'planks', 'tiles', 'shutter', 'rock', 'bark', 'frieze', 'tilefloor', 'panel', 'laterite', 'straw', 'turf']
if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = os.path.join(root, 'docs/assets/surf'); os.makedirs(out, exist_ok=True); pick = sys.argv[1:] or ORDER; tot = 0
    for n in pick:
        a = [np.clip(np.broadcast_to(q, (N, N)), 0, 1) for q in globals()[n]()]; im = Image.fromarray((np.stack(a, -1)[::-1] * 255 + .5).astype(np.uint8)); p = f'{out}/{n}.webp'; im.save(p, quality=90, method=6); im.save(f'/tmp/sf_{n}.png'); tot += os.path.getsize(p); print(n, os.path.getsize(p) // 1024, 'KB')
    print('total', tot // 1024, 'KB')
