"""The two humanoid runners: Kavya and Kiran. Geometry, rig and accessories."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbk import *

W = '#ffffff'
SH, SH2, DK, GO = St(W, mat='c_shell'), St(W, mat='c_shell2'), St(W, mat='c_dark'), St(W, mat='c_gold')
CL, TP, LO, S2 = St(W, mat='c_cloth'), St(W, mat='c_top'), St(W, mat='c_low'), St(W, mat='silk2')
SI, VI, GL, HA, WH = St(W, mat='silk'), St(W, mat='c_visor'), St(W, mat='c_glow'), St(W, mat='c_hair'), St(W, mat='c_white')

PREVIEW = {'c_cloth': ('#0d6b5e', .7, 0), 'c_top': ('#f4ead2', .7, 0), 'c_low': ('#2b3140', .7, 0), 'silk2': ('#a01830', .4, 0), 'c_shell': ('#f3efe6', .3, 0), 'c_shell2': ('#c2185b', .35, 0), 'c_dark': ('#24262e', .45, .5), 'c_gold': ('#e2a83a', .25, 1),
           'silk': ('#8e1450', .4, 0), 'c_visor': ('#07080d', .08, 0), 'c_glow': ('#66f0ff', .5, 0), 'c_hair': ('#1a1420', .3, 0), 'c_white': ('#fffdf4', .6, 0)}


def dims(g):
    f = g == 'f'
    return dict(sx=.158 if f else .222, hx=.082 if f else .092, zsh=1.345 if f else 1.385, zel=1.075 if f else 1.095, zwr=.845 if f else .85,
                zhip=.89, zkn=.485, zan=.095, zneck=1.43 if f else 1.475, head=1.585 if f else 1.635, f=f)


def make_rig(g):
    d = dims(g)
    ad = bpy.data.armatures.new('rig'); arm = bpy.data.objects.new('rig', ad)
    bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    def b(n, h, t, p=None):
        e = ad.edit_bones.new(n); e.head, e.tail = h, t; e.roll = 0
        if p: e.parent = ad.edit_bones[p]
    b('root', (0, 0, 0), (0, 0, .15))
    b('hips', (0, 0, .93), (0, 0, 1.02), 'root')
    b('spine', (0, 0, 1.03), (0, 0, 1.13), 'hips')
    b('chest', (0, 0, 1.15), (0, 0, d['zsh']), 'spine')
    b('neck', (0, .005, d['zneck'] - .03), (0, .005, d['zneck'] + .05), 'chest')
    b('head', (0, 0, d['zneck'] + .05), (0, 0, d['zneck'] + .3), 'neck')
    for s, x in (('L', 1), ('R', -1)):
        sx, hx = d['sx'] * x, d['hx'] * x
        b('shoulder.' + s, (sx * .3, 0, d['zsh']), (sx * .9, 0, d['zsh']), 'chest')
        b('arm.' + s, (sx, 0, d['zsh']), (sx, 0, d['zel']), 'shoulder.' + s)
        b('fore.' + s, (sx, 0, d['zel']), (sx, 0, d['zwr']), 'arm.' + s)
        b('hand.' + s, (sx, 0, d['zwr']), (sx, 0, d['zwr'] - .1), 'fore.' + s)
        b('thigh.' + s, (hx, 0, d['zhip']), (hx, 0, d['zkn']), 'hips')
        b('shin.' + s, (hx, 0, d['zkn']), (hx, 0, d['zan']), 'thigh.' + s)
        b('foot.' + s, (hx, 0, d['zan']), (hx, -.12, .04), 'shin.' + s)
        b('toe.' + s, (hx, -.12, .04), (hx, -.2, .04), 'foot.' + s)
        ez = d['head'] - .005
        b('eye.' + s, (.042 * x, -.1, ez), (.042 * x, -.1, ez + .04), 'head')
        b('ear.' + s, (.108 * x, .01, d['head'] - .05), (.108 * x, .01, d['head'] - .1), 'head')
    # secondary-motion chains, simulated live in the game
    tp = d['tail'] = [Vector((d['sx'] * .62, .10 + .02 * i, d['zsh'] + .03 - .13 * i)) for i in range(5)]
    for i in range(4): b(f'tail{i+1}', tp[i], tp[i + 1], 'chest' if i == 0 else f'tail{i}')
    if d['f']: bp = [Vector((0, .125 + .012 * i, d['head'] - .02 - .125 * i)) for i in range(5)]
    else: bp = [Vector((-.03, .135 + .015 * i, d['head'] + .03 - .085 * i)) for i in range(5)]
    d['braid'] = bp
    for i in range(4): b(f'braid{i+1}', bp[i], bp[i + 1], 'head' if i == 0 else f'braid{i}')
    b('card', (0, -.125 if d['f'] else -.15, 1.2), (0, -.13 if d['f'] else -.155, 1.08), 'chest')
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    return arm, d


def chain(names):
    n = len(names)
    def fn(t):
        x = t * n - .5
        i = int(math.floor(x)); w = x - i
        a, b = names[max(0, min(n - 1, i))], names[max(0, min(n - 1, i + 1))]
        return {a: 1.} if a == b else {a: 1 - w, b: w}
    return fn


def body(g, d, arm):
    f = d['f']; k = Kit('body'); zsh, zel, zwr = d['zsh'], d['zel'], d['zwr']
    # ---- pelvis
    k.bone = 'hips'
    w = .128 if f else .132
    k.loft([(.845, .06, .06, 0, .005, 2.4), (.87, w * .84, .088, 0, .008, 2.6), (.92, w, .102, 0, .008, 2.6), (.975, w * .93, .092, 0, .004, 2.5), (1.005, w * .82, .08, 0, 0, 2.4)], SH, 28, 4)
    k.loft([(.972, w * .96, .097, 0, .004, 2.5), (.986, w * .955, .096, 0, .003, 2.5), (1.0, w * .9, .09, 0, .001, 2.4)], GO, 28, 2)
    k.lathe([(0, 0), (.026, 0), (.03, .008), (.022, .016), (0, .018)], (0, -.09, .986), GO, 16, (90, 0, 0))
    k.sph(.013, (0, -.106, .986), GL, 10, (1, .5, 1))
    k.loft([(.835, .03, .05, 0, .004, 3), (.86, .045, .072, 0, .006, 3)], DK, 16, 3)
    # ---- waist
    k.bone = 'spine'
    ww = .072 if f else .088
    for i in range(5):
        z = 1.015 + i * .024
        k.loft([(z - .011, ww * .93, .06, 0, 0, 2.2), (z, ww, .068, 0, 0, 2.2), (z + .011, ww * .93, .06, 0, 0, 2.2)], DK, 22, 2)
    k.tube([(.0, .068, 1.0), (0, .08, 1.06), (0, .07, 1.14)], .014, GO, 8)
    # ---- chest
    k.bone = 'chest'
    if f:
        cs = [(1.115, .078, .066, 0, 0, 2.3), (1.15, .098, .082, 0, -.004, 2.3), (1.215, .122, .105, 0, -.014, 2.25), (1.27, .132, .1, 0, -.01, 2.3), (1.33, .128, .08, 0, 0, 2.4), (1.375, .088, .06, 0, .004, 2.2), (1.4, .05, .045, 0, .004, 2)]
    else:
        cs = [(1.115, .11, .08, 0, 0, 2.6), (1.16, .134, .088, 0, 0, 2.8), (1.24, .164, .096, 0, 0, 3), (1.32, .182, .099, 0, 0, 3), (1.385, .166, .084, 0, .002, 2.8), (1.43, .108, .062, 0, .005, 2.3), (1.45, .055, .047, 0, .005, 2)]   # flat, square and broad
    k.loft(cs, SH, 32, 5)
    def surf(z, a, o=1.):
        """Point on the chest shell at height z, angle a (deg, -90 = front)."""
        s = np.array(cs, float); q = [np.interp(z, s[:, 0], s[:, i]) for i in range(1, 6)]
        c, e = cos(rad(a)), sin(rad(a)); ex = q[4]
        return Vector((q[2] + q[0] * o * abs(c) ** (2 / ex) * (1 if c >= 0 else -1), q[3] + q[1] * o * abs(e) ** (2 / ex) * (1 if e >= 0 else -1), z))
    # the bare chest is only the robot's shell: every outfit has its own full top
    s = np.array(cs, float)
    band = lambda za, zb, o, n=5: [(z, *(np.interp(z, s[:, 0], s[:, 1:3].T[i]) + o for i in (0, 1)), 0, np.interp(z, s[:, 0], s[:, 4]), np.interp(z, s[:, 0], s[:, 5])) for z in np.linspace(za, zb, n)]
    # reactor / battery gauge, with ring
    rz = 1.33 if f else 1.405
    p = surf(rz, -90)
    k.lathe([(.0, 0), (.026, 0), (.028, .006), (.022, .012), (.018, .01), (0, .01)], (0, p.y + .008, rz), DK, 20, (90 - (22 if f else 30), 0, 0))
    k.torus(.0165, .0035, (0, p.y - .002, rz + .002), GL, 20, 6, (90 - (22 if f else 30), 0, 0))
    # back: battery pack with vents
    by = .088 if f else .102
    k.box((.13 if f else .17, .05, .19), (0, by, 1.26 if f else 1.29), SH2, b=.018, seg=3)
    for i in range(4):
        k.box((.07, .008, .008), (0, by + .026, 1.225 + i * .022 + (0 if f else .03)), DK, b=.002)
    k.box((.012, .01, .11), (.05 if f else .066, by + .024, 1.26 if f else 1.29), GL, b=.004)
    k.box((.012, .01, .11), (-.05 if f else -.066, by + .024, 1.26 if f else 1.29), GL, b=.004)
    # ---- neck
    k.bone = 'neck'
    zn = d['zneck']
    for i in range(4):
        k.lathe([(.032, -.009), (.037 if f else .045, 0), (.032, .009)], (0, .005, zn - .035 + i * .019), DK, 18)
    k.bone = 'chest'
    k.torus(.052 if f else .064, .007, (0, .004, zn - .04), GO, 28, 8, s=(1, .9, 1))
    # ---- head
    k.bone = 'head'
    H = d['head']; hw, hd, hh = (.1, .112, .128) if f else (.104, .114, .134)
    hs = [(H - .128, .03, .04, 0, -.01, 2.2), (H - .115, .056, .068, 0, -.018, 2.3), (H - .08, .08, .092, 0, -.012, 2.35), (H - .02, hw * .97, hd * .97, 0, -.004, 2.3), (H + .045, hw, hd, 0, .002, 2.2), (H + .1, hw * .78, hd * .8, 0, .004, 2.1), (H + .13, hw * .4, hd * .42, 0, .004, 2), (H + .138, .002, .002, 0, .004, 2)]
    k.loft(hs, SH, 32, 5)
    from scipy.interpolate import PchipInterpolator
    hA = np.array(hs, float); hI = [PchipInterpolator(hA[:, 0], hA[:, i]) for i in range(1, 6)]
    def hsurf(t, p_, o):
        """Point on the head shell: t = angle from front, p_ = elevation."""
        z = H - .008 + hh * .97 * sin(p_); q = [float(i(z)) for i in hI]
        a = t - pi / 2; c_, e = cos(a), sin(a); ex = q[4]; o2 = (o - 1) * .11
        return (q[2] + (q[0] + o2) * abs(c_) ** (2 / ex) * (1 if c_ >= 0 else -1), q[3] + (q[1] + o2) * abs(e) ** (2 / ex) * (1 if e >= 0 else -1), z)
    d['hsurf'] = hsurf
    c = (0, 0, 0); FN = dict(fn=hsurf)
    k.patch(c, c, 60, 43, SH2, 44, 9, 1.055, 3.2, thick=.09, **FN)
    k.patch(c, c, 56, 39.5, VI, 44, 9, 1.085, 3.2, thick=.05, **FN)
    for x in (1, -1):   # ear pods
        k.lathe([(0, 0), (.032, 0), (.034, .006), (.026, .018), (0, .02)], (x * hw * .97, .004, H - .012), SH2, 20, (0, 90 * x, 0))
        k.torus(.018, .003, (x * (hw * .97 + .018), .004, H - .012), GL, 18, 6, (0, 90, 0))
    # eyes and mouth
    for x, s_ in ((1, 'L'), (-1, 'R')):
        k.bone = 'eye.' + s_
        k.patch(c, c, 10 if f else 9.5, 11.5 if f else 8.5, GL, 22, 4, 1.11, 2.3 if f else 2.8, 24 * x, 2, **FN)
        if f:  # lashes
            for a in (0, 1): k.patch(c, c, 3.6, 1.4, GL, 10, 2, 1.11, 2, (34 + a * 1.5) * x, 13 - a * 6, **FN)
    k.bone = 'head'
    def onface(t, p_, o=1.11): return hsurf(rad(t), rad(p_), o)
    k.tube([onface(t, -21 - (3.5 if f else 1) + (t / 13) ** 2 * 5) for t in np.linspace(-13, 13, 11)], [.0015] + [.0032] * 9 + [.0015], GL, 6)
    if f: k.sph(.0065, onface(0, 28, 1.09), GL, 10)
    else:  # LED meese (moustache)
        for x in (1, -1):
            k.tube([onface(x * t, -13.5 + 3.2 * sin(t / 26 * 5.2) + (max(0, t - 14) * .55)) for t in np.linspace(1.5, 25, 10)], [.004, .006, .0068, .0066, .006, .0052, .0044, .0036, .0026, .001], GL, 6)
    # hair / cap line
    if f:
        k.loft([(H - .075, .07, .05, 0, .06, 2.2), (H - .02, hw * 1.03, .092, 0, .03, 2.2), (H + .05, hw * 1.06, .108, 0, .016, 2.2), (H + .108, hw * .84, .096, 0, .012, 2.1), (H + .14, hw * .44, .055, 0, .01, 2), (H + .15, .002, .002, 0, .01, 2)], HA, 32, 5)
        for x in (1, -1):   # swept fringe
            k.loft([(0, .006, .012, 0, 0, 2), (.05, .017, .03, 0, 0, 2), (.12, .02, .034, 0, 0, 2), (.17, .006, .01, 0, 0, 2)], HA, 14, 4, T(x * .088, -.045, H - .035) @ R(-24, x * -26, 0))
        k.tube([(0, -.07, H + .118), (0, 0, H + .152), (0, .06, H + .135)], .0035, GO, 6)
        k.sph(.009, (0, -.082, H + .105), GO, 12)
    # ---- arms
    for x, s_ in ((1, 'L'), (-1, 'R')):
        sx = d['sx'] * x; q = 1. if f else 1.22
        k.bone = 'shoulder.' + s_
        k.sph(.037 * q, (sx * .93, 0, zsh), DK, 16)
        k.bone = 'arm.' + s_
        k.sph(.044 * q, (sx + x * .004, 0, zsh), DK, 16)
        k.loft([(zsh - .08, .036 * q, .038 * q, sx, 0, 2.3), (zsh - .13, .037 * q, .041 * q, sx, 0, 2.3), (zel + .05, .032 * q, .035 * q, sx, 0, 2.3), (zel + .035, .024 * q, .026 * q, sx, 0, 2.2)], SH, 20, 4)
        k.bone = 'fore.' + s_
        k.cyl(.027 * q, .062 * q, (sx, 0, zel), DK, 18, (0, 90, 0), b=.006)
        k.cyl(.013 * q, .066 * q, (sx, 0, zel), GL, 14, (0, 90, 0), b=.003)
        k.loft([(zel - .03, .024 * q, .026 * q, sx, 0, 2.2), (zel - .05, .035 * q, .039 * q, sx, 0, 2.4), (zel - .11, .037 * q, .041 * q, sx, .002, 2.5), (zwr + .045, .028 * q, .032 * q, sx, 0, 2.4), (zwr + .02, .023 * q, .026 * q, sx, 0, 2.2)], SH, 20, 4)
        k.loft([(zel - .1, .0385 * q, .0425 * q, sx, .002, 2.5), (zel - .125, .038 * q, .042 * q, sx, .002, 2.5)], SH2, 20, 2)
        for i in range(4 if f else 1):   # bangles / kada
            k.torus((.032 if f else .036) * 1., .0036 if f else .0055, (sx, 0, zwr + .026 + i * .0095), GO if i % 2 == 0 else SH2, 22, 6, s=(1, 1.1, 1))
        # hand
        k.bone = 'hand.' + s_
        k.sph(.021 * q, (sx, 0, zwr), DK, 12)
        q2 = 1. if f else 1.14
        M = T(sx, 0, zwr - .012)
        k.loft([(0, .013 * q2, .021 * q2, 0, 0, 2.4), (-.022, .0165 * q2, .036 * q2, 0, -.002, 2.8), (-.06, .0165 * q2, .039 * q2, 0, -.002, 2.8), (-.078, .012 * q2, .034 * q2, 0, -.002, 2.6)], SH, 16, 3, M)
        for i in range(4):
            y = (-.029 + i * .019) * q2; ln = [.03, .034, .032, .026][i]
            m1 = M @ T(0, y, -.076) @ R(0, x * 24, 0)
            k.loft([(0, .007, .0078, 0, 0, 2), (-.006, .0092, .009, 0, 0, 2.2), (-ln, .0082, .0082, 0, 0, 2.2), (-ln - .004, .005, .005, 0, 0, 2)], DK, 10, 2, m1)
            m2 = m1 @ T(0, 0, -ln - .003) @ R(0, x * 48, 0)
            k.loft([(0, .006, .006, 0, 0, 2), (-.005, .0084, .0084, 0, 0, 2.2), (-ln * .8, .0074, .0074, 0, 0, 2.1), (-ln * .8 - .007, .002, .002, 0, 0, 2)], SH, 10, 2, m2)
        m1 = M @ T(-x * .004, -.036 * q2, -.026) @ R(38, x * 10, 0)
        k.loft([(0, .009, .009, 0, 0, 2), (-.026, .0095, .0095, 0, 0, 2.1), (-.03, .006, .006, 0, 0, 2)], DK, 10, 2, m1)
        k.loft([(0, .006, .006, 0, 0, 2), (-.005, .009, .009, 0, 0, 2.1), (-.024, .0076, .0076, 0, 0, 2.1), (-.031, .002, .002, 0, 0, 2)], SH, 10, 2, m1 @ T(0, 0, -.031) @ R(-14, x * 14, 0))
    # ---- legs
    zh, zk, za = d['zhip'], d['zkn'], d['zan']
    foot, k = k, Kit('acc_legs'); kn = Kit('acc_knees')
    for x, s_ in ((1, 'L'), (-1, 'R')):
        hx = d['hx'] * x; q = 1. if f else 1.06
        k.bone = 'thigh.' + s_
        k.sph(.056 * q, (hx, 0, zh - .005), DK, 16)
        k.loft([(zh - .02, .05 * q, .062 * q, hx + x * .004, .002, 2.2), (zh - .07, .07 * q, .082 * q, hx + x * .006, .002, 2.35), (zh - .15, .069 * q, .08 * q, hx + x * .004, -.002, 2.4), (zh - .27, .054 * q, .064 * q, hx + x * .001, -.004, 2.4), (zk + .058, .045 * q, .053 * q, hx, -.003, 2.4), (zk + .036, .034 * q, .04 * q, hx, 0, 2.2)], SH, 24, 5)
        k.bone = 'shin.' + s_
        k.cyl(.037 * q, .084 * q, (hx, 0, zk), DK, 20, (0, 90, 0), b=.008)
        k.cyl(.02 * q, .09 * q, (hx, 0, zk), GL, 16, (0, 90, 0), b=.004)
        (k if f else kn).bone = 'shin.' + s_; (k if f else kn).loft([(zk + .05, .01, .006, hx, -.045 * q, 2.2), (zk + .035, .03 * q, .015 * q, hx, -.045 * q, 2.4), (zk, .037 * q, .02 * q, hx, -.044 * q, 2.5), (zk - .045, .026 * q, .014 * q, hx, -.043 * q, 2.3), (zk - .056, .008, .004, hx, -.04 * q, 2)], SH2, 18, 4)
        k.loft([(zk - .034, .034 * q, .037 * q, hx, .004, 2.2), (zk - .065, .047 * q, .055 * q, hx, .009, 2.4), (zk - .14, .05 * q, .063 * q, hx, .014, 2.4), (zk - .25, .037 * q, .045 * q, hx, .006, 2.4), (za + .055, .031 * q, .036 * q, hx, .002, 2.3), (za + .03, .026 * q, .03 * q, hx, 0, 2.2)], SH, 24, 5)
        k.box((.012, .006, .12), (hx, -.052 * q, zk - .16), GL, b=.0028, rot=(4, 0, 0))
        for i in range(2 if f else 1): k.torus(.034 * q, .0045, (hx, .002, za + .05 + i * .012), GO, 22, 6, s=(1, 1.15, 1))
        if f:
            for i in range(9):
                a = 2 * pi * i / 9; k.sph(.0052, (hx + .036 * cos(a), .002 + .041 * sin(a), za + .04), GO, 8)
        leg, k = k, foot
        # sneaker (foot + toe bones)
        k.bone = 'foot.' + s_
        k.sph(.03 * q, (hx, 0, za), DK, 14)
        y2 = lambda z: T(hx, 0, 0) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # loft z -> -Y
        ft = y2(0)
        q3 = .96 if f else 1.06
        toe = lambda t: {'toe.' + s_: 1.} if t > .74 else ({'foot.' + s_: 1.} if t < .6 else {'foot.' + s_: (.74 - t) / .14, 'toe.' + s_: (t - .6) / .14})
        k.loft([(-.082, .012, .014, 0, .035, 2.2), (-.078, .03 * q3, .03, 0, .045, 2.4), (-.045, .04 * q3, .045, 0, .057, 2.6), (.0, .043 * q3, .048, 0, .06, 2.5), (.045, .045 * q3, .037, 0, .05, 2.5), (.1, .05 * q3, .029, 0, .043, 2.6), (.145, .047 * q3, .025, 0, .04, 2.6), (.178, .03 * q3, .018, 0, .035, 2.3), (.186, .008, .008, 0, .032, 2)], SH2, 22, 4, ft, bones=toe)
        k.loft([(-.09, .02, .008, 0, .014, 3), (-.086, .036 * q3, .013, 0, .015, 3.5), (-.045, .045 * q3, .015, 0, .015, 4), (.03, .046 * q3, .015, 0, .0145, 4), (.1, .054 * q3, .014, 0, .0145, 4), (.15, .051 * q3, .0135, 0, .015, 3.6), (.186, .032 * q3, .011, 0, .018, 3), (.193, .012, .006, 0, .02, 2.4)], WH, 24, 3, ft, bones=toe)
        k.loft([(-.093, .024, .0035, 0, .016, 3), (-.089, .0375 * q3, .0035, 0, .016, 3.5), (-.045, .0465 * q3, .0035, 0, .016, 4), (.03, .0475 * q3, .0035, 0, .0155, 4)], GL, 24, 2, ft)
        for i in range(3):
            yy = -.035 - i * .024
            k.tube([(hx - .02, yy, .083 - i * .0085), (hx, yy, .1 - i * .012), (hx + .02, yy, .083 - i * .0085)], .0036, WH, 6)
        k.loft([(.072, .03 * q3, .034, hx, .004, 2.3), (.098, .037 * q3, .042, hx, .003, 2.3), (.112, .034 * q3, .039, hx, .003, 2.3)], DK, 20, 2)
        foot, k = k, leg
    d['legs'] = [leg.build(arm=arm)] + ([] if f else [kn.build(arm=arm)])
    ob = foot.build(arm=arm)
    return ob, surf


def one(n1, v, fc, wt, uu=None):
    """Keep only the outer layer of a cloth: its material draws both faces, so an inner layer could only poke through."""
    k_ = [i for i, f_ in enumerate(fc) if max(f_) < n1]; return v[:n1], [fc[i] for i in k_], wt[:n1], [uu[i] for i in k_] if uu else None


def accessories(g, d, arm, surf):
    f = d['f']; out = []; H = d['head']; zsh = d['zsh']
    TB = chain([f'tail{i}' for i in range(1, 5)]); BB = chain([f'braid{i}' for i in range(1, 5)])
    tp = d['tail']
    # --- silk drape over the left shoulder: pallu (f) / angavastram (m)
    k = Kit('acc_drape'); k.bone = 'chest'
    if f: path = [(z, a) for z, a in zip(np.linspace(1.135, 1.355, 16), np.linspace(-160, -52, 16))]
    else: path = [(z, a) for z, a in zip(np.linspace(1.02, 1.42, 16), np.linspace(-68, -50, 16))]
    pts = []
    for i, (z, a) in enumerate(path):
        p = surf(max(z, 1.17 if not f else 0), a, 1.) + (Vector((cos(rad(a)), sin(rad(a)), 0)) * (.028 if f else .052)); p.z = z
        t = Vector((.25, 0, 1)) if f else Vector((1, 0, .05))
        pts.append((p, t))
    if f: pts = [(p + Vector((0, 0, -.02)), Vector((.15 + .85 * i / 15, -.1, 1 - .8 * i / 15))) for i, (p, t) in enumerate(pts)]
    top = Vector((d['sx'] * .62, -.02, zsh + (.062 if f else .07)))
    pts += [(top + Vector((0, -.02, -.002)), (1, 0, 0)), (top + Vector((0, .03, .002)), (1, 0, 0)), (top + Vector((0, .085, -.012)), (1, 0, 0))]
    k.ribbon(pts, .1 if f else .085, S2, thick=.008, urep=4, nw=6, sag=.004)
    tl = [tp[0].lerp(tp[1], 0) + Vector((0, 0, .012))] + [tp[0].lerp(tp[4], t) for t in np.linspace(.06, 1.05, 16)]
    k.ribbon([(p, (1, 0, 0)) for p in tl], [.1 + .05 * i / 16 for i in range(17)] if f else .1, S2, bones=TB, thick=.007, urep=4, nw=6, sag=.006)
    if f:
        for i in range(9):   # tassels
            p = tl[-1]; k.commit(*_drop((p.x - .068 + i * .017, p.y, p.z - .016), .0055, .02), GO, weights=[{'tail4': 1.}] * 13)
    out.append(k.build(arm=arm))
    if f:
        # --- long braid with jasmine and gold tip
        k = Kit('acc_braid'); bp = d['braid']
        n = 13
        for i in range(n):
            t = i / (n - 1); p = bp[0].lerp(bp[4], t * .94); r = .036 * (1 - t * .48)
            w = BB(t)
            for x in (1, -1):
                v0 = len(k.v)
                k.sph(r, (p.x + x * r * .42, p.y, p.z), HA, 12, (.85, .72, .95), (0, x * 32, 0))
                for q in range(v0, len(k.v)): k.vb[q] = w
        k2 = Kit('acc_jasmine')
        rng = np.random.default_rng(4)
        def flower(p, r, w, nrm=None):
            v0 = len(k2.v); a0 = rng.random() * 6
            for j in range(5):
                a = a0 + 2 * pi * j / 5
                k2.sph(r * .62, (p[0] + cos(a) * r * .62, p[1] + rng.random() * .003, p[2] + sin(a) * r * .62), WH, 6, (1, .6, 1))
            k2.sph(r * .3, (p[0], p[1] + r * .25, p[2]), GO, 6)
            for q in range(v0, len(k2.v)): k2.vb[q] = w
        for i in range(26):   # crescent where the braid begins
            a = rad(200 + 140 * i / 25); r = .062
            flower((cos(a) * r, .108 + .02 * abs(cos(a)) * -1 + .012 * (i % 2), H + .012 + sin(a) * r * .8), .0125, {'head': 1.})
        for i in range(12):
            t = i / 11; p = bp[0].lerp(bp[4], t * .9)
            flower((p.x + .026 * sin(i * 1.25) * (1 - t * .4), p.y + .03 * (1 - t * .4), p.z), .0125 * (1 - t * .25), BB(t))
        for i, r in enumerate((.02, .024, .018)):
            v0 = len(k.v); p = bp[4]; k.sph(r, (p.x, p.y - .004, p.z + .006 - i * .02), GO if i != 1 else SH2, 14, (1, 1, .7))
            for q in range(v0, len(k.v)): k.vb[q] = {'braid4': 1.}
        out += [k.build(arm=arm), k2.build(arm=arm)]
        # --- jhumka earrings
        k = Kit('acc_jhumka')
        for x, s_ in ((1, 'L'), (-1, 'R')):
            k.bone = 'ear.' + s_; p = (x * .112, .008, H - .05)
            k.sph(.008, p, GO, 10)
            k.lathe([(.004, .0), (.012, -.006), (.018, -.018), (.0205, -.028), (.0185, -.029), (.002, -.02)][::-1], (p[0], p[1], p[2] - .008), GO, 16)
            for i in range(8): a = 2 * pi * i / 8; k.sph(.0032, (p[0] + .0185 * cos(a), p[1] + .0185 * sin(a), p[2] - .04), WH, 6)
        out.append(k.build(arm=arm))
    else:
        # --- Mysuru peta: wrapped silk turban with gold band, crest and tail
        k = Kit('acc_turban'); k.bone = 'head'
        rng = np.random.default_rng(2)
        for i in range(8):
            t = i / 7; z = H + .048 + .075 * t; r = .122 - .042 * t ** 1.6
            tilt = (14 if i % 2 else -12) * (1 - .3 * t)
            k.torus(r, .0225 - .003 * t, (0, .008, z), S2, 36, 12, (-6, tilt, 0), (1, 1.06, .95))
        k.sph(.085, (0, .008, H + .095), S2, 24, (1, 1.05, .75))
        for u in range(len(k.luv)): pass
        k.torus(.134, .0068, (0, .008, H + .05), GO, 40, 8, (-6, -12, 0), (1, 1.06, 1.6))
        k.lathe([(0, 0), (.024, 0), (.027, .006), (.018, .013), (0, .015)], (0, -.142, H + .078), GO, 18, (76, 0, 0))
        k.sph(.011, (0, -.157, H + .081), GL, 12)
        for i in range(5):  # crest feather
            a = (i - 2) * 15
            k.loft([(0, .003, .002, 0, 0, 2), (.03, .009, .003, 0, 0, 2), (.055 - abs(i - 2) * .006, .0065, .002, 0, 0, 2), (.068 - abs(i - 2) * .006, .001, .001, 0, 0, 2)], GO, 10, 3, T(0, -.132, H + .09) @ R(-8, a, 0))
        bp = d['braid']
        k.ribbon([(bp[0].lerp(bp[4], t) + Vector((0, 0, .02 * (1 - t))), (1, .1, 0)) for t in np.linspace(0, 1.05, 13)], [.045 + .035 * i / 12 for i in range(13)], S2, bones=BB, thick=.007, urep=5, nw=5, sag=.006)
        out.append(k.build(arm=arm))
        # plain cap of hair shell for skins without a turban
        k = Kit('acc_hair'); k.bone = 'head'
        k.loft([(H - .06, .075, .05, 0, .058, 2.2), (H - .01, .107, .09, 0, .03, 2.2), (H + .055, .111, .11, 0, .012, 2.2), (H + .115, .092, .1, 0, .004, 2.1), (H + .15, .05, .06, 0, .0, 2), (H + .16, .002, .002, 0, 0, 2)], HA, 32, 5)
        for i in range(5):
            k.loft([(0, .012, .02, 0, 0, 2), (.05, .024, .032, 0, -.008, 2), (.1, .016, .02, 0, -.02, 2), (.125, .002, .002, 0, -.03, 2)], HA, 14, 4, T(-.066 + i * .033, -.052 + abs(i - 2) * .008, H + .095) @ R(38, (i - 2) * -10, 0))
        out.append(k.build(arm=arm))
    # --- clothing -------------------------------------------------------
    hw = .128 if f else .132
    def torso(z, a, o):
        """Garment surface: follows the chest, then falls straight to the hips."""
        zc = 1.17
        if z >= zc: p = surf(z, a, 1.); q = Vector((p.x, p.y, 0)); o += .012 * max(0, (1.3 - z) / .13) * (0 if f else 1); return Vector((p.x, p.y, z)) + q.normalized() * o
        t = (zc - z) / (zc - .9); o += 0 if f else .012; p = surf(zc, a, 1.); c_, e_ = cos(rad(a)), sin(rad(a)); h_ = Vector((hw * 1.12 * c_, .118 * e_ + .006, 0)); m = Vector((p.x, p.y, 0)).lerp(h_, t ** .8); return Vector((m.x, m.y, z)) + m.normalized() * o
    def sheet(k, z0, z1, a0, a1, o, st, nz=10, na=36, flare=0., th=.012):
        v, fc, wt, uu = [], [], [], []
        for side in (0, 1):
            for i in range(nz + 1):
                z = z0 + (z1 - z0) * i / nz
                for j in range(na + 1):
                    a = a0 + (a1 - a0) * j / na; v.append(torso(z, a, o - side * th + flare * (1 - i / nz) ** 2 * (1 + .35 * sin(rad(a) * 9))))
                    u_ = max(0, min(1, (z - 1.0) / .14)); l_ = max(0, min(1, (.93 - z) / .2)); l_ = .92 * l_ * l_ * (3 - 2 * l_); sd = max(0, min(1, .5 + cos(rad(a)) * 1.7)); h_ = (1 - u_) * (1 - l_); wt.append({'chest': u_, 'spine': h_ * .5 * max(0, min(1, (z - .9) / .08)), 'hips': h_ * (1 - .5 * max(0, min(1, (z - .9) / .08))), 'thigh.L': (1 - u_) * l_ * sd, 'thigh.R': (1 - u_) * l_ * (1 - sd)})
        q = na + 1; n1 = (nz + 1) * q
        for side in (0, 1):
            for i in range(nz):
                for j in range(na):
                    b_ = side * n1 + i * q + j; e_ = b_ + 1 - (na if a1 - a0 >= 360 and j == na - 1 else 0); r_ = (b_, e_, e_ + q, b_ + q); fc.append(r_ if not side else r_[::-1]); w_ = [(j / na * 6, i / nz), ((j + 1) / na * 6, i / nz), ((j + 1) / na * 6, (i + 1) / nz), (j / na * 6, (i + 1) / nz)]; uu.append(w_ if not side else w_[::-1])
        for i in range(nz):   # open edges
            for j in (0, na): b_ = i * q + j; r_ = (b_, b_ + q, n1 + b_ + q, n1 + b_); fc.append(r_ if j == 0 else r_[::-1]); uu.append([(0, .5)] * 4)
        for j in range(na):
            for i in (0, nz): b_ = i * q + j; r_ = (b_ + 1, b_, n1 + b_, n1 + b_ + 1); fc.append(r_ if i == 0 else r_[::-1]); uu.append([(0, .5)] * 4)
        v, fc, wt, uu = one(n1, v, fc, wt, uu); k.commit(v, fc, st, weights=wt, uvs=uu if st.mat.startswith('silk') else None)
    if f:   # pleated half-saree skirt with a zari border, follows the legs
        k = Kit('acc_skirt'); n, m = 96, 14; v, fc, uu, wt = [], [], [], []
        for side in (0, 1):
            for i in range(m + 1):
                t = i / m; z = 1.012 - .53 * t; rx = .116 + .14 * t ** .68; ry = .1 + .14 * t ** .62
                for j in range(n):
                    a = 2 * pi * j / n; pl = (.5 + .5 * cos(a * 24)) * .02 * t ** .7; o = pl - side * .008; c_, e_ = cos(a), sin(a); v.append(((rx + o) * c_, (ry + o) * e_ + .004, z)); sd = max(0, min(1, .5 + c_ * 1.7)); w_ = max(0, min(1, (t - .03) / .36)); w_ = .96 * w_ * w_ * (3 - 2 * w_); wt.append({'hips': 1 - w_, 'thigh.L': w_ * sd, 'thigh.R': w_ * (1 - sd)})
        n1 = (m + 1) * n
        for side in (0, 1):
            for i in range(m):
                for j in range(n):
                    j2 = (j + 1) % n; b_ = side * n1 + i * n; r_ = (b_ + n + j, b_ + n + j2, b_ + j2, b_ + j); w_ = [(j / n * 9, 1 - (i + 1) / m), ((j + 1) / n * 9, 1 - (i + 1) / m), ((j + 1) / n * 9, 1 - i / m), (j / n * 9, 1 - i / m)]; w_ = [(p_, .06 + .74 * q_) for p_, q_ in w_]; w_ = [(p_, q_ - .06 if q_ < .13 else q_) for p_, q_ in w_]; fc.append(r_ if not side else r_[::-1]); uu.append(w_ if not side else w_[::-1])
        for j in range(n): j2 = (j + 1) % n; b_ = m * n; fc.append((n1 + b_ + j, n1 + b_ + j2, b_ + j2, b_ + j)); uu.append([(0, .02)] * 4)
        v, fc, wt, uu = one(n1, v, fc, wt, uu); k.commit(v, fc, SI, weights=wt, uvs=uu); k.bone = 'hips'; k.loft([(.998, .124, .104, 0, .004, 2.3), (1.022, .121, .101, 0, .003, 2.3)], GO, 40, 2, cap=False)
        [k.sph(.008, (.127 * cos(a), .107 * sin(a) + .004, 1.0), GO, 8) for a in np.arange(26) * 2 * pi / 26]; out.append(k.build(arm=arm))
    else:   # panche (dhoti): draped legs to mid-calf, waist wrap and front pleats
        k = Kit('acc_dhoti')
        for x, s_ in ((1, 'L'), (-1, 'R')):
            hx = d['hx'] * x; n, m = 40, 18; v, fc, uu, wt = [], [], [], []
            for side in (0, 1):
                for i in range(m + 1):
                    t = i / m; z = .93 - .71 * t; r_ = np.interp(t, [0, .2, .5, .66, .8, 1], [.088, .11, .108, .11, .1, .088])
                    for j in range(n):
                        a = 2 * pi * j / n; o = .011 * sin(a * 7 + t * 5) * min(1, t * 3) - side * .008; v.append((hx + x * .008 + (r_ + o) * cos(a), .006 + (r_ * 1.06 + o) * sin(a), z)); kw = max(0, min(1, (.56 - z) / .15)); hw_ = max(0, min(1, (z - .84) / .09)); wt.append({'hips': hw_, 'thigh.' + s_: (1 - hw_) * (1 - kw), 'shin.' + s_: (1 - hw_) * kw})
            n1 = (m + 1) * n
            for side in (0, 1):
                for i in range(m):
                    for j in range(n):
                        j2 = (j + 1) % n; b_ = side * n1 + i * n; q4 = (b_ + n + j, b_ + n + j2, b_ + j2, b_ + j); vv = lambda t: (.0 + .085 * (1 - t) / .1) if t > .9 else .2 + .0 * t; w_ = [(j / n * 4, vv((i + 1) / m)), ((j + 1) / n * 4, vv((i + 1) / m)), ((j + 1) / n * 4, vv(i / m)), (j / n * 4, vv(i / m))]; fc.append(q4 if not side else q4[::-1]); uu.append(w_ if not side else w_[::-1])
            for j in range(n): j2 = (j + 1) % n; b_ = m * n; fc.append((n1 + b_ + j, n1 + b_ + j2, b_ + j2, b_ + j)); uu.append([(0, .02)] * 4)
            v, fc, wt, uu = one(n1, v, fc, wt, uu); k.commit(v, fc, SI, weights=wt, uvs=uu)
        k.bone = 'hips'; k.loft([(.86, .142, .118, 0, .006, 2.5), (.92, .148, .124, 0, .007, 2.5), (1.0, .128, .106, 0, .004, 2.4), (1.018, .118, .098, 0, .002, 2.4)], SI, 36, 3, cap=False); k.loft([(.992, .134, .112, 0, .004, 2.4), (1.012, .13, .108, 0, .003, 2.4)], GO, 36, 2, cap=False)
        for i in range(5):   # front pleats swing with the hips
            xx = (i - 2) * .017; k.ribbon([(Vector((xx, -.13 - .004 * (i % 2) - .02 * t, 1.0 - .5 * t)), (1, .0, 0)) for t in np.linspace(0, 1, 8)], [.02 + .022 * t for t in np.linspace(0, 1, 8)], SI, thick=.006, nw=2, urep=0., bones=lambda t: {'hips': 1 - .35 * t, 'thigh.L': .175 * t, 'thigh.R': .175 * t})
        out.append(k.build(arm=arm))
    k = Kit('acc_jacket'); gap = 13 if f else 11   # open front, stand collar
    sheet(k, .945 if f else .92, 1.355 if f else 1.4, -90 + gap, 270 - gap, .029, CL, 12, 40, .022)
    k.bone = 'chest'; zc_ = 1.375 if f else 1.44; k.torus(.066 if f else .082, .011, (0, .008, zc_), CL, 30, 8, s=(1, .86, 1.7), arc=360)
    for x in (1, -1):
        for z in np.linspace(1.16, 1.32, 4): k.sph(.0065, torso(z, -90 + x * (gap + 3), .033), GO, 8)
    k.box((.045, .006, .05), torso(1.26, -58, .034), CL, (0, 0, 24), b=.002); out.append(k.build(arm=arm))
    def arms(k, st, full, r=1., trim=GO):
        for x, s_ in ((1, 'L'), (-1, 'R')):
            sx = d['sx'] * x; q = (1. if f else 1.2) * r; k.bone = 'arm.' + s_; ze = d['zel']
            up = [(zsh + .066 * q, .008, .008, sx - x * .004, 0, 2), (zsh + .06 * q, .034 * q, .038 * q, sx - x * .002, 0, 2), (zsh + .022, .055 * q, .058 * q, sx + x * .005, 0, 2.2), (zsh - .06, .054 * q, .057 * q, sx + x * .005, 0, 2.3)]
            if not full:
                k.loft(up + [(ze + .11, .052 * q, .056 * q, sx + x * .002, 0, 2.3), (ze + .095, .047 * q, .051 * q, sx + x * .002, 0, 2.3)], st, 24, 4); k.loft([(ze + .117, .0535 * q, .0575 * q, sx + x * .002, 0, 2.3), (ze + .099, .0535 * q, .0575 * q, sx + x * .002, 0, 2.3)], trim, 24, 2); continue
            k.loft(up + [(ze + .02, .044 * q, .049 * q, sx, 0, 2.3), (ze - .008, .039 * q, .044 * q, sx, 0, 2.2)], st, 24, 4)
            k.bone = 'fore.' + s_; k.sph(.0435 * q, (sx, 0, ze), st, 16, (1, 1.1, 1)); k.loft([(ze + .012, .04 * q, .045 * q, sx, 0, 2.2), (ze - .03, .046 * q, .051 * q, sx, 0, 2.3), (d['zwr'] + .075, .04 * q, .044 * q, sx, 0, 2.4), (d['zwr'] + .055, .034 * q, .038 * q, sx, 0, 2.3)], st, 22, 4); k.loft([(d['zwr'] + .08, .042 * q, .046 * q, sx, 0, 2.4), (d['zwr'] + .058, .04 * q, .044 * q, sx, 0, 2.4)], trim, 22, 2)
    if f:   # puffed blouse sleeves
        k = Kit('acc_puff')
        for x, s_ in ((1, 'L'), (-1, 'R')):
            sx = d['sx'] * x; q = 1.; k.bone = 'arm.' + s_
            k.loft([(zsh + .056, .002, .002, sx + x * .004, 0, 2), (zsh + .052, .018 * q, .022 * q, sx + x * .005, 0, 2), (zsh + .036, .038 * q, .043 * q, sx + x * .007, 0, 2.1), (zsh + .004, .05 * q, .053 * q, sx + x * .008, 0, 2.2), (zsh - .035, .05 * q, .052 * q, sx + x * .008, 0, 2.3), (zsh - .07, .045 * q, .047 * q, sx + x * .006, 0, 2.4)], SI, 24, 4, uvs=True, urep=3)
            k.loft([(zsh - .064, .049 * q, .051 * q, sx + x * .007, 0, 2.4), (zsh - .08, .047 * q, .049 * q, sx + x * .006, 0, 2.4)], GO, 24, 2)
        out.append(k.build(arm=arm))
    k = Kit('acc_sleeves'); arms(k, CL, True, 1.06, SH2); out.append(k.build(arm=arm))
    k = Kit('acc_long'); arms(k, TP, True); out.append(k.build(arm=arm))
    k = Kit('acc_half'); arms(k, TP, False, .95, SH2); out.append(k.build(arm=arm))
    k = Kit('acc_halfc'); arms(k, CL, False, 1.08, GO); out.append(k.build(arm=arm))
    top = 1.382 if f else 1.424
    def badge(k, z=1.285, o=.03): p = torso(z, -90, o); k.bone = 'chest'; k.lathe([(0, 0), (.02, 0), (.021, .004), (.016, .008), (0, .007)], (0, p.y + .004, z), DK, 18, (90, 0, 0)); k.torus(.0125, .0028, (0, p.y - .003, z), GL, 18, 6, (90, 0, 0))
    def neck(k, st, o, band=GO): k.loft([(top - .012, *(abs(torso(top - .012, q_, o).dot(Vector(ax))) for q_, ax in ((0, (1, 0, 0)), (90, (0, 1, 0)))), 0, 0, 2.6), (top + .006, *(abs(torso(top, q_, o + .002).dot(Vector(ax))) for q_, ax in ((0, (1, 0, 0)), (90, (0, 1, 0)))), 0, 0, 2.6)], band, 36, 2, cap=False)
    # --- shirt: closed front, small collar, buttons and pocket
    k = Kit('acc_shirt'); sheet(k, .93, top, -90, 270, .016, TP, 13, 48, .006); k.bone = 'chest'
    neck(k, TP, .019, TP); k.torus(.067 if f else .1, .009, (0, .004, top + .012), TP, 30, 8, s=(1, .78 if not f else .8, 1.5))
    for x in (1, -1): k.ribbon([(torso(top + .012 - .05 * t, -90 + x * (4 + 20 * (1 - t)), .024), (x * .9, -.1, .45)) for t in np.linspace(0, 1, 5)], [.034, .036, .032, .02, .006], TP, thick=.005, nw=2)
    k.ribbon([(torso(z, -90, .0195), (1, 0, 0)) for z in np.linspace(.94, top - .01, 14)], .026, TP, thick=.004, nw=2, bones=lambda t: {'chest': min(1, max(0, (t * (top - .95) - .06) / .14)), 'spine': .5 * (1 - min(1, max(0, (t * (top - .95) - .06) / .14))), 'hips': .5 * (1 - min(1, max(0, (t * (top - .95) - .06) / .14)))})
    for z in np.linspace(1.12, top - .05, 5): k.sph(.0052, torso(z, -90, .0225), WH, 8)
    k.box((.05, .006, .055), torso(1.27, -57, .019), TP, (0, 0, 26), b=.002); badge(k, 1.3 if not f else 1.27, .02) if False else None; out.append(k.build(arm=arm))
    # --- round-neck T-shirt with a printed stripe
    k = Kit('acc_tee'); sheet(k, .935, top, -90, 270, .014, TP, 13, 48, .004); neck(k, TP, .016, SH2); badge(k, 1.29 if not f else 1.27, .017); out.append(k.build(arm=arm))
    # --- long kurta: placket, stand collar, hem above the knee
    k = Kit('acc_kurta'); sheet(k, .69, top, -90, 270, .015, TP, 20, 52, .06); neck(k, TP, .018, GO); k.bone = 'chest'; k.ribbon([(torso(z, -90, .019), (1, 0, 0)) for z in np.linspace(1.17, top, 8)], .03, GO, thick=.004, nw=2)
    for z in np.linspace(1.19, top - .03, 4): k.sph(.0055, torso(z, -90, .023), WH, 8)
    out.append(k.build(arm=arm))
    # --- closed long coat (bandhgala; also the raincoat)
    k = Kit('acc_coat'); sheet(k, .745, top + .012, -90, 270, .026, CL, 20, 52, .055); zc_ = 1.38 if f else 1.43; k.bone = 'chest'; k.torus(.066 if f else .084, .012, (0, .006, zc_), CL, 30, 8, s=(1, .88, 1.9)); k.torus(.068 if f else .086, .0045, (0, .006, zc_ + .018), GO, 30, 6, s=(1, .88, 1))
    k.ribbon([(torso(z, -90 + 2, .031), (1, 0, 0)) for z in np.linspace(1.165, top, 9)], .012, GO, thick=.004, nw=1)
    for z in np.linspace(1.17, top - .02, 6): k.sph(.0075, torso(z, -90 - 3, .031), GO, 8)
    k.box((.05, .006, .012), torso(1.29, -56, .031), GO, (0, 0, 26), b=.002); out.append(k.build(arm=arm))
    # --- waist sash with a hanging end
    k = Kit('acc_sash'); k.bone = 'spine'
    e = [[abs(torso(z, q_, .058).x if q_ == 0 else torso(z, q_, .058).y) for q_ in (0, 90)] for z in (.985, 1.02, 1.06)]
    k.loft([(z, a_ + .002 * j, b_ + .002 * j, 0, 0, 2.5) for j, (z, (a_, b_)) in enumerate(zip((.985, 1.02, 1.06), e))], S2, 40, 4, cap=False, uvs=True, urep=6)
    for z, (a_, b_) in zip((.985, 1.06), (e[0], e[2])): k.loft([(z - .004, a_ + .003, b_ + .003, 0, 0, 2.5), (z + .004, a_ + .003, b_ + .003, 0, 0, 2.5)], GO, 40, 2, cap=False)
    k.ribbon([(torso(z, -62, .066 + .03 * i / 9), (.9, .45, 0)) for i, z in enumerate(np.linspace(1.04, .74, 10))], [.05 + .025 * i / 9 for i in range(10)], S2, thick=.006, urep=3, nw=4, bones=lambda t: {'hips': 1 - .5 * t, 'thigh.L': .5 * t}); out.append(k.build(arm=arm))
    # --- trousers, and the shorts worn under a skirt or a folded lungi
    for short in (0, 1):
        k = Kit('acc_shorts' if short else 'acc_trousers'); k.bone = 'hips'; k.loft([(.845, .078, .09, 0, .004, 2.6), (.865, hw * 1.06, .104, 0, .004, 2.8), (.92, hw * 1.12, .113, 0, .005, 2.7), (.975, hw * 1.04, .104, 0, .004, 2.6), (1.004, hw * .95, .094, 0, .002, 2.5)], LO, 32, 4); k.loft([(.978, hw * 1.05, .106, 0, .004, 2.6), (.998, hw * 1.01, .1, 0, .003, 2.6)], DK, 32, 2, cap=False); k.box((.034, .008, .026), (0, -.107, .988), GO, b=.003)
        zs_ = [.905, .85, .79, .72, .64, .57, .53, .5, .47, .43, .36, .28, .2, .13, .108]
        if short: zs_ = [.905, .85, .79, .72, .64, .59]
        for x, s_ in ((1, 'L'), (-1, 'R')):
            hx = d['hx'] * x; v, fc, wt = [], [], []; n = 28; kr = 1. if f else 1.08
            for side in (0, 1):
                for z in zs_:
                    rx = np.interp(z, [.1, .2, .36, .5, .64, .79, .905], [.05, .051, .058, .057, .066, .0755, .066]) * kr; ry = np.interp(z, [.1, .2, .36, .5, .64, .79, .905], [.058, .06, .07, .068, .077, .09, .084]) * kr; yo = np.interp(z, [.1, .36, .5, .8, .9], [-.002, .009, -.004, .002, .004])
                    for j in range(n):
                        a = 2 * pi * j / n; c_, e_ = cos(a), sin(a); o = -side * .007 + (.0035 if abs(z - .5) < .05 and j % 2 else 0); v.append((hx + x * .003 + (rx + o) * abs(c_) ** .9 * (1 if c_ >= 0 else -1), yo + (ry + o) * abs(e_) ** .9 * (1 if e_ >= 0 else -1), z))
                        kw = max(0, min(1, (.545 - z) / .12)); kw = kw * kw * (3 - 2 * kw); hw_ = max(0, min(1, (z - .82) / .1)) * .8; wt.append({'hips': hw_, 'thigh.' + s_: (1 - hw_) * (1 - kw), 'shin.' + s_: (1 - hw_) * kw})
            m = len(zs_) - 1; n1 = (m + 1) * n
            for side in (0, 1):
                for i in range(m):
                    for j in range(n): j2 = (j + 1) % n; b_ = side * n1 + i * n; q4 = (b_ + n + j, b_ + n + j2, b_ + j2, b_ + j); fc.append(q4 if not side else q4[::-1])
            for j in range(n): j2 = (j + 1) % n; b_ = m * n; fc.append((n1 + b_ + j, n1 + b_ + j2, b_ + j2, b_ + j))
            v, fc, wt, _ = one(n1, v, fc, wt); k.commit(v, fc, LO, weights=wt)
            if not short: k.bone = 'shin.' + s_; k.loft([(.108, .0515 * kr, .0595 * kr, hx + x * .003, -.002, 2.2), (.13, .0525 * kr, .0605 * kr, hx + x * .003, -.002, 2.2)], SH2, 28, 2, cap=False)
        out.append(k.build(arm=arm))
    if f:   # full blouse, down to the waist
        k = Kit('acc_blouse'); sheet(k, .985, 1.35, -90, 270, .009, SI, 13, 48, 0, .008); k.bone = 'chest'
        for z in (1.348, 1.0): p0, p1 = torso(z, 0, .012).x, abs(torso(z, 90, .012).y); k.bone = 'chest' if z > 1.1 else 'hips'; k.loft([(z - .006, p0, p1, 0, -.004 if z > 1.1 else .002, 2.3), (z + .006, p0, p1, 0, -.004 if z > 1.1 else .002, 2.3)], GO, 40, 2, cap=False)
        badge(k, 1.3, .012); out.append(k.build(arm=arm))
    else:   # lungi folded up at the knee, the coastal way
        k = Kit('acc_lungi'); n, m = 64, 10
        for lo, r0, st in ((.5, 0, LO), (.63, .009, LO)):
            v, fc, wt = [], [], []
            for side in (0, 1):
                for i in range(m + 1):
                    t = i / m; z = 1.006 - (1.006 - lo) * t; rx = .136 + .085 * t ** .7 + r0; ry = .11 + .085 * t ** .65 + r0
                    for j in range(n):
                        a = 2 * pi * j / n; o = .007 * sin(a * 9 + t) * t - side * .007; c_, e_ = cos(a), sin(a); v.append(((rx + o) * c_, (ry + o) * e_ + .004, z)); sd = max(0, min(1, .5 + c_ * 1.7)); w_ = max(0, min(1, (t - .08) / .5)); w_ = .94 * w_ * w_ * (3 - 2 * w_); wt.append({'hips': 1 - w_, 'thigh.L': w_ * sd, 'thigh.R': w_ * (1 - sd)})
            n1 = (m + 1) * n
            for side in (0, 1):
                for i in range(m):
                    for j in range(n): j2 = (j + 1) % n; b_ = side * n1 + i * n; q4 = (b_ + n + j, b_ + n + j2, b_ + j2, b_ + j); fc.append((q4 if not side else q4[::-1]))
            for j in range(n): j2 = (j + 1) % n; b_ = m * n; fc.append((n1 + b_ + j, n1 + b_ + j2, b_ + j2, b_ + j))
            v, fc, wt, _ = one(n1, v, fc, wt); edge = {i for i, f_ in enumerate(fc) if max(f_) >= m * n}
            k.commit(v, [f_ for i, f_ in enumerate(fc) if i not in edge], st, weights=wt); k.commit(v, [f_ for i, f_ in enumerate(fc) if i in edge], WH, weights=wt)
        out.append(k.build(arm=arm))
    k = Kit('acc_hood')
    k.bone = 'chest'; k.loft([(-.055, .05, .03, 0, 0, 2.2), (-.03, .088, .05, 0, 0, 2.4), (.02, .1, .056, 0, -.006, 2.4), (.05, .08, .04, 0, -.02, 2.2), (.06, .04, .02, 0, -.024, 2)], CL, 24, 4, T(0, .085 if f else .1, zsh + .035)); out.append(k.build(arm=arm))
    k = Kit('acc_cap'); k.bone = 'head'
    k.loft([(H + .045, .114, .122, 0, .01, 2.2), (H + .075, .113, .121, 0, .01, 2.2), (H + .12, .092, .1, 0, .008, 2.1), (H + .152, .05, .056, 0, .006, 2), (H + .162, .002, .002, 0, .006, 2)], CL, 32, 4); k.sph(.011, (0, .006, H + .163), GO, 10)
    pts = [(cos(a) * .1, -.085 - sin(a) * .125) for a in np.linspace(.0, pi, 15)]; v = [(x, y, H + .062 - .1 * abs(x) ** 1.4 - .1 * (-.08 - y)) for x, y in pts] + [(x, y, H + .05 - .1 * abs(x) ** 1.4 - .1 * (-.08 - y)) for x, y in pts]; m = len(pts)
    k.commit(v, [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], SH2); k.torus(.118, .006, (0, .01, H + .052), SH2, 32, 6, s=(1, 1.06, 1)); out.append(k.build(arm=arm))
    if not f:   # cricket pads
        k = Kit('acc_pads')
        for x, s_ in ((1, 'L'), (-1, 'R')):
            hx = d['hx'] * x; k.bone = 'shin.' + s_
            for i in (-1, 0, 1): k.loft([(.13, .012, .014, 0, 0, 2.6), (.15, .02, .022, 0, 0, 2.6), (.44, .023, .024, 0, 0, 2.6), (.58, .021, .022, 0, 0, 2.6), (.6, .01, .012, 0, 0, 2.4)], WH, 14, 3, T(hx + i * .036, -.092 + abs(i) * .012, 0))
            for z in (.2, .33, .5): k.torus(.068, .006, (hx, -.004, z), SH2, 24, 6, s=(1, 1.24, 2.2))
        out.append(k.build(arm=arm))
    # --- shared tech accessories ---------------------------------------
    k = Kit('acc_lanyard'); k.bone = 'chest'
    zc = 1.2
    for x in (1, -1):
        pp = [surf(z, a, 1.1) + Vector((0, -.006, 0)) for z, a in zip(np.linspace(zc, d['zneck'] - .055, 10), np.linspace(-90 + 3 * x, -90 + 62 * x, 10))]
        pp += [Vector((x * .045, .035, d['zneck'] - .03))]
        k.ribbon([(p, (.9, 0, .5 * -x)) for p in pp], .012, SH2, thick=.004, nw=1)
    k.bone = 'card'
    y = surf(zc, -90, 1.1).y - .012
    k.box((.012, .008, .02), (0, y, zc - .004), GO, b=.002)
    k.box((.066, .007, .092), (0, y - .002, zc - .06), WH, b=.003)
    k.box((.066, .009, .02), (0, y - .002, zc - .026), SH2, b=.003)
    k.box((.026, .009, .03), (-.014, y - .003, zc - .062), DK, b=.002)
    for i in range(3): k.box((.02, .009, .004), (.016, y - .003, zc - .052 - i * .01), DK, b=.001)
    k.box((.046, .009, .006), (0, y - .003, zc - .093), GL, b=.001)
    out.append(k.build(arm=arm))
    k = Kit('acc_headphones'); k.bone = 'head'
    hw = .118 if f else .118
    k.tube([(hw * cos(rad(a)), .008, H - .01 + (.166 if f else .172) * sin(rad(a))) for a in np.linspace(4, 176, 22)], .011, SH2, 10)
    for x in (1, -1):
        k.lathe([(0, 0), (.044, 0), (.05, .01), (.05, .026), (.038, .036), (0, .038)], (x * (hw - .012), .006, H - .012), SH2, 26, (0, 90 * x, 0))
        k.torus(.03, .005, (x * (hw + .024), .006, H - .012), GL, 24, 6, (0, 90, 0))
        k.torus(.036, .013, (x * (hw - .012), .006, H - .012), DK, 22, 8, (0, 90, 0))
    out.append(k.build(arm=arm))
    k = Kit('acc_glasses'); k.bone = 'head'
    hd = .122
    for x in (1, -1):
        k.patch((0,)*3, (0,)*3, 19, 13, DK, 26, 3, 1.16, 3, 23 * x, 3, thick=.05, fn=d['hsurf'])
        k.patch((0,)*3, (0,)*3, 15.5, 10, GL, 26, 3, 1.19, 3, 23 * x, 3, fn=d['hsurf'])
        k.tube([(x * .083, -.105, H + .008), (x * .118, -.05, H + .008), (x * .117, .03, H + .002)], .005, DK, 8)
    k.tube([(-.018, -.137, H + .006), (0, -.142, H + .01), (.018, -.137, H + .006)], .005, DK, 8)
    out.append(k.build(arm=arm))
    k = Kit('acc_backpack'); k.bone = 'chest'
    yb = .15 if f else .165; zb = 1.24 if f else 1.27
    k.loft([(-.15, .09, .035, 0, 0, 4), (-.135, .112, .055, 0, 0, 4), (.03, .115, .06, 0, 0, 3.6), (.12, .1, .05, 0, -.004, 3), (.15, .06, .026, 0, -.006, 2.4)], SH2, 28, 4, T(0, yb, zb))
    k.loft([(-.12, .07, .02, 0, 0, 4), (-.11, .085, .032, 0, 0, 4), (-.02, .085, .034, 0, 0, 4), (.0, .07, .02, 0, 0, 3.5)], SI, 24, 3, T(0, yb + .05, zb), uvs=True, urep=3)
    k.box((.13, .008, .012), (0, yb + .083, zb - .02), GO, b=.003)
    k.torus(.022, .005, (0, yb, zb + .155), DK, 16, 6, (90, 0, 0))
    for x in (1, -1):
        k.box((.05, .05, .14), (x * .128, yb, zb - .05), DK, b=.018, seg=2)
        k.cyl(.021, .13, (x * .137, yb, zb - .02), GL if x > 0 else WH, 14, b=.006)
        k.ribbon([(surf(z, a, 1.09), (1, 0, 0)) for z, a in zip(np.linspace(1.14, zsh + .01, 9), np.linspace(-38 if x > 0 else -142, -52 if x > 0 else -128, 9))] + [((x * d['sx'] * .55, 0, zsh + (.05 if f else .06)), (1, 0, 0)), ((x * d['sx'] * .5, .09, zsh + .01), (1, 0, 0))], .032, DK, thick=.012, nw=2)
    out.append(k.build(arm=arm))
    return out


def _drop(p, r, h):
    v = [(p[0], p[1], p[2] + h / 2)] + [(p[0] + r * cos(a), p[1] + r * sin(a), p[2]) for a in np.arange(6) * pi / 3] + [(p[0] + r * .6 * cos(a), p[1] + r * .6 * sin(a), p[2] - h * .5) for a in np.arange(6) * pi / 3]
    f = [(0, 1 + i, 1 + (i + 1) % 6) for i in range(6)] + [(1 + i, 7 + i, 7 + (i + 1) % 6, 1 + (i + 1) % 6) for i in range(6)] + [tuple(range(12, 6, -1))]
    return v, f


def make(g):
    arm, d = make_rig(g)
    b, surf = body(g, d, arm)
    acc = accessories(g, d, arm, surf)
    for o in acc: AO_WITH[o.name] = (b.name,)
    for o in d['legs']: AO_WITH[o.name] = (b.name,)
    return arm, d, [b] + d['legs'] + acc


def preview_mats():
    for n, (c, r, m) in PREVIEW.items():
        mt = bpy.data.materials.get(n)
        if not mt: continue
        b = mt.node_tree.nodes['Principled BSDF']
        for l in list(mt.node_tree.links):
            if l.to_node == b: mt.node_tree.links.remove(l)
        b.inputs['Base Color'].default_value = (*lin(c), 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m
        if n == 'c_glow': b.inputs['Emission Color'].default_value = (*lin(c), 1); b.inputs['Emission Strength'].default_value = 1.5


if __name__ == '__main__':
    import time
    for g in ('f', 'm'):
        reset(); t = time.time()
        arm, d, obs = make(g)
        print(g, sum(len(o.data.polygons) for o in obs), 'faces', time.time() - t)
        preview_mats()
        for o in obs: o.hide_render = o.name in ('acc_headphones', 'acc_glasses', 'acc_backpack', 'acc_hair', 'acc_cap', 'acc_pads', 'acc_sleeves', 'acc_lanyard') + (('acc_jacket',) if g == 'f' else ())
        preview(f'/tmp/{g}_front.png', (.9, -3.4, 1.35), (0, 0, .9), (420, 760), 62, 16, sun=(50, 0, 30))
        preview(f'/tmp/{g}_back.png', (-1.2, 3.3, 1.5), (0, 0, .9), (420, 760), 62, 16, sun=(50, 0, 200))
        preview(f'/tmp/{g}_head.png', (.35, -1.0, d['head'] + .08), (0, 0, d['head'] - .06), (560, 760), 62, 16, sun=(50, 0, 30))
