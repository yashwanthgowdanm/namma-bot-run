"""NAMMA BOT RUN - THE WHOLE WORLD IN ONE FILE
Every street, shop, temple, tree, rock, vehicle, animal and passer-by in the game is modelled here, by code. Only the runners and Dabba are made elsewhere (runners.py, robots.py, cast.py).

   python3 blender/world.py                     build everything and write build/world_*.glb
   python3 blender/world.py preview <set> [w]   draw a picture of one set to /tmp/w.png

Convention: Blender Z-up, metres. A building stands with the middle of its front at the origin, faces -Y, and its body runs back along +Y.
Surfaces: X('brick', '#a8492f') is one of the sixteen painted surfaces of surfaces.py in any colour; P('#fff') is a plain smooth surface; G('#24323c') is window glass with rooms behind it."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbk import *
import nbk
from cast import sign, SG

# =============================================================================================== 1. TOOLKIT
SURF = {n: (i, m) for i, (n, m) in enumerate([('plaster', 4.), ('brick', 2.4), ('ashlar', 3.2), ('rubble', 3.), ('concrete', 4.), ('planks', 2.), ('tiles', 2.4), ('shutter', 1.6), ('rock', 7.), ('bark', 1.6), ('frieze', 3.2), ('tilefloor', 2.4), ('panel', 3.), ('laterite', 2.4), ('straw', 1.6), ('turf', 5.)])}
def X(name, col='#ffffff', jit=0., lit=0, turn=False, at=None):
    """A painted surface. lit: 1 may carry light strips in 2050, 2 is an old monument, lit warmly at night. turn: lay the picture on its side. at: (u, v) shift in metres."""
    s = St(col, .9, mat='tex', jit=jit); s.sid, s.tile = SURF[name]; s.lit, s.turn, s.at = lit, turn, at; return s
def P(c, r=.72, **q): return St(c, r, **q)
def G(c='#24323c'): return St(c, mat='window')
BLK, CHR, STEEL, IRON = St('#17191d', .6), St('#d4dae0', .18, 1.), St('#7b848d', .4, .8), St('#2b2f36', .45, .5)
LAMP, WARM, COOL = St('#ffd9a0', e=5, night=True), St('#ffb35c', e=2.4, night=True), St('#dfeaff', e=2.2, night=True)
WHITE, CREAM, TERRA = P('#f4f1e8', .6), P('#efe2c4', .7), P('#b5532a', .8)

class W(Kit):
    lit = 0
    def commit(k, verts, faces, st, M=None, uvs=None, weights=None, flip=False):
        """Lay the painted surface over each face in metres, along whichever way the face looks, so that courses of brick and stone run level right round a building."""
        if st.mat == 'tex' and uvs is None:
            m = np.array(k.M @ (M if M is not None else Matrix.Identity(4))); a = np.array([[*v] for v in verts], float) @ m[:3, :3].T + m[:3, 3]; uvs = []; lit = max(st.lit, k.lit) * 1024.
            for f in faces:
                q = a[list(f)]; n = np.zeros(3)
                for i in range(len(q)): n += np.cross(q[i] - q[0], q[(i + 1) % len(q)] - q[0])
                L = np.linalg.norm(n); n = n / L if L > 1e-12 else np.array([0, 0, 1.]); s = (1 - n[2] ** 2) ** .5
                if s < .3: u, v = q[:, 0], q[:, 1]
                else: u, v = (q[:, 0] if abs(n[1]) >= abs(n[0]) else q[:, 1]), q[:, 2] / s
                if st.turn: u, v = v, u
                if st.at: u, v = u + st.at[0], v + st.at[1]
                u = u - round(u.mean() / st.tile) * st.tile; v = v - round(v.mean() / st.tile) * st.tile; uvs.append([(x + 64. * st.sid, y + lit) for x, y in zip(u, v)])
        seen, vs, fs = set(), list(verts), []   # cloth and awnings are drawn on both sides: the back gets points of its own
        for f in faces:
            q = frozenset(f)
            if len(q) < 3: q = None
            if q in seen: o = len(vs); vs += [vs[i] for i in f]; f = range(o, o + len(f))
            seen.add(q); fs.append(f)
        super().commit(vs, fs, st, M, uvs, weights, flip)
    # ---- small, cheap building blocks
    def slab(k, x0, x1, y0, y1, z0, z1, st, bottom=True):
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]; f = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]; k.commit(v, f + [(3, 2, 1, 0)] if bottom else f, st)
    def face(k, a, b, z0, z1, st, rows=1):
        """An upright wall from a to b, both (x, y). Seen from outside, a is on the left."""
        v = []; [v.extend([(a[0], a[1], z0 + (z1 - z0) * i / rows), (b[0], b[1], z0 + (z1 - z0) * i / rows)]) for i in range(rows + 1)]; k.commit(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(rows)], st)
    def bar(k, a, b, r, st):
        """A thin square rod with no ends."""
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized() * r; t = d.cross(s); v = [p + e for p in (a, b) for e in (s + t, s - t, -s - t, -s + t)]; k.commit(v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], st, flip=True)
    def wire(k, a, b, sag=.3, r=.012, st=BLK, n=6): k.tube([Vector(a).lerp(Vector(b), i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)], r, st, 4, cap=False)
    def hole(k, x0, x1, z0, z1, hx0, hx1, hz0, hz1, st, y=0., deep=.2, rev=None, arch=0):
        """A piece of wall with an opening cut through it, and the thickness of the wall showing round the opening. arch: how high the top bows up."""
        n = 8 if arch else 1; top = [(hx1 + (hx0 - hx1) * i / n, hz1 + (arch * sin(pi * i / n) if arch else 0)) for i in range(n + 1)]; ring = [(hx0, hz0), (hx1, hz0)] + top; rev = rev or st
        V = lambda x, z: (x, y, z)
        k.commit([V(x0, z0), V(x1, z0), V(hx1, hz0), V(hx0, hz0)], [(0, 1, 2, 3)], st); k.commit([V(x1, z0), V(x1, z1), V(hx1, hz1), V(hx1, hz0)], [(0, 1, 2, 3)], st); k.commit([V(x0, z1), V(x0, z0), V(hx0, hz0), V(hx0, hz1)], [(0, 1, 2, 3)], st)
        t = [V(x, z) for x, z in top]; up = [V(x1 + (x0 - x1) * i / n, z1) for i in range(n + 1)]; k.commit(t + up, [(i, n + 1 + i, n + 2 + i, i + 1) for i in range(n)], st, flip=False)
        r = [(x, y, z) for x, z in ring] + [(x, y + deep, z) for x, z in ring]; m = len(ring); k.commit(r, [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], rev, flip=True)
KW = {}
def new(n, seed=1, lit=0):
    k = W(n, seed); k.lit = lit; KW[n] = k; return k
def choose(g, a): return a[int(g.random() * len(a))]

# =============================================================================================== 2. PARTS OF BUILDINGS
def glass(k, x, y, z0, w, h, tint='#24323c', arch=0):
    n = 8 if arch else 1; t = [(x + w / 2 - w * i / n, z0 + h + (arch * sin(pi * i / n) if arch else 0)) for i in range(n + 1)]; p = [(x - w / 2, z0), (x + w / 2, z0)] + t; k.commit([(a, y, b) for a, b in p], [list(range(len(p)))], G(tint), uvs=[p])
def frame(k, x, y, z0, w, h, st, mull=1, bar=0, t=.05, arch=0):
    for s in (-1, 1): k.bar((x + s * (w / 2 - t / 2), y, z0), (x + s * (w / 2 - t / 2), y, z0 + h), t / 2, st)
    k.bar((x - w / 2, y, z0 + t / 2), (x + w / 2, y, z0 + t / 2), t / 2, st); k.bar((x - w / 2, y, z0 + h - t / 2), (x + w / 2, y, z0 + h - t / 2), t / 2, st)
    for i in range(mull): q = x - w / 2 + w * (i + 1) / (mull + 1); k.bar((q, y, z0), (q, y, z0 + h + (arch * .96 if arch and mull == 1 else 0)), t / 2.4, st)
    for i in range(bar): q = z0 + h * (i + 1) / (bar + 1); k.bar((x - w / 2, y, q), (x + w / 2, y, q), t / 2.4, st)
def grill(k, x, y, z0, w, h, st=IRON, out=0., kind=0):
    """Window bars: flat, or a cage that stands out from the wall, as on half the houses of Bengaluru."""
    n = max(3, int(w / .19)); [k.bar((x - w / 2 + w * i / n, y - out, z0), (x - w / 2 + w * i / n, y - out, z0 + h), .011, st) for i in range(n + 1)]
    for t in ((0, .5, 1) if kind == 0 else (0, .3, .7, 1)): k.bar((x - w / 2, y - out, z0 + h * t), (x + w / 2, y - out, z0 + h * t), .014, st)
    if kind == 2: k.torus(min(w, h) * .2, .012, (x, y - out, z0 + h * .5), st, 12, 4, (90, 0, 0))
    if out:
        for s in (-1, 1): [k.bar((x + s * w / 2, y, z0 + h * t), (x + s * w / 2, y - out, z0 + h * t), .013, st) for t in (0, .33, .66, 1)]
        [k.bar((x - w / 2, y - out * t, z0), (x + w / 2, y - out * t, z0), .013, st) for t in (.33, .66)]
def shade(k, x, z, w, st, d=.55, y=0.): k.commit([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y - d, z - .06), (x - w / 2, y - d, z - .06), (x - w / 2, y, z + .1), (x + w / 2, y, z + .1), (x + w / 2, y - d, z + .02), (x - w / 2, y - d, z + .02)], [(3, 2, 1, 0), (4, 7, 6, 5), (3, 7, 6, 2) if False else (2, 3, 7, 6), (0, 3, 7, 4) if False else (3, 0, 4, 7), (1, 2, 6, 5)], st)
def pot(k, x, y, z, s=1., c=None, bloom=None):
    k.lathe([(.075 * s, 0), (.13 * s, .2 * s), (.145 * s, .21 * s), (.145 * s, .25 * s), (.11 * s, .25 * s), (0, .23 * s)], (x, y, z), c or P(choose(k.rng, ['#b5532a', '#a8462c', '#3b6ea8', '#e8e2d2', '#7a4a26'])), 9); k.leaves((x, y, z + .42 * s), (.2 * s, .2 * s, .22 * s), 14, .1 * s, ['#3f8f3a', '#5fae45', bloom or choose(k.rng, ['#7ac74f', '#d81b60', '#f2b632', '#4c9c3e'])], .3)
def clothes(k, x0, x1, y, z, n=None):
    g = k.rng; n = n or int((x1 - x0) / .5); k.wire((x0, y, z), (x1, y, z), .06, .008)
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n; w = .3 + g.random() * .16; h = .4 + g.random() * .4; c = choose(g, ['#e4572e', '#f2b632', '#2e86ab', '#f7f3e3', '#8e44ad', '#d81b60', '#3f8f7a', '#ffffff', '#27406b', '#c9a0dc']); s = .05 * (g.random() - .5); k.commit([(x - w / 2, y, z - .05), (x + w / 2, y, z - .05), (x + w / 2, y + s, z - h), (x - w / 2, y + s * 2, z - h)], [(0, 1, 2, 3), (3, 2, 1, 0)], P(c, .9))
def acunit(k, x, y, z, ry=0):
    """The outdoor half of an air conditioner on its bracket, with a pipe."""
    M = T(x, y, z) @ R(0, 0, ry); k.box((.82, .32, .56), (0, -.22, 0), P(choose(k.rng, ['#e9e7e0', '#dcdad2', '#cfd3d4']), .5), b=.03, M=M); k.cyl(.2, .02, (-.13, -.385, 0), BLK, 14, (90, 0, 0), M=M); [k.bar(M @ Vector((-.33, -.4, -.2 + i * .1)), M @ Vector((.07, -.4, -.2 + i * .1)), .006, STEEL) for i in range(5)]; [k.box((.04, .42, .04), (s * .3, -.2, -.3), STEEL, M=M) for s in (-1, 1)]; k.tube([M @ Vector((.42, -.1, .1)), M @ Vector((.55, -.05, .1)), M @ Vector((.55, -.03, .6))], .025, WHITE, 5)
def dish(k, x, y, z, ry=0): M = T(x, y, z) @ R(0, 0, ry); k.tube([M @ Vector((0, 0, 0)), M @ Vector((0, 0, .5))], .02, STEEL, 5); k.lathe([(0, 0), (.16, .02), (.3, .09), (.36, .15)], (0, -.05, .5), P('#c9ced4', .5), 14, (62, 0, 0), M=M); k.bar(M @ Vector((0, -.1, .55)), M @ Vector((0, -.42, .72)), .01, STEEL)
def tank(k, x, y, z, s=1., c='#15171b'):
    k.lathe([(0, 0), (.55, 0), (.6, .06), (.58, .3), (.61, .33), (.58, .36), (.58, .62), (.61, .65), (.58, .68), (.57, .95), (.4, 1.12), (.2, 1.16), (.2, 1.24), (0, 1.25)], (x, y, z), P(c, .5), 14, M=T(x, y, z) @ S(s) @ T(-x, -y, -z)); k.tube([(x + .6 * s, y, z + .1), (x + .75 * s, y, z + .1), (x + .75 * s, y, z - .5)], .03, WHITE, 5)
def solar(k, x, y, z, ry=0):
    """A solar water heater: a tank, and a sloping panel in front of it."""
    M = T(x, y, z) @ R(0, 0, ry); k.cyl(.27, 1.9, (0, .7, 1.25), P('#e9ecee', .35, m=.2), 12, (0, 90, 0), M=M); k.box((1.9, 2., .08), (0, -.35, .75), P('#10203c', .15, m=.4), (32, 0, 0), M=M); [k.bar(M @ Vector((s, .7, 0)), M @ Vector((s, .7, 1.)), .03, STEEL) for s in (-.8, .8)]; [k.bar(M @ Vector((s, -1.1, 0)), M @ Vector((s, -1.1, .25)), .03, STEEL) for s in (-.8, .8)]; [k.bar(M @ Vector((-.8 + i * .32, -1.17, .27)), M @ Vector((-.8 + i * .32, .45, 1.29)), .012, STEEL) for i in range(6)]
def balcony(k, x, z, w, d=1.1, rail='iron', slab=None, col='#2b2f36', wash=None, plants=True):
    g = k.rng; sl = slab or X('concrete', '#d9d2c2'); k.slab(x - w / 2, x + w / 2, -d, 0, z - .16, z, sl); C = P(col, .45, m=.3); zt = z + .98
    if rail == 'wall': k.slab(x - w / 2, x + w / 2, -d, -d + .1, z, zt - .1, X('plaster', col), False); [k.slab(x + s * (w / 2) - (.1 if s > 0 else 0), x + s * w / 2 + (0 if s > 0 else .1), -d + .1, 0, z, zt - .1, X('plaster', col), False) for s in (-1, 1)]; k.slab(x - w / 2 - .03, x + w / 2 + .03, -d - .03, -d + .13, zt - .1, zt - .03, sl)
    elif rail == 'glass':
        k.commit([(x - w / 2, -d + .03, z + .06), (x + w / 2, -d + .03, z + .06), (x + w / 2, -d + .03, zt - .05), (x - w / 2, -d + .03, zt - .05)], [(0, 1, 2, 3)], P('#7fa3a8', .08, m=.55)); k.bar((x - w / 2, -d + .03, zt), (x + w / 2, -d + .03, zt), .03, CHR); [k.bar((x + s * w / 2, -d + .03, zt), (x + s * w / 2, 0, zt), .03, CHR) for s in (-1, 1)]; [k.bar((x - w / 2 + w * i / 3, -d + .03, z), (x - w / 2 + w * i / 3, -d + .03, zt), .02, CHR) for i in range(4)]
    else:
        n = max(4, int(w / .2)); top = z + 2.5 if rail == 'cage' else zt
        for i in range(n + 1): q = x - w / 2 + w * i / n; k.bar((q, -d + .04, z), (q, -d + .04, top), .011, C)
        for s in (-1, 1): [k.bar((x + s * w / 2, -d * j / 5, z), (x + s * w / 2, -d * j / 5, top), .011, C) for j in range(1, 5)]
        for t in ([.08, .98] if rail != 'cage' else [.08, .9, 1.7, 2.5]): k.bar((x - w / 2, -d + .04, z + t), (x + w / 2, -d + .04, z + t), .02, C); [k.bar((x + s * w / 2, -d + .04, z + t), (x + s * w / 2, 0, z + t), .02, C) for s in (-1, 1)]
        if rail == 'scroll': [k.torus(.13, .012, (x - w / 2 + w * (i + .5) / (n // 2), -d + .03, z + .55), C, 10, 4, (90, 0, 0)) for i in range(n // 2)]
    if plants: [pot(k, x - w / 2 + .25 + i * (w - .5) / max(1, int(w / 1.) - 1), -d + .25, z, .85) for i in range(int(w / 1.)) if g.random() < .7]
    if wash if wash is not None else g.random() < .35: clothes(k, x - w / 2 + .15, x + w / 2 - .15, -d + .3, z + 2.05)
def door(k, x, z, w=.95, h=2.15, c='#6b3a1c', y=.12): k.box((w, .06, h), (x, y, z + h / 2), X('planks', c)); [k.box((w * .36, .03, h * .26), (x + s * w * .24, y - .04, z + h * (.25 + .42 * j)), P(c, .5), b=.01) for s in (-1, 1) for j in range(2)]; k.sph(.035, (x + w * .06, y - .06, z + h * .47), St('#e0b040', .3, 1), 6)
def tiled(k, x0, x1, y0, y1, z, h, c='#b5472a', over=.6, ends='hip', wood='#5d3a22'):
    """A Mangalore tile roof with ridge tiles and rafter ends. ends: hip or gable."""
    x0 -= over; x1 += over; y0 -= over; y1 += over; yc = (y0 + y1) / 2; r = min((x1 - x0) / 2 - .2, (y1 - y0) / 2) if ends == 'hip' else 0; a, b = (x0 + r, yc, z + h), (x1 - r, yc, z + h); A, B, C, D = (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z); st = X('tiles', c); n = 6
    def slope(p, q, u, v): V = [tuple(Vector(p).lerp(Vector(u), i / n)) for i in range(n + 1)] + [tuple(Vector(q).lerp(Vector(v), i / n)) for i in range(n + 1)]; k.commit(V, [(i, n + 1 + i, n + 2 + i, i + 1) for i in range(n)], st)
    slope(A, B, a, b); slope(C, D, b, a)
    if ends == 'hip': slope(B, C, b, b); slope(D, A, a, a)
    else: [k.commit([(x, y0 + over, z + h * over / (yc - y0)), (x, y1 - over, z + h * over / (yc - y0)), (x, yc, z + h - .04)], [(0, 1, 2) if s > 0 else (2, 1, 0)], X('plaster', '#e6d8bb')) for x, s in ((x0 + over, -1), (x1 - over, 1))]
    k.commit([A, B, C, D], [(3, 2, 1, 0)], X('planks', wood)); R_ = P('#9c3a20', .8)
    for p, q in [(a, b)] + ([(A, a), (D, a), (B, b), (C, b)] if ends == 'hip' else [((x0, y0, z), a), ((x0, y1, z), a), ((x1, y0, z), b), ((x1, y1, z), b)]): k.tube([Vector(p) + Vector((0, 0, .04)), Vector(q) + Vector((0, 0, .04))], .1, R_, 6)
    for i in range(int((x1 - x0) / .6)): k.slab(x0 + .25 + i * .6, x0 + .33 + i * .6, y0 - .02, y0 + .5, z - .12, z - .02, P(wood))
def monkeytop(k, x, z, w, st=None, d=.9, y=0.):
    """The pointed wooden hood over a window or porch of an old Bangalore bungalow, with slats below."""
    c = st or P('#2f6f5e', .6); n = int(w / .16); [k.bar((x - w / 2 + w * i / n, y - d, z - .55 - .16 * abs(i / n - .5)), (x - w / 2 + w * i / n, y - d, z + .02), .03, c) for i in range(n + 1)]
    k.commit([(x - w / 2 - .1, y - d - .05, z), (x + w / 2 + .1, y - d - .05, z), (x, y - d - .05, z + w * .42)], [(0, 1, 2)], X('planks', '#2f6f5e' if st is None else '#7a4a26')); [k.commit([(x + s * (w / 2 + .18), y - d - .12, z - .04), (x + s * (w / 2 + .18), y + .05, z - .04), (x, y + .05, z + w * .46), (x, y - d - .12, z + w * .46)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0), (3, 2, 1, 0) if s > 0 else (0, 1, 2, 3)], X('tiles', '#b5472a')) for s in (-1, 1)]; k.lathe([(.03, 0), (.06, .1), (.02, .2), (0, .5)], (x, y - d - .05, z + w * .46), c, 6)
def figure(k, x, y, z, ry=0, top='#2e86ab', low='#27406b', skin='#8a5a3c', hair='#15101c', saree=None, s=1., arm=0):
    """Somebody who belongs to the building: a shopkeeper, a tailor, a guard."""
    M = T(x, y, z) @ R(0, 0, ry) @ S(s); Sk, Tp, Lw = P(skin, .6), P(top, .85), P(low, .85)
    if saree: k.loft([(0, .2, .17, 0, 0, 2.2), (.5, .17, .14, 0, 0, 2.2), (.95, .16, .11, 0, 0, 2.2), (1.2, .19, .11, 0, 0, 2.4), (1.4, .17, .09, 0, 0, 2.4), (1.46, .07, .06, 0, 0, 2)], Tp, 10, 1, M=M); k.commit([(-.19, -.13, 1.38), (.02, -.14, 1.42), (.2, -.16, .95), (.16, -.17, .85), (-.2, .13, 1.4), (-.05, .15, .5)], [(0, 1, 2, 3)], P(saree), M)
    else: [k.loft([(0, .07, .1, .1 * q, -.02, 2.4), (.45, .075, .08, .1 * q, 0, 2.2), (.86, .1, .1, .08 * q, 0, 2.2)], Lw, 8, 1, M=M) for q in (-1, 1)]; k.loft([(.82, .17, .11, 0, 0, 2.4), (1.1, .17, .11, 0, 0, 2.4), (1.36, .2, .1, 0, 0, 2.6), (1.46, .07, .06, 0, 0, 2)], Tp, 10, 1, M=M)
    for q in (-1, 1): e = Vector((q * .27, -.06 - .12 * arm, 1.08 + .04 * arm)); k.tube([M @ Vector((q * .2, 0, 1.38)), M @ e], [.05, .042], Tp, 6); k.tube([M @ e, M @ Vector((q * (.27 - .1 * arm), -.1 - .22 * arm, .84 + .22 * arm))], [.038, .03], Sk, 6)
    k.sph(.1, (0, -.01, 1.6), Sk, 10, (.9, 1, 1.18), M=M); k.sph(.106, (0, .015, 1.635), P(hair, .5), 10, (.94, 1, 1.05), M=M, lo=-5)
GOODS = ['#e4572e', '#f2b632', '#2e86ab', '#7ac74f', '#d81b60', '#f7f3e3', '#8e44ad', '#ff8c42', '#19a7a0', '#c92a2a']
def crate(k, x, y, z, w, d, items, n=12, r=.05):
    k.slab(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + .14, X('planks', '#a87443')); g = k.rng; [k.sph(r * (.8 + g.random() * .4), (x + (g.random() - .5) * (w - .1), y + (g.random() - .5) * (d - .1), z + .15 + r * .4), P(choose(g, items), .5), 6) for _ in range(n)]
def store(k, x, w, h, kind, name=None, d=2.4, wall='#efe2c4', lit=True, keeper=True, aw=None, cab=.62):
    """A shop you can look into: floor, walls, light, shelves of goods, a counter and somebody behind it. The front of the shop is at y = 0."""
    g = k.rng; IN, FL = X('plaster', wall), X('tilefloor', '#cfc4b0'); x0, x1 = x - w / 2, x + w / 2; sg = h - cab
    k.commit([(x0, 0, .12), (x1, 0, .12), (x1, d, .12), (x0, d, .12)], [(0, 1, 2, 3)], FL); k.commit([(x0, 0, sg), (x1, 0, sg), (x1, d, sg), (x0, d, sg)], [(3, 2, 1, 0)], IN); k.face((x0, d), (x1, d), .12, sg, IN); k.face((x0, 0), (x0, d), .12, sg, IN); k.face((x1, d), (x1, 0), .12, sg, IN); k.slab(x0, x1, -.1, .05, 0, .12, X('ashlar', '#9a948a'))
    if lit: [k.slab(x + q * w * .25 - .45, x + q * w * .25 + .45, d * .4, d * .4 + .06, sg - .1, sg - .05, St('#fff1d8', e=2.6)) for q in (-1, 1)]
    def shelf(z, y, a=x0 + .08, b=x1 - .08, dep=.34, st=X('planks', '#a87443'), tall=(.12, .3), wide=(.08, .2), cols=GOODS, gap=.03):
        k.slab(a, b, y - dep, y, z - .03, z, st); q = a + .05
        while q < b - .1: ww = wide[0] + g.random() * (wide[1] - wide[0]); hh = tall[0] + g.random() * (tall[1] - tall[0]); k.slab(q, q + ww, y - dep + .06, y - .05, z, z + hh, P(choose(g, cols), .5), False); q += ww + gap
    def counter(cw, c='#d9c7a8', top='#f7f1e4', y=.55, xx=x, hh=.95): k.slab(xx - cw / 2, xx + cw / 2, y - .28, y + .28, .12, hh, X('panel', c), False); k.slab(xx - cw / 2 - .04, xx + cw / 2 + .04, y - .33, y + .33, hh, hh + .05, P(top, .25))
    def pack(y=.12, n=5):   # strips of packets hanging from the shutter rail
        for i in range(n): xx = x0 + .25 + i * (w - .5) / max(1, n - 1); c = choose(g, GOODS); [k.commit([(xx - .07, y, sg - .15 - j * .15), (xx + .07, y, sg - .15 - j * .15), (xx + .07, y - .02, sg - .28 - j * .15), (xx - .07, y - .02, sg - .28 - j * .15)], [(3, 2, 1, 0), (0, 1, 2, 3)], P(c if j % 2 else choose(g, GOODS), .3)) for j in range(5)]
    if kind == 'kirana':
        [shelf(.55 + i * .42, d - .02) for i in range(5)]; counter(w * .62, xx=x - w * .12); [k.lathe([(0, 0), (.09, 0), (.1, .16), (.07, .2), (.08, .24), (0, .25)], (x - w * .36 + i * .24, .5, 1.), P(choose(g, GOODS), .2), 8) for i in range(int(w * .55 / .24))]; pack()
        for i in range(3): k.lathe([(.2, 0), (.27, .1), (.27, .4), (.22, .5), (.26, .56), (.2, .5), (0, .5)], (x1 - .35 - (i % 2) * .5, .25 + (i // 2) * .5, .12), X('straw', '#cdb48a'), 10); k.sph(.2, (x1 - .35 - (i % 2) * .5, .25 + (i // 2) * .5, .6), P(['#f2efe0', '#d9a441', '#8a4b2a'][i], .9), 8, (1, 1, .45))
        if keeper: figure(k, x - w * .1, 1.25, .12, 0, choose(g, ['#f4f1e8', '#5b8fb9', '#c98a4b']), '#3a3f4a', arm=1)
    elif kind == 'food':
        ST = St('#c9ced6', .28, .9); k.slab(x0 + .1, x1 - w * .28, .3, .95, .12, 1.0, ST, False); k.slab(x0 + .06, x1 - w * .26, .24, 1., 1., 1.05, ST); k.cyl(.36, .06, (x0 + .7, .62, 1.09), BLK, 16); k.cyl(.32, .015, (x0 + .7, .62, 1.13), P('#e2a24a', .6), 16)
        for i in range(max(2, int(w / .9))): k.lathe([(0, 0), (.15, 0), (.17, .28), (.18, .3), (0, .33)], (x0 + 1.4 + i * .42, .62, 1.05), St('#d9b36a', .22, 1) if i % 2 else ST, 12)
        k.face((x0 + .1, d - .03), (x1 - .1, d - .03), 1.9, 2.5, P('#143c2c', .5)); [k.slab(x0 + .3 + (i % 3) * (w - .5) / 3, x0 + .3 + (i % 3) * (w - .5) / 3 + (w - 1.2) / 3, d - .06, d - .04, 2.36 - (i // 3) * .16, 2.4 - (i // 3) * .16, P('#ffe9b8', .8)) for i in range(9)]; shelf(1.35, d - .02, tall=(.1, .2), cols=['#c9ced6', '#d9b36a', '#f4f1e8'])
        k.cyl(.3, .04, (x1 - .55, -.75, 1.08), ST, 14); k.cyl(.035, 1.0, (x1 - .55, -.75, .58), ST, 6); k.cyl(.22, .04, (x1 - .55, -.75, .14), ST, 10)
        if keeper: figure(k, x0 + .75, 1.35, .12, 0, '#f4f1e8', '#8a5a34', arm=1); figure(k, x1 - w * .4, 1.4, .12, 10, '#c92a2a', '#3a3f4a', arm=1)
    elif kind == 'silk':
        n = int((w - .2) / .3)
        for i in range(n): c = choose(g, ['#8e1450', '#0d6b5e', '#c98a12', '#3b2a8c', '#c2371f', '#1f7a3d', '#d9b0c4', '#7a1f1a']); q = x0 + .2 + i * .3; k.slab(q, q + .25, d - .16, d - .06, .9, 2.5, P(c, .45), False); k.slab(q, q + .25, d - .165, d - .055, .9, 1.02, St('#e8b53a', .3, .8), False)
        [k.slab(x0 + .15, x0 + .45, .4 + j * .42, .75 + j * .42, .35 + i * .26, .57 + i * .26, P(choose(g, ['#8e1450', '#c98a12', '#0d6b5e', '#c2371f', '#4b3a9c', '#e6b7c8']), .5), False) for i in range(6) for j in range(3)]; counter(w * .5, '#8a5a34', '#c9a06a')
        for q in (w * .1, w * .34): M = T(x + q, .3, .12); k.loft([(0, .2, .16, 0, 0, 2.2), (.9, .15, .11, 0, 0, 2.2), (1.2, .18, .1, 0, 0, 2.4), (1.45, .06, .05, 0, 0, 2), (1.55, .06, .06, 0, 0, 2), (1.72, .02, .02, 0, 0, 2)], P(choose(g, ['#b3123f', '#0d6b5e', '#c98a12']), .4), 10, 1, M=M); k.commit([(-.17, -.12, 1.36), (.03, -.13, 1.4), (.19, -.18, .7), (.08, -.18, .55)], [(0, 1, 2, 3)], St('#e8b53a', .35, .6), M)
        if keeper: figure(k, x - w * .2, 1.2, .12, 0, saree='#d9a441', top='#6b1f5a', arm=1)
    elif kind == 'med':
        [shelf(.5 + i * .34, d - .02, tall=(.08, .2), wide=(.05, .12), cols=['#ffffff', '#d7ecff', '#c9f0d4', '#ffe0e0', '#2e86ab', '#0c7a43'], st=P('#f4f6f7'), gap=.015) for i in range(6)]; counter(w * .86, '#e8eef0', '#dfeaf0'); k.box((.5, .06, .16), (x, .22, sg - .3), St('#22c55e', e=2)); k.box((.16, .06, .5), (x, .22, sg - .3), St('#22c55e', e=2)); (figure(k, x + w * .15, 1.2, .12, 0, '#ffffff', '#3a3f4a', arm=1) if keeper else None)
    elif kind == 'phone':
        counter(w * .84, '#24314f', '#8fb7d8'); [k.slab(x0 + .3 + i * .22, x0 + .42 + i * .22, .4, .62, 1.01, 1.03, P(choose(g, ['#101318', '#e8ecf0', '#3b5bdb', '#c0392b']), .15)) for i in range(int((w - .7) / .22))]; [k.slab(x0 + .15 + i * (w - .3) / 4, x0 + .1 + (i + 1) * (w - .3) / 4 - .08, d - .06, d - .03, 1.3, 2.4, St(choose(g, ['#ff5a7a', '#3b82f6', '#22d3ee', '#fbbf24']), e=.8)) for i in range(4)]; shelf(.7, d - .02, cols=['#f4f6f7', '#e8ecf0', '#ff8c42']); pack(n=3); (figure(k, x, 1.25, .12, 0, '#3b5bdb', '#1c2230', arm=1) if keeper else None)
    elif kind == 'fruit':
        for r in range(4):
            for i in range(int(w / .62)): c = [['#f28c28', '#f7a03c'], ['#c92a2a', '#e03131'], ['#f2d13c', '#ffe066'], ['#5fae45', '#8fce5a'], ['#7a2f7d', '#5f2167'], ['#e8590c', '#d9480f']][(i + r * 2) % 6]; crate(k, x0 + .36 + i * .62, .1 + r * .42, .35 + r * .2, .56, .4, c, 11, .055)
        for i in range(3): k.leaves((x0 + .5 + i * (w - 1) / 2, .3, sg - .55), (.12, .12, .3), 16, .12, ['#f2d13c', '#e6c229', '#c9b42a'], .1)
        if keeper: figure(k, x, d - .5, .12, 0, '#c98a4b', '#e8e2d2', arm=1)
    elif kind == 'flower':
        for i in range(int(w / .5)): c = [['#ff9d1e', '#ffb83b'], ['#f7f3e3', '#ffffff'], ['#d81b60', '#c2185b'], ['#ffd83b', '#ffe066'], ['#c92a2a', '#e03131']][i % 5]; k.lathe([(.2, 0), (.24, .05), (.2, .12)], (x0 + .3 + i * .5, .35 + (i % 2) * .4, .75), X('straw', '#a87443'), 10); [k.sph(.05, (x0 + .3 + i * .5 + (g.random() - .5) * .34, .35 + (i % 2) * .4 + (g.random() - .5) * .34, .88 + g.random() * .06), P(choose(g, c), .8), 5) for _ in range(14)]
        k.slab(x0 + .1, x1 - .1, .1, 1., .12, .74, X('planks', '#7a4a26'), False)
        for i in range(int(w / .28)): q = x0 + .2 + i * .28; c = choose(g, ['#ff9d1e', '#ffffff', '#ffd83b', '#d81b60']); [k.sph(.045, (q, .06, sg - .12 - j * .09), P(c, .8), 5) for j in range(6 + int(g.random() * 4))]
        if keeper: figure(k, x, 1.35, .12, 0, saree='#c2371f', top='#1f7a3d', arm=1)
    elif kind == 'sweet':
        k.slab(x0 + .15, x1 - .15, .25, .9, .12, .5, X('panel', '#e8d9c0'), False); [k.slab(x0 + .15, x1 - .15, .3, .9, .5 + i * .27, .52 + i * .27, P('#f4f6f7', .3)) for i in range(3)]
        for r in range(3): [k.slab(x0 + .25 + i * .3, x0 + .5 + i * .3, .4, .75, .53 + r * .27, .6 + r * .27, P(choose(g, ['#e6b04a', '#f2d9a0', '#d98a3c', '#c9e0a0', '#f4b6c2', '#8a4b2a', '#fff4dd']), .5), False) for i in range(int((w - .5) / .3))]
        k.commit([(x0 + .15, .24, .5), (x1 - .15, .24, .5), (x1 - .15, .3, 1.3), (x0 + .15, .3, 1.3)], [(0, 1, 2, 3)], P('#bcd3da', .05, m=.6)) if False else None; shelf(1.7, d - .02, cols=['#e6b04a', '#c92a2a', '#f4f1e8']); shelf(2.15, d - .02, cols=['#e6b04a', '#d81b60', '#f4f1e8']); (figure(k, x + w * .1, 1.35, .12, 0, '#f4f1e8', '#3a3f4a', arm=1) if keeper else None)
    elif kind == 'book':
        [shelf(.35 + i * .33, d - .02, tall=(.18, .27), wide=(.03, .07), gap=.004) for i in range(6)]; [k.slab(x0 + .2 + i * .4, x0 + .52 + i * .4, .15, .55, .75 + j * .03, .78 + j * .03, P(choose(g, GOODS), .7), False) for i in range(int((w - .4) / .4)) for j in range(1 + int(g.random() * 4))]; k.slab(x0 + .1, x1 - .1, .1, .65, .12, .74, X('planks', '#7a4a26'), False); (figure(k, x, 1.3, .12, 0, '#5b7f5a', '#3a3f4a', arm=1) if keeper else None)
    elif kind == 'metal':   # hardware: paint tins, pipes, coils
        [shelf(.5 + i * .5, d - .02, tall=(.2, .32), wide=(.18, .26), cols=['#c9ced6', '#f2b632', '#c92a2a', '#2e86ab']) for i in range(4)]; [k.cyl(.04, 2., (x0 + .2 + i * .09, .4, 1.15), P(['#f4f1e8', '#8f98a1', '#2e86ab'][i % 3], .4), 6, (6, 0, 0)) for i in range(6)]; [k.torus(.2, .04, (x1 - .35, .2 + i * .1, .4), P(choose(g, ['#f2b632', '#c92a2a', '#2f9e44']), .5), 12, 5, (90, 0, 0)) for i in range(3)]; counter(w * .4, '#6b7a86', '#a8b2ba'); (figure(k, x, 1.3, .12, 0, '#7a5c3c', '#2a3040', arm=1) if keeper else None)
    elif kind == 'cafe':
        k.face((x0 + .05, d - .03), (x1 - .05, d - .03), .12, sg, X('brick', '#a85a42')); counter(w * .4, '#4b2f20', '#c9a06a', y=1.6, xx=x0 + w * .3); [k.cyl(.3, .04, (x + q, .7, .82), X('planks', '#a87443'), 14) for q in (w * .08, w * .33)]; [k.cyl(.03, .7, (x + q, .7, .46), IRON, 6) for q in (w * .08, w * .33)]; [k.lathe([(0, 0), (.2, 0), (.26, -.05), (.1, .16), (.02, .2), (0, .6)], (x + q * w * .3, .9, sg - .75), St('#2a2420', .5), 12) for q in (-1, 0, 1)]; [k.sph(.05, (x + q * w * .3, .9, sg - .78), St('#ffd9a0', e=4), 6) for q in (-1, 0, 1)]; figure(k, x + w * .22, .75, .02, 90, '#d9705a', '#2a3040', arm=1); figure(k, x0 + w * .3, 2., .12, 0, '#2b2f36', '#2b2f36', arm=1)
    elif kind == 'tailor':
        counter(w * .4, '#8a5a34', '#c9a06a', xx=x0 + w * .3); k.box((.4, .16, .2), (x0 + w * .3, .5, 1.12), BLK, b=.03); k.cyl(.07, .04, (x0 + w * .3 + .22, .5, 1.12), CHR, 10, (0, 90, 0)); [k.slab(x1 - .3 - i * .22, x1 - .16 - i * .22, 1., 1.05, 1.0, 1.95, P(choose(g, GOODS), .8), False) for i in range(int(w * .4 / .22))]; k.bar((x1 - w * .45, 1.02, 2.), (x1 - .1, 1.02, 2.), .015, STEEL); shelf(1.6, d - .02, b=x, cols=['#8e1450', '#0d6b5e', '#c98a12', '#3b2a8c', '#c2371f']); shelf(2.05, d - .02, b=x, cols=['#8e1450', '#0d6b5e', '#c98a12', '#3b2a8c', '#c2371f']); figure(k, x0 + w * .3, 1.05, .0, 0, '#f4f1e8', '#5a6070', arm=1)
    elif kind == 'shut': k.commit([(x0, .02, .12), (x1, .02, .12), (x1, .02, sg), (x0, .02, sg)], [(0, 1, 2, 3)], X('shutter', choose(g, ['#3f7a86', '#6b7f5a', '#8a8f96', '#b5653a', '#4b6ea8', '#7d5a86']))); k.slab(x - .15, x + .15, -.03, .02, .4, .5, STEEL)
    if kind != 'shut': k.cyl(.13, w, (x, .12, sg - .02), X('shutter', '#8a8f96'), 8, (0, 90, 0))
    k.slab(x0, x1, -.04, .16, sg, h, X('panel', '#d8d2c4')); 
    if name: k.slab(x0 + .06, x1 - .06, -.16, -.04, sg + .03, h - .03, P('#2a2d33', .5)); q = min(w - .2, (cab - .1) * 4); k.panel(q, q / 4, (x, -.175, (sg + h) / 2), sign(name)); [k.bar((x + s * w * .3, -.16, h - .02), (x + s * w * .3, -.45, h + .08), .012, IRON) for s in (-1, 1)]; [k.sph(.04, (x + s * w * .3, -.45, h + .06), LAMP, 6) for s in (-1, 1)]
    if aw: canopy(k, x, sg + .02, w, 1.15, *aw)
def canopy(k, x, z, w, d, c1, c2, drop=.42):
    n = max(4, int(w / .45))
    for i in range(n):
        a = x - w / 2 + w * i / n; b = a + w / n; s = P([c1, c2][i % 2], .85); k.commit([(a, -.05, z), (b, -.05, z), (b, -d, z - drop), (a, -d, z - drop)], [(0, 3, 2, 1), (0, 1, 2, 3)], s); m = 4; k.commit([(a, -d, z - drop), (b, -d, z - drop)] + [(b - (b - a) * j / m, -d, z - drop - .05 - .13 * sin(pi * j / m)) for j in range(m + 1)], [tuple(range(m + 3)), tuple(range(m + 3))[::-1]], s)
    for s in (-1, 1): k.bar((x + s * w / 2, 0, z - .75), (x + s * w / 2, -d, z - drop), .016, STEEL)
def sheet(k, x0, x1, z, d, c='#8a8f96', drop=.35, st=None): k.commit([(x0, 0, z), (x1, 0, z), (x1, -d, z - drop), (x0, -d, z - drop)], [(0, 3, 2, 1), (0, 1, 2, 3)], st or X('shutter', c, turn=True)); [k.bar((x, -d + .05, z - drop), (x, -d + .05, .1), .03, STEEL) for x in (x0 + .1, x1 - .1)]
def pipes(k, x, z0, z1, y=0.): k.bar((x, y - .06, z0), (x, y - .06, z1), .05, P(choose(k.rng, ['#d9d6cf', '#8a8f96', '#b5532a']), .6)); [k.slab(x - .08, x + .08, y - .12, y, z0 + i * 2.2 + .5, z0 + i * 2.2 + .56, STEEL) for i in range(int((z1 - z0) / 2.2))]
def cables(k, w, z, n=3):
    g = k.rng
    for i in range(n): a, b = -w / 2 + g.random() * w * .3, w / 2 - g.random() * w * .3; k.wire((a, -.05, z + g.random() * .4), (b, -.05, z + g.random() * .4), .1 + g.random() * .3, .014)
    x = (g.random() - .5) * w * .7; k.box((.34, .16, .46), (x, -.08, z + .15), P('#9aa0a6', .5), b=.02); k.wire((x, -.1, z), (x + .4, -.1, z - 1.2), -.05, .012)
def rooftop(k, w, d, z, tall=.95, wall=None, trim=None, level=2):
    """A flat Bengaluru roof: parapet, stair room, water tanks, solar heater, dish, washing."""
    g = k.rng; st = wall or X('plaster', '#d9c7a8'); tr = trim or X('concrete', '#e3dccb'); k.commit([(-w / 2, 0, z), (w / 2, 0, z), (w / 2, d, z), (-w / 2, d, z)], [(0, 1, 2, 3)], X('concrete', '#b0a898'))
    k.slab(-w / 2, w / 2, 0, .14, z, z + tall, st, False); [k.slab(a, b, .14, d, z, z + tall, st, False) for a, b in ((-w / 2, -w / 2 + .14), (w / 2 - .14, w / 2))]; k.slab(-w / 2, w / 2, d - .14, d, z, z + tall, st, False); k.slab(-w / 2 - .06, w / 2 + .06, -.06, .2, z + tall, z + tall + .08, tr)
    if level < 1: return
    sx = choose(g, [-1, 1]); k.slab(sx * w * .22 - 1.2, sx * w * .22 + 1.2, d * .5, d * .5 + 2.4, z, z + 2.5, st); k.slab(sx * w * .22 - 1.4, sx * w * .22 + 1.4, d * .5 - .2, d * .5 + 2.6, z + 2.5, z + 2.64, tr); door(k, sx * w * .22, z, .85, 2., '#3f6f86', d * .5 - .03); tank(k, sx * w * .22, d * .5 + 1.2, z + 2.9, 1., choose(g, ['#15171b', '#15171b', '#e8e6df', '#d9a441']))
    if level > 1: solar(k, -sx * w * .22, d * .55, z, g.random() * 20 - 10); dish(k, -sx * w * .4, .4, z + tall, 20 * sx); clothes(k, -sx * w * .42, -sx * w * .08, d * .3, z + 1.95); [k.bar((q, d * .3, z), (q, d * .3, z + 2.), .025, STEEL) for q in (-sx * w * .42, -sx * w * .08)]
    if level > 2: [pot(k, -w / 2 + .5 + i * .7, .45, z, 1.) for i in range(int(w / .9))]

# =============================================================================================== 3. BUILDINGS
def opening(k, x, z, w, h, st, y=0., tint='#24323c', fr='#f4f1e8', kind='plain', shut=None, wall=None):
    """What sits inside a hole in the wall: the glass and frame, set back, and whatever hangs in front of it."""
    g = k.rng; arch = w * .3 if 'arch' in kind else 0; glass(k, x, y + .16, z, w, h, tint, arch); frame(k, x, y + .13, z, w, h, P(fr, .5), 1 if w < 1.5 else 2, 1 if h > 1.5 else 0, .06, arch); k.slab(x - w / 2 - .1, x + w / 2 + .1, y - .1, y + .06, z - .09, z, st)
    if 'grill' in kind: grill(k, x, y + .05, z, w, h, kind=int(g.random() * 3))
    if 'cage' in kind: grill(k, x, y, z - .05, w + .2, h + .15, out=.42, kind=1); [pot(k, x - w * .3 + i * .3, y - .2, z - .04, .7) for i in range(2)] if g.random() < .6 else None
    if 'shade' in kind: shade(k, x, z + h + .12, w + .5, st, .5, y)
    if 'wood' in kind:
        c = X('planks', shut or '#2f6f5e'); [k.box((w * .5, .05, h), (x + s * w * .75, y - .035, z + h / 2), c) for s in (-1, 1)]; [k.slab(x + s * w * .75 - w * .19, x + s * w * .75 + w * .19, y - .075, y - .055, z + h * (.08 + i * .15), z + h * (.17 + i * .15), P(shut or '#2f6f5e', .55), False) for s in (-1, 1) for i in range(6)]
    if 'hood' in kind: k.slab(x - w / 2 - .22, x + w / 2 + .22, y - .22, y, z + h + (arch or 0) + .1, z + h + (arch or 0) + .22, st); [k.slab(x + s * (w / 2 + .1) - .06, x + s * (w / 2 + .1) + .06, y - .16, y, z + h + (arch or 0) - .16, z + h + (arch or 0) + .1, st) for s in (-1, 1)]
    if 'ac' in kind: acunit(k, x + w * .1, y, z - .62)
def facade(k, w, z, h, bays, wall, trim, kinds, y=0., tint='#24323c', fr='#f4f1e8', shut=None):
    """One storey: a row of bays, each a window, a door to a balcony, or plain wall. kinds: a list of (kind, width share, height share, sill share)."""
    g = k.rng; bw = w / bays
    for i in range(bays):
        x = -w / 2 + bw * (i + .5); kd = kinds[i % len(kinds)]; x0, x1 = x - bw / 2, x + bw / 2
        if kd is None: k.commit([(x0, y, z), (x1, y, z), (x1, y, z + h), (x0, y, z + h)], [(0, 1, 2, 3)], wall); continue
        name, ws, hs, ss = kd; ww, hh, sl = bw * ws, h * hs, h * ss; k.hole(x0, x1, z, z + h, x - ww / 2, x + ww / 2, z + sl, z + sl + hh, wall, y, .2, None, ww * .3 if 'arch' in name else 0); opening(k, x, z + sl, ww, hh, trim, y, tint, fr, name, shut)
def shell(k, w, d, z0, z1, wall, y=0., side=None, rows=None):
    """Side and back walls, in storeys, with a few windows on the sides."""
    rows = rows or max(1, int((z1 - z0) / 3.1)); s = side or wall; k.face((w / 2, y), (w / 2, d), z0, z1, s, rows); k.face((-w / 2, d), (-w / 2, y), z0, z1, s, rows); k.face((w / 2, d), (-w / 2, d), z0, z1, s, rows)
    for r in range(rows):
        z = z0 + (z1 - z0) * (r + .32) / rows
        for q in (-1, 1): M = T(q * w / 2, y + (d - y) * .5, 0) @ R(0, 0, 90 * q); k.commit([(-.5, -.02, z), (.5, -.02, z), (.5, -.02, z + 1.2), (-.5, -.02, z + 1.2)], [(0, 1, 2, 3)], G('#2a363e'), M, uvs=[[(0, z), (1, z), (1, z + 1.2), (0, z + 1.2)]]); [k.box((1.12, .07, .06), (0, -.03, z + t), WHITE, M=M) for t in (0, 1.2)]; [k.box((.06, .07, 1.2), (t, -.03, z + .6), WHITE, M=M) for t in (-.53, .53)]
def band(k, w, z, st, out=.12, h=.2, y=0., d=None): k.slab(-w / 2 - out, w / 2 + out, y - out, y + .1, z, z + h, st); [k.slab(a, b, y + .1, d, z, z + h, st) for a, b in ((-w / 2 - out, -w / 2), (w / 2, w / 2 + out))] if d else None
def shops(k, w, h, spec, d=2.4, pier=None, y=0.):
    """The shops along the ground floor, side by side, with a pier between each two. spec: [(kind, sign, awning)]"""
    n = len(spec); p = .34; sw = (w - p * (n + 1)) / n; st = pier or X('plaster', '#d9d2c2')
    for i in range(n + 1): x = -w / 2 + i * (sw + p); k.slab(x, x + p, y - .05, y + d, 0, h, st, False)
    for i, (kd, nm, aw) in enumerate(spec): store(k, -w / 2 + p + sw / 2 + i * (sw + p), sw, h, kd, nm, d, aw=aw)
    k.commit([(-w / 2, y + d, 0), (w / 2, y + d, 0), (w / 2, y + d, h), (-w / 2, y + d, h)], [(0, 1, 2, 3)], st)
AW = [('#b3261e', '#fff1c7'), ('#0f4c5c', '#fff1c7'), ('#145c3a', '#ffe27a'), ('#d81b60', '#fff6e0'), ('#ff7a1a', '#ffffff'), ('#1746a2', '#ffffff'), ('#8e1450', '#ffd36b'), None, None]
def mixed(n, seed, w=11, d=9, fl=3, col='#efd9a7', trim='#ffffff', spec=(), bal='iron', bw=None, wallkind='plaster', wins=None, roof=2, g0=3.6, fh=3.1, lit=1, side=None, wash=None, sheetc=None, accent=None):
    """The commonest building in the city: shops below, homes or offices above, balconies, grills, tanks on the roof."""
    k = new(n, seed, 0); g = k.rng; wall, tr = X(wallkind, col, lit=lit), X('concrete', trim); H = g0 + fl * fh; bays = bw or max(3, int(w / 3.2)); shops(k, w, g0, spec, 2.4, X(wallkind, side or col)); band(k, w, g0 - .02, tr, .5, .16, 0, d)
    W_ = wins or [('grill shade', .46, .46, .3), ('cage', .46, .46, .3), ('grill shade ac', .46, .46, .32)]
    for f in range(fl):
        z = g0 + f * fh; kinds = [choose(g, W_) for _ in range(bays)]; bi = [i for i in range(bays) if (i + f * (1 if bays > 3 else 0)) % 2 == 0] if bal and (f % 2 == 0 or fl < 3) else ([int(g.random() * bays)] if bal else [])
        for i in bi: kinds[i] = ('door', .42, .7, .02)
        facade(k, w, z, fh, bays, wall, tr, kinds, tint=choose(g, ['#24323c', '#2c3a34', '#30343c'])); [balcony(k, -w / 2 + w / bays * (i + .5), z + .02, w / bays * .88, 1.0 + g.random() * .2, bal if bal != 'mix' else choose(g, ['iron', 'wall', 'cage', 'scroll']), tr, accent or choose(g, ['#2b2f36', '#7a2f2a', '#245a4a', '#e8e2d2']) if bal != 'wall' else (accent or trim), wash) for i in bi]
        if f: band(k, w, z - .05, tr, .07, .12, 0, None)
    shell(k, w, d, 0, H, wall, 0, X(wallkind, side or col)); rooftop(k, w, d, H, .95, X(wallkind, col), tr, roof); pipes(k, w / 2 - .18, .2, H); pipes(k, -w / 2 + .16, g0, H); cables(k, w, g0 + .3, 3)
    if sheetc: sheet(k, -w * .2, w * .2, H + 2.6, 0, sheetc)
    if accent: k.slab(-w / 2 - .02, -w / 2 + w / bays * .22, -.14, 0, g0 + .2, H + .9, X('plaster', accent))
    return k
def glassy(n, seed, w=12, d=10, fl=5, tint='#2f5666', frc='#c9d2da', panelc='#d9dde0', spec=(), g0=4.4, fh=3.4, fins=None, lit=1, core='left', top=True):
    """A shop-and-office block of the 100 Feet Road kind: a tall showroom, glass above, metal panels, bright fins."""
    k = new(n, seed, 0); g = k.rng; H = g0 + fl * fh; pn = X('panel', panelc, lit=lit); fr = St(frc, .35, .7); shops(k, w, g0, spec, 3.0, pn); cw = w * .24; gx0, gx1 = (-w / 2 + cw, w / 2) if core == 'left' else (-w / 2, w / 2 - cw)
    k.commit([(gx0, 0, g0), (gx1, 0, g0), (gx1, 0, H), (gx0, 0, H)], [(0, 1, 2, 3)], G(tint), uvs=[[(gx0, g0), (gx1, g0), (gx1, H), (gx0, H)]]); m = int((gx1 - gx0) / 1.5)
    for i in range(m + 1): x = gx0 + (gx1 - gx0) * i / m; k.slab(x - .03, x + .03, -.07, 0, g0, H, fr, False)
    for f in range(fl + 1): z = g0 + f * fh; k.slab(gx0, gx1, -.1, 0, z - .22, z + .1, X('panel', frc)); k.bar((gx0, -.05, z + 1.), (gx1, -.05, z + 1.), .02, fr)
    a, b = (-w / 2, gx0) if core == 'left' else (gx1, w / 2); k.slab(a, b, -.35, .3, 0 if spec == () else g0, H + 1.2, pn, False); [k.slab(a + .3, b - .3, -.37, -.35, g0 + .8 + f * fh, g0 + 2.4 + f * fh, G('#1d2a32')) for f in range(fl)]
    if fins:
        for i in range(int((gx1 - gx0) / .75)): k.slab(gx0 + .3 + i * .75, gx0 + .38 + i * .75, -.5, -.08, g0 + .3 + fh * (i % 3 == 0), H - .4 - fh * (i % 4 == 1), P(fins, .5), False)
    shell(k, w, d, 0, H, pn, 0); rooftop(k, w, d, H, 1.1, pn, X('panel', frc), 1 if top else 0); [k.box((1.6, 1.1, 1.1), (-w * .1 + i * 1.9, d * .75, H + .6), P('#b9bfc4', .5), b=.04) for i in range(2)]; [k.cyl(.4, .04, (-w * .1 + i * 1.9, d * .75, H + 1.17), BLK, 12) for i in range(2)]
    return k
def bungalow(n, seed, w=11, d=9, col='#f2ead6', trim='#ffffff', wood='#2f6f5e', fl=1, spec=None, roofc='#b5472a', monkey=True, wall='plaster', stone='#a39c90'):
    """An old Bangalore bungalow: tiled roof, porch with pillars, monkey-tops, a stone base, a wall and a gate."""
    k = new(n, seed, 2); g = k.rng; W_, tr = X(wall, col), X('plaster', trim); base = .7; H = base + fl * 3.5; yb = 2.4 if not spec else 0
    if spec: shops(k, w, 3.4, spec, 2.4, W_); H = 3.4 + fl * 3.3; z0 = 3.4
    else:
        z0 = base; k.slab(-w / 2 - .15, w / 2 + .15, yb - .15, yb + d, 0, base, X('rubble', stone)); k.slab(-w * .3, w * .3, .5, yb, 0, base, X('ashlar', stone)); [k.slab(-1.1, 1.1, .5 - .32 * (i + 1), .5 - .32 * i, 0, base - .17 * (i + 1), X('ashlar', '#b3ada2')) for i in range(3)]
        for x in (-w * .28, -w * .1, w * .1, w * .28): k.lathe([(.22, 0), (.26, .12), (.18, .26), (.15, 2.5), (.2, 2.6), (.27, 2.7), (.27, 2.8)], (x, .75, base), tr, 12)
        k.slab(-w * .32, w * .32, .55, yb, base + 2.8, base + 3.05, tr); tiled(k, -w * .3, w * .3, .7, yb + .2, base + 3.05, 1.1, roofc, .35)
        if monkey: monkeytop(k, 0, base + 3.1, w * .24, y=.62, d=.3)
        k.slab(-w / 2, -1.5, -.25, 0, 0, 1.15, X('rubble', stone)); k.slab(1.5, w / 2, -.25, 0, 0, 1.15, X('rubble', stone)); [k.slab(x - .22, x + .22, -.33, .1, 0, 1.7, W_) for x in (-1.5, 1.5)]; [k.sph(.17, (x, -.12, 1.86), tr, 8) for x in (-1.5, 1.5)]
        for q in (-1, 1): M = T(q * 1.28, -.1, 0) @ R(0, 0, -62 * q); [k.bar(M @ Vector((-q * i * .14, 0, .1)), M @ Vector((-q * i * .14, 0, 1.25 + .1 * sin(i))), .013, IRON) for i in range(9)]; [k.bar(M @ Vector((0, 0, t)), M @ Vector((-q * 1.13, 0, t)), .018, IRON) for t in (.15, .75, 1.2)]
        [pot(k, -w * .42 + i * .55, .5, 0, 1.2) for i in range(4)]; [k.leaves((q * w * .4, 1.1, .5), (.7, .5, .55), 70, .13, ['#3f8f3a', '#5fae45', '#d81b60' if q > 0 else '#ff9d1e'], .3) for q in (-1, 1)]
    for f in range(fl):
        z = z0 + f * (3.5 if not spec else 3.3); fh = 3.5 if not spec else 3.3; bays = max(3, int(w / 2.7)) | 1; kinds = [('wood hood arch' if f == 0 and not spec else 'wood shade', .4, .46, .26)] * bays; kinds[bays // 2] = ('door arch' if not spec else 'wood shade', .42, .6 if not spec else .46, .02 if not spec else .26); facade(k, w, z, fh, bays, W_, tr, kinds, yb, fr=trim, shut=wood)
        if f == 0 and monkey: [monkeytop(k, q * w * (.5 - .5 / bays), z + 2.62, w / bays * .62, y=yb, d=.55) for q in (-1, 1)]
        if f and not spec: band(k, w, z - .08, tr, .1, .16, yb)
    k.face((w / 2, yb), (w / 2, yb + d), z0 if not spec else 0, H, W_, fl); k.face((-w / 2, yb + d), (-w / 2, yb), z0 if not spec else 0, H, W_, fl); k.face((w / 2, yb + d), (-w / 2, yb + d), 0, H, W_, fl); tiled(k, -w / 2, w / 2, yb, yb + d, H, 2.5, roofc)
    return k
def colonial(n, seed, w=12, d=10, fl=2, col='#efe0c0', trim='#fff8ea', spec=(), wall='plaster', shut='#2f6f5e', ped=True, clock=False, g0=4.2):
    """A cantonment block: arched arcade, long shutters, cornices, a balustrade and a pediment."""
    k = new(n, seed, 2); W_, tr = X(wall, col), X('plaster', trim); fh = 3.7; H = g0 + fl * fh; bays = max(3, int(w / 2.6)) | 1; bw = w / bays; ya = 1.7
    for i in range(bays): x = -w / 2 + bw * (i + .5); k.hole(x - bw / 2, x + bw / 2, 0, g0, x - bw * .36, x + bw * .36, .0, g0 * .58, W_, 0, .4, tr, bw * .3); k.torus(bw * .38, .06, (x, -.04, g0 * .58), tr, 14, 5, (90, 0, 0), arc=180); k.slab(x - .1, x + .1, -.1, .02, g0 * .58 + bw * .31, g0 * .58 + bw * .45, tr)
    for i in range(bays + 1): x = -w / 2 + bw * i; k.slab(x - .2, x + .2, -.14, .05, 0, .35, tr); k.slab(x - .16, x + .16, -.1, .05, .35, g0 - .35, tr, False)
    n_ = len(spec); sw = w / max(1, n_); k.commit([(-w / 2, .4, .02), (w / 2, .4, .02), (w / 2, ya, .02), (-w / 2, ya, .02)], [(0, 1, 2, 3)], X('tilefloor', '#b98a72')); k.commit([(-w / 2, .3, g0 - .3), (w / 2, .3, g0 - .3), (w / 2, ya, g0 - .3), (-w / 2, ya, g0 - .3)], [(3, 2, 1, 0)], tr)
    k2 = k.M.copy(); k.M = k.M @ T(0, ya, 0); [store(k, -w / 2 + sw * (i + .5), sw - .1, 3.3, kd, nm, 2.4) for i, (kd, nm, aw) in enumerate(spec)]; k.M = k2; k.commit([(-w / 2, ya + .0, 3.3), (w / 2, ya, 3.3), (w / 2, ya, g0), (-w / 2, ya, g0)], [(0, 1, 2, 3)], W_)
    band(k, w, g0 - .1, tr, .3, .24, 0, d); [k.slab(-w / 2 + .15 + i * .45, -w / 2 + .3 + i * .45, -.24, 0, g0 - .28, g0 - .1, tr) for i in range(int(w / .45))]
    for f in range(fl):
        z = g0 + f * fh + .14; kinds = [('wood hood arch' if f == 0 else 'wood hood', .4, .52, .2)] * bays; facade(k, w, z, fh, bays, W_, tr, kinds, fr=trim, shut=shut); [k.slab(-w / 2 + bw * i - .16, -w / 2 + bw * i + .16, -.1, .02, z, z + fh - .2, tr, False) for i in range(bays + 1)]
        if f == 0: balcony(k, 0, z, bw * 1.0 * (3 if bays > 4 else 1), 1.0, 'scroll', tr, '#24282e', False)
        band(k, w, z + fh - .2, tr, .26 if f == fl - 1 else .12, .2, 0, d if f == fl - 1 else None)
    z = H + .14; shell(k, w, d, 0, z, W_, 0); k.commit([(-w / 2, 0, z), (w / 2, 0, z), (w / 2, d, z), (-w / 2, d, z)], [(0, 1, 2, 3)], X('concrete', '#b0a898')); k.slab(-w / 2 - .05, w / 2 + .05, -.05, .2, z + .75, z + .9, tr); [k.lathe([(.05, 0), (.08, .1), (.05, .25), (.09, .45), (.05, .7)], (-w / 2 + .2 + i * (w - .4) / int(w / .34), .07, z + .05), tr, 6) for i in range(int(w / .34) + 1)]; [k.slab(q * w / 2 - .22, q * w / 2 + .22, -.12, .3, z, z + 1.15, tr) for q in (-1, 1)]; [k.lathe([(.14, 0), (.2, .2), (.1, .4), (.03, .6), (0, .7)], (q * w / 2, .08, z + 1.15), tr, 8) for q in (-1, 1)]
    if ped: k.prism([(-bw * 1.05, 0), (bw * 1.05, 0), (bw * 1.05, .55), (0, 1.75), (-bw * 1.05, .55)], .36, W_, T(0, .06, z)); [k.bar((q * bw * 1.12, -.16, z + .52), (0, -.16, z + 1.82), .09, tr) for q in (-1, 1)]; k.bar((-bw * 1.1, -.16, z + .1), (bw * 1.1, -.16, z + .1), .08, tr)
    if clock: k.cyl(.46, .08, (0, -.18, z + .82), P('#ffffff', .4), 20, (90, 0, 0)); k.torus(.46, .06, (0, -.2, z + .82), P(shut), 20, 5, (90, 0, 0)); k.bar((0, -.24, z + .82), (0, -.24, z + 1.16), .02, BLK); k.bar((0, -.24, z + .82), (.22, -.24, z + .9), .025, BLK)
    rooftop_bits(k, w, d, z); return k
def rooftop_bits(k, w, d, z): tank(k, w * .28, d * .6, z + .1); k.slab(-w * .3 - 1.1, -w * .3 + 1.1, d * .55, d * .55 + 2.2, z, z + 2.3, X('plaster', '#d9cfb8')); dish(k, -w * .1, .6, z + .1)
def flats(n, seed, w=13, d=11, fl=4, col='#f1ece0', c2='#b5653a', trim='#ffffff', stilt=True, rail='glass', wallkind='plaster', lit=1, spec=None):
    """A block of flats over its own car park: a deep balcony for every home, a lift tower, planters."""
    k = new(n, seed, 0); g = k.rng; g0 = 3.2 if not spec else 3.6; fh = 3.05; H = g0 + fl * fh; W_, A_, tr = X(wallkind, col, lit=lit), X('brick' if c2.startswith('#a') else 'plaster', c2), X('concrete', trim)
    if spec: shops(k, w, g0, spec, 2.4, A_)
    else:
        k.commit([(-w / 2, 0, .03), (w / 2, 0, .03), (w / 2, d, .03), (-w / 2, d, .03)], [(0, 1, 2, 3)], X('concrete', '#a8a49a')); k.commit([(-w / 2, 0, g0 - .2), (w / 2, 0, g0 - .2), (w / 2, d, g0 - .2), (-w / 2, d, g0 - .2)], [(3, 2, 1, 0)], tr); [k.slab(x - .2, x + .2, y - .25, y + .25, 0, g0, A_, False) for x in (-w / 2 + .3, -w / 6, w / 6, w / 2 - .3) for y in (.4, d * .5)]; k.face((-w / 2, d - .5), (w / 2, d - .5), 0, g0, W_)
        for i, c in enumerate(['#c0392b', '#e8ecf0', '#2b3a55']): x = -w / 3 + i * w / 3; k.loft([(0, .84, 1.95, 0, 0, 5), (.55, .86, 2., 0, 0, 5), (.62, .8, 1.9, 0, 0, 4)], P(c, .2, m=.3), 16, 1, M=T(x, 3., .28)); k.loft([(0, .78, 1.15, 0, .15, 4), (.55, .62, .8, 0, .2, 4)], P('#1a2228', .1), 14, 1, M=T(x, 3., .86)); [k.cyl(.3, .2, (x + q * .78, 3 + r * 1.2, .3), BLK, 10, (0, 90, 0)) for q in (-1, 1) for r in (-1, 1)]; k.slab(x - .55, x + .55, .98, 1.02, .55, .72, St('#fff0c8', e=.8))
        k.slab(-w / 2, -w * .16, -.2, 0, 0, 1.2, X('rubble', '#a39c90')); k.slab(w * .16, w / 2, -.2, 0, 0, 1.2, X('rubble', '#a39c90')); [k.bar((-w * .16 + i * w * .32 / 14, -.1, .1), (-w * .16 + i * w * .32 / 14, -.1, 1.4), .016, IRON) for i in range(15)]; figure(k, w * .22, .9, 0, 10, '#5b7fa3', '#2a3040')
    cx = w * .5; tw = w * .2
    for f in range(fl):
        z = g0 + f * fh; x0 = -w / 2
        for s in (-1, 1):
            bx = s * (tw / 2 + (w - tw) / 4); bwid = (w - tw) / 2; k.M = T(bx, 0, 0); facade(k, bwid, z, fh, 2, W_, tr, [('door', .62, .72, .02), ('shade' if g.random() < .6 else 'grill', .46, .46, .3)] if (s < 0) == (f % 2 == 0 or fl < 4) else [('shade ac' if g.random() < .5 else 'grill', .46, .46, .3), ('door', .62, .72, .02)], tint='#2a3d47'); q = -1 if (s < 0) == (f % 2 == 0 or fl < 4) else 1; balcony(k, q * bwid / 4, z + .02, bwid * .5, 1.45, rail if rail != 'mix' else choose(g, ['iron', 'glass', 'wall']), tr, '#2b2f36' if rail != 'wall' else c2, g.random() < .3); k.M = Matrix.Identity(4)
            k.slab(bx - bwid / 2, bx + bwid / 2, -.12, 0, z - .1, z + .06, tr)
    k.slab(-tw / 2, tw / 2, -.55, .2, g0 - .2, H + 1.9, A_, False); [k.commit([(-tw * .3, -.57, g0 + .5 + f * fh), (tw * .3, -.57, g0 + .5 + f * fh), (tw * .3, -.57, g0 + 2.3 + f * fh), (-tw * .3, -.57, g0 + 2.3 + f * fh)], [(0, 1, 2, 3)], G('#22333c'), uvs=[[(0, f * 3.), (1.4, f * 3.), (1.4, f * 3. + 1.8), (0, f * 3. + 1.8)]]) for f in range(fl)]
    shell(k, w, d, g0 if not spec else 0, H, W_, 0); rooftop(k, w, d, H, 1.0, W_, tr, 2); pipes(k, w / 2 - .15, .1, H); return k
def oldpete(n, seed, w=8, d=9, fl=2, col='#d9a24a', trim='#f6ecd6', shut='#1d6f63', spec=(), roof='tile', wood=True):
    """A pete shophouse: narrow, a deep wooden or iron gallery upstairs, carved brackets, faded paint, a tiled roof."""
    k = new(n, seed, 0); g = k.rng; W_, tr = X('plaster', col, lit=1), X('plaster', trim); g0 = 3.2; fh = 2.9; H = g0 + fl * fh; shops(k, w, g0, spec, 2.2, W_); sheet(k, -w / 2 + .1, w / 2 - .1, g0 + .35, 1.3, choose(g, ['#8a8f96', '#6b7f86', '#9a6b4a']), .4); bays = max(3, int(w / 2.1))
    for f in range(fl):
        z = g0 + f * fh; kinds = [('wood arch' if (seed + f) % 2 else 'wood hood', .42, .5, .22)] * bays; kinds[bays // 2] = ('door', .4, .7, .03); facade(k, w, z, fh, bays, W_, tr, kinds, fr=trim, shut=shut); band(k, w, z - .04, tr, .1, .14)
        if f == 0 or fl < 3:
            C = X('planks', '#6b4226') if wood else X('concrete', trim); k.slab(-w / 2 + .1, w / 2 - .1, -1.0, 0, z - .1, z, C); [k.lathe([(.07, 0), (.09, .1), (.05, .25), (.055, 1.9), (.09, 2.1), (.1, 2.3)], (-w / 2 + .2 + i * (w - .4) / bays, -.9, z), P('#6b4226' if wood else trim, .7), 8) for i in range(bays + 1)]; [k.bar((-w / 2 + .2 + i * (w - .4) / int(w / .2), -.9, z), (-w / 2 + .2 + i * (w - .4) / int(w / .2), -.9, z + .85), .015, P('#5a3820') if wood else IRON) for i in range(int(w / .2) + 1)]; k.slab(-w / 2 + .1, w / 2 - .1, -.96, -.84, z + .83, z + .92, C); [k.prism([(0, 0), (.75, .7), (.75, .85), (0, .85)], .1, P('#6b4226' if wood else trim), T(-w / 2 + .2 + i * (w - .4) / bays, 0, z - .96) @ R(0, 0, -90)) for i in range(bays + 1)]; k.commit([(-w / 2, 0, z + 2.75), (w / 2, 0, z + 2.75), (w / 2, -1.2, z + 2.25), (-w / 2, -1.2, z + 2.25)], [(0, 3, 2, 1), (0, 1, 2, 3)], X('tiles', '#a8452a') if wood else X('shutter', '#8a8f96', turn=True)); (clothes(k, -w * .4, w * .1, -.7, z + 2.05) if g.random() < .7 else None); [pot(k, w * .2 + i * .4, -.7, z, .8) for i in range(3)]
    shell(k, w, d, 0, H, W_, 0); cables(k, w, g0 + .1, 4); pipes(k, w / 2 - .14, .1, H)
    if roof == 'tile': tiled(k, -w / 2, w / 2, 0, d, H, 1.9, '#a8452a', .45, 'gable' if seed % 2 else 'hip')
    else: rooftop(k, w, d, H, .8, W_, tr, 1)
    return k
def tower(n, seed, w=16, d=13, h=42, tint='#2f6b7a', frc='#c9d2da', style='fins', pod='#c8ccce', nm='itpark', c2='#e8743b'):
    """An office tower of the tech corridor: a glass lobby under a deep canopy, a tower with real depth, planted ledges, plant rooms on top."""
    k = new(n, seed, 0); g = k.rng; g0 = 5.4; pn, fr = X('panel', pod, lit=1), St(frc, .35, .7); fh = 3.6; fl = int((h - g0) / fh); h = g0 + fl * fh
    k.slab(-w / 2 - .5, w / 2 + .5, .6, d, 0, .35, X('ashlar', '#a8a49c')); k.commit([(-w * .42, 1.6, .35), (w * .42, 1.6, .35), (w * .42, 1.6, g0 - .3), (-w * .42, 1.6, g0 - .3)], [(0, 1, 2, 3)], G('#35505c'), uvs=[[(-w * .42, 0), (w * .42, 0), (w * .42, 5), (-w * .42, 5)]]); [k.slab(x - .04, x + .04, 1.5, 1.6, .35, g0 - .3, fr, False) for x in np.linspace(-w * .42, w * .42, 9)]; [k.slab(s * w * .46 - w * .04, s * w * .46 + w * .04, 1.2, d, 0, g0, pn, False) for s in (-1, 1)]
    k.slab(-w * .34, w * .34, -1.6, 1.8, g0 - 1.05, g0 - .75, X('panel', '#f4f6f7')); [k.cyl(.16, g0 - 1., (s * w * .28, -1.1, (g0 - 1.) / 2), CHR, 12) for s in (-1, 1)]; k.panel(w * .42, w * .42 * .25, (0, -1.63, g0 - .7 + w * .053), sign(nm)); k.slab(-w * .22, w * .22, -1.56, -1.5, g0 - .8, g0 - .7 + w * .108, fr); [k.slab(-w * .3 + i * w * .15, -w * .3 + i * w * .15 + .9, -.6, .4, g0 - 1.07, g0 - 1.05, St('#ffe9c8', e=1.2)) for i in range(5)]
    [k.slab(s * w * .4 - 1.3, s * w * .4 + 1.3, -1.4, -.5, 0, .55, X('ashlar', '#8f8a80')) for s in (-1, 1)]; [k.leaves((s * w * .4 + q, -.95, .95), (.6, .4, .5), 50, .14, ['#3f8f3a', '#69b04a', '#2f7a37', '#d81b60'], .3) for s in (-1, 1) for q in (-.7, .7)]
    def wall_(M, ww, side):
        K0 = k.M; k.M = M; k.commit([(-ww / 2, 0, g0), (ww / 2, 0, g0), (ww / 2, 0, h), (-ww / 2, 0, h)], [(0, 1, 2, 3)], G(tint), uvs=[[(0, 0), (ww, 0), (ww, h - g0), (0, h - g0)]]); m = int(ww / 1.6)
        for f in range(fl + 1): z = g0 + f * fh; k.slab(-ww / 2, ww / 2, -.12 if style != 'ledge' else -.9, 0, z - .3, z + .12, pn if style != 'ledge' or side else X('concrete', '#e3dccb')); (([k.leaves((-ww / 2 + 1.2 + i * 2.4, -.6, z + .3), (1.1, .25, .3), 26, .16, ['#3f8f3a', '#69b04a', '#8fce5a'], .5) for i in range(int(ww / 2.4))]) if style == 'ledge' and not side and f % 2 == 0 and f < fl else None)
        if style == 'fins': [k.slab(-ww / 2 + ww * i / m - .05, -ww / 2 + ww * i / m + .05, -.42 if not side else -.1, 0, g0, h, P(c2 if i % 5 == 2 and not side else frc, .4, m=.3), False) for i in range(m + 1)]
        elif style == 'grid':
            for i in range(m // 2 + 1): x = -ww / 2 + ww * i / (m // 2); k.slab(x - .22, x + .22, -.45, 0, g0, h, pn, False)
        else: [k.slab(-ww / 2 + ww * i / m - .03, -ww / 2 + ww * i / m + .03, -.06, 0, g0, h, fr, False) for i in range(m + 1)]
        k.M = K0
    wall_(T(0, .6, 0), w, False); [wall_(T(s * w / 2, .6 + (d - .6) / 2, 0) @ R(0, 0, 90 * s), d - .6, True) for s in (-1, 1)]; k.face((w / 2, d), (-w / 2, d), g0, h, pn, 3)
    k.slab(-w / 2 - .1, w / 2 + .1, .5, d + .1, h, h + 1.3, pn); k.slab(-w * .25, w * .25, d * .3, d * .8, h + 1.3, h + 4.2, X('panel', '#aab2b8')); [k.box((1.9, 1.6, 1.4), (-w * .36 + i * w * .72, d * .5, h + 2.), P('#b9bfc4', .5), b=.05) for i in range(2)]; k.tube([(w * .1, d * .5, h + 4.2), (w * .1, d * .5, h + 10)], [.1, .03], St('#e02d2d', .5), 6); k.sph(.14, (w * .1, d * .5, h + 10), St('#ff2a1a', e=5), 6)
    return k
def stonehouse(n, seed, w=11, d=9, fl=1, col='#c9b48a', kindw='ashlar', spec=None, trim='#e6d5b0', door_='#4a2c18', blue=False):
    """A stone or laterite house with a flat or tiled roof, a raised stone sit-out and a carved wooden door."""
    k = new(n, seed, 2); W_, tr = X(kindw, col), X('ashlar', trim); base = .6 if not spec else 0; fh = 3.3; g0 = 3.4 if spec else base; H = g0 + fl * fh; bays = max(3, int(w / 3)) | 1
    if spec: shops(k, w, 3.4, spec, 2.4, W_)
    else: k.slab(-w / 2 - .1, w / 2 + .1, -1.2, 0, 0, base, X('ashlar', '#9a8f7c')); [k.slab(-.9, .9, -1.2 - .3 * (i + 1), -1.2 - .3 * i, 0, base - .16 * (i + 1), tr) for i in range(3)]
    for f in range(fl):
        z = g0 + f * fh; kinds = [('wood hood', .36, .4, .3)] * bays; kinds[bays // 2] = ('door', .4, .66, .0) if not spec and f == 0 else kinds[0]; facade(k, w, z, fh, bays, W_, tr, kinds, fr=trim, shut='#2b5f8a' if blue else '#5a3a22'); band(k, w, z + fh - .12, tr, .16, .16, 0, d)
        if f == 0 and not spec:
            for x in np.linspace(-w / 2 + .3, w / 2 - .3, bays + 1): k.slab(x - .14, x + .14, -1.1, -.82, base, base + 2.5, X('planks', '#6b4226')); k.slab(x - .34, x + .34, -1.12, -.8, base + 2.35, base + 2.5, X('planks', '#6b4226'))
            k.slab(-w / 2 - .2, w / 2 + .2, -1.35, 0, base + 2.5, base + 2.68, tr); door(k, 0, base, w / bays * .4, 2.15, door_, .1); k.slab(-w * .42, -w * .12, -.9, -.45, base, base + .42, tr)
    shell(k, w, d, 0, H, W_, 0); rooftop(k, w, d, H, .8, W_, tr, 1); [k.leaves((-w * .3 + i * w * .3, .05, H + .85), (.3, .05, .06), 10, .1, ['#5fae45', '#ff9d1e'], .2) for i in range(3)]; return k
def coasthouse(n, seed, w=12, d=9, col='#a8462c', fl=1, spec=None, plastered=None, trim='#f4ecd8'):
    """A house of the coast: laterite or limewash, a very deep tiled roof on wooden posts, a sit-out, a tulasi stand."""
    k = new(n, seed, 0); W_, tr = X('plaster', plastered) if plastered else X('laterite', col), X('plaster', trim); base = .5 if not spec else 0; g0 = 3.3 if spec else base; fh = 3.; H = g0 + fl * fh; bays = max(3, int(w / 2.9)) | 1; y0 = 0 if spec else 1.9
    if spec: shops(k, w, 3.3, spec, 2.4, W_); tiled_lean(k, w, 3.3, 1.7)
    else: k.slab(-w / 2 - .2, w / 2 + .2, -.1, y0 + d, 0, base, X('laterite', '#8a3a26')); [k.slab(-1., 1., -.1 - .3 * (i + 1), -.1 - .3 * i, 0, base - .16 * (i + 1), tr) for i in range(2)]; [k.lathe([(.12, 0), (.14, .1), (.09, .25), (.09, 2.1), (.14, 2.25), (.16, 2.4)], (x, .2, base), P('#6b4226', .6), 10) for x in np.linspace(-w / 2 + .2, w / 2 - .2, bays + 1)]; tiled_lean(k, w + .6, base + 2.95, 2.5, y0); k.box((.7, .7, .9), (-w * .32, -1.3, .45), tr, b=.05); k.leaves((-w * .32, -1.3, 1.2), (.24, .24, .35), 30, .09, ['#3f8f3a', '#4c7a3a'], .2)
    for f in range(fl): z = g0 + f * fh; kinds = [('wood shade' if f else 'wood', .38, .42, .3)] * bays; kinds[bays // 2] = ('door', .4, .7, .0) if not spec and f == 0 else kinds[0]; facade(k, w, z, fh, bays, W_, tr, kinds, y0, fr=trim, shut=['#2f6f5e', '#2b5f8a', '#7a4a26'][seed % 3])
    k.face((w / 2, y0), (w / 2, y0 + d), 0, H, W_, fl); k.face((-w / 2, y0 + d), (-w / 2, y0), 0, H, W_, fl); k.face((w / 2, y0 + d), (-w / 2, y0 + d), 0, H, W_, fl); tiled(k, -w / 2, w / 2, y0, y0 + d, H, 2.9, '#b0482c', .9, 'hip'); return k
def tiled_lean(k, w, z, d, y=0.): k.commit([(-w / 2, y, z + .55), (w / 2, y, z + .55), (w / 2, y - d, z - .35), (-w / 2, y - d, z - .35)], [(0, 3, 2, 1)], X('tiles', '#a8452a')); k.commit([(-w / 2, y, z + .5), (w / 2, y, z + .5), (w / 2, y - d, z - .4), (-w / 2, y - d, z - .4)], [(0, 1, 2, 3)], X('planks', '#5d3a22'))
def hut(n, seed, w=9.5, d=7, col='#e8d9b0', spec=None, thatch=False, colr='#b5472a'):
    """A village house by the highway: limewashed walls with a coloured skirting, a tiled or thatched roof, a rangoli step."""
    k = new(n, seed, 0); W_ = X('plaster', col); g0 = 3.1; c2 = choose(k.rng, ['#3b7fa8', '#b5532a', '#3f8a5a', '#8a4b7a'])
    if spec: shops(k, w, 3.2, spec, 2.4, W_); H = 3.5; shell(k, w, d, 0, H, W_, 0)
    else: H = 3.1; facade(k, w, 0, H, 3, W_, X('plaster', '#ffffff'), [('wood', .3, .34, .36), ('door', .36, .68, .03), ('grill', .3, .34, .36)], shut=c2); shell(k, w, d, 0, H, W_, 0); k.slab(-w / 2 - .02, w / 2 + .02, -.05, 0, 0, .7, X('plaster', c2)); k.slab(-w * .45, w * .45, -.8, -.05, 0, .35, X('rubble', '#a39c90')); figure(k, w * .28, -.5, .35, 20, saree='#d9a441', top='#7a2f5a')
    if thatch: k.commit([(-w / 2 - .7, -1., H - .4), (w / 2 + .7, -1., H - .4), (w / 2 + .2, d / 2, H + 2.6), (-w / 2 - .2, d / 2, H + 2.6)], [(0, 1, 2, 3)], X('straw', '#c9a25a')); k.commit([(w / 2 + .7, d + .8, H - .4), (-w / 2 - .7, d + .8, H - .4), (-w / 2 - .2, d / 2, H + 2.6), (w / 2 + .2, d / 2, H + 2.6)], [(0, 1, 2, 3)], X('straw', '#c9a25a')); [k.commit([(s * (w / 2 + .1), -.2, H - .3), (s * (w / 2 + .1), d, H - .3), (s * (w / 2 + .1), d / 2, H + 2.4)], [(0, 1, 2) if s > 0 else (2, 1, 0)], W_) for s in (-1, 1)]
    else: tiled(k, -w / 2, w / 2, -.7 if not spec else 0, d, H, 2., colr, .5, 'gable' if seed % 2 else 'hip')
    [k.leaves((w * .5 + .4, .8 + i, .5), (.5, .5, .6), 40, .16, ['#4c9c3e', '#69b04a'], .3) for i in range(2)]; return k

S1 = lambda *a: [(q[0], q[1], q[2] if len(q) > 2 else None) for q in a]
def houses():
    """Every ordinary building, area by area."""
    # ---- MG Road, Church Street, Brigade Road: cantonment blocks and modern plazas
    colonial('mg1', 1, 12, 10, 2, '#e9d3a5', '#fff7e6', S1(('silk', 'silks'), ('book', 'books'), ('cafe', 'coffee')), shut='#2f6f5e', clock=True); glassy('mg2', 2, 11, 10, 5, '#2f5666', '#c9d2da', '#5b6770', S1(('phone', 'mobile'), ('med', 'medical')), fins='#e8743b')
    k = colonial('mg3', 3, 13, 10, 1, '#8a3540', '#ffcf8a', S1(('sweet', 'bakery'), ('food', 'cinema'), ('book', 'books')), shut='#4a1a22', ped=False, g0=4.6); [k.slab(-w_ / 2, w_ / 2, -.35 - i * .2, .1, 4.8, 11. + i * 1.7, X('plaster', ['#a34150', '#c9606b', '#ffcf8a'][i]), False) for i, w_ in enumerate((3.8, 2.6, 1.5))]; [k.slab(-.6 + i * .3 - .05, -.6 + i * .3 + .05, -.86, -.76, 6, 14.2, St('#ff5a7a', e=2.6)) for i in range(5)]; k.panel(4.2, 2.1, (3.95, -.4, 7.4), sign('b_silk')); k.panel(4.2, 2.1, (-3.95, -.4, 7.4), sign('cinema') if False else sign('b_dosa'))
    glassy('mg4', 4, 12, 11, 7, '#3a5560', '#b9ad98', '#d9d2c2', S1(('silk', 'mysilk'), ('cafe', 'cafe')), core='right', fins=None); bungalow('mg5', 5, 10, 8, '#f4efe4', wood='#2f6f5e'); colonial('mg6', 6, 11, 9, 2, '#b9583f', '#f4e6cc', S1(('sweet', 'sweets'), ('phone', 'mobile'), ('book', 'oldbk')), wall='brick', shut='#24433a'); mixed('mg7', 7, 12, 10, 4, '#dfe3e2', '#ffffff', S1(('food', 'hotel', AW[2]), ('silk', 'silks')), bal=None, wallkind='panel', wins=[('shade', .72, .5, .26), ('shade ac', .72, .5, .26)], accent='#c0392b')
    k = glassy('mg8', 8, 13, 12, 10, '#25515c', '#d7dde0', '#eef0ee', S1(('cafe', 'startup'), ('phone', 'mobile'), ('book', 'books')), fins='#2f8f8a')
    colonial('ch1', 11, 11, 9, 1, '#f0dcc0', '#fff9ee', S1(('cafe', 'cafe'), ('book', 'oldbk')), shut='#355f7a'); mixed('ch2', 12, 11, 9, 2, '#a85a42', '#efe6d6', S1(('cafe', 'coffee', AW[1]), ('book', 'music')), wallkind='brick', bal='scroll', wins=[('hood', .5, .52, .26)]); mixed('ch3', 13, 10.2, 8, 3, '#e7e2d6', '#2b2f36', S1(('sweet', 'icecream', AW[3]), ('cafe', 'cafe', AW[0])), bal='glass', wins=[('shade', .6, .55, .22)], accent='#e8743b'); flats('ch4', 14, 11, 9, 4, '#efe9dd', '#a8553d', spec=S1(('book', 'oldbk'), ('cafe', 'startup'))); bungalow('ch5', 15, 10, 8, '#f7eedb', wood='#7a2f2a', spec=S1(('cafe', 'cafe'), ('sweet', 'bakery')))
    # ---- KR Market, Chickpet, Avenue Road: narrow painted shophouses, godowns, signs over signs
    P_ = [('#e0a23c', '#fff3d6', '#1d6f63'), ('#5ba3a0', '#fdf3df', '#8e2f1d'), ('#d9695a', '#fff0d8', '#264f73'), ('#8fae5d', '#fff6de', '#6b2a4c'), ('#b9a5cc', '#fff8ea', '#8a4b12'), ('#e8c9a0', '#ffffff', '#2f6f5e'), ('#7f9fb8', '#f6ecd6', '#7a4a26')]; Sp = [S1(('flower', 'flower'), ('food', 'darshini')), S1(('fruit', 'fruit'), ('silk', 'silks')), S1(('kirana', 'tiffin'), ('med', 'medical'), ('shut', None)), S1(('sweet', 'sweets'), ('phone', 'mobile')), S1(('metal', 'work'), ('kirana', 'nuts')), S1(('silk', 'mysilk'), ('tailor', 'boutq')), S1(('metal', 'work'), ('shut', None))]
    for i in range(7): oldpete(f'mk{i+1}', 20 + i, [9.4, 7.8, 10.4, 8.3, 8.8, 8.6, 7.6][i], 8, [2, 3, 2, 3, 2, 2, 3][i], *P_[i], Sp[i], 'tile' if i % 2 == 0 else 'flat', i % 3 != 1)
    mixed('mk8', 28, 9, 8, 4, '#d8c59a', '#a8452a', S1(('kirana', 'beedi', AW[0]), ('silk', 'silks', AW[6])), bal='mix', wash=True); mixed('mk9', 29, 8.4, 8, 3, '#9fb8a0', '#f4efe0', S1(('metal', 'work'), ('phone', 'mobile', AW[5])), bal='cage', wash=True)
    # ---- Malleshwaram, Basavanagudi, Jayanagar, Rajajinagar: bungalows with monkey-tops, small flats, darshinis
    bungalow('ma1', 31, 12, 9, '#f2e2b8', wood='#2f6f5e'); mixed('ma2', 32, 11, 9, 2, '#e9b98a', '#fff6e4', S1(('food', 'darshini', AW[4]), ('flower', 'flower')), bal='iron'); mixed('ma3', 33, 10, 9, 3, '#cfe0d2', '#ffffff', S1(('silk', 'mysilk', AW[6]), ('sweet', 'sweets')), bal='wall', accent='#d98a5a'); bungalow('ma4', 34, 10.5, 8, '#dfe8e2', wood='#7a2f2a', fl=2); flats('ma5', 35, 12, 10, 3, '#f4ead2', '#b5653a', rail='iron'); mixed('ma6', 36, 11, 9, 2, '#f0d0c0', '#ffffff', S1(('book', 'oldbk'), ('kirana', 'sandal', AW[2]), ('tailor', 'boutq')), bal='scroll')
    bungalow('ba1', 41, 12, 9, '#eef0e2', wood='#5a3a22', fl=2); mixed('ba2', 42, 12, 9, 2, '#f2d28a', '#ffffff', S1(('food', 'tiffin', AW[0]), ('kirana', 'nuts'), ('flower', 'flower')), bal='iron'); bungalow('ba3', 43, 10.5, 9, '#f6dfc8', wood='#2b5f8a'); mixed('ba4', 44, 11, 9, 3, '#c9d8e4', '#ffffff', S1(('med', 'medical'), ('sweet', 'bakery', AW[3])), bal='mix'); flats('ba5', 45, 12, 10, 4, '#e9dcc4', '#a8553d', rail='wall')
    # ---- Majestic: lodges, hotels, ticket counters
    mixed('mj1', 51, 12, 10, 4, '#e8e0cc', '#b33a2a', S1(('food', 'hotel', AW[2]), ('phone', 'mobile'), ('kirana', 'chai')), bal='iron', wins=[('grill shade ac', .5, .46, .3), ('shade ac', .5, .46, .3)]); glassy('mj2', 52, 13, 11, 6, '#33505c', '#e0c9a0', '#c9a36a', S1(('food', 'tiffin'), ('silk', 'silks'), ('shut', None)), core='left', fins='#b33a2a'); mixed('mj3', 53, 11.5, 10, 5, '#f0c890', '#ffffff', S1(('food', 'lodge', AW[0]), ('med', 'medical')), bal='mix', wash=True); mixed('mj4', 54, 12.5, 10, 3, '#a9c4cc', '#f4efe0', S1(('kirana', 'nuts', AW[4]), ('fruit', 'fruit'), ('phone', 'mobile')), bal='wall', accent='#2f6f8a')
    # ---- Indiranagar, Koramangala, HSR, JP Nagar: homes turned into cafes, glass showrooms, young flats
    mixed('in1', 61, 12, 9, 2, '#f4efe6', '#3a3f45', S1(('cafe', 'cafe', AW[1]), ('silk', 'boutq')), bal='glass', wins=[('shade', .66, .56, .22)], accent='#b5653a'); glassy('in2', 62, 11, 10, 4, '#3a5f66', '#e8e2d6', '#a8553d', S1(('phone', 'mobile'), ('cafe', 'icecream')), fins='#d9b38a'); flats('in3', 63, 12, 10, 3, '#efe9dd', '#6f7f6a', rail='glass'); mixed('in4', 64, 11, 9, 3, '#a85a42', '#e8e2d2', S1(('cafe', 'startup'), ('book', 'music', AW[3])), wallkind='brick', bal='iron', wins=[('hood', .56, .52, .24)]); glassy('in5', 65, 12, 11, 3, '#2a4a52', '#2b2f36', '#e9e4d8', S1(('silk', 'boutq'), ('sweet', 'sweets')), core='right', fins='#c9a06a')
    glassy('ko1', 71, 13, 11, 5, '#2f6b7a', '#dfe6ea', '#f0f0ec', S1(('cafe', 'cowork'), ('phone', 'mobile'), ('med', 'medical')), fins='#7a5cc0'); flats('ko2', 72, 12, 10, 4, '#f7f1e4', '#d98a5a', rail='mix', spec=S1(('cafe', 'cafe', AW[1]), ('food', 'darshini'))); mixed('ko3', 73, 11.5, 10, 4, '#dfe8ea', '#ffffff', S1(('food', 'vada', AW[4]), ('kirana', 'startup')), bal='glass', accent='#2f8f8a'); glassy('ko4', 74, 12, 11, 7, '#234650', '#b9c4ca', '#3a4650', S1(('cafe', 'startup'), ('sweet', 'icecream')), core='right', fins='#f2b632'); flats('ko5', 75, 13, 10, 5, '#e4e8e6', '#4f6f86', rail='glass')
    flats('hs1', 81, 12, 10, 4, '#f2efe6', '#a85a42', rail='glass', wallkind='plaster'); mixed('hs2', 82, 11, 9, 3, '#f0e4c8', '#4a5058', S1(('cafe', 'startup'), ('kirana', 'robots', AW[5])), bal='glass', accent='#3f8a7a'); mixed('hs3', 83, 11, 9, 4, '#dcd6e8', '#ffffff', S1(('med', 'medical'), ('food', 'vada', AW[0])), bal='mix'); glassy('hs4', 84, 12, 10, 5, '#2d5a60', '#e2e7ea', '#e8743b', S1(('phone', 'mobile'), ('cafe', 'cowork')))
    # ---- Tech corridor
    tower('tc1', 91, 16, 13, 38, '#2f6b7a', style='fins', c2='#e8743b'); tower('tc2', 92, 14.5, 12, 46, '#3b4f6b', '#d7dde4', 'grid', '#e4e1d8', 'cowork'); tower('tc3', 93, 17.5, 14, 32, '#2f7a6b', '#cfd8d6', 'ledge', '#dfe6e2', 'startup'); tower('tc4', 94, 14.5, 12, 54, '#24506a', '#e8ecef', 'plain', '#c9cfd3', 'lab'); tower('tc5', 95, 16, 13, 42, '#5a4f3a', '#e0c9a0', 'fins', '#d9cdb4', 'campus', '#b5532a'); tower('tc6', 96, 15, 12, 60, '#1f5560', '#f0f3f4', 'grid', '#f4f4f0', 'itpark')
    # ---- Mysuru: cream and Mysore yellow, arches, tiled markets
    colonial('my1', 101, 12.4, 9, 1, '#f2d28a', '#ffffff', S1(('silk', 'mysilk'), ('sweet', 'sweets'), ('kirana', 'sandal')), shut='#7a2f2a'); colonial('my2', 102, 12.4, 9, 2, '#e6b98a', '#fff6e4', S1(('flower', 'flower'), ('book', 'oldbk'), ('food', 'hotel')), shut='#2f5f4a', clock=True); bungalow('my3', 103, 12, 9, '#f7ecc8', wood='#7a4a26'); mixed('my4', 104, 12, 9, 2, '#efe0b4', '#ffffff', S1(('silk', 'mysilk', AW[6]), ('sweet', 'bakery'), ('phone', 'mobile')), bal='scroll', accent='#a8452a')
    # ---- the coast
    coasthouse('ml1', 111, 12.6, 9, spec=S1(('kirana', 'coast'), ('food', 'boat')), fl=1); coasthouse('ml2', 112, 12.6, 9, plastered='#e9e2cc', fl=1); coasthouse('ml3', 113, 12, 9, plastered='#bfd8d2', fl=2, spec=S1(('sweet', 'icecream'), ('flower', 'flower'), ('metal', 'work'))); mixed('ml4', 114, 12, 9, 3, '#f4e6c8', '#ffffff', S1(('food', 'coast', AW[5]), ('silk', 'silks')), bal='wall', accent='#2f7f9a')
    # ---- the north: dressed stone, blue doors, wide eaves
    stonehouse('no1', 121, 11, 9, 2, '#cdb387', spec=S1(('silk', 'ilkal'), ('food', 'jolada'))); stonehouse('no2', 122, 12, 9, 1, '#b9a27a', 'rubble', trim='#e0cfa8', blue=True); stonehouse('no3', 123, 11, 9, 1, '#d6bf94', spec=S1(('sweet', 'pedha'), ('kirana', 'kunda')), blue=True); mixed('no4', 124, 11.4, 9, 3, '#e6d3a2', '#8a4b2a', S1(('food', 'benne', AW[4]), ('phone', 'mobile'), ('med', 'medical')), bal='iron'); stonehouse('no5', 125, 12, 9, 2, '#c4aa7c', 'ashlar', S1(('metal', 'work'), ('kirana', 'nuts'), ('tailor', 'boutq')))
    # ---- along the highways
    mixed('hw1', 131, 11.4, 8, 1, '#f0d9a8', '#b33a2a', S1(('food', 'dhaba', AW[0]), ('kirana', 'chai'), ('shut', None)), bal='iron', roof=1); hut('hw2', 132, 9, 7, '#dfe8d8'); hut('hw3', 133, 10, 7, '#e8c9a0', S1(('kirana', 'tender'), ('metal', 'work'))); hut('hw4', 134, 9.4, 7, '#cfdce8', thatch=True); mixed('hw5', 135, 11, 8, 2, '#d8e0c4', '#ffffff', S1(('kirana', 'tiffin', AW[2]), ('fruit', 'fruit')), bal='wall', accent='#c98a4b', roof=1); hut('hw6', 136, 10, 7, '#f0e2c0', S1(('fruit', 'fruit'), ('food', 'tender')), colr='#a8452a')
SETS = {'houses': houses}

# =============================================================================================== LAST. BUILD
def main():
    import time; args = sys.argv[1:]; pv = args and args[0] == 'preview'; args = args[1:] if pv else args; pick = [a for a in args if a in SETS] or list(SETS); only = [a for a in args if a not in SETS and not a.replace('.', '').isdigit()]; nums = [float(a) for a in args if a.replace('.', '').isdigit()]; t0 = time.time()
    for s in pick:
        reset(); KW.clear(); SETS[s](); obs = []; tot = {}
        for n, k in KW.items():
            if only and n not in only: continue
            obs.append(k.build(sharp=40)); tot[n] = sum(len(f) - 2 for f in k.f)
        print(s, len(obs), 'models', sum(tot.values()), 'triangles', round(time.time() - t0, 1), 's; heaviest', sorted(((v, n) for n, v in tot.items()), reverse=True)[:8])
        if pv:
            Wd = nums[0] if nums else 60; x = y = dep = mx = 0
            for o in obs:
                bb = [Vector(b) for b in o.bound_box]; a, b = min(q.x for q in bb), max(q.x for q in bb); c, d = min(q.y for q in bb), max(q.y for q in bb)
                if x + b - a > Wd and x: x = 0; y += dep + Wd * .1; dep = 0
                o.location = (x - a, y - c, 0); x += b - a + Wd * .02; mx = max(mx, x); dep = max(dep, d - c)
            surfaced(); preview('/tmp/w.png', (mx * .5, -mx * .9, mx * .42), (mx * .5, y * .45, mx * .1), (1700, 1000), 42, 20, sun=(50, 0, 32))
        else: bake_ao(obs, samples=12, dist=2.2, floor=.34); export(f'world_{s}.glb', obs); print('baked', round(time.time() - t0, 1), 's')
def surfaced():
    """For the pictures only: show the painted surfaces in Blender the way the game does."""
    m = bpy.data.materials.get('tex')
    if not m: return
    nt = m.node_tree; L = nt.links; b = nt.nodes['Principled BSDF']; uv = nt.nodes.new('ShaderNodeSeparateXYZ'); u0 = nt.nodes.new('ShaderNodeUVMap'); L.new(u0.outputs[0], uv.inputs[0]); col = next(q for q in nt.nodes if q.type == 'VERTEX_COLOR'); prev = None
    def mt(op, a, c): q = nt.nodes.new('ShaderNodeMath'); q.operation = op; (L.new(a, q.inputs[0]) if not isinstance(a, float) else setattr(q.inputs[0], 'default_value', a)); (L.new(c, q.inputs[1]) if not isinstance(c, float) else setattr(q.inputs[1], 'default_value', c)); return q.outputs[0]
    sid = mt('FLOOR', mt('ADD', mt('DIVIDE', uv.outputs[0], 64.), .5), 0.); u = mt('SUBTRACT', uv.outputs[0], mt('MULTIPLY', sid, 64.)); v = mt('SUBTRACT', 1., uv.outputs[1])
    for n, (i, tile) in SURF.items():
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f'/tmp/sf_{n}.png'); im.image.colorspace_settings.name = 'Non-Color'; c = nt.nodes.new('ShaderNodeCombineXYZ'); L.new(mt('DIVIDE', u, tile), c.inputs[0]); L.new(mt('DIVIDE', v, tile), c.inputs[1]); L.new(c.outputs[0], im.inputs[0]); s = nt.nodes.new('ShaderNodeSeparateColor'); L.new(im.outputs[0], s.inputs[0]); on = mt('COMPARE', sid, float(i)); on.node.inputs[2].default_value = .4; r = mt('MULTIPLY', s.outputs[0], on); prev = r if prev is None else mt('ADD', prev, r)
    k = nt.nodes.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; L.new(col.outputs[0], k.inputs[0]); L.new(mt('ADD', prev, .42), k.inputs['Scale']); L.new(k.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9
if __name__ == '__main__': main()
