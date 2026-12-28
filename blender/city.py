"""Bengaluru kit: buildings, landmarks, trees, stalls, street furniture and obstacles.
Buildings: origin at front-centre on the pavement, facing -Y, body behind (+Y)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbk import *
from cast import SG, sign, BLK, CHR, GLS, RIM, RUB, HEAD, TAIL, AMB, wheel
K = {}
def kit(n, seed=1):
    k = Kit(n, seed); k.auto = dress(n); K[n] = k; return k
LAMP, WARM = St('#ffd9a0', e=5, night=True), St('#ffb35c', e=2.4, night=True)
CONC, CONC2, STEEL, WOOD, WOOD2 = St('#b9b4aa', .85), St('#98948c', .9), St('#6d747d', .4, .7), St('#7a4a26', .7), St('#a87443', .7)
def P(c, r=.72, **q): return St(c, r, **q)


# ------------------------------------------------------------ facade parts
def window(k, x, z, w, h, y=0, fr='#ffffff', tint='#24323c', sill=True, bars=False, shut=None, mull=1, hood=None, arch=False, deep=-.015):
    f = P(fr, .55); t = .07
    st = St(tint, mat='window'); v = [(x - w / 2, y + deep, z - h / 2), (x + w / 2, y + deep, z - h / 2), (x + w / 2, y + deep, z + h / 2), (x - w / 2, y + deep, z + h / 2)]
    k.commit(v, [(0, 1, 2, 3)], st, uvs=[[(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)]])
    for sx in (-1, 1): k.box((t, .16, h + t), (x + sx * w / 2, y + .02, z), f, b=.012)
    k.box((w + t * 2, .18, t), (x, y + .02, z + h / 2), f, b=.012)
    for i in range(mull): k.box((.04, .06, h), (x + w * ((i + 1) / (mull + 1) - .5), y + deep - .03, z), f)
    k.box((w, .06, .04), (x, y + deep - .03, z + h * .16), f)
    if sill: k.box((w + .24, .28, .08), (x, y - .04, z - h / 2 - .04), f, b=.02)
    if hood: k.box((w + .4, .5, .08), (x, y - .2, z + h / 2 + .14), P(hood), (8, 0, 0), b=.02)
    if arch:
        n = 9; pts = [(x + (w / 2 + .02) * cos(pi * i / n), z + h / 2 + (w * .42) * sin(pi * i / n)) for i in range(n + 1)]
        k.commit([(px, y + deep, pz) for px, pz in pts], [list(range(n + 1))], St(tint, mat='window'), uvs=[pts])
        k.tube([(px, y, pz) for px, pz in pts], .055, f, 6)
    if bars:
        for i in range(int(w / .16)): k.box((.018, .018, h), (x - w / 2 + .1 + i * .16, y - .02, z), STEEL)
    if shut:
        for sx in (-1, 1):
            k.box((w * .46, .05, h), (x + sx * w * .76, y - .03, z), P(shut, .6), b=.012)
            for i in range(5): k.box((w * .36, .025, h * .11), (x + sx * w * .76, y - .06, z - h * .4 + i * h * .2), P(shut, .5), b=.01)


def door(k, x, w=1.1, h=2.3, col='#6b3a1c', y=0):
    k.box((w + .24, .18, h + .12), (x, y - .01, h / 2), P('#e8dcc4'), b=.02); k.box((w, .1, h), (x, y - .08, h / 2), P(col, .5), b=.015)
    for sx in (-1, 1):
        for i in range(3): k.box((w * .34, .03, h * .22), (x + sx * w * .24, y - .135, h * (.2 + i * .29)), P(col, .42), b=.012)
    k.sph(.04, (x + .08, y - .16, h * .47), St('#e0b040', .3, 1), 8)


def awning(k, x, z, w, d, c1, c2, n=None):
    n = n or max(4, int(w / .42))
    for i in range(n):
        x0 = x - w / 2 + w * i / n; x1 = x0 + w / n; st = P([c1, c2][i % 2], .8)
        k.commit([(x0, 0, z), (x1, 0, z), (x1, -d, z - .42), (x0, -d, z - .42), (x0, 0, z - .03), (x1, 0, z - .03), (x1, -d, z - .45), (x0, -d, z - .45)], [(3, 2, 1, 0), (4, 5, 6, 7)], st)
        k.lathe([(w / n / 2, 0), (w / n / 2, .02)], ((x0 + x1) / 2, -d, z - .43), st, 12, (90, 0, 0), sy=1.)
    for sx in (-1, 1): k.tube([(x + sx * w / 2, 0, z - .7), (x + sx * w / 2, -d, z - .42)], .018, STEEL, 6)


GOODS = ['#e4572e', '#f2b632', '#2e86ab', '#7ac74f', '#d81b60', '#f7f3e3', '#8e44ad', '#ff8c42']
def shop(k, x, w, h=2.9, name='tiffin', aw=None, kind='shelf', wall='#d9c7a8', sh=.9):
    """Open shopfront: lit interior with goods, fascia sign and awning."""
    g = k.rng; d = 1.7
    IN = P('#f3dfb8', .9); k.box((w, .06, h), (x, d, h / 2), IN); k.box((.06, d, h), (x - w / 2, d / 2, h / 2), IN); k.box((.06, d, h), (x + w / 2, d / 2, h / 2), IN)
    k.box((w, d, .05), (x, d / 2, .06), P('#8d6b4f', .5)); k.box((w, d, .05), (x, d / 2, h), IN); k.box((w * .7, .12, .04), (x, d * .5, h - .06), St('#ffe2b0', e=2.2))
    if kind == 'shelf':
        for i in range(4):
            z = .5 + i * .55; k.box((w - .2, .34, .04), (x, d - .22, z), WOOD2, b=.01); xx = x - w / 2 + .25
            while xx < x + w / 2 - .25:
                hh = .16 + g.random() * .24; ww = .12 + g.random() * .16
                k.box((ww, .2, hh), (xx, d - .24, z + hh / 2 + .02), P(GOODS[int(g.random() * 8)], .5), b=.015); xx += ww + .05
        k.box((w * .62, .5, .95), (x - w * .1, .55, .52), P(wall, .6), b=.03); k.box((w * .66, .56, .05), (x - w * .1, .55, 1.0), P('#f7f1e4', .25), b=.015)
        for i in range(3): k.lathe([(0, 0), (.1, 0), (.11, .16), (.08, .2), (.08, .24), (0, .25)], (x - w * .3 + i * .28, .5, 1.03), P(GOODS[(i * 3) % 8], .25), 12)
    elif kind == 'food':
        k.box((w * .84, .6, 1.0), (x, .5, .55), St('#c9ced6', .28, .9), b=.03); k.cyl(.34, .06, (x - w * .2, .5, 1.1), BLK, 20); k.cyl(.3, .02, (x - w * .2, .5, 1.14), P('#e2a24a', .6), 20)
        for i in range(3): k.lathe([(0, 0), (.13, 0), (.15, .26), (.16, .27), (.0, .3)], (x + .1 + i * .34, .5, 1.05), St('#d9b36a', .22, 1), 16)
        for i in range(5): k.panel(.42, .3, (x - w / 2 + .5 + i * (w - 1) / 4, d - .05, 2.1), P(GOODS[i], .6))
    elif kind == 'silk':
        for i in range(int(w / .34)):
            c = ['#8e1450', '#0d6b5e', '#c98a12', '#3b2a8c', '#c2371f', '#1f7a3d'][i % 6]; xx = x - w / 2 + .25 + i * .34
            k.box((.28, .06, 1.7), (xx, d - .14, 1.7), P(c, .4), b=.02); k.box((.285, .065, .14), (xx, d - .14, .95), St('#e8b53a', .3, .9))
        k.box((w * .7, .55, .85), (x, .6, .48), P('#5a2b16', .45), b=.03); [k.box((.42, .4, .09), (x - w * .2 + (i % 3) * .5, .6, .96 + (i // 3) * .1), P(['#d81b60', '#0d6b5e', '#e0a31b', '#3b2a8c', '#c2371f', '#2e86ab'][i], .45), b=.02) for i in range(6)]
    elif kind == 'shutter':
        for i in range(int(h / .16)): k.box((w - .06, .05, .13), (x, .12, .1 + i * .16), St('#7f8c98', .45, .6), b=.02)
    [k.box((.36, 1.72, 3.72), (x + q * (w / 2 + .2), .88, 1.86), P(getattr(k, 'wall', wall), .82), b=.03) for q in (-1, 1)]; k.box((w + .5, .3, 3.72 - h), (x, .16, h + (3.72 - h) / 2), P(wall))
    k.box((w + .2, .22, sh * .92), (x, -.05, h + sh * .5), P(wall), b=.03); k.panel(w, w * .256 if w * .256 < sh * .86 else sh * .84, (x, -.17, h + sh * .5), sign(name))
    k.tube([(x - w * .35, -.16, h + sh * 1.02), (x - w * .35, -.5, h + sh * 1.12)], .015, BLK, 6); k.tube([(x + w * .35, -.16, h + sh * 1.02), (x + w * .35, -.5, h + sh * 1.12)], .015, BLK, 6); [k.box((.2, .1, .06), (x + q * w * .35, -.5, h + sh * 1.1), LAMP, b=.02) for q in (-1, 1)]
    if aw: awning(k, x, h + .1, w + .1, 1.25, *aw)


def tank(k, x, y, z, s=1.):
    k.lathe([(0, 0), (.55, 0), (.6, .06), (.58, .3), (.61, .33), (.58, .36), (.58, .62), (.61, .65), (.58, .68), (.57, .95), (.4, 1.12), (.2, 1.16), (.2, 1.24), (0, 1.25)], (x, y, z), P('#15171b', .5), 20, M=None)
def ac(k, x, z, y=0): k.box((.8, .34, .56), (x, y - .2, z), P('#e9e7e0', .5), b=.04); k.torus(.19, .02, (x - .12, y - .375, z), STEEL, 16, 5, (90, 0, 0)); k.cyl(.18, .01, (x - .12, y - .372, z), BLK, 16, (90, 0, 0)); k.box((.06, .3, .04), (x - .3, y - .16, z - .31), STEEL)
def parapet(k, w, d, z, col, h=.7, bal=False):
    st = P(col); k.box((w + .2, .2, .16), (0, 0, z + h), st, b=.03)
    if bal: [k.lathe([(.05, 0), (.07, .08), (.045, .2), (.075, .36), (.05, .5), (.06, .56)], (-w / 2 + .2 + i * (w - .4) / int(w / .32), 0, z + .06), st, 8) for i in range(int(w / .32) + 1)]
    else: k.box((w, .14, h), (0, .02, z + h / 2), st, b=.02)
    for x in (-1, 1): k.box((.14, d, h), (x * (w / 2 - .07), d / 2, z + h / 2), st)
    k.box((w, .14, h), (0, d - .07, z + h / 2), st)
def balcony(k, x, z, w, d=1., col='#e9dcc3', rail='iron', rc='#2b2f36'):
    k.box((w, d, .14), (x, -d / 2, z), P(col), b=.03); R_ = P(rc, .4)
    for sx in (-1, 1): k.box((.12, d * .8, .22), (x + sx * (w / 2 - .2), -d * .4, z - .17), P(col), b=.04)
    if rail == 'iron':
        n = int(w / .15)
        for i in range(n + 1): k.box((.02, .02, .85), (x - w / 2 + .04 + i * (w - .08) / n, -d + .05, z + .5), R_)
        for i in range(1, int(d / .16)):
            for sx in (-1, 1): k.box((.02, .02, .85), (x + sx * (w / 2 - .04), -d + .05 + i * .16, z + .5), R_)
        for zz in (.12, .93): k.box((w, .05, .04), (x, -d + .05, z + zz), R_); [k.box((.05, d, .04), (x + sx * (w / 2 - .04), -d / 2, z + zz), R_) for sx in (-1, 1)]
    else: k.box((w, .1, .85), (x, -d + .05, z + .48), P(rc), b=.02); [k.box((.1, d, .85), (x + sx * (w / 2 - .05), -d / 2, z + .48), P(rc), b=.02) for sx in (-1, 1)]
    for i in range(max(2, int(w / .9))): xx = x - w / 2 + .4 + i * .85; k.lathe([(.08, 0), (.13, .2), (.11, .2), (0, .19)], (xx, -d + .24, z + .07), P('#b5532a'), 10); k.leaves((xx, -d + .24, z + .44), (.17, .17, .19), 16, .075, ['#3f8f3a', '#5fae45', '#d81b60' if i % 2 else '#7ac74f'], .25)
def body(k, w, d, h, col, bands=(), bc='#ffffff', shops=False):
    k.wall = col
    if shops:   # ground floor is set back so the shop interiors are real rooms
        k.box((w, d, h - 3.7), (0, d / 2 + .02, 3.7 + (h - 3.7) / 2), P(col, .82), b=.05); k.box((w, d - 1.72, 3.72), (0, 1.74 + (d - 1.72) / 2, 1.86), P(col, .82))
        [k.box((.32, 1.75, 3.72), (s * (w / 2 - .16), .9, 1.86), P(col, .82), b=.03) for s in (1, -1)]
    else: k.box((w, d, h), (0, d / 2 + .02, h / 2), P(col, .82), b=.05)
    for z in bands: k.box((w + .22, .24, .16), (0, .0, z), P(bc), b=.035); [k.box((.12, d, .16), (x * (w / 2 + .04), d / 2, z), P(bc), b=.03) for x in (-1, 1)]
def roofstuff(k, w, d, z, seed=0):
    tank(k, w * .25, d * .5, z + .5); k.box((1.4, 1.4, .5), (w * .25, d * .5, z + .25), P('#b8ab95')); k.box((2.2, 2., 2.1), (-w * .22, d * .6, z + 1.05), P('#cfc0a4'), b=.04); k.tube([(-w * .1, 1, z), (-w * .1, 1, z + 2.4)], .02, STEEL, 6)
    for i in range(3): k.tube([(-w * .1 - .5, 1, z + 1.6 + i * .3), (-w * .1 + .5, 1, z + 1.6 + i * .3)], .012, STEEL, 5)


# ------------------------------------------------------------ MG Road
def mg_buildings():
    k = kit('mg1'); w = 12; body(k, w, 9, 12.6, '#e9d3a5', (3.95, 7.0, 10.0, 12.5), '#fff7e6', True)          # cream heritage block
    shop(k, -3.1, 5.2, name='silks', aw=('#8e1450', '#fff1c7'), kind='silk'); shop(k, 3.1, 5.2, name='books', aw=('#0f4c5c', '#fff1c7'))
    for z in (5.5, 8.5, 11.2):
        for i in range(5): window(k, -4.6 + i * 2.3, z, 1.15, 1.7 if z < 10 else 1.2, 0, '#fff7e6', shut='#2f6f5e' if z < 10 else None, arch=z < 6, hood=None if z < 6 or z > 10 else '#b5532a')
    balcony(k, 0, 7.05, 5.0, 1.1, '#fff7e6'); parapet(k, w, 9, 12.6, '#fff7e6', bal=True); roofstuff(k, w, 9, 12.6)
    k.prism([(-1.9, 0), (1.9, 0), (1.9, .5), (0, 1.5), (-1.9, .5)], .3, P('#fff7e6'), T(0, .05, 13.2)); k.lathe([(0, 0), (.42, 0), (.42, .08), (0, .1)], (0, -.1, 13.85), P('#ffffff', .4), 24, (90, 0, 0)); [k.box((.04, .02, .3 - i * .08), (0, -.22, 13.85 + (.14 - i * .04)), BLK, (0, i * 110, 0)) for i in (0, 1)]
    k = kit('mg2', 2); w = 11; body(k, w, 9, 17, '#c9d3da', (3.95,), '#5b6770', True)           # 70s modernist office with fins
    shop(k, -2.8, 4.8, name='coffee', aw=('#4b2a18', '#ffd98a'), kind='food'); shop(k, 2.8, 4.8, name='mobile')
    for r in range(4):
        z = 5.7 + r * 3; k.box((w, .5, .3), (0, -.1, z + 1.3), P('#eef2f4'), b=.04)
        for i in range(5): window(k, -4.2 + i * 2.1, z, 1.8, 1.9, .02, '#5b6770', sill=False)
        if r % 2: ac(k, -2.1, z - .7, 0); ac(k, 4.2, z - .7, 0)
    for i in range(11): k.box((.12, .6, 12.4), (-5.25 + i * 1.05, -.18, 10.6), P('#ffffff', .6), b=.03)
    parapet(k, w, 9, 17, '#eef2f4'); roofstuff(k, w, 9, 17); k.box((7.4, .3, 3.7), (0, .4, 19.7), STEEL); k.panel(7.2, 3.6, (0, .22, 19.7), sign('b_robot')); [k.box((.14, .14, 2.4), (x, .5, 18), STEEL) for x in (-3, 0, 3)]
    k = kit('mg3', 3); w = 13; body(k, w, 10, 11, '#7a2f3b', (3.95, 10.9), '#ffcf8a', True)       # talkies, art deco
    shop(k, -4.2, 3.6, name='bakery', aw=('#f2b632', '#6b1410'), kind='shelf'); shop(k, 4.2, 3.6, name='medical')
    k.box((3.8, .3, 3.2), (0, .1, 1.6), P('#2a1218')); [door(k, x, .95, 2.4, '#c98a12', -.08) for x in (-1.1, 0, 1.1)]; k.box((5.0, 2.1, .5), (0, -1.0, 3.6), P('#ffcf8a'), b=.12, seg=2)
    for i in range(16): k.sph(.07, (-2.3 + i * .307, -2.06, 3.6), St('#ffe9a8', e=4), 8)
    for i, ww in enumerate((3.8, 2.8, 1.8)): k.box((ww, .5 + i * .22, 7.4 + i * 1.9), (0, -.02, 3.9 + (7.4 + i * 1.9) / 2), P(['#a34150', '#c9606b', '#ffcf8a'][i]), b=.12, seg=2)
    for i in range(5): k.box((.09, .1, 8.6), (-.6 + i * .3, -.5, 9.4), St('#ff5a7a', e=2.6), b=.03)
    k.panel(4.2, 1.075, (-4.1, -.12, 6.6), sign('cinema')); k.panel(4.2, 2.1, (3.95, -.12, 7.0), sign('b_silk')); [k.box((4.5, .16, .12), (3.95, -.04, 7 + s * 1.12), P('#ffcf8a')) for s in (-1, 1)]
    for x in (-5.4, -3.4, 5.4, 3.4): window(k, x, 9.4, 1.1, 1.1, 0, '#ffcf8a')
    parapet(k, w, 10, 11, '#ffcf8a'); roofstuff(k, w, 10, 11)
    k = kit('mg4', 4); w = 12; h = 26; body(k, w, 10, 5, '#d9d6cf', (3.95,), '#9a958a', True)       # tall plaza tower
    shop(k, -3.0, 5.0, name='hotel', aw=('#145c3a', '#ffe27a'), kind='food'); shop(k, 3.0, 5.0, name='sweets', kind='shelf')
    k.box((w - 1.6, 8, h - 5), (0, 5.2, 5 + (h - 5) / 2), P('#eae6dc'), b=.06)
    for r in range(7):
        z = 6.4 + r * 2.8; [window(k, -4 + i * 2, z, 1.75, 1.7, 1.18, '#8b8579', sill=False, mull=0) for i in range(5)]; k.box((w - 1.3, .5, .24), (0, 1.1, z + 1.25), P('#c8b892'), b=.04)
    for x in (-5.1, 5.1): k.box((.7, .8, h - 4), (x, 1.2, 5 + (h - 5) / 2), P('#b9512f'), b=.05)
    k.box((5, 4, 2.4), (0, 5, h + 1.2), P('#d9d6cf'), b=.05); k.tube([(0, 5, h + 2.4), (0, 5, h + 8)], [.09, .03], St('#e02d2d', .5), 8); k.sph(.12, (0, 5, h + 8), St('#ff2a1a', e=5), 8)
    k = kit('mg5', 5); w = 10; body(k, w, 8, 7.4, '#f4efe4', (3.95, 7.3), '#b5532a')           # Raj-era bungalow, tiled roof
    for i in range(5): x = -4 + i * 2; k.lathe([(.2, 0), (.24, .1), (.17, .24), (.15, 2.9), (.2, 3.0), (.26, 3.12), (.26, 3.2)], (x, -1.6, 0), P('#ffffff'), 14)
    k.box((w - .6, 1.9, .3), (0, -.85, 3.36), P('#ffffff'), b=.05); [k.box((w, 2, .16), (0, -.85, .08), P('#a83a26', .4), b=.03)]; k.box((w - .4, .05, 3), (0, .0, 1.6), P('#f1dfb7'))
    door(k, 0, 1.4, 2.5, y=-.02); [window(k, x, 1.7, 1.2, 1.7, -.06, shut='#2f6f5e', arch=True) for x in (-3, 3)]; [window(k, x, 5.6, 1.1, 1.6, 0, shut='#2f6f5e') for x in (-3.4, -1.1, 1.1, 3.4)]
    balcony(k, 0, 3.6, 8.8, 1.5, '#ffffff'); tiled(k, w + 1.2, 9, 7.5, 2.5); k.panel(3.2, .82, (0, -1.83, 3.36), sign('bakery'))
def tiled(k, w, d, z, h, col='#b5472a', y=None):
    """Hipped Mangalore tile roof."""
    yc = d / 2 - .8 if y is None else y; hw, hd = w / 2, d / 2; rl = max(.3, hw - hd * .8)
    A = [(-hw, yc - hd, z), (hw, yc - hd, z), (hw, yc + hd, z), (-hw, yc + hd, z), (-rl, yc, z + h), (rl, yc, z + h)]
    c = P(col, .8, jit=.12); k.commit(A, [(3, 2, 1, 0)], P('#6b4a35')); n = 14
    for fa, fb, ta, tb, m in ((0, 1, 4, 5, int(w / .34)), (1, 2, 5, 5, int(d / .34)), (2, 3, 5, 4, int(w / .34)), (3, 0, 4, 4, int(d / .34))):
        a, b_, e, f = (Vector(A[i]) for i in (fa, fb, ta, tb)); nn = (b_ - a).cross(e - a).normalized()
        k.commit([a, b_, f, e] if ta != tb else [a, b_, e], [tuple(range(4 if ta != tb else 3))], c)
        for i in range(m + 1):
            t = i / m; p0 = a.lerp(b_, t); L = (b_ - a).length; 
            top = e.lerp(f, t) if ta != tb else e
            if ta != tb:    # rows run straight up the slope and stop at the hip
                x = p0; dirn = ((e + f) / 2 - (a + b_) / 2); s = min(1, min(t, 1 - t) * L / max(hw - rl, .01)); q = p0 + dirn * s
            else: dirn = e - (a + b_) / 2; q = p0 + dirn * (1 - abs(t - .5) * 2)
            if (q - p0).length > .1: k.tube([p0 + nn * .02, q + nn * .02], .07, c, 5, cap=False)
    for a, b_ in ((0, 4), (3, 4), (1, 5), (2, 5), (4, 5)): k.tube([Vector(A[a]) + Vector((0, 0, .06)), Vector(A[b_]) + Vector((0, 0, .06))], .12, P('#9c3a20'), 6)


# ------------------------------------------------------------ old market
def market_buildings():
    cols = [('#e7a13d', '#fff3d6', '#1d6f63'), ('#5ba3a0', '#fdf3df', '#8e2f1d'), ('#d9695a', '#fff0d8', '#264f73'), ('#8fae5d', '#fff6de', '#6b2a4c'), ('#c5b0d8', '#fff8ea', '#8a4b12')]
    shops = [('flower', 'darshini'), ('fruit', 'silks'), ('tiffin', 'medical'), ('sweets', 'mobile'), ('coffee', 'robots')]
    for n in range(5):
        c, tr, sh = cols[n]; k = kit(f'mk{n+1}', 20 + n); w = [9, 8, 10, 8.5, 9][n]; fl = [2, 3, 2, 3, 2][n]; h = 3.7 + fl * 3.1
        body(k, w, 7, h, c, [3.7 + i * 3.1 for i in range(fl + 1)], tr, True); s2 = w / 2 - .35
        for i, (nm, x) in enumerate(zip(shops[n], (-w / 4, w / 4))): shop(k, x, s2, 2.7, nm, (GOODS[(n * 2 + i) % 8], '#fff6e0'), ['shelf', 'food', 'silk', 'shelf', 'shutter'][(n + i * 2) % 5], sh=.85)
        for f in range(fl):
            z = 5.3 + f * 3.1; m = 3 if w < 9.5 else 4
            for i in range(m): window(k, (i - (m - 1) / 2) * w / m, z, 1.0, 1.5, 0, tr, shut=sh, arch=(n + f) % 2 == 0, bars=f == 0, hood=None if (n + f) % 2 == 0 else '#a8452a')
            if (f + n) % 2 == 0: balcony(k, 0 if n % 2 else -w * .2, z - 1.1, w * .55, .95, tr, 'iron' if n % 3 else 'solid', '#2b2f36' if n % 3 else sh)
            if n % 2 and f: ac(k, w * .36, z - .6)
        if n in (0, 2): tiled(k, w + 1, 8.2, h + .1, 2.1)
        else: parapet(k, w, 7, h, tr, bal=n == 1); roofstuff(k, w, 7, h)
        for i in range(4):   # drying clothes / pennants
            k.box((.5, .02, .6), (-w * .3 + i * .62, -.75, h - 1.3), P(GOODS[(i + n) % 8], .9), b=.005)
        k.tube([(-w * .42, -.75, h - .98), (0, -.75, h - 1.03), (w * .3, -.75, h - .98)], .012, BLK, 5)
    # KR Market style arcade
    k = kit('krmarket', 9); w = 26; C, T_ = '#d8b98a', '#fff4dd'; body(k, w, 10, 9, C, (4.6, 9), T_)
    for i in range(9):
        x = -11.2 + i * 2.8
        if abs(x) > 3: k.box((1.9, .5, 3), (x, .1, 1.5), P('#4a3626')); k.lathe([(0, 0), (.95, 0), (.95, .3), (0, .3)], (x, .25, 3.0), P('#4a3626'), 20, (90, 0, 0)); k.torus(1.0, .12, (x, -.1, 3.0), P(T_), 16, 6, (90, 0, 0), arc=180); k.box((1.6, .6, .7), (x, .1, .5), P(GOODS[i % 8]), b=.06)
        k.lathe([(.16, 0), (.2, .1), (.13, .2), (.12, 3), (.2, 3.15)], (x - 1.4, -.2, 0), P(T_), 10); window(k, x, 6.7, 1.1, 1.8, 0, T_, arch=True)
    k.box((6.4, 2, 11.5), (0, .2, 5.75), P('#e5c99b'), b=.08); k.box((3.4, .4, 4), (0, -.9, 2), P('#3b2a1e')); k.torus(1.85, .2, (0, -.95, 4), P(T_), 22, 8, (90, 0, 0), arc=180); k.lathe([(0, 0), (1.7, 0), (1.7, .3), (0, .3)], (0, -.7, 4), P('#3b2a1e'), 28, (90, 0, 0))
    k.panel(5.6, 1.45, (0, -.84, 7.1), sign('s_market')); k.lathe([(0, 0), (.9, 0), (.9, .1), (.0, .12)], (0, -.8, 9.6), P('#ffffff', .4), 28, (90, 0, 0)); k.torus(.92, .1, (0, -.86, 9.6), P('#8e2f1d'), 26, 8, (90, 0, 0)); [k.box((.07, .03, .7 - i * .22), (0, -.95, 9.6 + .3 - i * .1), BLK, M=T(0, 0, 9.6) @ R(0, i * 95 + 20, 0) @ T(0, 0, -9.6)) for i in (0, 1)]
    for x, y, r in ((0, .4, 2.2), (-11.6, 1.4, 1.2), (11.6, 1.4, 1.2)):
        z = 11.5 if x == 0 else 9.1; k.lathe([(r, 0), (r, .5), (r * .95, .6), (r * 1.04, r * .5), (r * .92, r * .95), (r * .55, r * 1.35), (r * .12, r * 1.6), (.06, r * 1.9), (0, r * 2.1)], (x, y, z), P('#a8452a'), 28); k.sph(.16, (x, y, z + r * 2.05), St('#e8b53a', .3, 1), 10)
    parapet(k, w, 10, 9, T_, bal=True)
    # Dravidian gopuram
    gopuram('gopuram', ['#2e9c8f', '#e0693f', '#3b7fc4', '#e5b13a', '#c94f7c', '#6bb35a'])
def gopuram(name, pal, plain=False):
    k = kit(name, 11); W0 = 9; k.box((W0, 5, 3.6), (-3.1, 2.5, 1.8), P('#b9a58a')) if False else None
    for sx in (-1, 1): k.box((3.1, 5, 4.4), (sx * 3.05, 2.5, 2.2), P('#bfa98a', .9), b=.06); [k.box((.3, .3, 4), (sx * (1.75 + i * 1.3), -.05, 2), P('#d8c5a4'), b=.05) for i in range(3)]
    k.box((W0 + .6, 5.4, .5), (0, 2.5, 4.6), P('#d8c5a4'), b=.08); k.box((3, 4.6, .5), (0, 2.5, 4.2), P('#8a7257')); k.box((2.8, .2, 4), (0, 2.4, 2), P('#3a1f12'))
    z = 4.85
    for t in range(6):
        w = (W0 - .4) * (1 - t * .135); d = 4.8 * (1 - t * .13); h = 1.75 - t * .13; yb = 2.5
        k.box((w, d, h), (0, yb, z + h / 2), P(pal[t], .7), b=.05); k.box((w + .4, d + .4, .2), (0, yb, z + h), P('#f6e3b5'), b=.05); m = 9 - t
        for i in range(m):
            x = (i - (m - 1) / 2) * w / m * .98
            for y, ro in ((yb - d / 2 - .05, 0), (yb + d / 2 + .05, 180)):
                k.box((w / m * .62, .3, h * .62), (x, y, z + h * .36), P(pal[(t + i + 2) % 6]), b=.03); k.sph(w / m * .3, (x, y, z + h * .7), P(pal[(t + i + 3) % 6]), 10, (1, .6, .9)); (None if plain else k.lathe([(.05, 0), (.17, .1), (.12, .3), (.05, .5), (0, .62)], (x, y - .12 * (1 if ro == 0 else -1), z + h * .12), P(pal[(i + t) % 6]), 8)); k.lathe([(.05, 0), (.02, .16), (0, .18)], (x, y, z + h + .1), St('#e8b53a', .3, 1), 6)
        z += h + .08
    k.loft([(0, 1.7, .9, 0, 0, 3), (.5, 1.75, .95, 0, 0, 2.6), (1.1, 1.5, .75, 0, 0, 2.2), (1.45, 1.1, .2, 0, 0, 2)], P(pal[1]), 28, 4, T(0, 2.5, z)); [k.lathe([(.08, 0), (.16, .14), (.1, .3), (.03, .4), (.05, .5), (0, .66)], (x, 2.5, z + 1.35), St('#ffc93c', .2, 1), 10) for x in (-1, -.5, 0, .5, 1)]
    for i in range(24): a = i / 23; k.sph(.1, (-1.6 + 3.2 * a, -.2, 4.05 - .55 * sin(pi * a)), P('#ff9d1e' if i % 2 else '#ffd83b'), 8)


# ------------------------------------------------------------ tech corridor
def curtain(k, x, y, z, w, h, tint, fw=1.5, fh=3.0, fr='#c9d2da', ry=0, frames=True):
    """Glass curtain wall quad with real mullions."""
    M = T(x, y, z) @ R(0, 0, ry)
    k.commit([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], St(tint, mat='window'), M, uvs=[[(0, 0), (w, 0), (w, h), (0, h)]])
    if frames:
        f = St(fr, .35, .7)
        for i in range(int(round(h / fh)) + 1): k.box((w, .1, .12), (0, -.03, min(h, i * fh)), f, M=M)
        for i in range(int(round(w / fw)) + 1): k.box((.06, .08, h), (-w / 2 + i * w / round(w / fw), -.03, h / 2), f, M=M)
def tower(k, w, d, h, tint, fr, z0=4.5, y0=0, core='#dfe5ea', **q):
    k.box((w - .06, d - .06, h - z0), (0, y0 + d / 2, z0 + (h - z0) / 2), P(core))
    curtain(k, 0, y0, z0, w, h - z0, tint, fr=fr, **q); [curtain(k, s * w / 2, y0 + d / 2, z0, d, h - z0, tint, fr=fr, ry=90 * s, **q) for s in (1, -1)]
def lobby(k, w, d, col, nm):
    k.box((w, d, 4.4), (0, d / 2 + .8, 2.2), P(col), b=.05); curtain(k, 0, .72, .1, w * .8, 3.6, '#35505c', 1.6, 3.6); k.box((w * .6, 3, .25), (0, -.7, 3.9), P('#ffffff', .3), b=.08); [k.cyl(.12, 3.8, (x * w * .27, -1.9, 1.9), St('#d8dee4', .25, .9), 14) for x in (-1, 1)]
    k.box((w * .56, 2.7, .04), (0, -.7, 3.76), St('#ffe9c8', e=.55)); k.panel(w * .4, w * .128, (0, -2.24, 3.92 + w * .07), sign(nm)); [k.box((1.6, .7, .6), (x, -2.6, .3), P('#9aa3a8'), b=.06) for x in (-w * .4, w * .4)]; [k.leaves((x, -2.6, .85), (.8, .36, .4), 60, .12, ['#3f8f3a', '#69b04a', '#2f7a37'], .3) for x in (-w * .4, w * .4)]
def tech_buildings():
    k = kit('tc1', 31); lobby(k, 15, 11, '#e6ebef', 'itpark'); tower(k, 14, 11, 38, '#2d5f78', '#dfe7ee', y0=1)
    for i in range(6): k.box((14.8, .9, .3), (0, .7, 9 + i * 5.4), P('#ffffff', .4), b=.05)
    k.box((8, 6, 3), (0, 6, 39.5), P('#dfe5ea')); k.box((5, .2, 1.6), (0, 2.9, 40), St('#22d3ee', e=2.8, night=True), b=.1)
    k = kit('tc2', 32); lobby(k, 13, 10, '#37424b', 'robots'); 
    for i in range(3): kk = 13 - i * 2.2; hh = 16 + i * 12; tower(k, kk, 9 - i, hh, ['#1f7a7a', '#2a8f88', '#36a398'][i], '#9ad6d0', z0=4.4 if i == 0 else 16 + (i - 1) * 12, y0=1 + i * .8, core='#c5dcd9'); k.box((kk + .5, 9.4 - i, .5), (0, 1 + i * .8 + (9 - i) / 2, hh), P('#f2f7f6'), b=.08)
    for i in range(3): k.leaves((-4 + i * 4, 1.7, 16.9), (1.4, .5, .7), 90, .17, ['#4f9e42', '#7cbf55'], .4)
    k = kit('tc3', 33); lobby(k, 16, 12, '#c96f3a', 'itpark')       # terracotta fins campus block
    for f in range(6):
        z = 4.6 + f * 3.4; k.box((16.4, 11.6, .4), (0, 6.8, z), P('#f3ede2'), b=.05); curtain(k, 0, 1.35, z + .2, 15.4, 3.0, '#3d5a66', 1.54, 3.0, '#8a5a3c'); [curtain(k, s * 7.7, 6.8, z + .2, 10.8, 3.0, '#3d5a66', 1.54, 3.0, '#8a5a3c', ry=90 * s) for s in (1, -1)]
        for i in range(12): k.box((.16, .7, 3.0), (-7.6 + i * 1.38, 1.05, z + 1.7), P('#c96f3a'), (0, 0, 24 if f % 2 else -24), b=.03)
        k.box((15.2, 10.6, 3), (0, 6.85, z + 1.7), P('#5a4a40'))
    k.box((16.4, 11.6, .5), (0, 6.8, 25), P('#f3ede2'), b=.06); [k.box((3, 1.8, .08), (-5 + (i % 4) * 3.3, 4 + (i // 4) * 3, 25.9), St('#14264a', .12, .6), (18, 0, 0)) for i in range(8)]
    k = kit('tc4', 34); lobby(k, 12, 12, '#1e293b', 'mobile'); n = 20                    # twisting glass tower
    for i in range(n): k.M = T(0, 7, 4.4 + i * 1.9) @ R(0, 0, i * 3.2); a = 5.6 - i * .06; [k.commit([(-a, -a, 0), (a, -a, 0), (a, -a, 1.65), (-a, -a, 1.65)], [(0, 1, 2, 3)], St('#374a7a', mat='window'), R(0, 0, 90 * s), uvs=[[(0, i * 3.), (2 * a, i * 3.), (2 * a, i * 3 + 3.), (0, i * 3. + 3.)]]) for s in range(4)]; k.box((2 * a + .35, 2 * a + .35, .28), (0, 0, 1.76), St('#e6ecf5', .3, .3), b=.05)
    k.M = Matrix.Identity(4); k.tube([(0, 7, 42), (0, 7, 50)], [.16, .04], STEEL, 8); k.sph(.18, (0, 7, 50), St('#ff2a1a', e=6), 10)
    k = kit('flyover', 35); L = 40                                                   # elevated road, runs along Y, origin centre
    k.box((8.4, L, .7), (0, 0, 7.2), CONC); k.box((5.2, L, .8), (0, 0, 6.6), CONC2); [k.box((.3, L, .95), (s * 4.1, 0, 8), P('#d9d4c8'), b=.04) for s in (1, -1)]; [k.box((.02, L, .18), (s * 4.26, 0, 8.1), P('#ffcf3a')) for s in (1, -1)]
    for y in (-10, 10): k.loft([(0, 1.0, .8, 0, 0, 5), (4.6, .9, .7, 0, 0, 5), (5.6, 1.4, .9, 0, 0, 5), (6.4, 3.0, 1.0, 0, 0, 5)], CONC, 28, 3, T(0, y, 0)); k.box((2.3, 1.9, 1.0), (0, y, .5), P('#ffcf3a'), b=.05); k.box((2.32, 1.92, .22), (0, y, .5), BLK)
    for y in (-15, -5, 5, 15): k.tube([(4.1, y, 8.4), (4.1, y, 12.4), (3.2, y, 12.8)], .06, STEEL, 8); k.box((.9, .26, .08), (2.9, y, 12.8), LAMP, b=.03)


# ------------------------------------------------------------ Cubbon Park and landmarks
def landmarks():
    k = kit('vidhana', 41); G, G2, D = '#cfc3ad', '#e6dcc8', '#b5a88f'; W_ = 52                  # Vidhana Soudha
    k.box((W_, 14, 1.8), (0, 9, .9), P(D, .85), b=.08); k.box((W_ - 1, 13, 11), (0, 9.2, 7.2), P(G, .85), b=.08)
    for z in (1.9, 5.4, 9.0, 12.7): k.box((W_ - .3, 13.7, .35), (0, 9.1, z), P(G2), b=.06)
    for f, z in enumerate((3.6, 7.2, 10.8)):
        for i in range(20):
            x = -24 + i * 2.526
            if abs(x) > 8: window(k, x, z, 1.05, 1.7, 2.62, G2, arch=f != 1, sill=False, mull=0)
        for i in range(21): x = -25.2 + i * 2.526; (k.box((.34, .36, 3.1), (x, 2.55, z), P(G2), b=.05) if abs(x) > 8 else None)
    for i in range(20): k.box((17 - i * .1, .42, .17), (0, -6.4 + i * .42, .085 + i * .17), P(G2 if i % 2 else G, .8)); k.box((17 - i * .1, .42 * (20 - i), .17), (0, -6.4 + i * .42 + .21 * (20 - i), .085 + i * .17), P(G))
    for i in range(8): x = -6.6 + i * 1.886; k.lathe([(.5, 0), (.55, .25), (.42, .5), (.38, 7.6), (.52, 7.9), (.68, 8.3), (.68, 8.6)], (x, 1.6, 3.4), P(G2, .7), 20)
    k.box((16.4, 6, 1.1), (0, 3.6, 12.5), P(G2), b=.08); k.box((15, .3, 8.4), (0, 4.2, 7.6), P('#8f7d63')); [door(k, x, 1.7, 3.6, '#5a3318', 0) for x in ()]; [k.box((1.6, .2, 4), (x, 4.0, 5.4), P('#5a3318', .5), b=.03) for x in (-4.5, 0, 4.5)]
    k.panel(8, 2.0, (0, .56, 12.5), sign('vidhana')); k.box((11, 9, 3), (0, 8, 14.6), P(G), b=.08); k.box((11.6, 9.6, .4), (0, 8, 16.1), P(G2), b=.06)
    def dome(x, y, z, r, nn=12):
        k.lathe([(r * 1.15, 0), (r * 1.15, .2), (r * 1.0, .3)], (x, y, z), P(G2), 28)
        for i in range(nn): a = 2 * pi * i / nn; k.cyl(r * .09, r * .9, (x + r * cos(a), y + r * sin(a), z + r * .5), P(G2), 8)
        k.cyl(r * .72, r * .9, (x, y, z + r * .5), P('#8f7d63'), 20); q = z + r * .95; k.lathe([(r * 1.2, 0), (r * 1.22, .16), (r * 1.02, .22), (r * 1.08, r * .35), (r * .98, r * .7), (r * .66, r * 1.05), (r * .2, r * 1.24), (r * .1, r * 1.4), (r * .15, r * 1.5), (.03, r * 1.75), (0, r * 1.9)], (x, y, q), P(G, .6), 32)
        k.lathe([(.08, 0), (.2, .16), (.08, .34), (.16, .5), (0, .95)], (x, y, q + r * 1.6), St('#ffc93c', .2, 1), 12)
    dome(0, 8, 16.3, 4.2, 16); [dome(x, y, 13, 1.7) for x in (-24, 24) for y in (4.4, 14)]; [dome(x, 5, 13, 1.2, 8) for x in (-9.5, 9.5)]
    k.tube([(0, 8, 27), (0, 8, 33)], .06, STEEL, 8); [k.box((1.8, .03, .4), (.95, 8, 32.6 - i * .4), P(c, .8)) for i, c in enumerate(('#ff9933', '#ffffff', '#138808'))]; [k.torus(.13, .02, (.95, 8 + q, 32.2), P('#000080', .8), 14, 4, (90, 0, 0)) for q in (-.02, .02)]
    k = kit('redcourt', 42); C, T_ = '#b03a2e', '#fff1e0'; W_ = 34; body(k, W_, 10, 8.4, C, (4.2, 8.3), T_)        # red Gothic court / library
    for i in range(13):
        x = -15 + i * 2.5; [window(k, x, z, 1.1, 1.8, 0, T_, arch=True) for z in (2.0, 6.0) if abs(x) > 3]; k.box((.3, .3, 8), (x - 1.25, -.08, 4), P(T_), b=.04)
    k.box((7, 2.6, 11), (0, -.4, 5.5), P(C), b=.06); k.prism([(-3.7, 0), (3.7, 0), (0, 2.4)], 2.8, P(T_), T(0, -.4, 11)); [k.lathe([(.36, 0), (.42, .15), (.3, .3), (.27, 5.6), (.42, 6)], (x, -2.1, 0), P(T_), 14) for x in (-3, -1, 1, 3)]; k.box((7.2, 1.6, .5), (0, -1.6, 6.2), P(T_), b=.05); k.box((2, .2, 3.4), (0, -1.75, 1.7), P('#4a2415'))
    tiled(k, W_ + 1, 11.5, 8.5, 2.6, '#8f2f22', 5); parapet
    k = kit('bandstand', 43); [k.lathe([(4 - i * .3, 0), (4 - i * .3, .22)], (0, 0, i * .22), P('#d8cdb8'), 8) for i in range(3)]      # Cubbon bandstand
    for i in range(8): a = 2 * pi * (i + .5) / 8; k.lathe([(.12, 0), (.14, .1), (.07, .2), (.06, 2.7), (.12, 2.9)], (3 * cos(a), 3 * sin(a), .66), P('#1f5d46', .4), 10); b2 = 2 * pi * (i + 1.5) / 8; k.tube([(3 * cos(a), 3 * sin(a), 1.5), (3 * cos(b2), 3 * sin(b2), 1.5)], .03, P('#1f5d46', .4), 6); k.tube([(3 * cos(a), 3 * sin(a), 3.3), (3 * cos((a + b2) / 2) * .97, 3 * sin((a + b2) / 2) * .97, 3.05), (3 * cos(b2), 3 * sin(b2), 3.3)], .04, P('#ffffff', .4), 6)
    k.lathe([(3.7, 0), (3.6, .12), (2.2, .9), (1, 1.6), (.5, 1.8), (.5, 2.3), (.7, 2.35), (.2, 3), (0, 3.4)], (0, 0, 3.5), P('#a83a26'), 8)
    k = kit('fountain', 44); k.lathe([(3.4, 0), (3.5, .1), (3.4, .6), (3.55, .7), (3.2, .72), (3.15, .4)], (0, 0, 0), P('#cfc3ad'), 36, cap=False); k.cyl(3.2, .02, (0, 0, .48), St('#2b7f95', .03, .3), 36); k.lathe([(.5, 0), (.3, .5), (.25, 1.2), (1.4, 1.5), (1.5, 1.6), (1.2, 1.58), (.3, 1.5), (.16, 2.1), (.7, 2.3), (.75, 2.36), (0, 2.34)], (0, 0, .3), P('#e6dcc8'), 28)
    k = kit('lakeedge', 45); k.box((40, 12, .1), (0, 6, .02), St('#2b6f80', .04, .4)); [k.sph(.5 + k.rng.random() * .4, (-19 + i * 1.6, k.rng.random() * .5, .1), P('#8d8a80', .9, jit=.2), 8, (1, .8, .6)) for i in range(25)]


# ------------------------------------------------------------ Metro
def metro_parts():
    k = kit('viaduct', 51); L = 40       # side viaduct seen from MG Road (along Y)
    k.box((8, L, .5), (0, 0, 9), P('#d3cfc6', .8)); k.loft([(8.0, 1.6, 20, 0, 0, 9), (8.7, 2.8, 20, 0, 0, 9), (8.9, 3.8, 20, 0, 0, 9)], P('#c2beb4', .8), 24, 1); [k.box((.26, L, 1.1), (s * 3.95, 0, 9.7), P('#e4e0d6', .8), b=.04) for s in (1, -1)]; [k.box((.03, L, .3), (s * 4.09, 0, 9.8), P('#7b3fc0', .5)) for s in (1, -1)]
    for y in (-10, 10): k.lathe([(1.1, 0), (1.1, 6.2), (1.3, 7), (2.2, 7.9), (2.3, 8.1)], (0, y, 0), P('#cbc7bd', .85), 28); k.lathe([(1.13, 0), (1.13, 1.0)], (0, y, .3), P('#ffcf3a'), 28, cap=False); k.leaves((0, y, 2.6), (1.25, 1.25, 1.7), 170, .17, ['#3f8f3a', '#5fae45', '#2f7a37'], .25, .95)
    for y in (-15, 0, 15): k.box((.14, .14, 4), (3.7, y, 11.5), STEEL); k.box((3.7, .1, .1), (1.9, y, 13.4), STEEL)
    k = kit('trackbed', 52); L = 20     # elevated deck you run on, three tracks (x = -2.4, 0, 2.4)
    for x in (-2.4, 0, 2.4):
        for s in (-.72, .72): k.box((.09, L, .12), (x + s, 0, .07), St('#b8bec6', .22, 1)); k.box((.2, L, .03), (x + s, 0, .015), P('#5d5147'))
        for i in range(25): k.box((1.9, .28, .06), (x, -L / 2 + .4 + i * .8, .02), P('#a8a196', .9))
    for s in (1, -1):
        k.box((.3, L, 1.3), (s * 4.75, 0, .55), P('#d9d5cb', .8), b=.05); k.box((.05, L, .28), (s * 4.58, 0, .75), P('#7b3fc0', .45)); k.box((.5, L, .7), (s * 4.25, 0, .2), P('#b7b2a7', .9), b=.04); [k.tube([(s * 4.25, -L / 2, .62 + i * .08), (s * 4.25, L / 2, .62 + i * .08)], .03, [BLK, P('#c0392b')][i], 6) for i in (0, 1)]
    k = kit('catenary', 53); [k.box((.2, .2, 8.5), (s * 4.75, 0, 4.25), STEEL, b=.03) for s in (1, -1)]; k.box((9.7, .16, .26), (0, 0, 8.4), STEEL, b=.03); k.box((9.7, .1, .1), (0, 0, 7.95), STEEL); [k.tube([(-4.6 + i * .92, 0, 7.95), (-4.14 + i * .92, 0, 8.35), (-3.68 + i * .92, 0, 7.95)], .03, STEEL, 5) for i in range(10)]   # high enough to jump under from a train roof
    k = kit('roofbeam', 57); YE = P('#ffc21a', .45)   # low beam over a train: the only thing up there that has to be ducked
    for x in (-.95, .95): k.box((.07, .07, 3.05), (x, 0, 6.55), STEEL, b=.01)
    k.box((2.5, .2, .34), (0, 0, 4.97), YE, b=.03); [k.commit([(-1.17 + i * .42 + a, y, 4.97 + z) for y in (-.106, .106) for a, z in ((0, -.168), (.2, -.168), (.34, .168), (.14, .168))], [(0, 1, 2, 3), (7, 6, 5, 4)], BLK) for i in range(6)]
    k.box((1.5, .08, .62), (0, 0, 5.6), P('#23262d', .4), b=.03)
    for y in (-.05, .05): k.commit([(x, y, 5.6 + z) for x, z in ((-.13, .22), (.13, .22), (.13, .0), (.3, .0), (0, -.24), (-.3, .0), (-.13, .0))], [(0, 1, 2, 6), (3, 4, 5)] if y > 0 else [(6, 2, 1, 0), (5, 4, 3)], St('#ffcf3a', e=4))
    for x in (-1.2, 1.2): k.sph(.075, (x, 0, 5.24), St('#ff3a2a', e=5), 10)
    k = kit('station', 54); L = 20; PF = P('#d8d3c8', .35)
    for s in (1, -1):
        k.box((4.4, L, 1.05), (s * 6.4, 0, .52), PF, b=.03); k.box((.4, L, .02), (s * 4.55, 0, 1.06), P('#ffcf1a', .6)); k.box((.02, L, .22), (s * 4.19, 0, .85), P('#7b3fc0', .4)); k.box((.3, L, 5.4), (s * 8.7, 0, 3.6), P('#efece4', .5)); k.box((.06, L, .7), (s * 8.53, 0, 2.2), P('#7b3fc0', .35))
        for y in (-7, 0, 7): k.lathe([(.26, 0), (.26, 3.8), (.6, 4.7)], (s * 6.4, y, 1.05), P('#f4f1ea', .3), 20); k.torus(.28, .05, (s * 6.4, y, 2.6), P('#7b3fc0', .3), 20, 6)
        for y in (-3.5, 3.5): k.box((.55, 1.9, .1), (s * 7.6, y, 1.5), St('#c9ced6', .3, .9), b=.03); [k.box((.06, .06, .45), (s * 7.6, y + q, 1.28), STEEL) for q in (-.7, .7)]; k.panel(3.4, .57, (s * 8.52, y, 3.4), sign('s_stn'), -90 * s)
        k.box((.3, 1.0, 1.7), (s * 8.3, -8.6, 1.9), P('#23262d', .3), b=.04); k.box((.04, .86, 1.2), (s * 8.13, -8.6, 2.05), St('#8a5cf0', e=1.6), b=.02)
    for i in range(6):   # arched roof
        y = -L / 2 + 1.7 + i * 3.33; k.tube([(9 * cos(rad(a)), y, 5.2 + 3.4 * sin(rad(a))) for a in np.linspace(0, 180, 21)], .12, P('#ffffff', .35), 8)
    v, f = [], []
    for y in (-L / 2, L / 2):
        for a in np.linspace(0, 180, 21): v.append((9.1 * cos(rad(a)), y, 5.3 + 3.5 * sin(rad(a))))
    k.commit(v, [q for i in range(20) if i not in (6, 7, 12, 13) for q in ((i, i + 1, 22 + i, 21 + i), (21 + i, 22 + i, i + 1, i))], P('#e6e2f0', .5)); k.commit(v, [q for i in (6, 7, 12, 13) for q in ((i, i + 1, 22 + i, 21 + i), (21 + i, 22 + i, i + 1, i))], St('#bfe6ff', .1, .2)); [k.box((.12, L * .9, .08), (x, 0, 7.4), St('#fff6e0', e=3.5), b=.02) for x in (-3.4, 3.4)]
    k = kit('portal', 55); [k.box((3.2, 3, 9), (s * 6.4, 0, 4.5), P('#efece4', .5), b=.1) for s in (1, -1)]; k.box((16, 3.4, 2.6), (0, 0, 8.4), P('#7b3fc0', .35), b=.2, seg=3); k.box((9.6, 3, .5), (0, 0, 7), P('#efece4'), b=.05); k.panel(7, 2.2, (0, -1.72, 8.4), sign('s_metro')); k.panel(7, 2.2, (0, 1.72, 8.4), sign('s_metro'), 180); [k.box((.5, .1, 6.4), (s * 4.95, -1.52, 3.4), St('#b48cff', e=2.6), b=.03) for s in (1, -1)]
    k = kit('skyblock1', 56); 
    for i, (x, y, w, d, h, c) in enumerate(((-8, 5, 9, 9, 9, '#d9b48a'), (3, 6, 10, 10, 7, '#c9d3da'), (13, 5, 8, 9, 11, '#d98a7a'), (-3, 17, 11, 9, 14, '#e6dcc8'), (11, 18, 12, 9, 12, '#9fb8c4'))):
        k.box((w, d, h), (x, y, h / 2), P(c)); k.box((w + .2, d + .2, .4), (x, y, h), P('#f3ede2')); tank(k, x + 2, y, h + .1); k.box((2, 2, 1.8), (x - 2, y + 1, h + .9), P('#cfc0a4')); [window(k, x - w / 2 + 1.4 + j * 2.1, h - 1.9 - f * 2.8, 1.3, 1.4, y - d / 2 - .12, sill=False, mull=0) for j in range(int(w / 2.1)) for f in range(3) if h - 1.9 - f * 2.8 > 0]


# ------------------------------------------------------------ trees and plants
def trees():
    def trunk(k, pts, r0, r1, col='#6b4c34'): k.tube(pts, list(np.linspace(r0, r1, len(pts))), P(col, .95), 10)
    def tree(name, seed, h, spread, cols, blossom=None, clumps=9, leaf=.2, n=120, bark='#6b4c34', flat=.55, hang=0):
        k = kit(name, seed); g = k.rng; trunk(k, [(0, 0, -.2), (.06, .03, h * .2), (-.05, .08, h * .42), (.05, 0, h * .6)], .2 * h / 6, .13 * h / 6, bark)
        [k.tube([(0, 0, .5), (.42 * cos(a), .42 * sin(a), 0)], [.12, .04], P(bark, .95), 6) for a in np.arange(5) * 1.26]
        for i in range(clumps):
            a = i * 2.4 + g.random() * .4; r = spread * math.sqrt((i + .3) / clumps) * .78; z = h * (.98 - .22 * (r / spread) ** 1.5 + g.random() * .06); p = (r * cos(a), r * sin(a), z)
            k.tube([(0, 0, h * .5), (p[0] * .45, p[1] * .45, h * .72), (p[0], p[1], z - .1)], [.1 * h / 6, .06 * h / 6, .03], P(bark, .95), 6); s = spread * (.42 + .16 * g.random()); k.leaves(p, (s, s, s * flat), int(n * 1.7), leaf, cols, .55); core = St(cols[0], mat='leaf'); core.col = tuple(c * .45 for c in core.col); core.r, core.m = .55, .5; k.sph(1, p, core, 9, (s * .74, s * .74, s * flat * .74))
            if blossom: k.leaves((p[0], p[1], p[2] + s * flat * .16), (s * 1.02, s * 1.02, s * flat), int(n * 1.0), leaf * .85, blossom, .6, .92)
    tree('gulmohar', 61, 6.2, 3.7, ['#4c8f36', '#5fa03d', '#3f7f33'], ['#ff3d1f', '#ff5a24', '#e8281a'], 10, .2, 100)
    tree('jacaranda', 62, 7.0, 3.1, ['#6f6fb8', '#8a7fd0', '#6b8f55'], ['#9a7bff', '#b39cff', '#7f63e0'], 9, .19, 100, '#7a6450', .7)
    tree('tabebuia', 63, 5.6, 2.6, ['#ff9ecb', '#ffb7d8', '#f57fb4'], ['#ff8fc4', '#ffd0e6'], 8, .19, 95, '#8a7460', .75)
    tree('raintree', 64, 9.0, 5.6, ['#2f7a37', '#3f8f3a', '#57a043', '#6bb04a'], None, 15, .3, 150, '#5a4030', .48)
    tree('neem', 65, 6.4, 2.9, ['#3f8f3a', '#57a043', '#7cbf4d'], None, 9, .19, 130, '#5a4030', .85)
    k = kit('palm', 66); pts = [(.9 * (t ** 2), 0, 8.4 * t) for t in np.linspace(0, 1, 9)]; k.tube(pts, list(np.linspace(.22, .12, 9)), P('#9a8468', .95), 10); [k.torus(.2 - .009 * i, .02, (.9 * (i / 11) ** 2, 0, 8.4 * i / 11), P('#7b6950'), 10, 4) for i in range(1, 11)]
    for i in range(13):   # fronds
        a = i * 2 * pi / 13 + .1 * (i % 3); dr = 1.0 + .5 * (i % 3); q = [Vector((.9 + cos(a) * 3.1 * t, sin(a) * 3.1 * t, 8.4 + .9 * sin(t * 1.9) - dr * t * t * 1.5)) for t in np.linspace(0, 1, 9)]; k.tube(q, list(np.linspace(.035, .008, 9)), St('#7c9a45', .7), 5)
        side = Vector((-sin(a), cos(a), 0))
        for j in range(1, 9):
            for s in (1, -1):
                for u in (0, .5):
                    b_ = q[j - 1].lerp(q[j], u); l = .72 * sin(min(1, (j + u) / 8 * 1.05 + .12) * pi * .92) + .08; o = len(k.f); e = b_ + side * s * l + (q[j] - q[j - 1]).normalized() * l * .5 - Vector((0, 0, .32 * l)); d_ = (q[j] - q[j - 1]).normalized() * .055; st = St(['#4f9e42', '#5fae45', '#3f8f3a'][j % 3], mat='leaf'); st.r, st.m = .8, .3
                    k.commit([b_ - d_, b_.lerp(e, .5) - d_ * 1.3, e, b_.lerp(e, .5) + d_ * 1.3], [(0, 1, 2, 3)], st); k.fn[o] = Vector((side.x * s * .25, side.y * s * .25, 1)).normalized()
    [k.sph(.17, (.9 + .24 * cos(a), .24 * sin(a), 8.15), P(['#5f9e3a', '#c98a3a'][i % 2], .6), 10, (1, 1, 1.2)) for i, a in enumerate(np.arange(7) * .9)]
    k = kit('hedge', 67); k.box((3.8, .7, .5), (0, 0, .25), P('#4a3a28')); k.leaves((0, 0, .55), (2.05, .5, .5), 420, .1, ['#2f7a37', '#3f8f3a', '#57a043'], .15, .92); k.leaves((0, 0, .6), (2.05, .5, .5), 50, .07, ['#ff4f8b', '#ffffff', '#ffb000'], .15, 1.)
    k = kit('flowers', 68); g = k.rng
    for i in range(70): x, y = (g.random() - .5) * 3.6, (g.random() - .5) * 1.6; h = .2 + g.random() * .25; k.leaves((x, y, h * .5), (.09, .09, h * .5), 4, .08, ['#3f8f3a', '#57a043'], .2); k.leaves((x, y, h), (.07, .07, .04), 5, .055, [['#ff4f8b', '#ffd23f', '#ffffff', '#ff7a1a', '#b15cff'][i % 5]], .3)
    k = kit('grass', 69); g = k.rng
    for i in range(170):
        x, y = (g.random() - .5) * 4, (g.random() - .5) * 4; h = .12 + g.random() * .24; a = g.random() * 6.28; st = St(['#4f9e42', '#6bb04a', '#8cc152'][i % 3], mat='leaf', jit=.1); st.r, st.m = .5, g.random(); o = len(k.f); w = .025
        k.commit([(x - w * cos(a), y - w * sin(a), 0), (x + w * cos(a), y + w * sin(a), 0), (x + .06 * sin(a), y - .06 * cos(a), h)], [(0, 1, 2)], st); k.fn[o] = Vector((0, 0, 1))
    k = kit('bamboo', 70); g = k.rng
    for i in range(14): x, y = (g.random() - .5) * 1.6, (g.random() - .5) * 1.6; h = 5 + g.random() * 3; b_ = [(x * (1 + t * t * 1.4), y * (1 + t * t * 1.4), h * t - t ** 4 * .8) for t in np.linspace(0, 1, 7)]; k.tube(b_, list(np.linspace(.055, .015, 7)), P(['#7fae3f', '#a5bf4e'][i % 2], .5), 7); [k.leaves(b_[j], (.55, .55, .4), 26, .16, ['#6bb04a', '#8cc152', '#4f9e42'], .8) for j in (4, 5, 6)]


# ------------------------------------------------------------ people (stylised, stand on the pavement, never in the way)
def people():
    skin = ['#8d5a3b', '#a56b46', '#6f452c', '#b97d55']; HR = P('#17110f', .4)
    def person(name, seed, kind, top, bot, sk, tache=False, hair='#17110f', scarf=None):
        k = kit(name, seed); S_ = P(skin[sk], .6)
        k.lathe([(0, 0), (.05, .0), (.06, .06), (0, .07)], (0, 0, 1.36), S_, 12); k.sph(.125, (0, -.005, 1.56), S_, 20, (.9, 1, 1.08)); [k.sph(.013, (x * .045, -.118, 1.575), BLK, 8) for x in (1, -1)]; k.sph(.018, (0, -.13, 1.545), S_, 8); k.tube([(-.03, -.118, 1.51), (0, -.124, 1.502), (.03, -.118, 1.51)], .006, P('#a8483f'), 6)
        HR = P(hair, .4)
        if kind in ('salwar', 'hijab'):
            [k.loft([(.06, .05, .055, x * .08, 0, 2.3), (.45, .07, .075, x * .08, 0, 2.3), (.7, .08, .09, x * .07, 0, 2.3)], P(bot, .7), 16, 3) for x in (1, -1)]; [k.box((.09, .24, .06), (x * .085, -.045, .03), P('#8a5a33', .6), b=.028, seg=2) for x in (1, -1)]
            k.loft([(.42, .21, .17, 0, 0, 2.2), (.7, .185, .145, 0, 0, 2.2), (.98, .135, .105, 0, 0, 2.2), (1.2, .16, .115, 0, -.005, 2.3), (1.34, .15, .085, 0, 0, 2.3), (1.4, .05, .05, 0, 0, 2)], P(top, .65), 26, 4); k.loft([(.42, .216, .176, 0, 0, 2.2), (.47, .212, .172, 0, 0, 2.2)], St('#e8b53a', .4, .6), 26, 1, cap=False)
            if kind == 'hijab': k.sph(.152, (0, .012, 1.565), P(scarf, .75), 20, (.93, .98, 1.08)); k.patch((0, .004, 1.555), (.145, .152, .16), 38, 42, S_, 22, 4, 1.03, 2.2); [k.sph(.013, (x * .045, -.158, 1.575), BLK, 8) for x in (1, -1)]; k.tube([(-.03, -.156, 1.505), (0, -.161, 1.497), (.03, -.156, 1.505)], .006, P('#a8483f'), 6); k.loft([(1.22, .16, .125, 0, 0, 2.2), (1.36, .14, .11, 0, 0, 2.2), (1.45, .1, .1, 0, .005, 2.1)], P(scarf, .75), 22, 3)
            else: k.sph(.138, (0, .018, 1.585), HR, 18, (.95, .98, 1.02), lo=-12); k.tube([(0, .12, 1.56), (.02, .17, 1.4), (0, .16, 1.15)], [.05, .045, .02], HR, 10); k.ribbon([((-.13, .1, 1.0), (1, 0, 0)), ((-.13, .1, 1.25), (1, 0, 0)), ((-.1, 0, 1.4), (1, 0, .1)), ((0, -.1, 1.3), (0, 0, 1)), ((.1, 0, 1.4), (1, 0, -.1)), ((.13, .1, 1.25), (1, 0, 0)), ((.13, .1, .95), (1, 0, 0))], .1, P(scarf, .6), thick=.015)
        elif kind == 'saree':
            k.loft([(.02, .2, .19, 0, 0, 2.2), (.5, .17, .15, 0, 0, 2.2), (.85, .165, .13, 0, 0, 2.2), (1.0, .125, .1, 0, 0, 2.2), (1.2, .155, .115, 0, -.005, 2.3), (1.34, .15, .085, 0, 0, 2.3), (1.4, .05, .05, 0, 0, 2)], P(bot, .5), 26, 4); k.loft([(.02, .206, .196, 0, 0, 2.2), (.12, .198, .186, 0, 0, 2.2)], St('#e8b53a', .35, .8), 26, 1, cap=False); [k.box((.022, .02, .8), (-.06 + i * .03, -.165, .42), P(bot, .45), b=.008) for i in range(5)]
            k.ribbon([((-.15, -.09, .98), (.2, 0, 1)), ((-.06, -.135, 1.12), (.2, 0, 1)), ((.07, -.13, 1.27), (.3, 0, 1)), ((.13, -.05, 1.4), (1, 0, .2)), ((.13, .06, 1.38), (1, 0, 0)), ((.14, .13, 1.1), (1, 0, 0)), ((.15, .15, .72), (1, 0, 0))], .17, P(top, .5), thick=.02); k.sph(.135, (0, .022, 1.585), HR, 18, (.95, .95, 1.02), lo=-20); k.sph(.07, (0, .13, 1.53), HR, 14); k.torus(.062, .018, (0, .135, 1.54), P('#ffffff', .8), 12, 6, (80, 0, 0)); k.sph(.01, (0, -.128, 1.615), P('#d5202a'), 8); [k.sph(.015, (x * .115, -.01, 1.51), St('#e8b53a', .3, 1), 8) for x in (1, -1)]
        else:
            if kind == 'lungi': k.loft([(.1, .17, .15, 0, 0, 2.3), (.5, .17, .14, 0, 0, 2.3), (.9, .16, .115, 0, 0, 2.3)], P(bot, .7), 24, 3); [k.loft([(0, .045, .1, x * .08, -.03, 2.4), (.06, .04, .06, x * .08, 0, 2.3), (.2, .04, .045, x * .08, 0, 2.2)], S_, 12, 2) for x in (1, -1)]
            else: [k.loft([(.06, .055, .06, x * .085, 0, 2.3), (.45, .062, .07, x * .085, 0, 2.3), (.88, .085, .1, x * .07, 0, 2.3)], P(bot, .75), 16, 3) for x in (1, -1)]; [k.box((.1, .26, .08), (x * .088, -.045, .04), P('#f3f3f3' if 'tech' in kind else '#3a241a', .6), b=.035, seg=2) for x in (1, -1)]
            k.loft([(.84, .16, .115, 0, 0, 2.5), (1.0, .165, .12, 0, 0, 2.5), (1.25, .2, .12, 0, 0, 2.5), (1.36, .14, .085, 0, 0, 2.4), (1.4, .055, .055, 0, 0, 2)], P(top, .75), 24, 4); k.sph(.136, (0, .015, 1.59), HR, 18, (.93, .98, 1.02), lo=-5)
            if kind == 'womantech': k.sph(.142, (0, .02, 1.585), HR, 18, (.95, 1, 1.03), lo=-25); k.tube([(0, .12, 1.63), (0, .2, 1.58), (0, .19, 1.38)], [.045, .05, .018], HR, 10); k.box((.05, .01, .07), (.0, -.13, 1.08), P('#ffffff'), b=.005); k.tube([(-.07, -.09, 1.36), (0, -.125, 1.12), (.07, -.09, 1.36)], .005, P('#d81b60'), 5); k.box((.24, .12, .34), (0, .17, 1.16), P('#5a2a55', .8), b=.05, seg=2)
            elif kind != 'tech' and tache: k.tube([(-.05, -.124, 1.525), (0, -.132, 1.533), (.05, -.124, 1.525)], [.008, .013, .008], HR, 6)
            elif kind == 'tech': k.box((.15, .012, .045), (0, -.128, 1.575), BLK, b=.01); k.box((.05, .01, .07), (.0, -.13, 1.08), P('#ffffff'), b=.005); k.tube([(-.07, -.09, 1.36), (0, -.125, 1.12), (.07, -.09, 1.36)], .005, P('#1746a2'), 5); k.box((.24, .12, .34), (0, .16, 1.18), P('#2a3a55', .8), b=.05, seg=2)
        up = seed % 3
        for x in (1, -1):
            sh = Vector((x * .19, 0, 1.31)); A = {0: [(x * .24, -.02, 1.08), (x * .23, -.12, .88)], 1: [(x * .25, -.06, 1.1), (x * .14, -.26, 1.14)] if x > 0 else [(x * .24, 0, 1.08), (x * .22, -.08, .86)], 2: [(x * .3, -.03, 1.42), (x * .3, -.08, 1.68)] if x > 0 else [(x * .24, 0, 1.08), (x * .22, -.08, .86)]}[up]
            k.tube([sh, A[0]], [.056, .046], P(top, .75), 10); k.tube([A[0], A[1]], [.04, .03], S_, 10); k.sph(.043, A[1], S_, 10)
            if up == 1 and x > 0: k.box((.075, .012, .15), (A[1][0], A[1][1] - .02, A[1][2] + .06), BLK, (-20, 0, 0), b=.01)
    person('ppl1', 1, 'saree', '#c2185b', '#0d6b5e', 0); person('ppl2', 2, 'saree', '#ffb703', '#8e1450', 1); person('ppl3', 3, 'shirt', '#f4efe4', '#3b4a5a', 2); person('ppl4', 4, 'tech', '#2e86ab', '#2b2f3a', 3); person('ppl5', 5, 'lungi', '#ffffff', '#e8e0d0', 0); person('ppl6', 6, 'saree', '#e4572e', '#3b2a8c', 3); person('ppl7', 7, 'tech', '#7ac74f', '#4b4f5a', 1); person('ppl8', 8, 'shirt', '#d9695a', '#20242c', 2, True); person('ppl9', 9, 'womantech', '#f2b632', '#2f4a78', 1); person('ppl10', 10, 'hijab', '#2a7f86', '#e9e2d2', 3, scarf='#d98aa6'); person('ppl11', 11, 'salwar', '#7a3fa0', '#f1e6cf', 0, scarf='#f2b632'); person('ppl12', 12, 'womantech', '#ff7a5a', '#20242c', 2); person('ppl13', 13, 'shirt', '#9db8d9', '#5a5346', 1, hair='#c9c5bd'); person('ppl14', 14, 'tech', '#e8edf2', '#3a3f4c', 0)


# ------------------------------------------------------------ stalls and street furniture
def umbrella(k, x, y, z, r, c1, c2):
    n = 8
    for i in range(n):
        a, b_ = 2 * pi * i / n, 2 * pi * (i + 1) / n; m = (a + b_) / 2; rg = [(r * q, .5 * (1 - q ** 1.8)) for q in (0, .35, .7, 1.)]
        for s in (1, -1):
            v = [(x, y, z + .5 - .01 * (s < 0))] + [(x + q * cos(t), y + q * sin(t), z + h - .01 * (s < 0)) for q, h in rg[1:] for t in (a, m, b_)]
            f = [(0, 1, 2), (0, 2, 3)] + [q for j in range(2) for q in ((1 + j * 3, 4 + j * 3, 5 + j * 3, 2 + j * 3), (2 + j * 3, 5 + j * 3, 6 + j * 3, 3 + j * 3))]; k.commit(v, f if s > 0 else [q[::-1] for q in f], P([c1, c2][i % 2], .8))
    k.tube([(x, y, 0), (x, y, z + .6)], .025, CHR, 8)
def cartbase(k, c, c2, w=1.9, d=1.0):
    k.box((w, d, .5), (0, 0, .75), P(c, .5), b=.04, seg=2); k.box((w + .12, d + .12, .06), (0, 0, 1.02), P(c2, .4), b=.02); [k.box((w * .28, .02, .34), (x * w * .32, -d / 2 - .01, .75), P(c2, .5), b=.02) for x in (-1, 0, 1)]
    for x in (-1, 1): k.torus(.34, .035, (x * w * .33, -d / 2 - .06, .36), P('#20222a', .6), 22, 8, (90, 0, 0)); k.torus(.34, .035, (x * w * .33, d / 2 + .06, .36), P('#20222a', .6), 22, 8, (90, 0, 0)); [k.tube([(x * w * .33 - .32 * cos(a), -d / 2 - .06, .36 - .32 * sin(a)), (x * w * .33 + .32 * cos(a), -d / 2 - .06, .36 + .32 * sin(a))], .012, P('#d81b60'), 5) for a in np.arange(5) * pi / 5]
def stalls():
    k = kit('dosacart', 81); cartbase(k, '#b3261e', '#ffd98a'); k.cyl(.36, .05, (-.45, 0, 1.08), BLK, 24); k.cyl(.3, .015, (-.45, 0, 1.115), P('#e0a24a', .6), 24); k.cyl(.12, .012, (-.42, .02, 1.125), P('#f5d27a', .5), 14); [k.lathe([(0, 0), (.12, 0), (.14, .2), (.15, .21), (0, .24)], (.12 + i * .3, .12, 1.05), St('#d9b36a', .22, 1), 14) for i in range(3)]; [k.sph(.05, (.2 + i * .1, -.28, 1.09), P(['#c8322a', '#7ac74f', '#f2b632'][i % 3]), 8) for i in range(6)]
    [k.box((.05, .05, 1.35), (x, y, 1.7), P('#ffd98a')) for x in (-.9, .9) for y in (-.45, .45)]; awning(k, 0, 2.62, 2.1, .9, '#b3261e', '#fff1c7'); k.M = T(0, .02, 0) @ R(0, 0, 180); awning(k, 0, 2.62, 2.1, .7, '#b3261e', '#fff1c7'); k.M = Matrix.Identity(4); k.panel(1.7, .565, (0, -.47, 2.0 + .28), sign('dosacart')); k.box((.1, .1, .1), (0, 0, 2.3), LAMP, b=.03)
    k = kit('coconutcart', 82); cartbase(k, '#1f7a3d', '#f7e8b8'); g = k.rng
    for l, (nx, ny) in enumerate(((7, 4), (6, 3), (5, 2), (3, 1))): [k.sph(.135, ((i - (nx - 1) / 2) * .25, (j - (ny - 1) / 2) * .24, 1.16 + l * .19), P(['#6fae3a', '#86bd45', '#5d9a35', '#d99a3a'][int(g.random() * 4)], .55), 12, (1, 1, 1.18), (g.random() * 40, g.random() * 40, 0)) for i in range(nx) for j in range(ny)]
    umbrella(k, .85, .5, 2.1, 1.35, '#1f7a3d', '#fff6d6'); k.panel(1.5, .5, (0, -.575, .75), sign('tender'))
    k = kit('flowerstall', 83); g = k.rng; [k.box((2.0, .5, .08), (0, .35 - i * .36, .85 - i * .28), WOOD2, b=.02) for i in range(3)]; [k.box((.07, .07, 2.4), (x, .5, 1.2), WOOD) for x in (-.95, .95)]
    for r in range(3):
        for i in range(5): x, y, z = -.8 + i * .4, .35 - r * .36, .95 - r * .28; c = ['#ff8c1a', '#ffd83b', '#ffffff', '#d5202a', '#ff5fa2'][(i + r) % 5]; k.lathe([(.12, 0), (.17, .12), (.15, .12), (0, .1)], (x, y, z - .05), P('#b98a55', .9), 12); [k.sph(.05, (x + .1 * cos(a) * q, y + .1 * sin(a) * q, z + .1 + .05 * (1 - q)), P(c, .85), 7) for q in (.35, 1.) for a in np.arange(7) * .9]
    for i in range(9): [k.sph(.045, (-.85 + i * .21, .1, 2.2 - j * .085), P(['#ff8c1a', '#ffffff', '#ffd83b'][i % 3], .85), 7) for j in range(8 + (i * 3) % 5)]
    k.tube([(-1, .1, 2.24), (1, .1, 2.24)], .025, WOOD, 6); k.box((2.1, .9, .05), (0, .2, 2.42), P('#1f7a3d'), (8, 0, 0), b=.01); k.panel(1.5, .384, (0, -.28, 2.52), sign('flower'))
    k = kit('coffeestall', 84); k.box((1.9, 1.3, 1.05), (0, 0, .53), P('#4b2a18', .5), b=.04); k.box((2.05, 1.45, .06), (0, 0, 1.08), P('#e8dcc4', .3), b=.02); [k.box((.08, .08, 1.35), (x, y, 1.75), P('#4b2a18')) for x in (-.9, .9) for y in (-.6, .6)]; k.box((2.2, 1.6, .5), (0, 0, 2.6), P('#4b2a18', .5), b=.05); k.panel(1.5, .5, (0, -.81, 2.6), sign('chai')); k.lathe([(0, 0), (.2, 0), (.22, .5), (.16, .6), (.06, .66), (0, .7)], (-.5, .1, 1.1), St('#d8b48a', .15, 1), 20); [k.lathe([(0, 0), (.05, 0), (.065, .12), (0, .115)], (-.05 + (i % 4) * .19, -.25 + (i // 4) * .22, 1.11), St('#d8b48a', .15, 1), 12) for i in range(8)]; k.box((1.6, .1, .06), (0, 0, 2.3), LAMP, b=.02)
    k = kit('fruitstall', 85); g = k.rng; k.box((2.2, 1.2, .7), (0, 0, .35), P('#2e86ab', .7), b=.03)
    for i in range(5): x = -.88 + i * .44; c = ['#ff8c1a', '#e02d2d', '#ffd83b', '#7ac74f', '#8e44ad'][i]; k.box((.42, 1.15, .1), (x, -.05, .78), WOOD2, (14, 0, 0), b=.02); [k.sph(.07, (x + (q % 4 - 1.5) * .1, -.5 + (q // 4) * .14, .82 + (q // 4) * .035 + g.random() * .03), P(c, .4), 9) for q in range(28)]
    umbrella(k, 0, .4, 2.2, 1.5, '#e4572e', '#ffd83b')
def furniture():
    k = kit('lamp', 91); k.lathe([(.16, 0), (.16, .5), (.08, .6), (.06, 7)], (0, 0, 0), P('#2b3440', .4), 12); k.tube([(0, 0, 6.8), (0, -.6, 7.5), (0, -1.9, 7.6)], .05, P('#2b3440', .4), 8); k.box((.3, .8, .1), (0, -2.0, 7.56), P('#2b3440', .4), b=.03); k.box((.22, .66, .03), (0, -2.0, 7.5), LAMP); k.panel(.8, .4, (0, -.08, 4.4), sign('b_coffee')); k.panel(.8, .4, (0, .08, 4.4), sign('b_coffee'), 180)
    k = kit('oldlamp', 92); C = P('#1f3d34', .4); k.lathe([(.22, 0), (.24, .15), (.12, .3), (.08, .5), (.06, 2.9), (.1, 3.0), (.05, 3.1)], (0, 0, 0), C, 14); k.tube([(-.55, 0, 3.05), (-.3, 0, 3.2), (0, 0, 3.0), (.3, 0, 3.2), (.55, 0, 3.05)], .03, C, 7)
    for x in (-.55, .55, 0): z = 3.1 if x else 3.35; k.sph(.17, (x, 0, z + .12), St('#fff0cf', e=5, night=True), 14); k.lathe([(.1, 0), (.12, .04), (0, .14)], (x, 0, z + .27), C, 10)
    k = kit('pole', 93); k.box((.2, .2, 8), (0, 0, 4), CONC2, b=.03); [k.box((1.8, .1, .1), (0, 0, z), STEEL) for z in (7.2, 7.7)]; [k.cyl(.05, .16, (x, 0, z + .13), P('#7a3d20', .3), 8) for x in (-.8, -.3, .3, .8) for z in (7.2, 7.7)]; k.lathe([(0, 0), (.24, 0), (.26, .7), (.2, .8), (0, .82)], (0, -.36, 5.6), P('#8f989f', .5), 14); [k.torus(.22, .02, (0, .14, 5.0 + i * .06), BLK, 14, 4, (90, 0, 0)) for i in range(4)]; k.panel(.5, .25, (0, -.11, 2.4), sign('b_startup'))
    k = kit('cables', 94); [k.tube([(-.8 + i * .5, y, 7.4 - (.9 + .15 * i) * (1 - (2 * (y / 20) - 0) ** 2 * 1.) if abs(y) < 10 else 7.4) for y in np.linspace(-10, 10, 13)], .014, BLK, 4) for i in range(4)]
    k = kit('traffic', 95); k.lathe([(.12, 0), (.08, .3), (.07, 4.6)], (0, 0, 0), P('#ffcf3a'), 10); k.tube([(0, 0, 4.4), (0, -.0, 4.9), (2.6, 0, 5.1)], .06, P('#ffcf3a'), 8); [(k.box((.36, .3, 1.05), (x, -.05, z), BLK, b=.05), [k.sph(.12, (x, -.2, z + .32 - i * .32), St(['#ff2a1a', '#ffb01a', '#1aff6a'][i], e=[.15, .15, 3.5][i]), 12, (1, .4, 1)) for i in range(3)]) for x, z in ((0, 3.6), (2.5, 5.0))]
    k = kit('busstop', 96); k.box((4, 1.5, .14), (0, .3, 2.75), P('#1746a2', .4), b=.05); [k.box((.1, .1, 2.7), (x, .85, 1.35), CHR) for x in (-1.8, 0, 1.8)]; k.box((3.6, .05, 1.7), (0, .88, 1.4), St('#a8c8d4', .08, .3)); k.box((3.2, .42, .07), (0, .6, .5), St('#c9ced6', .3, .9), b=.02); k.panel(2.4, .8, (0, -.47, 2.98 + .15), sign('busstop')); k.box((2.5, .08, .86), (0, -.42, 3.13), P('#1746a2')); k.box((3.4, .1, .04), (0, .2, 2.66), LAMP)
    k = kit('bench', 97); [k.box((1.8, .1, .05), (0, -.15 + i * .13, .48), WOOD2, b=.015) for i in range(4)]; [k.box((1.8, .05, .1), (0, .32, .65 + i * .14), WOOD2, (-12, 0, 0), b=.015) for i in range(3)]; [k.tube([(x, -.18, 0), (x, -.2, .45), (x, .28, .45), (x, .38, 1.0)], .03, P('#1f3d34', .4), 7) for x in (-.75, .75)]; [k.tube([(x, .3, 0), (x, .28, .45)], .03, P('#1f3d34', .4), 7) for x in (-.75, .75)]
    k = kit('bin', 98); k.lathe([(.2, 0), (.26, .7), (.28, .72), (.28, .78), (.1, .92), (0, .93)], (0, 0, 0), P('#1f8a4c', .5), 16); k.box((.2, .02, .12), (0, -.255, .62), BLK, b=.01)
    k = kit('billboard', 99); [k.cyl(.12, 6, (x, 0, 3), STEEL, 10) for x in (-2, 2)]; k.box((7.2, .3, 3.7), (0, 0, 7.6), STEEL, b=.05); k.panel(7, 3.5, (0, -.17, 7.6), sign('b_dosa')); [k.tube([(x, -.1, 5.7), (x, -1.0, 5.5)], .03, STEEL, 6) for x in (-2, 0, 2)]; [k.box((.4, .2, .12), (x, -1.0, 5.52), LAMP, b=.03) for x in (-2, 0, 2)]
    k = kit('billboard2', 100); [k.cyl(.12, 6, (x, 0, 3), STEEL, 10) for x in (-2, 2)]; k.box((7.2, .3, 3.7), (0, 0, 7.6), STEEL, b=.05); k.panel(7, 3.5, (0, -.17, 7.6), sign('b_rain')); [k.box((.4, .2, .12), (x, -1.0, 5.52), LAMP, b=.03) for x in (-2, 0, 2)]; [k.tube([(x, -.1, 5.7), (x, -1.0, 5.5)], .03, STEEL, 6) for x in (-2, 0, 2)]
    k = kit('fence', 101); C = P('#1f3d34', .4); [k.box((.03, .03, 1.2), (-1.95 + i * .16, 0, .8), C) for i in range(25)]; [k.lathe([(.03, 0), (0, .1)], (-1.95 + i * .16, 0, 1.4), St('#e8b53a', .3, 1), 5) for i in range(25)]; [k.box((4, .05, .05), (0, 0, z), C) for z in (.35, 1.25)]; k.box((4, .3, .25), (0, 0, .12), P('#cfc3ad'), b=.03); k.box((.3, .3, 1.5), (-2, 0, .75), P('#cfc3ad'), b=.04); k.sph(.16, (-2, 0, 1.6), P('#e6dcc8'), 12)
    k = kit('wallcompound', 102); k.box((8, .24, 2), (0, 0, 1), P('#d8a86a'), b=.03); k.box((8.1, .4, .14), (0, 0, 2.05), P('#f3e6cf'), b=.03); [k.panel(1.6, .8, (-3 + i * 2, -.13, 1.15), sign(n)) for i, n in enumerate(('b_silk', 'b_startup', 'b_dosa', 'b_robot'))]; [k.box((.36, .36, 2.3), (x, 0, 1.15), P('#f3e6cf'), b=.03) for x in (-4,)]
    k = kit('rangoli', 103); 
    for r, n, c in ((.95, 16, '#ffffff'), (.72, 12, '#ff5fa2'), (.5, 8, '#ffd83b'), (.28, 6, '#ff8c1a')):
        [k.lathe([(0, 0), (r * 2.4 / n, 0)], (r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), .012 + r * .004), P(c, .95), 10) for i in range(n)] 
    for f in range(len(k.f)): k.f[f] = k.f[f]
    k = kit('stringlights', 104); n = 22; [k.sph(.055, (-6 + 12 * i / n, 0, 5.4 - 1.0 * sin(pi * i / n)), St(['#ffe08a', '#ff7a5a', '#8affc0', '#7ad0ff'][i % 4], e=4), 7) for i in range(n + 1)]; k.tube([(-6 + 12 * i / n, 0, 5.46 - 1.0 * sin(pi * i / n)) for i in range(n + 1)], .012, BLK, 4)
    k = kit('bunting', 105); n = 26; [k.commit([(-6 + 12 * i / n - .16, 0, 5.6 - .7 * sin(pi * i / n)), (-6 + 12 * i / n + .16, 0, 5.6 - .7 * sin(pi * i / n)), (-6 + 12 * i / n, 0, 5.2 - .7 * sin(pi * i / n))], [(0, 1, 2), (2, 1, 0)], P(['#ffd500', '#d5202a'][i % 2], .8)) for i in range(n + 1)]; k.tube([(-6 + 12 * i / n, 0, 5.61 - .7 * sin(pi * i / n)) for i in range(n + 1)], .012, BLK, 4)
    k = kit('marigoldarch', 106); [k.box((.22, .22, 5), (s * 5, 0, 2.5), WOOD, b=.03) for s in (1, -1)]; [[k.sph(.085, (s * 5 + .17 * cos(a * 1.9), .17 * sin(a * 1.9), .1 + a * .13), P(['#ff8c1a', '#ffd83b'][a % 2], .85), 6) for a in range(37)] for s in (1, -1)]
    for q in range(5): [k.sph(.1, (-5 + 2 * q + 2 * i / 10, 0, 5 - .55 * sin(pi * i / 10)), P(['#ff8c1a', '#ffd83b', '#ffffff'][(i + q) % 3], .85), 7) for i in range(11)]; [k.sph(.08, (-4 + 2 * q, 0, 4.4 - j * .13), P(['#ff8c1a', '#2f8f3a'][j % 2], .85), 6) for j in range(6)]
    k = kit('gantry', 107); [k.box((.3, .3, 7), (s * 5.3, 0, 3.5), STEEL, b=.04) for s in (1, -1)]; [k.box((10.9, .14, .14), (0, y, z), STEEL) for y in (-.2, .2) for z in (6.2, 7.0)]; [k.tube([(-5.2 + i * .8, 0, 6.2), (-4.8 + i * .8, 0, 7), (-4.4 + i * .8, 0, 6.2)], .035, STEEL, 5) for i in range(13)]
    for n in ('mg', 'metro', 'park', 'market', 'tech', 'mysuru', 'hampi', 'mlr'): k = kit('sgn_' + n, 110); k.box((4.3, .12, 1.45), (0, 0, 0), St('#d9dde2', .4, .5), b=.05); k.panel(4.1, 1.31, (0, -.07, 0), sign('s_' + n)); k.box((3.9, .2, .05), (0, -.4, .8), LAMP); 
    for n in ('arrowL', 'arrowR'): k = kit(n, 111); k.box((1.4, .1, 1.4), (0, 0, 0), BLK, b=.04); k.panel(1.3, 1.3, (0, -.06, 0), sign(n))


# ------------------------------------------------------------ obstacles
def obstacles():
    Y = P('#ffc800', .45)
    k = kit('barricade', 121); [k.box((.07, .5, .06), (x, 0, .03), Y) for x in (-.85, .85)]; [k.box((.06, .06, .95), (x, 0, .5), Y) for x in (-.85, .85)]; [k.box((1.95, .06, .06), (0, 0, z), Y) for z in (.14, .95)]; k.box((1.9, .04, .5), (0, 0, .62), P('#ffffff', .5), b=.01); k.panel(1.88, .235, (0, -.03, .78), sign('chev')); k.panel(1.0, .256, (0, -.03, .5), sign('work')); k.panel(1.88, .235, (0, .03, .78), sign('chev'), 180); [k.sph(.06, (x, 0, 1.03), St('#ff3a1a', e=3), 10) for x in (-.8, .8)]
    k = kit('cone', 122); k.box((.42, .42, .05), (0, 0, .025), P('#22242a'), b=.015); k.lathe([(.16, 0), (.1, .27), (.085, .34), (.04, .62), (.03, .64), (0, .64)], (0, 0, .05), P('#ff5a14', .5), 18); k.lathe([(.107, 0), (.085, .12)], (0, 0, .29), P('#ffffff', .3), 18, cap=False)
    k = kit('pothole', 123); g = k.rng; k.lathe([(0, .012), (.62, .014), (.7, .02)], (0, 0, 0), St('#3a2a1e', .04, .1), 18, cap=False, sx=1.25); 
    for i in range(22): a = 2 * pi * i / 22; k.box((.26 + g.random() * .16, .2 + g.random() * .12, .12 + g.random() * .12), (.98 * cos(a), .8 * sin(a), .04), P('#4a4a4e', .95, jit=.2), (g.random() * 40 - 20, g.random() * 40 - 20, math.degrees(a)), b=.03)
    for x in (-1, 1): k.M = T(x * .95, -.55, 0); k.lathe([(.16, 0), (.1, .27), (.04, .62), (0, .64)], (0, 0, .03), P('#ff5a14', .5), 14); k.lathe([(.107, 0), (.085, .12)], (0, 0, .27), P('#ffffff', .3), 14, cap=False)
    k.M = Matrix.Identity(4); k.tube([(-.95, -.55, .56), (0, -.55, .47), (.95, -.55, .56)], .022, P('#ffc800'), 6)
    k = kit('crates', 124); g = k.rng
    for i, (x, z, c) in enumerate(((-.62, 0, '#e02d2d'), (0.02, 0, '#7ac74f'), (.66, 0, '#ff8c1a'), (-.3, .36, '#8e44ad'), (.36, .36, '#ffd83b'))): [k.box((.6, .03, .09), (x, y, z + .07 + q * .12), WOOD2, b=.008) for y in (-.24, .24) for q in range(3)]; [k.box((.03, .5, .09), (x + s * .29, 0, z + .07 + q * .12), WOOD2, b=.008) for s in (1, -1) for q in range(3)]; [k.sph(.075, (x - .2 + (q % 4) * .135, -.15 + (q // 4) * .15, z + .33 + g.random() * .04), P(c, .45), 9) for q in range(12)]
    k = kit('sacks', 125); [k.loft([(0, .3, .2, 0, 0, 3), (.1, .34, .24, 0, 0, 2.8), (.34, .33, .23, 0, 0, 2.8), (.5, .2, .14, 0, 0, 2.4), (.56, .08, .05, 0, 0, 2), (.62, .13, .08, 0, 0, 2)], P(['#cdb287', '#d9c19a', '#bfa273'][i % 3], .95), 18, 3, T(x, y, z) @ R(0, ry, i * 20)) for i, (x, y, z, ry) in enumerate(((-.65, 0, 0, 0), (0, .05, 0, 0), (.65, 0, 0, 0)))]; [k.lathe([(0, .5), (.2, .5), (.17, .56), (0, .62)], (x, 0, 0), P(c, .9), 14) for x, c in ((-.65, '#d5202a'), (.65, '#e8b53a'))]
    k = kit('planter', 126); k.box((2.0, .7, .5), (0, 0, .25), P('#cfc3ad'), b=.05); k.leaves((0, 0, .62), (.98, .34, .3), 150, .1, ['#3f8f3a', '#57a043', '#7cbf4d'], .2, .85); k.leaves((0, 0, .68), (.98, .34, .3), 40, .07, ['#ff4f8b', '#ffd23f', '#ffffff'], .2, 1.)
    k = kit('trackbox', 127); k.box((1.9, .6, .62), (0, 0, .31), P('#ffcf1a', .5), b=.05); k.panel(1.8, .225, (0, -.305, .42), sign('chev')); k.box((.1, .1, .2), (.75, 0, .7), St('#ff3a1a', e=3), b=.03)
    k = kit('luggage', 128); [(k.box((w, .34, h), (x, 0, h / 2 + .06), P(c, .5), b=.06, seg=2), k.tube([(x - .1, 0, h + .06), (x - .1, 0, h + .18), (x + .1, 0, h + .18), (x + .1, 0, h + .06)], .014, BLK, 6), [k.box((.03, .35, h * .86), (x + q * w * .22, 0, h / 2 + .06), P('#ffffff', .5), b=.01) for q in (-1, 1)]) for x, w, h, c in ((-.66, .5, .66, '#d81b60'), (0, .62, .5, '#1746a2'), (.66, .5, .7, '#ffb000'))]
    k = kit('log', 129); k.tube([(-1.05, 0, .32), (-.3, .05, .34), (.4, -.03, .31), (1.05, .02, .33)], [.3, .28, .27, .25], P('#6b4c34', .95), 14); [k.lathe([(0, 0), (.2, 0), (.21, .01)], (x, .0, .32), P('#d2a878', .9), 14, (0, 90, 0)) for x in (-1.06, 1.06)]; k.leaves((.5, 0, .62), (.3, .3, .16), 40, .08, ['#57a043', '#7cbf4d'], .2)
    # --- slide under: clear below 1.1 m
    k = kit('boom', 131); k.box((.36, .36, 1.2), (-1.05, 0, .6), P('#ff5a14', .5), b=.04); k.box((.3, .3, .1), (-1.05, 0, 1.24), St('#ff3a1a', e=3), b=.03); k.box((2.2, .1, .2), (.1, 0, 1.3), P('#ffffff', .4), b=.03); [k.box((.26, .11, .205), (-.8 + i * .5, 0, 1.3), P('#d5202a', .4), b=.03) for i in range(5)]; k.box((.1, .1, 1.3), (1.12, 0, .65), P('#8f989f')); k.box((1.5, .04, .42), (.1, 0, 1.66), P('#ffd500'), b=.02); k.panel(1.46, .37, (.1, -.025, 1.66), sign('work')); [k.box((.05, .05, .5), (x, 0, 1.5), STEEL) for x in (-.5, .7)]
    k = kit('garland', 132); [k.tube([(x, 0, 0), (x, 0, 2.5)], .05, WOOD2, 8) for x in (-1.1, 1.1)]; k.tube([(-1.15, 0, 2.45), (1.15, 0, 2.45)], .05, WOOD2, 8)
    for i in range(12): x = -1.0 + i * .182; [k.sph(.066, (x, 0, 2.36 - j * .118), P([['#ff8c1a', '#ffd83b'], ['#ffffff', '#ffffff'], ['#d5202a', '#ff8c1a']][i % 3][j % 2], .85), 7) for j in range(9 + (i % 2) * 2)]
    k = kit('scaffold', 133); [k.tube([(x, y, 0), (x, y, 3)], .04, P('#c9a227', .5), 8) for x in (-1.1, 1.1) for y in (-.35, .35)]; [k.tube([(-1.2, y, z), (1.2, y, z)], .035, P('#c9a227', .5), 8) for y in (-.35, .35) for z in (1.25, 2.6)]; k.box((2.3, .8, .08), (0, 0, 1.32), WOOD2, b=.01); k.box((2.2, .05, .95), (0, -.36, 1.85), P('#1a7f5a', .9)); k.panel(2.0, .512, (0, -.39, 1.86), sign('work')); [k.lathe([(0, 0), (.13, 0), (.17, .26), (0, .25)], (x, .1, 1.36), P(c), 12) for x, c in ((-.6, '#8f989f'), (.5, '#e02d2d'))]
    k = kit('pipe', 134); [k.box((.3, .5, 1.25), (s * 1.0, 0, .62), CONC, b=.03) for s in (1, -1)]; [k.lathe([(.26, -1.2), (.26, 1.2)], (0, y, 1.5), P(c, .4), 18, (0, 90, 0)) for y, c in ((-.0, '#1746a2'),)]; [k.lathe([(.32, -.06), (.32, .06)], (x, 0, 1.5), P('#ffcf1a', .4), 18, (0, 90, 0)) for x in (-.8, 0, .8)]; k.box((1.6, .04, .4), (0, -.29, 1.5), P('#ffd500')); k.panel(1.5, .19, (0, -.32, 1.5), sign('chev'))
    k = kit('branch', 135); k.tube([(-1.4, .1, 0), (-1.2, .05, .9), (-.7, 0, 1.45), (.2, 0, 1.55), (1.5, .1, 1.5)], [.26, .22, .19, .16, .1], P('#6b4c34', .95), 12); [k.leaves((x, 0, z), (.45, .4, .36), 80, .13, ['#3f8f3a', '#57a043', '#7cbf4d'], .5) for x, z in ((-.6, 1.9), (.1, 1.98), (.75, 1.9), (1.2, 1.7))]; [k.tube([(x, 0, 1.5), (x + .05, .05, 1.24)], .025, P('#6b4c34'), 5) for x in (-.2, .5)]
    k = kit('laundry', 136); [k.tube([(x, 0, 0), (x, 0, 2.4)], .045, WOOD, 8) for x in (-1.15, 1.15)]; k.tube([(-1.15, 0, 2.3), (0, 0, 2.2), (1.15, 0, 2.3)], .012, BLK, 5); [k.box((.42, .03, .98 - .1 * (i % 2)), (-.84 + i * .42, 0, 1.76 + .04 * (i % 2)), P(c, .9), (0, 0, (-1) ** i * 6), b=.01) for i, c in enumerate(('#c2185b', '#ffffff', '#2e86ab', '#ffb703', '#1f7a3d'))]; [k.box((.42, .034, .1), (-.84 + i * .42, 0, 1.34), St('#e8b53a', .4, .6), (0, 0, (-1) ** i * 6)) for i in (0, 4)]
    # --- full blocks
    k = kit('jersey', 141); k.prism([(-1.05, 0), (1.05, 0), (1.05, .25), (.98, .4), (.95, 1.9), (-.95, 1.9), (-.98, .4), (-1.05, .25)], .5, CONC); k.box((2.0, .08, 1.0), (0, -.27, 1.3), P('#ffffff'), b=.02); k.panel(1.95, .95, (0, -.32, 1.3), sign('b_robot'))
    k = kit('hoardblock', 142); k.box((2.15, .3, 2.6), (0, 0, 1.4), P('#1f6fb5', .55), b=.03); [k.box((.12, .06, 2.5), (x, -.16, 1.4), P('#ffffff', .5)) for x in (-1, -.33, .33, 1)]; k.panel(1.9, .487, (0, -.2, 1.9), sign('work')); k.panel(1.0, 1.0, (0, -.2, 1.05), sign('slow')); [k.box((.5, .9, .3), (x, 0, .15), CONC, b=.04) for x in (-.7, .7)]; [k.sph(.08, (x, 0, 2.78), St('#ff3a1a', e=3), 10) for x in (-.95, .95)]
    k = kit('kiosk', 143); k.box((2.0, 1.4, 2.3), (0, 0, 1.15), P('#f4f4f0', .5), b=.06); k.box((1.6, .06, .9), (0, -.7, 1.55), St('#4a3a28', .6)); k.box((1.5, .05, .8), (0, -.69, 1.55), St('#ffe9b0', e=1.5)); [k.box((.22, .1, .3), (-.55 + i * .27, -.7, 1.32), P(GOODS[i]), b=.02) for i in range(5)]; k.box((2.3, 1.8, .14), (0, -.1, 2.4), P('#1746a2', .5), b=.04); k.panel(1.9, .487, (0, -.93, 2.68), sign('coffee')); k.box((1.96, .1, .55), (0, -.86, 2.68), P('#4b2a18')); k.box((1.9, .4, .08), (0, -.82, 1.08), P('#c9ced6', .3), b=.02)
    # --- water-filled dig, grind rail, wall-run hoarding (all along Y)
    k = kit('pit', 151); L = 14; g = k.rng; k.box((7.3, L, .04), (0, 0, .012), St('#5a4028', .06, .05)); 
    for s in (1, -1): [k.box((.4 + g.random() * .3, .5 + g.random() * .4, .16 + g.random() * .14), (s * (3.62 + g.random() * .1), -L / 2 + .3 + i * .55, .05), P('#6b5a48', .95, jit=.25), (g.random() * 30, g.random() * 30, g.random() * 90), b=.04) for i in range(26)]
    for s in (1, -1): [k.box((.4 + g.random() * .3, .4 + g.random() * .3, .16 + g.random() * .12), (-3.5 + i * .5, s * L / 2, .04), P('#6b5a48', .95, jit=.25), (g.random() * 30, g.random() * 30, g.random() * 90), b=.04) for i in range(15)]
    [k.tube([(x, y, -.1), (x + .1, y, .5 + .3 * g.random())], .025, P('#8a4b2a', .8), 5) for x, y in ((g.random() * 6 - 3, g.random() * 12 - 6) for _ in range(20))]; k.panel(2.4, .3, (-2.4, -L / 2 - .1, .5), sign('chevb')); k.panel(2.4, .3, (2.4, -L / 2 - .1, .5), sign('chevb')); k.panel(2.4, .3, (0, -L / 2 - .1, .5), sign('chevb'))
    k = kit('rail', 152); L = 17; k.tube([(0, -L / 2 - 1.3, .08), (0, -L / 2, .85), (0, -L / 2 + .6, .95), (0, L / 2 - .8, .95), (0, L / 2, .7), (0, L / 2 + .6, .1)], .085, St('#ffc02e', .2, .8), 14); [k.box((.12, .12, .9), (0, -L / 2 + .8 + i * 2.2, .45), STEEL, b=.02) for i in range(8)]; [k.torus(.1, .03, (0, -L / 2 + .8 + i * 2.2, .95), St('#00e0ff', e=2.4), 14, 6, (90, 0, 0)) for i in range(8)]
    k = kit('wallrun', 153); L = 18; k.box((.24, L, 3.6), (0, 0, 1.9), P('#1f6fb5', .55), b=.03); [k.box((.3, .14, 3.6), (0, -L / 2 + i * 3, 1.9), P('#ffffff', .5), b=.02) for i in range(7)]
    for s in (1, -1): [k.quad([(s * .135, y0 - .65 * s, 1.3), (s * .135, y0 + .65 * s, 1.3), (s * .135, y0 + .65 * s, 2.6), (s * .135, y0 - .65 * s, 2.6)], sign('up'), rect=None) for y0 in (-6, 0, 6)]; [k.box((.03, L, .08), (s * .14, 0, z), St('#00b4e0', e=.9)) for z in (.75, 3.2)]
    k = kit('ramp', 154); k.prism([(-1.05, 0), (1.05, 0), (1.05, .06), (-1.05, .06)], .1, STEEL)


# ------------------------------------------------------------ Mysuru
def onion(k, x, y, z, r, col, gold=True, rib=0):
    k.lathe([(r * 1.02, 0), (r * 1.06, .12), (r * 1.0, .2), (r * 1.12, r * .5), (r * 1.02, r * .95), (r * .62, r * 1.4), (r * .16, r * 1.72), (.07, r * 2.0)], (x, y, z), P(col, .5), 24); k.lathe([(.06, 0), (r * .15, r * .12), (.05, r * .26), (r * .1, r * .38), (0, r * .75)], (x, y, z + r * 1.86), St('#ffc93c', .2, 1), 10)
def arcade(k, x0, x1, y, z, h, n, col, trim, dark='#4a3a34', lit=True):
    w = (x1 - x0) / n
    k.box((x1 - x0, .12, h), ((x0 + x1) / 2, y + .75, z + h / 2), P(dark)); k.box((x1 - x0 - .4, .1, .1), ((x0 + x1) / 2, y + .5, z + h * .86), WARM)
    for i in range(n + 1): k.lathe([(.2, 0), (.24, .12), (.14, .26), (.13, h * .55), (.21, h * .62)], (x0 + i * w, y, z), P(col), 10)
    for i in range(n):
        x = x0 + (i + .5) * w; m = 9; r = w * .5 - .13; pts = [(x + r * cos(pi * j / m), z + h * .6 + min(h * .3, r * 1.05) * sin(pi * j / m) * (1 + .12 * abs(sin(pi * j / m * 2.5)))) for j in range(m + 1)]
        top = z + h; k.commit([(p, y - .1, q) for p, q in pts] + [(x + (w / 2) * (1 - 2 * j / m), y - .1, top) for j in range(m + 1)], [(j + 1, j, m + 1 + j, m + 2 + j) for j in range(m)], P(col)); k.tube([(p, y - .1, q) for p, q in pts], .05, P(trim), 5)
    k.box((x1 - x0 + .5, .55, .26), ((x0 + x1) / 2, y, z + h), P(trim), b=.05)
def bulbs(k, pts):   # the palace is famous for its lights: they come on after dark
    for p in pts: k.box((.11, .11, .11), p, St('#ffca6a', e=6, night=True))
def mysuru():
    k = kit('mysorepalace', 201); G, T_, D = '#d8c9b4', '#f3e8d2', '#a63a4e'; W_ = 58
    k.box((W_, 15, 1.0), (0, 8, .5), P('#b9a78e'), b=.06); k.box((W_ - 1.4, 12.6, 11.2), (0, 9.4, 6.6), P(G), b=.08)
    for z, h in ((1.0, 4.4), (5.65, 3.7), (9.6, 2.9)): arcade(k, -28, -8.2, 2.3, z, h, 9, G, T_); arcade(k, 8.2, 28, 2.3, z, h, 9, G, T_)
    k.box((16.4, 13.4, 12.4), (0, 8.6, 7.2), P(G), b=.08); arcade(k, -7.6, 7.6, 1.5, 1.0, 5.6, 5, G, T_); arcade(k, -7.6, 7.6, 1.5, 6.9, 5.2, 5, G, T_)
    for i in range(7): k.box((16 - i * .3, .5, .16), (0, -1.6 + i * .5, .08 + i * .16), P(T_ if i % 2 else G)); 
    for x in (-28.4, -8, 8, 28.4):   # corner towers
        k.box((3.0, 3.0, 15.2), (x, 3.0, 7.6), P(T_), b=.1); [window(k, x, z, 1.0, 1.9, 1.48, '#ffffff', arch=True, mull=0, sill=False) for z in (3.4, 7.6, 11.4)]; k.box((3.6, 3.6, .35), (x, 3.0, 15.2), P(G), b=.06)
        [k.lathe([(.13, 0), (.1, 1.9)], (x + a * 1.3, 3 + b_ * 1.3, 15.3), P(T_), 8) for a in (-1, 1) for b_ in (-1, 1)]; k.box((3.4, 3.4, .25), (x, 3, 17.2), P(G), b=.05); onion(k, x, 3, 17.3, 1.5, D)
    for i, (w, h) in enumerate(((9, 4.2), (6.8, 4.0), (4.8, 3.6))):   # central five-storey tower
        z = 13.2 + sum((4.2, 4.0, 3.6)[:i]); k.box((w, w * .85, h), (0, 7.4, z + h / 2), P([G, T_, G][i]), b=.08); k.box((w + .7, w * .85 + .7, .3), (0, 7.4, z + h), P(T_), b=.06); m = 4 - i; [window(k, (j - (m - 1) / 2) * w / m, z + h * .48, w / m * .5, h * .5, 7.4 - w * .425 - .02, '#ffffff', arch=True, mull=0, sill=False) for j in range(m)]; [onion(k, a * w * .46, 7.4 - w * .38, z + h + .15, .55, D) for a in (-1, 1)]
    k.lathe([(2.6, 0), (2.6, .8), (2.9, 1.0), (2.5, 1.1)], (0, 7.4, 25.1), P(T_), 24); onion(k, 0, 7.4, 26.1, 2.4, '#e5b13a')
    B_ = [(x, y, z) for z, y in ((5.45, 1.9), (9.4, 1.9), (12.6, 1.9)) for x in np.arange(-28, 28.1, .8) if abs(x) > 8.6] + [(x, 1.1, z) for z in (6.75, 12.25) for x in np.arange(-7.6, 7.7, .7)] + [(s * w / 2, 7.4 - w * .425 - .1, z + q) for w, z, h in ((9, 13.2, 4.2), (6.8, 17.4, 4.0), (4.8, 21.4, 3.6)) for s in (-1, 1) for q in np.arange(0, h, .6)] + [(x + s * 1.55, 1.44, z) for x in (-28.4, -8, 8, 28.4) for s in (-1, 1) for z in np.arange(1.2, 15, .8)] + [(2.6 * cos(a), 7.4 + 2.6 * sin(a) * -1, 26.1 + .2) for a in np.arange(0, pi, .25)]
    bulbs(k, B_)
    k = kit('mygate', 202)      # royal gateway you run through
    for s in (1, -1):
        k.box((3.6, 3.4, 9.4), (s * 6.9, 0, 4.7), P(T_), b=.1); [window(k, s * 6.9, z, 1.2, 2.0, -1.72, '#ffffff', arch=True, mull=0, sill=False) for z in (2.8, 6.6)]; k.box((4.1, 3.9, .35), (s * 6.9, 0, 9.4), P(G), b=.06); onion(k, s * 6.9, 0, 9.6, 1.5, D)
        for z in (.6, 4.6): k.box((3.9, 3.7, .3), (s * 6.9, 0, z), P(G), b=.05)
    m = 16; pts = [(5.1 * cos(pi * j / m), 5.2 + 3.0 * sin(pi * j / m)) for j in range(m + 1)]
    for y, o in ((-1.2, 0), (1.2, 1)): f = [(j + 1, j, m + 1 + j, m + 2 + j) for j in range(m)]; k.commit([(x, y, z) for x, z in pts] + [(5.1 * (1 - 2 * j / m), y, 10.4) for j in range(m + 1)], f if not o else [q[::-1] for q in f], P(G))
    k.commit([(x, -1.2, z) for x, z in pts] + [(x, 1.2, z) for x, z in pts], [(j, j + 1, m + 2 + j, m + 1 + j) for j in range(m)], P(T_)); k.box((10.6, 2.8, .4), (0, 0, 10.5), P(T_), b=.08); k.panel(4.6, 1.47, (0, -1.24, 9.35), sign('s_mysuru')); [onion(k, x, 0, 10.7, .6, D) for x in (-3.4, 3.4)]; onion(k, 0, 0, 10.7, 1.1, '#e5b13a'); bulbs(k, [(x, -1.3, z) for x, z in pts] + [(x, -1.5, 10.5) for x in np.arange(-5, 5.1, .7)])
    k = kit('church', 203); C = '#cbbfa8'                                   # neo-Gothic twin spires, as at St Philomena's
    k.box((13, 20, 11), (0, 11.5, 5.5), P(C), b=.06); k.prism([(-6.8, 0), (6.8, 0), (0, 5.2)], 20.4, P('#8a5a48'), T(0, 11.5, 11)); k.box((6, 1, 14), (0, 1.2, 7), P(C), b=.05); k.prism([(-3.2, 0), (3.2, 0), (0, 3)], 1.1, P('#e6dcc8'), T(0, 1.2, 14))
    k.lathe([(0, 0), (1.5, 0), (1.5, .1), (0, .12)], (0, .66, 10.4), St('#7a9ad8', e=1.4, night=True), 24, (90, 0, 0)); k.torus(1.55, .16, (0, .66, 10.4), P('#e6dcc8'), 26, 8, (90, 0, 0)); [k.box((.08, .1, 3), (0, .58, 10.4), P('#e6dcc8'), (0, a, 0)) for a in (0, 45, 90, 135)]
    for x, h in ((0, 4.6), (-1.0, 0), (1.0, 0)):
        if h: k.box((2.0, .3, 3.4), (x, .6, 1.7), P('#5a3318'), b=.03); k.prism([(-1.2, 0), (1.2, 0), (0, 1.7)], .4, P('#5a3318'), T(0, .62, 3.4)); k.tube([(-1.3, .5, 0), (-1.3, .5, 3.4), (0, .5, 5.4), (1.3, .5, 3.4), (1.3, .5, 0)], .14, P('#e6dcc8'), 8)
    for x in (-5, 5):
        k.box((3.6, 3.6, 17), (x, 1.6, 8.5), P(C), b=.06); [(window(k, x, z, .9, 2.6, -.22, '#e6dcc8', arch=True, mull=0, sill=False)) for z in (4, 9, 14)]; [k.box((.4, .4, 17.6), (x + a * 1.8, 1.6 + b_ * 1.8, 8.8), P('#e6dcc8'), b=.05) for a in (-1, 1) for b_ in (-1, 1)]; [k.lathe([(.3, 0), (0, 2)], (x + a * 1.8, 1.6 + b_ * 1.8, 17.6), P('#e6dcc8'), 8) for a in (-1, 1) for b_ in (-1, 1)]
        k.lathe([(2.1, 0), (.12, 11), (0, 11.2)], (x, 1.6, 17), P('#b7ab95'), 8); k.box((.1, .1, 1.5), (x, 1.6, 28.8), St('#ffc93c', .2, 1)); k.box((.8, .1, .1), (x, 1.6, 29.1), St('#ffc93c', .2, 1))
    for n, (c, nm, nm2, dm) in enumerate((('#f3e2b0', 'mysilk', 'sandal', D), ('#efd3c2', 'sweets', 'coffee', '#5b8a72'))):   # heritage shop houses
        k = kit(f'my{n+1}', 210 + n); w = 12; body(k, w, 8, 8.6, c, (3.8, 8.5), '#ffffff', True); shop(k, -3, 5.1, name=nm, aw=('#0c5a4a', '#ffe9b0'), kind='silk' if n == 0 else 'food'); shop(k, 3, 5.1, name=nm2, aw=('#8e2f1d', '#fff1c7'))
        for i in range(5): window(k, -4.6 + i * 2.3, 6.1, 1.15, 2.2, 0, '#ffffff', arch=True, shut='#2f6f5e' if n else '#8a4b2a')
        balcony(k, 0, 4.7, 4.8, 1.0, '#ffffff'); parapet(k, w, 8, 8.6, '#ffffff', bal=True); [onion(k, x, .5, 9.3, .75, dm) for x in (-5.4, 5.4)]; k.lathe([(1.5, 0), (1.5, 1.2), (1.7, 1.35)], (0, 1.8, 8.7), P('#ffffff'), 16); onion(k, 0, 1.8, 10.0, 1.35, dm); bulbs(k, [(x, -.2, 8.75) for x in np.arange(-5.8, 5.9, .65)])


# ------------------------------------------------------------ Hampi
def rocks(k, n, spread, size, cols, seedy=0):
    g = k.rng
    for i in range(n):
        r = size * (.55 + g.random() * .75); a = g.random() * 6.28; d = spread * math.sqrt(g.random()); m, q = 11, 7; v, f = [], []; ph = g.random(3) * 6
        for j in range(q + 1):
            for l in range(m): b_, c_ = -pi / 2 + pi * j / q, 2 * pi * l / m; cb = cos(b_); s = 1 + .13 * cb * sin(c_ * 2 + ph[0]) + .1 * sin(b_ * 3 + ph[1]) + .08 * cb * sin(c_ * 3 + b_ * 2 + ph[2]); v.append((r * s * cos(b_) * cos(c_) * 1.12, r * s * cos(b_) * sin(c_), r * s * sin(b_) * .84))
        f = [(j * m + l, j * m + (l + 1) % m, (j + 1) * m + (l + 1) % m, (j + 1) * m + l) for j in range(q) for l in range(m)]
        z = r * .62 + (i // max(1, n // 2)) * size * 1.02 * (1 - d / (spread + .01) * .6); k.commit(v, f, P(cols[i % len(cols)], .92, jit=.1), T(d * cos(a), d * sin(a), z) @ R(g.random() * 30, g.random() * 30, g.random() * 360))
def pillar(k, x, y, h, c, c2, z=0): k.box((.62, .62, .4), (x, y, z + .2), P(c2), b=.04); k.box((.42, .42, h * .28), (x, y, z + .4 + h * .14), P(c), b=.03); k.lathe([(.24, 0), (.27, .06), (.21, .12), (.21, h * .28), (.27, h * .32)], (x, y, z + .4 + h * .28), P(c2), 8); k.box((.42, .42, h * .2), (x, y, z + .4 + h * .7), P(c), b=.03); k.box((.95, .95, .22), (x, y, z + h - .05), P(c2), b=.05)
def hampi():
    S1, S2, S3 = '#c9a06c', '#dab888', '#a97f52'; RK = ['#c6946a', '#b98560', '#d3a67c', '#a87653']
    for n, (c, sp, sz) in enumerate(((9, 3.2, 1.7), (6, 2.0, 1.2), (16, 7, 3.2))): k = kit(f'boulders{n+1}', 220 + n); rocks(k, c, sp, sz, RK)
    k = kit('hillrock', 224); rocks(k, 26, 15, 5.2, RK)
    k = kit('mantapa', 225); k.box((11, 6, .9), (0, 3, .45), P(S3), b=.06); k.box((11.4, 6.4, .2), (0, 3, .95), P(S2), b=.05); [pillar(k, -4.6 + i * 2.3, .6 + j * 2.3, 3.1, S1, S2, 1.0) for i in range(5) for j in range(3)]; k.box((11.8, 6.8, .5), (0, 3, 4.35), P(S2), b=.08); k.box((12.4, 7.4, .16), (0, 3, 4.15), P(S3), b=.04); k.box((10.6, 5.8, .4), (0, 3, 4.8), P(S1), b=.06); [k.box((.7, .5, .55), (-4.8 + i * 1.6, .4, 5.2), P(S2), b=.08) for i in range(7)]
    k = kit('chariot', 226); k.box((5.2, 3.6, .7), (0, 0, .35), P(S3), b=.05)      # the stone chariot
    for x in (-1.5, 1.5):
        for y in (-1.5, 1.5): k.lathe([(0, -.16), (.75, -.16), (.82, -.1), (.82, .1), (.75, .16), (0, .16)], (x, y, 1.42), P(S2), 22, (90, 0, 0), cap=False); k.torus(.55, .06, (x, y + (.18 if y > 0 else -.18), 1.42), P(S3), 18, 6, (90, 0, 0)); [k.box((.07, .05, 1.0), (x, y + (.17 if y > 0 else -.17), 1.42), P(S3), (0, a, 0)) for a in (0, 45, 90, 135)]
    k.box((4.2, 2.4, .5), (0, 0, 1.9), P(S1), b=.06); k.box((3.4, 2.2, 1.9), (0, 0, 3.0), P(S2), b=.06); [k.lathe([(.14, 0), (.1, .2), (.1, 1.6), (.16, 1.8)], (x, y, 2.1), P(S1), 8) for x in (-1.8, 1.8) for y in (-1.15, 1.15)]; [k.box((3.9 - i * .7, 2.8 - i * .5, .34), (0, 0, 4.1 + i * .36), P([S2, S1][i % 2]), b=.07) for i in range(4)]; [k.loft([(0, .28, .55, 0, 0, 2.4), (.7, .32, .6, 0, 0, 2.3), (1.1, .22, .3, 0, -.2, 2.2)], P(S2), 14, 3, T(3.0, y, .7)) for y in (-.7, .7)]
    gopuram('hgopuram', ['#e3cfa4', '#d6bd8c', '#e8d8b4', '#cdb17e', '#dcc798', '#d2b888'], True)
    k = kit('ruinwall', 228); g = k.rng; [k.box((.95, .8, .5), (-3.5 + i * 1.0 + (j % 2) * .4, 0, .25 + j * .52), P([S1, S2, S3][(i + j) % 3], jit=.1), (0, 0, g.random() * 6 - 3), b=.06) for j in range(4) for i in range(8 - j - (j > 2) * 2)]
    k = kit('ruinpillars', 229); [pillar(k, x, 0, h, S1, S2) for x, h in ((-3, 3.4), (-1, 3.4), (1.2, 2.0), (3.2, 2.7))]; k.box((3.2, .8, .4), (-2, 0, 3.6), P(S2), b=.05); k.tube([(1.5, 1.2, .3), (3.6, 1.6, .32)], .26, P(S1), 8)
    k = kit('bananaplant', 230); k.lathe([(.16, 0), (.12, 1.4), (.08, 2.1)], (0, 0, 0), P('#8fae5d', .7), 10)
    for i in range(9):
        a = i * 2.4; L_ = 1.7 + .4 * (i % 3); up = 1.5 - .16 * i; m = 7; st = St(['#5fae45', '#7cbf4d', '#4f9e42'][i % 3], mat='leaf'); st.r, st.m = .7, i / 9
        c = [Vector((cos(a) * L_ * t, sin(a) * L_ * t, 2.0 + up * t - 1.7 * t * t)) for t in np.linspace(0, 1, m)]; sd = Vector((-sin(a), cos(a), 0)); w = [.34 * sin(min(1, .1 + t) * pi * .93) + .03 for t in np.linspace(0, 1, m)]
        for j in range(m - 1):
            for s in (1, -1): o = len(k.f); k.commit([c[j], c[j + 1], c[j + 1] + sd * s * w[j + 1] - Vector((0, 0, .1)), c[j] + sd * s * w[j] - Vector((0, 0, .1))], [(0, 1, 2, 3)], st); k.fn[o] = Vector((sd.x * s * .3, sd.y * s * .3, 1)).normalized()
    k.sph(.12, (.3, 0, 1.5), P('#8e2f4a'), 10, (1, 1, 1.6)); [k.sph(.05, (.28 + .09 * cos(b_), .09 * sin(b_), 1.75 + .08 * (j % 3)), P('#d9c21a'), 6, (1, 1, 1.8)) for j, b_ in enumerate(np.arange(12) * .55)]
    k = kit('bananacart', 231); cartbase(k, '#7a4a1e', '#f2c21a'); [k.sph(.055, (-.75 + (i % 11) * .15, -.3 + (i // 11) * .2, 1.1 + .05 * ((i * 7) % 3)), P(['#f2d21a', '#d9b81a', '#9fbf2f'][i % 3], .5), 7, (.8, 1.1, 2.3), (20, 0, i * 9)) for i in range(44)]; umbrella(k, .7, .4, 2.1, 1.3, '#f2c21a', '#fff6d6'); k.panel(1.5, .5, (0, -.575, .75), sign('banana'))
    k = kit('fallenpillar', 232); k.tube([(-1.1, 0, .3), (-.3, .04, .3), (.5, -.02, .3), (1.1, 0, .3)], .29, P(S1), 8); k.box((.5, .72, .62), (-1.0, 0, .32), P(S2), (0, 0, 6), b=.05); k.box((.3, .66, .6), (.9, 0, .31), P(S3), (0, 0, -5), b=.05)
    k = kit('lintel', 233); [pillar(k, x, 0, 1.26, S1, S2) for x in (-1.24, 1.24)]; k.box((3.1, .8, .5), (0, 0, 1.56), P(S2), b=.06); k.box((2.7, .6, .36), (0, 0, 1.98), P(S1), b=.06); [k.box((.4, .3, .3), (x, 0, 2.29), P(S3), b=.05) for x in (-.8, 0, .8)]
    k = kit('boulderblock', 234); rocks(k, 1, 0, 1.35, RK); k.v = [(x * .82, y * .8, z) for x, y, z in k.v]; k.leaves((.75, -.5, .2), (.35, .3, .25), 40, .1, ['#6b8f4a', '#8aa85a'], .4)


# ------------------------------------------------------------ Mangaluru coast
def coast():
    k = kit('lighthouse', 241); [k.lathe([(2.6 - .09 * i * 2, i * 2), (2.6 - .09 * (i + 1) * 2, i * 2 + 2)], (0, 0, 1), P(['#ffffff', '#d5302a'][i % 2], .5), 24, cap=False) for i in range(8)]; k.lathe([(4, 0), (4, 1)], (0, 0, 0), P('#cfc3ad'), 24); k.lathe([(1.9, 0), (1.9, .25)], (0, 0, 17), P('#2b3440'), 24); [k.box((.05, .05, .9), (1.8 * cos(a), 1.8 * sin(a), 17.7), P('#2b3440')) for a in np.arange(14) * 2 * pi / 14]; k.torus(1.8, .04, (0, 0, 18.15), P('#2b3440'), 24, 5); k.lathe([(.95, 0), (.95, 1.9)], (0, 0, 17.25), St('#fff1c0', e=5, night=True), 16); k.lathe([(1.25, 0), (.9, .5), (.2, 1.2), (.06, 1.9), (0, 2)], (0, 0, 19.1), P('#d5302a', .5), 18); k.box((1.2, .3, 2.3), (0, -2.55, 2.1), P('#5a3318'), b=.03)
    def hull(k, c1, c2, M=Matrix.Identity(4), L=5.2, w=1.0):
        n = 14; v, f = [], []; rows = [(0, 0.), (.55, .42), (.95, .85), (1.0, 1.15)]
        for r_, z in rows:
            for i in range(n + 1): t = i / n * 2 - 1; b_ = max(0, 1 - abs(t) ** 2.6) * w * r_; v.append((b_, t * L / 2 * (.8 + .2 * z), z + .5 * abs(t) ** 3))
        q = n + 1; m = len(rows); v += [(-x, y, z) for x, y, z in v]; o = m * q
        for j in range(m - 1):
            for i in range(n): a = j * q + i; f.append((a, a + q, a + q + 1, a + 1)); f.append((a + 1, a + q + 1, a + q, a)); b_ = o + a; f.append((b_ + 1, b_ + q + 1, b_ + q, b_)); f.append((b_, b_ + q, b_ + q + 1, b_ + 1))
        k.commit(v[:o] + v[o:], f, P(c1, .55), M); [k.tube([M @ Vector((s * max(0, 1 - abs(t) ** 2.6) * w, t * L / 2, 1.16 + .5 * abs(t) ** 3)) for t in np.linspace(-1, 1, 15)], .06, P(c2, .5), 6) for s in (1, -1)]; [k.box((w * 1.7, .3, .07), (0, y, .85), WOOD2, M=M, b=.02) for y in (-1.1, .2, 1.4)]
    k = kit('boat1', 242); hull(k, '#1f77b4', '#ffd23f'); k.tube([(0, -.6, .8), (0, -.6, 3.4)], .05, WOOD, 8); k.commit([(0, -.6, 3.3), (0, 1.6, 1.4), (0, -.5, 1.2)], [(0, 1, 2), (2, 1, 0)], P('#fff3d6', .9))
    k = kit('boat2', 243); hull(k, '#e4572e', '#ffffff'); [k.sph(.14, (.3 * cos(i), -1.8 + i * .35, 1.0), P('#ff9f1a'), 8) for i in range(5)]
    k = kit('boatblock', 244); hull(k, '#1a936f', '#ffd23f', T(0, 0, .28) @ R(0, 0, 90), 2.2, .62); [k.box((.16, 1.0, .28), (x, 0, .14), WOOD, b=.02) for x in (-.6, .6)]; k.box((1.1, .06, .5), (0, -.68, 1.75), P('#ffffff'), b=.02); k.panel(1.05, .269, (0, -.72, 1.75), sign('boat')); [k.tube([(x, -.66, .5), (x, -.66, 1.9)], .035, WOOD, 6) for x in (-.5, .5)]
    k = kit('beachhut', 245); [k.box((.12, .12, 2.6), (x, y, 1.3), WOOD) for x in (-1.9, 1.9) for y in (-1.3, 1.3)]; k.box((4.2, .5, 1.0), (0, -1.2, .5), P('#b98a55'), b=.03); k.box((4.3, .7, .07), (0, -1.2, 1.04), WOOD2, b=.02); g = k.rng
    for s in (1, -1): [k.commit([(-2.6 + j * .4, 0, 3.9 - i * .0), (-2.2 + j * .4, 0, 3.9), (-2.2 + j * .4 + .03, s * (2.1), 2.4 - g.random() * .12), (-2.6 + j * .4 - .02, s * 2.1, 2.4 - g.random() * .12)], [(0, 1, 2, 3), (3, 2, 1, 0)], P(['#c9a25f', '#b98f4c', '#d8b574'][(i + j) % 3], .95)) for i in range(1) for j in range(13)]
    k.panel(2.8, .717, (0, -2.0, 2.75), sign('coast')); [k.lathe([(0, 0), (.13, 0), (.14, .16), (0, .17)], (-1.5 + i * .5, -1.2, 1.08), P(['#6fae3a', '#e4572e', '#f2b632'][i % 3], .5), 10) for i in range(7)]; k.box((3, .1, .05), (0, -1.0, 2.5), LAMP)
    k = kit('beachumbrella', 246); umbrella(k, 0, 0, 2.2, 1.6, '#e4572e', '#ffffff'); [k.box((.6, 1.7, .08), (x, -.2, .35), P('#ffffff', .7), (-8, 0, 0), b=.03) for x in (-.7, .7)]
    for n, (c, nm, nm2) in enumerate((('#f7efe0', 'icecream', 'coast'), ('#cfe6e2', 'fruit', 'hotel'))):   # Mangalore-tiled houses
        k = kit(f'ml{n+1}', 250 + n); w = 11; body(k, w, 8, 7.2, c, (3.8,), '#ffffff', True); shop(k, -2.75, 4.7, name=nm, aw=('#ff5f8f', '#ffffff') if n == 0 else ('#1f7a3d', '#fff6d6'), kind='food'); shop(k, 2.75, 4.7, name=nm2, aw=('#10506b', '#ffffff')); [window(k, -3.9 + i * 2.6, 5.6, 1.15, 1.6, 0, '#ffffff', shut='#1f6f8a' if n == 0 else '#8a4b2a') for i in range(4)]; balcony(k, 0, 4.6, 5.4, 1.0, '#ffffff'); tiled(k, w + 1.6, 9.6, 7.3, 2.9)
    k = kit('fishcrates', 252); [k.box((.62, .5, .34), (x, 0, z), P(c, .6), b=.04) for x, z, c in ((-.66, .17, '#1f77b4'), (0, .17, '#e4572e'), (.66, .17, '#1a936f'), (-.32, .53, '#f2b632'), (.34, .53, '#1f77b4'))]; [k.sph(.06, (-.9 + (i % 9) * .22, -.14 + (i % 3) * .13, .36 if abs(-.9 + (i % 9) * .22) > .6 else .72), St('#d5e4ea', .25, .4), 7, (1.9, .7, .6), (0, 0, i * 40)) for i in range(18)]
    k = kit('netrack', 253); [k.tube([(x, 0, 0), (x, 0, 2.7)], .055, WOOD2, 8) for x in (-1.15, 1.15)]; k.tube([(-1.2, 0, 2.6), (1.2, 0, 2.6)], .05, WOOD2, 8); st = P('#1a8a8a', .8); [k.tube([(-1.1 + i * .2, 0, 2.6), (-1.0 + i * .2 + .05 * (i % 2), .02, 1.9), (-1.1 + i * .2, 0, 1.2 + .1 * abs(i - 5.5) / 5.5)], .014, st, 4) for i in range(12)]; [k.tube([(x, 0, z - .1 * (1 - (x / 1.1) ** 2)) for x in np.linspace(-1.1, 1.1, 9)], .012, st, 4) for z in np.arange(1.35, 2.6, .2)]; [k.sph(.07, (-1.0 + i * .4, 0, 1.22 + .02 * (i % 2)), P('#ff9f1a', .6), 8) for i in range(6)]
    k = kit('seawall', 254); k.box((8, .5, .8), (0, 0, .4), P('#e9dfcb'), b=.06); k.box((8.1, .7, .14), (0, 0, .84), P('#ffffff'), b=.04); [k.box((.34, .54, .5), (-3.6 + i * 1.03, 0, .42), P('#1f77b4' if i % 2 else '#ffffff')) for i in range(8)]


# ------------------------------------------------------------ ground (material "road": uv.x = surface type, uv.y = tint noise)
SURF = dict(asphalt=0, paver=1, slab=2, grass=3, polish=4, ballast=5, concrete=6, water=7, sand=8)
def g(k, x0, x1, y0, y1, z, surf, col, h=0, sub=2):
    st = St(col, mat='road'); st.r, st.m = SURF[surf], 0; ny = max(1, int((y1 - y0) / 5))
    xs = sorted({round(x0 + (x1 - x0) * i / sub, 3) for i in range(sub + 1)} | {e * q for e in (-1, 1) for q in (4.35, 4.76) if x0 < e * q < x1}); sub = len(xs) - 1   # two extra lines beside the road, where the ground drops away under a flyover or rises beside an underpass
    v = [(x, y0 + (y1 - y0) * j / ny, z) for j in range(ny + 1) for x in xs]; f = [(j * (sub + 1) + i, j * (sub + 1) + i + 1, (j + 1) * (sub + 1) + i + 1, (j + 1) * (sub + 1) + i) for j in range(ny) for i in range(sub)]
    k.commit(v, f, st, uvs=[[(SURF[surf], v[q][0]) for q in ff] for ff in f])   # second value = distance across the road
def kerb(k, x, L, c1, c2, z=.16, sides=(1, -1)):
    n = int(L / 1.0)
    for s in sides: [k.box((.24, L / n - .02, z + .06), (s * x, -L / 2 + (i + .5) * L / n, z / 2), P([c1, c2][i % 2], .8), b=.025) for i in range(n)]
def dashes(k, L, xs=(-1.2, 1.2), c='#f4f2ea'): [k.commit([(x - .06, y, .008), (x + .06, y, .008), (x + .06, y + 1.8, .008), (x - .06, y + 1.8, .008)], [(0, 1, 2, 3)], P(c, .6)) for x in xs for y in np.arange(-L / 2 + .6, L / 2 - 1, 4)]
def edge(k, L, x, c='#ffcf3a'): [k.commit([(s * x - .06, -L / 2, .008), (s * x + .06, -L / 2, .008), (s * x + .06, L / 2, .008), (s * x - .06, L / 2, .008)], [(0, 1, 2, 3)], P(c, .6)) for s in (1, -1)]
GR, KB, DS, ED = g, kerb, dashes, edge
def ground():
    g, kerb, dashes, edge = GR, KB, DS, ED
    L = 20
    k = kit('g_mg'); g(k, -4.2, 4.2, -10, 10, 0, 'asphalt', '#73757b', sub=4); [g(k, a, b_, -10, 10, .16, 'paver', '#b98a72') for a, b_ in ((-15, -4.2), (4.2, 9.2))]; g(k, 9.2, 40, -10, 10, 0, 'concrete', '#a39c90'); g(k, -45, -15, -10, 10, 0, 'grass', '#5c9444'); kerb(k, 4.2, L, '#1c1d20', '#ffcf3a'); dashes(k, L); edge(k, L, 3.85)
    k = kit('g_park'); g(k, -4.2, 4.2, -10, 10, 0, 'asphalt', '#7a5148', sub=4); [g(k, s * 4.2 if s > 0 else -7, 7 if s > 0 else -4.2, -10, 10, .12, 'slab', '#c9b79c') for s in (1, -1)]; [g(k, 7 if s > 0 else -45, 45 if s > 0 else -7, -10, 10, .1, 'grass', '#57a043', sub=6) for s in (1, -1)]; kerb(k, 4.2, L, '#e9e2d2', '#e9e2d2', .12); dashes(k, L, c='#f1e6cf')
    k = kit('g_market'); g(k, -4.2, 4.2, -10, 10, 0, 'slab', '#8d8377', sub=4); [g(k, s * 4.2 if s > 0 else -7, 7 if s > 0 else -4.2, -10, 10, .14, 'paver', '#c49a6c') for s in (1, -1)]; [g(k, 7 if s > 0 else -40, 40 if s > 0 else -7, -10, 10, 0, 'concrete', '#9c8f7d') for s in (1, -1)]; kerb(k, 4.2, L, '#d9cbb0', '#c9b896', .14); [k.box((.3, 1.2, .03), (s * 3.9, -8 + i * 4, .005), P('#3a3632')) for s in (1, -1) for i in range(5)]
    k = kit('g_tech'); g(k, -4.2, 4.2, -10, 10, 0, 'asphalt', '#62666d', sub=4); [g(k, s * 4.2 if s > 0 else -8.5, 8.5 if s > 0 else -4.2, -10, 10, .16, 'concrete', '#c4c8ca') for s in (1, -1)]; [g(k, 8.5 if s > 0 else -45, 45 if s > 0 else -8.5, -10, 10, .05, 'slab', '#a9afb3') for s in (1, -1)]; kerb(k, 4.2, L, '#1c1d20', '#ffffff'); dashes(k, L); edge(k, L, 3.85)
    k = kit('g_metro'); g(k, -4.9, 4.9, -10, 10, 0, 'ballast', '#8f8a82', sub=4); k.box((10.4, L, 1.4), (0, 0, -.72), P('#c8c3b8'))
    k = kit('g_mysuru'); g(k, -4.2, 4.2, -10, 10, 0, 'asphalt', '#6d6a6c', sub=4); [g(k, s * 4.2 if s > 0 else -8.4, 8.4 if s > 0 else -4.2, -10, 10, .14, 'paver', '#cf9f86') for s in (1, -1)]; [g(k, 8.4 if s > 0 else -45, 45 if s > 0 else -8.4, -10, 10, .08, 'grass' if s < 0 else 'slab', '#5f9a48' if s < 0 else '#d3c3a4', sub=4) for s in (1, -1)]; kerb(k, 4.2, L, '#8e2f3e', '#f3e8d2', .14); dashes(k, L, c='#fff3d6'); edge(k, L, 3.85, '#ffffff')
    k = kit('g_hampi'); g(k, -4.2, 4.2, -10, 10, 0, 'slab', '#bd9a6e', sub=4); [g(k, s * 4.2 if s > 0 else -7.5, 7.5 if s > 0 else -4.2, -10, 10, .1, 'slab', '#cfae80') for s in (1, -1)]; [g(k, 7.5 if s > 0 else -45, 45 if s > 0 else -7.5, -10, 10, .02, 'sand', '#c9a877', sub=4) for s in (1, -1)]; [k.box((.34, 1.9, .3), (s * 4.25, -9 + i * 2, .1), P(['#c9a06c', '#dab888'][i % 2], jit=.1), b=.05) for s in (1, -1) for i in range(10)]
    k = kit('g_mlr'); g(k, -4.2, 4.2, -10, 10, 0, 'asphalt', '#75777c', sub=4); g(k, 4.2, 9.4, -10, 10, .16, 'paver', '#c9a58a'); g(k, 9.4, 45, -10, 10, 0, 'grass', '#5c9a48', sub=4); g(k, -7.6, -4.2, -10, 10, .16, 'paver', '#d9c3a0'); g(k, -24, -7.6, -10, 10, -.12, 'sand', '#e8cf9c', sub=5); g(k, -170, -22, -10, 10, -.3, 'water', '#1f7f9a', sub=10); kerb(k, 4.2, L, '#1f5f8a', '#ffffff'); dashes(k, L); edge(k, L, 3.85, '#ffffff')
    k = kit('g_city'); g(k, -90, 90, -10, 10, -11, 'concrete', '#7f7a70', sub=2)
    k = kit('g_corner'); g(k, -20, 20, -20, 20, .16, 'paver', '#b98a72', sub=4)


SETS = dict(mysuru=mysuru, hampi=hampi, coast=coast, mg=mg_buildings, market=market_buildings, tech=tech_buildings, land=landmarks, metro=metro_parts, trees=trees, people=people, stalls=stalls, furn=furniture, obst=obstacles, ground=ground)
if __name__ == '__main__':
    sys.modules['city'] = sys.modules['__main__']; import city2, neon; SETS.update(city2.SETS2); SETS.update(neon.SETS3)
    import time
    args = sys.argv[1:]; pv = 'preview' in args; pick = [a for a in args if a in SETS] or list(SETS)
    reset(); t0 = time.time()
    for s in pick: SETS[s]()
    obs = []; tot = 0
    for n, k in K.items():
        if not k.f: print('EMPTY', n); continue
        o = k.build(sharp=40); obs.append(o); tot += sum(len(f) - 2 for f in k.f); 
    print('prefabs', len(obs), 'tris', tot, 'build', round(time.time() - t0, 1)); big = sorted(((sum(len(f) - 2 for f in k.f), n) for n, k in K.items()), reverse=True)[:40]; print(big)
    if pv:
        x = 0; row = 0; W = float(args[-1]) if args[-1].replace('.', '').isdigit() else 60; mx = 0; y = 0; dep = 0
        for o in obs:
            bb = [Vector(b) for b in o.bound_box]; w = max(b.x for b in bb) - min(b.x for b in bb); dd = max(b.y for b in bb) - min(b.y for b in bb)
            if x + w > W and x > 0: x = 0; y += dep + W * .06; dep = 0
            o.location = (x - min(b.x for b in bb), y - min(b.y for b in bb), 0); x += w + W * .02; mx = max(mx, x); dep = max(dep, dd)
        preview('/tmp/city.png', (mx * .5, -mx * .95, mx * .62), (mx * .5, y * .5, mx * .06), (1500, 900), 42, 14, sun=(48, 0, 30))
    else:
        bake_ao([o for o in obs if not o.name.startswith('g_')], samples=14, dist=2.4, floor=.3); print('baked', round(time.time() - t0, 1))
        export('city.glb', obs)
