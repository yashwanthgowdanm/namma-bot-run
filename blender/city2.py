"""More of Bengaluru, and the three highways that leave it. Same conventions as city.py."""
from city import *
from city import kit, P, K


# ------------------------------------------------------------ shared
def pillar_verandah(k, w, n, y=-1.7, h=3.0, col='#fff7e6', floor='#a83a26'):
    k.box((w, 1.9, .3), (0, -.85, h + .16), P(col), b=.05); k.box((w, 2.0, .16), (0, -.9, .08), P(floor, .4), b=.03)
    for i in range(n): k.lathe([(.17, 0), (.2, .1), (.14, .24), (.12, h - .3), (.18, h - .14), (.2, h)], (-w / 2 + .35 + i * (w - .7) / (n - 1), y, .1), P(col), 12)
def monkeytop(k, x, z, w, y=0, col='#7a2f1c', rc='#b5472a'):
    """The pointed wooden lattice hood of old Bengaluru bungalows."""
    k.box((w, .9, .12), (x, y - .42, z), P(col), b=.02)
    for i in range(int(w / .12)): k.box((.03, .03, .8), (x - w / 2 + .06 + i * .12, y - .82, z + .62), P(col))
    k.box((w, .06, .06), (x, y - .82, z + 1.02), P(col)); k.prism([(-w / 2 - .18, 0), (w / 2 + .18, 0), (0, w * .62)], .1, P(col), T(x, y - .84, z + 1.05)); k.box((.06, .06, w * .3), (x, y - .84, z + 1.05 + w * .7), P('#fff7e6'))
    for s in (1, -1): k.box((w * .74, 1.1, .08), (x + s * w * .29, y - .42, z + 1.05 + w * .32), P(rc, .8), (0, s * 51, 0), b=.02)
def neon(k, pts, col, r=.035): k.tube(pts, r, St(col, e=4.5), 6)


# ------------------------------------------------------------ Malleshwaram and Basavanagudi
def oldtown():
    k = kit('ma1', 301); w = 11; body(k, w, 8, 6.6, '#f0dfb8', (3.5,), '#7a2f1c'); pillar_verandah(k, 9.4, 6)
    door(k, 0, 1.3, 2.4, y=-.02); [window(k, x, 1.7, 1.1, 1.6, -.05, '#fff7e6', shut='#2f6f5e') for x in (-3.2, 3.2)]; [window(k, x, 5.1, 1.0, 1.5, 0, '#fff7e6', shut='#2f6f5e') for x in (-1.2, 1.2)]
    [monkeytop(k, x, 4.2, 2.0) for x in (-3.7, 3.7)]; [window(k, x, 5.1, 1.1, 1.4, -.02, '#7a2f1c') for x in (-3.7, 3.7)]; tiled(k, w + 1, 9, 6.7, 2.6); k.box((9.2, .5, .5), (0, -2.6, .25), P('#cfc3ad'), b=.04); k.leaves((0, -2.6, .75), (4.6, .4, .4), 190, .12, ['#3f8f3a', '#5fae45', '#ff8c1a', '#ffd83b'], .3)
    k = kit('ma2', 302); w = 11; body(k, w, 9, 10.4, '#e9b85f', (3.95, 7.1, 10.3), '#fff3da', True); shop(k, -2.7, 4.8, name='bakery', aw=('#f2b632', '#6b1410')); shop(k, 2.7, 4.8, name='gandhi', aw=('#1f7a3d', '#fff6c9'), kind='silk')
    for z in (5.5, 8.6): [window(k, -4 + i * 2.0, z, 1.1, 1.6, 0, '#fff3da', shut='#7a2f1c' if z < 7 else None, hood='#b5532a') for i in range(5)]
    balcony(k, 0, 7.15, 4.4, 1.0, '#fff3da'); parapet(k, w, 9, 10.4, '#fff3da', bal=True); roofstuff(k, w, 9, 10.4)
    k = kit('ma3', 303); w = 10; body(k, w, 8, 7.2, '#8fb7a4', (3.95, 7.1), '#f6efe0', True); shop(k, -2.4, 4.4, name='darshini', aw=('#ff7a1a', '#ffffff'), kind='food'); shop(k, 2.4, 4.4, name='tiffin', aw=('#b3261e', '#ffe9b8'), kind='food')
    [window(k, -3.4 + i * 2.27, 5.5, 1.1, 1.6, 0, '#f6efe0', arch=True) for i in range(4)]; parapet(k, w, 8, 7.2, '#f6efe0'); tank(k, 2.5, 4, 7.4); [k.leaves((-3 + i * 1.5, .3, 7.9), (.5, .4, .4), 34, .12, ['#3f8f3a', '#d81b60', '#5fae45'], .3) for i in range(5)]
    k = kit('ba1', 304); w = 11; S1, S2 = '#a9a49a', '#8f8a80'; body(k, w, 8, 6.2, S1, (3.4,), S2); g = k.rng          # grey granite house
    for r in range(8):
        for i in range(9): x = -4.9 + i * 1.22 + (r % 2) * .5; (k.box((1.1, .06, .62), (min(x, 4.9), -.0, .4 + r * .74), P(S1, .9, jit=.22), b=.03) if x < 5.1 else None)
    pillar_verandah(k, 7.6, 5, col='#d8d2c4', floor='#6b6a68'); door(k, 0, 1.3, 2.4, y=-.06); [window(k, x, 1.7, 1.0, 1.5, -.08, '#fff3da', shut='#6b3a1c') for x in (-2.8, 2.8)]; [window(k, x, 4.9, 1.0, 1.4, -.05, '#fff3da', shut='#6b3a1c') for x in (-3.6, -1.2, 1.2, 3.6)]; tiled(k, w + 1, 9, 6.3, 2.2, '#9c4a2c')
    k = kit('ba2', 305); w = 12; body(k, w, 9, 9.6, '#d99a7a', (3.95, 6.9, 9.5), '#fff1dc', True); shop(k, -3.1, 5.2, name='nuts', aw=('#8a4f1d', '#ffe9b8')); shop(k, 3.1, 5.2, name='silks', aw=('#7a0f45', '#ffd36b'), kind='silk')
    for z in (5.4, 8.3): [window(k, -4.6 + i * 2.3, z, 1.15, 1.5, 0, '#fff1dc', arch=z < 6, shut='#2f5f7a' if z > 6 else None) for i in range(5)]
    balcony(k, -3, 7.0, 3.4, 1.0, '#fff1dc', 'wall', '#c97a55'); parapet(k, w, 9, 9.6, '#fff1dc', bal=True); roofstuff(k, w, 9, 9.6)
    k = kit('steptank', 306); C = P('#b7ab96', .9)                                                    # old stepped tank
    for i in range(6): r = 9 - i * 1.05; z = .9 - i * .3; [k.box((r * 2, 1.05, .3), (0, s * (r - .5), z), C, b=.04) for s in (1, -1)]; [k.box((1.05, r * 2 - 2, .3), (s * (r - .5), 0, z), C, b=.04) for s in (1, -1)]
    k.box((7.6, 7.6, .04), (0, 0, -.72), St('#1f6b5c', .04, .3)); [(pillar(k, x, y, 2.6, '#c9bda6', '#a99c84', .9)) for x in (-8.3, 8.3) for y in (-8.3, -2.8, 2.8, 8.3)]; [k.box((1.2, 17.8, .3), (x, 0, 3.95), C, b=.05) for x in (-8.3, 8.3)]
    k = kit('nutstall', 307); g = k.rng; k.box((2.4, 1.5, .08), (0, 0, .04), P('#c9a36a', .95)); [k.lathe([(r, 0), (r * .8, r * .32), (r * .4, r * .58), (0, r * .66)], (x, y, .08), P('#c98f4e', .95), 16) for x, y, r in ((-.55, .1, .62), (.62, .05, .56))]; [k.sph(.055, (-.55 + .55 * cos(a), .1 + .5 * sin(a), .14 + g.random() * .2), P('#dba864', .9, jit=.2), 6, (1.7, 1, 1), (0, 0, g.random() * 180)) for a in np.arange(26) * .5]
    umbrella(k, 0, .5, 2.2, 1.4, '#8a4f1d', '#ffe9b8'); k.box((1.3, .05, .4), (0, -.78, .5), WOOD); k.panel(1.25, .32, (0, -.81, .5), sign('nuts'))
    k = kit('rockhill', 308); rocks(k, 14, 8, 4.6, ['#a79a8a', '#b8ab99', '#948878']); k.box((3.4, 3.4, .5), (0, 0, 8.4), P('#c9bda6'), b=.06); [k.box((.3, .3, 2.4), (x, y, 9.8), P('#d8cdb8'), b=.04) for x in (-1.2, 1.2) for y in (-1.2, 1.2)]; k.box((3.6, 3.6, .3), (0, 0, 11.1), P('#c9bda6'), b=.05); k.lathe([(1.5, 0), (1.3, .5), (.8, 1.0), (.5, 1.3), (.55, 1.5), (.1, 2.1), (0, 2.4)], (0, 0, 11.2), P('#d8cdb8'), 8)
    k = kit('glasshouse', 309); W_ = 30; GL, IR = St('#bfe0e4', .08, .25), P('#f4f7f5', .4)                             # Lalbagh
    def vault(x0, x1, y0, r, z, n=12, along='x'):
        v, f = [], []; m = 13
        for q in (x0, x1):
            for a in np.linspace(0, pi, m): v.append((q, y0 + r * cos(a), z + r * .62 * sin(a)) if along == 'x' else (y0 + r * cos(a), q, z + r * .62 * sin(a)))
        [k.commit(v, [(i, i + 1, m + 1 + i, m + i)[::d] for i in range(m - 1)], GL) for d in (1, -1)]
        for j in range(n + 1):
            q = x0 + (x1 - x0) * j / n; k.tube([(q, y0 + r * cos(a), z + r * .62 * sin(a)) if along == 'x' else (y0 + r * cos(a), q, z + r * .62 * sin(a)) for a in np.linspace(0, pi, 9)], .06, IR, 5)
        for a in np.linspace(0, pi, 7): p = (r * cos(a), r * .62 * sin(a)); k.tube([(x0, y0 + p[0], z + p[1]), (x1, y0 + p[0], z + p[1])] if along == 'x' else [(y0 + p[0], x0, z + p[1]), (y0 + p[0], x1, z + p[1])], .04, IR, 5)
    k.box((W_ + 1, 11, .5), (0, 7, .25), P('#d8cdb8'), b=.05); k.box((11, 16, .5), (0, 6.6, .25), P('#d8cdb8'), b=.05); vault(-15, 15, 7, 4.6, 4.6, 14); vault(-1.5, 15, 0, 4.6, 5.6, 8, 'y')
    for s in (1, -1):
        for i in range(13): x = -14.4 + i * 2.4; (None if abs(x) < 4.4 and s < 0 else (k.lathe([(.12, 0), (.14, .12), (.07, .3), (.06, 4.0), (.13, 4.2)], (x, 7 + s * 4.5, .5), IR, 8), k.quad([(x + .1, 7 + s * 4.52, .8), (x + 2.3, 7 + s * 4.52, .8), (x + 2.3, 7 + s * 4.52, 4.2), (x + .1, 7 + s * 4.52, 4.2)][::1 if s < 0 else -1], GL) if i < 12 and not (s < 0 and -5 < x < 4.4) else None))
    [k.lathe([(.16, 0), (.18, .12), (.09, .3), (.08, 5), (.16, 5.2)], (x, -1.4, .5), IR, 10) for x in (-4.4, -1.6, 1.6, 4.4)]; k.lathe([(2.6, 0), (2.5, .3), (1.6, 1.4), (.7, 2.1), (.5, 2.3), (.55, 2.7), (.1, 3.5), (0, 3.9)], (0, 7, 8.2), GL, 16); k.torus(2.6, .08, (0, 7, 8.2), IR, 20, 6)
    k.box((5, .1, 1.2), (0, -1.5, 5.4), P('#1f5d46'), b=.03); k.panel(4.6, 1.15, (0, -1.57, 5.4), sign('s_lalbagh')); [k.leaves((x, -2.2, .7), (1.0, .5, .5), 60, .13, ['#3f8f3a', '#ff4f8b', '#ffd23f', '#5fae45'], .3) for x in (-9, -6.5, 6.5, 9)]
    k = kit('flowerclock', 310); k.lathe([(3.6, 0), (3.5, .4), (0, 1.0)], (0, 0, 0), P('#57a043', .95), 36)
    for r, n, c in ((3.2, 34, '#ff4f8b'), (2.5, 26, '#ffd23f'), (1.0, 12, '#ffffff')): [k.sph(.14, (r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), .42 + (3.6 - r) * .17), P(c, .9), 6) for i in range(n)]
    [k.box((.1, L_, .05), (sin(a) * L_ / 2, cos(a) * L_ / 2, 1.02), P('#fff7e6'), (0, 0, -math.degrees(a)), b=.02) for a, L_ in ((.9, 1.7), (3.6, 2.4))]
    k = kit('lakewater', 311); k.box((24, 18, .06), (0, 0, .03), St('#2b6f80', .04, .4)); g = k.rng; [k.sph(.4 + g.random() * .4, (12.2 * cos(a), 9.2 * sin(a), .05), P('#8d8a80', .9, jit=.2), 7, (1, .9, .6)) for a in np.arange(40) * 2 * pi / 40]; [k.lathe([(0, 0), (.34, .0), (.36, .03)], (g.random() * 16 - 8, g.random() * 10 - 5, .07), P('#4f9a45'), 9) for _ in range(16)]


# ------------------------------------------------------------ Majestic
def majestic():
    k = kit('mj1', 321); w = 12; body(k, w, 9, 17.4, '#e8e1d2', (3.95,), '#1746a2', True); shop(k, -3.1, 5.2, name='hotel', aw=('#145c3a', '#ffe27a'), kind='food'); shop(k, 3.1, 5.2, name='mobile')
    for r in range(4): z = 5.6 + r * 3.1; [window(k, -4.6 + i * 2.3, z, 1.2, 1.5, 0, '#ffffff', sill=True) for i in range(5)]; k.box((w, .7, .14), (0, -.3, z + 1.25), P('#1746a2'), b=.03); (ac(k, -3.4, z - .9), ac(k, 1.2, z - .9)) if r % 2 else None
    k.box((1.3, .5, 9.6), (-5.2, -.6, 10.6), P('#1746a2'), b=.05); k.panel(9.4, 1.1, (-5.2, -.87, 10.6), sign('lodge'), M=None) if False else k.commit([(-5.75, -.87, 15.2), (-5.75, -.87, 6.0), (-4.65, -.87, 6.0), (-4.65, -.87, 15.2)], [(0, 1, 2, 3)], sign('lodge'), uvs=[[(SG['lodge'][0], SG['lodge'][1]), (SG['lodge'][2], SG['lodge'][1]), (SG['lodge'][2], SG['lodge'][3]), (SG['lodge'][0], SG['lodge'][3])]])
    parapet(k, w, 9, 17.4, '#ffffff'); roofstuff(k, w, 9, 17.4)
    k = kit('mj2', 322); w = 13; body(k, w, 10, 12, '#2f5f8a', (3.95, 11.9), '#ffd36b', True); shop(k, -4.3, 3.6, name='tiffin', aw=('#b3261e', '#ffe9b8'), kind='food'); shop(k, 4.3, 3.6, name='silks', aw=('#7a0f45', '#ffd36b'), kind='silk')
    k.box((4, .3, 3.2), (0, .1, 1.6), P('#14202e')); [door(k, x, 1, 2.4, '#ffd36b', -.08) for x in (-1.1, 0, 1.1)]; k.box((5.2, 2.2, .4), (0, -1.1, 3.7), P('#ffd36b'), b=.1, seg=2); [k.sph(.07, (-2.4 + i * .32, -2.2, 3.7), St('#ffe9a8', e=4), 7) for i in range(16)]
    k.box((9, .4, 5.0), (0, -.05, 7.9), P('#101a26'), b=.04); [k.panel(4.2, 2.1, (x, -.27, z), sign(n)) for x, z, n in ((-2.2, 9.1, 'b_robot'), (2.2, 9.1, 'b_rain'), (-2.2, 6.8, 'b_dosa'), (2.2, 6.8, 'b_startup'))]; k.panel(5, 1.28, (0, -.3, 11.4), sign('cinema')); parapet(k, w, 10, 12, '#ffd36b'); tank(k, 3, 5, 12.4)
    k = kit('citystation', 323); W_ = 34; C, C2 = '#e8dcc2', '#8f3a2c'; body(k, W_, 10, 8.4, C, (4.2, 8.3), C2)                      # KSR Bengaluru
    for i in range(13): x = -15 + i * 2.5; [window(k, x, z, 1.2, 1.8, 0, C2, arch=True) for z in (2.0, 6.1) if abs(x) > 5]
    k.box((11, 2.4, 11), (0, -.4, 5.5), P(C), b=.06); arcade(k, -5, 5, -1.7, 0, 4.6, 4, C, C2); k.box((9.4, .2, 2.4), (0, -1.68, 7.3), P(C2)); k.panel(9, 2.3, (0, -1.8, 7.3), sign('citystn')); k.lathe([(1.2, 0), (1.2, .1)], (0, -1.66, 9.8), P('#ffffff', .4), 26, (90, 0, 0)); [k.box((.08, .03, L_), (0, -1.8, 9.8), BLK, (0, a, 0)) for L_, a in ((1.1, 40), (1.6, -30))]; tiled(k, W_ + 1, 11, 8.5, 2.6, '#a8452c', 5)
    k = kit('footbridge', 324); [(k.box((1.3, 2.4, 5.4), (s * 6.4, 0, 2.7), CONC, b=.05), [k.box((1.3, .34, .16), (s * 6.4, -1.6 - i * .34, 5.3 - i * .3), CONC2) for i in range(17)]) for s in (1, -1)]; k.box((14.4, 2.3, .4), (0, 0, 5.6), CONC, b=.05)
    for y in (-1.1, 1.1): k.box((14.4, .08, 1.1), (0, y, 6.4), P('#2f7f5a', .5)); [k.box((.08, .1, 2.6), (-6.8 + i * 1.95, y, 7.1), P('#2f7f5a', .5)) for i in range(8)]
    k.box((14.8, 2.8, .12), (0, 0, 8.5), P('#3f8f6a', .5), (3, 0, 0), b=.03); k.panel(6, 1.6, (0, -1.17, 6.45), sign('b_coffee')); k.box((12, .1, .06), (0, 0, 8.3), LAMP)
    k = kit('busbay', 325); [(k.cyl(.14, 4.6, (x, 0, 2.3), P('#ffcf3a'), 12), k.box((.5, 9, .3), (x, 0, 4.7), P('#e8ecee', .5), b=.05)) for x in (-6, 0, 6)]; k.box((19, 9.6, .16), (0, 0, 4.95), P('#1746a2', .5), b=.05); [k.box((3, .1, .5), (x, -4.8, 4.4), P('#1746a2')) for x in (-6, 0, 6)]; [k.panel(1.4, .47, (x, -4.87, 4.4), sign('busstop')) for x in (-6, 0, 6)]; [k.box((5, .3, .06), (x, 0, 4.6), LAMP) for x in (-3, 3)]


# ------------------------------------------------------------ Indiranagar, Koramangala, Church Street, Silk Board
def newtown():
    k = kit('in1', 341); w = 12; body(k, w, 9, 9.4, '#f3ede2', (3.95, 9.3), '#143d33', True); shop(k, -3.1, 5.2, name='cafe', aw=('#143d33', '#ffe9c8'), kind='food'); shop(k, 3.1, 5.2, name='boutq', aw=('#7a0f45', '#f7f1e6'), kind='silk')
    k.box((w - .6, 1.7, .14), (0, -.8, 4.1), WOOD2, b=.02); [k.box((.05, .05, .95), (-5.5 + i * .55, -1.6, 4.65), BLK) for i in range(21)]; k.box((w - .5, .07, .07), (0, -1.6, 5.1), WOOD); [k.lathe([(.4, 0), (.42, .05)], (x, -.9, 4.9), WOOD, 14) or k.cyl(.03, .75, (x, -.9, 4.5), BLK, 6) for x in (-4, -1.4, 1.4, 4)]
    curtain(k, 0, -.02, 4.2, 11, 4.9, '#3a4c4a', 1.8, 2.45, '#143d33'); [k.sph(.06, (-5.6 + i * .5, -1.55 + .2 * (i % 2), 7.6 - .5 * sin(pi * (i % 8) / 8)), St('#ffd08a', e=4.5, night=True), 7) for i in range(23)]
    [k.leaves((-5 + i * 2.5, -.3, 9.8), (1.1, .6, .6), 62, .14, ['#3f8f3a', '#5fae45', '#2f7a37', '#ff7ab0'], .4) for i in range(5)]; [k.leaves((x, -.1, 7.4), (.35, .3, 1.7), 50, .12, ['#3f8f3a', '#69b04a'], .5) for x in (-5.8, 5.8)]; parapet(k, w, 9, 9.4, '#143d33', .5)
    k = kit('in2', 342); w = 11; body(k, w, 9, 5, '#dfe5e6', (), '#dfe5e6', True); shop(k, 0, 9.6, name='mobile', kind='shelf'); tower(k, w - .4, 8, 14.2, '#2f4a5c', '#e8ecee', 4.8, .5, fw=1.55); k.box((w, .5, .5), (0, .2, 14.4), P('#ffffff'), b=.05); [k.box((w - .2, .9, .16), (0, .1, 4.8 + i * 3.1), P('#c87f3a', .5), b=.03) for i in range(4)]; k.box((3.6, .3, 1.8), (2.6, .2, 12.6), P('#ff2e88'), b=.05); k.panel(3.4, 1.7, (2.6, .03, 12.6), sign('b_silk')); roofstuff(k, w, 9, 14.6)
    k = kit('ko1', 343); w = 13; body(k, w, 9, 15.6, '#f2f0ec', (3.95,), '#1d1147', True); shop(k, -3.4, 5.6, name='startup', kind='shelf', wall='#1d1147'); shop(k, 3.4, 5.6, name='cafe', aw=('#143d33', '#ffe9c8'), kind='food')
    pal = ['#ff7a1a', '#00a884', '#ffc400', '#2e86ab', '#ff2e88', '#5b2a86']
    for r in range(4):
        z = 5.5 + r * 2.9
        for i in range(5): x = -5 + i * 2.5; k.box((2.1, .5, 2.2), (x, -.06, z), P(pal[(i * 2 + r) % 6], .55), b=.05); window(k, x, z, 1.7, 1.75, -.32, '#ffffff', sill=False)
    parapet(k, w, 9, 15.6, '#1d1147'); roofstuff(k, w, 9, 15.6); k.box((5.4, .25, 2.8), (2.4, .2, 17.8), STEEL); k.panel(5.2, 2.6, (2.4, .05, 17.8), sign('b_startup'))
    k = kit('ko2', 344); w = 12; body(k, w, 9, 13.2, '#e2cdb4', (3.95,), '#ffffff', True); shop(k, -3.1, 5.2, name='beedi', aw=('#ff7a1a', '#ffffff'), kind='food'); shop(k, 3.1, 5.2, name='medical')
    for r in range(3): z = 5.5 + r * 3; [balcony(k, x, z - 1.2, 3.2, 1.2, '#ffffff', 'wall' if r % 2 else 'iron', '#c98a5a') for x in (-3.6, 3.6)]; [window(k, x, z + .1, 2.0, 2.0, 0, '#ffffff', sill=False) for x in (-3.6, 3.6)]; window(k, 0, z, 1.2, 1.5, 0, '#ffffff', hood='#c98a5a')
    [k.tube([(x, -1.15, 6.0), (x + 1.4, -1.15, 5.9)], .012, BLK, 4) or [k.box((.36, .02, .5), (x + .25 + q * .42, -1.16, 5.66), P(c)) for q, c in enumerate(('#d81b60', '#2e86ab', '#ffd83b'))] for x in (2.6,)]; parapet(k, w, 9, 13.2, '#ffffff'); roofstuff(k, w, 9, 13.2)
    k = kit('foodtruck', 345); k.box((2.1, 4.2, 1.9), (0, .3, 1.55), P('#00a884', .4), b=.16, seg=2); k.box((2.0, 1.3, 1.3), (0, -2.2, 1.2), P('#00a884', .4), b=.18, seg=2); k.box((1.8, .06, .7), (0, -2.78, 1.6), GLS, (-14, 0, 0)); [wheel(k, .38, .24, (x, y, .38)) for x in (-.95, .95) for y in (-2.0, 1.5)]; k.M = T(0, .4, 0) @ R(0, 0, 90)
    k.box((2.6, .08, 1.0), (0, -1.06, 1.9), P('#ffe9b8')); k.box((2.4, .3, .06), (0, -1.2, 1.4), St('#c9ced6', .3, .9)); awning(k, 0, 2.75, 2.8, 1.1, '#ffd83b', '#ffffff'); k.panel(2.6, .66, (0, -1.08, .92), sign('truck')); k.box((2.2, .06, .06), (0, -1.1, 2.36), LAMP); k.M = Matrix.Identity(4); [k.sph(.1, (x, -2.86, .9), HEAD, 10) for x in (-.7, .7)]
    k = kit('ch1', 346); w = 11; body(k, w, 9, 10.6, '#9c4632', (3.95, 7.2, 10.5), '#f0e2c8', True); shop(k, -2.7, 4.8, name='oldbk', aw=('#6b1410', '#ffe9b8')); shop(k, 2.7, 4.8, name='coffee', aw=('#4b2a18', '#ffd98a'), kind='food')
    for z in (5.6, 8.8): [window(k, -4 + i * 2.0, z, 1.25, 1.8, 0, '#1c1d20', mull=2, sill=False) for i in range(5)]; [k.box((.24, .2, 6.4), (-5 + i * 2.0, -.04, 7.2), P('#8a3a28'), b=.03) for i in range(6)]
    parapet(k, w, 9, 10.6, '#f0e2c8'); tank(k, 3, 5, 11)
    k = kit('ch2', 347); w = 11; body(k, w, 9, 11.4, '#23212e', (3.95, 11.3), '#ff2e88', True); shop(k, -2.7, 4.8, name='music', kind='food', wall='#23212e'); shop(k, 2.7, 4.8, name='boutq', kind='silk')
    curtain(k, 0, -.03, 4.3, 9.6, 6.4, '#31263f', 2.4, 3.2, '#0c0a14'); neon(k, [(-3.6, -.22, 5.4), (-3.6, -.22, 7.8), (-2.4, -.22, 8.3), (-2.4, -.22, 5.9)], '#ff5fd2'); [k.torus(.32, .05, (x, -.22, z), St('#ff5fd2', e=4.5), 16, 6, (90, 0, 0)) for x, z in ((-3.92, 5.4), (-2.72, 5.9))]
    neon(k, [(0, -.22, 8.6), (.7, -.22, 7.0), (.2, -.22, 7.0), (.9, -.22, 5.2)], '#7df9ff', .045); neon(k, [(2.4 + 1.1 * cos(a), -.22, 7 + 1.1 * sin(a)) for a in np.linspace(0, 2 * pi, 22)], '#ffd83b'); neon(k, [(2.0, -.22, 7.3), (2.4, -.22, 6.6), (3.0, -.22, 7.6)], '#5effa1'); parapet(k, w, 9, 11.4, '#0c0a14')
    k = kit('ch3', 348); w = 10; body(k, w, 8, 8.2, '#efe3cc', (3.95, 8.1), '#2f6f5e', True); shop(k, -2.4, 4.4, name='sweets', aw=('#d81b60', '#fff1c7')); shop(k, 2.4, 4.4, name='robots', kind='shelf', aw=('#111827', '#5ef2ff')); [window(k, -3.4 + i * 2.27, 5.9, 1.2, 1.9, 0, '#2f6f5e', arch=True, shut='#2f6f5e') for i in range(4)]; tiled(k, w + .8, 8.6, 8.3, 2.0, '#a3452c')
    k = kit('bollards', 349); [k.lathe([(.12, 0), (.12, .7), (.15, .74), (.13, .84), (0, .9)], (0, -8 + i * 4, 0), P('#2b2f36', .4), 12) or k.lathe([(.125, 0), (.125, .1)], (0, -8 + i * 4, .56), St('#ffc400', .4), 12, cap=False) for i in range(5)]
    k = kit('ec1', 350); W_ = 22; k.box((W_, 12, .5), (0, 6, .25), P('#cfd6d8'), b=.05)                                         # curved glass campus block
    v, f, uu = [], [], []; m = 21; H_ = 12
    for i in range(m): a = pi * (.16 + .68 * i / (m - 1)); v += [(-14 * cos(a), 13 - 13 * sin(a), .5), (-14 * cos(a), 13 - 13 * sin(a), H_)]
    k.commit(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m - 1)], St('#2f5668', mat='window'), uvs=[[(i * 1.5, 0), (i * 1.5 + 1.5, 0), (i * 1.5 + 1.5, H_), (i * 1.5, H_)] for i in range(m - 1)])
    for z in (.6, 3.4, 6.3, 9.2, 12): k.tube([(-14.08 * cos(pi * (.16 + .68 * i / 20)), 13 - 13.08 * sin(pi * (.16 + .68 * i / 20)), z) for i in range(21)], .14, P('#ffffff', .4), 6)
    k.box((24, 6, 11.5), (0, 10.5, 6.2), P('#dfe5e6')); k.box((7, .3, 2.2), (0, -.35, 13.4), P('#0f172a'), b=.04); k.panel(6.8, 1.74, (0, -.52, 13.4), sign('campus')); [k.leaves((x, -1.2, .8), (1.4, .6, .5), 70, .14, ['#3f8f3a', '#5fae45'], .3) for x in (-8, -4, 4, 8)]
    k = kit('doubledeck', 351); L = 40                                                           # road deck below, metro above
    k.box((8.4, L, .6), (0, 0, 6.4), P('#cbc7bd', .8)); [k.box((.26, L, 1.0), (s * 4.1, 0, 7.1), P('#e4e0d6'), b=.04) for s in (1, -1)]; k.box((7, L, .5), (0, 0, 12.6), P('#d3cfc6')); [k.box((.26, L, 1.1), (s * 3.45, 0, 13.3), P('#e4e0d6'), b=.04) for s in (1, -1)]; [k.box((.03, L, .3), (s * 3.6, 0, 13.4), P('#ffd12e', .5)) for s in (1, -1)]
    for y in (-10, 10): k.lathe([(1.1, 0), (1.1, 5.2), (2.0, 6.1)], (0, y, 0), P('#c2beb4', .85), 24); k.lathe([(.9, 0), (.9, 4.6), (1.8, 5.5)], (0, y, 6.8), P('#c2beb4', .85), 24); k.lathe([(1.13, 0), (1.13, 1.0)], (0, y, .3), P('#ffcf3a'), 24, cap=False)


# ------------------------------------------------------------ the highways
def highway():
    k = kit('hwboard', 361); [k.cyl(.09, 4.2, (x, 0, 2.1), STEEL, 10) for x in (-1.7, 1.7)]; k.box((4.6, .12, 1.6), (0, 0, 4.0), St('#d9dde2', .4, .5), b=.05)
    for n in ('ram', 'cha', 'man', 'srp', 'nel', 'tum', 'chi', 'hos', 'has', 'skl', 'shi'): q = kit('tb_' + n, 362); q.panel(4.4, 1.41, (0, -.08, 4.0), sign('s_' + n))
    k = kit('milestone', 363); k.loft([(0, .28, .16, 0, 0, 5), (.5, .28, .16, 0, 0, 5), (.72, .24, .15, 0, 0, 3), (.84, .06, .1, 0, 0, 2)], P('#ffffff', .8), 16, 3); k.loft([(.5, .29, .17, 0, 0, 5), (.72, .25, .16, 0, 0, 3), (.85, .07, .11, 0, 0, 2)], P('#ffc400', .8), 16, 3)
    k = kit('crash', 364); [k.box((.14, .2, .8), (-4.5 + i * 2.25, .1, .4), STEEL) for i in range(5)]; [k.tube([(-5, 0, z), (5, 0, z)], .075, St('#c9ced6', .35, .8), 6) for z in (.56, .72)]
    k = kit('hw1', 365); w = 11; body(k, w, 8, 4.6, '#f0d9a8', (4.5,), '#1f7a3d'); [k.box((.3, .3, 3.2), (x, -3.0, 1.6), P('#1f7a3d'), b=.03) for x in (-5, -1.7, 1.7, 5)]; k.box((w + .4, 4, .16), (0, -1.6, 3.3), P('#b5532a', .7), (7, 0, 0), b=.03); k.box((w, .3, 1.3), (0, -3.1, 4.0), P('#1f7a3d')); k.panel(5, 1.28, (0, -3.27, 4.0), sign('dhaba')); [k.box((1.5, .8, .06), (x, -1.8, .78), P('#c23b2c', .5), b=.02) or [k.cyl(.03, .75, (x + a, -1.8, .38), STEEL, 6) for a in (-.6, .6)] for x in (-3.4, 0, 3.4)]; k.box((8, .1, 2.2), (0, -.06, 1.4), P('#ffe2b0', .9)); k.box((6, .1, .08), (0, -1.6, 3.1), LAMP); parapet(k, w, 8, 4.6, '#fff1dc', .5)
    k = kit('hw2', 366); w = 9; body(k, w, 7, 4.2, '#b9d3c4', (4.1,), '#ffffff', False); [k.box((3.6, .1, 2.6), (x, -.04, 1.5), P('#3a2a1e')) for x in (-2.1, 2.1)]; [k.box((3.4, .06, .04), (x, -.2, .6 + z * .6), WOOD2) for x in (-2.1, 2.1) for z in range(4)]; g = k.rng
    for x in (-2.1, 2.1): [k.box((.2, .14, .2 + g.random() * .2), (x - 1.5 + i * .38, -.24, .72 + r * .6 + .1), P(GOODS[int(g.random() * 8)], .4), b=.02) for i in range(9) for r in range(3)]
    awning(k, 0, 3.0, 8.4, 1.6, '#b3261e', '#ffe9b8'); k.panel(4.4, 1.12, (0, -.06, 3.6), sign('vada')); parapet(k, w, 7, 4.2, '#ffffff', .5)
    k = kit('hw3', 367); w = 10; body(k, w, 7, 7.4, '#cfb4d8', (3.9, 7.3), '#ffffff', True); shop(k, -2.4, 4.4, name='medical', aw=('#0c7a43', '#ffffff')); shop(k, 2.4, 4.4, name='fruit', aw=('#e4572e', '#fff7e0')); [window(k, -3.4 + i * 2.27, 5.6, 1.1, 1.4, 0, '#ffffff', hood='#8e44ad') for i in range(4)]; parapet(k, w, 7, 7.4, '#ffffff'); tank(k, 2.4, 3.6, 7.8)
    # Channapatna toy town
    k = kit('toyshop', 368); w = 10; body(k, w, 7, 5.4, '#ffd83b', (5.3,), '#b3261e'); k.box((8.6, .1, 3), (0, -.04, 1.6), P('#6b1410')); [k.box((8.4, .3, .06), (0, -.24, .5 + i * .74), WOOD2, b=.01) for i in range(4)]; C = ['#e02d2d', '#1f8a4c', '#ffc400', '#2e6fd0', '#ff7a1a']; g = k.rng
    for r in range(4):
        for i in range(16):
            x, z = -3.95 + i * .53, .54 + r * .74; c = P(C[(i + r) % 5], .25); q = (i + r * 2) % 3
            if q == 0: k.lathe([(.13, 0), (.15, .08), (.09, .2), (.11, .26), (.11, .36), (0, .46)], (x, -.26, z), c, 12)
            elif q == 1: [k.lathe([(.16 - j * .03, 0), (.16 - j * .03, .07)], (x, -.26, z + j * .08), P(C[(i + j) % 5], .25), 12) for j in range(4)]
            else: k.box((.34, .14, .12), (x, -.26, z + .16), c, b=.04); [k.cyl(.06, .18, (x + a, -.26, z + .07), P(C[(i + 2) % 5], .25), 9, (90, 0, 0)) for a in (-.1, .1)]
    k.box((w, .3, 1.5), (0, -.1, 4.2), P('#b3261e'), b=.04); k.panel(5.4, 1.38, (0, -.27, 4.2), sign('toys')); awning(k, 0, 3.3, 9, 1.1, '#b3261e', '#ffd500')
    k = kit('toyhorse', 369); c1, c2, c3 = P('#e02d2d', .22), P('#ffc400', .22), P('#1f8a4c', .22)                   # giant lacquered rocking horse
    for s in (1, -1): k.tube([(s * .7, y, .35 + (y / 2.6) ** 2 * .9) for y in np.linspace(-2.6, 2.6, 13)], .13, c3, 10); [k.tube([(s * .55, y * .7, 2.1), (s * .7, y, .55)], [.24, .15], c2, 10) for y in (-1.3, 1.3)]
    k.loft([(0, .3, .3), (.4, .72, .72), (1.6, .78, .8), (2.8, .72, .76), (3.2, .3, .3)], c1, 18, 3, T(0, 1.6, 2.5) @ R(90, 0, 0)); k.tube([(0, -1.2, 2.8), (0, -1.9, 3.8), (0, -2.2, 4.5)], [.55, .4, .36], c1, 14); k.loft([(0, .34, .36), (.5, .36, .4), (1.1, .26, .28), (1.35, .1, .1)], c1, 14, 3, T(0, -2.0, 4.6) @ R(115, 0, 0)); [k.lathe([(.12, 0), (0, .4)], (s * .2, -2.0, 4.85), c2, 8) for s in (1, -1)]; [k.sph(.07, (s * .34, -2.55, 4.6), BLK, 8) for s in (1, -1)]
    k.box((.16, 1.6, .5), (0, -1.55, 4.0), c2, (-52, 0, 0), b=.06); k.box((1.7, 1.0, .16), (0, 0, 3.28), c2, b=.06); [k.torus(r, .05, (0, y, 2.5), c2, 20, 6, (90, 0, 0)) for r, y in ((.8, -.8), (.8, .8))]; k.tube([(0, 1.6, 2.8), (0, 2.2, 2.6), (0, 2.4, 1.7)], [.18, .22, .05], c2, 10)
    # fields
    k = kit('cane', 370); g = k.rng
    for i in range(34): x, y = g.random() * 5 - 2.5, g.random() * 5 - 2.5; h = 2.4 + g.random() * .8; k.tube([(x, y, 0), (x + g.random() * .2 - .1, y, h)], .035, P('#a8b04a' if i % 3 else '#8f7a3a', .7), 5, cap=False)
    k.leaves((0, 0, 2.9), (2.7, 2.7, .7), 210, .34, ['#7fae3a', '#96c04a', '#6a9a34'], .9, .4, .2)
    k = kit('paddy', 371); k.box((19.6, 15, .08), (0, 0, .02), St('#3f7f6a', .06, .2)); [k.box((19.8, .5, .3), (0, y, .1), P('#7a5a34', .95), b=.06) for y in (-7.4, 0, 7.4)]; [k.box((.5, 15, .3), (x, 0, .1), P('#7a5a34', .95), b=.06) for x in (-9.7, 0, 9.7)]
    for i in range(30):
        for y in (-5.6, -3.8, -2, 2, 3.8, 5.6): x = -9.1 + i * .62; (k.commit([(x - .2, y, .04), (x + .2, y, .04), (x + .26, y - .05, .5), (x - .26, y + .05, .5)], [(0, 1, 2, 3)], St('#7cc24a', mat='leaf', jit=.2)) if abs(x) > .4 else None)
    k = kit('canal', 372); k.box((5, 20, .06), (0, 0, .02), St('#2f7f86', .04, .3)); [k.box((.6, 20, .7), (s * 2.7, 0, .2), P('#b7ab96', .9), b=.06) for s in (1, -1)]
    # Srirangapatna
    k = kit('fortwall', 373); g = k.rng; k.box((20, 2.2, 5), (0, 1.2, 2.5), P('#9a8a74', .95))
    for r in range(7): [k.box((1.55, .16, .62), (-9.2 + i * 1.65 + (r % 2) * .8, .06, .4 + r * .7), P('#a5957e', .95, jit=.24), b=.05) for i in range(12) if -9.2 + i * 1.65 + (r % 2) * .8 < 9.4]
    [k.box((1.1, .8, 1.0), (-9.3 + i * 1.86, .4, 5.4), P('#a5957e', .95, jit=.12), b=.1) for i in range(11)]
    k = kit('fortgate', 374); [(k.lathe([(2.3, 0), (2.1, 3), (2.05, 6.4), (2.3, 6.6), (2.3, 7.4)], (s * 7.1, 0, 0), P('#a5957e', .95), 20), [k.box((.5, .5, .7), (s * 7.1 + 2.0 * cos(a), 2.0 * sin(a), 7.7), P('#a5957e', .95), b=.06) for a in np.arange(9) * 2 * pi / 9]) for s in (1, -1)]; k.box((10.4, 1.8, 2.2), (0, 0, 7.0), P('#a5957e', .95), b=.08); [k.box((.8, .8, .8), (-4 + i * 2, 0, 8.4), P('#a5957e', .95), b=.08) for i in range(5)]; k.panel(4.4, 1.38, (0, -.93, 6.95), sign('s_srp')); k.panel(4.4, 1.38, (0, .93, 6.95), sign('s_srp'), 180)
    k = kit('riverbridge', 375); L = 40; [(k.box((.36, L, .5), (s * 5.4, 0, .25), CONC, b=.03), [k.box((.3, .3, 1.0), (s * 5.4, -L / 2 + 1 + i * 2, .7), CONC, b=.03) for i in range(20)], [k.box((.12, L, .12), (s * 5.4, 0, z), CONC) for z in (.7, 1.1)]) for s in (1, -1)]; k.box((11.4, L, 1.2), (0, 0, -.64), CONC2); [k.box((10, 1.6, 6), (0, y, -4), CONC2, b=.2) for y in (-15, -5, 5, 15)]
    k = kit('river', 376); k.box((160, 40, .06), (0, 0, 0), St('#2a7488', .05, .3)); g = k.rng; [k.sph(.8 + g.random() * 1.8, ((9 + g.random() * 40) * (1 if i % 2 else -1), g.random() * 34 - 17, 0), P('#9a8f80', .92, jit=.2), 8, (1.3, 1, .55)) for i in range(24)]
    # Tumakuru Road
    k = kit('factory', 377); body(k, 18, 12, 7, '#9fb0b8', (6.9,), '#e4572e'); [k.prism([(-3, 0), (3, 0), (3, .5), (-3, 2.6)], 12, P('#c9d3d8'), T(x, 6, 7)) for x in (-6, 0, 6)]; [window(k, -7.4 + i * 2.1, 4.6, 1.7, 1.3, 0, '#e8ecee', sill=False) for i in range(8)]; k.box((5, .2, 3.6), (0, -.03, 1.8), St('#5b6770', .45, .5)); [k.box((5, .05, .06), (0, -.15, .4 + i * .4), STEEL) for i in range(9)]; [k.lathe([(.8, 0), (.6, 13), (.7, 13.2), (.7, 13.8)], (x, 10, 6), P('#c9826a'), 16) for x in (-7, 7)]; k.panel(5, 1.28, (0, -.06, 6.2), sign('robots'))
    k = kit('windmill', 378); k.lathe([(1.3, 0), (.7, 30)], (0, 0, 0), P('#f4f6f7', .4), 18); k.box((1.4, 3.4, 1.4), (0, .3, 30.5), P('#f4f6f7', .4), b=.3, seg=2); k.lathe([(.8, 0), (.6, .6), (0, 1.0)], (0, -1.4, 30.5), P('#f4f6f7', .4), 14, (90, 0, 0))
    for i, d in ((i, d) for i in range(3) for d in (1, -1)): k.commit([(-.5, -1.9, 0), (.5, -1.8, 0), (.75, -1.85, 4), (.1, -1.95, 17), (-.1, -1.95, 17), (-.45, -1.9, 4)], [(0, 1, 2, 3, 4, 5)[::d]], P('#ffffff', .4), T(0, 0, 30.5) @ R(0, 20 + i * 120, 0))
    k = kit('hillfort', 379); rocks(k, 24, 17, 6, ['#a5866a', '#b89777', '#8f7359'])
    for i in range(13): x = -18 + i * 3; z = 5.5 + 4.2 * sin(pi * i / 12); k.box((3.2, 1.4, 4), (x, -9 + 5 * abs(sin(pi * i / 12 + .2)) - 3, z), P('#c2a47e', .95, jit=.12), b=.08); [k.box((.7, 1.5, .7), (x + a, -9 + 5 * abs(sin(pi * i / 12 + .2)) - 3, z + 2.3), P('#c2a47e', .95), b=.06) for a in (-1, .3)]
    [k.lathe([(2.4, 0), (2.1, 7), (2.4, 7.2), (2.4, 8)], (x, -10, z), P('#c2a47e', .95), 14) for x, z in ((-18, 1), (0, 5), (18, 1))]; k.box((3, 3, 2.6), (3, 0, 17), P('#d8c096'), b=.08); k.lathe([(2, 0), (1.4, 1), (.4, 2), (0, 2.8)], (3, 0, 18.3), P('#d8c096'), 8)
    k = kit('dam', 380); k.prism([(-30, 0), (30, 0), (30, 11), (-30, 11)], 3, P('#b9b4aa', .9)); [k.box((1.0, 5, 12.6), (-28 + i * 4, -1, 6.3), CONC2, b=.08) for i in range(15)]; [k.box((2.9, .3, 4), (-26 + i * 4, -1.7, 8.4), St('#5b6770', .4, .6)) for i in range(14)]; [k.box((2.6, 2.4, 6.6), (-26 + i * 4, -2.2, 3.3), St('#dfeef2', .3, 0), (-10, 0, 0), b=.3) for i in range(14) if i % 3 != 1]; k.box((60, 3.4, .4), (0, 0, 12.8), CONC); k.box((70, 12, .1), (0, -8, .1), St('#3f8f9a', .05, .3))
    # Hassan Road
    k = kit('hoysala', 381); C, C2 = '#8f8a78', '#a7a18c'; n = 16                                                     # star-shaped soapstone hall
    def star(r, z, h, c): pts = [((r if i % 2 else r * .86) * cos(2 * pi * i / (2 * n)), (r if i % 2 else r * .86) * sin(2 * pi * i / (2 * n))) for i in range(2 * n)]; k.commit([(x, y, z) for x, y in pts] + [(x, y, z + h) for x, y in pts], [(i, (i + 1) % (2 * n), 2 * n + (i + 1) % (2 * n), 2 * n + i) for i in range(2 * n)] + [tuple(range(2 * n, 4 * n))], P(c, .85))
    star(7.4, 0, .7, C2); star(6.6, .7, .4, C); [star(5.6 + (.18 if j % 2 else 0), 1.1 + j * .36, .34, [C, C2][j % 2]) for j in range(10)]; star(6.4, 4.7, .3, C2); [star(5.2 - j * .72, 5.0 + j * .62, .6, [C2, C][j % 2]) for j in range(6)]; k.lathe([(1.3, 0), (1.4, .4), (.5, .9), (.7, 1.2), (.1, 1.7), (0, 2)], (0, 0, 8.7), P(C2), 14); k.box((2, .3, 2.8), (0, -5.75, 2.5), P('#2a2620')); [k.lathe([(.4, 0), (.45, .3), (.3, .5), (.42, 1.4), (.24, 1.7), (.42, 2.2), (.5, 2.9)], (x, -6.6, .7), P(C2, .4), 18) for x in (-1.7, 1.7)]; k.box((5, 2.4, .4), (0, -6, 3.8), P(C2), b=.05); [k.box((3, .5, .24), (0, -7.4 - i * .5, .58 - i * .22), P(C2)) for i in range(3)]
    k = kit('coffeebush', 382); g = k.rng
    for i in range(7): x, y = g.random() * 5 - 2.5, g.random() * 4 - 2; r = .6 + g.random() * .25; k.leaves((x, y, r), (r, r, r * .95), 52, .15, ['#1f5f2c', '#2f7a37', '#276b30'], .3); [k.sph(.05, (x + r * .85 * cos(a), y + r * .85 * sin(a), r * (.7 + .5 * (q % 2))), P('#c8232c', .35), 6) for q, a in enumerate(np.arange(6) * 1.1)]
    k = kit('estate', 383); w = 12; body(k, w, 8, 4.2, '#fff7e6', (), '#fff'); pillar_verandah(k, w, 6, h=2.9, floor='#8a2f22'); door(k, 0, 1.4, 2.4, y=-.02); [window(k, x, 1.7, 1.2, 1.5, -.05, '#ffffff', shut='#2f6f5e') for x in (-4, -2.2, 2.2, 4)]; tiled(k, w + 1.6, 11, 4.3, 3.0, '#a8452c', 3.2); k.box((3.6, .1, .95), (0, -1.88, 3.1), P('#3b2414')); k.panel(3.5, .9, (0, -1.95, 3.1), sign('estate'))
    k = kit('ghatwall', 384); g = k.rng; [k.box((1.9, .7, .72), (-9 + i * 2 + (r % 2) * .5, .3 + r * .14, .36 + r * .72), P('#7d8274', .95, jit=.25), b=.1) for r in range(5) for i in range(10)]; [k.leaves((-8 + i * 2.7, .9, 4.0), (1.6, .9, .8), 60, .2, ['#1f5f2c', '#2f7a37', '#4f9a45'], .4) for i in range(7)]
    k = kit('hillgreen', 385); g = k.rng; m, q = 26, 7; v, f = [], []
    for j in range(q + 1):
        for i in range(m): a = 2 * pi * i / m; rr = 26 * cos(pi / 2 * j / q) * (1 + .13 * sin(a * 3 + 1) + .08 * sin(a * 7)); v.append((rr * cos(a) * 1.3, rr * sin(a), 17 * sin(pi / 2 * j / q) * (1 + .1 * sin(a * 2 + j)) - .5))
    k.commit(v, [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(q) for i in range(m)], P('#3f7f3a', .95, jit=.1))
    for i in range(46): a, t = g.random() * 6.28, g.random(); e = pi / 2 * t * .9; rr = 26 * cos(e); k.leaves((rr * cos(a) * 1.3, rr * sin(a), 17 * sin(e) + .6), (3.2, 3.0, 1.8), 15, 1.0, ['#2f7a37', '#276b30', '#4f9a45', '#3f8f3a'], .3, .8)
    k = kit('waterfall', 386); rocks(k, 16, 6, 3.6, ['#5f6458', '#6f7466', '#4f5449']); k.loft([(0, 1.6, .5, 0, -5.4, 3), (4, 1.3, .4, .2, -4.6, 3), (9, 1.0, .35, 0, -3, 3), (11.5, .9, .5, 0, -1.4, 3)], St('#eaf6fa', .2, 0), 14, 3); [k.sph(.5, (x, -6.2, .3), P('#ffffff', .6), 8, (1.4, 1, .5)) for x in (-1.2, 0, 1.2)]; [k.leaves((x, -2, z), (1.6, 1.6, 1.2), 50, .3, ['#2f7a37', '#4f9a45'], .4) for x, z in ((-5, 6), (5, 7), (-4, 9.5), (4.5, 3))]
    k = kit('areca', 387); [k.tube([(x, y, 0), (x + .1, y, 9 + q)], [.12, .09], P('#a9a48c', .9), 8) or [k.tube([(x + .1, y, 9 + q), (x + .1 + 1.1 * cos(a), y + 1.1 * sin(a), 9.7 + q), (x + .1 + 1.9 * cos(a), y + 1.9 * sin(a), 8.9 + q)], [.05, .04, .01], P('#5f9a3a'), 4) or k.leaves((x + .1 + 1.3 * cos(a), y + 1.3 * sin(a), 9.4 + q), (.7, .7, .3), 12, .32, ['#4f9a45', '#69b04a'], .7, .5) for a in np.arange(6) * 1.05] for x, y, q in ((0, 0, 0), (1.6, 1.0, 1.0), (-1.4, 1.3, .5))]


# ------------------------------------------------------------ moving hazards
def hazards():
    Y = P('#ffc800', .45)
    k = kit('crane', 391); k.box((2.4, 2.4, .6), (0, 0, .3), CONC, b=.05)
    for z in np.arange(0, 13, 1.3): [k.tube([(sx * .55, sy * .55, z), (sx * .55, sy * .55, z + 1.3)], .06, Y, 5) for sx in (1, -1) for sy in (1, -1)]; [k.tube([(-.55, s * .55, z), (.55, s * .55, z + 1.3)], .04, Y, 4) for s in (1, -1)]
    [k.tube([(-3, y, 13), (12, y, 13)], .07, Y, 5) for y in (-.5, .5)]; k.tube([(-3, 0, 14.1), (12, 0, 14.1)], .07, Y, 5); [k.tube([(-3 + i * 1.5, -.5, 13), (-2.25 + i * 1.5, 0, 14.1), (-1.5 + i * 1.5, .5, 13)], .035, Y, 4) for i in range(10)]; k.box((1.6, 1.5, 1.2), (-2.6, 0, 12.4), CONC, b=.06); k.box((1.3, 1.3, 1.5), (0, -.9, 12.2), P('#1f6fb5', .4), b=.08); k.box((1.1, .05, .8), (0, -1.57, 12.4), GLS)
    k = kit('hookload', 392); k.tube([(0, 0, 2.7), (0, 0, 13)], .03, BLK, 5); k.box((.3, .3, .4), (0, 0, 2.9), Y, b=.05); [k.tube([(x, 0, 2.05), (0, 0, 2.75)], .025, BLK, 4) for x in (-.7, .7)]; k.box((1.9, .7, 1.7), (0, 0, 1.2), CONC, b=.06); [k.panel(1.8, .225, (0, y, 1.75), sign('chev'), q) for y, q in ((-.36, 0), (.36, 180))]; [k.sph(.08, (x, -.36, .6), St('#ff3a1a', e=4), 8) for x in (-.8, .8)]
    k = kit('movebar', 393); k.box((2.0, .5, 1.25), (0, 0, .92), P('#ff5a14', .5), b=.06); [k.panel(1.9, .487, (0, y, 1.12), sign('work'), q) for y, q in ((-.26, 0), (.26, 180))]; [wheel(k, .17, .12, (x, y, .17)) for x in (-.8, .8) for y in (-.3, .3)]; k.box((.24, .24, .2), (0, 0, 1.66), St('#ffb01a', e=5), b=.05); [k.box((.4, .02, .16), (-.7 + i * .7, -.27, .55), P('#ffffff', .4)) for i in range(3)]
    k = kit('parcelbox', 394); [(k.box((w, .62, h), (x, 0, z + h / 2), P('#c98f55', .85), b=.025), k.box((w + .01, .1, h + .01), (x, 0, z + h / 2), P('#ff7a1a', .5)), k.panel(min(w, .6) * .8, min(w, .6) * .4, (x, -.32, z + h * .5), sign('dabba'))) for x, z, w, h in ((-.45, 0, .85, .5), (.5, 0, .8, .42), (-.1, .46, .7, .32))]


# ------------------------------------------------------------ one special thing for each area
deg = lambda a: float(a) * 180 / pi
def special():
    # KR Market: a porter pushes a cart of marigolds across the road (it rolls towards +x)
    k = kit('handcart', 420); WDK, SK, HR = P('#8a5a33', .75), P('#7a4c30', .6), P('#17110f', .5); g = k.rng
    k.box((2.0, 1.1, .1), (.25, 0, .72), WDK, b=.02); [k.box((2.0, .06, .16), (.25, y, .8), P('#1f8f86', .5), b=.015) for y in (-.55, .55)]; [k.box((.06, 1.1, .16), (x, 0, .8), P('#1f8f86', .5), b=.015) for x in (-.75, 1.25)]
    for y in (-.6, .6): k.torus(.33, .04, (.3, y, .36), RUB, 24, 8, (90, 0, 0)); [k.tube([(.3 - .31 * cos(a), y, .36 - .31 * sin(a)), (.3 + .31 * cos(a), y, .36 + .31 * sin(a))], .014, P('#e4572e'), 5) for a in np.arange(5) * pi / 5]
    [k.tube([(-.72, y, .78), (-1.05, y, .98)], .03, WDK, 6) for y in (-.3, .3)]; k.tube([(-1.05, -.34, .98), (-1.05, .34, .98)], .03, WDK, 6)
    for i in range(64): a, r = g.random() * 6.28, g.random() ** .5; x, y = .25 + .82 * r * cos(a), .42 * r * sin(a); k.sph(.12, (x, y, .86 + .42 * (1 - r * r) + g.random() * .05), P(['#ff8c1a', '#ffb800', '#ffd83b', '#f4f4ee'][int(g.random() * 3.4)], .85), 8, (1, 1, .75))
    [k.torus(.3, .05, (.25 + dx, -.5, .84), P(c, .85), 16, 6, (78, 0, 0)) for dx, c in ((-.5, '#ff8c1a'), (.15, '#ffffff'), (.75, '#ffb800'))]
    k.loft([(.1, .15, .15, -1.35, 0, 2.3), (.5, .17, .15, -1.33, 0, 2.3), (.9, .15, .13, -1.3, 0, 2.3)], P('#f4efe4', .75), 20, 3); [k.box((.24, .1, .08), (-1.32, y, .04), SK, b=.03) for y in (-.09, .09)]; k.loft([(.86, .13, .16, -1.3, 0, 2.4), (1.1, .13, .18, -1.26, 0, 2.4), (1.32, .1, .16, -1.22, 0, 2.4), (1.4, .05, .06, -1.2, 0, 2)], P('#c2185b', .75), 20, 3)
    [k.tube([(-1.22, y * .19, 1.3), (-1.18, y * .27, 1.1), (-1.06, y * .24, 1.0)], [.052, .044, .034], SK, 10) for y in (-1, 1)]; k.sph(.125, (-1.17, 0, 1.55), SK, 18, (1, .92, 1.08)); k.lathe([(0, .13), (.1, .1), (.155, .03), (.15, -.03), (.1, -.05), (0, -.04)], (-1.18, 0, 1.63), P('#ffd98a', .8), 18); [k.sph(.013, (-1.055, y, 1.565), BLK, 8) for y in (-.045, .045)]
    # Namma Metro: a service ramp up to the train roof
    k = kit('rooframp', 421); H, L_ = 3.62, 8.0
    k.box((2.1, L_ * 1.09, .13), (0, 0, H / 2 - .03), P('#ffc800', .5), (deg(np.arctan2(H, L_)), 0, 0)); [k.box((.09, L_ * 1.09, .16), (x, 0, H / 2 + .06), P('#22242a', .5), (deg(np.arctan2(H, L_)), 0, 0), b=.02) for x in (-1.05, 1.05)]
    [k.box((1.9, .1, .05), (0, -L_ / 2 + .6 + i * .74, .02 + (.6 + i * .74) / L_ * H), P('#22242a', .6), (deg(np.arctan2(H, L_)), 0, 0)) for i in range(10)]; [k.box((.12, .12, z), (x, y, z / 2), P('#5b2a86', .5)) for x in (-.9, .9) for y, z in ((0, 1.6), (2, 2.5), (3.8, 3.3))]; [k.sph(.07, (x, -L_ / 2 + .3, .28), St('#39ff6a', e=5), 8) for x in (-1.0, 1.0)]
    # Cubbon Park and Lalbagh: a garden sprinkler
    k = kit('sprinkler', 422); WT = St('#c9ecff', .08); [(k.cyl(.05, 1.3, (x, 0, .65), P('#2f7d4a'), 10), k.sph(.08, (x, 0, 1.32), CHR, 10), k.cyl(.16, .05, (x, 0, .03), P('#2f7d4a'), 14)) for x in (-1.12, 1.12)]
    for j, (h, r) in enumerate(((1.28, .03), (1.55, .035), (1.85, .03), (2.12, .024))): k.tube([(-1.12, 0, 1.3), (-.6, 0, (1.3 + h) / 2 + .08 + j * .05), (0, 0, h), (.6, 0, (1.3 + h) / 2 + .08 + j * .05), (1.12, 0, 1.3)], r, WT, 7); [k.sph(.035, (-.9 + i * .3, (-1) ** i * .05, h + .06 - abs(-.9 + i * .3) * (h - 1.3) * .75), WT, 6) for i in range(7)]
    # Shiradi Ghat: rocks that have come down; Hampi: a boulder that has started to roll
    k = kit('rockfall', 423); rocks(k, 5, .62, .42, ['#7a746a', '#8c8579', '#665f56'], 3)
    k = kit('rollstone', 424); k.sph(1.0, (0, 0, 0), P('#b98a5e', .9, jit=.12), 26); [k.sph(.2 + .14 * g.random(), (Vector((g.normal(), g.normal(), g.normal())).normalized() * .84), P(['#a87848', '#c79a6b', '#96683c'][i % 3], .92), 10) for i in range(34)]; [k.tube([Vector((cos(a), sin(a) * .2, sin(a))) * 1.0 for a in np.linspace(b, b + 1.6, 7)], .025, P('#5a4028'), 5) for b in (.3, 2.6, 4.6)]
    # Mangaluru: a wave that washes over the road (its front edge is at +x)
    k = kit('wave', 425); WV, FO = St('#6fc6cf', .08), St('#f4fbfb', .5); n = 22; e = [3.5 + .34 * sin(i * .9) + .16 * sin(i * 2.3) for i in range(n + 1)]; ys = [-6 + 12 * i / n for i in range(n + 1)]
    for a, b, z, m in ((-9, -.55, .045, WV), (-.55, 0, .075, FO)): v = [(x, y, z) for i, y in enumerate(ys) for x in ((a if m is WV else e[i] + a), e[i] + b)]; k.commit(v, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(n)], m)
    [k.tube([(e[i] - .1 - o, ys[i], .07) for i in range(n + 1)], r, FO, 6) for o, r in ((0, .085), (1.4, .03), (2.7, .025))]; [k.sph(.1 + .1 * g.random(), (e[i % n] - .2 - g.random() * .8, ys[i % n] + g.random() * .4, .06), FO, 7, (1, 1, .5)) for i in range(40)]


# ------------------------------------------------------------ the set for the opening film, and the ticket gate
def film():
    WL, WD, DK, WH, TE = P('#efe6d6', .85), P('#b98452', .6), P('#2a2f3a', .5), P('#f7f5ef', .6), P('#1f8f86', .6)
    k = kit('office', 401); k.box((11, 8, .1), (0, 0, -.05), P('#a86f45', .55)); [k.box((11, .015, .004), (0, -4 + i * .5, .002), P('#8a5836', .6)) for i in range(17)]
    k.box((11, .2, .9), (0, 4, .45), WL); k.box((11, .2, .55), (0, 4, 3.2), WL); [k.box((w, .2, 2.1), (x, 4, 1.95), WL) for x, w in ((-5.35, .3), (-1.5, .35), (1.55, .35), (5.35, .3))]; [k.box((.06, .12, 2.1), (x, 4, 1.95), WH) for x in (-3.4, 0.02, 3.45)]; [k.box((11, .14, .06), (0, 4, z), WH) for z in (.93, 2.9, 1.95)]
    k.box((.2, 8, 3.5), (5.5, 0, 1.75), P('#e6b04a', .85)); k.box((.2, 8, 3.5), (-5.5, 0, 1.75), WL); [k.box((11, .03, .12), (0, 3.88, .06), WD)]; k.box((.03, 8, .12), (5.38, 0, .06), WD)
    # meeting room, front left, with a sliding door on its right-hand side
    for x in (-5.4, -3.6): k.box((.08, .08, 2.6), (x, .4, 1.3), DK)
    k.box((.08, .08, 2.6), (-1.9, .4, 1.3), DK); k.box((3.6, .1, .12), (-3.65, .4, 2.62), DK); k.box((1.75, .05, 1.0), (-4.5, .4, .52), P('#bfe3e6', .25)); k.box((1.75, .05, .05), (-4.5, .4, 1.05), DK); [k.box((1.75, .03, .05), (-4.5, .4, z), P('#bfe3e6', .3)) for z in (1.3, 1.55, 1.8)]; k.box((.06, 3.5, 2.6), (-1.9, 2.2, 1.3), P('#d8ecea', .4)); k.box((.09, 3.5, .1), (-1.9, 2.2, 2.62), DK)
    k.box((2.2, 1.0, .06), (-3.7, 2.4, .76), WD, b=.02); [k.box((.07, .07, .74), (-3.7 + a * .95, 2.4 + b * .38, .37), DK) for a in (-1, 1) for b in (-1, 1)]; k.box((.5, .03, .34), (-3.7, 2.45, 1.02), DK, (-12, 0, 0), b=.01); k.box((.5, .34, .02), (-3.7, 2.24, .8), DK, b=.01); k.box((1.5, .05, .95), (-5.36, 2.4, 1.6), WH, (0, 0, 90)); [k.box((1.0 - i * .2, .01, .025), (-5.32, 2.3, 1.85 - i * .16), TE, (0, 0, 90)) for i in range(4)]
    # her desk, with the runner's spare parts
    k.box((2.5, .95, .07), (2.6, 1.7, .77), WD, b=.02); [k.box((.07, .07, .74), (2.6 + a * 1.12, 1.7 + b * .38, .37), DK) for a in (-1, 1) for b in (-1, 1)]; k.box((.95, .05, .56), (2.75, 1.95, 1.22), DK, b=.02); k.box((.88, .02, .49), (2.75, 1.915, 1.22), St('#2bd6c4', e=.9)); [k.box((.5 - i * .1, .01, .03), (2.6, 1.9, 1.36 - i * .09), St('#ffffff', e=1.4)) for i in range(4)]; k.box((.1, .1, .16), (2.75, 1.97, .88), DK); k.box((.5, .17, .025), (2.7, 1.5, .82), WH, b=.01)
    k.cyl(.045, .1, (1.62, 1.55, .86), P('#c2185b'), 16); k.lathe([(0, 0), (.13, 0), (.17, .26), (.15, .26), (0, .22)], (3.6, 1.8, .81), P('#c65b3a'), 16); [k.sph(.12, (3.6 + .1 * cos(a), 1.8 + .1 * sin(a), 1.2 + .05 * (i % 2)), P('#3f9a48', .7), 10, (.45, .45, 1.6), (18 * cos(a), 18 * sin(a), 0)) for i, a in enumerate(np.arange(6) * 1.05)]
    k.box((.5, .5, .08), (2.5, .75, .5), P('#1746a2'), b=.03); k.box((.48, .07, .55), (2.5, .52, .85), P('#1746a2'), b=.03); k.cyl(.03, .42, (2.5, .75, .26), CHR, 8); k.cyl(.27, .05, (2.5, .75, .04), DK, 18)
    for z in (1.0, 1.55, 2.1): k.box((.36, 2.6, .04), (5.2, -.6, z), WD)
    for i, (y, z, c) in enumerate(((-1.6, 1.0, '#f7f1e6'), (-1.0, 1.0, '#c2185b'), (-.3, 1.0, '#5ff0ff'), (.3, 1.0, '#ff7a1a'), (-1.4, 1.55, '#ffc43b'), (-.6, 1.55, '#1746a2'), (.2, 1.55, '#f7f1e6'), (-1.5, 2.1, '#7ac74f'), (-.7, 2.1, '#ff7a1a'), (.1, 2.1, '#8e44ad'))): (k.sph(.13, (5.18, y, z + .15), P(c, .35), 16) if i % 3 == 0 else k.box((.24, .3, .24), (5.18, y, z + .14), P(c, .5), b=.03) if i % 3 == 1 else k.cyl(.1, .26, (5.18, y, z + .15), P(c, .4), 16))
    k.panel(2.6, .65, (.05, 3.87, 3.22), sign('lab')); k.lathe([(0, 0), (.2, 0), (.26, .42), (.23, .42), (0, .36)], (4.7, 3.3, 0), P('#c65b3a'), 18); [k.sph(.3, (4.7 + .22 * cos(a), 3.3 + .22 * sin(a), .85 + .2 * (i % 3)), P(['#2f8f3a', '#3f9a48', '#56a83a'][i % 3], .7), 12, (.4, .4, 1.5), (24 * cos(a), 24 * sin(a), 0)) for i, a in enumerate(np.arange(8) * .785)]; k.loft([(.004, 1.5, 1.05, 1.0, -1.5, 2.6), (.012, 1.5, 1.05, 1.0, -1.5, 2.6)], P('#8c0a26', .95), 40, 1); k.loft([(.013, 1.32, .88, 1.0, -1.5, 2.6), (.016, 1.32, .88, 1.0, -1.5, 2.6)], P('#e8b53a', .95), 40, 1); k.loft([(.017, 1.2, .77, 1.0, -1.5, 2.6), (.02, 1.2, .77, 1.0, -1.5, 2.6)], P('#a3125c', .95), 40, 1)
    for x in (1.2, 3.6): k.tube([(x, 1.2, 3.4), (x, 1.2, 2.75)], .012, DK, 5); k.lathe([(.05, .2), (.09, .16), (.24, 0), (.22, 0), (.07, .13), (0, .16)], (x, 1.2, 2.56), P('#e8b53a', .4), 20); k.sph(.07, (x, 1.2, 2.6), LAMP, 12)
    k = kit('officedoor', 402); k.box((1.66, .05, .95), (0, 0, .5), P('#bfe3e6', .25)); [k.box((1.66, .06, .06), (0, 0, z), DK) for z in (.04, 1.0, 2.5)]; [k.box((.06, .06, 2.5), (x, 0, 1.25), DK) for x in (-.82, .82)]; [k.box((1.66, .03, .05), (0, 0, z), P('#bfe3e6', .3)) for z in (1.28, 1.52, 1.76)]; k.tube([(.68, -.06, 1.0), (.68, -.06, 1.4)], .02, CHR, 8)
    k = kit('officesign', 403); k.box((1.5, .07, .42), (0, 0, 0), DK, b=.03); k.panel(1.42, .355, (0, -.045, 0), sign('dnd')); k.sph(.05, (0, -.02, .27), St('#ff2a1a', e=5), 10)
    # the street door of the lab: a porch that stands in front of the building line
    k = kit('officegate', 406); k.box((4.6, 1.5, .1), (0, -.1, .05), P('#c9bfae', .8), b=.02); [k.box((.42, .42, 3.0), (x, -.62, 1.6), P('#f4ecdc', .7), b=.04) for x in (-2.0, 2.0)]; [k.box((.5, .5, .18), (x, -.62, z), P('#1f8f86', .6), b=.03) for x in (-2.0, 2.0) for z in (.2, 3.02)]
    k.box((4.9, 1.7, .3), (0, -.1, 3.25), P('#1f8f86', .55), b=.05); k.box((4.9, .1, .1), (0, -.94, 3.06), P('#ffc43b', .4), b=.02); k.box((3.5, .14, .92), (0, -.86, 3.82), P('#1b1147', .5), b=.04); k.panel(3.3, .825, (0, -.94, 3.82), sign('lab')); [k.box((.05, .3, .05), (x, -.95, 4.32), CHR) for x in (-1.2, 0, 1.2)]
    k.box((4.4, .1, 3.0), (0, .55, 1.6), P('#efe6d6', .8)); k.box((2.2, .06, 2.5), (0, .48, 1.35), P('#203040', .2)); [k.box((.07, .1, 2.55), (x, .46, 1.36), CHR) for x in (-1.12, 0, 1.12)]; k.box((2.3, .1, .08), (0, .46, 2.62), CHR); [k.tube([(x, .4, 1.0), (x, .4, 1.5)], .02, CHR, 8) for x in (-.13, .13)]; k.box((1.6, .8, .015), (0, -.3, .108), P('#7a2f1c', .95), b=.005)
    for x in (-1.75, 1.75): k.lathe([(0, 0), (.17, 0), (.23, .38), (.2, .38), (0, .32)], (x * .92, .18, .1), P('#c65b3a'), 16); [k.sph(.17, (x * .92 + .13 * cos(a), .18 + .13 * sin(a), .72 + .12 * (i % 2)), P(['#2f8f3a', '#3f9a48'][i % 2], .7), 10, (.45, .45, 1.6), (20 * cos(a), 20 * sin(a), 0)) for i, a in enumerate(np.arange(6) * 1.05)]
    # towing: the truck, its hook, and the sign that explains why
    YL, RB = P('#ffc800', .45), P('#22242a', .75)
    k = kit('towtruck', 407); k.box((1.9, 1.5, 1.35), (0, -1.75, 1.2), P('#f7f7f5', .35), b=.12, seg=3); k.box((1.7, .06, .62), (0, -2.5, 1.52), GLS, (-8, 0, 0), b=.03); [k.box((.04, .8, .5), (x, -1.75, 1.5), GLS, b=.02) for x in (-.95, .95)]; k.box((1.94, 1.52, .16), (0, -1.75, .86), YL); k.box((1.8, .12, .22), (0, -2.52, .55), DK, b=.03); [k.sph(.12, (x, -2.5, .82), HEAD, 12, (1, .4, 1)) for x in (-.7, .7)]
    k.box((1.95, 3.0, .22), (0, .55, .78), YL, b=.04); [k.box((.08, 2.9, .3), (x, .55, 1.0), YL, b=.02) for x in (-.93, .93)]; k.box((1.2, .5, .7), (0, -.5, 1.2), DK, b=.05); [k.box((.22, .3, .06), (x, 2.06, .8), TAIL) for x in (-.75, .75)]; [k.panel(1.5, .375, (x, .55, .8), sign('tow'), q) for x, q in ((-.985, -90), (.985, 90))]
    k.tube([(0, -.35, 1.5), (0, .6, 2.9), (0, 3.3, 3.55)], .1, YL, 10); k.tube([(0, .2, 1.1), (0, 1.5, 3.05)], .055, CHR, 8); k.cyl(.17, .14, (0, 3.3, 3.55), DK, 16, (0, 90, 0)); [k.box((.12, .12, .1), (x, -1.75, 1.95), St(c, e=5), b=.03) for x, c in ((-.45, '#ff3a1a'), (.45, '#ffb01a'))]; k.box((1.2, .2, .07), (0, -1.75, 1.89), DK, b=.02); [wheel(k, .42, .26, (x, y, .42)) for x in (-.88, .88) for y in (-1.85, 1.05)]
    k = kit('towchain', 408); k.tube([(0, 0, 0), (0, 0, 1)], .022, CHR, 6)
    k = kit('towhook', 409); k.tube([(0, 0, .22), (0, 0, .1), (.09, 0, .02), (.05, 0, -.08), (-.06, 0, -.05)], .028, YL, 8); k.sph(.06, (0, 0, .22), DK, 10); [k.tube([(0, 0, .12), (x, y, -.12)], .014, DK, 5) for x in (-.42, .42) for y in (-.5, .5)]
    k = kit('noparking', 410); k.cyl(.045, 2.5, (0, 0, 1.25), CHR, 10); k.cyl(.19, .06, (0, 0, .03), DK, 14); k.cyl(.42, .03, (0, -.05, 2.5), P('#1746a2', .4), 36, (90, 0, 0)); k.torus(.39, .05, (0, -.075, 2.5), P('#e0202c', .4), 36, 8, (90, 0, 0)); k.box((.74, .025, .085), (0, -.08, 2.5), P('#e0202c', .4), (0, 45, 0)); k.box((.66, .03, .24), (0, -.05, 1.93), P('#ffffff', .4), b=.02); [k.box((.3, .012, .045), (0, -.07, 1.93 + z), P('#e0202c')) for z in (.05, -.05)]
    # metro ticket gates: just wide enough for a runner, and not for a delivery bot
    k = kit('afcgate', 404); ST, PU = St('#c9cfd6', .3, .8), P('#5b2a86', .45)
    for i in range(8):
        x = -4.2 + i * 1.2 + (0 if i < 4 else 0); k.box((.24, 1.7, .95), (x, 0, .5), ST, b=.05, seg=2); k.box((.25, 1.5, .1), (x, 0, 1.0), PU, b=.03); k.box((.16, .22, .03), (x, -.68, 1.06), St('#39ff88', e=2.4) if i % 2 else St('#7df9ff', e=2.4), (-14, 0, 0)); k.box((.26, .04, .3), (x, -.86, .6), PU)
    for s in (1, -1): k.box((.28, .28, 3.5), (s * 4.75, 0, 1.75), PU, b=.04)
    k.box((9.8, .3, .8), (0, 0, 3.5), PU, b=.05); k.panel(2.3, .72, (0, -.17, 3.5), sign('s_metro')); [k.box((.5, .04, .3), (x, -.17, 3.5), St('#39ff6a', e=3.5)) for x in (-2.4, 2.4)]
    k = kit('afcflap', 405); k.prism([(0, -.32), (.42, -.24), (.46, .0), (.42, .24), (0, .32)], .03, St('#ff5a2a', e=.7), T(0, 0, .78))


# ------------------------------------------------------------ new grounds
def ground2():
    exec_g = GR
    L = 20
    k = kit('g_old'); GR(k, -4.2, 4.2, -10, 10, 0, 'asphalt', '#6f7077', sub=4); [GR(k, s * 4.2 if s > 0 else -8.2, 8.2 if s > 0 else -4.2, -10, 10, .14, 'slab', '#bdb3a2') for s in (1, -1)]; [GR(k, 8.2 if s > 0 else -40, 40 if s > 0 else -8.2, -10, 10, .06, 'grass', '#5a9444', sub=4) for s in (1, -1)]; KB(k, 4.2, L, '#e9e2d2', '#1c1d20', .14); DS(k, L)
    k = kit('g_maj'); GR(k, -4.2, 4.2, -10, 10, 0, 'asphalt', '#5f6168', sub=4); [GR(k, s * 4.2 if s > 0 else -9, 9 if s > 0 else -4.2, -10, 10, .16, 'concrete', '#b7b0a4') for s in (1, -1)]; [GR(k, 9 if s > 0 else -45, 45 if s > 0 else -9, -10, 10, 0, 'asphalt', '#6d6f75', sub=4) for s in (1, -1)]; KB(k, 4.2, L, '#1c1d20', '#ffcf3a'); DS(k, L); ED(k, L, 3.85)
    k = kit('g_church'); GR(k, -4.2, 4.2, -10, 10, 0, 'slab', '#8a817c', sub=4); [GR(k, s * 4.2 if s > 0 else -7.6, 7.6 if s > 0 else -4.2, -10, 10, .06, 'paver', '#a4705a') for s in (1, -1)]; [GR(k, 7.6 if s > 0 else -40, 40 if s > 0 else -7.6, -10, 10, 0, 'concrete', '#8f887e') for s in (1, -1)]; [k.box((.3, L, .07), (s * 4.2, 0, .035), P('#4a4744'), b=.01) for s in (1, -1)]; [k.box((.7, .7, .012), (x, -9 + i * 2, .004), P(['#a4705a', '#6b625e'][(i + j) % 2], .7)) for i in range(10) for j, x in enumerate((-1.2, 1.2))]
    k = kit('g_hwy'); GR(k, -4.4, 4.4, -10, 10, 0, 'asphalt', '#565a61', sub=4); [GR(k, s * 4.4 if s > 0 else -7, 7 if s > 0 else -4.4, -10, 10, -.01, 'sand', '#b89a6a') for s in (1, -1)]; [GR(k, 7 if s > 0 else -70, 70 if s > 0 else -7, -10, 10, -.02, 'grass', '#6f9a44', sub=6) for s in (1, -1)]; DS(k, L); ED(k, L, 3.95, '#ffffff'); [k.box((.12, .12, .04), (x, -8 + i * 4, .02), St('#ffb01a', e=2, night=True)) for x in (-3.95, 3.95) for i in range(5)]
    k = kit('g_ghat'); GR(k, -4.4, 4.4, -10, 10, 0, 'asphalt', '#4f5358', sub=4); [GR(k, s * 4.4 if s > 0 else -6.2, 6.2 if s > 0 else -4.4, -10, 10, -.01, 'sand', '#6b5a42') for s in (1, -1)]; [GR(k, 6.2 if s > 0 else -70, 70 if s > 0 else -6.2, -10, 10, -.02, 'grass', '#3f7f3a', sub=6) for s in (1, -1)]; DS(k, L, c='#ffcf3a'); ED(k, L, 3.95, '#ffffff')
    k = kit('g_bridge'); GR(k, -5.3, 5.3, -10, 10, 0, 'asphalt', '#565a61', sub=4); DS(k, L); ED(k, L, 3.95, '#ffffff')
def gantry2():
    for n in ('malles', 'basava', 'lalbagh', 'majestic', 'indira', 'koram', 'church', 'silk', 'hmys', 'htum', 'hhas', 'ram', 'cha', 'man', 'srp', 'nel', 'tum', 'chi', 'hos', 'has', 'skl', 'shi', 'train', 'rvc', 'rvs', 'hpt'): k = kit('sgn_' + n, 110); k.box((4.3, .12, 1.45), (0, 0, 0), St('#d9dde2', .4, .5), b=.05); k.panel(4.1, 1.31, (0, -.07, 0), sign('s_' + n)); k.box((3.9, .2, .05), (0, -.4, .8), LAMP)
    k = kit('bendtop', 396); [k.box((.08, .08, .5), (x, 0, .8), STEEL, b=.01) for x in (-1.2, 1.2)]; k.box((3.6, .12, 1.15), (0, 0, 0), BLK, b=.04); k.panel(3.5, 1.05, (0, -.07, 0), sign('bend'))   # the same board, hung from a gantry
    k = kit('bendboard', 395); [k.cyl(.1, 3, (x, 0, 1.5), STEEL, 10) for x in (-1.5, 1.5)]; k.box((4.2, .12, 1.15), (0, 0, 3.2), BLK, b=.04); k.panel(4.1, 1.05, (0, -.07, 3.2), sign('bend'))
SETS2 = dict(oldtown=oldtown, majestic=majestic, newtown=newtown, highway=highway, hazards=hazards, film=film, special=special, ground2=ground2, gantry2=gantry2)
