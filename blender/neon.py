"""Bengaluru, 2050: tight street corners, holograms, tower screens, sky traffic, and light on people, vehicles and obstacles.
Material "holo" is pure light drawn from tools/holo.mjs. Same conventions as city.py."""
from city import *
from city import kit, P, K, curtain, GR
HG = json.load(open(os.path.join(OUT, 'holo.json')))
holo = lambda n, c='#ffffff': St(c, mat='holo', rect=HG[n])
CY, MG, AM, VI, GN, RD = '#19e3ff', '#ff2e9a', '#ffab2e', '#a56bff', '#4dff9d', '#ff3b30'
GLOW = lambda c, e=2.6, night=False: St(c, e=e, night=night)
DARK = St('#141722', .35, .5)


def flat(k, x0, x1, y0, y1, z, st):   # a patch of light on the ground
    k.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], st)


# ------------------------------------------------------------ crossings: narrow streets, buildings right at the corner
def corners():
    for name, soil in (('g_cross', 0), ('g_crossr', 1)):
        k = kit(name); W = P('#f4f2ea', .6)
        def road(x0, x1, y0, y1, z=0, sub=6):   # .2 keeps the light strips of a normal street off the crossing
            st = St('#73757b', mat='road'); st.r = .2; ny = 4; v = [(x0 + (x1 - x0) * i / sub, y0 + (y1 - y0) * j / ny, z) for j in range(ny + 1) for i in range(sub + 1)]; f = [(j * (sub + 1) + i, j * (sub + 1) + i + 1, (j + 1) * (sub + 1) + i + 1, (j + 1) * (sub + 1) + i) for j in range(ny) for i in range(sub)]
            k.commit(v, f, st, uvs=[[(.2, v[q][0]) for q in ff] for ff in f])
        road(-20, 20, -10, 8); [road(s * 20 if s > 0 else -45, 45 if s > 0 else -20, -10, 8, -.02, 3) for s in (1, -1)]
        for i in range(8):
            x = -3.6 + i * .95; k.commit([(x, -9.4, .009), (x + .5, -9.4, .009), (x + .5, -7.2, .009), (x, -7.2, .009)], [(0, 1, 2, 3)], W)
            for s in (1, -1): y = -3.6 + i * .95; k.commit([(s * 8.4 - 1.1, y, .009), (s * 8.4 + 1.1, y, .009), (s * 8.4 + 1.1, y + .5, .009), (s * 8.4 - 1.1, y + .5, .009)], [(0, 1, 2, 3)], W)
        for s in (1, -1):
            a, b_ = (4.7, 20) if s > 0 else (-20, -4.7)
            if soil: GR(k, a, b_, -10, -4.7, .02, 'grass', '#5f9444'); continue
            GR(k, a, b_, -10, -4.7, .16, 'paver', '#b98a72')
            for i in range(5): k.box((.24, 1.02, .22), (s * 4.7, -9.5 + i * 1.06, .08), P(['#1c1d20', '#ffcf3a'][i % 2], .8), b=.025)
            for i in range(15): k.box((1.0, .24, .22), (s * (5.2 + i * 1.02), -4.7, .08), P(['#ffcf3a', '#1c1d20'][i % 2], .8), b=.025)
        if soil: GR(k, -45, 45, 4.7, 8, .02, 'grass', '#5f9444')
        else:
            GR(k, -45, 45, 4.7, 8, .16, 'paver', '#b98a72'); [k.box((1.0, .24, .22), (-44.5 + i, 4.7, .08), P(['#1c1d20', '#ffcf3a'][i % 2], .8), b=.025) for i in range(90)]
    k = kit('g_back'); GR(k, -45, 45, -4, 30, .16, 'paver', '#b98a72', sub=6)


# ------------------------------------------------------------ holograms
def sign_h(name, cell, w, z, c, words=False):
    k = kit(name); h = w * .494
    k.lathe([(.3, 0), (.28, .1), (.2, .2), (.17, .34), (0, .36)], (0, 0, 0), DARK, 18); k.torus(.19, .022, (0, 0, .33), GLOW(c), 18, 6); k.box((.1, .1, .1), (0, -.22, .16), GLOW(c, 3))
    b = z - h * (.2 if words else .42)
    for a in (0, 55, -55): M = R(0, 0, a); k.quad([(-.12, 0, .36), (.12, 0, .36), (w * .34, 0, b), (-w * .34, 0, b)], St(c, mat='holo', rect=HG['beam']), M)
    k.panel(w, h, (0, 0, z), holo(cell))
def holograms():
    for i, (cell, w, c, *q) in enumerate((('h_dosa', 3.0, AM), ('h_cup', 2.9, MG), ('h_lock', 3.0, CY), ('h_metro', 3.0, VI), ('h_bun', 3.0, AM), ('h_flower', 2.8, GN), ('h_bot', 3.0, CY), ('h_auto', 3.0, GN), ('h_film', 3.0, MG), ('h_pea', 3.0, VI), ('h_namma', 4.4, MG, 1), ('h_adjust', 4.4, CY, 1))): sign_h(f'ho{i+1}', cell, w, 3.9 if q else 3.6, c, bool(q))
    # turn arrows that float over the far kerb
    u0, v0, u1, v1 = HG['chevR']
    for n, r, c in (('hoR', (u0, v0, u1, v1), CY), ('hoL', (u1, v0, u0, v1), MG)): k = kit(n); k.panel(4.6, 2.3, (0, 0, 2.9), St(c, mat='holo', rect=r))
    k = kit('horing'); [flat(k, -s, s, -s, s, z, St(c, mat='holo', rect=HG['ring'])) for s, z, c in ((2.3, .05, CY), (1.5, .06, MG))]


# ------------------------------------------------------------ screens and towers
def screens():
    k = kit('bigscreen'); k.box((11.6, .5, 6.1), (0, 0, 13.4), DARK, b=.08); k.panel(11.0, 5.45, (0, -.28, 13.4), holo('scr0')); [k.box((.3, .3, 10.6), (x, .2, 5.3), DARK) for x in (-3.6, 3.6)]
    for z in (10.42, 16.38): k.box((11.6, .08, .07), (0, -.27, z), GLOW(CY, 2.4))
    for x in (-5.74, 5.74): k.box((.07, .08, 6.0), (x, -.27, 13.4), GLOW(CY, 2.4))
    k = kit('sidescreen'); k.box((.34, 5.4, 2.9), (0, 0, 7.6), DARK, b=.05); k.panel(5.0, 2.48, (-.19, 0, 7.6), holo('scr0'), -90); k.box((.12, 5.4, .06), (-.18, 0, 9.06), GLOW(MG, 2.4)); k.box((.12, 5.4, .06), (-.18, 0, 6.14), GLOW(MG, 2.4)); k.box((1.2, .16, .16), (.7, 0, 7.6), DARK)
    k = kit('nt1'); hs = ((15, 13, 0, 30), (12, 10.5, 30, 52), (8, 8, 52, 68))
    for i, (w, d, z0, z1) in enumerate(hs):
        k.box((w, d, z1 - z0), (0, 7, (z0 + z1) / 2), St('#1b2136', .4, .3)); curtain(k, 0, 7 - d / 2 - .06, z0 + .6, w - .8, z1 - z0 - 1.2, '#20304e', frames=False); [curtain(k, s * (w / 2 + .06), 7, z0 + .6, d - .8, z1 - z0 - 1.2, '#20304e', ry=90 * s, frames=False) for s in (1, -1)]
        for x in (-w / 2, w / 2): k.box((.22, .22, z1 - z0), (x, 7 - d / 2, (z0 + z1) / 2), GLOW([CY, MG, AM][i], 3, True))
        k.box((w + .3, d + .3, .35), (0, 7, z1), GLOW([CY, MG, AM][i], 2.4, True))
    k.box((10.6, .3, 5.6), (0, .3, 21), DARK); k.panel(10.2, 5.05, (0, .12, 21), holo('scr0')); k.tube([(0, 7, 68), (0, 7, 82)], .18, DARK, 6); k.sph(.5, (0, 7, 82), GLOW(RD, 4), 8)
    k = kit('nt2'); n = 10
    for z0, z1, r in ((0, 44, 7.4), (44, 74, 6.0)): k.lathe([(r, z0), (r, z1), (0, z1)], (0, 8, 0), St('#241a3c', .35, .4), n); [k.commit([(r * 1.012 * cos(a), 8 + r * 1.012 * sin(a), z0 + .8), (r * 1.012 * cos(b_), 8 + r * 1.012 * sin(b_), z0 + .8), (r * 1.012 * cos(b_), 8 + r * 1.012 * sin(b_), z1 - .8), (r * 1.012 * cos(a), 8 + r * 1.012 * sin(a), z1 - .8)], [(0, 1, 2, 3)], St('#2a2a52', mat='window'), uvs=[[(i * 4.6, 0), (i * 4.6 + 4.4, 0), (i * 4.6 + 4.4, z1 - z0), (i * 4.6, z1 - z0)]]) for i in range(n) for a, b_ in [(2 * pi * i / n, 2 * pi * (i + 1) / n)]]
    for z, r, c in ((14, 7.7, MG), (28, 7.7, VI), (44, 7.8, CY), (60, 6.3, MG), (74, 6.3, CY)): k.torus(r, .2, (0, 8, z), GLOW(c, 3, True), 20, 5)
    k.torus(9.4, .34, (0, 8, 66), DARK, 24, 6); k.torus(9.8, .12, (0, 8, 66), GLOW(AM, 3.4, True), 24, 5); [k.tube([(0, 8, 66), (9.4 * cos(a), 8 + 9.4 * sin(a), 66)], .12, DARK, 5) for a in (.4, 2.5, 4.6)]
    k = kit('nt3')
    for s, h, c in ((-1, 50, GN), (1, 60, VI)):
        k.box((7, 9, h), (s * 6, 6, h / 2), St('#182434', .4, .35)); curtain(k, s * 6, 1.44, .8, 6.4, h - 1.6, '#1f3a4c', frames=False); [curtain(k, s * 6 + q * 3.56, 6, .8, 8.4, h - 1.6, '#1f3a4c', ry=90 * q, frames=False) for q in (1, -1)]
        [k.box((.18, .2, h), (s * 6 + q * 3.5, 1.5, h / 2), GLOW(c, 2.8, True)) for q in (1, -1)]; [k.box((7.2, .2, .22), (s * 6, 1.4, z), GLOW(c, 2.2, True)) for z in range(12, int(h), 12)]
    k.box((6, 4, 2.6), (0, 6, 38), St('#2b3850', .3, .5)); k.box((6, .1, .16), (0, 3.96, 39.2), GLOW(AM, 3, True)); k.box((6, .1, .16), (0, 3.96, 36.8), GLOW(AM, 3, True))


# ------------------------------------------------------------ sky traffic
def sky():
    k = kit('flykit')      # four lift fans that turn an ordinary auto into a sky auto
    for x in (-.98, .98):
        for y in (-.85, .95): k.torus(.36, .06, (x, y, .34), St('#2a2f3e', .4, .4), 20, 8); k.torus(.3, .02, (x, y, .3), GLOW(CY, 3.4), 18, 5); k.lathe([(.08, 0), (.08, .1), (0, .12)], (x, y, .29), DARK, 10); [k.box((.56, .05, .012), (x, y, .34), P('#aab4c4', .4), (0, 0, a)) for a in (20, 80, 140)]; k.tube([(x * .62, y, .42), (x * .75, y, .36)], .035, DARK, 6)
    flat(k, -1.8, 1.8, -2.0, 2.0, .02, St(CY, mat='holo', rect=HG['glow'])); flat(k, -1.8, 1.8, 2.0, -2.0, .015, St(CY, mat='holo', rect=HG['glow']))
    k = kit('drone'); k.box((.62, .5, .3), (0, 0, .34), St('#ff6a13', .4), b=.05, seg=2); k.box((.5, .4, .1), (0, 0, .54), DARK, b=.03); k.panel(.44, .22, (0, -.26, .34), sign('dabba')); k.panel(.44, .22, (0, .26, .34), sign('dabba'), 180)
    for x in (-.52, .52):
        for y in (-.42, .42): k.tube([(x * .4, y * .4, .54), (x, y, .58)], .025, DARK, 6); k.torus(.24, .018, (x, y, .6), GLOW(MG if x > 0 else CY, 3), 16, 5); k.box((.42, .035, .01), (x, y, .62), P('#c8d0dc', .4), (0, 0, 35 if x * y > 0 else -35))
    k.sph(.05, (0, -.27, .5), GLOW('#ffffff', 4), 8); k.quad([(-.05, 0, .16), (.05, 0, .16), (.7, 0, -2.6), (-.7, 0, -2.6)], St(CY, mat='holo', rect=HG['beam'])); k.quad([(0, -.05, .16), (0, .05, .16), (0, .7, -2.6), (0, -.7, -2.6)], St(CY, mat='holo', rect=HG['beam']))


# ------------------------------------------------------------ light on people and on things you must dodge
def dress():
    cols = [MG, CY, AM, GN, VI]
    for n in range(1, 15):
        k = K.get(f'ppl{n}'); c = cols[n % 5]
        if not k: continue
        if n % 3 == 2:       # the raised hand holds a light-up umbrella
            x, y, z = .3, -.08, 1.68; k.tube([(x, y, z - .12), (x, y, z + .5)], .012, P('#d8dee8', .3), 6); cp = P(['#2a1546', '#0f2b46', '#3a0f2e', '#0f3a34', '#3a2a0c'][n % 5], .35)
            k.lathe([(.66, 0), (.6, .13), (.4, .25), (.16, .31), (0, .33)], (x, y, z + .2), cp, 16); k.lathe([(0, .315), (.4, .235), (.64, 0)][::-1], (x, y, z + .195), cp, 16); k.torus(.655, .016, (x, y, z + .2), GLOW(c, 2.6), 24, 5)
            [k.tube([(x + .655 * cos(a), y + .655 * sin(a), z + .205), (x + .41 * cos(a), y + .41 * sin(a), z + .455), (x, y, z + .54)], .008, GLOW(c, 2.0), 4) for a in np.arange(8) * pi / 4]
        else:                # jacket and hem lines
            for q, w, d in ((1.02, .172, .128), (1.24, .205, .126)) if n in (3, 4, 7, 9, 10, 12, 13) else ((.12, .202, .192), (.62, .178, .158)): k.loft([(q - .009, w, d, 0, 0, 2.4), (q + .009, w, d, 0, 0, 2.4)], GLOW(c, 1.8), 20, 1, cap=False)
            if n in (4, 7, 10, 13): k.box((.17, .02, .036), (0, -.132, 1.578), GLOW(c, 2.4), b=.006)
    # jump over amber, slide under cyan, go round red
    def line(names, c, where):
        for nm in names:
            k = K.get(nm)
            if not k: continue
            a = np.array(k.v); x0, x1 = max(-1.15, a[:, 0].min()), min(1.15, a[:, 0].max()); y = a[:, 1].min() - .015; z = where if isinstance(where, float) else a[:, 2].max() * where[0]
            k.box((x1 - x0, .035, .05), ((x0 + x1) / 2, y, z), GLOW(c, 2.0), b=.012)
    line(('barricade', 'trackbox', 'planter', 'log', 'crates', 'sacks', 'luggage', 'fishcrates', 'parcelbox'), AM, (.62,)); line(('boom', 'pipe', 'lintel', 'netrack'), CY, 1.34); line(('jersey', 'hoardblock', 'kiosk', 'foodtruck'), RD, (.55,))


SETS3 = dict(corners=corners, holograms=holograms, screens=screens, sky=sky, dress=dress)
