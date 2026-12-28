"""Dabba the delivery robot, vehicles, animals, food and pickups."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbk import *
SG = json.load(open(os.path.join(OUT, 'signs.json')))
sign = lambda n, **k: St('#ffffff', mat='sign', rect=SG[n], **k)
RUB, RIM, CHR, BLK, GLS = St('#17181c', .9), St('#c9ccd2', .3, .9), St('#e6e8ec', .15, 1), St('#0d0e12', .5), St('#0c1016', .06, .3)
HG = json.load(open(os.path.join(OUT, 'holo.json')))
def strips(k, hw, y0, y1, z, c, u=None, ends=()):
    """Bengaluru, 2050: a light line down each side, and coloured light on the road underneath."""
    for s in (1, -1): k.box((.025, y1 - y0, .04), (s * hw, (y0 + y1) / 2, z), St(c, e=2.4), b=.008)
    for y, q, w in ends: k.box((w * 2, .03, .055), (0, y, q), St(c, e=2.8), b=.01)
    w, m = hw + .75, .9; k.quad([(-w, y0 - m, .03), (w, y0 - m, .03), (w, y1 + m, .03), (-w, y1 + m, .03)], St(u or c, mat='holo', rect=HG['glow']))
HEAD, TAIL, AMB = St('#fff3d0', e=3), St('#ff2a1a', e=2.2), St('#ffa01e', e=1.6)


def wheel(k, r, w, loc, rim=RIM, n=22, M=None):
    m = T(*loc) @ R(0, 90, 0)
    if M is not None: m = M @ m
    k.lathe([(r * .62, -w * .5), (r * .9, -w * .5), (r, -w * .3), (r, w * .3), (r * .9, w * .5), (r * .62, w * .5)], (0, 0, 0), RUB, n, M=m, cap=False)
    k.lathe([(0, -w * .3), (r * .5, -w * .34), (r * .64, -w * .48), (r * .64, w * .48), (r * .5, w * .34), (0, w * .3)], (0, 0, 0), rim, n, M=m, cap=False)
    k.lathe([(0, -w * .5), (r * .16, -w * .45), (r * .16, w * .45), (0, w * .5)], (0, 0, 0), CHR, 10, M=m, cap=False)


# ---------------------------------------------------------------- Dabba
def dabba():
    ad = bpy.data.armatures.new('rig'); arm = bpy.data.objects.new('rig', ad)
    bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    def b(n, h, t, p=None):
        e = ad.edit_bones.new(n); e.head, e.tail = h, t; e.roll = 0
        if p: e.parent = ad.edit_bones[p]
    b('root', (0, 0, 0), (0, 0, .2)); b('body', (0, 0, .34), (0, 0, .6), 'root'); b('lid', (0, .5, 1.12), (0, .1, 1.12), 'body')
    for s, x in (('L', 1), ('R', -1)):
        for i, y in enumerate((-.44, 0, .44)): b(f'wheel{i}.{s}', (x * .43, y, .19), (x * .43, y, .38), 'root')
        b('eye.' + s, (x * .17, -.62, .78), (x * .17, -.62, .9), 'body')
        b('brow.' + s, (x * .17, -.63, .93), (x * .17, -.63, 1.0), 'body')
        b('arm.' + s, (x * .42, -.3, .8), (x * .72, -.36, .8), 'body'); b('fore.' + s, (x * .72, -.36, .8), (x * .74, -.74, .8), 'arm.' + s); b('hand.' + s, (x * .74, -.74, .8), (x * .74, -.86, .8), 'fore.' + s)
    b('mouth', (0, -.63, .62), (0, -.63, .7), 'body')
    for i in range(4): b(f'flag{i+1}', (.34, .46, 1.12 + .22 * i), (.34, .46, 1.34 + .22 * i), 'body' if i == 0 else f'flag{i}')
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    OR, CR, DO = St('#ff6a13', .32), St('#fff1dc', .4), St('#c9430a', .4)
    DG, GD = St('#23262d', .5, .3), St('#ffc44d', .3, .8)
    EYE, SCR = St('#7dfcff', e=3.2), St('#05070b', .08)
    k = Kit('dabba')
    # chassis and wheels
    k.bone = 'body'
    k.box((.74, 1.2, .14), (0, 0, .33), DG, b=.05, seg=3)
    k.box((.8, 1.27, .05), (0, 0, .4), GD, b=.02, seg=2)
    for x in (1, -1):
        for y in (-.44, 0, .44):   # mudguards
            k.arch(.225, .022, (x * .43, y, .19), DO, 3.2)
    k.box((.62, .07, .09), (0, -.64, .33), St('#2d3038', .8), b=.03, seg=2)
    for x in (1, -1):
        k.sph(.052, (x * .29, -.64, .45), HEAD, 14, (1, .6, 1)); k.torus(.056, .012, (x * .29, -.64, .45), CHR, 18, 6, (90, 0, 0))
        k.box((.1, .03, .05), (x * .3, .625, .5), TAIL, b=.012)
    # body: rounded cooler box
    k.loft([(.42, .37, .58, 0, 0, 5), (.46, .4, .62, 0, 0, 5), (.6, .41, .63, 0, 0, 5), (1.0, .41, .63, 0, 0, 5), (1.09, .4, .62, 0, 0, 5), (1.1, .37, .59, 0, 0, 5)], OR, 48, 3)
    k.loft([(.5, .414, .634, 0, 0, 5), (.585, .417, .637, 0, 0, 5)], CR, 48, 2, cap=False)
    # interior rim and food (seen when the lid flies open)
    k.box((.68, 1.08, .02), (0, 0, 1.105), BLK, b=.01)
    for i, (x, y, c) in enumerate(((-.18, -.3, '#e8b04a'), (.17, -.28, '#d96b2b'), (-.17, .08, '#f7efe0'), (.18, .1, '#c98a3a'), (0, .36, '#8c5a2b'))):
        k.box((.28, .28, .12), (x, y, 1.15), St(c, .8), b=.03, rot=(0, 0, i * 7 - 12), seg=2)
    # face screen
    k.loft([(-.03, .3, .2, 0, 0, 5), (.0, .31, .21, 0, 0, 5), (.02, .3, .2, 0, 0, 5)], DG, 40, 2, T(0, -.622, .78) @ R(90, 0, 0))
    k.loft([(.02, .28, .18, 0, 0, 5), (.026, .275, .176, 0, 0, 5)], SCR, 40, 1, T(0, -.622, .78) @ R(90, 0, 0))
    for x, s in ((1, 'L'), (-1, 'R')):
        k.bone = 'eye.' + s
        k.loft([(0, .062, .08, 0, 0, 2.6), (.01, .058, .076, 0, 0, 2.6)], EYE, 24, 1, T(x * .13, -.648, .8) @ R(90, 0, 0))
        k.sph(.018, (x * .13 + .02, -.659, .835), St('#ffffff', e=5), 10, (1, .3, 1))
        k.bone = 'brow.' + s
        k.box((.13, .012, .024), (x * .13, -.652, .915), EYE, b=.006)
    k.bone = 'mouth'
    k.tube([(.085 * t, -.654, .67 + .03 * t * t) for t in np.linspace(-1, 1, 9)], [.007] + [.012] * 7 + [.007], EYE, 8)
    k.bone = 'body'
    # side logos, vents, bumper stickers
    lg = sign('dabba')
    for x in (1, -1):
        k.panel(.74, .34, (x * .4195, 0, .83), lg, 90 * x)
        for i in range(4): k.box((.01, .09, .012), (x * .414, .46, .72 + i * .035), DG, b=.003)
    k.panel(.5, .25, (0, .6395, .82), sign('dabba2'), 180)
    # horn (old-style bulb horn)
    k.lathe([(.012, 0), (.014, .09), (.03, .14), (.065, .18), (.068, .184), (.058, .176), (.0, .1)], (-.33, -.52, 1.02), GD, 20, (74, 0, 0), M=T(0, 0, .12))
    k.sph(.045, (-.33, -.47, 1.155), BLK, 14)
    # lid
    k.bone = 'lid'
    k.loft([(1.1, .39, .61, 0, 0, 5), (1.12, .425, .645, 0, 0, 5), (1.17, .425, .645, 0, 0, 5), (1.215, .39, .61, 0, 0, 4.6), (1.235, .3, .5, 0, 0, 4), (1.24, .1, .2, 0, 0, 3)], CR, 48, 3)
    k.loft([(1.135, .43, .65, 0, 0, 5), (1.15, .43, .65, 0, 0, 5)], DO, 48, 2, cap=False)
    k.tube([(-.15, -.42, 1.23), (-.15, -.42, 1.285), (.15, -.42, 1.285), (.15, -.42, 1.23)], .016, DG, 10)
    k.lathe([(.11, 0), (.11, .02), (.09, .035), (.0, .04)], (0, .1, 1.235), DG, 24); k.lathe([(.075, 0), (.07, .06), (.04, .085), (0, .09)], (0, .1, 1.27), St('#ff3b1f', .2, e=1.5), 20)
    # wheels
    for x, s in ((1, 'L'), (-1, 'R')):
        for i, y in enumerate((-.44, 0, .44)):
            k.bone = f'wheel{i}.{s}'
            wheel(k, .19, .13, (x * .43, y, .19), St('#ffd27a', .35, .3))
            for j in range(12):
                a = 2 * pi * j / 12; k.box((.135, .035, .02), (x * .43, y + cos(a) * .186, .19 + sin(a) * .186), RUB, (0 + math.degrees(a) + 90, 0, 0), b=.005)
        # arms: orange bellows with mitten grippers
        k.bone = 'arm.' + s; k.sph(.07, (x * .42, -.3, .8), DG, 16); k.tube([(x * .42, -.3, .8), (x * .72, -.36, .8)], .035, CR, 12); k.sph(.05, (x * .72, -.36, .8), DG, 14)
        k.bone = 'fore.' + s; k.tube([(x * .72, -.36, .8), (x * .74, -.74, .8)], .032, OR, 12)
        for j in range(5): t = .2 + j * .14; k.torus(.037, .008, (x * (.72 + .02 * t), -.36 - .38 * t, .8), DO, 14, 6, (90, 0, 0))
        k.bone = 'hand.' + s; k.sph(.07, (x * .74, -.77, .8), CR, 16, (1, .8, 1))
        for a in (-1, 0, 1): k.tube([(x * .74 + a * .04, -.8, .8 + .02 * abs(a)), (x * .74 + a * .062, -.87, .805), (x * .74 + a * .045, -.93, .78)], [.026, .027, .02], CR, 10)
        k.tube([(x * .74, -.79, .76), (x * .74, -.86, .72), (x * .74, -.91, .745)], [.026, .027, .02], CR, 10)
    k.bone = 'body'; PK = St('#ff8a1e', e=2.4); CYN = St('#7dfcff', e=2.2); PK.mark = CYN.mark = 1
    k.loft([(.437, .427, .647, 0, 0, 5), (.452, .427, .647, 0, 0, 5)], CYN, 48, 1, cap=False); k.loft([(1.055, .419, .639, 0, 0, 5), (1.072, .417, .637, 0, 0, 5)], PK, 48, 1, cap=False); [k.box((.012, .02, .42), (x * .405, y, .82), CYN, b=.004) for x in (1, -1) for y in (-.52, .56)]
    for x, s in ((1, 'L'), (-1, 'R')):
        for i, y in enumerate((-.44, 0, .44)): k.bone = f'wheel{i}.{s}'; k.torus(.118, .009, (x * .5, y, .19), PK if i % 2 else CYN, 22, 5, (0, 90, 0))
    # flag pole and pennant
    fb = lambda t: (lambda x: {f'flag{min(4, int(x) + 1)}': 1.})(t * 3.99)
    k.tube([(.34, .46, 1.1 + .88 * t) for t in np.linspace(0, 1, 9)], .011, CHR, 8, bones=fb)
    k.bone = 'flag4'; k.sph(.022, (.34, .46, 1.99), GD, 12)
    v = [(.34, .47, 1.96), (.34, .47, 1.74), (.34, .84, 1.86)]
    k.commit(v, [(0, 1, 2), (2, 1, 0)], St('#ff7a1a', .7)); k.commit([(.34, .47, 1.85), (.34, .47, 1.74), (.34, .66, 1.79)], [(0, 1, 2), (2, 1, 0)], St('#ffffff', .7), T(.002, 0, 0)); k.commit([(.34, .47, 1.85), (.34, .47, 1.74), (.34, .66, 1.79)], [(0, 1, 2), (2, 1, 0)], St('#ffffff', .7), T(-.002, 0, 0))
    ob = k.build(arm=arm)
    return arm, ob


def dabba_clips(arm):
    E = lambda x=0, y=0, z=0: Euler((rad(x), rad(y), rad(z))).to_quaternion()
    rest = {b.name: b.matrix_local.to_quaternion() for b in arm.data.bones}
    def clip(name, n, fn, loop=True):
        act = bpy.data.actions.new(name); act.use_fake_user = True
        arm.animation_data_create(); arm.animation_data.action = act
        for i in range(n + 1):
            t = i / n; p = fn(t)
            for bn in ('body', 'lid', 'arm.L', 'arm.R', 'fore.L', 'fore.R', 'hand.L', 'hand.R', 'brow.L', 'brow.R', 'root'):
                q = p.get(bn, (0, 0, 0)); pb = arm.pose.bones[bn]
                pb.rotation_quaternion = rest[bn].inverted() @ E(*q) @ rest[bn]; pb.keyframe_insert('rotation_quaternion', frame=i, group=bn)
            for bn in ('body', 'root', 'brow.L', 'brow.R'):
                pb = arm.pose.bones[bn]; pb.location = rest[bn].inverted() @ Vector(p.get(bn + '_l', (0, 0, 0))); pb.keyframe_insert('location', frame=i, group=bn)
            for bn in ('eye.L', 'eye.R', 'mouth'):
                pb = arm.pose.bones[bn]; s = p.get(bn, (1, 1)); pb.scale = (s[0], s[1], 1); pb.keyframe_insert('scale', frame=i, group=bn)
    s = lambda t, f=1, ph=0: sin(2 * pi * (f * t + ph))
    ang = lambda d, up=0: {'brow.L': (0, -d, 0), 'brow.R': (0, d, 0), 'brow.L_l': (0, 0, up), 'brow.R_l': (0, 0, up)}
    arms = lambda up=-18, sp=0, w=0: {'arm.L': (up + w, 0, sp), 'arm.R': (up - w, 0, -sp), 'fore.L': (-10, 0, 0), 'fore.R': (-10, 0, 0)}
    rest_arm = {'arm.L': (62, 0, -34), 'arm.R': (62, 0, 34), 'fore.L': (-30, 0, 0), 'fore.R': (-30, 0, 0)}
    clip('idle', 60, lambda t: {**rest_arm, 'body': (s(t) * 1.2, s(t, 2) * .8, 0), 'body_l': (0, 0, s(t, 2) * .006), **ang(-6 + 2 * s(t)), 'eye.L': (1, .08 if .46 < t < .5 else 1), 'eye.R': (1, .08 if .46 < t < .5 else 1), 'lid': (-2 + s(t, 2), 0, 0)})
    clip('drive', 24, lambda t: {**rest_arm, 'body': (-3 + s(t, 2) * 2.2, s(t) * 3.2, s(t) * 2), 'body_l': (0, 0, abs(s(t, 1)) * .035), 'lid': (-abs(s(t, 2)) * 9, 0, 0), **ang(10), 'mouth': (1, .6 + .5 * abs(s(t)))})
    clip('chase', 18, lambda t: {**arms(-14 + 8 * s(t), -14, 14 * s(t, 2)), 'hand.L': (18 * s(t, 2), 0, 0), 'hand.R': (-18 * s(t, 2), 0, 0), 'body': (6 + s(t, 2) * 3, s(t) * 5, s(t) * 4), 'body_l': (0, 0, abs(s(t)) * .06), 'lid': (-6 - abs(s(t, 2)) * 22, 0, 0), **ang(20, -.012), 'eye.L': (1.12, .82), 'eye.R': (1.12, .82), 'mouth': (1.25, -1.2 - .6 * s(t, 2))})
    env = lambda t, a, b: max(0, min(1, (t - a) / max(b - a, 1e-6)))
    def bump(t):
        k = math.exp(-t * 3.2); a = s(t, 3) * k
        return {'root': (-26 * math.sin(pi * min(1, t * 1.7)) * (t < .59), 0, a * 14), 'body': (a * 22, s(t, 2.5, .2) * k * 26, 0), 'body_l': (0, 0, abs(a) * .12), 'lid': (-105 * math.sin(pi * min(1, t * 1.25)) * (t < .8), 0, 0), **arms(-70 * k, 30 * k), **ang(-22, .02), 'eye.L': (1.35, 1.3), 'eye.R': (1.35, 1.3), 'mouth': (.5, -2.6)}
    clip('bump', 34, bump, False)
    clip('tumble', 44, lambda t: {'root': (0, 0, 360 * (1 - (1 - env(t, 0, .8)) ** 2)), 'body': (s(t, 3) * 12 * (1 - t), 18 * math.sin(pi * t) + s(t, 4) * 8 * (1 - t), 0), 'lid': (-70 * abs(s(t, 2)) * (1 - t), 0, 0), **arms(-60, 40), **ang(-20, .02), 'eye.L': (1.3, 1.3), 'eye.R': (.7, .7), 'mouth': (.6, -2.2)}, False)
    clip('honk', 20, lambda t: {**arms(-10, -20), 'arm.R': (-52, 0, 30), 'fore.R': (-60 + 26 * s(t, 3), 0, 30), 'body': (-6 - 5 * abs(s(t, 1.5)), 0, 0), 'body_l': (0, 0, .03 * abs(s(t, 3))), 'lid': (-14 * abs(s(t, 3)), 0, 0), **ang(22, -.01), 'mouth': (.7, -2.4)}, False)
    clip('grab', 26, lambda t: {'root_l': (0, -.35 * math.sin(pi * env(t, 0, .7)), 0), 'body': (20 * math.sin(pi * env(t, 0, .8)), 0, 0), 'arm.L': (-26, 0, 40 - 92 * env(t, .2, .6)), 'arm.R': (-26, 0, -40 + 92 * env(t, .2, .6)), 'lid': (-30 * math.sin(pi * t), 0, 0), **ang(18), 'mouth': (1.3, -1.8)}, False)
    clip('serve', 50, lambda t: {'arm.L': (-14 + 3 * s(t, 2), 0, -26), 'arm.R': (-14 + 3 * s(t, 2), 0, 26), 'fore.L': (0, 0, -6), 'fore.R': (0, 0, 6), 'hand.L': (-20, 0, 0), 'hand.R': (-20, 0, 0), 'body': (5 + 4 * s(t, 2), 3 * s(t), 0), 'body_l': (0, 0, .02 * abs(s(t, 2))), 'lid': (-4, 0, 0), **ang(-14, .012), 'eye.L': (1.1, .35 if .3 < t < .7 else 1.1), 'eye.R': (1.1, .35 if .3 < t < .7 else 1.1), 'mouth': (1.4, 1.8)})
    clip('cheer', 28, lambda t: {'arm.L': (-88 + 24 * s(t, 2), 0, 14), 'arm.R': (-88 - 24 * s(t, 2), 0, -14), 'body': (-6, 9 * s(t), 8 * s(t)), 'body_l': (0, 0, .13 * abs(s(t))), 'root_l': (0, 0, .1 * abs(s(t))), 'lid': (-40 * abs(s(t)), 0, 0), **ang(-16, .02), 'eye.L': (1.1, .35), 'eye.R': (1.1, .35), 'mouth': (1.5, 2)})
    clip('sad', 60, lambda t: {**rest_arm, 'body': (10, 2 * s(t), 0), 'body_l': (0, 0, -.03 + .008 * s(t)), 'lid': (0, 0, 0), **ang(-24, .012), 'eye.L': (1.05, .8), 'eye.R': (1.05, .8), 'mouth': (.9, -1.6)})


# ---------------------------------------------------------------- vehicles (front faces -Y)
def auto(night=False):
    k = Kit('auto'); Y, G = St('#ffc400', .38), St('#0d7a3e', .38); SEAT = St('#2b1d1a', .75)
    # lower tub
    side = [(-1.18, .34), (-.98, .3), (1.12, .3), (1.26, .42), (1.26, .92), (.42, .92), (.3, .52), (-.52, .5), (-.72, .8), (-1.1, .88), (-1.26, .62)]
    def shell(poly, hw, st, tp=1.):
        n = len(poly); v = [(-hw, y, z) for y, z in poly] + [(hw, y, z) for y, z in poly]
        f = [list(range(n))[::-1], [n + i for i in range(n)]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        k.commit(v, f, st)
    shell(side, .64, G)
    k.loft([(.3, .1, .1, 0, 0, 3), (.42, .42, .16, 0, 0, 2.6), (.62, .52, .2, 0, 0, 2.6), (.86, .55, .16, 0, .03, 2.8), (.95, .52, .1, 0, .07, 3)], G, 28, 4, T(0, -1.13, 0))
    k.box((1.3, 1.9, .07), (0, .15, .33), BLK, b=.02)
    for x in (1, -1):
        k.box((.03, 1.62, .05), (x * .655, .4, .9), Y, b=.012); k.box((.03, .95, .2), (x * .652, .82, .66), Y, b=.012)
    # canopy
    k.loft([(-.02, .62, 1.0, 0, .0, 5), (.03, .67, 1.12, 0, .0, 5), (.12, .65, 1.08, 0, .02, 4.4), (.2, .5, .9, 0, .05, 3.6), (.225, .2, .4, 0, .05, 3)], Y, 40, 3, T(0, .16, 1.62))
    k.loft([(-.03, .675, 1.12, 0, 0, 5), (.02, .69, 1.14, 0, 0, 5)], BLK, 40, 2, T(0, .16, 1.62), cap=False)
    k.box((1.2, .05, .72), (0, 1.22, 1.27), Y, (7, 0, 0), b=.02); k.panel(.72, .24, (0, 1.262, 1.36), sign('autoback'), 180); k.box((.62, .03, .2), (0, 1.262, 1.1), GLS, (7, 0, 0), b=.01)
    for x in (1, -1):
        k.tube([(x * .54, -1.06, .9), (x * .56, -.82, 1.64)], .026, BLK, 8); k.tube([(x * .63, .42, .9), (x * .63, .4, 1.64)], .024, BLK, 8); k.tube([(x * .63, 1.16, .9), (x * .63, 1.1, 1.64)], .024, BLK, 8)
        k.box((.05, .1, .13), (x * .72, -.92, 1.18), BLK, b=.02)
    # windscreen
    k.quad([(-.53, -1.075, .93), (.53, -1.075, .93), (.55, -.845, 1.62), (-.55, -.845, 1.62)], St('#8fb3bd', .05, .6))
    k.box((1.1, .04, .05), (0, -.835, 1.63), BLK, b=.01)
    k.tube([(.05, -1.06, .97), (.3, -.96, 1.3)], .008, BLK, 6)
    # headlamp, indicators, seats, handlebar, meter
    k.sph(.12, (0, -1.35, .7), CHR, 18, (1, .7, 1)); k.sph(.1, (0, -1.392, .7), HEAD, 18, (1, .5, 1))
    for x in (1, -1): k.sph(.04, (x * .36, -1.3, .8), AMB, 10); k.box((.12, .03, .09), (x * .5, 1.27, .72), TAIL, b=.015)
    k.box((1.12, .5, .16), (0, .84, .62), SEAT, b=.05, seg=2); k.box((1.12, .14, .62), (0, 1.08, .94), SEAT, (-8, 0, 0), b=.05, seg=2)
    k.box((.5, .36, .12), (0, -.18, .74), SEAT, b=.04, seg=2); k.box((.36, .3, .4), (0, -.18, .5), BLK, b=.03)
    k.tube([(-.3, -.72, 1.02), (-.1, -.76, .98), (.1, -.76, .98), (.3, -.72, 1.02)], .018, CHR, 8); k.tube([(0, -.76, .98), (0, -.95, .5)], .025, BLK, 8)
    k.box((.13, .1, .11), (-.28, -.86, 1.02), BLK, b=.02); k.box((.09, .01, .04), (-.28, -.808, 1.03), St('#ff3a2a', e=2), b=.003)
    for i in range(9): a = i / 8; k.sph(.026, (-.42 + .84 * a, -1.0, 1.02 - .08 * sin(pi * a)), St('#ff9d1e' if i % 2 else '#ffd83b', .8), 8)   # marigold string on the dash
    k.panel(.34, .11, (0, -1.345, .5), sign('platey')); k.panel(.34, .11, (0, 1.275, .5), sign('platey'), 180)
    k.tube([(0, -1.12, .45), (0, -1.02, .24)], .035, BLK, 8); k.arch(.27, .03, (0, -1.02, .24), G, 3)
    wheel(k, .235, .13, (0, -1.02, .235)); [wheel(k, .235, .14, (x * .56, .84, .235)) for x in (1, -1)]
    return k


def bus(c1='#1769aa', c2='#eef3f7', board='bus500'):
    k = Kit('bus' if board == 'bus500' else 'bus2'); A, B_ = St(c1, .32), St(c2, .32); L, Wd, Hh = 9.6, 1.22, 3.0
    k.box((Wd * 2, L, 1.05), (0, 0, .92), A, b=.12, seg=3); k.box((Wd * 2 + .01, L + .01, .09), (0, 0, 1.36), St('#ffb52e', .3), b=.03)
    k.box((Wd * 2 - .06, L - .06, 1.1), (0, 0, 1.92), GLS, b=.1, seg=2)
    k.box((Wd * 2, L, .52), (0, 0, 2.72), B_, b=.16, seg=3); k.box((1.5, 2.6, .2), (0, 1.6, 3.06), B_, b=.07, seg=2); k.box((1.2, 1.4, .16), (0, -2.0, 3.04), St('#cfd8de', .5), b=.06)
    for x in (1, -1):
        for i in range(8): k.box((.05, .13, 1.12), (x * (Wd - .02), -L / 2 + .75 + i * 1.17, 1.92), A if i in (0, 7) else B_, b=.02)
        k.box((.03, .95, 1.75), (x * (Wd - .008), -L / 2 + 1.35, 1.5), St('#23303a', .15, .3), b=.02); k.box((.04, .03, 1.7), (x * (Wd + .004), -L / 2 + 1.35, 1.5), BLK)
        k.panel(3.4, .34, (x * (Wd + .004), 1.1, 1.02), St('#ffffff', .4), 90 * x); k.panel(1.9, .3, (x * (Wd + .008), 1.1, 1.02), sign('dabba2') if board != 'bus500' else sign('b_robot'), 90 * x)
        for y in (-2.9, 2.7): wheel(k, .46, .3, (x * (Wd - .14), y, .46)); k.arch(.53, .05, (x * (Wd - .02), y, .46), BLK, 1.6)
        k.tube([(x * Wd, -L / 2 + .2, 2.6), (x * (Wd + .2), -L / 2 - .2, 2.55), (x * (Wd + .2), -L / 2 - .2, 2.3)], .025, BLK, 6); k.box((.12, .07, .36), (x * (Wd + .2), -L / 2 - .2, 2.1), BLK, b=.03)
        k.box((.34, .05, .16), (x * .84, -L / 2 - .01, .82), HEAD, b=.04); k.box((.16, .05, .12), (x * .52, -L / 2 - .01, .82), AMB, b=.03)
        k.box((.16, .05, .4), (x * .98, L / 2 + .005, 1.0), TAIL, b=.03)
    k.box((2.1, .06, 1.12), (0, -L / 2 + .02, 1.88), St('#1a242c', .05, .4), b=.05); k.panel(1.9, .34, (0, -L / 2 - .02, 2.72), St('#ffffff', mat='sign', rect=SG[board]))
    k.panel(1.5, .28, (0, L / 2 + .02, 2.72), sign(board), 180); k.box((1.8, .05, .8), (0, L / 2, 1.98), GLS, b=.04)
    k.box((2.3, .14, .22), (0, -L / 2 - .02, .48), BLK, b=.05); k.box((2.3, .14, .22), (0, L / 2 + .02, .48), BLK, b=.05)
    k.panel(.44, .15, (0, -L / 2 - .096, .5), sign('plate')); k.panel(.44, .15, (0, L / 2 + .096, .5), sign('plate'), 180)
    for x in (.35, -.35): k.tube([(x, -L / 2 - .02, 1.42), (x + .5, -L / 2 - .03, 2.0)], .012, BLK, 6)
    return k


def car(name, col, taxi=False, ev=False):
    k = Kit(name); C = St(col, .22, .1); L = 3.9; w = .86
    k.loft([(-1.95, .6, .16, 0, .52, 3.4), (-1.9, .76, .24, 0, .54, 3.6), (-1.5, w, .29, 0, .57, 4), (-.9, w * 1.01, .32, 0, .59, 4), (.4, w * 1.01, .33, 0, .6, 4), (1.4, w, .33, 0, .61, 4), (1.85, .78, .29, 0, .6, 3.6), (1.95, .64, .2, 0, .56, 3.4)], C, 32, 4, Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    k.loft([(.86, .8, 1.3, 0, .28, 4.5), (1.1, .76, 1.14, 0, .3, 4.2), (1.38, .65, .86, 0, .34, 4), (1.42, .6, .8, 0, .34, 4)], GLS, 36, 3)
    k.loft([(1.4, .645, .84, 0, .34, 4), (1.45, .62, .82, 0, .34, 4), (1.49, .5, .68, 0, .34, 3.6)], C, 36, 3)
    for x in (1, -1):
        for y0, y1 in ((-.92, -.42), (.3, .3), (1.5, 1.12)): k.tube([(x * .79, y0, .87), (x * .635, y1, 1.43)], .032, C, 8)
        for y in (-1.22, 1.2): wheel(k, .31, .2, (x * .78, y, .31)); k.arch(.35, .03, (x * .855, y, .32), BLK, 1.2)
        k.box((.3, .1, .12), (x * .58, -1.86, .64), HEAD, (0, 0, x * -18), b=.03); k.box((.26, .1, .14), (x * .6, 1.87, .72), TAIL, (0, 0, x * 14), b=.03)
        k.box((.13, .1, .1), (x * .93, -.62, .96), C, b=.03); k.box((.02, .14, .025), (x * .872, .18, .78), CHR, b=.006); k.box((.02, .14, .025), (x * .872, -.42, .78), CHR, b=.006)
        if taxi: k.box((.01, 2.5, .1), (x * .873, .1, .66), St('#111111', .5))
    k.box((1.1, .08, .14), (0, -1.94, .42), BLK, b=.03); k.panel(.42, .12, (0, -1.99, .47), sign('platey' if taxi else 'plate')); k.panel(.42, .12, (0, 1.965, .5), sign('platey' if taxi else 'plate'), 180)
    k.box((1.5, 3.6, .1), (0, 0, .26), BLK)
    if taxi: k.box((.5, .16, .13), (0, .3, 1.54), St('#ffd500', .4), b=.03); k.panel(.44, .11, (0, .218, 1.54), sign('taxi')); k.panel(.44, .11, (0, .382, 1.54), sign('taxi'), 180)
    else:
        for x in (1, -1): k.tube([(x * .5, -.3, 1.5), (x * .5, -.2, 1.55), (x * .5, .9, 1.55), (x * .5, 1.0, 1.49)], .016, CHR, 6)
    return k


def scooter(col='#d5202a', rider=True):
    k = Kit('scooter'); C = St(col, .25, .1)
    k.loft([(.0, .05, .05, 0, 0, 2.5), (.12, .15, .1, 0, .0, 3), (.4, .19, .1, 0, .02, 3), (.62, .16, .08, 0, .05, 3), (.7, .1, .05, 0, .07, 3)], C, 22, 4, T(0, -.52, .3) @ R(-12, 0, 0))
    k.box((.3, .5, .06), (0, -.2, .3), BLK, b=.02); k.loft([(-.1, .1, .1, 0, 0, 3), (0, .17, .18, 0, .02, 3), (.5, .19, .2, 0, .04, 2.8), (.74, .1, .12, 0, .1, 2.6), (.8, .02, .04, 0, .12, 2)], C, 22, 4, T(0, .06, .5) @ R(-90, 0, 0) @ S(1, -1, 1))
    k.box((.26, .66, .1), (0, .3, .77), St('#26190f', .7), b=.045, seg=2)
    k.tube([(-.32, -.46, 1.06), (-.12, -.53, 1.04), (.12, -.53, 1.04), (.32, -.46, 1.06)], .018, BLK, 8); k.loft([(0, .1, .06, 0, 0, 2.6), (.12, .1, .08, 0, 0, 2.6), (.17, .05, .04, 0, 0, 2.4)], C, 16, 3, T(0, -.55, .93)); k.sph(.07, (0, -.61, .99), HEAD, 14, (1, .5, 1))
    for x in (1, -1): k.tube([(x * .27, -.48, 1.07), (x * .33, -.5, 1.24)], .008, BLK, 6); k.sph(.05, (x * .33, -.5, 1.27), BLK, 10, (1, .4, .8))
    wheel(k, .23, .1, (0, -.62, .23), n=18); wheel(k, .23, .11, (0, .56, .23), n=18); k.box((.14, .04, .08), (0, .76, .72), TAIL, b=.02); k.panel(.2, .07, (0, .77, .56), sign('plate'), 180)
    if rider:   # helmeted delivery bot
        B_, D, O = St('#e9edf2', .35), St('#2a2d36', .5), St('#00a884', .4)
        k.loft([(.82, .13, .1, 0, .2, 2.6), (1.0, .15, .11, 0, .18, 2.6), (1.25, .19, .12, 0, .12, 2.6), (1.36, .1, .08, 0, .1, 2.3)], O, 22, 4)
        k.sph(.145, (0, .06, 1.52), St('#ffcc00', .2), 20, (1, 1.08, 1)); k.patch((0, .06, 1.51), (.145, .157, .145), 60, 30, GLS, 24, 4, 1.03, 3)
        for x in (1, -1):
            k.tube([(x * .19, .13, 1.28), (x * .3, -.1, 1.1), (x * .29, -.43, 1.08)], [.055, .048, .035], B_, 10); k.sph(.045, (x * .29, -.45, 1.08), D, 10)
            k.tube([(x * .1, .22, .84), (x * .17, -.16, .78), (x * .15, -.2, .4)], [.075, .065, .05], D, 10); k.box((.1, .25, .08), (x * .15, -.26, .37), B_, b=.03)
        k.box((.46, .4, .46), (0, .62, 1.07), St('#ff6a13', .5), b=.04, seg=2); k.panel(.4, .2, (0, .824, 1.1), sign('dabba'), 180); [k.panel(.36, .18, (x * .234, .62, 1.1), sign('dabba'), 90 * x) for x in (1, -1)]
    return k


def tanker():
    k = Kit('tanker'); C = St('#e4572e', .35); W = St('#3f8fc4', .35, .2)
    k.box((2.2, 1.7, 1.5), (0, -2.55, 1.5), C, b=.18, seg=3); k.box((1.96, .06, .74), (0, -3.4, 1.82), GLS, b=.06, seg=2); k.box((2.22, 1.0, .6), (0, -2.6, 1.85), GLS, b=.05)
    k.box((2.24, 1.74, .1), (0, -2.55, 2.28), St('#ffd500', .5), b=.04); k.box((1.0, 6.4, .24), (0, .2, .82), BLK, b=.03)
    k.loft([(-1.6, .6, .5, 0, 0, 2.4), (-1.5, 1.05, .82, 0, 0, 2.5), (2.9, 1.05, .82, 0, 0, 2.5), (3.0, .6, .5, 0, 0, 2.4)], W, 32, 1, T(0, 0, 1.84) @ R(-90, 0, 0))
    for y in (-1.2, 0, 1.2, 2.4): k.loft([(y - .04, 1.075, .845, 0, 0, 2.5), (y + .04, 1.075, .845, 0, 0, 2.5)], St('#ffd500', .5), 32, 1, T(0, 0, 1.84) @ R(-90, 0, 0), cap=False)
    for x in (1, -1):
        k.panel(2.2, .52, (x * 1.062, .6, 1.86), sign('water'), 90 * x)
        for y in (-2.6, 1.2, 2.2): wheel(k, .48, .32, (x * .92, y, .48))
        k.sph(.13, (x * .78, -3.42, 1.02), HEAD, 14, (1, .4, 1)); k.box((.2, .05, .14), (x * .8, 3.06, .95), TAIL, b=.02)
    for i in range(12): a = i / 11; k.sph(.07, (-.95 + 1.9 * a, -3.46, 1.42 - .16 * sin(pi * a)), St('#ff9d1e' if i % 2 else '#ffd83b', .8), 8)
    k.box((2.2, .16, .24), (0, -3.42, .72), BLK, b=.05); k.panel(.5, .16, (0, -3.51, .74), sign('plate')); k.panel(1.7, .4, (0, 2.99, 1.85), sign('slow'), 180, rect=SG['autoback']); k.lathe([(.26, 0), (.26, .1), (.2, .14), (0, .15)], (0, .4, 2.63), CHR, 18)
    return k


def metro(front=True):
    k = Kit('metro_front' if front else 'metro_mid'); SL, PU, W = St('#d7dbe3', .25, .7), St('#6a2fa0', .3), St('#f4f5f8', .35); L, w = 12., 1.2
    y0 = -L / 2
    if front:
        k.loft([(-6.0, .7, .7, 0, 1.75, 3), (-5.85, 1.0, 1.05, 0, 1.85, 3.4), (-5.3, w, 1.32, 0, 1.98, 4.6), (-4.6, w, 1.38, 0, 2.02, 5.4), (6.0, w, 1.38, 0, 2.02, 5.4)], SL, 40, 3, Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
        k.box((1.75, .1, 1.1), (0, -5.79, 2.35), GLS, (-11, 0, 0), b=.05, seg=2, taper=.92); k.box((2.0, .1, .34), (0, -5.93, 1.35), PU, b=.06, seg=2)
        for x in (1, -1): k.box((.36, .08, .12), (x * .66, -5.95, 1.62), HEAD, b=.04); k.box((.3, .06, .06), (x * .66, -5.96, 1.12), TAIL, b=.02)
        k.panel(1.1, .2, (0, -5.72, 3.04), St('#ffffff', mat='sign', rect=SG['busmkt']), tilt=-16)
    else: k.box((w * 2, L, 2.75), (0, 0, 2.02), SL, b=.3, seg=4)
    for x in (1, -1):
        k.box((.03, L - (1.6 if front else .5), .2), (x * (w + .002), .5 if front else 0, 1.2), PU, b=.01); k.box((.03, L - (1.6 if front else .5), .08), (x * (w + .002), .5 if front else 0, 3.02), PU, b=.01)
        k.box((.03, L - (2.2 if front else .9), .86), (x * (w + .003), .6 if front else 0, 2.28), GLS, b=.01)
        for y in ((-2.2, 1.6, 5.0) if front else (-4, 0, 4)):
            k.box((.05, 1.3, 2.0), (x * (w + .003), y, 1.95), W, b=.015); k.box((.055, .46, .86), (x * (w + .006), y - .32, 2.28), GLS, b=.01); k.box((.055, .46, .86), (x * (w + .006), y + .32, 2.28), GLS, b=.01); k.box((.06, .02, 1.96), (x * (w + .006), y, 1.95), BLK)
        for y in (-3.8, 3.8): k.box((.3, 2.0, .3), (x * .75, y, .42), BLK, b=.05); [k.cyl(.33, .12, (x * .72, y + d, .33), RIM, 18, (0, 90, 0), b=.02) for d in (-.65, .65)]
    for y in (-2, 2): k.box((1.5, 2.2, .24), (0, y, 3.5), St('#aab0ba', .5, .4), b=.06)
    k.box((2.0, L - 1, .3), (0, 0, .62), BLK, b=.05)
    return k


# ---------------------------------------------------------------- animals
def rigged(name, bones, build, clips_):
    ad = bpy.data.armatures.new('rig_' + name); arm = bpy.data.objects.new('rig_' + name, ad)
    bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for n, h, t, p in bones:
        e = ad.edit_bones.new(n); e.head, e.tail = h, t; e.roll = 0
        if p: e.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    k = Kit(name); build(k); ob = k.build(arm=arm)
    rest = {b.name: b.matrix_local.to_quaternion() for b in ad.bones}
    arm.animation_data_create()
    for cn, n, fn in clips_:
        act = bpy.data.actions.new(name + '_' + cn); act.use_fake_user = True; arm.animation_data.action = act
        for i in range(0, n + 1):
            p = fn(i / n)
            for b in rest:
                pb = arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'
                q = p.get(b, (0, 0, 0)); pb.rotation_quaternion = rest[b].inverted() @ Euler([rad(a) for a in q]).to_quaternion() @ rest[b]; pb.keyframe_insert('rotation_quaternion', frame=i, group=b)
                if b in ('root', 'body'): pb.location = rest[b].inverted() @ Vector(p.get(b + '_l', (0, 0, 0))); pb.keyframe_insert('location', frame=i, group=b)
    return arm, ob


def cow(look=0):   # 0: white, dressed for a festival. 1: a grey Hallikar with long horns. 2: brown and white, with a rope
    C, D, P, H = St(['#efe3cf', '#b9b4ac', '#9a5a30'][look], .8), St(['#a8886a', '#6f6a64', '#efe3cf'][look], .85), St(['#e0a090', '#6a5a58', '#d99a8a'][look], .7), St('#3a2f28', .5)
    legs = [('fl.L', .2, -.55), ('fl.R', -.2, -.55), ('bl.L', .2, .55), ('bl.R', -.2, .55)]
    bones = [('root', (0, 0, 0), (0, 0, .2), None), ('body', (0, 0, .95), (0, 0, 1.2), 'root'), ('neck', (0, -.7, 1.18), (0, -1.0, 1.38), 'body'), ('head', (0, -1.0, 1.4), (0, -1.35, 1.25), 'neck'), ('ear.L', (.13, -1.02, 1.46), (.3, -1.0, 1.44), 'head'), ('ear.R', (-.13, -1.02, 1.46), (-.3, -1.0, 1.44), 'head'), ('tail1', (0, .84, 1.28), (0, .92, .9), 'body'), ('tail2', (0, .92, .9), (0, .94, .5), 'tail1')]
    for n, x, y in legs: bones += [(n, (x, y, .8), (x, y, .42), 'body'), (n + '2', (x, y, .42), (x, y, .05), n)]
    def build(k):
        k.bone = 'body'
        Ry = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        k.loft([(-.8, .14, .2, 0, 1.12, 2), (-.7, .25, .32, 0, 1.08, 2.2), (-.4, .33, .4, 0, 1.02, 2.3), (0, .36, .41, 0, .97, 2.3), (.4, .35, .38, 0, 1.02, 2.4), (.7, .29, .33, 0, 1.08, 2.4), (.86, .14, .2, 0, 1.12, 2.1)], C, 28, 4, Ry)
        k.loft([(-.02, .16, .24, 0, 0, 2), (.12, .13, .19, 0, 0, 2), (.24, .06, .09, 0, .02, 2), (.27, .01, .02, 0, .02, 2)], C, 20, 4, T(0, -.42, 1.3))   # hump
        k.loft([(0, .02, .1, 0, 0, 2), (.12, .05, .26, 0, 0, 2), (.4, .07, .24, 0, 0, 2)], C, 14, 3, T(0, -.72, .66))  # dewlap
        k.sph(.13, (0, .42, .66), P, 14, (1, 1.1, .7)); [k.cyl(.018, .07, (x * .05, .42 + y * .05, .56), P, 8) for x in (1, -1) for y in (1, -1)]
        if look == 0: k.commit(*_saddle(), St('#c2185b', .7)); k.commit(*_saddle(.02, 1.012), St('#ffc43b', .6))
        if look == 1: k.loft([(-.62, .27, .33, 0, 1.075, 2.2), (-.42, .335, .405, 0, 1.025, 2.3)], St('#8d8880', .85), 26, 2, Ry, cap=False)
        k.bone = 'neck'; k.tube([(0, -.55, 1.12), (0, -.82, 1.25), (0, -1.02, 1.4)], [.26, .19, .15], C, 18)
        if look == 1: k.torus(.215, .02, (0, -.8, 1.2), St('#5a2f8a', .7), 22, 7, (64, 0, 0)); [k.sph(.022, (.225 * cos(a), -.8 + .1 * sin(a), 1.2 + .225 * sin(a)), St('#d9a441', .3, 1), 7) for a in np.linspace(pi * 1.1, pi * 1.9, 6)]
        if look == 2: k.torus(.21, .016, (0, -.8, 1.2), St('#c9a06a', .9), 22, 6, (64, 0, 0))
        for i in range(16 if look == 0 else 0): a = 2 * pi * i / 16; k.sph(.034, (.215 * cos(a), -.8 + .1 * sin(a), 1.2 + .22 * sin(a)), St(['#ff8c1a', '#ffd83b', '#ffffff'][i % 3], .8), 8)
        k.lathe([(.02, .09), (.05, .07), (.06, 0), (.045, 0), (0, .06)][::-1], (0, -.76, .86), St('#d9a441', .3, 1), 14)
        k.bone = 'head'
        k.loft([(0, .1, .1, 0, 0, 2.2), (.08, .135, .14, 0, 0, 2.3), (.25, .11, .12, 0, 0, 2.4), (.38, .085, .09, 0, 0, 2.4), (.46, .09, .085, 0, 0, 2.6), (.5, .06, .05, 0, 0, 2.4)], C, 22, 4, T(0, -.95, 1.46) @ R(118, 0, 0))
        k.sph(.092, (0, -1.355, 1.255), P, 16, (1, .75, .8)); [k.sph(.014, (x * .035, -1.42, 1.27), H, 8) for x in (1, -1)]
        for x in (1, -1):
            k.sph(.03, (x * .115, -1.1, 1.44), St('#150d0a', .1), 12); k.sph(.008, (x * .137, -1.115, 1.452), St('#ffffff', e=.6), 6)
            k.tube([[(x * .07, -.95, 1.55), (x * .16, -.97, 1.63), (x * .19, -1.02, 1.75), (x * .14, -1.05, 1.86)], [(x * .06, -.94, 1.55), (x * .09, -.88, 1.72), (x * .13, -.86, 1.92), (x * .1, -.96, 2.1)], [(x * .08, -.96, 1.54), (x * .15, -.99, 1.58), (x * .19, -1.05, 1.63), (x * .17, -1.1, 1.69)]][look], [.034, .031, .022, .006], [St('#d8503a', .45) if x > 0 else St('#2f7fc4', .45), St('#3a332e', .4), St('#8a7a68', .5)][look], 12); look != 2 and k.sph(.018, [(x * .14, -1.05, 1.86), (x * .1, -.96, 2.1)][look], St('#e0b040', .3, 1), 8)
        k.sph(.022, (0, -1.085, 1.55), St('#d5202a', .6), 10, (1, .6, 1))
        for x, s in ((1, 'L'), (-1, 'R')): k.bone = 'ear.' + s; k.sph(.12, (x * .23, -1.0, 1.44), C, 14, (1, .25, .5), (0, x * 14, 0)); k.sph(.08, (x * .235, -1.02, 1.438), P, 12, (1, .2, .45), (0, x * 14, 0))
        k.bone = 'tail1'; k.tube([(0, .84, 1.28), (0, .93, 1.15), (0, .92, .9)], [.03, .024, .02], C, 8); k.bone = 'tail2'; k.tube([(0, .92, .9), (0, .94, .62)], [.02, .016], C, 8); k.sph(.05, (0, .94, .55), H, 10, (.8, .8, 1.9))
        for n, x, y in legs:
            f = y < 0
            k.bone = n; k.loft([(.98, .1, .15, x * .92, y, 2.2), (.8, .11, .16 if not f else .12, x, y, 2.2), (.6, .075, .09, x, y + (.02 if not f else 0), 2.2), (.42, .055, .06, x, y + (.03 if not f else 0), 2.2)], C, 16, 4)
            k.bone = n + '2'; k.loft([(.46, .054, .058, x, y + (.03 if not f else 0), 2.2), (.3, .045, .046, x, y, 2.2), (.13, .045, .05, x, y, 2.2), (.09, .055, .062, x, y - .01, 2.4)], D, 14, 3); k.loft([(.09, .056, .064, x, y - .01, 2.6), (.0, .066, .08, x, y - .02, 2.8)], H, 14, 1)
    s = lambda t, f=1, ph=0: sin(2 * pi * (f * t + ph))
    lie = {'root_l': (0, 0, -.52)}
    for n, x, y in legs: lie[n] = (-78, 0, 0) if y < 0 else (-66, 0, 0); lie[n + '2'] = (150, 0, 0) if y < 0 else (128, 0, 0)
    cl = [('stand', 90, lambda t: {'neck': (6 * s(t), 0, 5 * s(t, 1, .2)), 'head': (5 * s(t, 3), 0, 6 * s(t, 1, .1)), 'ear.L': (0, 0, 18 * max(0, s(t, 5))), 'ear.R': (0, 0, -18 * max(0, s(t, 4))), 'tail1': (0, 22 * s(t, 3), 0), 'tail2': (0, 26 * s(t, 3, -.15), 0), 'body': (0, .6 * s(t), 0)}),
          ('lie', 90, lambda t: {**lie, 'neck': (4 * s(t), 0, 8 * s(t, 1, .2)), 'head': (4 * s(t, 6), 0, 0), 'ear.L': (0, 0, 20 * max(0, s(t, 5))), 'ear.R': (0, 0, -20 * max(0, s(t, 4))), 'tail1': (40, 14 * s(t, 2), 0), 'tail2': (30, 18 * s(t, 2, -.1), 0)}),
          ('walk', 40, lambda t: {'fl.L': (18 * s(t), 0, 0), 'fl.R': (-18 * s(t), 0, 0), 'bl.L': (-18 * s(t, 1, .1), 0, 0), 'bl.R': (18 * s(t, 1, .1), 0, 0), 'fl.L2': (22 * max(0, s(t, 1, .25)), 0, 0), 'fl.R2': (22 * max(0, -s(t, 1, .25)), 0, 0), 'bl.L2': (20 * max(0, -s(t, 1, .3)), 0, 0), 'bl.R2': (20 * max(0, s(t, 1, .3)), 0, 0), 'neck': (5 * s(t, 2), 0, 0), 'head': (4 * s(t, 2, .2), 0, 0), 'tail1': (0, 16 * s(t, 2), 0), 'tail2': (0, 20 * s(t, 2, -.1), 0), 'body_l': (0, 0, .012 * s(t, 2))})]
    return rigged('cow', bones, build, cl)


def _saddle(w=.0, o=1.0):
    v, f = [], []; n = 14
    ys = (-.12, .38) if not w else (.33, .39)
    for y in ys:
        for i in range(n + 1): a = rad(8 + 164 * i / n); v.append((.425 * o * cos(a), y, .965 + .5 * o * sin(a)))
    q = n + 1
    for i in range(n): f.append((i, i + 1, q + i + 1, q + i)); f.append((q + i, q + i + 1, i + 1, i))
    return v, f


def dog(look=0):   # 0: brown with a blue collar. 1: black and white. 2: cream
    C, W, B_ = St(['#b8783a', '#2a2624', '#e3cfa4'][look], .85), St(['#f3e6d0', '#f3ede2', '#f7efdc'][look], .85), St('#1a1210', .3)
    legs = [('fl.L', .075, -.2), ('fl.R', -.075, -.2), ('bl.L', .075, .2), ('bl.R', -.075, .2)]
    bones = [('root', (0, 0, 0), (0, 0, .1), None), ('body', (0, 0, .4), (0, 0, .5), 'root'), ('neck', (0, -.26, .48), (0, -.34, .6), 'body'), ('head', (0, -.34, .62), (0, -.5, .6), 'neck'), ('ear.L', (.05, -.33, .7), (.07, -.33, .78), 'head'), ('ear.R', (-.05, -.33, .7), (-.07, -.33, .78), 'head'), ('tail1', (0, .28, .47), (0, .38, .58), 'body'), ('tail2', (0, .38, .58), (0, .36, .7), 'tail1')]
    for n, x, y in legs: bones += [(n, (x, y, .4), (x, y, .2), 'body'), (n + '2', (x, y, .2), (x, y, .02), n)]
    def build(k):
        Ry = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        k.bone = 'body'; k.loft([(-.3, .05, .07, 0, .45, 2), (-.24, .1, .13, 0, .43, 2.1), (-.08, .108, .14, 0, .42, 2.1), (.12, .088, .105, 0, .44, 2.1), (.24, .09, .105, 0, .44, 2.1), (.31, .04, .05, 0, .45, 2)], C, 22, 4, Ry); k.sph(.085, (0, -.23, .4), W, 14, (.85, .8, 1.1))
        k.bone = 'neck'; k.tube([(0, -.22, .47), (0, -.3, .56), (0, -.35, .63)], [.09, .072, .062], C, 14); look != 1 and k.torus(.076, .012, (0, -.275, .535), St(['#1746a2', '', '#c0392b'][look], .5), 18, 6, (-42, 0, 0))
        k.bone = 'head'; k.sph(.085, (0, -.38, .655), C, 18, (.95, 1.05, .92)); k.loft([(0, .05, .045, 0, 0, 2.2), (.08, .037, .034, 0, 0, 2.3), (.125, .026, .024, 0, 0, 2.2)], W, 14, 3, T(0, -.43, .635) @ R(98, 0, 0)); k.sph(.018, (0, -.555, .643), B_, 10)
        for x in (1, -1): k.sph(.0135, (x * .042, -.452, .682), B_, 10); k.sph(.004, (x * .046, -.464, .688), St('#ffffff', e=.6), 6)
        k.box((.024, .06, .006), (0, -.53, .596), St('#e8637a', .5), b=.003)
        for x, s in ((1, 'L'), (-1, 'R')): k.bone = 'ear.' + s; k.loft([(0, .032, .014, 0, 0, 2), (.05, .024, .012, 0, 0, 2), (.09, .004, .004, x * .004, -.014, 2)], C, 10, 3, T(x * .052, -.34, .705) @ R(0, x * 14, 0))
        k.bone = 'tail1'; k.tube([(0, .28, .47), (0, .35, .52), (0, .38, .58)], [.03, .026, .023], C, 8); k.bone = 'tail2'; k.tube([(0, .38, .58), (0, .39, .65), (0, .34, .71)], [.023, .02, .008], W, 8)
        for n, x, y in legs:
            f = y < 0
            k.bone = n; k.loft([(.46, .04, .06, x * .9, y, 2.2), (.36, .045, .062 if not f else .046, x, y, 2.2), (.2, .024, .028, x, y + (.02 if not f else 0), 2.2)], C, 12, 3)
            k.bone = n + '2'; k.loft([(.215, .024, .028, x, y + (.02 if not f else 0), 2.2), (.08, .018, .02, x, y, 2.2), (.04, .02, .024, x, y - .005, 2.2)], C, 10, 3); k.sph(.03, (x, y - .016, .022), W, 10, (.9, 1.25, .75))
    s = lambda t, f=1, ph=0: sin(2 * pi * (f * t + ph))
    wag = lambda t, f=4: {'tail1': (0, 0, 28 * s(t, f)), 'tail2': (0, 0, 22 * s(t, f, -.15))}
    sit = {'body': (-34, 0, 0), 'body_l': (0, .04, -.1), 'fl.L': (34, 0, 0), 'fl.R': (34, 0, 0), 'bl.L': (-52, 0, 0), 'bl.R': (-52, 0, 0), 'bl.L2': (74, 0, 0), 'bl.R2': (74, 0, 0), 'neck': (22, 0, 0)}
    slp = {'root_l': (0, 0, -.27), 'fl.L': (-82, 0, 0), 'fl.R': (-82, 0, 0), 'bl.L': (-70, 0, 0), 'bl.R': (-70, 0, 0), 'bl.L2': (130, 0, 0), 'bl.R2': (130, 0, 0), 'neck': (38, 0, 0), 'head': (-20, 0, 0)}
    cl = [('sit', 60, lambda t: {**sit, **wag(t, 8), 'head': (4 * s(t, 6), 8 * s(t), 14 * s(t, 1, .2)), 'ear.L': (10 * max(0, s(t, 3)), 0, 0)}),
          ('sleep', 80, lambda t: {**slp, 'body': (0, 0, 0), 'body_l': (0, 0, .008 * s(t)), 'tail1': (50, 0, 10 * s(t, 2)), 'ear.L': (22 * max(0, s(t, 3)), 0, 0)}),
          ('run', 14, lambda t: {'fl.L': (-46 * s(t), 0, 0), 'fl.R': (-46 * s(t, 1, -.08), 0, 0), 'bl.L': (46 * s(t, 1, .08), 0, 0), 'bl.R': (46 * s(t), 0, 0), 'fl.L2': (60 * max(0, s(t, 1, .3)), 0, 0), 'fl.R2': (60 * max(0, s(t, 1, .22)), 0, 0), 'bl.L2': (50 * max(0, -s(t, 1, .3)), 0, 0), 'bl.R2': (50 * max(0, -s(t, 1, .22)), 0, 0), 'body': (8 * s(t, 1, .2), 0, 0), 'body_l': (0, 0, .05 + .05 * s(t, 1, .1)), 'neck': (-8 * s(t, 1, .2), 0, 0), 'tail1': (20 * s(t), 0, 14 * s(t, 2)), 'ear.L': (-30, 0, 0), 'ear.R': (-30, 0, 0)})]
    return rigged('dog', bones, build, cl)


# ---------------------------------------------------------------- the hungry passers-by of the closing scene
def guest(name, kind):
    """kind: driver (khaki shirt, moustache), student (backpack, lanyard) or maker (the engineer who built the runner)"""
    drv = kind == 'driver'; mk = kind == 'maker'; jg = kind == 'jogger'; SK = St('#8d5a3a' if drv else '#a9714b', .6); HR = St('#17110f', .4); TOP = St('#c9a25e' if drv else '#e0a11b' if mk else '#e4482e' if jg else '#2e9a8c', .75); BOT = St('#5b4a32' if drv else '#3b2a5c' if mk else '#1d2028' if jg else '#2b3550', .75); SH = St('#3a241a' if drv else '#8a5a33' if mk else '#f3f3f3', .6)
    bones = [('root', (0, 0, 0), (0, 0, .1), None), ('body', (0, 0, .9), (0, 0, 1.3), 'root'), ('head', (0, 0, 1.4), (0, 0, 1.65), 'body')]
    for x, d in ((1, 'L'), (-1, 'R')):
        bones += [('arm.' + d, (x * .19, 0, 1.31), (x * .225, 0, 1.05), 'body'), ('arm2.' + d, (x * .225, 0, 1.05), (x * .225, -.02, .8), 'arm.' + d), ('leg.' + d, (x * .08, 0, .88), (x * .085, 0, .46), 'root'), ('leg2.' + d, (x * .085, 0, .46), (x * .085, 0, .06), 'leg.' + d)]
    def build(k):
        k.bone = 'body'
        k.loft([(.76, .176, .138, 0, 0, 2.5), (.9, .17, .13, 0, 0, 2.5), (1.0, .168, .124, 0, 0, 2.5), (1.25, .2, .12, 0, 0, 2.5), (1.36, .14, .085, 0, 0, 2.4), (1.41, .055, .055, 0, 0, 2)], TOP, 26, 4)
        k.loft([(.74, .13, .1, 0, 0, 2.5), (.9, .14, .1, 0, 0, 2.5)], BOT, 24, 1)
        [k.box((.08, .02, .1), (x * .05, -.085, 1.36), TOP, (28, x * 18, 0), b=.012) for x in (1, -1)]
        if mk:   # a long kurta with a printed hem, and her lab pass
            k.loft([(.5, .215, .2, 0, 0, 2.2), (.7, .19, .17, 0, 0, 2.2), (.86, .168, .13, 0, 0, 2.3)], TOP, 26, 3, cap=False); k.loft([(.5, .219, .204, 0, 0, 2.2), (.55, .214, .198, 0, 0, 2.2)], St('#a3125c', .6), 26, 1, cap=False); k.loft([(.565, .2125, .196, 0, 0, 2.2), (.58, .2105, .194, 0, 0, 2.2)], St('#f7e8b8', .6), 26, 1, cap=False)
            k.tube([(-.05, -.09, 1.38), (0, -.13, 1.14), (.05, -.09, 1.38)], .005, St('#1746a2', .5), 5); k.box((.06, .01, .085), (0, -.135, 1.08), St('#ffffff', .4), b=.006); k.box((.03, .012, .03), (0, -.137, 1.09), St('#7df9ff', e=1.5))
        elif drv:
            [k.sph(.009, (0, -.122, z), St('#6d5228', .4), 6) for z in (1.0, 1.1, 1.2, 1.29)]; [k.box((.085, .014, .09), (x * .09, -.117, 1.19), St('#b8914e', .8), b=.01) for x in (1, -1)]; k.box((.06, .008, .022), (.09, -.127, 1.25), St('#f7f7f5', .4))
        elif jg:
            [k.box((.02, .012, .3), (x, -.118, 1.12), St('#ffffff', .6)) for x in (-.13, .13)]; k.box((.13, .012, .1), (0, -.125, 1.18), St('#ffffff', .6)); k.torus(.134, .02, (0, .002, 1.625), St('#ffd83b', .7), 26, 8, (-6, 0, 0))
        else:
            k.box((.28, .15, .4), (0, .19, 1.14), St('#ff7a1a', .8), b=.06, seg=2); k.box((.2, .05, .2), (0, .28, 1.05), St('#2b2f3a', .8), b=.03); [k.tube([(x * .1, .12, 1.36), (x * .125, -.06, 1.38), (x * .135, -.125, 1.2), (x * .14, .05, .98)], .018, St('#2b2f3a', .7), 6) for x in (1, -1)]
            k.tube([(-.05, -.09, 1.38), (0, -.13, 1.12), (.05, -.09, 1.38)], .005, St('#1746a2', .5), 5); k.box((.06, .01, .085), (0, -.135, 1.06), St('#ffffff', .4), b=.006)
        k.lathe([(0, 0), (.05, .0), (.056, .08), (0, .09)], (0, 0, 1.36), SK, 14)
        k.bone = 'head'
        k.sph(.125, (0, -.005, 1.56), SK, 26, (.9, 1, 1.1)); k.sph(.134, (0, .02, 1.588), HR, 24, (.94, .98, 1.02), lo=-14); ([k.sph(.05, (.105 * sin(a) * (1 if drv else 1.05), -.03 - .062 * cos(a), 1.668 + .012 * cos(a * 3)), HR, 12, (1.15, .8, .62 if drv else .85), (0, -a * 30, 0)) for a in np.linspace(-1.35, 1.35, 7)] if not mk else [k.loft([(0, .012, .03, 0, 0, 2), (.05, .034, .05, 0, 0, 2), (.12, .03, .04, 0, .012, 2), (.17, .01, .012, 0, .02, 2)], HR, 12, 4, T(x * .012, -.05, 1.705) @ R(0, x * 118, x * -28)) for x in (1, -1)]); [k.sph(.045, (x * .11, .02, 1.6), HR, 10, (.45, .9, 1.2)) for x in (1, -1)]
        for x in (1, -1):
            k.sph(.021, (x * .044, -.112, 1.577), St('#ffffff', .3), 12, (1, .5, 1.05)); k.sph(.0125, (x * .044, -.1225, 1.577), St('#1a0f0a', .15), 10, (1, .5, 1)); k.sph(.0035, (x * .044 + .005, -.129, 1.582), St('#ffffff', e=.8), 6)
            k.tube([(x * .022, -.121, 1.613), (x * .046, -.121, 1.62), (x * .068, -.108, 1.611)], [.004, .006, .003], HR, 6); k.sph(.028, (x * .112, .0, 1.555), SK, 10, (.4, .8, 1.15))
        k.sph(.02, (0, -.13, 1.543), SK, 10, (.9, 1, 1)); k.tube([(-.035, -.117, 1.508), (0, -.124, 1.497), (.035, -.117, 1.508)], [.004, .007, .004], St('#a8483f', .5), 6)
        if mk: k.sph(.14, (0, .022, 1.585), HR, 24, (.96, .98, 1.04), lo=-24); k.tube([(0, .13, 1.62), (.01, .2, 1.52), (.015, .19, 1.34), (.01, .175, 1.2)], [.045, .055, .046, .012], HR, 12); k.torus(.046, .014, (0, .145, 1.605), St('#a3125c', .5), 14, 6, (60, 0, 0)); [k.torus(.031, .004, (x * .044, -.128, 1.576), St('#a3125c', .4), 16, 5, (90, 0, 0)) for x in (1, -1)]; k.tube([(-.016, -.131, 1.58), (.016, -.131, 1.58)], .004, BLK, 5); [k.sph(.014, (x * .114, -.005, 1.515), St('#e8b53a', .3, 1), 8) for x in (1, -1)]
        elif drv: k.tube([(-.055, -.116, 1.517), (-.02, -.13, 1.527), (0, -.129, 1.523), (.02, -.13, 1.527), (.055, -.116, 1.517)], [.004, .012, .009, .012, .004], HR, 8)
        elif not jg: [k.torus(.03, .004, (x * .044, -.128, 1.576), BLK, 16, 5, (90, 0, 0)) for x in (1, -1)]; k.tube([(-.016, -.131, 1.58), (.016, -.131, 1.58)], .004, BLK, 5); [k.sph(.05, (.05 * cos(a), .01 + .05 * sin(a), 1.705), HR, 10, (1, 1, .75)) for a in np.arange(5) * 1.256]
        for x, d in ((1, 'L'), (-1, 'R')):
            k.bone = 'arm.' + d; k.tube([(x * .165, 0, 1.325), (x * .2, 0, 1.24), (x * .225, 0, 1.08)], [.05, .06, .054], TOP, 14); k.sph(.044, (x * .225, 0, 1.05), SK, 12)
            k.bone = 'arm2.' + d; k.tube([(x * .225, 0, 1.06), (x * .225, -.01, .94), (x * .225, -.02, .83)], [.042, .037, .029], SK, 12); k.sph(.04, (x * .225, -.025, .775), SK, 12, (.62, .95, 1.15)); [k.tube([(x * .225, -.05 + i * .02, .75), (x * .222, -.055 + i * .02, .7)], .0105, SK, 6) for i in range(4)]; k.tube([(x * .215, -.055, .79), (x * .2, -.085, .755)], .012, SK, 6)
            if mk and x > 0: k.bone = 'arm2.L'; k.box((.075, .15, .012), (x * .2, -.07, .735), BLK, (0, 12, 0), b=.008); k.box((.064, .134, .004), (x * .1985, -.07, .743), St('#8fd8ff', e=2.2), (0, 12, 0))
            k.bone = 'leg.' + d; k.loft([(.44, .064, .072, x * .085, 0, 2.3), (.65, .071, .082, x * .08, 0, 2.3), (.82, .07, .084, x * .074, 0, 2.3), (.9, .05, .06, x * .068, 0, 2.3)], BOT, 18, 4)
            k.bone = 'leg2.' + d; k.loft([(.05, .058, .064, x * .085, 0, 2.3), (.3, .06, .068, x * .085, 0, 2.3), (.47, .0645, .0725, x * .085, 0, 2.3)], BOT, 18, 3); k.box((.1, .27, .085), (x * .087, -.05, .043), SH, b=.036, seg=2)
            if not drv: k.box((.104, .274, .02), (x * .087, -.05, .012), St('#2e9a8c', .6), b=.008)
    s = lambda t, f=1, ph=0: sin(2 * pi * (f * t + ph)); e = lambda t, a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - a) / (b - a))))
    idle = lambda t: {'body_l': (0, 0, .004 * s(t)), 'arm.L': (-3, 4, 0), 'arm.R': (-3, -4, 0), 'arm2.L': (-12, 0, 0), 'arm2.R': (-12, 0, 0), 'head': (2 * s(t), 0, 7 * s(t, 1, .2))}
    hold = {'arm.L': (-26, 5, 0), 'arm2.L': (-66, 0, -16)}
    def take(t):
        k = e(t, 0, .4); b = e(t, .55, 1); return {'arm.L': (-52 * k + 26 * b, 5, 0), 'arm.R': (-52 * k + 26 * b, -5, 0), 'arm2.L': (-34 * k - 32 * b, 0, -16 * k), 'arm2.R': (-34 * k - 32 * b, 0, 16 * k), 'body': (9 * k * (1 - b), 0, 0), 'head': (-8 * k * (1 - b) + 10 * b, 0, 0)}
    def eat(t):
        u = (t * 2) % 1; up = e(u, .1, .38) * (1 - e(u, .62, .95)); ch = max(0, up - .8) * 5
        return {**hold, 'arm.R': (-26 - 32 * up, -5 + 4 * up, 0), 'arm2.R': (-66 - 62 * up, 0, 16 + 14 * up), 'head': (12 - 14 * up + 2.5 * s(t, 8) * (1 - up), 0, 4 * s(t)), 'body': (2 * s(t), 0, 0), 'body_l': (0, 0, .004 * s(t, 2) + .004 * ch)}
    def walk(t):
        L, Rr = s(t), -s(t); return {'leg.L': (-26 * L, 0, 0), 'leg.R': (-26 * Rr, 0, 0), 'leg2.L': (34 * max(0, s(t, 1, .3)) + 4, 0, 0), 'leg2.R': (34 * max(0, -s(t, 1, .3)) + 4, 0, 0), 'arm.L': (22 * L, 4, 0), 'arm.R': (22 * Rr, -4, 0), 'arm2.L': (-18, 0, 0), 'arm2.R': (-18, 0, 0), 'body': (3, 0, 5 * L), 'head': (-2, 0, -5 * L), 'root_l': (0, 0, -.018 + .018 * abs(s(t)))}
    wave = lambda t: {**idle(t), **hold, 'arm.R': (-20, 128, 0), 'arm2.R': (0, 26 + 22 * s(t, 3), 0), 'head': (-4, -5, 0)}
    phone = lambda t: {**idle(t), 'arm.L': (-34, 6, 0), 'arm2.L': (-88, 0, -26), 'arm.R': (-34, -8, 0), 'arm2.R': (-92 + 3 * max(0, s(t, 5)), 0, 34), 'head': (22, 0, 3 * s(t))}
    small = lambda t: {k_: tuple(v * (.5 if k_.startswith('leg') else .8) for v in q) for k_, q in walk(t).items()}
    jog = lambda t: {**{k_: tuple(v * (1.55 if k_.startswith('leg') else 1) for v in q) for k_, q in walk(t).items()}, 'arm.L': (34 * s(t), 8, 0), 'arm.R': (-34 * s(t), -8, 0), 'arm2.L': (-88, 0, -10), 'arm2.R': (-88, 0, 10), 'body': (9, 0, 8 * s(t)), 'root_l': (0, 0, .03 * abs(s(t, 1, .1)))}
    if jg: return rigged(name, bones, build, [('jog', 18, jog), ('stand', 60, idle)])
    if mk: return rigged(name, bones, build, [('walk', 24, small), ('stand', 60, idle), ('phone', 60, phone)])
    return rigged(name, bones, build, [('walk', 26, walk), ('stand', 60, idle), ('take', 34, take), ('eat', 72, eat), ('wave', 40, wave)])


# ---------------------------------------------------------------- the closing gate: a frame, a shutter for each lane, and its signals
def gates():
    ST, YL, RD, WH, DK = St('#5f6f80', .45, .6), St('#ffc800', .45), St('#d5202a', .45), St('#f4f2ea', .5), St('#2a323c', .5, .4)
    k = Kit('gateframe')
    for x in (1, -1): k.box((.34, .5, 5.0), (x * 4.0, 0, 2.5), ST, b=.04); k.box((.5, .7, .3), (x * 4.0, 0, .15), YL, b=.04); [k.box((.35, .51, .22), (x * 4.0, 0, .75 + i * .5), YL if i % 2 else BLK) for i in range(5)]
    k.box((8.0, .1, 2.3), (0, .22, 3.8), DK, b=.02); k.box((8.36, .5, .24), (0, 0, 5.0), ST, b=.05); k.box((7.7, .14, .34), (0, -.2, 2.74), YL, b=.02); [k.prism([(-.16, -.17), (.0, -.17), (.16, .17), (0, .17)], .15, BLK, T(-3.6 + i * .6, -.2, 2.74)) for i in range(13)]
    [k.box((.09, .3, 2.2), (x, .02, 3.85), ST, b=.015) for x in (-1.2, 1.2)]
    for x in (-2.4, 0, 2.4): k.box((1.5, .16, .74), (x, -.24, 4.42), BLK, b=.05)
    k.box((.5, .4, .5), (3.2, .1, 5.36), YL, b=.05); k.lathe([(0, 0), (.2, 0), (.17, .1), (.1, .24), (0, .27)], (-3.2, 0, 5.12), St('#d9a441', .25, 1), 20); k.sph(.05, (-3.2, 0, 5.12), BLK, 10)
    f = k
    k = Kit('gatepanel')
    n = 14; h = 2.2 / n
    for i in range(n): k.box((2.24, .07, h * .8), (0, 0, .12 + h * (i + .5)), (RD if i % 4 < 2 else WH), b=.018)
    k.box((2.26, .12, .14), (0, 0, .07), BLK, b=.03); k.box((2.28, .03, 2.2), (0, .035, 1.2), DK); [k.box((.07, .11, 2.25), (x * 1.11, 0, 1.18), ST, b=.015) for x in (1, -1)]
    [k.sph(.05, (x * .8, -.07, .07), St('#ff3a1a', e=4.5), 10) for x in (1, 0, -1)]
    pn = k
    G, X = St('#39ff6a', e=5), St('#ff3326', e=4.5)
    k = Kit('gateok'); [k.prism([(-.3, .16), (0, -.12), (.3, .16), (.3, .02), (0, -.26), (-.3, .02)], .05, G, T(0, 0, z)) for z in (.2, -.04)]; ok = k
    k = Kit('gateno'); [k.box((.62, .05, .11), (0, 0, 0), X, (0, a, 0), b=.02) for a in (45, -45)]; no = k
    k = Kit('railcross'); [k.box((14, .09, .05), (0, y, .012), St('#9aa3ad', .3, .9)) for y in (-.84, .84)]; [k.box((8.4, w, .035), (0, y, .004), St('#5b4636', .85)) for y, w in ((0, 1.4), (-1.25, .6), (1.25, .6))]; [k.box((8.4, .03, .04), (0, y, .003), BLK) for y in (-.45, 0, .45)]
    return [f, pn, ok, no, k]


# ---------------------------------------------------------------- pickups
def pickups():
    out = []
    G = St('#ffc02e', .22, 1); G2 = St('#ffdf7a', .3, 1)
    k = Kit('coin'); k.lathe([(0, -.035), (.2, -.035), (.215, -.05), (.27, -.05), (.285, -.035), (.285, .035), (.27, .05), (.215, .05), (.2, .035), (0, .035)], (0, 0, 0), G, 22, (90, 0, 0), cap=False)
    for y in (-1, 1):   # a little gopuram relief
        for i, (w, z) in enumerate(((.24, -.1), (.19, -.04), (.14, .02), (.09, .08))): k.box((w, .02, .05), (0, y * .04, z), G2)
        k.box((.045, .02, .045), (0, y * .04, .125), G2, (0, 45, 0))
    out.append(k)
    k = Kit('token'); P = St('#7b3fc0', .3, .2)
    k.lathe([(0, -.03), (.2, -.03), (.215, -.05), (.275, -.05), (.29, -.03), (.29, .03), (.275, .05), (.215, .05), (.2, .03), (0, .03)], (0, 0, 0), P, 22, (90, 0, 0), cap=False)
    for y in (-1, 1): k.prism([(-.13, -.11), (-.075, -.11), (-.075, .03), (0, -.05), (.075, .03), (.075, -.11), (.13, -.11), (.13, .12), (.085, .12), (0, .03), (-.085, .12), (-.13, .12)], .03, St('#ffffff', .3, e=.7), T(0, y * .035, 0) @ (Matrix.Identity(4) if y < 0 else R(0, 0, 180)))
    out.append(k)
    k = Kit('battery'); GR = St('#39ff88', e=2.6)
    k.cyl(.15, .4, (0, 0, 0), St('#1c2230', .3, .4), 24, b=.03); k.cyl(.155, .26, (0, 0, -.01), GR, 24, b=.01); k.cyl(.158, .03, (0, 0, .06), BLK, 24); k.cyl(.158, .03, (0, 0, -.06), BLK, 24)
    k.cyl(.07, .06, (0, 0, .225), CHR, 18, b=.012); [k.torus(.15, .016, (0, 0, z), CHR, 24, 8) for z in (.15, -.17)]
    k.prism([(.02, .1), (-.07, -.01), (-.01, -.01), (-.03, -.1), (.07, .02), (.01, .02), (.04, .1)], .33, St('#ffffff', e=2.5)); out.append(k)
    # masala dosa roll, idli pair, vada
    LF = St('#2f8f3a', .55)
    k = Kit('dosa'); k.lathe([(0, 0), (.3, 0), (.32, .02), (.3, .025), (0, .02)], (0, 0, -.13), LF, 20, sx=1.15)
    k.loft([(-.36, .07, .055, 0, 0, 2), (-.34, .085, .07, 0, 0, 2), (0, .095, .08, 0, 0, 2), (.34, .085, .07, 0, 0, 2), (.36, .07, .055, 0, 0, 2)], St('#d98a2b', .5), 20, 4, T(0, 0, -.03) @ R(0, 90, 12)); k.loft([(-.365, .05, .04, 0, 0, 2), (.365, .05, .04, 0, 0, 2)], St('#f0c14a', .8), 14, 1, T(0, 0, -.03) @ R(0, 90, 12))
    for i in range(7): k.torus(.092 - .01 * abs(i - 3) / 3, .003, (cos(rad(12)) * (i - 3) * .09, sin(rad(12)) * (i - 3) * .09, -.03), St('#a85a17', .6), 18, 4, (0, 90, 12), s=(.85, 1, 1))
    k.lathe([(0, 0), (.055, 0), (.07, .06), (.06, .06), (.05, .045), (0, .045)], (-.17, -.2, -.11), CHR, 16); k.sph(.052, (-.17, -.2, -.065), St('#f4f6ee', .6), 12, (1, 1, .3)); k.lathe([(0, 0), (.055, 0), (.07, .06), (.06, .06), (.05, .045), (0, .045)], (.0, -.23, -.11), CHR, 16); k.sph(.052, (0, -.23, -.065), St('#d2571b', .4), 12, (1, 1, .3)); out.append(k)
    k = Kit('idli'); k.lathe([(0, 0), (.27, 0), (.29, .02), (.27, .025), (0, .02)], (0, 0, -.13), LF, 20)
    for x, y, z in ((-.11, .02, -.07), (.12, .05, -.07), (.0, -.05, .025)): k.lathe([(0, -.04), (.06, -.038), (.13, -.01), (.137, .0), (.13, .012), (.06, .04), (0, .045)], (x, y, z), St('#fffaf0', .75), 22)
    k.lathe([(0, 0), (.05, 0), (.064, .055), (.055, .055), (.045, .04), (0, .04)], (.16, -.16, -.11), CHR, 14); k.sph(.046, (.16, -.16, -.07), St('#d2571b', .4), 10, (1, 1, .3)); out.append(k)
    k = Kit('vada'); k.lathe([(0, 0), (.25, 0), (.27, .02), (.25, .025), (0, .02)], (0, 0, -.13), LF, 20)
    for x, y, z, r in ((-.07, .03, -.05, 0), (.08, -.02, .03, 24)): k.torus(.095, .058, (x, y, z), St('#b9691f', .6, jit=.1), 22, 12, (r, r * .5, 0)); [k.sph(.012, (x + .1 * cos(a), y + .1 * sin(a), z + .05), St('#7a3d10', .7), 6) for a in np.arange(7)]
    out.append(k)
    # filter coffee: tumbler in davara
    k = Kit('coffee'); BR = St('#d8b48a', .15, 1)
    k.lathe([(0, 0), (.17, 0), (.19, .02), (.2, .12), (.225, .125), (.22, .135), (.19, .13), (.18, .03), (0, .02)], (0, 0, -.2), BR, 28); k.lathe([(0, 0), (.095, 0), (.1, .01), (.12, .3), (.142, .305), (.14, .318), (.112, .31), (.105, .28), (0, .27)], (0, 0, -.17), BR, 28)
    k.sph(.108, (0, 0, .115), St('#b77a48', .5), 22, (1, 1, .32)); [k.sph(.03, (.06 * cos(a), .06 * sin(a), .138), St('#e9c79c', .6), 8) for a in np.arange(6)]; out.append(k)
    k = Kit('magnet'); RD = St('#e0202c', .3)
    k.torus(.16, .06, (0, 0, .02), RD, 20, 12, (90, 0, 0), arc=180)
    for x in (1, -1): k.cyl(.06, .16, (x * .16, 0, -.06), RD, 14); k.cyl(.063, .1, (x * .16, 0, -.18), CHR, 14, b=.01)
    out.append(k)
    k = Kit('shield'); k.prism([(-.2, .22), (-.22, -.02), (-.14, -.18), (0, -.28), (.14, -.18), (.22, -.02), (.2, .22), (0, .28)], .09, St('#2196f3', .2, .6)); k.prism([(-.14, .16), (-.155, -.01), (-.1, -.13), (0, -.2), (.1, -.13), (.155, -.01), (.14, .16), (0, .2)], .13, St('#8fe3ff', e=1.6)); out.append(k)
    k = Kit('double'); k.lathe([(0, -.05), (.26, -.05), (.29, 0), (.26, .05), (0, .05)], (0, 0, 0), St('#ff3d81', .3, .2), 30, (90, 0, 0), cap=False)
    for y in (-1, 1):
        M = T(0, y * .055, 0) @ (Matrix.Identity(4) if y < 0 else R(0, 0, 180)); w = St('#ffffff', e=1.4)
        k.tube([(-.15, 0, .06), (-.13, 0, .11), (-.08, 0, .12), (-.045, 0, .08), (-.06, 0, .02), (-.15, 0, -.1), (-.03, 0, -.1)], .02, w, 8, M=M); k.tube([(.03, 0, .04), (.15, 0, -.1)], .02, w, 8, M=M); k.tube([(.15, 0, .04), (.03, 0, -.1)], .02, w, 8, M=M)
    out.append(k)
    k = Kit('jetpack'); O = St('#ff6a13', .3)
    for x in (1, -1): k.lathe([(.05, -.3), (.075, -.24), (.05, -.2), (.1, -.18), (.115, -.1), (.115, .14), (.09, .23), (.03, .29), (0, .3)], (x * .13, 0, 0), O, 20); k.torus(.117, .012, (x * .13, 0, .08), CHR, 20, 6); k.torus(.117, .012, (x * .13, 0, -.08), CHR, 20, 6); k.box((.02, .2, .16), (x * .26, .02, -.06), St('#fff1dc', .4), (0, x * 14, 0), b=.008)
    k.box((.12, .12, .3), (0, 0, 0), St('#23262d', .5, .4), b=.03); k.cyl(.03, .02, (0, .062, .06), St('#7dfcff', e=3), 16, (90, 0, 0)); out.append(k)
    k = Kit('autokey'); a2 = auto(); a2.name = 'autokey'; a2.M = Matrix.Identity(4); a2.v = [(x * .3, y * .3, (z - .9) * .3) for x, y, z in a2.v]; out.append(a2)
    k = Kit('parcel'); k.box((.3, .3, .22), (0, 0, 0), St('#c9975b', .85), b=.02); k.box((.305, .06, .225), (0, 0, 0), St('#ff6a13', .5), b=.01); k.panel(.2, .1, (0, -.153, -.02), sign('dabba')); out.append(k)
    k = Kit('plate'); k.lathe([(0, 0), (.2, 0), (.24, .025), (.235, .03), (.19, .01), (0, .008)], (0, 0, 0), CHR, 28); k.lathe([(0, .008), (.17, .009), (0, .014)], (0, 0, 0), LF, 20); k.loft([(-.24, .05, .04, 0, 0, 2), (0, .065, .055, 0, 0, 2), (.24, .05, .04, 0, 0, 2)], St('#d98a2b', .5), 16, 4, T(0, 0, .06) @ R(0, 90, 8)); out.append(k)
    return out


def animals():
    for i, e in enumerate(('', '2', '3')): reset(); a, o = cow(i); bake_ao([o]); export(f'cow{e}.glb', [a, o], True); reset(); a, o = dog(i); bake_ao([o], dist=.6); export(f'dog{e}.glb', [a, o], True)
if __name__ == '__main__':
    what = sys.argv[1:] or ['all']; pv = 'preview' in what
    if 'guests' in what:
        for n in ('maker', 'jogger'):
            reset(); a, o = guest(n, n)
            if pv:
                x = 0
                for cn, fr in ((('stand', 0), ('walk', 7), ('phone', 10)) if n == 'maker' else (('stand', 0), ('jog', 2), ('jog', 6))):
                    a.animation_data.action = bpy.data.actions[n + '_' + cn]; bpy.context.scene.frame_set(fr); preview(f'/tmp/g_{n}_{x}.png', (1.1, -2.9, 1.35), (0, 0, .85), (330, 560), 45, 14); x += 1
            else: bake_ao([o], dist=.6); export(n + '.glb', [a, o], True)
        reset(); G = [q.build() for q in gates()]
        if pv: G[0].location = (0, 0, 0); G[1].location = (-2.4, 0, .0); G[2].location = (0, -.36, 4.42); G[3].location = (-2.4, -.36, 4.42); preview('/tmp/g_gate.png', (2, -11, 2.4), (0, 0, 2.6), (900, 560), 45, 16)
        sys.exit()
    if 'animals' in what:
        if not pv: animals(); sys.exit()
        for i in range(3): reset(); a, o = cow(i); a.animation_data.action = bpy.data.actions['cow_stand']; b_, o2 = dog(i); b_.location.x = 1.6; b_.animation_data.action = bpy.data.actions['dog_sit']; preview(f'/tmp/c_ani{i}.png', (2.4, -4.2, 1.7), (.6, 0, .75), (560, 420), 45, 20)
        sys.exit()
    reset(); arm, ob = dabba(); dabba_clips(arm)
    if pv:
        arm.animation_data.action = bpy.data.actions['chase']; bpy.context.scene.frame_set(4)
        preview('/tmp/c_dabba.png', (2.0, -3.2, 1.7), (0, 0, .8), (560, 560), 50, 20)
        arm.animation_data.action = bpy.data.actions['bump']; bpy.context.scene.frame_set(8)
        preview('/tmp/c_dabba2.png', (2.6, -3.2, 1.7), (0, 0, .8), (560, 560), 50, 20)
    else: bake_ao([ob]); export('dabba.glb', [arm, ob], True)
    reset()
    V = [auto(), bus(), bus('#c0392b', '#fdf1dc', 'busmkt'), car('taxi', '#f7f7f5', True), car('car', '#1f8f86'), scooter(), tanker(), metro(True), metro(False)] + gates()
    P = pickups()
    if pv:
        x = 0
        for kk, dx in zip(V, (0, 3, 6.5, 9.4, 12, 14, 16.5, 20, 23.5)): o = kk.build(); o.location.x = dx
        preview('/tmp/c_veh.png', (-3, -17, 7), (11, 0, .6), (1500, 620), 40, 20, sun=(50, 0, 20))
        o = bpy.data.objects['auto']; [setattr(q, 'hide_render', q != o) for q in bpy.data.objects if q.type == 'MESH']
        preview('/tmp/c_auto.png', (2.6, -4, 1.9), (0, 0, .85), (560, 560), 45, 20)
        for q in bpy.data.objects: q.hide_render = True
        for i, kk in enumerate(P): o = kk.build(); o.location = ((i % 8) * .8, 0, -(i // 8) * .8)
        preview('/tmp/c_pick.png', (2.8, -7, 1.2), (2.8, 0, -.4), (1120, 420), 50, 20)
        reset(); a, o = cow(); a.animation_data.action = bpy.data.actions['cow_stand']; b_, o2 = dog(); b_.location.x = 1.6; b_.animation_data.action = bpy.data.actions['dog_sit']
        preview('/tmp/c_ani.png', (2.4, -4.2, 1.7), (.6, 0, .75), (760, 560), 45, 20)
    else:
        obs = [q.build() for q in V + P]; bake_ao(obs[:len(V)], samples=20); bake_ao(obs[len(V):], ground=False, dist=.4); export('things.glb', obs)
        animals()
