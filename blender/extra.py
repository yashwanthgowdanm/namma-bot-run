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
    k = base('pc_med', 2011); k.box((.36, .22, .3), (0, 0, 0), St('#f6f7f8', .4), b=.03); k.box((.365, .225, .05), (0, 0, .1), St('#1f9d55', .4), b=.01); k.box((.16, .012, .05), (0, .112, -.02), St('#1f9d55', .4), b=.004); k.box((.05, .012, .16), (0, .112, -.02), St('#1f9d55', .4), b=.004); k.tube([(-.08, 0, .15), (-.07, 0, .2), (.07, 0, .2), (.08, 0, .15)], .013, DRK, 6)
    k = base('pc_flower', 2012); k.lathe([(0, -.15), (.15, -.15), (.2, .06), (.21, .08), (.19, .08), (.14, -.1), (0, -.1)], (0, 0, 0), St('#b98a4a', .9), 22); [k.torus(.19 - i * .012, .01, (0, 0, .07 - i * .055), St('#8f6632', .9), 22, 5) for i in range(4)]
    for i in range(34): a = i * 2.4; r = .175 * math.sqrt((i + .5) / 34); k.sph(.04, (r * cos(a), r * sin(a), .1 + .05 * (1 - r / .18)), St(['#ff8c1a', '#ffd23f', '#fff6e6'][i % 3], .8), 7, (1, 1, .7))
    k = base('pc_violin', 2013); k.loft([(-.36, .1, .055, 0, 0, 2.3), (-.3, .14, .065, 0, 0, 2.3), (-.12, .105, .06, 0, 0, 2.3), (.05, .115, .062, 0, 0, 2.3), (.14, .06, .055, 0, 0, 2.3), (.36, .05, .05, 0, 0, 2.3), (.39, .03, .03, 0, 0, 2.3)], St('#2c1c3a', .5), 22, 4); k.torus(.09, .006, (0, 0, -.2), St('#c9a24a', .3, .8), 22, 5, s=(1.5, .7, 1)); k.box((.05, .02, .04), (0, .07, .02), St('#c9a24a', .3, .8), b=.006); k.tube([(-.05, .06, -.06), (-.05, .11, -.02), (-.05, .11, .05), (-.05, .055, .09)], .011, strap, 6)
    k = base('pc_plant', 2014); k.lathe([(0, -.17), (.1, -.17), (.14, .02), (.155, .02), (.155, .06), (.13, .06), (.12, .03), (0, .03)], (0, 0, 0), St('#b5502c', .8), 22); k.tube([(0, 0, .02), (.01, 0, .16), (0, .01, .3)], .012, St('#6b8f3a', .8), 6); k.leaves((0, 0, .27), (.13, .13, .13), 26, .12, ['#3f9142', '#5fae45', '#2f7a37'], .5, .5)
    k = base('pc_bag', 2015); k.box((.34, .15, .3), (0, 0, 0), St('#1d3a78', .6), b=.05); k.box((.28, .02, .17), (0, .08, -.04), St('#24498f', .6), b=.02); k.box((.13, .015, .09), (0, .095, -.03), St('#7a1f2b', .5), b=.008); k.torus(.02, .005, (0, .105, -.02), St('#e8c24a', .3, .8), 14, 5, (90, 0, 0)); k.tube([(-.07, 0, .14), (-.06, 0, .2), (.06, 0, .2), (.07, 0, .14)], .014, strap, 6)
    k = base('pc_rocket', 2016); k.box((.3, .24, .04), (0, 0, -.17), St('#b98a4a', .8), b=.01); k.lathe([(0, -.14), (.06, -.14), (.075, -.05), (.07, .1), (.04, .2), (0, .26)], (0, 0, 0), WHT_, 22); k.lathe([(.0405, .2), (.041, .2), (0, .262)], (0, 0, .001), St('#e23a2e', .4), 22); k.torus(.074, .008, (0, 0, .02), St('#1f6feb', .4), 22, 5); k.sph(.028, (0, .068, .07), GLOW, 12, (1, .4, 1)); [k.prism([(0, 0), (.09, -.09), (.09, -.13), (0, -.08)], .014, St('#e23a2e', .4), R(0, 0, a) @ T(.055, 0, -.03)) for a in (0, 120, 240)]
    k = base('pc_cell', 2017); k.box((.34, .22, .28), (0, 0, 0), St('#2b8a5a', .4), b=.03); [k.cyl(.035, .06, (s * .1, 0, .16), STL, 14, b=.006) for s in (1, -1)]; [k.box((.05, .014, .12), (-.09 + i * .06, .112, 0), St('#5effa1', e=2.4), b=.005) for i in range(4)]; k.torus(.05, .008, (.1, 0, .155), St('#e23a2e', .4), 14, 5)
    k = base('pc_sweets', 2018); k.box((.36, .26, .1), (0, 0, -.08), St('#c2185b', .5), b=.015); k.box((.37, .27, .05), (0, 0, 0), St('#e0a92a', .4, .3), b=.012); k.box((.375, .04, .16), (0, 0, -.05), St('#f7f1e6', .5), b=.006); k.box((.04, .275, .16), (0, 0, -.05), St('#f7f1e6', .5), b=.006); [k.torus(.05, .014, (s * .055, 0, .045), St('#f7f1e6', .5), 14, 6, (90, 0, s * 30)) for s in (1, -1)]
    GOLD, CREAM = St('#d9a441', .28, .9), St('#f7efdc', .6)
    k = base('pc_cake', 2020); k.box((.34, .3, .02), (0, 0, -.16), WHT_, b=.004)
    for i, (r, h) in enumerate(((.14, .1), (.105, .09), (.07, .07))): z = -.15 + sum((.1, .09, .07)[:i]); k.lathe([(0, z), (r, z), (r, z + h - .012), (r - .012, z + h), (0, z + h)], (0, 0, 0), St(['#f3a6c0', '#fff3e2', '#f3a6c0'][i], .6), 26); [k.sph(.013, (r * cos(a), r * sin(a), z + h - .004), WHT_, 7) for a in np.linspace(0, 2 * pi, 12)[:-1]]
    [(k.cyl(.006, .06, (.032 * cos(a), .032 * sin(a), .14), St(['#1f6feb', '#ffc81f', '#e23a2e'][i], .5), 8), k.sph(.01, (.032 * cos(a), .032 * sin(a), .182), St('#ffb01a', e=3), 8, (1, 1, 1.5))) for i, a in enumerate((0, 2.1, 4.2))]
    k = base('pc_books', 2021); [k.box((.3 - (i % 2) * .03, .2, .052), ((i % 3 - 1) * .008, 0, -.13 + i * .056), St(c, .6), (0, 0, (i % 3 - 1) * 3), b=.006) for i, c in enumerate(('#7a1f2b', '#1d3a78', '#2b6a4a', '#c98a2e', '#5a2a7a'))]; [k.box((.012, .19, .042), (.144 - (i % 2) * .015, 0, -.13 + i * .056), CREAM) for i in range(5)]
    k = base('pc_lamp', 2022); k.lathe([(0, -.2), (.1, -.2), (.105, -.18), (.03, -.15), (.02, -.02), (.035, 0), (.022, .02), (.02, .08), (.09, .1), (.11, .13), (.1, .135), (.02, .12), (.016, .2), (.03, .215), (0, .25)], (0, 0, 0), GOLD, 26); [k.sph(.014, (.1 * cos(a), .1 * sin(a), .155), St('#ffb01a', e=3.4), 8, (1, 1, 1.7)) for a in np.linspace(0, 2 * pi, 6)[:-1]]
    k = base('pc_trophy', 2023); k.box((.16, .16, .07), (0, 0, -.17), St('#3b2a22', .5), b=.01); k.lathe([(0, -.135), (.05, -.135), (.02, -.1), (.018, -.05), (.05, -.02), (.1, .06), (.115, .16), (.105, .16), (.09, .07), (.03, 0), (0, 0)], (0, 0, 0), GOLD, 28); [k.torus(.05, .009, (s * .125, 0, .09), GOLD, 18, 7, (90, 0, 0), s=(.8, 1, 1.2)) for s in (1, -1)]; k.sph(.022, (0, -.112, .1), St('#fff0c4', .2, .9), 10, (1, .3, 1))
    k = base('pc_saree', 2024); [k.box((.34 - i * .004, .24, .04), (0, 0, -.09 + i * .042), St(c, .45), b=.014, seg=3) for i, c in enumerate(('#a3125c', '#0d6b5e', '#a3125c', '#e0a92a'))]; [k.box((.345, .035, .17), (0, s * .1, -.028), GOLD, b=.006) for s in (1, -1)]
    k = base('pc_drum', 2025); k.lathe([(0, -.27), (.095, -.27), (.105, -.26), (.14, -.06), (.135, .02), (.085, .26), (.078, .27), (0, .27)], (0, 0, 0), St('#7a3b1c', .45), 28); [k.lathe([(0, z), (r, z), (r + .004, z + s * .012), (0, z + s * .012)], (0, 0, 0), CREAM, 26) for z, r, s in ((.27, .078, 1), (-.27, .095, -1))]; k.lathe([(0, .283), (.036, .283), (0, .286)], (0, 0, 0), DRK, 20); [k.tube([(.1 * cos(a), .1 * sin(a), -.255), (.146 * cos(a + .09), .146 * sin(a + .09), -.05), (.083 * cos(a + .18), .083 * sin(a + .18), .255)], .0045, CREAM, 4) for a in np.linspace(0, 2 * pi, 17)[:-1]]
    k = base('pc_frame', 2026); k.box((.32, .03, .4), (0, 0, 0), St('#6b4222', .5), b=.012); k.box((.25, .036, .33), (0, .002, 0), CREAM, b=.003); k.box((.2, .04, .27), (0, .003, 0), St('#8a9a86', .6), b=.002); k.lathe([(0, 0), (.045, 0), (0, .004)], (0, .022, .045), St('#b98a62', .7), 18, (-90, 0, 0)); k.lathe([(0, 0), (.078, 0), (0, .004)], (0, .021, -.06), St('#e9e2d0', .7), 18, (-90, 0, 0)); [k.sph(.02, (sx * .16, .012, sz * .2), GOLD, 8, (1, .5, 1)) for sx in (1, -1) for sz in (1, -1)]
    k = base('pc_tiffin', 2027); [(k.lathe([(0, z), (.105, z), (.11, z + .012), (.11, z + .078), (.105, z + .086), (0, z + .086)], (0, 0, 0), St('#c9ced3', .22, .9), 28), k.torus(.111, .005, (0, 0, z + .043), St('#aeb5bb', .3, .9), 28, 5)) for z in (-.18, -.092, -.004)]; k.lathe([(0, .084), (.108, .084), (.07, .105), (0, .11)], (0, 0, 0), St('#c9ced3', .22, .9), 28); k.tube([(-.12, 0, -.16), (-.122, 0, .1), (-.07, 0, .17), (.07, 0, .17), (.122, 0, .1), (.12, 0, -.16)], .009, St('#aeb5bb', .3, .9), 7); k.cyl(.014, .12, (0, 0, .172), St('#7a1f2b', .5), 10, (0, 90, 0))
    k = base('pc_camera', 2028); k.box((.3, .14, .2), (0, 0, -.02), DRK, b=.03, seg=3); k.box((.12, .12, .06), (0, 0, .1), DRK, b=.015); k.lathe([(.075, 0), (.08, .01), (.08, .09), (.07, .1), (.062, .092), (0, .08)], (0, .07, -.02), St('#3a4048', .4, .4), 26, (-90, 0, 0)); k.lathe([(0, 0), (.055, 0), (0, .012)], (0, .152, -.02), St('#7fb8d8', .05, .5), 22, (-90, 0, 0)); k.sph(.012, (.11, 0, .09), St('#e23a2e', .4), 8); k.torus(.082, .004, (0, .11, -.02), ORG, 26, 5, (90, 0, 0))
    k = base('pc_kite', 2029); k.prism([(0, .32), (.24, .04), (0, -.3), (-.24, .04)], .008, St('#ffc81f', .7), R(0, 0, 0)); k.prism([(0, .32), (.24, .04), (0, .04)], .012, St('#e23a2e', .7)); k.prism([(0, -.3), (-.24, .04), (0, .04)], .012, St('#1f6feb', .7)); k.tube([(0, .008, .32), (0, .008, -.3)], .005, St('#b98a4a', .8), 5); k.tube([(-.24, .008, .04), (0, .008, .09), (.24, .008, .04)], .005, St('#b98a4a', .8), 5); k.tube([(0, 0, -.3), (.04, .02, -.38), (-.02, .02, -.46), (.03, .02, -.54)], .005, WHT_, 4); [k.box((.06, .008, .03), (.02 * (-1) ** i, .02, -.38 - i * .08), St(c, .7), (0, 20 * (-1) ** i, 0)) for i, c in enumerate(('#e23a2e', '#1f6feb', '#2b8a5a'))]
    k = base('pc_post', 2030); k.loft([(-.19, .13, .07, 0, 0, 2.6), (-.12, .16, .095, 0, 0, 2.4), (.06, .15, .09, 0, 0, 2.4), (.13, .12, .06, 0, 0, 2.4), (.15, .1, .04, 0, 0, 2.4)], St('#8a7a52', .95), 24, 4); [k.box((.12, .006, .08), (x, .02 + i * .012, .16 + i * .008), CREAM, (0, a, 0), b=.002) for i, (x, a) in enumerate(((-.04, -14), (.03, 9), (0, 24)))]; k.box((.1, .01, .07), (0, .094, -.02), St('#c8281f', .5), b=.004); k.tube([(-.12, 0, .1), (-.14, .02, .2), (.14, .02, .2), (.12, 0, .1)], .01, strap, 6)
    k = base('pc_scope', 2031); k.lathe([(0, -.3), (.05, -.3), (.055, -.28), (.055, .1), (.075, .13), (.075, .3), (.066, .3), (.064, .27), (0, .27)], (0, 0, 0), WHT_, 26); k.lathe([(0, .272), (.06, .272), (0, .28)], (0, 0, 0), St('#5f86b8', .05, .4), 22); [k.torus(.058, .008, (0, 0, z), St('#1d3a78', .4), 24, 6) for z in (-.2, .02)]; k.cyl(.02, .16, (0, .085, -.08), DRK, 14, b=.004); [k.box((.02, .05, .03), (0, .06, z), DRK) for z in (-.13, -.03)]; k.cyl(.028, .05, (0, 0, -.325), DRK, 16, b=.006)
    # the straps that hold any of them on a runner's back
    k = kit('pc_net', 2019); [k.tube([(s * .1, -.16, .24), (s * .11, -.05, .28), (s * .1, .06, .22), (s * .1, .1, -.2), (s * .11, -.06, -.25), (s * .1, -.16, -.2)], .012, strap, 6) for s in (1, -1)]


def festivals():
    """What goes up over the streets on a festival day. Everything that crosses the road stays above 4.9 m."""
    WARM, RIBN = St('#ffc56a', e=5), St('#17140f', .6); MG = [P('#ff8c1a', .85), P('#ffd23f', .85), P('#fff6e6', .85)]; LEAF_ = P('#2f7d32', .6); LEAF2 = P('#4c9a3c', .6)
    sag = lambda t, z, d: z - d * sin(pi * t)
    def wire(k, z, d, n=24, w=6.): k.tube([(-w + 2 * w * i / n, 0, sag(i / n, z, d)) for i in range(n + 1)], .012, RIBN, 4)
    # Dasara: a curtain of warm lamps across the street, like the lit avenues of Mysuru
    k = kit('fl_lamps', 2101); wire(k, 7.1, .7)
    for i in range(37):
        t = i / 36; z = sag(t, 7.05, .7); m = 3 + round(3 * abs(sin(t * pi * 4)))
        for j in range(m): k.sph(.05, (-6 + 12 * t, 0, z - .2 * j), WARM, 6)
    # a lit arch on two posts
    k = kit('fl_arch', 2102)
    for s in (1, -1):
        k.box((.34, .3, 5.3), (s * 5.05, 0, 2.65), St('#7a1f2b', .6), b=.03); k.box((.5, .46, .3), (s * 5.05, 0, .15), St('#d9a441', .4, .7), b=.04); k.lathe([(.26, 0), (.3, .1), (.16, .3), (.06, .52), (0, .6)], (s * 5.05, 0, 5.3), St('#d9a441', .35, .8), 18)
        for j in range(25):
            for q in (-.12, .12): k.sph(.036, (s * 5.05 + q, -.165, .45 + j * .195), St(['#ffc56a', '#ff5a4a', '#ffc56a', '#5affa0'][j % 4], e=5), 6)
    pts = [(-5.05 + 10.1 * i / 40, 5.2 + 1.55 * sin(pi * i / 40) ** .8) for i in range(41)]
    for o, r in ((0, .1), (.55, .07)): k.tube([(x, 0, z + o) for x, z in pts], r, St('#7a1f2b', .6), 8)
    for i, (x, z) in enumerate(pts):
        k.sph(.045, (x, -.11, z), WARM, 6); k.sph(.045, (x, -.08, z + .55), St(['#ff5a4a', '#ffc56a', '#5affa0', '#ffc56a'][i % 4], e=5), 6)
        if i % 2 == 0 and 0 < i < 40: k.box((.03, .03, .5), (x, 0, z + .28), RIBN); k.sph(.036, (x, -.05, z + .28), WARM, 6)
    # the stepped stand of dolls that homes put out for Dasara
    k = kit('fl_dolls', 2103)
    for i in range(5): k.box((1.7, 1.25 - i * .25, .22), (0, .12 * i, .11 + i * .22), P('#b3122f', .8), b=.01); k.box((1.71, .015, .05), (0, -.625 + i * .245, .2 + i * .22), St('#e0a92a', .35, .8))
    pal = ['#ff8c1a', '#0d6b5e', '#ffd23f', '#1d3a78', '#c2185b', '#6a2a8a', '#2f8f3a']
    for i in range(5):
        for j in range(6 - i % 2):
            x = -.7 + j * .28 + (i % 2) * .14; y = -.5 + i * .245; z = .22 + i * .22; c = pal[(i * 3 + j) % 7]
            k.lathe([(0, 0), (.06, 0), (.055, .03), (.035, .1), (.045, .15), (.02, .17), (0, .17)], (x, y, z), P(c, .5), 12); k.sph(.03, (x, y, z + .195), P('#c98a5a', .6), 10); k.lathe([(.032, 0), (.03, .02), (.008, .05), (0, .055)], (x, y, z + .205), St('#e0a92a', .35, .8), 10)
    for s in (1, -1): k.lathe([(0, 0), (.1, 0), (.03, .04), (.02, .5), (.09, .54), (.1, .57), (0, .55)], (s * .98, -.55, 0), St('#d9a441', .28, .9), 16); k.sph(.028, (s * .98, -.55, .62), St('#ffb347', e=6), 8, (1, 1, 1.7))
    # Kannada Rajyotsava: the yellow and red flag on a slanting pole, tied to a lamp post
    k = kit('fl_flag', 2104); d = Vector((0, -.55, .83)); a = Vector((0, 0, 3.0)); k.tube([a, a + d * 1.9], .022, St('#e8e4da', .4, .3), 8); k.cyl(.04, 3.1, (0, 0, 1.55), St('#4a4f57', .5, .4), 10); k.sph(.04, a + d * 1.92, St('#d9a441', .3, .9), 8)
    for h, c in ((0, '#ffd100'), (1, '#e01b22')):   # yellow above, red below
        n = 14; v = []; f = []
        for i in range(n + 1):
            for q in (0, 1): u = i / n; v.append((1.15 * u, -.55 * 1.85 + .1 * sin(u * 7) * u - .0 * q + .12 * (h + q) * .5, 3.0 + .83 * 1.85 - .02 - .37 * (h + q) - .1 * u * u))
        for i in range(n): b = i * 2; f += [(b, b + 1, b + 3, b + 2), (b, b + 2, b + 3, b + 1)]
        k.commit(v, f, P(c, .8))
    # Deepavali: clay lamps along the kerb, and paper sky lanterns over the road
    k = kit('fl_diyas', 2105)
    for i in range(7):
        x = -1.8 + i * .6; k.lathe([(0, 0), (.06, 0), (.11, .05), (.1, .055), (.05, .025), (0, .025)], (x, 0, 0), P('#a8512c', .9), 14, sy=.9); k.lathe([(0, .04), (.085, .04)], (x, 0, 0), St('#c98a2e', .2), 12); k.sph(.024, (x, -.075, .1), St('#ffb347', e=7), 8, (1, 1, 2))
        for q in range(6): b = q * pi / 3; k.sph(.022, (x + .17 * cos(b), .17 * sin(b), .008), MG[q % 2], 6, (1, 1, .5))
    k = kit('fl_lantern', 2106); wire(k, 7.2, .5)
    for i, c in enumerate(('#ff7a2a', '#ffd23f', '#e2347a', '#ffd23f', '#ff7a2a')):
        t = (i + .5) / 5; x = -6 + 12 * t; z = sag(t, 7.2, .5) - .55; k.tube([(x, 0, z + .5), (x, 0, z + .3)], .01, RIBN, 4)
        k.lathe([(.05, -.3), (.24, -.12), (.24, .12), (.05, .3)], (x, 0, z), St(c, .7, e=1.5), 6); [k.tube([(x + .235 * cos(b), .235 * sin(b), z - .12), (x + .235 * cos(b), .235 * sin(b), z + .12)], .012, P('#fff6e6'), 4) for b in [q * pi / 3 for q in range(6)]]
        for q in range(5): b = 2 * pi * q / 5; k.box((.035, .006, .5), (x + .08 * cos(b), .08 * sin(b), z - .55), P(['#fff6e6', c][q % 2], .8), (0, 0, math.degrees(b) + 90))
    # Ugadi: mango leaves and marigolds
    k = kit('fl_mango', 2107); wire(k, 6.3, .55)
    for i in range(49):
        t = i / 48; x = -6 + 12 * t; z = sag(t, 6.3, .55)
        if i % 4 == 0: [k.sph(.075, (x, 0, z - .06 - j * .125), MG[(j + i // 4) % 2], 7) for j in range(5)]
        else: k.loft([(-.44, .008, .006, 0, 0, 2), (-.3, .05, .01, 0, 0, 2), (-.14, .06, .012, 0, 0, 2), (0, .012, .008, 0, 0, 2)], [LEAF_, LEAF2][i % 2], 8, 2, T(x, 0, z) @ R(0, (i % 3 - 1) * 9, (i % 2) * 24 - 12))
    # Sankranti: sugar cane, and a pot tied with turmeric
    k = kit('fl_cane', 2108)
    for i in range(6):
        b = i * pi / 3; x, y = .2 * cos(b), .2 * sin(b); X, Y = -.09 * cos(b), -.09 * sin(b); pts = [(x + (X - x) * j / 8, y + (Y - y) * j / 8, 2.5 * j / 8) for j in range(9)]
        k.tube(pts, .034, P(['#6d3b4e', '#7a4a3a'][i % 2], .5), 8); [k.torus(.036, .008, q, P('#c9b98a', .7), 10, 5) for q in pts[1:-1]]
        for m in range(4): h = b + m * 1.6; k.loft([(0, .012, .006, 0, 0, 2), (.3, .03, .006, .0, 0, 2), (.8, .003, .003, 0, 0, 2)], [LEAF_, LEAF2][m % 2], 6, 2, T(X, Y, 2.42) @ R(0, 0, math.degrees(h)) @ R(0, 38, 0))
    k.lathe([(0, 0), (.13, 0), (.22, .1), (.23, .18), (.15, .3), (.13, .32), (.17, .37), (.15, .37), (.11, .32), (0, .3)], (.62, -.1, 0), P('#b5502c', .8), 22); k.torus(.145, .016, (.62, -.1, .31), P('#ffc21f', .8), 20, 6); k.lathe([(0, .33), (.12, .33), (0, .4)], (.62, -.1, 0), P('#fff6e6', .9), 14)
    # the groundnut fair at Basavanagudi: heaps on sacking under a cloth shade, with a measuring tin
    k = kit('fl_nuts', 2109); g = k.rng; SACK, NUT = P('#b79a68', .95), [P(c, .9) for c in ('#c99a5c', '#b88446', '#d8b078')]
    k.box((1.9, 1.35, .03), (0, 0, .02), SACK, b=.01)
    for cx, cy, r, h in ((-.42, .05, .46, .42), (.5, .08, .4, .34)):
        k.lathe([(0, h * .96), (r * .3, h * .78), (r * .7, h * .32), (r, .0)], (cx, cy, .03), NUT[1], 22)
        for i in range(150): q = math.sqrt((i + .5) / 150); b = i * 2.4; k.sph(.032, (cx + r * q * cos(b), cy + r * q * sin(b), .045 + h * (1 - q) ** .9 * .98), NUT[i % 3], 5, (1.55, 1, .9), (0, 0, g.random() * 180))
    k.lathe([(0, 0), (.09, 0), (.1, .16), (.09, .16), (.08, .02), (0, .02)], (.06, -.5, .04), St('#b9c0c7', .3, .8), 16); k.box((.3, .2, .34), (.8, -.5, .2), P('#f4efe4', .9), b=.05)
    [k.tube([(x, y, 0), (x, y, 2.25 + .15 * (y > 0))], .03, WOOD, 6) for x in (-1.0, 1.0) for y in (-.62, .62)]; [k.box((2.2 / 6 + .004, 1.6, .02), (-1.1 + (i + .5) * 2.2 / 6, 0, 2.36), P(['#e4572e', '#fff6e6'][i % 2], .9), (5.4, 0, 0)) for i in range(6)]
    [k.sph(.055, (-1.05 + 2.1 * i / 16, -.8, 2.26 - .1 * sin(pi * (i % 4) / 4)), MG[i % 2], 6) for i in range(17)]
    # stars for Christmas and New Year, and crescents for Eid
    def star(k, x, z, r, st, y=0): k.prism([(x + (r if i % 2 == 0 else r * .45) * sin(pi * i / 5), z + (r if i % 2 == 0 else r * .45) * cos(pi * i / 5)) for i in range(10)], .1, st, T(0, y, 0))
    k = kit('fl_stars', 2110); wire(k, 7.0, .6)
    for i in range(5): t = (i + .5) / 5; x = -6 + 12 * t; z = sag(t, 7.0, .6) - .62; k.tube([(x, 0, z + .6), (x, 0, z + .36)], .01, RIBN, 4); star(k, x, z, .4, St(['#ff4a3a', '#ffe08a', '#fff2d0', '#ffe08a', '#ff4a3a'][i], .6, e=2.2))
    [k.sph(.045, (-6 + 12 * i / 30, 0, sag(i / 30, 6.95, .6)), St(['#ffe08a', '#ff5a4a', '#5affa0'][i % 3], e=5), 6) for i in range(31)]
    k = kit('fl_moon', 2111); wire(k, 7.0, .6); GRN = St('#5affa0', e=4)
    for i in range(5):
        t = (i + .5) / 5; x = -6 + 12 * t; z = sag(t, 7.0, .6) - .62; k.tube([(x, 0, z + .6), (x, 0, z + (.34 if i % 2 == 0 else .24))], .01, RIBN, 4)
        if i % 2 == 0:
            for q in range(17): b = math.radians(50 + 260 * q / 16); w = .115 * sin(pi * q / 16) ** .7 + .012; k.sph(w, (x + (.36 - w) * cos(b), 0, z + (.36 - w) * sin(b)), St('#fff2c0', .6, e=2.4), 8, (1, .5, 1))
        else: star(k, x, z, .24, St('#fff2c0', .6, e=2.4))
    [k.sph(.045, (-6 + 12 * i / 30, 0, sag(i / 30, 6.95, .6)), [GRN, WARM][i % 2], 6) for i in range(31)]
    # Ganesha festival: young banana plants tied to two posts, with flowers between them
    k = kit('fl_banana', 2112)
    for s in (1, -1):
        k.tube([(s * 4.95, 0, 0), (s * 4.95, 0, 3.2)], [.13, .09], P('#8aa84a', .7), 12); k.box((.1, .1, 5.7), (s * 5.1, 0, 2.85), WOOD, b=.01)
        for m in range(7): h = m * .9 + .3; k.loft([(0, .03, .01, 0, 0, 2), (.4, .2, .012, 0, 0, 2.2), (1.1, .22, .012, 0, 0, 2.2), (1.7, .02, .008, 0, 0, 2)], [LEAF_, LEAF2][m % 2], 10, 2, T(s * 4.95, 0, 3.1) @ R(0, 0, math.degrees(h)) @ R(0, 34 + 8 * (m % 3), 0))
    for q in range(6): [k.sph(.09, (-5.1 + 1.7 * q + 1.7 * i / 10, 0, 5.7 - .4 * sin(pi * i / 10)), MG[(i + q) % 3], 7) for i in range(11)]


ORDER = dict(helpers=helpers, parcels=parcels, festivals=festivals)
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
