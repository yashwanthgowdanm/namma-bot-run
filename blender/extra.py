"""Things added after the first city: Dabba's helpers, parcels to rescue. Exported to extra.glb. python3 blender/extra.py [preview] [set ...] [width]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import city; sys.modules['city'] = city
from city import *
from city import kit, P, K
ORG, WHT_, DRK, RED_ = St('#ff6a13', .35), St('#f4f1ea', .4), St('#23262d', .5, .3), St('#ff2a1a', e=3)
GLOW = St('#7dfcff', e=3); YEL = St('#ffc81f', .45); STL = St('#b9c0c7', .3, .8)


def face(k, x, y, z, s=1., cross=True, st=None):
    """Dabba's own face: two lit eyes in a dark window, and brows when he is up to something."""
    g = st or GLOW; k.box((.5 * s, .03, .24 * s), (x, y, z), DRK, b=.012)
    for i in (1, -1):
        k.box((.075 * s, .02, .11 * s), (x + i * .115 * s, y - .02, z), g, (0, 0, 0), b=.008)
        if cross: k.box((.13 * s, .02, .026 * s), (x + i * .115 * s, y - .024, z + .088 * s), g, (0, i * -22, 0), b=.004)


def letters(k, x, y, z, h, st):   # O T P
    w = h * .62; k.torus(w * .42, h * .085, (x - h * .82, y, z), st, 18, 6, (90, 0, 0), s=(1, 1, 1.15)); k.box((w, .02, h * .17), (x, y, z + h * .4), st, b=.004); k.box((h * .17, .014, h * .95), (x, y + .004, z), st, b=.003)
    k.box((h * .17, .02, h * .95), (x + h * .58, y, z), st, b=.004); k.torus(h * .2, h * .08, (x + h * .8, y, z + h * .22), st, 16, 6, (90, 0, 0))


def helpers():
    # a small drone with a scanning lamp, flying at head height
    k = kit('dabdrone', 2001); k.box((.62, .52, .3), (0, 0, 0), ORG, b=.07); k.box((.5, .42, .08), (0, 0, .17), WHT_, b=.03); face(k, 0, -.265, .02, .92); k.box((.34, .3, .1), (0, 0, -.19), DRK, b=.03); k.lathe([(0, 0), (.1, 0), (.13, -.06), (0, -.05)], (0, -.04, -.23), RED_, 18)
    for x in (1, -1):
        for y in (1, -1):
            k.tube([(x * .24, y * .2, .06), (x * .5, y * .42, .13)], .028, DRK, 6); k.cyl(.05, .1, (x * .52, y * .44, .15), STL, 12); k.torus(.25, .018, (x * .52, y * .44, .2), ORG, 26, 6); k.cyl(.225, .006, (x * .52, y * .44, .2), St('#dfe8ee', .2, .1), 20); k.sph(.025, (x * .52, y * .44, .12), GLOW if y < 0 else RED_, 8)
    k.tube([(0, .1, .2), (0, .12, .42)], .012, STL, 5); k.sph(.035, (0, .12, .43), RED_, 10)
    # his checkpoint: a tall striped barrier to go round, and a low boom to jump
    k = kit('otpgate', 2002)
    for x in (1, -1): k.box((.12, .12, 1.9), (x * .94, 0, .95), DRK, b=.02); k.box((.3, .7, .1), (x * .94, 0, .05), DRK, b=.03); k.sph(.075, (x * .94, 0, 1.96), St('#ffb01a', e=2.6), 12)
    for i, z in enumerate((.42, .78)):
        for j in range(6): k.box((.302, .07, .24), (-.755 + j * .302, 0, z), ORG if (i + j) % 2 else WHT_, b=.008)
    k.box((1.76, .1, .82), (0, 0, 1.38), ORG, b=.05); k.box((1.62, .02, .68), (0, -.055, 1.38), DRK, b=.02); face(k, -.46, -.062, 1.38, 1.25, st=St('#ffc81f', e=2.4)); letters(k, .36, -.075, 1.37, .36, St('#ffc81f', e=2.4)); k.box((1.62, .02, .68), (0, .055, 1.38), WHT_, b=.02)
    k = kit('otpboom', 2003)
    for x in (1, -1): k.box((.2, .26, .86), (x * .98, 0, .43), ORG, b=.03); k.box((.34, .5, .08), (x * .98, 0, .04), DRK, b=.02); k.sph(.06, (x * .98, 0, .91), RED_, 12)
    for j in range(7): k.box((.254, .1, .13), (-.762 + j * .254, 0, .7), RED_ if j % 2 else WHT_, b=.01)
    face(k, 0, -.075, .44, .8); k.box((.5, .06, .3), (0, -.03, .44), ORG, b=.03)
    # a battery that is not a battery: his colours, his eyes, and a tail wire
    k = kit('fakecell', 2004); k.lathe([(0, -.24), (.125, -.24), (.135, -.22), (.135, .17), (.125, .19), (0, .19)], (0, 0, 0), ORG, 26); k.cyl(.136, .09, (0, 0, -.13), DRK, 26, b=.004); k.cyl(.05, .06, (0, 0, .22), STL, 16, b=.008)
    for y, q in ((-1, 0), (1, 180)):
        for i in (1, -1): k.box((.045, .02, .075), (i * .052, y * .132, .055), St('#fff3b0', e=3), (0, 0, 0), b=.006); k.box((.075, .02, .018), (i * .054, y * .137, .115), DRK, (0, i * -22 * -y, 0), b=.004)
    k.tube([(.1, 0, -.2), (.2, 0, -.26), (.22, .02, -.16), (.29, 0, -.2)], .012, DRK, 6); k.sph(.022, (.3, 0, -.2), RED_, 8)


def parcels():
    strap = St('#6b4a2c', .8)
    def base(n, s): k = kit(n, s); return k
    k = base('pc_med', 2011); k.box((.36, .22, .3), (0, 0, 0), St('#f6f7f8', .4), b=.03); k.box((.365, .225, .05), (0, 0, .1), St('#e23a2e', .4), b=.01); k.box((.16, .012, .05), (0, .112, -.02), St('#e23a2e', .4), b=.004); k.box((.05, .012, .16), (0, .112, -.02), St('#e23a2e', .4), b=.004); k.tube([(-.08, 0, .15), (-.07, 0, .2), (.07, 0, .2), (.08, 0, .15)], .013, DRK, 6)
    k = base('pc_flower', 2012); k.lathe([(0, -.15), (.15, -.15), (.2, .06), (.21, .08), (.19, .08), (.14, -.1), (0, -.1)], (0, 0, 0), St('#b98a4a', .9), 22); [k.torus(.19 - i * .012, .01, (0, 0, .07 - i * .055), St('#8f6632', .9), 22, 5) for i in range(4)]
    for i in range(34): a = i * 2.4; r = .175 * math.sqrt((i + .5) / 34); k.sph(.04, (r * cos(a), r * sin(a), .1 + .05 * (1 - r / .18)), St(['#ff8c1a', '#ffd23f', '#fff6e6'][i % 3], .8), 7, (1, 1, .7))
    k = base('pc_violin', 2013); k.loft([(-.36, .1, .055, 0, 0, 2.3), (-.3, .14, .065, 0, 0, 2.3), (-.12, .105, .06, 0, 0, 2.3), (.05, .115, .062, 0, 0, 2.3), (.14, .06, .055, 0, 0, 2.3), (.36, .05, .05, 0, 0, 2.3), (.39, .03, .03, 0, 0, 2.3)], St('#2c1c3a', .5), 22, 4); k.torus(.09, .006, (0, 0, -.2), St('#c9a24a', .3, .8), 22, 5, s=(1.5, .7, 1)); k.box((.05, .02, .04), (0, .07, .02), St('#c9a24a', .3, .8), b=.006); k.tube([(-.05, .06, -.06), (-.05, .11, -.02), (-.05, .11, .05), (-.05, .055, .09)], .011, strap, 6)
    k = base('pc_plant', 2014); k.lathe([(0, -.17), (.1, -.17), (.14, .02), (.155, .02), (.155, .06), (.13, .06), (.12, .03), (0, .03)], (0, 0, 0), St('#b5502c', .8), 22); k.tube([(0, 0, .02), (.01, 0, .16), (0, .01, .3)], .012, St('#6b8f3a', .8), 6); k.leaves((0, 0, .27), (.13, .13, .13), 26, .12, ['#3f9142', '#5fae45', '#2f7a37'], .5, .5)
    k = base('pc_bag', 2015); k.box((.34, .15, .3), (0, 0, 0), St('#1d3a78', .6), b=.05); k.box((.28, .02, .17), (0, .08, -.04), St('#24498f', .6), b=.02); k.box((.13, .015, .09), (0, .095, -.03), St('#7a1f2b', .5), b=.008); k.torus(.02, .005, (0, .105, -.02), St('#e8c24a', .3, .8), 14, 5, (90, 0, 0)); k.tube([(-.07, 0, .14), (-.06, 0, .2), (.06, 0, .2), (.07, 0, .14)], .014, strap, 6)
    k = base('pc_rocket', 2016); k.box((.3, .24, .04), (0, 0, -.17), St('#b98a4a', .8), b=.01); k.lathe([(0, -.14), (.06, -.14), (.075, -.05), (.07, .1), (.04, .2), (0, .26)], (0, 0, 0), WHT_, 22); k.lathe([(.0405, .2), (.041, .2), (0, .262)], (0, 0, .001), St('#e23a2e', .4), 22); k.torus(.074, .008, (0, 0, .02), St('#1f6feb', .4), 22, 5); k.sph(.028, (0, .068, .07), GLOW, 12, (1, .4, 1)); [k.prism([(0, 0), (.09, -.09), (.09, -.13), (0, -.08)], .014, St('#e23a2e', .4), R(0, 0, a) @ T(.055, 0, -.03)) for a in (0, 120, 240)]
    k = base('pc_cell', 2017); k.box((.34, .22, .28), (0, 0, 0), St('#2b8a5a', .4), b=.03); [k.cyl(.035, .06, (s * .1, 0, .16), STL, 14, b=.006) for s in (1, -1)]; [k.box((.05, .014, .12), (-.09 + i * .06, .112, 0), St('#5effa1', e=2.4), b=.005) for i in range(4)]; k.torus(.05, .008, (.1, 0, .155), St('#e23a2e', .4), 14, 5)
    k = base('pc_sweets', 2018); k.box((.36, .26, .1), (0, 0, -.08), St('#c2185b', .5), b=.015); k.box((.37, .27, .05), (0, 0, 0), St('#e0a92a', .4, .3), b=.012); k.box((.375, .04, .16), (0, 0, -.05), St('#f7f1e6', .5), b=.006); k.box((.04, .275, .16), (0, 0, -.05), St('#f7f1e6', .5), b=.006); [k.torus(.05, .014, (s * .055, 0, .045), St('#f7f1e6', .5), 14, 6, (90, 0, s * 30)) for s in (1, -1)]
    # the straps that hold any of them on a runner's back
    k = kit('pc_net', 2019); [k.tube([(s * .1, -.16, .24), (s * .11, -.05, .28), (s * .1, .06, .22), (s * .1, .1, -.2), (s * .11, -.06, -.25), (s * .1, -.16, -.2)], .012, strap, 6) for s in (1, -1)]


ORDER = dict(helpers=helpers, parcels=parcels)
if __name__ == '__main__':
    import time; t0 = time.time(); args = sys.argv[1:]; pv = 'preview' in args; pick = [a for a in args if a in ORDER] or list(ORDER); reset(); K.clear()
    for n in pick: ORDER[n]()
    names = [n for n in K if K[n].f]; obs = [K[n].build(sharp=40) for n in names]; print('models', len(obs), 'tris', sum(sum(len(f) - 2 for f in K[n].f) for n in names))
    if pv:
        x = 0; W = float(next((a for a in args if a.replace('.', '').isdigit()), 6)); mx = 0; y = 0; dep = 0
        for o in obs:
            bb = [Vector(b) for b in o.bound_box]; w = max(b.x for b in bb) - min(b.x for b in bb); dd = max(b.y for b in bb) - min(b.y for b in bb)
            if x + w > W and x > 0: x = 0; y += dep + W * .16; dep = 0
            o.location = (x - min(b.x for b in bb), y - min(b.y for b in bb), -min(b.z for b in bb)); x += w + W * .03; mx = max(mx, x); dep = max(dep, dd)
        preview('/tmp/ex.png', (mx * .5, -mx * .95, mx * .5), (mx * .5, y * .5, mx * .1), (1400, 800), 42, 12, sun=(48, 0, 30))
    else: bake_ao(obs, samples=16, dist=1.2, floor=.4); export('extra.glb', obs)
