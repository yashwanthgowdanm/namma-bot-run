"""Two more runners on the same rig, so every clip fits them: Buguri, a 1980s wind-up tin robot, and Bhadra, a big builder.
python3 blender/robots.py [preview] [tagadu|gatti]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runners, moves
from runners import *

BASE = runners.dims('m')
DIM = {'tagadu': {**BASE, 'sx': .232, 'hx': .088, 'head': 1.66}, 'gatti': {**BASE, 'sx': .285, 'hx': .112, 'head': 1.625, 'zneck': 1.46}}
_dims = runners.dims
runners.dims = lambda g: dict(DIM[g]) if g in DIM else _dims(g)
F90 = (90, 0, 0)                       # a lathe that faces the front
SIDES = (('L', 1), ('R', -1))
SD = lambda z, y: [(z, y)]


def rivets(k, pts, r=.0065, st=None): [k.sph(r, p, st or GO, 7, (1, .6, 1)) for p in pts]


def hand(k, s_, x, sx, zwr, q, claw):
    """A pincer for the tin robot, a thick four-finger glove for the builder."""
    k.bone = 'hand.' + s_; M = T(sx, 0, zwr)
    if claw:
        k.lathe([(.02, .012), (.034, 0), (.036, -.03), (.024, -.042)], (sx, 0, zwr), GO, 18)
        for a in (1, -1): k.tube([M @ Vector((0, a * .014, -.036)), M @ Vector((0, a * .046, -.06)), M @ Vector((0, a * .05, -.094)), M @ Vector((0, a * .016, -.126))], [.0125, .0145, .0135, .009], SH2, 9)
        k.tube([M @ Vector((-x * .014, 0, -.034)), M @ Vector((-x * .042, 0, -.062)), M @ Vector((-x * .034, 0, -.1))], [.0115, .0125, .008], SH2, 8); return
    k.sph(.028 * q, (sx, 0, zwr), DK, 12); k.box((.05 * q, .098 * q, .074 * q), (sx, 0, zwr - .056 * q), SH2, b=.014, seg=2)
    for i in range(4):
        y = (-.036 + i * .024) * q; m1 = M @ T(0, y, -.092 * q) @ R(0, x * 24, 0); k.box((.027 * q, .021 * q, .036 * q), (0, 0, -.016 * q), DK, b=.006, M=m1); m2 = m1 @ T(0, 0, -.036 * q) @ R(0, x * 48, 0); k.box((.025 * q, .02 * q, .034 * q), (0, 0, -.015 * q), SH2, b=.006, M=m2)
    k.box((.026 * q, .024 * q, .052 * q), (-x * .008, -.056 * q, -.056 * q), SH2, (30, 0, 0), b=.007, M=M)


def boot(k, s_, hx, w, L, h, col, sole):
    """Toe cap bends with the toe bone; the rest with the foot."""
    k.bone = 'foot.' + s_; k.box((w, L * .62, h), (hx, .012, .022 + h / 2), col, b=.018, seg=3); k.box((w * 1.1, L * .64, .026), (hx, .012, .014), sole, b=.006); k.box((w * 1.02, .012, .012), (hx, .012 + L * .31, .05), GO, b=.003)
    k.bone = 'toe.' + s_; k.box((w * 1.04, L * .42, h * .74), (hx, -.012 - L * .46, .02 + h * .37), SH2, b=.022, seg=3); k.box((w * 1.12, L * .44, .026), (hx, -.012 - L * .46, .014), sole, b=.006)


def tagadu(d, arm):
    k = Kit('body'); zsh, zel, zwr, zh, zk, za, H = d['zsh'], d['zel'], d['zwr'], d['zhip'], d['zkn'], d['zan'], d['head']
    # pelvis and a ribbed rubber waist
    k.bone = 'hips'; k.box((.262, .19, .115), (0, 0, .925), SH2, b=.02, seg=3); k.box((.268, .196, .018), (0, 0, .962), GO, b=.004); rivets(k, [(x, -.097, .92) for x in (-.1, -.05, .05, .1)]); k.lathe([(0, 0), (.026, 0), (.026, .008), (0, .012)], (0, -.095, .925), GO, 14, F90)
    k.bone = 'spine'; [k.lathe([(.082, z - .012), (.1, z), (.082, z + .012)], (0, 0, 0), DK, 22, sy=.8) for z in np.arange(1.0, 1.13, .026)]
    # the box of a chest: a dial, a speaker, a row of lamps and a paper-tape slot
    k.bone = 'chest'; k.box((.372, .236, .33), (0, 0, 1.29), SH, b=.028, seg=3); [k.box((.378, .242, .016), (0, 0, z), GO, b=.004) for z in (1.152, 1.428)]; k.box((.29, .016, .2), (0, -.12, 1.295), SH2, b=.012, seg=2); f = -.13
    k.lathe([(0, 0), (.046, 0), (.046, .006), (.04, .01), (0, .01)], (-.078, f + .002, 1.325), GO, 26, F90); k.lathe([(0, 0), (.038, 0), (0, .002)], (-.078, f - .009, 1.325), WH, 24, F90); [k.box((.0035, .003, .009), (-.078 + .03 * sin(a), f - .012, 1.325 + .03 * cos(a)), DK, (0, math.degrees(a), 0)) for a in np.linspace(-2.1, 2.1, 9)]; k.box((.005, .004, .034), (-.069, f - .013, 1.337), GL, (0, 38, 0)); k.sph(.0065, (-.078, f - .013, 1.325), GO, 8)
    k.box((.108, .01, .076), (.066, f, 1.33), DK, b=.006); [k.box((.092, .006, .0045), (.066, f - .006, 1.302 + i * .0112), GO, b=.001) for i in range(6)]
    for i, m in enumerate((GL, WH, GL, WH, GL)): k.sph(.0125, (-.096 + i * .048, f - .002, 1.25), DK, 12, (1, .5, 1)); k.sph(.0095, (-.096 + i * .048, f - .006, 1.25), m, 10, (1, .7, 1))
    k.box((.16, .01, .012), (0, f, 1.216), DK, b=.003); k.box((.075, .004, .02), (0, f - .006, 1.209), WH, (16, 0, 0)); rivets(k, [(s * .165, -.119, z) for s in (1, -1) for z in (1.18, 1.24, 1.3, 1.36, 1.405)])
    # back plate, vents and the winding key (it turns with its own bone)
    k.box((.27, .014, .23), (0, .122, 1.29), SH2, b=.01); [k.box((.075, .006, .007), (s * .08, .131, 1.215 + i * .02), DK, b=.002) for s in (1, -1) for i in range(3)]; k.lathe([(.034, 0), (.026, .02), (.02, .024)], (0, .128, 1.325), GO, 18, (-90, 0, 0))
    k.bone = 'card'; k.cyl(.0105, .075, (0, .175, 1.325), GO, 10, F90); [k.torus(.036, .0125, (s * .042, .222, 1.325), GO, 20, 8, F90, (1.05, 1.25, 1)) for s in (1, -1)]; k.sph(.018, (0, .222, 1.325), GO, 10); k.bone = 'chest'
    k.lathe([(.075, 0), (.066, .014), (.05, .02)], (0, 0, 1.455), GO, 22)
    k.bone = 'neck'; [k.lathe([(.034, z - .008), (.044, z), (.034, z + .008)], (0, .003, 0), DK, 16) for z in np.arange(1.476, 1.572, .016)]
    # a square tin head: two lamp eyes, a grille smile, ears like dials
    k.bone = 'head'; k.box((.262, .216, .2), (0, 0, H), SH, b=.026, seg=3); k.box((.268, .222, .012), (0, 0, H - .083), GO, b=.003); k.box((.27, .224, .014), (0, 0, H + .078), SH2, b=.004); y = -.108
    k.box((.216, .012, .084), (0, y - .001, H + .026), VI, b=.014, seg=2); hy = lambda z: y - .008
    for x, s_ in ((1, 'L'), (-1, 'R')):
        k.lathe([(.036, 0), (.039, .007), (.031, .012), (.03, .004)], (x * .053, y - .004, H + .026), GO, 22, F90); k.bone = 'eye.' + s_; k.lathe([(0, .006), (.017, .005), (.0275, 0), (0, -.001)], (x * .053, y - .007, H + .026), GL, 20, F90); k.sph(.0075, (x * .053, y - .013, H + .026), VI, 8, (1, .4, 1)); k.bone = 'head'
        k.lathe([(0, 0), (.04, 0), (.04, .014), (.026, .022), (0, .022)], (x * .131, 0, H + .012), SH2, 20, (0, 90 * x, 0)); k.torus(.024, .0035, (x * .153, 0, H + .012), GL, 18, 6, (0, 90, 0)); k.sph(.009, (x * .158, 0, H + .012), GO, 8)
    k.box((.13, .008, .034), (0, y - .001, H - .05), DK, b=.01, seg=2); rivets(k, [(s * .117, y + .001, H + z) for s in (1, -1) for z in (-.068, .066)], .006)
    # arms: ball shoulders, bellows, tin cuffs
    for s_, x in SIDES:
        sx = d['sx'] * x; k.bone = 'shoulder.' + s_; k.lathe([(.05, 0), (.056, .012), (.046, .024)], (x * .182, 0, zsh), GO, 20, (0, 90 * x, 0)); k.bone = 'arm.' + s_; k.sph(.054, (sx, 0, zsh), SH2, 18); [k.lathe([(.029, z - .011), (.04, z), (.029, z + .011)], (sx, 0, 0), DK, 16) for z in np.arange(zel + .034, zsh - .05, .023)]
        k.bone = 'fore.' + s_; k.cyl(.034, .07, (sx, 0, zel), SH2, 18, (0, 90, 0), b=.006); k.cyl(.017, .076, (sx, 0, zel), GL, 14, (0, 90, 0), b=.003); k.lathe([(.03, zel - .03), (.045, zel - .044), (.05, zwr + .05), (.05, zwr + .034), (.03, zwr + .026)][::-1], (sx, 0, 0), SH, 22); k.torus(.049, .0055, (sx, 0, zwr + .048), GO, 22, 6); k.torus(.046, .0045, (sx, 0, zel - .062), GO, 22, 6)
        hand(k, s_, x, sx, zwr, 1, True)
        hx = d['hx'] * x; k.bone = 'thigh.' + s_; k.sph(.055, (hx, 0, zh - .01), DK, 16); [k.lathe([(.04, z - .013), (.054, z), (.04, z + .013)], (hx, 0, 0), DK, 18) for z in np.arange(zk + .05, zh - .06, .027)]; k.lathe([(.05, zh - .1), (.066, zh - .08), (.066, zh - .045), (.05, zh - .03)], (hx, 0, 0), SH2, 20)
        k.bone = 'shin.' + s_; k.cyl(.042, .09, (hx, 0, zk), SH2, 20, (0, 90, 0), b=.008); k.cyl(.02, .096, (hx, 0, zk), GL, 14, (0, 90, 0), b=.004); k.box((.112, .112, .25), (hx, 0, zk - .18), SH, b=.016, seg=3); [k.box((.118, .118, .014), (hx, 0, z), GO, b=.003) for z in (zk - .078, zk - .284)]; k.box((.05, .006, .12), (hx, -.058, zk - .18), SH2, b=.006); [k.sph(.007, (hx, -.062, zk - .145 - i * .035), GL, 8, (1, .6, 1)) for i in range(3)]; k.cyl(.03, .05, (hx, 0, za + .03), DK, 14)
        boot(k, s_, hx, .118, .25, .082, SH, DK)
    return k.build(arm=arm)


def tin_things(d, arm):
    out = []; H = d['head']; TB = chain([f'tail{i}' for i in range(1, 5)]); BB = chain([f'braid{i}' for i in range(1, 5)])
    y = -.115; bar = lambda k, x, z, w=.009, h=.022, a=0: k.box((w, .006, h), (x, y, z), GL, (0, a, 0), b=.002)   # four faces: the grille and small lamp brows
    for n, fn, br in (('calm', lambda i: .1 * (.016 * (i - 3)) ** 2 * 14, None), ('scared', None, (.092, -14)), ('proud', lambda i: .1 * (.016 * (i - 3)) ** 2 * 30 - .006, (.088, 0)), ('tired', lambda i: -.1 * (.016 * (i - 3)) ** 2 * 16 + .004, (.076, 26))):
        k = Kit('acc_f' + n); k.bone = 'head'
        if fn: [bar(k, -.048 + i * .016, H - .05 + fn(i), h=.028 if n == 'proud' else .014 if n == 'tired' else .022) for i in range(7)]
        else: k.torus(.011, .0035, (0, y, H - .05), GL, 16, 6, (90, 0, 0))
        if br: [k.box((.05, .006, .007), (s * .053, y - .002, H + br[0] - .012), GL, (0, s * br[1], 0), b=.002) for s in (1, -1)]
        out.append(k.build(arm=arm))
    k = Kit('acc_antenna'); k.bone = 'head'; k.lathe([(.03, 0), (.024, .014), (.01, .02)], (0, 0, H + .1), GO, 16); k.tube([(0, 0, H + .11), (0, 0, H + .21)], .0055, GO, 8); [k.torus(r, .0035, (0, 0, H + z), GO, 18, 5) for r, z in ((.026, .15), (.02, .172), (.014, .192))]; k.sph(.019, (0, 0, H + .222), GL, 14); out.append(k.build(arm=arm))
    k = Kit('acc_cap'); k.bone = 'head'; k.loft([(H + .082, .136, .114, 0, 0, 4), (H + .13, .14, .118, 0, 0, 4), (H + .158, .124, .104, 0, .004, 3.4), (H + .17, .06, .05, 0, .006, 3), (H + .172, .002, .002, 0, .006, 2)], CL, 32, 4); k.loft([(H + .08, .139, .117, 0, 0, 4), (H + .1, .141, .119, 0, 0, 4)], SH2, 32, 2); k.box((.19, .1, .012), (0, -.146, H + .088), CL, (-10, 0, 0), b=.005); k.lathe([(0, 0), (.02, 0), (.017, .006), (0, .008)], (0, -.119, H + .125), GO, 16, F90); out.append(k.build(arm=arm))
    k = Kit('acc_turban'); k.bone = 'head'; g = np.random.default_rng(5)
    for i in range(7): t = i / 6; k.torus(.112 - .05 * t ** 1.7, .03 - .007 * t, (0, .003, H + .108 + .062 * t), SI, 40, 9, ((g.random() - .5) * 26, (g.random() - .5) * 26, i * 50), (1.06, .88, .86))
    k.sph(.1, (0, 0, H + .13), SI, 22, (1.05, .88, .72)); k.torus(.139, .0075, (0, 0, H + .094), GO, 44, 7, (5, 0, 0), (1.04, .87, 1)); k.lathe([(0, 0), (.026, 0), (.022, .01), (0, .014)], (0, -.142, H + .142), GO, 18, F90); k.sph(.011, (0, -.156, H + .142), GL, 10); k.loft([(0, .012, .005, 0, 0, 2), (.05, .02, .006, 0, .004, 2), (.09, .003, .003, 0, .012, 2)], GO, 12, 3, T(0, -.138, H + .16) @ R(-8, 0, 0)); out.append(k.build(arm=arm))
    k = Kit('acc_bow'); k.bone = 'chest'; [k.loft([(0, .012, .01, 0, 0, 2.4), (.03, .026, .015, 0, 0, 2.6), (.07, .036, .016, 0, 0, 2.6), (.076, .03, .008, 0, 0, 2.6)], SI, 16, 3, T(0, -.128, 1.437) @ R(0, 90 * s, 0)) for s in (1, -1)]; k.sph(.016, (0, -.135, 1.437), GO, 12, (1, .8, 1.15)); out.append(k.build(arm=arm))
    k = Kit('acc_scarf'); k.bone = 'chest'; k.torus(1, .026, (0, .004, 1.472), S2, 34, 9, (0, 0, 0), (.112, .1, 1)); tp = d['tail']; tl = [tp[0].lerp(tp[4], t) + Vector((-.05, .045, .03)) for t in np.linspace(-.03, 1.0, 16)]; k.ribbon([(p, (1, 0, 0)) for p in tl], .085, S2, bones=TB, thick=.008, urep=4, nw=6, sag=.004); out.append(k.build(arm=arm))
    k = Kit('acc_garland'); k.bone = 'chest'; C = [SI, S2, GO]
    for i in range(38): a = 2 * pi * i / 38; z = 1.36 + .105 * cos(a) - (.045 if cos(a) < -.6 else 0); k.sph(.021, (.125 * sin(a), -.153 if cos(a) < .62 else -.12 + (cos(a) - .62) * .26, z), C[i % 3], 8, (1, .85, 1))
    out.append(k.build(arm=arm))
    k = Kit('acc_radio'); k.bone = 'hips'; k.box((.05, .13, .09), (-.158, 0, .915), CL, b=.012, seg=2); k.box((.006, .108, .05), (-.185, 0, .922), DK, b=.004); [k.box((.004, .096, .0035), (-.189, 0, .904 + i * .0095), GO) for i in range(5)]; k.sph(.0095, (-.187, .035, .884), GL, 8, (.6, 1, 1)); k.tube([(-.158, .055, .96), (-.158, .075, 1.06)], .003, GO, 6); k.box((.016, .2, .016), (-.134, 0, .955), DK, b=.004); out.append(k.build(arm=arm))
    k = Kit('acc_jet'); k.bone = 'chest'; [(k.lathe([(0, .13), (.026, .11), (.036, .06), (.036, -.09), (.026, -.11)], (s * .1, .165, 1.26), SH2, 18), k.lathe([(.022, 0), (.034, -.035), (.028, -.036), (.016, -.004)], (s * .1, .165, 1.15), GO, 16), k.torus(.0365, .004, (s * .1, .165, 1.31), GL, 18, 6)) for s in (1, -1)]; out.append(k.build(arm=arm))
    return out


def gatti(d, arm):
    k = Kit('body'); zsh, zel, zwr, zh, zk, za, H = d['zsh'], d['zel'], d['zwr'], d['zhip'], d['zkn'], d['zan'], d['head']
    k.bone = 'hips'; k.loft([(.835, .09, .08, 0, .005, 3), (.87, .158, .108, 0, .006, 3.4), (.94, .172, .118, 0, .004, 3.6), (.995, .15, .105, 0, 0, 3.4)], SH2, 30, 3); k.box((.1, .03, .1), (0, -.112, .895), DK, b=.012); k.box((.07, .012, .05), (0, -.128, .9), GO, b=.006)
    k.bone = 'spine'; [k.lathe([(.108, z - .015), (.126, z), (.108, z + .015)], (0, 0, 0), DK, 26, sy=.78) for z in np.arange(1.0, 1.14, .031)]; [k.tube([(s * .09, .085, .99), (s * .115, .1, 1.06), (s * .13, .095, 1.16)], .015, GO, 9) for s in (1, -1)]
    cs = [(1.115, .13, .098, 0, 0, 3), (1.17, .172, .122, 0, -.004, 3.4), (1.27, .218, .138, 0, -.006, 3.6), (1.37, .236, .134, 0, 0, 3.6), (1.43, .2, .108, 0, .006, 3), (1.465, .11, .07, 0, .008, 2.4), (1.475, .05, .045, 0, .008, 2)]; k.bone = 'chest'; k.loft(cs, SH, 38, 5)
    s = np.array(cs, float)
    def sf(z, a, o=0.):
        q = [np.interp(z, s[:, 0], s[:, i]) for i in range(1, 6)]; c, e = cos(rad(a)), sin(rad(a)); ex = q[4]; return Vector(((q[0] + o) * abs(c) ** (2 / ex) * (1 if c >= 0 else -1), q[3] + (q[1] + o) * abs(e) ** (2 / ex) * (1 if e >= 0 else -1), z))
    # chest armour: two plates, a gauge between them, vents under
    for x in (1, -1): k.box((.148, .03, .125), (x * .092, -.137, 1.345), SH2, (4, 0, x * -7), b=.02, seg=3); rivets(k, [(x * .092 + q, -.156 + abs(q) * .06, 1.345 + r) for q in (-.055, .055) for r in (-.045, .045)], .0075)
    k.lathe([(0, 0), (.036, 0), (.036, .012), (.028, .018), (0, .014)], (0, -.142, 1.345), DK, 24, F90); k.torus(.026, .0055, (0, -.16, 1.345), GL, 24, 7, F90); k.box((.007, .004, .028), (.006, -.159, 1.352), GL, (0, 28, 0)); [k.box((.12, .012, .011), (0, sf(1.235 - i * .022, -90, .001).y, 1.235 - i * .022), DK, b=.003) for i in range(3)]; [k.box((.03, .01, .016), (x * .12, sf(1.22, -90, 0).y + .006, 1.22), GL, b=.004) for x in (1, -1)]
    # back: motor housing and two exhaust stacks
    k.box((.27, .1, .24), (0, .155, 1.31), SH2, b=.03, seg=3); [k.box((.15, .008, .011), (0, .207, 1.25 + i * .026), DK, b=.003) for i in range(5)]; [k.lathe([(.024, 0), (.024, .16), (.028, .165), (.028, .19), (.02, .19), (.02, .17)], (x * .105, .175, 1.39), GO, 16) for x in (1, -1)]; [k.box((.014, .008, .15), (x * .115, .207, 1.3), GL, b=.004) for x in (1, -1)]
    k.bone = 'neck'; [k.lathe([(.056, z - .01), (.068, z), (.056, z + .01)], (0, .004, 0), DK, 20) for z in np.arange(1.455, 1.52, .02)]; k.bone = 'chest'; k.torus(.088, .016, (0, .008, 1.458), SH2, 30, 9, s=(1, .85, 1))
    # head: broad jaw, one wide visor with two square eyes
    k.bone = 'head'; k.loft([(H - .118, .062, .064, 0, -.012, 3), (H - .1, .092, .092, 0, -.014, 3.4), (H - .04, .108, .108, 0, -.008, 3.4), (H + .03, .11, .112, 0, 0, 3.2), (H + .085, .098, .1, 0, .004, 2.8), (H + .118, .05, .055, 0, .006, 2.4), (H + .124, .002, .002, 0, .006, 2)], SH, 34, 5); k.box((.196, .05, .074), (0, -.094, H + .022), SH2, b=.018, seg=3); k.box((.176, .03, .054), (0, -.112, H + .022), VI, b=.014, seg=3); k.box((.19, .034, .014), (0, -.108, H + .066), GO, (12, 0, 0), b=.004)
    for x, s_ in ((1, 'L'), (-1, 'R')):
        k.bone = 'eye.' + s_; k.box((.036, .008, .02), (x * .042, -.128, H + .022), GL, b=.004); k.bone = 'head'; k.lathe([(0, 0), (.036, 0), (.036, .02), (.024, .028), (0, .028)], (x * .106, .002, H + .01), SH2, 20, (0, 90 * x, 0)); k.torus(.022, .004, (x * .134, .002, H + .01), GL, 18, 6, (0, 90, 0))
    k.box((.12, .03, .046), (0, -.1, H - .064), DK, b=.012, seg=2); [k.box((.0065, .008, .026), (-.042 + i * .012, -.116, H - .064), GO, b=.002) for i in range(8)]
    for s_, x in SIDES:
        sx = d['sx'] * x; k.bone = 'shoulder.' + s_; k.sph(.06, (sx * .8, 0, zsh), DK, 16); k.bone = 'arm.' + s_
        k.sph(.092, (sx + x * .012, 0, zsh + .008), SH, 24, (1, 1.05, .98)); k.torus(.084, .011, (sx + x * .03, 0, zsh + .004), GO, 28, 7, (0, 62 * x, 0)); k.box((.012, .06, .03), (sx + x * .102, 0, zsh + .012), GL, b=.005); k.loft([(zsh - .07, .05, .054, sx, 0, 2.4), (zsh - .12, .058, .062, sx, 0, 2.5), (zel + .06, .046, .05, sx, 0, 2.4), (zel + .04, .034, .038, sx, 0, 2.2)], DK, 22, 4); k.tube([(sx + x * .03, .05, zsh - .07), (sx + x * .02, .056, zel + .05)], .013, GO, 9)
        k.bone = 'fore.' + s_; k.cyl(.048, .1, (sx, 0, zel), SH2, 22, (0, 90, 0), b=.01); k.cyl(.023, .108, (sx, 0, zel), GL, 16, (0, 90, 0), b=.004); k.loft([(zel - .035, .044, .048, sx, 0, 2.6), (zel - .06, .068, .074, sx, 0, 3), (zel - .13, .076, .082, sx, 0, 3.2), (zwr + .045, .06, .066, sx, 0, 3), (zwr + .028, .042, .048, sx, 0, 2.6)], SH, 24, 4); k.box((.02, .09, .12), (sx + x * .074, 0, zel - .12), SH2, b=.01, seg=2); k.torus(1, .1, (sx, 0, zwr + .05), GO, 26, 6, s=(.064, .07, .09)); hand(k, s_, x, sx, zwr, 1.28, False)
        hx = d['hx'] * x; k.bone = 'thigh.' + s_; k.sph(.074, (hx, 0, zh - .012), DK, 18); k.loft([(zh - .04, .062, .072, hx, 0, 2.6), (zh - .09, .083, .092, hx, 0, 3), (zh - .2, .08, .088, hx, 0, 3), (zk + .07, .06, .066, hx, 0, 2.8), (zk + .045, .042, .048, hx, 0, 2.4)], SH, 26, 4); k.box((.09, .02, .13), (hx, -.086, zh - .165), SH2, b=.012, seg=2); k.tube([(hx, .078, zh - .1), (hx, .07, zk + .06)], .015, GO, 9)
        k.bone = 'shin.' + s_; k.cyl(.054, .116, (hx, 0, zk), DK, 22, (0, 90, 0), b=.01); k.cyl(.027, .126, (hx, 0, zk), GL, 16, (0, 90, 0), b=.005); k.box((.084, .036, .1), (hx, -.052, zk), SH2, (4, 0, 0), b=.016, seg=3); k.loft([(zk - .05, .05, .056, hx, .004, 2.6), (zk - .085, .076, .084, hx, .006, 3), (zk - .2, .08, .09, hx, .006, 3.2), (za + .075, .068, .076, hx, .003, 3), (za + .05, .046, .052, hx, 0, 2.6)], SH, 26, 4); k.box((.02, .008, .13), (hx, -.086, zk - .18), GL, b=.005); k.torus(1, .1, (hx, .003, za + .085), GO, 26, 6, s=(.071, .08, .09)); k.cyl(.038, .05, (hx, 0, za + .02), DK, 16)
        boot(k, s_, hx, .148, .29, .1, DK, GO)
    d['sf'] = sf; return k.build(arm=arm)


def build_things(d, arm):
    out = []; H = d['head']; sf = d['sf']; TB = chain([f'tail{i}' for i in range(1, 5)])
    for n, m, br in (('calm', [(-.03, .005), (0, 0), (.03, .005)], None), ('scared', [(.012 * cos(a), .012 * sin(a)) for a in np.linspace(0, 2 * pi, 13)], (.05, -14)), ('proud', [(-.036, .014), (-.02, .002), (0, -.003), (.02, .002), (.036, .014), (0, .012), (-.036, .014)], (.05, 0)), ('tired', [(-.03, -.006), (-.015, .003), (0, -.002), (.015, .003), (.03, -.006)], (.045, 24))):
        k = Kit('acc_f' + n); k.bone = 'head'; k.tube([(x, -.1235, H - .04 + z) for x, z in m], .003, GL, 6)
        if br: [k.box((.036, .006, .005), (s * .042, -.131, H + br[0] - .012), GL, (0, s * br[1], 0), b=.0015) for s in (1, -1)]
        out.append(k.build(arm=arm))
    k = Kit('acc_hat'); k.bone = 'head'; k.loft([(H + .062, .127, .134, 0, .002, 2.2), (H + .1, .125, .132, 0, .002, 2.2), (H + .148, .098, .108, 0, .004, 2.1), (H + .172, .05, .058, 0, .005, 2), (H + .178, .002, .002, 0, .005, 2)], CL, 34, 5); k.loft([(H + .054, .14, .16, 0, -.012, 2.1), (H + .066, .142, .163, 0, -.013, 2.1), (H + .07, .13, .14, 0, 0, 2.1)], CL, 34, 2); k.box((.034, .24, .018), (0, .004, H + .165), CL, (0, 0, 0), b=.008); [k.box((.02, .19, .014), (s * .056, .006, H + .15), CL, (0, s * 28, 0), b=.006) for s in (1, -1)]; k.box((.05, .03, .038), (0, -.136, H + .112), DK, b=.008); k.lathe([(0, 0), (.015, 0), (.012, .008), (0, .01)], (0, -.15, H + .112), GL, 14, F90); out.append(k.build(arm=arm))
    k = Kit('acc_vest'); k.bone = 'chest'; n, m = 44, 12; g0 = 12
    def sheet(o, st, za=1.128, zb=1.432):
        v, f_ = [], []
        for i in range(m + 1):
            for j in range(n + 1): v.append(sf(za + (zb - za) * i / m, -90 + g0 + (360 - 2 * g0) * j / n, o))
        for i in range(m):
            for j in range(n): a = i * (n + 1) + j; f_.append((a, a + 1, a + n + 2, a + n + 1))
        k.commit(v, f_, st)
    sheet(.03, CL); sheet(.034, WH, 1.186, 1.214); sheet(.0345, GO, 1.194, 1.206)
    for x in (1, -1): k.ribbon([(sf(z, -90 + x * (26 - 6 * i / 11), .036), (1, 0, 0)) for i, z in enumerate(np.linspace(1.134, 1.42, 12))], .034, WH, thick=.003); k.ribbon([(sf(z, 90 - x * (26 - 6 * i / 11), .036) + Vector((0, .0 if z < 1.2 else .085, 0)), (1, 0, 0)) for i, z in enumerate(np.linspace(1.134, 1.42, 12))], .034, WH, thick=.003)
    k.box((.3, .125, .27), (0, .16, 1.31), CL, b=.03, seg=3); k.box((.304, .13, .028), (0, .16, 1.25), WH, b=.008); out.append(k.build(arm=arm))
    k = Kit('acc_belt'); k.bone = 'hips'; k.loft([(.945, .18, .126, 0, .004, 3.6), (.95, .186, .131, 0, .004, 3.6), (.985, .182, .128, 0, .003, 3.6), (.99, .172, .12, 0, .003, 3.6)], TP, 34, 2); k.box((.056, .016, .05), (0, -.134, .967), GO, b=.008); [k.box((.075, .045, .1), (s * .125, -.128, .925), TP, b=.012, seg=2) for s in (1, -1)]; k.tube([(.125, -.13, .93), (.125, -.132, 1.045)], .0095, SH2, 9); k.box((.05, .02, .026), (.125, -.132, 1.05), GO, b=.005); [k.tube([(-.14 + i * .018, -.13, .94), (-.14 + i * .018, -.133, 1.0 + .012 * i)], .006, GO if i % 2 else SH2, 7) for i in range(3)]; k.lathe([(.034, -.012), (.034, .012)], (-.19, 0, .935), GO, 18, (0, 90, 0)); out.append(k.build(arm=arm))
    k = Kit('acc_turban'); k.bone = 'head'; g = np.random.default_rng(7)
    for i in range(8): t = i / 7; k.torus(.108 - .05 * t ** 1.7, .03 - .007 * t, (0, .004, H + .078 + .072 * t), SI, 40, 9, ((g.random() - .5) * 26, (g.random() - .5) * 26, i * 46), (.98, 1.04, .88))
    k.sph(.1, (0, .004, H + .105), SI, 22, (1, 1.05, .74)); k.torus(.133, .0075, (0, .003, H + .062), GO, 44, 7, (5, 0, 0), (.99, 1.05, 1)); k.lathe([(0, 0), (.026, 0), (.022, .01), (0, .014)], (0, -.152, H + .115), GO, 18, F90); k.sph(.011, (0, -.166, H + .115), GL, 10); out.append(k.build(arm=arm))
    k = Kit('acc_drape'); k.bone = 'chest'; pts = [(sf(z, a, .04), (.35, 0, 1) if i < 2 else (1, 0, .3)) for i, (z, a) in enumerate(zip(np.linspace(1.13, 1.43, 16), np.linspace(-128, -44, 16)))]; tp = d['tail']; top = Vector((d['sx'] * .62, 0, zs_(d) + .085)); pts += [(top + Vector((0, y, -abs(y) * .15)), (1, 0, 0)) for y in (-.06, 0, .06)]; k.ribbon(pts, .12, S2, thick=.009, urep=4, nw=7, sag=.004); tl = [top + Vector((0, .08, -.01))] + [Vector((d['sx'] * .62, .235 + .015 * t, 1.42 - .5 * t)) for t in np.linspace(.02, 1, 15)]; k.ribbon([(p, (1, 0, 0)) for p in tl], .12, S2, bones=TB, thick=.008, urep=4, nw=6, sag=.006); out.append(k.build(arm=arm))
    k = Kit('acc_visor'); k.bone = 'head'; k.box((.25, .03, .19), (0, -.17, H + .125), DK, (-62, 0, 0), b=.02, seg=3); k.box((.15, .012, .05), (0, -.198, H + .14), GL, (-62, 0, 0), b=.008); [k.lathe([(0, 0), (.026, 0), (.026, .02), (0, .024)], (s * .135, 0, H + .05), GO, 16, (0, 90 * s, 0)) for s in (1, -1)]; [k.tube([(s * .15, 0, H + .05), (s * .14, -.08, H + .09), (s * .115, -.13, H + .12)], .008, GO, 7) for s in (1, -1)]; out.append(k.build(arm=arm))
    k = Kit('acc_pack'); k.bone = 'chest'; k.lathe([(.05, 0), (.062, .02), (.062, .3), (.045, .33)], (0, .245, 1.1), SH2, 22); [k.torus(.063, .006, (0, .245, z), GO, 24, 6) for z in (1.16, 1.36)]; k.tube([(0, .245, 1.44), (.09, .27, 1.47), (.2, .2, 1.4), (.24, .1, 1.3)], .012, DK, 9); k.sph(.018, (0, .245, 1.44), GO, 10); out.append(k.build(arm=arm))
    k = Kit('acc_guards'); [(setattr(k, 'bone', 'shin.' + s_), k.box((.115, .05, .13), (d['hx'] * x, -.068, d['zkn']), CL, (4, 0, 0), b=.022, seg=3), k.box((.075, .012, .05), (d['hx'] * x, -.096, d['zkn']), GO, b=.006)) for s_, x in SIDES]; out.append(k.build(arm=arm))
    return out


zs_ = lambda d: d['zsh']
MAKE = {'tagadu': (tagadu, tin_things), 'gatti': (gatti, build_things)}
SHOW = {'tagadu': ([{'antenna'}, {'cap', 'radio'}, {'turban', 'scarf', 'garland'}, {'antenna', 'jet', 'bow'}], {'c_shell': ('#5fa7b8', .32, .55), 'c_shell2': ('#d8412f', .35, .3), 'c_dark': ('#2b2d33', .6, .1), 'c_glow': ('#ffd75a', .5, 0), 'c_cloth': ('#b98a4a', .8, 0)}),
        'gatti': ([{'hat', 'vest', 'belt'}, {'visor', 'pack', 'guards', 'belt'}, {'turban', 'drape'}, set()], {'c_shell': ('#f0a91c', .42, .2), 'c_shell2': ('#3a4048', .45, .4), 'c_glow': ('#8fe9ff', .5, 0), 'c_cloth': ('#ff6a1a', .75, 0), 'c_top': ('#7a4a26', .8, 0)})}


def make(n):
    arm, d = make_rig(n); b, t = MAKE[n]
    if n == 'tagadu':   # the winding key turns on its own bone
        bpy.ops.object.mode_set(mode='EDIT'); e = arm.data.edit_bones['card']; e.head, e.tail = (0, .13, 1.325), (0, .23, 1.325); e.roll = 0; bpy.ops.object.mode_set(mode='OBJECT')
    ob = b(d, arm); return arm, d, [ob] + t(d, arm)


if __name__ == '__main__':
    A = sys.argv[1:]
    for n in [a for a in A if a in MAKE] or list(MAKE):
        reset(); arm, d, obs = make(n); print(n, 'tris', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs), [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in obs])
        if 'preview' in A:
            sets, col = SHOW[n]; runners.PREVIEW.update(col); runners.preview_mats(); moves.build_all(arm, 'm', ('idle', 'run', 'jump_star')) if 'pose' in A else None
            for i, on in enumerate(sets):
                for o in obs: o.hide_render = o.name.startswith('acc_') and o.name[4:] not in on
                if 'pose' in A and i in (1, 2): arm.animation_data.action = bpy.data.actions['run']; bpy.context.scene.frame_set(4)
                preview(f'/tmp/rb_{n}_{i}.png', ((1.5, -3.1, 1.45), (-1.5, -3.1, 1.4), (1.9, -2.7, 1.5), (1.3, 3.2, 1.7))[i], (0, 0, .95), (420, 700), 46, 14)
            continue
        for s, x in (('L', 1), ('R', -1)):
            pb = arm.pose.bones['arm.' + s]; r = arm.data.bones['arm.' + s].matrix_local.to_quaternion(); pb.rotation_quaternion = r.inverted() @ Quaternion((0, 1, 0), rad(-x * 40)) @ r
        bpy.context.view_layer.update(); bake_ao(obs, dist=.5, samples=32)
        for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
        moves.build_all(arm, 'm'); export(n + '.glb', [arm] + obs, True)
