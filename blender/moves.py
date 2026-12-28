"""Animation library for the runners. Every clip is authored here as key poses and baked to 30 fps.

A pose is a dict of semantic channels (degrees / metres). For limbs: f = swing forward, o = out,
t = twist, el / kn = flex. Missing channels fall back to the BASE pose."""
from nbk import *
from scipy.interpolate import CubicSpline, PchipInterpolator

BASE = dict(x=0, y=0, z=0, pitch=0, roll=0, yaw=0, hp=0, hr=0, hy=0, sp=0, sr=0, sy=0, cp=0, cr=0, cy=0, np=0, hdp=0, hdr=0, hdy=0,
            eye=1, eyew=1, shL=0, shR=0,
            alf=4, alo=7, alt=0, all=12, ahl=0, arf=4, aro=7, art=0, arl=12, ahr=0,
            llf=0, llo=1, llt=6, lkn=2, lft=0, lto=0, lrf=0, lro=1, lrt=6, rkn=2, rft=0, rto=0)
# short names: al=arm left f/o/t/l(elbow); ll = leg left f/o/t, lkn knee, lft foot, lto toe; lr/r = right

PIVOT = ('jump_flip', 'roll', 'vault', 'fly', 't_front', 't_back', 't_cork', 't_side'); PIV = Vector((0, 0, .95))
MIRROR = {}
for a, b in (('alf', 'arf'), ('alo', 'aro'), ('alt', 'art'), ('all', 'arl'), ('ahl', 'ahr'), ('llf', 'lrf'), ('llo', 'lro'), ('llt', 'lrt'), ('lkn', 'rkn'), ('lft', 'rft'), ('lto', 'rto'), ('shL', 'shR')):
    MIRROR[a] = b; MIRROR[b] = a
NEG = ('x', 'roll', 'yaw', 'hr', 'hy', 'sr', 'sy', 'cr', 'cy', 'hdr', 'hdy')


def mir(p):
    return {MIRROR.get(k, k): (-v if k in NEG else v) for k, v in p.items()}


def pose_rots(p):
    """semantic channels -> {bone: Euler in character space}"""
    e = lambda x=0, y=0, z=0: Euler((rad(x), rad(y), rad(z)), 'XYZ').to_quaternion()
    q = {}
    q['root'] = e(p['pitch'], p['roll'], p['yaw'])
    q['hips'] = e(p['hp'], p['hr'], p['hy'])
    q['spine'] = e(p['sp'], p['sr'], p['sy'])
    q['chest'] = e(p['cp'], p['cr'], p['cy'])
    q['neck'] = e(p['np'] + p['hdp'] * .35, p['hdr'] * .35, p['hdy'] * .35)
    q['head'] = e(p['hdp'] * .65, p['hdr'] * .65, p['hdy'] * .65)
    for s, x, a, l, k in (('L', 1, 'al', 'll', 'l'), ('R', -1, 'ar', 'lr', 'r')):
        q['shoulder.' + s] = e(0, -x * p['sh' + s], 0)
        q['arm.' + s] = e(0, 0, 0) @ Quaternion((1, 0, 0), rad(-p[a + 'f'])) @ Quaternion((0, 1, 0), rad(-x * p[a + 'o'])) @ Quaternion((0, 0, 1), rad(x * p[a + 't']))
        q['fore.' + s] = e(-p[a + 'l'])
        q['hand.' + s] = e(-p['ah' + s.lower()])
        q['thigh.' + s] = Quaternion((1, 0, 0), rad(-p[l + 'f'])) @ Quaternion((0, 1, 0), rad(-x * p[l + 'o'])) @ Quaternion((0, 0, 1), rad(x * p[l + 't']))
        q['shin.' + s] = e(p[k + 'kn'])
        q['foot.' + s] = e(-p[k + 'ft'])
        q['toe.' + s] = e(-p[k + 'to'])
    return q


def sample(keys, n, loop, smooth=True):
    """keys = [(frame, pose)] -> list of n+1 poses."""
    chans = sorted(set().union(*[set(p) for _, p in keys]) | set(BASE))
    t = [f for f, _ in keys]; out = [dict() for _ in range(n + 1)]
    for c in chans:
        v = [p.get(c, BASE.get(c, 0)) for _, p in keys]
        if max(v) - min(v) < 1e-9:
            for o in out: o[c] = v[0]
            continue
        if loop: fn = CubicSpline(t, v[:-1] + [v[0]], bc_type='periodic')
        else: fn = PchipInterpolator(t, v)
        for i in range(n + 1): out[i][c] = float(fn(i))
    return out


def fk_low(arm, rots, rest):
    """Lowest sole height for a pose (forward kinematics on the foot points)."""
    lo = 9
    for s in 'LR':
        M = Matrix.Identity(3); pos = Vector((0, 0, 0)); prev = None
        for b in ('root', 'hips', 'thigh.' + s, 'shin.' + s, 'foot.' + s, 'toe.' + s):
            h = rest[b][0]
            if prev is None: pos = h.copy()
            else: pos = pos + M @ (h - prev)
            prev = h
            M = M @ rots[b].to_matrix()
            pts = {'hips': [(0, .1, .838)], 'foot.' + s: [(0, .088, 0), (0, -.1, 0)], 'toe.' + s: [(0, -.19, .008)]}.get(b, [])
            for q in pts:
                p = Vector((h.x if b != 'hips' else 0, q[1], q[2]))
                lo = min(lo, (pos + M @ (p - h)).z)
    return lo


def write(arm, name, poses, loop, ground):
    """ground: 'cycle' = lowest point of the whole clip touches 0, 'frame' = every frame, None = as authored."""
    act = bpy.data.actions.new(name); act.use_fake_user = True
    arm.animation_data_create(); arm.animation_data.action = act
    rest = {b.name: (b.head_local.copy(), b.matrix_local.to_quaternion()) for b in arm.data.bones}
    R_ = [pose_rots(p) for p in poses]
    lows = [fk_low(arm, r, rest) for r in R_]
    m = min(lows)
    prev = {}
    for i, (p, r) in enumerate(zip(poses, R_)):
        dz = 0
        if ground == 'cycle': dz = -m
        elif ground == 'frame': dz = -lows[i]
        for b, q in r.items():
            pb = arm.pose.bones[b]; rq = rest[b][1]
            lq = rq.inverted() @ q @ rq
            if b in prev and prev[b].dot(lq) < 0: lq = -lq
            prev[b] = lq
            pb.rotation_quaternion = lq
            pb.keyframe_insert('rotation_quaternion', frame=i, group=b)
        pb = arm.pose.bones['root']
        pb.location = rest['root'][1].inverted() @ (Vector((p['x'], p['y'], p['z'] + dz)) + (PIV - r['root'] @ PIV if name in PIVOT else Vector())); pb.keyframe_insert('location', frame=i, group='root')
        for s in 'LR':
            pb = arm.pose.bones['eye.' + s]; pb.scale = (p['eyew'], max(.06, p['eye']), 1); pb.keyframe_insert('scale', frame=i, group='eye.' + s)
    act['loop'] = loop
    return act


def clips(g):
    """name -> (keys, frames, loop, ground)"""
    f = g == 'f'; C = {}
    P = lambda **k: k
    def add(a, *b):
        o = dict(a)
        for x in b: o.update(x)
        return o
    def cycle(half, n):
        """mirror a half cycle into a full loop"""
        ks = [(t * n, p) for t, p in half] + [((t + .5) * n, mir(p)) for t, p in half]
        return ks + [(n, half[0][1])]
    sway, aout, ael = (9, 11, 92) if f else (5, 15, 84)

    # ---- run: contact, down, passing, toe-off/flight
    def run(amp=1., lean=10, n=20, arm=1., up=0., bounce=1.):
        base = P(pitch=lean, cp=2, np=-lean * .5, hdp=-lean * .35)
        A = dict(alo=aout, aro=aout, all=ael, arl=ael)
        half = [
            (0.00, add(base, A, P(z=.035 * bounce, llf=34 * amp, lkn=16, lft=10, lrf=-24 * amp, rkn=58 * amp, rft=-28, rto=0, hr=-2, hy=-sway, sy=sway * .6, cy=sway * 1.3, hdy=-sway * .8, alf=-42 * arm, arf=46 * arm, all=ael - 12, arl=ael + 14))),
            (0.11, add(base, A, P(z=-.035 * bounce, llf=24 * amp, lkn=38, lft=8, lrf=-8 * amp, rkn=98 * amp, rft=-30, hr=-4, hy=-sway * .6, sy=sway * .4, cy=sway * .8, hdy=-sway * .5, alf=-26 * arm, arf=30 * arm, cp=6))),
            (0.24, add(base, A, P(z=-.012 * bounce, llf=-2, lkn=30, lft=12, lrf=34 * amp, rkn=104 * amp, rft=-14, hr=-3, hy=0, alf=4, arf=2))),
            (0.37, add(base, A, P(z=.03 * bounce, llf=-26 * amp, lkn=16, lft=-22, lto=26, lrf=58 * amp + up, rkn=88 * amp, rft=4, hr=0, hy=sway * .7, sy=-sway * .4, cy=-sway * .9, hdy=sway * .5, alf=32 * arm, arf=-28 * arm))),
        ]
        return cycle(half, n), n
    k, n = run(); C['run'] = (k, n, True, 'cycle')
    k, n = run(1.16, 19, 16, 1.18, 8, 1.35); C['sprint'] = (k, n, True, 'cycle')
    k, n = run(.62, 20, 28, .45, 0, .8)
    k = [(t, add(p, P(hdp=16, np=6, cp=12, eye=.45, all=48, arl=48, alo=16, aro=16))) for t, p in k]; C['run_tired'] = (k, n, True, 'cycle')
    k, n = run(1.0, 8, 20)
    C['look_back'] = ([(t, add(p, P(hdy=74, cy=p.get('cy', 0) + 26, sy=16, hdp=-4, eyew=1.12, eye=1.15))) for t, p in k], n, True, 'cycle')

    # ---- jumps
    tuck = P(pitch=8, llf=74, lkn=104, lrf=22, rkn=86, lft=-10, rft=-20, alf=62, arf=-34, alo=24, aro=30, all=62, arl=66, cp=8, hdp=-10)
    C['jump'] = ([(0, P(pitch=12, llf=40, lkn=60, lrf=-20, rkn=44, alf=-40, arf=-30, all=40, arl=40, alo=18, aro=18, z=-.05)),
                  (4, P(pitch=2, llf=58, lkn=70, lrf=-32, rkn=18, rft=-38, alf=120, arf=46, all=28, arl=44, alo=24, aro=26, hdp=-12)),
                  (11, tuck), (19, add(tuck, P(llf=52, lkn=60, lrf=34, rkn=54, alo=52, aro=52, alf=26, arf=18, all=34, arl=34))),
                  (26, P(pitch=8, llf=34, lkn=26, lrf=6, rkn=38, lft=10, alo=40, aro=40, alf=6, arf=6, all=40, arl=40, hdp=6))], 26, False, None)
    fl = lambda r, **q: add(P(pitch=r, llf=96, lkn=122, lrf=96, rkn=122, lft=-20, rft=-20, alf=58, arf=58, all=96, arl=96, alo=6, aro=6, cp=34, sp=18, hdp=22, eye=.7), q)
    C['jump_flip'] = ([(0, P(pitch=10, llf=30, lkn=54, lrf=-10, rkn=44, alf=-46, arf=-46, z=-.05)), (4, P(pitch=-2, llf=8, lkn=14, lrf=-12, rkn=20, lft=-34, rft=-34, alf=165, arf=165, all=14, arl=14, cp=-10)),
                       (8, fl(70)), (13, fl(190)), (18, fl(300, z=.02)), (22, P(pitch=352, llf=52, lkn=52, lrf=36, rkn=46, alo=66, aro=66, alf=20, arf=20)), (26, P(pitch=366, llf=34, lkn=30, lrf=10, rkn=40, alo=42, aro=42, all=36, arl=36))], 26, False, None)
    C['jump_spin'] = ([(0, P(pitch=8, llf=36, lkn=52, lrf=-14, rkn=40, alf=-30, arf=-30, yaw=0, z=-.05)), (4, P(llf=30, lkn=40, lrf=-24, rkn=30, alf=70, arf=70, all=80, arl=80, yaw=20, alo=30, aro=30)),
                       (10, P(yaw=150, llf=18, llo=14, lkn=52, lrf=6, rkn=82, alf=52, arf=52, all=112, arl=112, cp=6, hdy=30)), (16, P(yaw=290, llf=22, llo=26, lkn=30, lrf=18, lro=26, rkn=34, alf=14, arf=14, alo=84, aro=84, all=16, arl=16, hdy=20)),
                       (22, P(yaw=356, llf=34, lkn=34, lrf=8, rkn=40, alo=66, aro=66, all=24, arl=24)), (26, P(yaw=360, llf=34, lkn=28, lrf=6, rkn=40, alo=40, aro=40, all=40, arl=40))], 26, False, None)
    C['vault'] = ([(0, P(pitch=16, llf=42, lkn=60, lrf=-16, rkn=44, alf=60, arf=20, all=20, z=-.04)), (5, P(pitch=30, roll=-14, alf=62, alo=12, all=4, arf=-30, aro=50, llf=-10, llo=30, lkn=40, lrf=60, lro=26, rkn=50)),
                   (12, P(pitch=22, roll=-46, x=.06, alf=36, alo=18, all=4, arf=40, aro=96, arl=18, llf=62, llo=26, lkn=24, lrf=72, lro=34, rkn=20, hdr=24)), (19, P(pitch=4, roll=-14, alf=-10, aro=60, alo=50, llf=60, lkn=40, lrf=40, rkn=44)),
                   (26, P(pitch=10, llf=36, lkn=28, lrf=4, rkn=40, alo=36, aro=36))], 26, False, None)
    C['jump_star'] = ([(0, P(pitch=10, llf=34, lkn=54, lrf=-12, rkn=40, alf=-44, arf=-44, z=-.05)), (5, P(pitch=-6, llf=0, lkn=40, lrf=0, rkn=40, alf=140, arf=140, all=30, arl=30, cp=-8)),
                       (12, P(pitch=-10, llf=62, llo=52, lkn=6, lrf=62, lro=52, rkn=6, lft=-30, rft=-30, alf=66, arf=66, alo=26, aro=26, all=4, arl=4, cp=22, hdp=-6, eye=1.2, eyew=1.15)), (19, P(llf=40, llo=16, lkn=50, lrf=30, lro=16, rkn=56, alo=74, aro=74)),
                       (26, P(pitch=8, llf=34, lkn=28, lrf=6, rkn=40, alo=40, aro=40))], 26, False, None)
    C['fall'] = ([(0, P(pitch=6, llf=44, lkn=50, lrf=8, rkn=56, alo=74, aro=66, alf=16, arf=10, all=26, arl=26)), (6, P(pitch=8, llf=30, lkn=60, lrf=22, rkn=44, alo=58, aro=80, alf=30, arf=-4, all=30, arl=22)), (12, P())], 12, True, None)
    C['fall'][0][2] = (12, C['fall'][0][0][1])
    C['land'] = ([(0, P(pitch=10, llf=36, lkn=30, lrf=4, rkn=40, alo=42, aro=42)), (3, P(pitch=22, llf=62, lkn=88, lft=26, lrf=30, rkn=84, rft=40, alf=-22, arf=26, alo=36, aro=36, all=54, arl=54, cp=10, hdp=-14)), (10, C['run'][0][0][1])], 10, False, 'frame')
    C['roll'] = ([(0, P(pitch=14, llf=36, lkn=40, lrf=10, rkn=50)), (4, add(fl(62), P(z=-.24))), (8, fl(170, z=-.3)), (12, fl(280, z=-.26)), (16, P(pitch=374, llf=84, lkn=112, lrf=40, rkn=100, alf=30, arf=-10, z=-.24)), (20, P(pitch=370, llf=34, lkn=16, lrf=-24, rkn=58))], 20, False, None)
    # ---- slide
    sl = P(pitch=-66, llf=22, lkn=5, lft=6, lrf=52, rkn=128, rft=10, lro=14, alf=-30, alo=44, all=20, arf=30, aro=40, arl=40, cp=24, sp=12, hdp=32, cy=-10)
    C['slide_in'] = ([(0, P(pitch=10, llf=34, lkn=20, lrf=-20, rkn=50)), (3, P(pitch=-22, llf=64, lkn=30, lrf=20, rkn=90, alf=-20, arf=30, alo=30, aro=30, cp=12)), (7, sl)], 7, False, 'frame')
    C['slide'] = ([(0, sl), (5, add(sl, P(alo=52, arf=36, roll=2, hdr=4))), (10, add(sl, P(alo=38, arf=24, roll=-2, hdr=-3))), (15, sl)], 15, True, 'frame')
    C['slide_knee'] = ([(0, P(pitch=-62, llf=-14, lkn=136, lrf=-8, rkn=140, llo=14, lro=14, lft=-34, rft=-34, alo=58, aro=58, alf=-24, arf=-24, all=22, arl=22, cp=14, hdp=34)), (7, P(pitch=-65, llf=-14, lkn=136, lrf=-8, rkn=140, llo=14, lro=14, lft=-34, rft=-34, alo=70, aro=70, alf=-28, arf=-28, all=12, arl=12, cp=10, hdp=36)), (14, P())], 14, True, 'frame')
    C['slide_knee'][0][2] = (14, C['slide_knee'][0][0][1])
    C['slide_out'] = ([(0, sl), (5, P(pitch=8, llf=70, lkn=92, lft=22, lrf=20, rkn=96, rft=20, alf=20, arf=-10, alo=26, aro=26, all=50, arl=50)), (10, C['run'][0][0][1])], 10, False, 'frame')
    # ---- lane change (additive-looking full pose)
    k, n = run()
    C['strafe_L'] = ([(t, add(p, P(roll=-15, hdr=9, yaw=16, cy=p.get('cy', 0) - 6, llo=8, alo=26, aro=30))) for t, p in k], n, True, 'cycle')
    C['strafe_R'] = ([(t, add(p, P(roll=15, hdr=-9, yaw=-16, cy=p.get('cy', 0) + 6, lro=8, alo=30, aro=26))) for t, p in k], n, True, 'cycle')
    # ---- wall run (wall on the left / right), body is rolled by the game
    k, n = run(1.1, 14, 16, .8, 6)
    C['wallrun_L'] = ([(t, add(p, P(alf=78, alo=46, all=26, ahl=-30, aro=44, hdr=16, hdy=-12))) for t, p in k], n, True, 'cycle')
    C['wallrun_R'] = ([(t, mir(add(mir(p), P(alf=78, alo=46, all=26, ahl=-30, aro=44, hdr=16, hdy=-12)))) for t, p in k], n, True, 'cycle')
    # ---- rail grind (side-on, skateboard stance)
    gr = P(yaw=62, pitch=0, llf=38, llo=24, lkn=62, lft=24, lrf=30, lro=26, rkn=52, rft=22, alo=84, aro=74, alf=8, arf=-8, all=18, arl=30, hdy=-56, cp=14, cy=-14, z=0)
    C['grind'] = ([(0, gr), (6, add(gr, P(alo=66, aro=92, hr=5, cr=-7, lkn=70, rkn=60, llf=44, lrf=36))), (12, add(gr, P(alo=96, aro=62, hr=-4, cr=6))), (18, add(gr, P(alo=74, aro=84, hr=3, cr=-3, lkn=66))), (24, gr)], 24, True, 'frame')
    # ---- stumble, dodge, crash
    C['stumble'] = ([(0, C['run'][0][0][1]), (4, P(pitch=36, llf=62, lkn=30, lrf=-34, rkn=30, alf=96, arf=80, alo=36, aro=44, all=20, arl=20, hdp=-22, eye=1.35, eyew=1.2)),
                     (9, P(pitch=42, llf=-20, lkn=60, lrf=70, rkn=60, alf=-50, arf=70, alo=60, aro=50, all=30, arl=26, cr=14, hdp=-26, eye=1.35, eyew=1.2)), (14, P(pitch=30, llf=66, lkn=50, lrf=-24, rkn=52, alf=60, arf=-40, alo=70, aro=48, cr=-12, hdp=-14, eye=.4)),
                     (20, mir(C['run'][0][0][1]))], 20, False, 'cycle')
    C['crash'] = ([(0, P(pitch=14, llf=34, lkn=16, lrf=-24, rkn=50, alf=30, arf=-30)), (3, P(pitch=-12, llf=26, lkn=30, lrf=10, rkn=44, alf=104, arf=100, alo=30, aro=34, all=70, arl=70, hdp=-24, cp=-10, eye=1.5, eyew=1.25, z=.05)),
                   (9, P(pitch=-48, llf=60, lkn=40, lrf=44, rkn=56, alf=70, arf=64, alo=60, aro=60, hdp=20, z=-.05, y=.15, eye=.2)), (15, P(pitch=-56, llf=50, lkn=40, lrf=60, rkn=60, alf=-50, arf=-50, alo=30, aro=30, all=20, arl=20, hdp=34, cp=16, y=.3, eye=.1)),
                   (20, P(pitch=-22, llf=66, lkn=8, llo=14, lrf=84, lro=16, rkn=66, alf=-40, arf=-44, alo=28, aro=28, all=16, arl=16, hdp=14, cp=8, y=.34, eye=.5)), (30, P(pitch=-20, llf=68, lkn=8, llo=14, lrf=84, lro=16, rkn=66, alf=-38, arf=-44, alo=28, aro=28, all=16, arl=16, hdp=6, hdr=10, cp=8, y=.34, eye=1))], 30, False, 'frame')
    sit = P(pitch=-20, llf=68, lkn=8, llo=14, lrf=84, lro=16, rkn=66, alf=-38, arf=-44, alo=28, aro=28, all=16, arl=16, hdp=6, hdr=10, cp=8, y=.34)
    C['sit_dizzy'] = ([(0, sit), (12, add(sit, P(hdr=-14, hdp=12, cr=5, eye=.35))), (24, add(sit, P(hdr=14, hdp=-2, cr=-5, eye=.8))), (36, sit)], 36, True, 'frame')
    # sitting up with a dosa plate, delighted
    ea = P(pitch=-6, llf=80, lkn=8, llo=14, llt=10, lft=10, lrf=112, lro=10, lrt=6, rkn=60, alf=46, alo=10, all=62, ahl=10, arf=44, aro=12, arl=70, hdp=14, y=.2)
    C['eat'] = ([(0, ea), (8, add(ea, P(arf=66, arl=126, hdp=2, eye=1.2))), (13, add(ea, P(arf=64, arl=124, hdp=4, eye=.25))), (22, add(ea, P(arf=40, arl=72, hdr=10, eye=.25, eyew=1.2))), (30, add(ea, P(arf=44, arl=70, hdr=-10, eye=.25, eyew=1.2))), (40, ea)], 40, True, 'frame')
    # refuses the food politely, then holds the plate out to share it
    sg = P(llf=6, lkn=10, lrf=2, rkn=6, llo=5, lro=6, alf=34, arf=34, alo=30, aro=30, all=96, arl=96, alt=-46, art=-46, shL=10, shR=10, hdr=12, eye=.7)
    C['shrug'] = ([(0, P(llo=5, lro=6, alo=10, aro=10, all=20, arl=20)), (7, sg), (16, add(sg, P(hdr=-10, shL=13, shR=13))), (25, add(sg, P(hdr=8))), (34, P(llo=5, lro=6, alo=10, aro=10, all=20, arl=20))], 34, False, 'frame')
    of = P(pitch=6, llf=88, lkn=96, lft=8, llo=8, lrf=2, rkn=96, rft=-52, rto=40, lro=6, alf=62, alo=2, all=22, ahl=20, arf=60, aro=4, arl=26, ahr=16, cp=12, sp=6, hdp=12, eye=1.05)
    C['offer'] = ([(0, of), (15, add(of, P(cp=15, hdr=7, eye=.35, eyew=1.15))), (30, add(of, P(cp=11, hdr=-6, alf=66, arf=64))), (45, of)], 45, True, 'frame')
    # sharp corners. Pivot: the outside foot plants, hips whip round, push off. Skid: low slide on the outside leg, inside hand near the road.
    r0 = C['run'][0]; k0 = r0[0][1]
    tl = [(0, k0), (2, P(pitch=14, roll=-26, yaw=-18, lrf=30, lro=36, rkn=26, rft=16, llf=36, lkn=96, llo=4, alf=-56, alo=34, all=74, arf=72, aro=44, arl=70, cy=-26, sy=-14, hdy=38, hdr=18, cp=10)),
          (5, P(pitch=20, roll=-34, yaw=12, lrf=2, lro=42, rkn=14, rft=-6, llf=66, lkn=92, llo=12, alf=-24, alo=58, all=48, arf=40, aro=62, arl=64, cy=26, sy=14, hdy=22, hdr=24, cp=12)),
          (8, P(pitch=18, roll=-18, yaw=6, lrf=-34, lro=20, rkn=22, rft=-34, rto=28, llf=62, lkn=66, llo=6, alf=-46, alo=24, all=84, arf=56, aro=22, arl=84, cy=14, hdy=8, hdr=10, cp=8)), (12, r0[4][1])]
    C['turn_L'] = (tl, 12, False, 'frame'); C['turn_R'] = ([(t, mir(p)) for t, p in tl], 12, False, 'frame')
    sk = [(0, k0), (3, P(pitch=8, roll=-36, yaw=-26, lrf=34, lro=48, rkn=8, rft=20, llf=70, lkn=118, llo=8, alf=20, alo=44, all=8, arf=-30, aro=88, arl=26, cy=-14, cr=-10, hdy=44, hdr=26, cp=20, sp=8)),
          (8, P(pitch=12, roll=-40, yaw=6, lrf=16, lro=54, rkn=6, rft=6, llf=74, lkn=122, llo=12, alf=12, alo=50, all=6, arf=-20, aro=96, arl=18, cy=10, cr=-12, hdy=26, hdr=28, cp=22, sp=8)),
          (12, P(pitch=24, roll=-16, yaw=4, lrf=-30, lro=22, rkn=30, rft=-30, rto=24, llf=70, lkn=84, llo=6, alf=-40, alo=30, all=70, arf=52, aro=30, arl=80, cy=8, hdy=8, hdr=10, cp=14)), (16, r0[4][1])]
    C['skid_L'] = (sk, 16, False, 'frame'); C['skid_R'] = ([(t, mir(p)) for t, p in sk], 16, False, 'frame')
    # ---- vehicle and flight
    st = P(llf=84, lkn=84, llo=10, lrf=84, lro=10, rkn=84, alf=52, alo=6, all=34, arf=52, aro=6, arl=34, cp=6, hdp=-4)
    C['drive'] = ([(0, st), (8, add(st, P(alf=60, arf=44, cr=5, hdr=-5))), (16, add(st, P(alf=44, arf=60, cr=-5, hdr=5))), (24, st)], 24, True, None)
    fy = P(pitch=62, llf=-8, lkn=24, lft=-40, lrf=-14, rkn=38, rft=-40, alf=-24, arf=-24, alo=42, aro=42, all=16, arl=16, np=-20, hdp=-32, cp=-8)
    C['fly'] = ([(0, fy), (10, add(fy, P(roll=9, llf=0, lkn=36, lrf=-20, rkn=22, alo=54, aro=34, hdr=-6))), (20, add(fy, P(pitch=58, alo=40, aro=50))), (30, add(fy, P(roll=-9, llf=-16, lkn=18, lrf=0, rkn=40, alo=34, aro=54, hdr=6))), (40, fy)], 40, True, None)
    # ---- showroom and menu
    hipx = .02 if f else .008
    idl = P(x=hipx, hr=-4 if f else -1.5, sr=3 if f else 1, llo=3 if f else 6, lro=5 if f else 7, llf=3, lkn=6, lrf=-2, rkn=3, alo=9, aro=11 if f else 13, all=16, arl=20 if f else 24, alf=2, arf=4)
    C['idle'] = ([(0, idl), (22, add(idl, P(cp=2.5, shL=2, shR=2, hdy=8, alo=11, aro=13))), (44, add(idl, P(x=-hipx, hr=4 if f else 1.5, sr=-3 if f else -1, hdy=-6, hdr=3, lkn=3, rkn=6))), (52, add(idl, P(x=-hipx, hr=4 if f else 1.5, sr=-3 if f else -1, eye=1))), (54, add(idl, P(x=-hipx, hr=4 if f else 1.5, sr=-3 if f else -1, eye=.06))), (56, add(idl, P(x=-hipx * .8, hr=3 if f else 1.2, sr=-2, eye=1))), (72, add(idl, P(cp=2, shL=2, shR=2))), (90, idl)], 90, True, 'frame')
    wv = add(idl, P(arf=26, aro=112, arl=62, art=-20, hdr=-6))
    C['wave'] = ([(0, idl), (8, wv), (14, add(wv, P(aro=122, arl=28, eye=.3, eyew=1.15))), (20, add(wv, P(aro=110, arl=74, eye=.3, eyew=1.15))), (26, add(wv, P(aro=122, arl=28))), (32, add(wv, P(aro=110, arl=72))), (42, idl)], 42, False, 'frame')
    nm = P(alf=46, alo=-14, all=104, alt=-34, arf=46, aro=-14, arl=104, art=-34, ahl=-34, ahr=-34, llo=2, lro=2)
    C['namaste'] = ([(0, idl), (10, nm), (20, add(nm, P(cp=12, sp=8, hdp=18, eye=.1))), (28, add(nm, P(cp=12, sp=8, hdp=18, eye=.1))), (38, nm), (48, idl)], 48, False, 'frame')
    # dance: tapanguchi-flavoured street steps
    dn = []
    bt = [P(llf=30, lkn=54, lft=22, lrf=16, rkn=34, rft=16, llo=16, lro=16, alf=120, alo=26, all=70, arf=20, aro=48, arl=96, hr=10, cr=-8, hdr=10, eye=.35, eyew=1.15),
          P(llf=66, lkn=88, lrf=8, rkn=22, rft=12, llo=22, lro=12, alf=150, alo=22, all=36, arf=40, aro=56, arl=80, hr=-8, cr=8, hdr=-8, z=.0, eye=.35, eyew=1.15)]
    for i in range(4):
        a, b_ = bt if i % 2 == 0 else (mir(bt[0]), mir(bt[1]))
        yw = [0, 18, 0, -18][i]
        dn += [(i * 14, add(a, P(yaw=yw))), (i * 14 + 7, add(b_, P(yaw=yw)))]
    C['dance'] = (dn + [(56, dn[0][1])], 56, True, 'frame')
    # spin with raised hands
    C['dance_spin'] = ([(0, idl), (6, P(llf=30, lkn=50, lft=20, lrf=30, rkn=50, rft=20, yaw=-30, alf=30, arf=30, alo=60, aro=60)), (18, P(yaw=150, alf=160, arf=160, alo=24, aro=24, all=50, arl=50, llf=30, lkn=70, lrf=0, rkn=4, eye=.2)), (30, P(yaw=350, alf=150, arf=150, alo=40, aro=40, all=20, arl=20, llf=10, lkn=20)), (40, add(idl, P(yaw=360)))], 40, False, 'frame')
    # intro: startled by a horn, turn, go
    C['startle'] = ([(0, idl), (4, P(z=.09, alf=70, arf=70, alo=58, aro=58, all=80, arl=80, llf=20, lkn=34, lrf=10, rkn=40, hdp=-14, eye=1.5, eyew=1.3)), (9, P(llf=26, lkn=46, lft=20, lrf=22, rkn=44, rft=22, alf=50, arf=50, alo=40, aro=40, all=90, arl=90, eye=1.4, eyew=1.25, cp=8)),
                     (18, P(llf=16, lkn=30, lft=14, lrf=16, rkn=30, rft=14, cy=38, hdy=64, alf=30, arf=30, alo=30, aro=30, all=90, arl=90, eye=1.4, eyew=1.25)), (26, P(llf=16, lkn=30, lft=14, lrf=16, rkn=30, rft=14, cy=38, hdy=64, eye=1.4, eyew=1.25, alf=30, arf=30, alo=30, aro=30, all=90, arl=90)), (34, C['run'][0][0][1])], 34, False, 'cycle')
    # running round a bend: the same stride, banked, with eyes and chest already on the new road
    k, n = run(1.04, 13, 20, 1.05)
    cv = [(t, add(p, P(roll=-9, hr=p.get('hr', 0) - 3, cy=p.get('cy', 0) + 13, sy=p.get('sy', 0) + 9, hdy=p.get('hdy', 0) + 30, hdr=8, alo=p.get('alo', 9) + 14, aro=p.get('aro', 9) + 4, llo=4, lro=7))) for t, p in k]
    C['curve_L'] = (cv, n, True, 'cycle')
    k, n = run(1.04, 13, 20, 1.05); C['curve_R'] = ([(t, mir(add(mir(p), P(roll=-9, hr=mir(p).get('hr', 0) - 3, cy=mir(p).get('cy', 0) + 13, sy=mir(p).get('sy', 0) + 9, hdy=mir(p).get('hdy', 0) + 30, hdr=8, alo=mir(p).get('alo', 9) + 14, aro=mir(p).get('aro', 9) + 4, llo=4, lro=7)))) for t, p in k], n, True, 'cycle')
    # after the run: an easy walk, a hearty push, and a jump with a fist in the air
    def stroll(n, extra, arms):
        half = [(0.00, add(extra, P(llf=24, lkn=6, lft=10, lrf=-20, rkn=16, rft=-16, rto=14, hy=-6, z=-.01, alf=-20 * arms, arf=22 * arms))), (0.12, add(extra, P(llf=16, lkn=16, lrf=-10, rkn=44, rft=-20, hr=-3, z=-.02, alf=-12 * arms, arf=14 * arms))), (0.25, add(extra, P(llf=0, lkn=6, lrf=16, rkn=52, rft=-4, hr=-3, z=.0, alf=0, arf=0))), (0.38, add(extra, P(llf=-12, lkn=6, lft=-8, lrf=30, rkn=28, rft=6, hy=4, z=.0, alf=14 * arms, arf=-12 * arms)))]
        return cycle(half, n), n
    k, n = stroll(30, P(cp=2, alo=8, aro=8, all=22, arl=22), 1); C['walk'] = (k, n, True, 'frame')
    k, n = stroll(34, P(pitch=24, cp=8, sp=4, np=-8, hdp=-14), 0); C['push'] = ([(t, add(p, P(alf=74, arf=74, alo=4, aro=4, all=24, arl=24, ahl=-46, ahr=-46, shL=6, shR=6))) for t, p in k], n, True, 'frame')
    vy = P(alf=20, alo=20, all=96, arf=172, aro=12, arl=16, llf=52, lkn=96, lft=-14, lrf=-6, rkn=12, rft=-34, pitch=-6, cp=-8, hdp=-14, eye=.35, eyew=1.18)
    # the opening film and the OTP standoffs: tiptoe away, and a firm shake of the head
    sn = P(pitch=10, cp=14, sp=6, hdp=-10, alf=34, arf=34, alo=22, aro=22, all=104, arl=104, ahl=30, ahr=30, shL=9, shR=9, eyew=1.15, eye=1.15)
    hs = [(0.00, add(sn, P(llf=30, lkn=34, lft=-24, lto=20, lrf=-10, rkn=34, rft=-26, rto=30, z=.03, hdy=0))), (0.12, add(sn, P(llf=22, lkn=36, lft=-16, lto=24, lrf=4, rkn=70, rft=-20, z=.0, hdy=24))), (0.25, add(sn, P(llf=6, lkn=22, lft=-20, lto=28, lrf=44, rkn=92, rft=-24, z=.05, hdy=52))), (0.38, add(sn, P(llf=-4, lkn=18, lft=-26, lto=32, lrf=50, rkn=62, rft=-26, z=.05, hdy=24)))]
    C['sneak'] = (cycle(hs, 40), 40, True, 'frame')
    np_ = add(idl, P(alf=40, arf=40, alo=16, aro=16, all=74, arl=74, ahl=-24, ahr=-24, shL=5, shR=5))
    C['nope'] = ([(0, idl), (6, add(np_, P(hdy=30, eye=.8))), (12, add(np_, P(hdy=-32, eye=.8))), (18, add(np_, P(hdy=30, eye=.8))), (24, add(np_, P(hdy=-26, eye=.9))), (32, idl)], 32, False, 'frame')
    C['victory'] = ([(0, idl), (7, P(z=-.0, pitch=16, llf=46, lkn=78, lft=26, lrf=42, rkn=76, rft=28, alf=-34, arf=-34, alo=20, aro=20, all=36, arl=110, cp=14, hdp=-6)), (12, add(vy, P(z=.22))), (17, add(vy, P(z=.36, arl=4))), (22, add(vy, P(z=.2, llf=34, lkn=60))), (27, P(pitch=12, llf=48, lkn=80, lft=26, lrf=44, rkn=78, rft=28, arf=120, aro=14, arl=100, alf=10, all=80, cp=10, eye=.35, eyew=1.18)),
                     (34, add(idl, P(arf=158, aro=10, arl=30, alf=14, all=92, cp=-6, hdp=-8, eye=.35, eyew=1.18))), (40, add(idl, P(arf=96, aro=16, arl=126, alf=14, all=92, cp=4, eye=.4, eyew=1.15))), (46, add(idl, P(arf=164, aro=10, arl=18, alf=14, all=92, cp=-7, hdp=-8, eye=.35, eyew=1.18))), (62, idl)], 62, False, None)
    # tricks in the air: a short, complete turn that starts and ends in the shape of a jump
    ja = P(pitch=8, llf=58, lkn=76, lft=-10, lrf=10, rkn=48, rft=-24, alf=36, arf=36, alo=34, aro=34, all=40, arl=40); tk = P(llf=104, lkn=120, lrf=104, rkn=120, alf=62, arf=62, alo=10, aro=10, all=70, arl=70, cp=22, sp=16, hdp=20, eye=.4, eyew=1.15)
    C['t_front'] = ([(0, ja), (3, add(tk, P(pitch=70))), (6, add(tk, P(pitch=190))), (9, add(tk, P(pitch=300))), (12, add(ja, P(pitch=368)))], 12, False, None)
    lo_ = P(llf=20, lkn=40, lrf=-14, rkn=30, alf=150, arf=150, alo=20, aro=20, all=10, arl=10, cp=-24, sp=-14, hdp=-24, eye=.4, eyew=1.15)
    C['t_back'] = ([(0, ja), (3, add(lo_, P(pitch=-60))), (6, add(lo_, P(pitch=-175, lkn=70, rkn=60))), (9, add(lo_, P(pitch=-290, lkn=60))), (12, add(ja, P(pitch=-352)))], 12, False, None)
    C['t_side'] = ([(0, ja), (3, P(roll=80, alo=120, aro=120, all=6, arl=6, llo=30, lro=30, llf=10, lrf=10)), (6, P(roll=185, alo=130, aro=130, all=4, arl=4, llo=38, lro=38)), (9, P(roll=290, alo=120, aro=120, all=6, arl=6, llo=30, lro=30, llf=10, lrf=10)), (12, add(ja, P(roll=360)))], 12, False, None)
    C['t_cork'] = ([(0, ja), (3, P(pitch=40, yaw=110, roll=30, alf=50, arf=50, alo=0, aro=0, all=110, arl=110, llf=30, lkn=40, lrf=10, rkn=30)), (6, P(pitch=70, yaw=260, roll=0, alf=50, arf=50, alo=0, aro=0, all=110, arl=110, llf=10, lkn=20, lrf=0, rkn=20)), (9, P(pitch=40, yaw=430, roll=-20, alo=60, aro=60, all=40, arl=40, llf=30, lkn=50, lrf=10, rkn=40)), (12, add(ja, P(yaw=540 + 180)))], 12, False, None)
    C['t_grab'] = ([(0, ja), (4, P(pitch=-6, llf=112, lkn=60, llo=34, lrf=112, rkn=60, lro=34, alf=58, alo=20, all=8, arf=120, aro=60, arl=12, cp=26, sp=10, hdp=-16, eye=.4, eyew=1.15)), (8, P(pitch=-10, llf=116, lkn=40, llo=40, lrf=116, rkn=40, lro=40, alf=62, alo=24, all=6, arf=150, aro=50, arl=8, cp=28, sp=10, hdp=-18, eye=.4, eyew=1.15)), (12, ja)], 12, False, None)
    # winning poses, unlocked one by one; each starts and ends in the resting stance
    up_ = P(eye=.35, eyew=1.18)
    cr_ = P(pitch=14, llf=44, lkn=76, lft=24, lrf=44, rkn=76, rft=24, alf=-34, arf=-34, alo=20, aro=20, all=30, arl=30, cp=12)
    sj = add(up_, P(alo=138, aro=138, all=10, arl=10, llo=34, lro=34, lkn=8, rkn=8, lft=-20, rft=-20, cp=-10, hdp=-12))
    C['p_star'] = ([(0, idl), (7, cr_), (12, add(sj, P(z=.24))), (17, add(sj, P(z=.38))), (22, add(sj, P(z=.2))), (27, add(cr_, P(alf=20, arf=20, alo=70, aro=70))), (36, add(idl, up_, P(alo=140, aro=140, all=14, arl=14, cp=-8, hdp=-8))), (52, add(idl, up_, P(alo=146, aro=146, all=8, arl=8, cp=-8, hdp=-10, hr=4))), (66, idl)], 66, False, 'frame')
    sa = P(llo=1, lro=1, llt=10, lrt=10, cp=-7, hdp=-3, shR=3, alf=0, alo=5, all=6, arf=58, aro=70, arl=128, art=22, ahr=0)
    C['p_salute'] = ([(0, idl), (7, add(idl, P(arf=20, aro=60, arl=60))), (12, sa), (15, add(sa, P(aro=70))), (44, sa), (52, add(sa, P(arf=14, aro=20, arl=20))), (62, idl)], 62, False, 'frame')
    sx = P(llo=4, lro=4, alf=174, arf=174, alo=9, aro=9, all=5, arl=5, shL=8, shR=8, cp=-5, hdp=-10, eye=.6, eyew=1.12)
    C['p_six'] = ([(0, idl), (8, add(idl, P(alf=50, arf=50, all=70, arl=70, cp=8, hdp=8))), (16, sx), (20, add(sx, P(alf=170, arf=170))), (34, add(sx, P(hdy=16))), (48, add(sx, P(hdy=-16))), (64, idl)], 64, False, 'frame')
    st_ = P(llo=12, lro=12, llt=16, lrt=16, lkn=6, rkn=6, alf=88, arf=88, alo=80, aro=80, all=86, arl=86, ahl=16, ahr=16, shL=5, shR=5, cp=-6, eye=.5, eyew=1.15)
    C['p_strong'] = ([(0, idl), (8, add(st_, P(all=30, arl=30))), (15, st_), (22, add(st_, P(all=98, arl=98, cy=16, hdy=30, cr=4))), (32, add(st_, P(all=82, arl=82))), (40, add(st_, P(all=98, arl=98, cy=-16, hdy=-30, cr=-4))), (52, st_), (66, idl)], 66, False, 'frame')
    bw = P(hp=26, sp=22, cp=14, hdp=10, llf=30, lrf=22, llo=3, lro=5, lkn=6, rkn=10, arf=32, aro=-4, arl=92, art=58, alf=-34, alo=34, all=14, eye=.08)
    C['p_bow'] = ([(0, idl), (8, add(idl, P(alf=60, alo=70, all=20, arf=60, aro=70, arl=20, cp=-4))), (22, bw), (36, bw), (50, add(idl, up_, P(cp=-4))), (62, idl)], 62, False, 'frame')
    ac = P(llo=9, lro=9, llt=14, lrt=14, hr=3, sr=-2, alf=30, alo=8, all=96, alt=-66, arf=44, aro=10, arl=96, art=-62, cp=-5, hdr=5, hdy=12, hdp=-4, eye=.55, eyew=1.1)
    C['p_cross'] = ([(0, idl), (6, P(yaw=-26, llf=24, lkn=42, lft=18, lrf=24, rkn=42, rft=18, alo=46, aro=46)), (17, P(yaw=170, alo=60, aro=60, all=30, arl=30, llf=20, lkn=56, lrf=0, rkn=6)), (28, add(ac, P(yaw=352))), (34, add(ac, P(yaw=360))), (56, add(ac, P(yaw=360, hdy=-14, hdr=-4))), (70, add(idl, P(yaw=360)))], 70, False, 'frame')
    hl = P(pitch=26, llf=108, lkn=96, llo=12, lft=0, lrf=18, lro=10, rkn=84, rft=-18, rto=44, sp=14, cp=10, arf=62, aro=8, arl=6, alf=-62, alo=46, all=10, hdp=18, eye=.3)
    C['p_hero'] = ([(0, idl), (6, cr_), (12, P(z=.34, llf=60, lkn=80, lrf=20, rkn=70, alo=110, aro=110, all=20, arl=20)), (18, hl), (21, add(hl, P(pitch=30))), (32, hl), (42, add(hl, P(hdp=-34, eye=.7))), (54, add(hl, P(hdp=-34, eye=.7))), (68, add(idl, up_, P(cp=-6, alo=20, aro=20))), (78, idl)], 78, False, 'frame')
    C['pickup'] = ([(0, C['run'][0][0][1]), (5, add(C['run'][0][1][1], P(arf=120, all=40, arl=30, eye=.3))), (10, C['run'][0][4][1])], 10, False, 'cycle')
    return C


def build_all(arm, g, only=None):
    acts = []
    for name, (keys, n, loop, gr) in clips(g).items():
        if only and name not in only: continue
        acts.append(write(arm, name, sample(keys, n, loop), loop, gr))
    return acts
