"""Ajji: small, quick, and certain that nobody has eaten. An Ilkal cotton saree, a jasmine garland, round glasses and sports shoes.
python3 blender/ajji.py [preview]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbk import *

SK, SK2, HR, HR2 = St('#cd8d60', .55), St('#a4664a', .6), St('#e6e4e2', .5), St('#c6c5c8', .5)
SA, SB, GD, WH, RB = St('#2e8f57', .8), St('#8c1430', .75), St('#e9b23c', .3, .9), St('#f7f2e6', .75), St('#e39a1b', .7)
KH = St('#a3172f', .7)
GOLD, STEEL, BLK = St('#f0bd48', .22, 1), St('#d5dadf', .16, 1), St('#17110f', .35)
sm = lambda x: (lambda u: u * u * (3 - 2 * u))(max(0., min(1., x)))
mix = lambda a, b, t: a + (b - a) * t
def curve(P, x):
    P = sorted(P); x = max(P[0][0], min(P[-1][0], x))
    for (a, u), (b, v) in zip(P, P[1:]):
        if x <= b: return mix(u, v, sm((x - a) / (b - a)))
    return P[-1][1]

HC = Vector((0, .004, 1.3)); HR3 = (.184, .172, .183)
def head(t, p, o=0.):
    """A point on her face. t: degrees round from the front (+ is her left), p: degrees up, o: metres off the skin."""
    a, b = rad(t), rad(p); d = Vector((sin(a) * cos(b), -cos(a) * cos(b), sin(b)))
    g = lambda tc, pc, w, h, sy=True: sum(math.exp(-(((t - s * tc) / w) ** 2 + ((p - pc) / h) ** 2)) for s in ((1, -1) if sy else (1,)))
    r = 1 + .115 * g(37, -23, 23, 19) + .05 * g(0, -52, 22, 14, False) + .055 * g(50, -44, 24, 16) - .032 * g(23, 5, 15, 11) + .022 * g(20, 24, 24, 8) - .03 * g(66, 8, 16, 22) + .02 * g(0, -31, 9, 5, False)
    return HC + Vector((d.x * HR3[0] * r + d.x * o, d.y * HR3[1] * r + d.y * o, d.z * HR3[2] * r + d.z * o))

def grid(k, rows, st, loop=False, w=None, flip=False, col=None):
    """Cloth or skin from rows of points. col(i, j) may pick another style for a cell."""
    n = len(rows[0]); m = n if loop else n - 1; v = [p for r in rows for p in r]; by = {}
    for i in range(len(rows) - 1):
        for j in range(m):
            q = [i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j]; by.setdefault(col(i, j) if col else st, []).append(q[::-1] if flip else q)
    # one shared set of points, so that a border does not split the shading: added once, coloured by cell
    o = len(k.f); k.commit(v, [f for L in by.values() for f in L], st, weights=[w(p) for p in v] if w else None); i = o
    for s, L in by.items():
        for f in L:
            k.fc[i] = tuple(s.col); at = sum(len(x) for x in k.f[:0]); i += 1
    i = o; u = sum(len(f) for f in k.f[:o])
    for s, L in by.items():
        for f in L:
            for _ in f: k.luv[u] = s.uv(); u += 1

BODY = [(.78, .172, .15), (.86, .176, .152), (.95, .172, .148), (1.03, .158, .122), (1.08, .128, .09), (1.115, .066, .062)]
def torso(a, z, o=0.):
    rx, ry = curve([(b[0], b[1]) for b in BODY], z) + o, curve([(b[0], b[2]) for b in BODY], z) + o; c, s = cos(a), sin(a)
    return Vector((rx * abs(c) ** .86 * (1 if c >= 0 else -1), ry * abs(s) ** .86 * (1 if s >= 0 else -1) - .012 * sm((z - .8) / .12) * (s < 0) * abs(s) ** 2 * 2, z))

def build(k):
    # ---- blouse, neck
    k.bone = 'chest'; ZS = [.8 + .315 * i / 30 for i in range(31)]; up = lambda p: {'chest': sm((p[2] - .84) / .12), 'body': 1 - sm((p[2] - .84) / .12)}
    grid(k, [[torso(2 * pi * j / 84, z) for j in range(84)] for z in ZS], RB, True, up, False, lambda i, j: KH if (i % 4 == 1 and (j + (i // 4 % 2) * 2) % 4 == 0) else RB)
    k.tube([(0, .006, 1.09), (0, .0, 1.19)], [.058, .06], SK, 18); k.torus(.064, .0065, (0, .0, 1.112), GOLD, 26, 6, (-10, 0, 0))
    k.tube([(.055 * cos(a) * 1.25, -.03 - .098 * abs(sin(a)), 1.1 - .115 * abs(sin(a)) ** 1.3) for a in np.linspace(pi, 2 * pi, 15)], .0055, GOLD, 6); k.sph(.014, (0, -.131, .982), GOLD, 12)
    # ---- the skirt of the saree: pleats in front, a wide border, short enough to run in
    N, M = 132, 20
    def skirt(a, u):
        z = mix(.835, .185, u); fr = math.exp(-((a - 1.5 * pi) / .5) ** 2); rx, ry = curve([(0, .18), (.28, .208), (1, .236)], u), curve([(0, .156), (.28, .188), (1, .212)], u)
        f = .017 * fr * sm(u * 2.4) * sin((a - 1.5 * pi) * 21) + .009 * (1 - fr) * sm((u - .25) * 1.6) * sin(a * 9 + 1.1 + u * 1.5) + .012 * fr * sm(u * 3); z += .016 * sin(a * 2 + .8) * u + .018 * fr * u
        return Vector(((rx + f) * cos(a), (ry + f) * sin(a) + .004, z))
    def sw(p):
        g = sm((.76 - p[2]) / .2); l = sm(p[0] / .17 + .5); low = sm((.36 - p[2]) / .2) * (.5 if p[1] > 0 else .28); return {'body': 1 - g, 'leg.L': g * l * (1 - low), 'leg.R': g * (1 - l) * (1 - low), 'leg2.L': g * l * low, 'leg2.R': g * (1 - l) * low}
    U = [i / M * .84 for i in range(M + 1)] + [.852, .866, .9, .945, .975, .986, 1.0]
    grid(k, [[skirt(2 * pi * j / N, u) for j in range(N)] for u in U], SA, True, sw, True, lambda i, j: SA if i < M else GD if i in (M, M + 4) else SB)
    grid(k, [[skirt(2 * pi * j / N, u) * 1 + Vector((-.008 * cos(2 * pi * j / N), -.008 * sin(2 * pi * j / N), 0)) for j in range(0, N, 2)] for u in (.55, .8, 1.0)], St('#1f6a40', .85), True, sw)
    for i in range(44):   # little woven temple points along the border
        a = 2 * pi * i / 44; p, q, t = skirt(a - .045, .852), skirt(a + .045, .852), skirt(a, .81); e = Vector((cos(a), sin(a), 0)) * .0025; k.commit([p + e, q + e, t + e], [(0, 1, 2)], SB, weights=[sw(p), sw(q), sw(t)])
    k.bone = 'body'; k.torus(.176, .013, (0, .002, .83), SB, 40, 8, s=(1, .87, 1.3))
    # ---- the drape across the chest, from her right hip to her left shoulder
    A0, A1 = rad(168), rad(352); NA, NR = 46, 16
    top = lambda a: curve([(168, .90), (200, .935), (245, 1.0), (288, 1.066), (310, 1.085), (352, 1.05)], a * 180 / pi)
    def drape(a, r): z = mix(.80, top(a), r); d = (a * 1.35 + z * 7.4); return torso(a, z, .0115 + .0055 * sin(d * 7.5) * sm(r * 3) + .003 * sin(d * 15 + 1))
    grid(k, [[drape(mix(A0, A1, j / NA), i / NR) for j in range(NA + 1)] for i in range(NR + 1)], SA, False, up, False, lambda i, j: SB if i >= NR - 2 else GD if i == NR - 3 else SA)
    # ---- over the shoulder and down her back: the red seragu with its white temple towers
    path = [((.088, -.127, .985), .15), ((.092, -.108, 1.052), .125), ((.094, -.058, 1.108), .115), ((.095, .008, 1.124), .115), ((.094, .066, 1.106), .12), ((.088, .115, 1.05), .134), ((.078, .152, .97), .16), ((.068, .176, .88), .19), ((.06, .2, .78), .215), ((.054, .222, .68), .235), ((.05, .24, .585), .25), ((.047, .252, .5), .26)]
    P = []
    for i in range(47):
        t = i / 46 * (len(path) - 1); j = min(int(t), len(path) - 2); f = t - j; a, b, c, d = (Vector(path[max(0, min(len(path) - 1, q))][0]) for q in (j - 1, j, j + 1, j + 2)); P.append((.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3), mix(path[j][1], path[j + 1][1], f)))
    C = 20; rows = []
    for i, (c, w) in enumerate(P):
        d = (P[min(46, i + 1)][0] - P[max(0, i - 1)][0]).normalized(); nn = Vector((1, 0, 0)).cross(d).normalized(); g = sm((i - 11) / 30)
        rows.append([c + Vector(((j / C - .5) * w, 0, 0)) - nn * (.007 + .010 * (1 - g * .3) * sin(j / C * 2 * pi * 2.5 + i * .03) + .02 * abs(j / C - .5) * -g) + (Vector((0, 0, -.035 * abs(j / C - .5) * 2)) if 3 < i < 20 else Vector()) for j in range(C + 1)])
    pw = lambda p: (lambda q, r: {'chest': 1 - q, 'pal1': q * (1 - r), 'pal2': r})(sm((1.0 - p[2]) / .16) * (p[1] > .05), sm((.82 - p[2]) / .16))
    ec = lambda i, j: (WH if i >= 32 and ((i - 32) % 7 in (1, 2, 3) and abs((j % 4) - 1.5) < [0, 2, 2, 1][(i - 32) % 7]) else SB) if i >= 31 else GD if i == 30 else SA if i < 15 else GD if j in (2, C - 3) else SB if j < 2 or j > C - 3 else SA
    grid(k, rows, SA, False, pw, True, ec); back = []   # cloth has two sides, and the game draws only the one that faces you
    for i, r in enumerate(rows):
        a, b = rows[max(0, i - 1)], rows[min(46, i + 1)]; back.append([p + (b[j] - a[j]).cross(r[min(C, j + 1)] - r[max(0, j - 1)]).normalized() * .0016 for j, p in enumerate(r)])
    grid(k, back, SA, False, pw, False, ec)
    # ---- legs, socks and shoes
    for x, d in ((1, 'L'), (-1, 'R')):
        X = x * .078; k.bone = 'leg.' + d; k.loft([(.32, .05, .056, X, 0, 2.1), (.5, .068, .076, X, 0, 2.1), (.66, .076, .086, X * .95, 0, 2.1)], SK, 18, 3)
        k.bone = 'leg2.' + d; k.loft([(.1, .036, .042, X, .008, 2.1), (.2, .044, .052, X, .012, 2.1), (.3, .05, .056, X, .004, 2.1), (.35, .049, .055, X, 0, 2.1)], SK, 18, 3); k.loft([(.09, .043, .049, X, .008, 2.1), (.155, .045, .052, X, .01, 2.1), (.165, .042, .049, X, .01, 2.1)], St('#ffffff', .85), 20, 2); k.torus(.0465, .006, (X, .01, .152), St('#ff7a1a', .7), 22, 6, s=(1, 1.14, 1))
        k.torus(.044, .005, (X, .01, .186), STEEL, 22, 6, (4, 0, 0), s=(1, 1.16, 1))
        k.bone = 'foot.' + d; W_, OR = St('#fbfbf8', .5), St('#ff6a1f', .45)
        k.loft([(0, .064, .125, X, -.04, 2.7), (.016, .069, .132, X, -.042, 2.7), (.034, .066, .128, X, -.04, 2.7)], OR, 30, 2); k.loft([(.03, .064, .126, X, -.04, 2.6), (.045, .064, .125, X, -.039, 2.5), (.05, .061, .121, X, -.037, 2.5)], W_, 30, 2)
        k.loft([(.045, .059, .117, X, -.036, 2.4), (.072, .056, .102, X, -.026, 2.3), (.098, .048, .072, X, -.004, 2.2), (.124, .046, .054, X, .01, 2.1), (.13, .04, .048, X, .01, 2.1)], W_, 28, 4)
        for s in (1, -1): k.tube([(X + s * .0605, .03, .06), (X + s * .0605, -.005, .082), (X + s * .052, -.045, .092)], [.007, .009, .005], St('#1fa36a', .5), 6)
        for i in range(4): y, z = -.045 - i * .018, .102 - i * .0105; k.tube([(X - .024, y, z - .006), (X, y - .003, z + .004), (X + .024, y, z - .006)], .0042, OR, 6)
        k.box((.05, .014, .03), (X, .079, .1), OR, b=.006)
    # ---- arms: half sleeves, green glass bangles, soft hands
    for x, d in ((1, 'L'), (-1, 'R')):
        k.bone = 'arm.' + d; k.tube([(x * .088, .002, 1.052), (x * .118, .002, 1.045), (x * .148, .002, 1.024), (x * .172, .003, .988), (x * .19, .003, .948), (x * .203, .004, .905)], [.05, .056, .0605, .059, .056, .0545], RB, 26); k.tube([(x * .199, .004, .922), (x * .2055, .004, .896)], [.0562, .0556], KH, 24); k.tube([(x * .1975, .004, .928), (x * .199, .004, .922)], [.0566, .0566], GD, 24)
        SL = [Vector(q) for q in ((x * .148, .002, 1.024), (x * .172, .003, .988), (x * .19, .003, .948))]; [k.sph(.0052, SL[i] + (Vector((cos(a), 0, 0)) * x + Vector((0, 1, 0)) * sin(a) + Vector((0, 0, .55 * cos(a)))).normalized() * [.0598, .0582, .0553][i], KH, 6) for i in range(3) for a in np.arange(-1.5 + (i % 2) * .22, 1.6, .44)]; k.tube([(x * .196, .004, .93), (x * .215, .003, .845)], [.046, .043], SK, 16); k.sph(.043, (x * .216, .003, .84), SK, 14)
        k.bone = 'arm2.' + d; k.tube([(x * .216, .003, .846), (x * .222, -.004, .78), (x * .226, -.01, .7), (x * .227, -.013, .672)], [.043, .043, .031, .028], SK, 16)
        for i in range(7): k.torus(.0345 + .0007 * (3 - i if x > 0 else i), .0042, (x * .2255, -.0085 - .0005 * i, .752 - i * .0092), GOLD if i in (0, 6) else St(['#169a55', '#0c7a40'][i % 2], .12), 22, 6, (3 * (i % 2), x * -4, 0))
        k.bone = 'hand.' + d; k.loft([(.6, .021, .034, x * .226, -.016, 2.2), (.63, .025, .042, x * .227, -.016, 2.2), (.665, .023, .033, x * .227, -.014, 2.1), (.682, .02, .026, x * .227, -.013, 2)], SK, 16, 3)
        fg = d == 'R' or 1
        for i in range(4): y = -.047 + i * .0205; k.tube([(x * .226, y, .612), (x * .221, y - .001, .586), (x * .204, y - .001, .566), (x * .186, y, .567)], [.0115, .0112, .0105, .0085], SK, 8)
        k.tube([(x * .22, -.046, .652), (x * .208, -.064, .632), (x * .192, -.064, .612)], [.0125, .012, .0095], SK, 8)
    k.bone = 'hand.L'; k.torus(.0125, .0035, (.2235, -.0265, .598), GOLD, 12, 5)
    # ---- head
    k.bone = 'head'; nt, np_ = 72, 54
    grid(k, [[head(360 * j / nt, -90 + 180 * i / np_) for j in range(nt)] for i in range(np_ + 1)], SK, True)
    n0 = head(0, -5); k.sph(.031, n0 + Vector((0, -.0135, -.012)), SK, 18, (1.08, .92, .92)); [k.sph(.0185, n0 + Vector((x * .0245, -.004, -.0165)), SK, 12, (1, 1, .88)) for x in (1, -1)]; k.tube([n0 + Vector((0, .004, .034)), n0 + Vector((0, -.006, .008))], [.0135, .02], SK, 12)
    for x in (1, -1):
        c = n0 + Vector((x * .0385, -.0135, -.0135)); k.sph(.0062, c, GOLD, 10); [k.sph(.0028, c + Vector((x * .0015 + .0062 * cos(a), -.002, .0062 * sin(a))), GOLD, 6) for a in np.arange(6) * pi / 3]
        # ears and jhumkas
        e = head(x * 92, -4); k.sph(.036, e + Vector((x * .004, .006, 0)), SK, 16, (.45, .82, 1.15), (0, x * 8, x * 18)); k.sph(.022, e + Vector((x * .014, -.004, .004)), SK2, 12, (.4, .7, 1.1), (0, x * 8, x * 18)); q = e + Vector((x * .012, -.006, -.044)); k.sph(.0095, q, GOLD, 12); k.lathe([(.0, -.034), (.0165, -.034), (.0175, -.031), (.014, -.017), (.004, -.009), (0, -.008)], q, GOLD, 16); [k.sph(.0034, q + Vector((.0155 * cos(a), .0155 * sin(a), -.037)), St('#c81e3c', .2), 6) for a in np.arange(8) * pi / 4]
        # smile lines, crow's feet
        k.tube([head(x * t, p, .0005) for t, p in ((14.5, -13), (21, -18), (25, -24), (27, -31))], [.001, .0026, .0026, .001], SK2, 6)
        [k.tube([head(x * t, p, .0004) for t, p in ((47, b), (52, b + s), (57, b + s * 2.2))], [.0008, .0019, .0008], SK2, 5) for b, s in ((8.5, 1.6), (4.5, 0), (.5, -1.6))]
    for p, w in ((33, 18), (38.5, 13)): k.tube([head(t, p - (t / w) ** 2 * 1.6, .0004) for t in np.linspace(-w, w, 11)], [.0006] + [.0018] * 9 + [.0006], SK2, 5)
    k.sph(.0125, head(0, 21.5, .001), St('#d0142c', .5), 16, (1, .34, 1)); 
    # eyes
    for x, d in ((1, 'L'), (-1, 'R')):
        E = Vector((x * .0665, -.1435, 1.3085)); k.bone = 'eye.' + d
        k.sph(.0375, E, St('#fffdf8', .2), 24); q = lambda r, o, st, n=20: k.patch(E, (.0375,) * 3, r, r, st, n, 4, o, 2)
        q(33, 1.012, St('#4a2814', .2)); q(20, 1.02, St('#120a07', .1)); k.patch(E, (.0375,) * 3, 7.5, 7.5, St('#ffffff', e=.9), 12, 2, 1.032, 2, dth=x * 0 + 12, dph=13); k.patch(E, (.0375,) * 3, 3.6, 3.6, St('#ffffff', e=.6), 8, 2, 1.03, 2, dth=-13, dph=-12)
        k.bone = 'lid.' + d; k.sph(.0405, E, SK, 24, lo=-2); k.torus(.0407, .0026, E, BLK, 26, 6, arc=180, M=T(*E) @ R(0, 0, 180) @ T(*-E)); [k.tube([E + Vector((x * a, -b, 0)), E + Vector((x * (a + .007), -b - .006, -.004))], [.0022, .0006], BLK, 5) for a, b in ((.036, .02), (.0395, .012))]
        k.bone = 'low.' + d; k.sph(.0402, E, SK, 24, lo=-90, hi=2); k.tube([E + Vector((.0405 * sin(t), -.0405 * cos(t), .001)) for t in np.linspace(-1.35, 1.35, 13)], .0016, SK2, 5)
        k.bone = 'brow.' + d; k.tube([head(x * t, p, .004) for t, p in ((10, 24), (17, 27.5), (26, 28.5), (35, 26), (41, 21.5))], [.004, .0074, .0076, .0062, .002], HR2, 8)
        # round glasses
        k.bone = 'head'; G = Vector((x * .0705, -.1915, 1.302)); Q = T(*G) @ R(90 - 3, 0, x * 13); k.torus(.0555, .0047, (0, 0, 0), GOLD, 36, 8, M=Q); k.tube([G + Vector((x * .054, .013, .012)), head(x * 57, 4, .012), head(x * 72, 4, .012), head(x * 90, 4, .014), head(x * 101, 0, .014)], .0037, GOLD, 6)
    k.bone = 'head'; k.tube([(-.017, -.2045, 1.312), (-.009, -.2095, 1.318), (0, -.211, 1.32), (.009, -.2095, 1.318), (.017, -.2045, 1.312)], .0043, GOLD, 8)
    # mouth: scaled by the bone 'jaw' to open and close, so it always closes to a smile
    k.bone = 'jaw'; TW = 23.
    ed = lambda u: (TW * u, -23.6 - 0 * u + 7.2 * abs(u) ** 1.9)          # upper line, rising to the corners
    def mouth(u, v, o): t, p = ed(u); return head(t, p - v * 15.5 * (1 - abs(u) ** 2.2), o)
    ms = np.linspace(-1, 1, 23); patch_ = lambda v0, v1, o, st, n=6, us=ms: grid(k, [[mouth(u, mix(v0, v1, i / n), o) for u in us] for i in range(n + 1)], st, flip=True)
    patch_(0, 1, .0065, St('#4a0f16', .6)); patch_(0, .34, .0088, St('#fffaf0', .25), 4, np.linspace(-.86, .86, 19)); patch_(.66, .97, .0084, St('#d8545e', .5), 4, np.linspace(-.5, .5, 13))
    [k.tube([mouth(u, .02, .0092), mouth(u, .33, .0092)], .0009, St('#d9cdb8', .5), 4) for u in np.linspace(-.6, .6, 6)]
    LP = St('#a8483f', .45); k.tube([mouth(u, 0, .0055) for u in ms], [.003 + .0032 * (1 - abs(u) ** 2) for u in ms], LP, 8); k.tube([mouth(u, 1, .0055) for u in ms], [.003 + .0042 * (1 - abs(u) ** 2) for u in ms], LP, 8)
    k.bone = 'head'; [k.sph(.0085, head(x * 24.5, -16.2, -.002), SK2, 10, (1, .5, 1)) for x in (1, -1)]
    # ---- silver hair, parted in the middle and combed back to a bun with jasmine round it
    B = Vector((0, .183, 1.375)); line = lambda t: curve([(0, 52), (18, 49), (45, 38), (66, 22), (84, 6), (100, -10), (130, -30), (180, -38)], abs(t)); H = []
    for i in range(27):
        r = []
        for j in range(144):
            t = 360 * j / 144; t = t - 360 if t > 180 else t; u = i / 26; p = mix(line(t), 90, u ** .9); o = -.003 + .027 * sm(u * 9) + .006 * sm(u * 1.5); q = head(t, p, o); d = q - B; a = math.atan2(d.x, d.z + .02); o2 = (.0019 * sin(a * 46 + 1.4 * sin(d.length * 16)) + .0013 * sin(a * 17 + 1)) * sm(u * 5); part = math.exp(-(q.x / .006) ** 2) * .013 * (q.y < .06); r.append(q + (q - HC).normalized() * (o2 - part))
        H.append(r)
    grid(k, H, HR, True, None, False, lambda i, j: HR2 if (j * 7 + i // 9) % 5 == 0 else HR)
    [k.tube([head(x * t, p, o) for t, p, o in ((64, 24, .012), (69, 12, .016), (67, 2, .014), (62, -6, .008))], [.004, .005, .0035, .001], HR, 6) for x in (1, -1)]
    k.sph(.082, B, HR, 30, (1.02, .74, 1.0)); [k.torus(r, .0125, B + Vector((0, y, 0)), HR if i % 2 else HR2, 32, 8, (90 + i * 7, i * 5, 0)) for i, (r, y) in enumerate(((.066, .034), (.047, .05), (.026, .06)))]
    k.rng = np.random.default_rng(4)
    for ring_, (r, y, n) in enumerate(((.086, .006, 30), (.094, -.008, 30))):
        for i in range(n):
            a = 2 * pi * (i + ring_ * .5) / n; c = B + Vector((r * cos(a), y + .004 * k.rng.random(), r * sin(a))); d = Vector((cos(a), .7 if ring_ == 0 else -.1, sin(a))).normalized(); m = Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            if i % 6 == 5: k.sph(.0092, (0, 0, .004), St('#ff7a2b', .6), 8, (1, 1, .8), M=m)
            else: k.lathe([(.0042, -.006), (.0075, .003), (.0062, .012), (0, .019)], (0, 0, 0), St('#fffef6', .7), 8, M=m)
            if i % 3 == 0: k.sph(.006, (0, .004, -.007), St('#3d8b46', .7), 6, M=m)

HEAD = ('head', 'jaw', 'eye.L', 'eye.R', 'lid.L', 'lid.R', 'low.L', 'low.R', 'brow.L', 'brow.R'); NK, BIG = Vector((0, .01, 1.125)), 1.2   # a bigger head reads better on a small screen
def big(k): k.v = [tuple(NK + (Vector(p) - NK) * BIG) if b in HEAD else p for p, b in zip(k.v, k.vb)]
def tiffin(k):
    """The lunch box: three steel tiers in a frame. There is a battery light on the bottom one, if you look."""
    k.bone = 'prop.R'; c = Vector((-.2, -.018, .575)); L = lambda p, z, st, n=34: k.lathe(p, c + Vector((0, 0, z)), st, n)
    for i in range(3): L([(0, -.09), (.07, -.09), (.0775, -.082), (.0775, -.012), (.081, -.008), (.081, .0), (.074, .002), (0, .002)], -.075 - i * .088 + .0, STEEL); k.torus(.0785, .0022, c + Vector((0, 0, -.115 - i * .088)), St('#aab2ba', .3, 1), 34, 6)
    L([(.081, 0), (.082, .006), (.076, .014), (.05, .024), (.02, .029), (0, .03)], -.075, STEEL); k.sph(.011, c + Vector((0, 0, -.04)), STEEL, 12)
    for x in (1, -1): k.box((.007, .024, .3), c + Vector((0, x * .0845, -.2)), STEEL, b=.003); k.box((.012, .03, .02), c + Vector((0, x * .087, -.072)), St('#8c1430', .4), b=.005)
    k.tube([c + Vector((0, y, z)) for y, z in ((-.0845, -.06), (-.083, -.03), (-.06, -.006), (0, 0), (.06, -.006), (.083, -.03), (.0845, -.06))], [.0055, .0058, .0068, .0085, .0068, .0058, .0055], STEEL, 10); k.box((.026, .18, .008), c + Vector((0, 0, -.343)), STEEL, b=.003)
    [k.box((.004, .011, .013), c + Vector((-.0775, -.018 + i * .018, -.295)), St('#39ff88', e=2.4), b=.0015) for i in range(3)]
def spoon(k):
    k.bone = 'prop.L'; c = Vector((.2, -.018, .575)); k.M = T(*c) @ S(1.45) @ T(*-c); k.tube([c + Vector((0, .05, 0)), c + Vector((0, -.05, .002)), c + Vector((0, -.135, .012))], [.006, .0048, .0042], STEEL, 8); k.sph(.034, c + Vector((0, -.165, .016)), STEEL, 18, (.72, 1.05, .42)); k.sph(.03, c + Vector((0, -.165, .025)), St('#f3c33a', .6), 14, (.72, 1, .62)); [k.sph(.0085, c + Vector((x, -.165 + y, .041)), s, 8) for x, y, s in ((.006, .008, St('#c8371f', .5)), (-.008, -.006, St('#2f8f3a', .6)), (.004, -.014, WH))]

BONES = [('root', (0, 0, 0), (0, 0, .1), None), ('body', (0, 0, .68), (0, 0, .9), 'root'), ('chest', (0, 0, .92), (0, 0, 1.1), 'body'), ('head', (0, .01, 1.13), (0, .01, 1.45), 'chest'), ('jaw', (0, -.15, 1.236), (0, -.15, 1.3), 'head'), ('pal1', (.09, .1, 1.02), (.07, .17, .85), 'chest'), ('pal2', (.07, .17, .85), (.05, .25, .5), 'pal1')]
for x, d in ((1, 'L'), (-1, 'R')):
    e = (x * .0665, -.1435, 1.3085); up_ = lambda p: (p[0], p[1], p[2] + .05)
    BONES += [('eye.' + d, e, up_(e), 'head'), ('lid.' + d, e, up_(e), 'head'), ('low.' + d, e, up_(e), 'head'), ('brow.' + d, (x * .075, -.15, 1.38), (x * .075, -.15, 1.43), 'head'), ('arm.' + d, (x * .135, .002, 1.03), (x * .216, .003, .845), 'chest'), ('arm2.' + d, (x * .216, .003, .845), (x * .227, -.013, .68), 'arm.' + d), ('hand.' + d, (x * .227, -.013, .68), (x * .226, -.016, .6), 'arm2.' + d), ('prop.' + d, (x * .2, -.018, .575), (x * .2, -.018, .5), 'hand.' + d), ('leg.' + d, (x * .078, 0, .64), (x * .078, 0, .34), 'root'), ('leg2.' + d, (x * .078, 0, .34), (x * .078, .008, .1), 'leg.' + d), ('foot.' + d, (x * .078, .008, .09), (x * .078, -.1, .04), 'leg2.' + d)]

s = lambda t, f=1, ph=0: sin(2 * pi * (f * t + ph)); e_ = lambda t, a, b: sm((t - a) / (b - a))
def look(lid=.3, low=.2, brow=0., tilt=0., jaw=1., ex=0., ey=0.):
    """Her face. lid and low: 0 open to 1 shut. brow: up, tilt: + worried, - firm. jaw: how far the mouth is open. ex, ey: where she looks, in degrees."""
    o = {'jaw_s': (1, 1, max(.12, jaw))}
    for x, d in ((1, 'L'), (-1, 'R')): o.update({'lid.' + d: (-62 + 72 * lid, 0, 0), 'low.' + d: (52 - 46 * low, 0, 0), 'brow.' + d + '_l': (0, -.002, brow * .02), 'brow.' + d: (0, x * tilt, 0), 'eye.' + d: (-ey, 0, ex)})
    return o
def blink(t, at): return max(0., 1 - abs(t - at) * 26)
def stand(t):
    b = blink(t, .3) + blink(t, .78); return {**look(.26 + .74 * b, .22, .2 + .1 * s(t, 2), 3, .8 + .12 * s(t, 2)), 'body_l': (0, 0, .004 * s(t, 2)), 'chest': (2 + s(t, 2), 0, 2 * s(t)), 'head': (-3 + 1.5 * s(t, 2), 4 * s(t), 4 * s(t, 1, .1)), 'arm.L': (6 + 2 * s(t), -10, 0), 'arm.R': (0, 9, 0), 'arm2.L': (-26, 0, 0), 'arm2.R': (-16, 0, 0), 'hand.L': (0, 0, 0), 'prop.R': (10 + 4 * s(t, 1, .2), 0, 0), 'pal2': (2 * s(t, 1, .3), 0, 0)}
def run(t):
    L = s(t); h = abs(s(t, 1, .12)); return {**look(.08, .12, .75, 6, 1.15 + .15 * s(t, 2)), 'root_l': (0, 0, .03 + .055 * h), 'body': (13, 0, 7 * L), 'chest': (5, 4 * L, -13 * L), 'head': (-16 + 2 * s(t, 2), -3 * L, 6 * L),
        'leg.L': (-44 * L - 8, 0, 0), 'leg.R': (44 * L - 8, 0, 0), 'leg2.L': (18 + 72 * max(0, s(t, 1, .32)), 0, 0), 'leg2.R': (18 + 72 * max(0, -s(t, 1, .32)), 0, 0), 'foot.L': (-14 + 34 * max(0, -s(t)), 0, 0), 'foot.R': (-14 + 34 * max(0, s(t)), 0, 0),
        'arm.L': (52 * L - 6, -14, 0), 'arm2.L': (-98, 0, 0), 'arm.R': (-62 - 10 * L, 46, 0), 'arm2.R': (-50, 0, 0), 'prop.R': (98 + 16 * s(t, 2, .1), -24, 8 * s(t)), 'pal1': (18 + 8 * s(t, 2), 0, 6 * L), 'pal2': (34 + 14 * s(t, 2, -.15), 0, 10 * L)}
def call(t):   # "Oota aayta?" with a hand to her mouth
    a = e_(t, 0, .18) * (1 - e_(t, .86, 1)); y = .5 + .5 * s(t, 5); return {**stand(t), **look(.12, .3, .8 * a, 7, .8 + a * (.75 * y)), 'chest': (2 - 7 * a, 0, 5 * a), 'head': (-6 - 7 * a, 0, 4 * a), 'arm.L': (6 - 62 * a, -10 - 30 * a, 0), 'arm2.L': (-26 - 106 * a, 0, -10 * a), 'hand.L': (-12 * a, 0, 30 * a)}
def feed(t):
    a = e_(t, .1, .55); return {**stand(t), **look(.34, .55, .45, 5, 1.1), 'body': (7 * a, 0, 0), 'chest': (4 * a, 0, -10 * a), 'head': (-10 * a, 0, 6 * a), 'arm.L': (6 - 138 * a, -4, 0), 'arm2.L': (-26 + 6 * a, 0, 0), 'hand.L': (14 * a, 0, 0), 'prop.L': (140 * a, 0, 0)}
def offer(t):   # the lunch box held out with both hands
    a = e_(t, 0, .14); return {**stand(t), **look(.14, .3, .6, 6, 1.1 + .2 * s(t, 3)), 'body': (5 * a, 0, 0), 'chest': (6 * a, 0, 3 * s(t)), 'head': (-9 * a + 2 * s(t, 3), 5 * s(t, 1), 0), 'arm.R': (-64 * a, 10 - 14 * a, 0), 'arm2.R': (-16 - 24 * a, 0, 16 * a), 'prop.R': (10 + 84 * a + 3 * s(t, 2), 0, 0), 'arm.L': (6 - 64 * a, -10 + 6 * a, 0), 'arm2.L': (-26 - 20 * a, 0, -22 * a)}
def trip(t):   # a slipper of a moment: two hops, arms going round, and on she goes
    h = abs(s(t, 1)) * (1 - t * .5); w = 1 - e_(t, .7, 1); return {**look(0, 0, 1.3 * w, 12, 1.2 + .5 * w), 'root_l': (0, 0, .17 * h), 'body': (24 * w, 6 * s(t, 2) * w, 0), 'chest': (-10 * w, 0, 14 * s(t, 2) * w), 'head': (-20 * w, 8 * s(t, 2, .2) * w, 0), 'leg.L': (-34 * w, 0, 0), 'leg2.L': (62 * w, 0, 0), 'leg.R': (16 * w, 0, 0), 'leg2.R': (30 * w, 0, 0), 'arm.L': (-70 * w + 50 * s(t, 2) * w, -72 * w, 0), 'arm2.L': (-30, 0, 0), 'arm.R': (-60 * w - 50 * s(t, 2) * w, 70 * w, 0), 'arm2.R': (-30, 0, 0), 'prop.R': (60 * w, 0, 40 * s(t, 2) * w), 'pal1': (30 * w, 0, 0), 'pal2': (40 * w, 0, 0)}
def throw(t):   # overarm, like a bowler
    b, f = e_(t, 0, .4), e_(t, .42, .62); k = b * (1 - e_(t, .75, 1)); return {**stand(t), **look(.1, .3, .9 * k, -6 * k, 1.0 + .4 * f), 'body': (-8 * b * (1 - f) + 14 * f * k, 0, 0), 'chest': (-6 * k, 0, -26 * b * (1 - f) + 22 * f * k), 'head': (4 * k, 0, 16 * b * (1 - f) - 14 * f * k), 'arm.L': (6 - 178 * b * (1 - f) - 70 * f * k, -10 - 16 * k, 0), 'arm2.L': (-26 - 46 * b * (1 - f) + 16 * f, 0, 0), 'arm.R': (-24 * k, 9 + 34 * k, 0), 'leg.L': (-22 * f * k, 0, 0), 'leg2.L': (18 * k, 0, 0), 'leg.R': (12 * f * k, 0, 0)}
def pinch(t):   # both cheeks, and a good wobble
    a = e_(t, 0, .16) * (1 - e_(t, .93, 1)); w = s(t, 8) * a; return {**stand(t), **look(.5, .75, .5, 6, 1.25), 'body': (5 * a, 0, 0), 'chest': (-6 * a, 0, 2 * w), 'head': (-20 * a, 5 * w, 0), 'arm.L': (6 - 116 * a, -10 + 8 * a, 0), 'arm2.L': (-26 + 8 * a, 0, -10 * a), 'hand.L': (-10 * a, 0, -26 * w), 'arm.R': (-116 * a, 9 - 7 * a, 0), 'arm2.R': (-16 - 4 * a, 0, 14 * a), 'hand.R': (-10 * a, 0, -26 * w)}
def cheer(t):
    h = abs(s(t, 2)); return {**look(.5, .7, .6, 5, 1.3), 'root_l': (0, 0, .07 * h), 'body': (0, 5 * s(t, 1), 0), 'head': (-10, 7 * s(t, 1), 0), 'arm.L': (-150, -48 - 10 * s(t, 2), 0), 'arm2.L': (-24 - 16 * h, 0, 0), 'arm.R': (-150, 48 - 10 * s(t, 2), 0), 'arm2.R': (-24 - 16 * h, 0, 0), 'prop.R': (150, 0, 12 * s(t, 2)), 'leg.L': (-8 * h, 0, 0), 'leg.R': (-8 * h, 0, 0), 'leg2.L': (16 * h, 0, 0), 'leg2.R': (16 * h, 0, 0)}
def worry(t):   # a hand on her cheek: so thin!
    b = blink(t, .4); return {**stand(t), **look(.34 + .6 * b, .3, .9, 20, .34), 'chest': (5, 0, 3 * s(t)), 'head': (6, 9, 11 * s(t, 2)), 'arm.L': (-52, -22, 0), 'arm2.L': (-128, 0, -26), 'hand.L': (-24, 0, 0)}
def wrap(t):   # pulling a sweater down over somebody's head
    a = e_(t, 0, .2); d = e_(t, .35, .8); return {**stand(t), **look(.3, .6, .5, 4, 1.0), 'body': (6 * a, 0, 0), 'chest': (4 * a + 8 * d, 0, 0), 'head': (-22 * a + 20 * d, 0, 0), 'arm.L': (6 - (156 - 84 * d) * a, -12, 0), 'arm2.L': (-26 + 4 * a - 14 * d, 0, -12 * a), 'arm.R': (-(156 - 84 * d) * a, 12, 0), 'arm2.R': (-16 - 6 * a - 14 * d, 0, 12 * a)}
CLIPS = [('stand', 90, stand), ('run', 13, run), ('call', 60, call), ('feed', 40, feed), ('offer', 60, offer), ('trip', 26, trip), ('throw', 22, throw), ('pinch', 72, pinch), ('cheer', 36, cheer), ('worry', 90, worry), ('wrap', 44, wrap)]

def make():
    ad = bpy.data.armatures.new('rig_ajji'); arm = bpy.data.objects.new('rig_ajji', ad); bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in BONES:
        b = ad.edit_bones.new(n); b.head, b.tail = (h, t) if n not in HEAD else (NK + (Vector(h) - NK) * BIG, NK + (Vector(t) - NK) * BIG); b.roll = 0
        if p: b.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); obs = []
    for n, fn in (('ajji', build), ('tiffin', tiffin), ('spoon', spoon)): k = Kit(n); fn(k); big(k); obs.append(k.build(arm=arm, sharp=50))
    me = obs[0].data; ca = me.color_attributes['Color']; sk = Vector(SK.col); bl = Vector(lin('#c8604a')); nl = len(me.loops); c = np.empty(nl * 4, np.float32); ca.data.foreach_get('color', c); c = c.reshape(-1, 4)   # warm cheeks, painted softly into the skin
    vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]
    skin = np.abs(c[:, :3] - np.array(SK.col)).sum(1) < 1e-3; hd = skin & (co[:, 2] > 1.12); g = np.zeros(nl)
    for x in (1, -1): q = np.array(NK + (head(x * 38, -20) - NK) * BIG); g += np.exp(-((co - q) ** 2).sum(1) / .05 ** 2) * .55
    q = np.array(NK + (head(0, -6) - NK) * BIG); g += np.exp(-((co - q - np.array([0, -.02, 0])) ** 2).sum(1) / .025 ** 2) * .3; g = np.clip(g, 0, 1) * hd; c[:, :3] = c[:, :3] * (1 - g[:, None]) + np.array(bl) * g[:, None]; ca.data.foreach_set('color', c.ravel())
    rest = {b.name: b.matrix_local.to_quaternion() for b in ad.bones}; arm.animation_data_create()
    for cn, n, fn in CLIPS:
        act = bpy.data.actions.new('ajji_' + cn); act.use_fake_user = True; arm.animation_data.action = act
        for i in range(n + 1):
            p = fn(i / n)
            for b, rq in rest.items():
                pb = arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = rq.inverted() @ Euler([rad(a) for a in p.get(b, (0, 0, 0))]).to_quaternion() @ rq; pb.keyframe_insert('rotation_quaternion', frame=i, group=b)
                if b in ('root', 'body') or b.startswith('brow'): pb.location = rq.inverted() @ Vector(p.get(b + '_l', (0, 0, 0))); pb.keyframe_insert('location', frame=i, group=b)
                if b == 'jaw': sc = p.get('jaw_s', (1, 1, 1)); pb.scale = (1, sc[2], 1); pb.keyframe_insert('scale', frame=i, group=b)   # a bone's own y runs along it, which here is up
    return arm, obs

# ---------------------------------------------------------------- what she brings along
RED, YEL, CRM, NAV = St('#c4261f', .92), St('#f2b632', .92), St('#fbf1dc', .92), St('#20407c', .92)
SIZE = {'kavya': (.158, 1.345, 1.075, .845, .172, .15, .064, 1.585, (.152, .158, .17)), 'kiran': (.222, 1.385, 1.095, .85, .212, .165, .074, 1.635, (.152, .16, .172)), 'tagadu': (.232, 1.385, 1.095, .85, .222, .165, .076, 1.66, (.172, .16, .165)), 'gatti': (.285, 1.385, 1.095, .85, .27, .2, .096, 1.625, (.17, .17, .18))}   # shoulder, its height, elbow, wrist, round the chest, sleeve, head
def knit(i, j): u = (j % 12) / 12; z = i % 22; return YEL if z in (8, 9) or z in (13, 14) else CRM if z in (10, 11, 12) and abs(u * 12 - 6) < 1 + (z - 10) * 2 else RED
def sweater(w):
    sx, zs, ze, zw, rx, ry, ra, zh, hr = SIZE[w]; out = []
    k = Kit('sw_%s_body' % w); N = 96; Z = [.86 + (zs + .075 - .86) * i / 44 for i in range(45)]
    def ring(i):
        z = Z[i]; u = i / 44; q = 1.06 - .0 * u; sh = sm((z - zs + .03) / .1); hem = 1 - sm(i / 5); X, Y = mix(rx * q, .078, sh), mix(ry * q, .082, sh)
        return [Vector(((X + .004 * (j % 4 < 2) * (hem + .35) + .006 * sin(z * 60 + sin(j * .2) * 2) - .012 * hem) * cos(2 * pi * j / N), (Y + .004 * (j % 4 < 2) * (hem + .35) - .012 * hem) * sin(2 * pi * j / N) + .003, z)) for j in range(N)]
    grid(k, [ring(i) for i in range(45)], RED, True, None, False, lambda i, j: NAV if i < 4 else knit(i, j)); k.torus(.079, .019, (0, .003, zs + .078), NAV, 30, 10, s=(1, 1.04, 1)); out.append(k)
    for x, d in ((1, 'L'), (-1, 'R')):
        for part, a, b in (('arm', zs + .03, ze - .03), ('fore', ze + .03, zw - .015)):
            k = Kit('sw_%s_%s%s' % (w, part, d)); M = 26; rows = []
            for i in range(M + 1):
                u = i / M; z = mix(a, b, u); r = ra * (1.02 if part == 'arm' else mix(1.0, .78, u)) * (.55 + .45 * sm(u * 5) if part == 'arm' else 1); cuff = part == 'fore' and i > M - 6; rows.append([Vector((x * sx + (r + .0035 * (j % 4 < 2) + (0 if cuff else .005 * sin(u * 26))) * cos(2 * pi * j / 40), (r + .0035 * (j % 4 < 2)) * sin(2 * pi * j / 40), z)) for j in range(40)])
            grid(k, rows, RED, True, None, True, lambda i, j: NAV if part == 'fore' and i > M - 6 else knit(i + (0 if part == 'arm' else 6), j)); k.sph(ra * .97, (x * sx, 0, a - .012 if part == 'arm' else a), RED, 20); out.append(k)
    k = Kit('cap_%s' % w); hx, hy, hz = hr; O = Vector((0, .004, zh)); NT, NP = 72, 34   # a monkey cap: everything covered but the face
    P = lambda t, p, o=0.: O + Vector(((hx + o) * sin(t) * cos(p), -(hy + o) * cos(t) * cos(p), (hz + o) * sin(p))); rows = [[P(2 * pi * j / NT, rad(-86 + 176 * i / NP), .004 * (j % 3 == 0)) for j in range(NT)] for i in range(NP + 1)]
    inside = lambda t, p: (math.atan2(sin(t), cos(t)) / rad(58)) ** 2 + ((p - rad(3)) / rad(43)) ** 2 < 1; fs = []; v = [q for r in rows for q in r]; cs = []
    for i in range(NP):
        for j in range(NT):
            if inside(2 * pi * (j + .5) / NT, rad(-86 + 176 * (i + .5) / NP)): continue
            fs.append((i * NT + j, i * NT + (j + 1) % NT, (i + 1) * NT + (j + 1) % NT, (i + 1) * NT + j)); cs.append(YEL if i in (24, 25) else CRM if i in (22, 23) else RED)
    o = len(k.f); k.commit(v, fs, RED)
    for q, c in enumerate(cs): k.fc[o + q] = tuple(c.col)
    E_ = [P(rad(58) * cos(a), rad(3) + rad(43) * sin(a), .004) for a in np.linspace(0, 2 * pi, 40, endpoint=False)]; k.tube(E_, .0125, NAV, 8, closed=True); k.rng = np.random.default_rng(3)
    for i in range(46): d = Vector(k.rng.random(3) * 2 - 1).normalized(); k.sph(.017, O + Vector((0, .012, hz + .04)) + d * .034, YEL if i % 3 else CRM, 6)
    out.append(k); return out

def lines_():
    """Washing day, right across the road: towels to jump, sarees to slide under."""
    out = []; BM, KN = St('#c9a35a', .7), St('#8f6d31', .7); rng = np.random.default_rng(8)
    def hang(k, x0, x1, zt, zb, body, bord, z_pal, sag, n=16, folds=3.):
        m = 14; c = lambda i, j: bord if j < 2 or j >= n - 2 or i >= m - 2 or (z_pal and i >= m - 5 and i % 2 == 0) else body
        rows = [[Vector((mix(x0, x1, j / n) * 1.0, .035 * sin(j / n * 2 * pi * folds + x0 * 3) * (.3 + .7 * i / m) + .05 * (i / m) ** 2 * sin(x0 * 5), mix(zt(mix(x0, x1, j / n)), zb + sag * sin(j / n * pi), i / m))) for j in range(n + 1)] for i in range(m + 1)]
        grid(k, rows, body, False, None, True, c); grid(k, [[p + Vector((0, .004, 0)) for p in r] for r in rows], body, False, None, False, c); [k.box((.022, .05, .075), (x, 0, zt(x) + .008), St(['#ff7a1a', '#2f7fc4', '#ffd23a'][q % 3], .5), b=.004) for q, x in enumerate((x0 + .06, x1 - .06))]
    def frame(k, z, dip):
        zt = lambda x: z - dip * (1 - (x / 3.75) ** 2); k.tube([(x, 0, zt(x)) for x in np.linspace(-3.75, 3.75, 25)], .012, St('#f2ead6', .8), 6)
        for x in (-3.8, 3.8):
            H = z + .28; k.tube([(x, 0, -.02), (x * 1.004, 0, H * .5), (x, 0, H)], [.05, .046, .04], BM, 12); [k.torus(.047, .008, (x * (1 + .004 * sin(q / H * pi)), 0, q), KN, 14, 6) for q in np.arange(.3, H, .42)]; [k.tube([(x, 0, H - .04), (x + a * .1, 0, H + .12)], [.028, .02], BM, 8) for a in (1, -1)]; k.lathe([(.2, -.02), (.2, .1), (.13, .16), (0, .17)], (x, 0, 0), St('#b5532f', .85), 16)
        return zt
    k = Kit('line_low'); zt = frame(k, .6, .07); C = [('#f7f3ea', '#c4261f'), ('#2f7fc4', '#ffffff'), ('#f2b632', '#8c1430'), ('#ff7aa8', '#ffffff'), ('#2e8f57', '#f2b632'), ('#fbf1dc', '#20407c'), ('#c4261f', '#f7f3ea')]
    for i, (a, b) in enumerate(C): x = -3.45 + i * 1.0; hang(k, x, x + .84, zt, .1, St(a, .85), St(b, .85), 0, -.0, 12, 2.)
    out.append(k); k = Kit('line_high'); zt = frame(k, 2.42, .1)
    for i, (a, b) in enumerate([('#a0125a', '#f0b93c'), ('#1f6fa8', '#c4261f'), ('#e08a1a', '#1f6a40'), ('#5a2a86', '#f0b93c'), ('#1f8f6a', '#a0125a')]): x = -3.5 + i * 1.42; hang(k, x, x + 1.3, zt, 1.14, St(a, .7), St(b, .6), 1, -.02, 20, 4.)
    out.append(k); return out

def things():
    out = []; k = Kit('laddu'); k.rng = np.random.default_rng(5); k.sph(.085, (0, 0, 0), St('#e2951f', .6, jit=.1), 16)
    for i in range(70): z = 1 - 2 * (i + .5) / 70; a = i * 2.39996; q = math.sqrt(1 - z * z); k.sph(.0155, (.083 * q * cos(a), .083 * q * sin(a), .083 * z), St(['#f0a92c', '#d9861a', '#f7c04a'][i % 3], .5), 6)
    k.sph(.013, (0, 0, .096), St('#7a2f14', .5), 8, (1, 1.6, .8)); out.append(k); return out
def road():
    """What she throws: a very full lunch box, or this winter's knitting."""
    k = Kit('lunchbox'); L = lambda p, z, st, x=0: k.lathe(p, (x, 0, z), st, 40)
    for i in range(2): L([(0, 0), (.36, 0), (.395, .03), (.395, .27), (.41, .285), (.41, .31), (0, .31)], .02 + i * .32, STEEL); k.torus(.4, .008, (0, 0, .11 + i * .32), St('#aab2ba', .3, 1), 40, 6)
    L([(.41, 0), (.415, .02), (.36, .06), (.2, .1), (0, .11)], .66, STEEL); [k.box((.03, .1, .72), (x * .425, 0, .36), STEEL, b=.01) for x in (1, -1)]; [k.box((.05, .12, .1), (x * .435, 0, .64), St('#c4261f', .4), b=.02) for x in (1, -1)]; k.tube([(x * .425, 0, z) for x, z in ((-1, .7), (-.9, .86), (-.5, .93), (.5, .93), (.9, .86), (1, .7))], .022, STEEL, 10)
    k.panel(.3, .001, (0, -5, -5), St('#ffffff')) if 0 else None; j = Kit('woolpile')
    for i, (a, b) in enumerate([('#c4261f', '#f2b632'), ('#20407c', '#fbf1dc'), ('#2e8f57', '#f2b632'), ('#e0762a', '#fbf1dc')]): z = .09 + i * .165; j.box((.86 - .05 * (i % 2), .56, .16), (.02 * (-1) ** i, 0, z), St(a, .92), (0, 0, (-1) ** i * 5), b=.07, seg=3); j.box((.87 - .05 * (i % 2), .57, .045), (.02 * (-1) ** i, 0, z), St(b, .92), (0, 0, (-1) ** i * 5), b=.02)
    for x, y, c in ((-.2, -.05, '#f2b632'), (.18, .04, '#ff7aa8')): j.sph(.13, (x, y, .8), St(c, .9), 18); [j.torus(.128, .012, (x, y, .8), St(c, .85), 24, 5, (a, a * 1.7, 0)) for a in (0, 40, 80, 120, 160)]
    [j.tube([(.05, -.2 + s_ * .1, .7), (-.32 * s_, .1, 1.02)], .012, St('#c9a35a', .5), 6) for s_ in (1, -1)]; d = Kit('tiffindrone')   # a small flyer with somebody's lunch under it
    WH_ = St('#f7f6f1', .35); OR_ = St('#ff7a1a', .4); d.box((.44, .36, .13), (0, 0, .2), WH_, b=.06, seg=3); d.box((.45, .1, .05), (0, 0, .2), OR_, b=.02); [d.sph(.026, (x * .09, -.178, .21), St('#7dfcff', e=3), 12) for x in (1, -1)]; d.tube([(-.05, -.183, .165), (0, -.186, .152), (.05, -.183, .165)], .007, St('#7dfcff', e=3), 6)
    for x in (1, -1):
        for y in (1, -1): d.tube([(x * .16, y * .12, .2), (x * .33, y * .25, .25)], .02, OR_, 8); d.cyl(.024, .06, (x * .34, y * .26, .27), St('#2b2f3a', .4), 12); d.cyl(.15, .008, (x * .34, y * .26, .31), St('#cfd6dc', .3, .4), 26); d.torus(.155, .01, (x * .34, y * .26, .31), OR_, 26, 6)
    [d.tube([(x * .1, 0, .14), (x * .15, 0, .0)], .007, St('#2b2f3a', .5), 6) for x in (1, -1)]
    for i in range(3): d.lathe([(0, 0), (.15, 0), (.17, .015), (.17, .115), (.178, .12), (.178, .13), (0, .13)], (0, 0, -.38 + i * .13), STEEL, 32)
    d.lathe([(.178, 0), (.18, .008), (.12, .03), (0, .04)], (0, 0, .01), STEEL, 32); [d.box((.012, .05, .42), (x * .185, 0, -.17), STEEL, b=.005) for x in (1, -1)]; AS_, DT_, WL_ = St('#3a3d44', .9), St('#7a4a2c', .95), St('#f2efe6', .8); H = Kit('roadheap'); H.rng = np.random.default_rng(11)   # what is left where the machine came up: lumps of road, too high to jump
    def lump(k, r0, M, line=False):
        g = k.rng; m = 6 + int(g.integers(0, 3)); pts = [(r0 * (1 + g.uniform(-.25, .2)) * cos(2 * pi * i / m), r0 * (.85 + g.uniform(-.2, .2)) * sin(2 * pi * i / m)) for i in range(m)]; T_ = [(x, y, .13) for x, y in pts]; B_ = [(x * .92, y * .92, -.04) for x, y in pts]; D_ = [(x * .7, y * .7, -.24 - g.uniform(0, .12)) for x, y in pts]; f = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]
        k.commit(T_ + B_, [tuple(range(m))] + [q[::-1] for q in f], AS_, M); k.commit(B_ + D_, [q[::-1] for q in f] + [tuple(range(m, 2 * m))[::-1]], DT_, M); line and k.box((.16, r0 * 1.2, .01), (.04, 0, .136), WL_, M=M)
    for x, y, z, r, a, b2, c2, l in ((-.55, .1, .3, .72, 28, -34, 10, 1), (.5, .2, .34, .78, 20, 38, 80, 0), (.0, -.35, .22, .62, -34, 6, 30, 1), (.05, .25, .85, .66, 52, 12, 140, 0), (-.5, -.4, .12, .4, -20, -20, 60, 0), (.62, -.42, .14, .42, -14, 24, 15, 0), (.1, .1, 1.18, .42, 24, 48, 200, 1)): lump(H, r, T(x, y, z) @ R(a, b2, c2), l)
    [H.sph(.12 + .08 * H.rng.random(), (H.rng.uniform(-1, 1), H.rng.uniform(-.7, .7), .06), DT_, 7, (1.1, .9, .7)) for i in range(14)]
    return [k, j, d, H]
def kit_():
    out = lines_() + things()
    for w in SIZE: out += sweater(w)
    return out

if __name__ == '__main__' and 'kit' in sys.argv:
    reset(); obs = [q.build(sharp=50) for q in kit_()]
    if 'preview' in sys.argv:
        for o in obs: o.hide_render = not (o.name.startswith(('sw_kavya', 'cap_kavya')) or o.name in ('line_low', 'line_high', 'laddu'))
        bpy.data.objects['line_low'].location = (0, 3, 0); bpy.data.objects['line_high'].location = (0, 6, 0); bpy.data.objects['laddu'].location = (.5, 0, 1.2); preview('/tmp/aj_k0.png', (1.0, -2.6, 1.5), (0, 0, 1.2), (560, 620), 50, 24); preview('/tmp/aj_k1.png', (0, -7, 2.6), (0, 3, 1.1), (900, 620), 40, 24); R2 = [q.build(sharp=50) for q in road()]; [setattr(q, 'hide_render', 1) for q in obs]; R2[1].location = (1.1, 0, 0); preview('/tmp/aj_k2.png', (1.4, -3, 1.6), (.5, 0, .45), (620, 620), 50, 24)
    else:
        bake_ao(obs, ground=False, dist=.2, samples=24, floor=.55); export('ajjikit.glb', obs); reset(); obs = [q.build(sharp=50) for q in road()]; bake_ao(obs, dist=.5, samples=32); export('world_ajji.glb', obs)
elif __name__ == '__main__':
    reset(); arm, obs = make(); pick = lambda c, f, sp=0: (setattr(arm.animation_data, 'action', bpy.data.actions['ajji_' + c]), bpy.context.scene.frame_set(f), setattr(obs[2], 'hide_render', not sp))
    if 'preview' in sys.argv:
        only = sys.argv[2:]; V = [('p0', 'stand', 0, 0, (.32, -1.35, 1.4), (0, -.05, 1.3), (620, 620), 62), ('p1', 'stand', 0, 0, (.9, -3.1, 1.15), (0, 0, .73), (620, 620), 40), ('p2', 'stand', 0, 0, (-1.9, 2.6, 1.3), (0, .05, .73), (620, 620), 40), ('p3', 'run', 3, 0, (1.5, -2.9, 1.0), (0, 0, .76), (620, 620), 42), ('p4', 'call', 22, 0, (.5, -2.0, 1.25), (0, 0, 1.05), (620, 620), 50), ('p6', 'offer', 30, 0, (1.2, -2.6, 1.2), (0, -.1, .85), (620, 620), 46), ('p7', 'pinch', 30, 0, (1.9, -1.9, 1.2), (0, -.1, .95), (620, 620), 46), ('p8', 'throw', 7, 0, (1.4, -2.6, 1.2), (0, 0, .9), (620, 620), 44), ('p9', 'trip', 7, 0, (1.4, -2.6, 1.2), (0, 0, .9), (620, 620), 44), ('q0', 'cheer', 9, 0, (1.0, -2.8, 1.2), (0, 0, .95), (620, 620), 44), ('q1', 'worry', 30, 0, (.6, -2.0, 1.3), (0, 0, 1.1), (620, 620), 48), ('p5', 'feed', 36, 1, (1.9, -1.9, 1.2), (0, -.2, .85), (620, 620), 46)]
        for n, c, f, sp, a, b, sz, ln in V:
            if not only or n in only: pick(c, f, sp); preview(f'/tmp/aj_{n}.png', a, b, sz, ln, 28)
    else:
        pick('stand', 0, 1); arm.data.pose_position = 'REST'; bake_ao(obs, dist=.22, samples=48, floor=.5); arm.data.pose_position = 'POSE'; export('ajji.glb', [arm] + obs, True)
