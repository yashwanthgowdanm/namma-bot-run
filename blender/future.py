"""Bengaluru, 2050, green and high-tech. Everything here is exported to future.glb on top of the original city:
  f_name   takes the place of a model            x_name   is added onto a model
so the Classic look only has to leave this file out. python3 blender/future.py [preview] [set ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import city; sys.modules['city'] = city
from city import *
from city import kit, P, K, curtain, GR
import city2, neon, cast
from neon import HG, holo, GLOW, flat, sign_h
from mathutils.bvhtree import BVHTree
WHT, CER, DK, GRF = P('#f3f3ec', .38), P('#dfe5e0', .4), St('#2a3138', .4, .4), St('#4a545c', .45, .3)
SOL, SOLF, TER, TIM = St('#15294d', .12, .5), St('#c4ccd2', .3, .8), P('#c4693d', .75), P('#b98553', .7)
MA, JA, PU, SI, TE = '#ffab2e', '#eafff2', '#a56bff', '#ff3d5a', '#3fe0c0'       # marigold, jasmine, metro purple, silk red, leaf teal
LF = ['#2f7a37', '#3f9142', '#5fae45', '#86c25a']; FL = ['#ff9f1a', '#ffd23f', '#ff5f8f', '#ffffff', '#b06be0']
TINT = '#33585c'


def tree(k, x, y, z, h, r, n=46, cols=LF, s=.34):
    k.tube([(x, y, z), (x + .06 * h, y, z + h * .5), (x, y, z + h * .72)], [.07 * h ** .5, .05 * h ** .5, .03], P('#6d5138', .9), 6); k.leaves((x, y, z + h * .8), (r, r, r * .7), n, s, cols, .4, .6)
def bed(k, x, y, z, w, d, n=24, fl=True):
    k.box((w, d, .3), (x, y, z + .15), CER, b=.04); k.leaves((x, y, z + .42), (w * .5, d * .5, .3), n, .22, LF + (FL[:3] if fl else []), .35, .3)
def solar(k, x, y, z, w, d, tilt=14):
    [k.box((.07, .07, .9 + (.35 if q > 0 else 0)), (x + p * w * .4, y + q * d * .36, z + .5), SOLF) for p in (-1, 1) for q in (-1, 1)]
    M = T(x, y, z + 1.18) @ R(tilt, 0, 0); k.box((w, d, .06), (0, 0, 0), SOLF, M=M); nx, ny = max(1, int(w / .95)), max(1, int(d / .95))
    [k.box((w / nx - .07, d / ny - .07, .03), (-w / 2 + (i + .5) * w / nx, -d / 2 + (j + .5) * d / ny, .045), SOL, M=M) for i in range(nx) for j in range(ny)]
def raincatch(k, x, y, z, h=2.6, r=1.3):
    k.lathe([(.09, 0), (.09, h * .55), (.16, h * .7), (r * .55, h * .86), (r, h), (r * .97, h + .02), (r * .5, h * .9), (.05, h * .76)], (x, y, z), WHT, 20); k.lathe([(.34, 0), (.36, .1), (.36, .8), (.3, .9), (0, .92)], (x + .1, y + .1, z), St('#7fc6d8', .08, .2), 16); k.torus(r, .03, (x, y, z + h), GLOW(TE, 1.4), 20, 5)
def pad(k, x, y, z, r=1.5):
    k.lathe([(r * .3, 0), (r * .3, .35), (r, .5), (r, .62), (0, .62)], (x, y, z), GRF, 24); k.torus(r * .93, .04, (x, y, z + .63), GLOW(MA, 2.2), 28, 5); k.torus(r * .5, .03, (x, y, z + .635), P('#ffffff', .5), 20, 5)
    k.box((.5, .4, .24), (x, y, z + .85), St('#ff6a13', .4), b=.05); [k.torus(.17, .02, (x + a * .36, y + b_ * .3, z + 1.03), DK, 12, 5) for a in (-1, 1) for b_ in (-1, 1)]


# ------------------------------------------------------------ real buildings, upgraded: whatever the roof and front allow
SKIP = {'tc4'}
def upgrades(KS=None):
    KS = KS or K; names = [n for n in KS if __import__('re').match(r'^(ma|ba|ch|mj|in|ko|mg|tc|mk|ml|my|hw|no|hs|bk)\d$|^toyshop$', n)]
    for q, n in enumerate(names):
        src = KS[n]; bv = BVHTree.FromPolygons(src.v, src.f); V = np.array(src.v); x0, x1 = V[:, 0].min(), V[:, 0].max(); y1 = V[:, 1].max(); top = V[:, 2].max(); k = kit('x_' + n, 900 + q); g = k.rng; H = {}
        for i in range(int(x0) + 1, int(x1)):
            for j in range(0, int(y1)):
                h = bv.ray_cast(Vector((i + .01, j + .53, top + 5)), Vector((0, 0, -1))); H[i, j] = (h[0].z, h[1].z) if h[0] else (-1, 0)
        def room(a, b_):     # a flat, empty a x b patch of roof
            c = []
            for (i, j), (z, nz) in H.items():
                cells = [H.get((i + p, j + r)) for p in range(a) for r in range(b_)]
                if all(cells) and z > 3 and all(abs(t[0] - z) < .16 and t[1] > .9 for t in cells): c.append((i + (a - 1) / 2, j + (b_ - 1) / 2 + .53, z, [(i + p, j + r) for p in range(a) for r in range(b_)]))
            if not c: return None
            c.sort(key=lambda t: (-round(t[2]), t[1] + g.random() * 3)); o = c[int(g.random() * min(4, len(c)))]; [H.__setitem__(p, (-1, 0)) for p in o[3]]; return o
        got = 0
        for a, b_, fn in ((4, 3, 's'), (2, 2, 'r'), (3, 3, 'p' if q % 2 else 't'), (4, 2, 'b'), (3, 2, 's'), (2, 2, 't'), (4, 1, 'b'), (2, 2, 't')):
            o = room(a, b_)
            if not o: continue
            x, y, z, _ = o; got += 1
            if fn == 's': solar(k, x, y, z, a - .3, b_ - .3)
            elif fn == 'r': raincatch(k, x, y, z, 2.3 + g.random(), 1.0)
            elif fn == 'p': pad(k, x, y, z, 1.35)
            elif fn == 't': bed(k, x, y, z, 1.7, 1.7, 10, False); tree(k, x, y, z + .3, 3.4 + g.random() * 1.8, 1.7, 56, s=.42)
            else: bed(k, x, y, z, a - .3, b_ * .8, 12 * a)
        # the front: hanging gardens, and the machines that keep an old building going
        fy = lambda x, z: (lambda h: h[0].y if h[0] else None)(bv.ray_cast(Vector((x, -6, z)), Vector((0, 1, 0)))); hi = max([t[0] for t in H.values()] + [6]); w = x1 - x0
        for z in np.arange(4.3, min(hi, 24) - .5, 3.1):
            for x in np.arange(x0 + 1.0, x1 - .8, 2.3):
                y = fy(x, z)
                if y is None or g.random() > .42: continue
                r = g.random()
                if r < .6: k.box((1.5, .42, .26), (x, y - .2, z - .2), CER, b=.03); k.leaves((x, y - .28, z + .06), (.8, .26, .24), 15, .17, LF + FL[:2], .4, .3); k.leaves((x, y - .4, z - .5), (.65, .1, .42), 10, .15, LF, .6, .2)
                elif r < .8: k.box((.8, .34, .56), (x, y - .17, z), CER, b=.05); k.cyl(.2, .03, (x - .13, y - .35, z), DK, 14, (90, 0, 0)); k.box((.1, .02, .1), (x + .28, y - .345, z + .14), GLOW(TE, 1.6)); k.tube([(x + .4, y - .1, z), (x + .62, y - .1, z), (x + .62, y - .1, z + 1.2)], .035, SOLF, 5)
                else: k.lathe([(0, .1), (.2, .14), (.36, .28), (.34, .3), (0, .16)], (x, y - .3, z), WHT, 16, (70, 0, 20)); k.tube([(x, y, z), (x, y - .3, z + .02)], .03, SOLF, 5)
        if n[:2] in ('ma', 'ba', 'mk', 'ch'): k.tube([(x0 + .3, -.12, 3.3), (x0 + .3, -.12, min(hi, 9))], .06, P('#c98a3a', .35, m=.8), 6); k.tube([(x0 + .3, -.12, 3.9), (x1 - .4, -.12, 3.9)], .045, P('#c98a3a', .35, m=.8), 6)
        if not k.f: k.box((.1, .1, .1), (0, 2, 1), DK)


# ------------------------------------------------------------ garden towers, sky bridges, platforms
def slab(k, r, z, y=8, w=None, d=None):
    if w: k.box((w, d, .42), (0, y, z), WHT, b=.12)
    else: k.lathe([(0, 0), (r, 0), (r + .12, .2), (r, .42), (0, .42)], (0, y, z), WHT, 24)
def towers():
    k = kit('gt1', 951); g = k.rng                      # stacked terraces, a tree on every balcony
    for i in range(13):
        z = i * 4.2; s = 1 - i * .028; w, d = 13 * s, 11 * s; k.box((w - 1.6, d - 1.6, 3.8), (0, 8, z + 2.1), P('#cfd8d2', .5)); curtain(k, 0, 8 - d / 2 + .74, z + .42, w - 1.7, 3.6, TINT, frames=False); [curtain(k, q * (w / 2 - .74), 8, z + .42, d - 1.7, 3.6, TINT, ry=90 * q, frames=False) for q in (1, -1)]; slab(k, 0, z + 4.0, 8, w + .8 * (i % 2), d + .8 * ((i + 1) % 2))
        for q in range(5):
            x = (-.44 + .22 * q) * w + g.random() * .5; k.leaves((x, 8 - d / 2 - .05, z + 5.0), (1.1, .7, .8), 11, .62, LF + ([FL[(i + q) % 5]] if q % 2 else []), .4, .4)
        for q in (1, -1): k.leaves((q * (w / 2), 8 + g.random() * 4 - 2, z + 5.0), (.7, 2.2, .8), 15, .62, LF, .4, .4)
    solar(k, 0, 8, 54.8, 7, 6); tree(k, -3.6, 5.6, 54.6, 5, 2.4, 40, s=.7); tree(k, 3.8, 10, 54.6, 4.2, 2.1, 34, s=.7)
    k = kit('gt2', 952); g = k.rng                      # round tower wrapped in a planted ramp, with a rain bowl on top
    k.lathe([(5.4, 0), (5.0, 26), (5.8, 58), (5.6, 62), (0, 62)], (0, 8, 0), P('#e4e9e2', .4), 28)
    for i in range(14): z = 2 + i * 4.2; k.lathe([(5.25, 0), (5.22, 2.9)], (0, 8, z), St(TINT, mat='uber', r=.08, m=.5), 28, cap=False)
    for i in range(96): a = i * .3; z = 2 + i * .62; r = 6.3; x, y = r * cos(a), 8 + r * sin(a); k.box((2.3, 1.5, .3), (x, y, z), WHT, (0, 0, math.degrees(a) + 90), b=.06); (k.leaves((x * 1.04, 8 + (y - 8) * 1.04, z + .6), (1.0, 1.0, .7), 9, .55, LF + [FL[i % 5]], .4, .4) if y < 11 else None)
    k.lathe([(1.2, 0), (1.5, 2.4), (5, 5), (10.5, 7.2), (10.3, 7.5), (4.6, 5.6), (0, 4.4)], (0, 8, 62), WHT, 32); k.torus(10.4, .14, (0, 8, 69.4), GLOW(TE, 2, True), 36, 5); k.lathe([(5.2, -.2), (5.2, 0), (0, 0)], (0, 8, 67.7), St('#5fb8c8', .04, .2), 24)
    k = kit('gt3', 953); g = k.rng                      # twin towers joined by a hanging garden
    for s, h in ((-1, 50), (1, 60)):
        k.box((7.2, 8.6, h), (s * 6.6, 6, h / 2), P('#d8c6ae' if s < 0 else '#e9ece6', .55), b=.4, seg=2); curtain(k, s * 6.6, 1.64, 1.2, 6.0, h - 3, TINT, frames=False); [curtain(k, s * 6.6 + q * 3.64, 6, 1.2, 7.2, h - 3, TINT, ry=90 * q, frames=False) for q in (1, -1)]
        for z in range(6, h - 2, 6): k.box((7.8, 1.5, .34), (s * 6.6, 1.1, z), WHT, b=.08); k.leaves((s * 6.6, .8, z + .55), (3.6, .55, .55), 26, .5, LF + FL[:3], .4, .3); k.leaves((s * 6.6, .5, z - .5), (3.4, .2, .7), 14, .42, LF, .6, .2)
        k.box((5.6, 6, .5), (s * 6.6, 6, h + .2), WHT, b=.1); (solar(k, s * 6.6, 6, h + .4, 5.6, 5) if s < 0 else pad(k, s * 6.6, 6, h + .4, 3))
    for z in (24, 38): k.box((7, 4, .6), (0, 6, z), WHT, b=.2, seg=2); [k.box((7, .08, .9), (0, 6 + q * 1.95, z + .8), St('#a9cfd2', .06, .3)) for q in (1, -1)]; k.leaves((0, 6, z + 1.1), (3.2, 1.4, .8), 34, .5, LF + FL[:2], .4, .4); k.leaves((0, 4.0, z - .8), (3.2, .3, 1.0), 22, .42, LF, .6, .2)
    k = kit('gt4', 954); g = k.rng                      # vertical farm: glass floors with rows of green under warm light
    for i in range(9):
        z = i * 4.6; k.box((14, 9, .4), (0, 6, z + 4.4), WHT, b=.1); k.box((13.2, 8.2, .1), (0, 6, z + 4.12), GLOW('#ffd9ff' if i % 2 else '#fff0c8', .9)); [k.box((.3, .3, 4.2), (x, y, z + 2.1), TIM) for x in (-6.7, 6.7, 0) for y in (1.8, 10.2)]
        for r in range(3): k.box((12.6, .9, .16), (0, 2.6 + r * 2.4, z + 1.1 + (r % 2) * 1.5), CER); k.leaves((0, 2.6 + r * 2.4, z + 1.5 + (r % 2) * 1.5), (6.2, .5, .35), 30, .4, [LF[(i + r) % 4], LF[(i + r + 1) % 4], ['#d7352b', '#ffd23f', '#8e44ad'][i % 3]], .3, .3)
    k.box((11, 7, .3), (0, 6, 41.8), WHT); solar(k, -2.8, 6, 41.9, 6, 6); raincatch(k, 4, 6, 41.9, 5, 2.4)
    k = kit('skybridge', 955)                           # footbridge between two towers, high above the street
    [k.lathe([(1.5, 0), (1.1, 6), (1.0, 17), (1.6, 19.5), (2.2, 20.2), (0, 20.2)], (s * 14, 0, 0), WHT, 20) for s in (1, -1)]; [k.leaves((s * 14, 0, 8 + q * 5), (1.35, 1.35, 1.6), 40, .4, LF + FL[:1], .4, .85) for s in (1, -1) for q in range(3)]
    k.box((28, 3.0, .5), (0, 0, 17.4), WHT, b=.15, seg=2); [k.box((28, .06, 1.1), (0, s * 1.45, 18.2), St('#a9cfd2', .06, .3)) for s in (1, -1)]; k.leaves((0, -1.5, 17.0), (13, .25, .8), 90, .32, LF + FL[:2], .6, .2); [k.box((26, .05, .06), (0, s * 1.52, 17.2), GLOW(MA, 2)) for s in (1, -1)]; [person_(k, x, 0, 17.65, c) for x, c in ((-6, '#c2185b'), (3, '#2e86ab'), (7, '#ffb703'))]
    k = kit('skyisle', 956); g = k.rng                  # a park that floats
    k.lathe([(0, -7), (3, -6.2), (8, -3.4), (15, -.8), (17, 0), (17, .8), (0, .9)], (0, 0, 0), P('#cfd6cf', .6), 36); k.lathe([(15.6, .5), (15.6, .94), (0, .94)], (0, 0, 0), P('#5f9f48', .95), 32); [k.torus(r, .22, (0, 0, z), GLOW(c, 2.2), 36, 5) for r, z, c in ((16.9, -.5, MA), (9, -3.2, TE))]; [k.lathe([(1.5, 0), (1.7, -.8), (1.2, -1.6), (0, -1.6)], (8.5 * cos(a), 8.5 * sin(a), -3.4), GRF, 14) for a in (0, 2.1, 4.2)]
    for i in range(13): a = i * 2.4; r = 4 + (i * 3.7) % 10; tree(k, r * cos(a), r * sin(a), .9, 4 + g.random() * 3, 2.4, 22, LF + [FL[i % 5]], .95)
    k.lathe([(4, 0), (4, 3), (3.4, 5.4), (1.8, 7), (0, 7.6)], (0, 0, .9), St('#bfe0dc', .08, .3), 24); k.leaves((0, 0, -1.4), (15.5, 15.5, 1.0), 60, 1.0, LF, .6, .95)
def person_(k, x, y, z, c, M=None):
    k.loft([(0, .13, .1, 0, 0, 2.2), (.85, .12, .09, 0, 0, 2.2), (1.3, .17, .1, 0, 0, 2.3), (1.4, .05, .05, 0, 0, 2)], P(c, .7), 10, 1, T(x, y, z)); k.sph(.13, (x, y, z + 1.57), P('#8d5a3b', .6), 10)


# ------------------------------------------------------------ hover vehicles: same shapes, no wheels, no driver
def hover(k, name, up, pads, col, z0=.0):
    k.name = 'f_' + name; K['f_' + name] = k; k.v = [(x, y, z + up) for x, y, z in k.v]; ys = [p[1] for p in pads]
    for x, y, r in pads: k.lathe([(r * .55, up + .08), (r, up - .02), (r * .96, up - .1), (r * .4, up - .12), (0, up - .06)], (x, y, 0), DK, 18); k.torus(r * .82, .025, (x, y, up - .1), GLOW(col, 2.6), 20, 5)
    w = max(abs(p[0]) + p[2] for p in pads) + .5; k.quad([(-w, min(ys) - 1.1, .03), (w, min(ys) - 1.1, .03), (w, max(ys) + 1.1, .03), (-w, max(ys) + 1.1, .03)], St(col, mat='holo', rect=HG['glow'])); return k
def vehicles():
    old = cast.wheel; cast.wheel = lambda *a, **q: None
    try:
        k = hover(cast.auto(), 'auto', .1, ((0, -.98, .3), (-.46, .72, .32), (.46, .72, .32)), MA); [k.box((.02, 1.5, .05), (s * .676, .42, 1.12), GLOW(JA, 1.6)) for s in (1, -1)]; k.box((1.0, 1.3, .04), (0, .1, 1.97), SOL, b=.01); k.box((.5, .03, .09), (0, -1.4, .98), GLOW(TE, 2))
        for nm, a in (('bus', ()), ('bus2', ('#c0392b', '#fdf1dc', 'busmkt'))):
            k = hover(cast.bus(*a), nm, -.12, ((-.7, -3.2, .5), (.7, -3.2, .5), (-.7, 0, .5), (.7, 0, .5), (-.7, 3.2, .5), (.7, 3.2, .5)), TE if nm == 'bus' else MA)
            [k.box((.1, 9.3, .74), (s * 1.17, 0, .56), WHT, b=.05) for s in (1, -1)]; [k.box((.03, 9.0, .05), (s * 1.24, 0, .9), GLOW(MA, 1.8)) for s in (1, -1)]; solar(k, 0, -2.6, 2.5, 2.0, 3.2, 0); bed(k, 0, 2.2, 2.88, 2.0, 3.4, 46); [k.box((2.0, .05, .07), (0, y, 1.3), GLOW(JA, 2)) for y in (-4.86, 4.86)]
        for nm, a, c in (('taxi', ('taxi', '#f7f7f5', True), MA), ('car', ('car', '#1f8f86'), TE)):
            k = hover(cast.car(*a), nm, .06, ((-.62, -1.2, .3), (.62, -1.2, .3), (-.62, 1.2, .3), (.62, 1.2, .3)), c); [k.box((.12, 3.2, .3), (s * .8, 0, .36), WHT, b=.05) for s in (1, -1)]; k.box((1.0, .9, .03), (0, .34, 1.56), SOL, b=.01); [k.box((1.1, .03, .05), (0, y, .72), GLOW(JA, 2)) for y in (-1.98, 1.98)]
        k = hover(cast.scooter(), 'scooter', .12, ((0, -.6, .24), (0, .55, .26)), TE)
        k = hover(cast.tanker(), 'tanker', -.1, ((-.7, -2.4, .5), (.7, -2.4, .5), (-.7, .4, .5), (.7, .4, .5), (-.7, 2.3, .5), (.7, 2.3, .5)), TE); [k.box((.12, 5.9, .6), (s * 1.06, -.1, .5), WHT, b=.05) for s in (1, -1)]; [k.box((1.9, .04, .06), (0, y, 1.1), GLOW(JA, 2)) for y in (-3.5, 3.1)]
    finally: cast.wheel = old
    # cargo lifter that floats high enough to slide under
    k = kit('hovertruck', 961); U = 1.32; k.box((2.2, 3.4, 1.35), (0, .1, U + .78), WHT, b=.14, seg=3); k.box((2.22, .9, .8), (0, -1.3, U + .95), GLS, b=.1); [k.panel(1.9, .95, (s * 1.115, .5, U + .85), sign('b_startup'), 90 * s) for s in (1, -1)]; k.box((2.24, 3.44, .1), (0, .1, U + .2), P('#1f8f63', .5), b=.03)
    [(k.lathe([(.44, .1), (.5, 0), (.46, -.09), (0, -.05)], (x, y, U), DK, 18), k.torus(.42, .03, (x, y, U - .08), GLOW('#19e3ff', 3), 20, 5)) for x in (-.62, .62) for y in (-1.0, 1.2)]; [k.box((2.0, .04, .09), (0, y, U + .12), GLOW('#19e3ff', 2.8)) for y in (-1.66, 1.86)]; bed(k, 0, .7, U + 1.44, 1.9, 1.6, 26); flat(k, -1.8, 1.8, -2.4, 2.6, .03, St('#19e3ff', mat='holo', rect=HG['glow']))
    # air taxi and its guide lights
    k = kit('airtaxi', 962); C, GN_ = P('#ffc400', .32), P('#0d7a3e', .4); k.box((1.5, 2.6, .5), (0, .1, .62), GN_, b=.2, seg=3); k.box((1.44, 2.2, .62), (0, .2, 1.12), GLS, b=.22, seg=3); k.box((1.3, 1.9, .3), (0, .3, 1.5), C, b=.14, seg=3)
    [k.box((.09, 2.0, .5), (s * .71, .2, 1.14), C, b=.03) for s in (1, -1)]; k.loft([(-.02, .5, .3, 0, 0, 3), (.7, .3, .2, 0, -.02, 3)], GN_, 18, 2, T(0, -1.12, .66) @ R(90, 0, 0)); k.box((.12, 1.3, .12), (0, 1.75, 1.2), C, b=.04); k.box((1.1, .3, .07), (0, 2.35, 1.3), GN_, b=.02); k.box((1.0, 1.2, .03), (0, .3, 1.66), SOL)
    for x, y in ((-1.5, -.8), (1.5, -.8), (-1.5, 1.3), (1.5, 1.3)): k.torus(.62, .07, (x, y, 1.35), WHT, 24, 8); k.torus(.54, .025, (x, y, 1.3), GLOW(TE, 2.6), 20, 5); [k.box((1.0, .07, .015), (x, y, 1.36), GRF, (0, 0, a)) for a in (15, 75, 135)]; k.tube([(x * .5, y * .7, 1.2), (x * .72, y, 1.34)], .05, WHT, 6)
    k.box((.42, .05, .1), (0, -1.84, .68), GLOW(JA, 3)); k.box((1.0, .04, .06), (0, 2.51, 1.32), GLOW(SI, 3)); k.quad([(-1.6, -1.6, -.1), (1.6, -1.6, -.1), (1.6, 2.0, -.1), (-1.6, 2.0, -.1)], St(TE, mat='holo', rect=HG['glow']))
    k = kit('skygate', 963)
    for s in (1, -1): k.lathe([(0, -.7), (.34, -.4), (.42, 0), (.34, .4), (0, .7)], (s * 6.4, 0, 12.5), WHT, 16); k.torus(.43, .05, (s * 6.4, 0, 12.5), GLOW(TE if s > 0 else SI, 3), 20, 5); k.box((.5, .05, .12), (s * 6.4, -.42, 12.9), GLOW(TE if s > 0 else SI, 3))
    u0, v0, u1, v1 = HG['chevR']; k.panel(2.4, 1.2, (3.4, 0, 12.5), St(TE, mat='holo', rect=(u0, v0, u1, v1)), 0); k.panel(2.4, 1.2, (-3.4, 0, 12.5), St(SI, mat='holo', rect=HG['ring']))
    [k.sph(.07, (x, 0, 11.4), GLOW(JA, 2.4), 8) for x in np.linspace(-5.6, 5.6, 9)]


# ------------------------------------------------------------ the floating metro
def metro():
    SW, V = P('#f4f6f3', .28), St('#6a2fa0', .3)
    Mx = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for nm, front in (('metro_front', 1), ('metro_mid', 0)):
        k = kit('f_' + nm, 971); secs = [(-6.0, .3, .28, 0, 1.0, 2.4), (-5.6, .75, .7, 0, 1.25, 2.6), (-4.6, 1.08, 1.2, 0, 1.75, 3.2), (-3.2, 1.2, 1.42, 0, 1.98, 4.4), (6.15, 1.2, 1.42, 0, 1.98, 4.6)] if front else [(-6.15, 1.2, 1.42, 0, 1.98, 4.6), (6.15, 1.2, 1.42, 0, 1.98, 4.6)]
        k.loft(secs, SW, 36, 4 if front else 1, Mx); y0 = -3.0 if front else -6.1
        for s in (1, -1): k.box((.05, 6.12 - y0, .86), (s * 1.185, (y0 + 6.12) / 2, 2.35), GLS, b=.02); k.box((.05, 6.12 - y0, .3), (s * 1.2, (y0 + 6.12) / 2, 1.35), V); k.box((.04, 6.12 - y0, .06), (s * 1.215, (y0 + 6.12) / 2, 1.58), GLOW(PU, 2.2)); [k.box((.06, 1.1, 1.9), (s * 1.2, y, 1.75), P('#dfe3ea', .3), b=.03) for y in (-1.2, 3.0)]
        if front: k.loft([(-5.72, .3, .2, 0, 1.62, 2.4), (-5.2, .72, .5, 0, 1.98, 2.6), (-4.6, .92, .72, 0, 2.4, 2.8), (-3.7, .96, .72, 0, 2.76, 3.2)], GLS, 28, 3, Mx); [k.box((.42, .06, .09), (s * .52, -5.72, 1.25), GLOW(JA, 4), (0, 0, s * -20), b=.02) for s in (1, -1)]; k.box((1.0, .05, .07), (0, -5.95, .95), GLOW(PU, 3))
        k.box((1.5, 11.6 if not front else 9.6, .34), (0, 0 if not front else .9, .52), DK, b=.08); k.box((1.3, 11.2 if not front else 9, .04), (0, 0 if not front else .9, .33), GLOW(PU, 2.6)); solar(k, 0, 1.2, 2.55, 1.7, 7.6, 0) if False else k.box((1.5, 8.6, .05), (0, 1.4, 3.42), SOL); flat(k, -1.7, 1.7, -6.4, 6.4, .06, St(PU, mat='holo', rect=HG['glow']))
    k = kit('f_viaduct', 973); L = 40
    for x in (-2, 2): k.loft([(-20, .9, .32, 0, 0, 3), (20, .9, .32, 0, 0, 3)], WHT, 18, 1, T(x, 0, 9.0) @ Mx); k.box((.5, L, .06), (x, 0, 9.34), GLOW(PU, 1.8)); [k.box((.12, L, .3), (x + s * .84, 0, 9.42), CER, b=.03) for s in (1, -1)]
    for y in (-10, 10): k.tube([(0, y, 0), (0, y, 5), (-1.0, y, 7.2), (-2, y, 8.7)], [.62, .5, .42, .5], WHT, 16); k.tube([(0, y, 4.4), (1.0, y, 7.2), (2, y, 8.7)], [.5, .42, .5], WHT, 16); k.leaves((0, y, 2.4), (.95, .95, 2.1), 90, .2, LF + FL[:2], .3, .9); k.torus(.66, .04, (0, y, .7), GLOW(MA, 2), 20, 5)
    k.leaves((0, 0, 8.7), (.5, 19, .35), 110, .3, LF, .6, .3)
    k = kit('f_trackbed', 974); L = 20
    for x in (-2.4, 0, 2.4): k.box((1.9, L, .07), (x, 0, .035), CER, b=.02); k.box((.24, L, .05), (x, 0, .075), GLOW(PU, 1.2)); [k.box((.1, L, .12), (x + s * .86, 0, .08), WHT) for s in (1, -1)]
    for s in (1, -1): k.box((.3, L, 1.0), (s * 4.75, 0, .5), WHT, b=.06); k.box((.05, L, .06), (s * 4.58, 0, .86), GLOW(PU, 2)); k.leaves((s * 4.95, 0, 1.1), (.28, 9.8, .3), 60, .24, LF + FL[:3], .5, .3)
    k = kit('f_catenary', 975); pts = [(5.0 * math.copysign(abs(cos(a)) ** .7, cos(a)), 0, .2 + 8.3 * sin(a) ** .6) for a in np.linspace(0, pi, 25)]; k.tube(pts, .15, WHT, 10); k.tube([(x * .965, -.12, z * .965) for x, _, z in pts], .03, GLOW(PU, 2.6), 5)


# ------------------------------------------------------------ street furniture and the robots who work here
def robot(k, x, y, z, body, apron, hat=None, ry=0, arms=((.42, -.3, .95), (-.42, -.3, .95)), legs=True):
    M0 = k.M; k.M = M0 @ T(x, y, z) @ R(0, 0, ry); EY = GLOW('#aef6ff', 3)
    if legs: [k.tube([(s * .1, 0, .06), (s * .1, 0, .8)], [.06, .05], CER, 10) for s in (1, -1)]; [k.box((.14, .26, .08), (s * .1, -.04, .04), DK, b=.03) for s in (1, -1)]
    k.loft([(.78, .13, .1, 0, 0, 2.6), (1.0, .17, .12, 0, 0, 2.6), (1.28, .22, .14, 0, 0, 2.6), (1.38, .12, .09, 0, 0, 2.3)], P(body, .35), 18, 3); k.loft([(.7, .19, .14, 0, 0, 2.6), (1.0, .185, .135, 0, 0, 2.6), (1.2, .21, .145, 0, 0, 2.6)], P(apron, .7), 18, 2, cap=False); k.tube([(0, 0, 1.36), (0, 0, 1.46)], .04, DK, 8)
    k.loft([(1.44, .1, .1, 0, 0, 3), (1.5, .15, .13, 0, 0, 3), (1.68, .15, .13, 0, 0, 3), (1.75, .09, .08, 0, 0, 2.6)], WHT, 18, 2); k.box((.23, .03, .13), (0, -.125, 1.6), BLK, b=.03, seg=2); [k.sph(.026, (s * .055, -.142, 1.61), EY, 8) for s in (1, -1)]
    for s, a in zip((1, -1), arms): k.sph(.06, (s * .24, 0, 1.28), DK, 10); e = ((s * .24 + a[0]) / 2 + s * .08, a[1] * .35, (1.28 + a[2]) / 2 - .05); k.tube([(s * .24, 0, 1.28), e], .042, CER, 8); k.tube([e, a], .036, P(body, .35), 8); k.sph(.05, a, DK, 8)
    if hat == 'cap': k.lathe([(.2, 0), (.17, .02), (.15, .1), (0, .13)], (0, 0, 1.73), P('#ffffff', .6), 16)
    if hat == 'chef': k.lathe([(.13, 0), (.13, .14), (.19, .22), (.16, .32), (0, .35)], (0, 0, 1.72), P('#ffffff', .8), 14)
    if hat == 'turban': k.lathe([(.16, 0), (.19, .07), (.15, .15), (0, .18)], (0, 0, 1.68), P('#b3261e', .8), 16); k.torus(.165, .02, (0, 0, 1.72), P('#ffcf3a', .6), 16, 5)
    if hat == 'flower': k.torus(.13, .03, (0, .03, 1.74), P('#ffffff', .9), 14, 6)
    k.M = M0
def street():
    k = kit('f_lamp', 981); k.tube([(0, 0, 0), (0, .1, 2.6), (0, -.1, 5), (0, -.9, 6.9), (0, -2.0, 7.4)], [.17, .13, .1, .08, .05], WHT, 12); k.box((.34, .95, .07), (0, -2.0, 7.42), WHT, (6, 0, 0), b=.03); k.box((.24, .8, .03), (0, -2.0, 7.37), LAMP)
    for a, z in ((0, 5.6), (120, 6.0), (240, 6.4)): k.box((.62, 1.25, .035), (.75 * sin(rad(a)), .3 + .75 * cos(rad(a)), z + .5), SOL, (24, 0, -a), b=.01)
    k.lathe([(.36, 0), (.4, .5), (.34, .56)], (0, 0, 0), TER, 16); k.leaves((0, 0, .75), (.42, .42, .3), 22, .2, LF + FL[:2], .4, .3); k.torus(.15, .022, (0, .06, 2.0), GLOW(MA, 2.2), 14, 5)
    k = kit('f_oldlamp', 989); o = K['oldlamp']; k.v, k.vb, k.f, k.fm, k.luv, k.fc, k.mats = list(o.v), list(o.vb), [list(f) for f in o.f], list(o.fm), list(o.luv), list(o.fc), list(o.mats); k.lathe([(.4, 0), (.44, .45), (.36, .5)], (0, 0, 0), TER, 16); k.leaves((0, 0, .7), (.46, .46, .3), 24, .2, LF + FL[:3], .4, .3)
    k = kit('f_busstop', 982); k.lathe([(.2, 0), (.16, 2.6)], (-1.7, .6, 0), WHT, 12); k.lathe([(.2, 0), (.16, 2.6)], (1.7, .6, 0), WHT, 12); k.loft([(-2.1, .75, .1, 0, 0, 3), (0, 1.0, .16, 0, .14, 3), (2.1, .75, .1, 0, 0, 3)], WHT, 20, 3, T(0, .2, 2.75) @ R(0, 90, 0) @ R(0, 0, 90)); k.leaves((0, .2, 3.02), (1.9, .7, .28), 60, .22, LF + FL[:3], .5, .3); k.box((3.3, .06, 1.7), (0, .95, 1.35), St('#a9cfd2', .06, .3)); k.box((3.0, .45, .08), (0, .55, .5), TIM, b=.03); k.panel(1.9, .63, (0, -.62, 2.72), sign('busstop')); k.box((3.2, .04, .05), (0, -.66, 2.44), GLOW(MA, 2)); k.panel(1.5, .74, (.6, .9, 1.55), holo('h_metro'))
    k = kit('arbour', 991); g = k.rng      # a planted, solar-shaded walkway over the footpath, along Y
    for y in (-4.6, 0, 4.6): k.tube([(0, y, 0), (0, y, 2.4), (.5, y, 3.5), (1.5, y, 4.15)], [.13, .11, .09, .06], WHT, 10); k.tube([(0, y, 2.4), (-.4, y, 3.5), (-1.2, y, 4.1)], [.1, .08, .05], WHT, 10); k.lathe([(.3, 0), (.34, .4), (.28, .46)], (0, y, 0), TER, 14); k.leaves((0, y, .62), (.36, .36, .26), 14, .2, LF + FL[:3], .4, .3); k.leaves((0, y, 2.1), (.26, .26, 1.2), 22, .17, LF, .4, .8)
    for x, z in ((-1.2, 4.1), (.15, 4.32), (1.5, 4.15)): k.box((.1, 10.4, .1), (x, 0, z), WHT, b=.03)
    for i in range(6): y = -4.35 + i * 1.74; (k.box((2.5, 1.5, .05), (.15, y, 4.42), SOL, (0, -1, 0)) if i % 2 else k.leaves((.15, y, 4.5), (1.35, .85, .26), 34, .26, LF + FL[:3 + i % 2], .5, .3))
    k.box((.05, 10.2, .05), (1.52, 0, 4.06), GLOW(MA, 1.8)); k.leaves((1.5, 0, 3.9), (.12, 5, .35), 40, .16, LF + FL[:2], .7, .2)
    k = kit('x_traffic', 983); k.lathe([(.62, 0), (.62, .3), (.5, .36), (0, .36)], (-.9, .1, 0), P('#ffcf3a', .6), 20); k.torus(.6, .035, (-.9, .1, .3), GLOW(SI, 2.4), 22, 5); robot(k, -.9, .1, .36, '#c9b48a', '#c9b48a', 'cap', 0, ((.62, -.1, 1.5), (-.3, -.5, 1.15)))
    k = kit('police', 984); k.lathe([(.7, 0), (.7, .42), (.56, .5), (0, .5)], (0, 0, 0), P('#ffcf3a', .6), 22); [k.box((.3, .05, .3), (0, -.7, .22), BLK, (0, 0, 0))]; k.torus(.68, .04, (0, 0, .43), GLOW(SI, 2.6), 24, 5); robot(k, 0, 0, .5, '#c9b48a', '#c9b48a', 'cap', 0, ((.72, -.05, 1.32), (-.66, -.12, 1.5))); [k.lathe([(.05, 0), (.045, .5), (0, .52)], (s * .72, -.12, 1.8 + (.18 if s < 0 else 0)), GLOW(TE if s > 0 else SI, 3), 10) for s in (1, -1)]
    # stall keepers: the carts stay exactly as they are
    for n, y, b_, a, h, arms in (('dosacart', .55, '#f2f2ee', '#b3261e', 'chef', ((-.4, -.5, 1.18), (-.1, -.5, 1.3))), ('coffeestall', .2, '#e8d9c4', '#4b2a18', 'turban', ((.4, -.62, 1.25), (-.35, -.55, 1.2))), ('fruitstall', .75, '#dfeee0', '#1f7a3d', None, ((.5, -.5, 1.1), (-.5, -.4, 1.2))), ('flowerstall', .7, '#f6e9f2', '#d81b60', 'flower', ((.5, -.4, 1.2), (-.45, -.5, 1.0))), ('coconutcart', .8, '#e9f0dd', '#1f7a3d', 'turban', ((.3, -.6, 1.2), (-.5, -.4, 1.3))), ('nutstall', .7, '#efe4d2', '#8a4f1d', None, ((.4, -.4, 1.1), (-.4, -.5, 1.1)))): k = kit('x_' + n, 985); robot(k, 0, y, 0, b_, a, h, 0, arms, legs=n not in ('dosacart', 'coffeestall'))
    k = kit('f_kiosk', 986); k.lathe([(.9, 0), (1.02, .3), (1.02, 1.0), (1.06, 1.06), (0, 1.06)], (0, 0, 0), WHT, 28); [k.tube([(s * .85, .45, 1.0), (s * .9, .5, 2.3)], .05, WHT, 8) for s in (1, -1)]; k.lathe([(0, 2.62), (.8, 2.5), (1.12, 2.28), (1.1, 2.22), (0, 2.3)], (0, 0, 0), P('#1f8f63', .5), 28); k.leaves((0, 0, 2.62), (.8, .8, .2), 40, .2, LF + FL[:3], .4, .3); robot(k, 0, .15, .1, '#dfe9f2', '#1746a2', 'chef', 0, ((.45, -.5, 1.05), (-.4, -.55, 1.15)), False); k.panel(1.5, .38, (0, -1.08, .62), sign('chai')); k.box((1.9, .05, .06), (0, -1.04, 1.0), GLOW('#ff3b30', 2.4)); [k.cyl(.05, .1, (-.6 + i * .2, -.7, 1.12), P('#c98a3a', .3, m=.8), 10) for i in range(3)]
    # smart barriers: same size as before
    k = kit('f_jersey', 987); k.prism([(-1.05, 0), (1.05, 0), (1.0, .5), (.95, 1.0), (-.95, 1.0), (-1.0, .5)], .5, WHT, b=.05); k.box((2.02, .52, .08), (0, 0, .5), GLOW('#ff3b30', 2.2)); k.box((1.96, .3, .14), (0, 0, 1.02), CER, b=.04); k.leaves((0, 0, 1.12), (.9, .16, .16), 22, .16, LF + FL[:3], .3, .3); k.panel(1.9, .92, (0, -.05, 1.62), holo('h_lock')); [k.box((.05, .05, .9), (s * .95, 0, 1.5), WHT) for s in (1, -1)]; k.box((1.95, .05, .05), (0, 0, 1.92), GLOW('#ff3b30', 2.4))
    k = kit('f_hoardblock', 988); k.box((2.1, .4, 1.1), (0, 0, .55), WHT, b=.08); k.box((2.12, .42, .08), (0, 0, .9), GLOW('#ff3b30', 2.2)); [k.box((.08, .08, 1.6), (s * 1.0, 0, 1.9), WHT) for s in (1, -1)]; k.box((2.1, .1, .08), (0, 0, 2.7), GLOW('#ff3b30', 2.4)); k.panel(1.9, .487, (0, -.06, 2.3), sign('work')); k.panel(1.0, .9, (0, -.06, 1.6), sign('slow')); [k.sph(.07, (x, 0, 2.8), GLOW('#ff3a1a', 3), 10) for x in (-.9, .9)]
    # robots out for a walk, and lights sewn into everyone's clothes
    for i, (b_, a, h, arms) in enumerate((('#e8eef0', '#2e86ab', None, ((.3, -.1, .85), (-.3, -.12, .85))), ('#f0e6d4', '#8e1450', 'flower', ((.42, -.05, 1.7), (-.3, 0, .85))), ('#dfe7da', '#e4a11b', 'turban', ((.3, -.35, 1.1), (-.3, -.35, 1.1))), ('#e6e0ee', '#5b2a86', None, ((.28, 0, .84), (-.34, -.3, 1.15))))): k = kit(f'hum{i+1}', 990 + i); robot(k, 0, 0, 0, b_, a, h, 0, arms); (k.box((.34, .3, .3), (0, -.42, 1.08), P('#c98f4e', .8), b=.02) if i == 2 else None)
    cols = [MA, JA, PU, SI, TE]
    for n in range(1, 15):
        k = kit(f'x_ppl{n}', 700 + n); c = cols[n % 5]
        if n % 3 == 2:      # umbrella that shades, lights up and gathers rain
            x, y, z = .3, -.08, 1.68; k.tube([(x, y, z - .12), (x, y, z + .5)], .012, P('#d8dee8', .3), 6); cp = P(['#7a3fb0', '#c8452f', '#1f8f63', '#c2185b', '#d99a1c'][n % 5], .5); k.lathe([(.66, 0), (.6, .13), (.4, .25), (.16, .31), (0, .33)], (x, y, z + .2), cp, 16); k.lathe([(0, .315), (.4, .235), (.64, 0)], (x, y, z + .195), cp, 16); k.torus(.655, .014, (x, y, z + .2), GLOW(c, 1.6), 24, 5)
        elif n in (3, 4, 7, 9, 10, 12, 13):   # light jacket with a high collar
            jk = P(['#e8ebe6', '#2f5f7a', '#d9793a', '#3a6b52', '#6a4a8c'][n % 5], .5); k.loft([(.92, .19, .145, 0, .01, 2.5), (1.1, .195, .148, 0, .01, 2.5), (1.27, .222, .15, 0, .01, 2.5), (1.37, .15, .11, 0, .01, 2.4), (1.46, .1, .1, 0, .02, 2.2)], jk, 22, 3, cap=False); [k.loft([(q - .008, w, d, 0, .01, 2.5), (q + .008, w, d, 0, .01, 2.5)], GLOW(c, 1.4), 20, 1, cap=False) for q, w, d in ((.95, .194, .149),)]
            if n in (4, 7, 10, 13): k.box((.18, .02, .04), (0, -.134, 1.578), GLOW('#aef6ff', 1.4), b=.008)
        else: [k.loft([(q - .012, w, d, 0, 0, 2.3), (q + .012, w, d, 0, 0, 2.3)], GLOW('#ffd25a', .9), 20, 1, cap=False) for q, w, d in ((.12, .206, .196), (.2, .202, .19))]   # silk with a lit zari border


# ------------------------------------------------------------ landmarks
def sights():
    k = kit('x_vidhana', 995); [k.tube([(27 * cos(a) * cos(b_), 3 + 15 * sin(a) * (1 if True else 0), 3 + 36 * sin(b_)) for b_ in np.linspace(0, pi / 2, 9)], .1, GLOW(JA, 1.6), 5) for a in np.arange(12) * pi / 6]; [k.tube([(27 * cos(b_) * cos(a), 3 + 15 * cos(b_) * sin(a), 3 + 36 * sin(b_)) for a in np.linspace(0, 2 * pi, 29)], .08, GLOW(MA if i % 2 else JA, 1.5), 5) for i, b_ in enumerate((.02, .5, .95))]
    [k.leaves((x, -14, 1.2), (3.2, 1.0, .8), 46, .4, LF + FL, .4, .3) for x in (-20, -12, 12, 20)]
    k = kit('x_krmarket', 996); solar(k, -4, 6, 8.4, 5, 4) if False else k.box((.1, .1, .1), (0, 3, 1), DK)


# ------------------------------------------------------------ things to play with
def play():
    k = kit('movewalk', 997); L = 14; k.box((2.1, L, .1), (0, 0, .05), DK, b=.03); [k.box((.12, L, .2), (s * 1.08, 0, .1), WHT, b=.03) for s in (1, -1)]; [k.box((.04, L, .05), (s * 1.0, 0, .2), GLOW(TE, 2.6)) for s in (1, -1)]; u0, v0, u1, v1 = HG['chevR']
    for i in range(5): y = -5.6 + i * 2.8; k.commit([(-.7, y - 1.2, .115), (.7, y - 1.2, .115), (.7, y + 1.2, .115), (-.7, y + 1.2, .115)], [(0, 1, 2, 3)], St(TE, mat='holo'), uvs=[[(u0, v1), (u0, v0), (u1, v0), (u1, v1)]])
    k = kit('liftdrone', 998); k.lathe([(0, 0), (.34, .06), (.42, .18), (.3, .32), (0, .36)], (0, 0, 0), P('#ffc400', .35), 22); k.torus(.42, .03, (0, 0, .17), GLOW(TE, 3), 22, 5)
    for x in (-.72, .72):
        for y in (-.6, .6): k.tube([(x * .4, y * .4, .2), (x, y, .3)], .04, WHT, 6); k.torus(.34, .035, (x, y, .32), WHT, 18, 6); [k.box((.6, .05, .012), (x, y, .33), GRF, (0, 0, a)) for a in (20, 110)]
    [k.tube([(s * .3, 0, .05), (s * .34, 0, -.42)], .025, WHT, 6) for s in (1, -1)]; k.tube([(-.42, 0, -.44), (.42, 0, -.44)], .035, GLOW(MA, 2.6), 8)
    k = kit('skydeck', 999); L = 12.3; k.box((2.4, L, .34), (0, 0, 3.43), WHT, b=.08); k.box((1.7, L, .03), (0, 0, 3.61), TIM); [k.box((.1, L, .1), (s * 1.18, 0, 3.66), GLOW(MA, 2)) for s in (1, -1)]; k.leaves((0, 0, 3.2), (1.25, 6, .3), 70, .26, LF + FL[:3], .6, .85); [k.leaves((s * 1.3, 0, 3.74), (.2, 6, .24), 80, .19, LF + FL[:3], .5, .3) for s in (1, -1)]; [k.lathe([(.5, 0), (.3, 1.4), (.28, 2.4), (.8, 3.2), (.9, 3.3)], (0, y, 0), WHT, 16) for y in (-3.4, 3.4)]; [k.leaves((0, y, .5), (.8, .8, .45), 26, .24, LF + FL[:2], .4, .3) for y in (-3.4, 3.4)]; k.box((2.2, .3, 2.6), (0, -L / 2 + .3, 1.6), CER, b=.06); k.box((2.0, .05, .08), (0, -L / 2 + .12, 1.5), GLOW('#ff3b30', 2.4))
    k = kit('f_rooframp', 960); H, L_ = 3.62, 8.0; k.prism([(-1.1, 0), (1.1, 0), (1.1, .1), (-1.1, .1)], .1, WHT) if False else None; a = math.degrees(math.atan2(H, L_)); q = math.hypot(H, L_); k.box((2.16, q, .16), (0, 0, H / 2 - .06), WHT, (a, 0, 0), b=.04); [k.box((.1, q, .16), (s * 1.06, 0, H / 2 + .04), GLOW(MA, 2.4), (a, 0, 0)) for s in (1, -1)]; [k.box((1.7, .16, .03), (0, -L_ / 2 + (i + .5) * L_ / 9, (i + .5) * H / 9 + .035), TIM, (a, 0, 0)) for i in range(9)]; [k.box((.14, .14, h), (s * .9, y, h / 2), WHT) for s in (1, -1) for y, h in ((3.6, 3.3), (1.4, 2.2), (-.8, 1.2))]


ORDER = dict(upgrades=upgrades, towers=towers, vehicles=vehicles, metro=metro, street=street, sights=sights, play=play)
if __name__ == '__main__':
    import time; t0 = time.time(); args = sys.argv[1:]; pv = 'preview' in args; pick = [a for a in args if a in ORDER] or list(ORDER); reset()
    base = set()
    if 'upgrades' in pick or 'street' in pick: [f() for n, f in {**SETS, **city2.SETS2}.items() if n not in ('ground', 'ground2')]; base = set(K)
    for n in pick: ORDER[n]()
    if not pv or 'holo' in args: neon.holograms(); neon.screens(); neon.sky()
    obs = []; names = [n for n in K if n not in base]; tot = 0
    for n in names:
        k = K[n]
        if n in ('nt1', 'nt2', 'nt3', 'flykit') or not k.f: continue
        obs.append(k.build(sharp=40)); tot += sum(len(f) - 2 for f in k.f)
    print('models', len(obs), 'tris', tot, 'build', round(time.time() - t0, 1)); print(sorted(((sum(len(f) - 2 for f in K[n].f), n) for n in names), reverse=True)[:16])
    if pv:
        x = 0; W = float(next((a for a in args if a.replace('.', '').isdigit()), 60)); mx = 0; y = 0; dep = 0
        for o in obs:
            bb = [Vector(b) for b in o.bound_box]; w = max(b.x for b in bb) - min(b.x for b in bb); dd = max(b.y for b in bb) - min(b.y for b in bb)
            if x + w > W and x > 0: x = 0; y += dep + W * .06; dep = 0
            o.location = (x - min(b.x for b in bb), y - min(b.y for b in bb), 0); x += w + W * .02; mx = max(mx, x); dep = max(dep, dd)
        preview('/tmp/fut.png', (mx * .5, -mx * .95, mx * .62), (mx * .5, y * .5, mx * .06), (1500, 900), 42, 12, sun=(48, 0, 30))
    else: bake_ao(obs, samples=12, dist=2.0, floor=.35); print('baked', round(time.time() - t0, 1)); export('future.glb', obs)
