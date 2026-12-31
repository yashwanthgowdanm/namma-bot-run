"""Gundi: a giant, cheerful tunnelling machine who loves eating roads. Every moving part is an object of its own, built round its hinge.
python3 blender/gundi.py [preview]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nbk import *
import nbk

YE, YD, OR, BK, ST_, SD, WH, PK, PU, RD = [St(c, r, m) for c, r, m in (('#ffbf1f', .42, 0), ('#e8960c', .5, 0), ('#f4641c', .45, 0), ('#23201f', .7, 0), ('#8f979f', .34, .85), ('#4a4e55', .45, .8), ('#fbf6ea', .3, 0), ('#ff8f86', .5, 0), ('#7b2fa0', .4, 0), ('#d42c2c', .45, 0))]
DIRT, DIRT2, ASPH, ASPH2, GOLD = St('#7a4a2b', .95, jit=.12), St('#9a623a', .95, jit=.14), St('#57585c', .92, jit=.06), St('#46474b', .95, jit=.08), St('#ffc93c', .22, .9)
MOUTH, GUM = St('#2a0c12', .8), St('#b8323a', .45)
F = R(90, 0, 0)                       # a lathe that looks forward (-Y)
PROF = [(3.66, 0.), (3.6, .16), (3.35, .42), (2.7, .74), (1.8, .98), (.9, 1.1), (0., 1.14)]
def dome(x, z):
    r = min(math.hypot(x, z), 3.66)
    for (r1, d1), (r0, d0) in zip(PROF, PROF[1:]):
        if r >= r0: return d0 + (d1 - d0) * (r - r0) / (r1 - r0)
    return PROF[-1][1]
def top(u): return -.42 - .5 * (1 - u * u)
def bot(u): return -.42 - 2.42 * max(0, 1 - abs(u) ** 2.3) ** .72
P = {}
def part(n, k): P[n] = k; return k

# ---- the long body
k = part('g_body', Kit('g_body', 3))
k.lathe([(4.02, -14.4), (4.1, -14.2), (4.1, -.5), (3.98, -.3), (3.7, -.2)], (0, 0, 0), YE, 56, M=F, cap=True)
for y, st, w in ((1.9, BK, .5), (6.4, PU, .7), (7.5, WH, .16), (10.8, OR, .5), (13.6, BK, .4)): k.lathe([(4.1, -y - w / 2), (4.17, -y - w / 2 + .03), (4.17, -y + w / 2 - .03), (4.1, -y + w / 2)], (0, 0, 0), st, 56, M=F, cap=False)
for i in range(36):                 # warning stripes just behind the ring
    a = i * 10; k.box((.62, .92, .07), (0, .98, 4.13), BK if i % 2 else YE, rot=(0, 0, 24), M=R(0, a, 0), b=.02)
for y in (3.1, 4.9, 8.9, 12.2):
    for i in range(30): a = rad(i * 12 + 6); k.sph(.075, (4.1 * sin(a), y, 4.1 * cos(a)), ST_, 6)
for s_ in (-1, 1):
    k.cyl(.3, 1.9, (s_ * 1.5, 9.2, 4.6), SD, 14, (0, 0, 0), b=.04); k.torus(.3, .06, (s_ * 1.5, 9.2, 5.5), ST_, 14, 6); k.cyl(.2, .06, (s_ * 1.5, 9.2, 5.53), BK, 12)
    for j in range(4): k.box((.16, .9, .9), (s_ * 4.02, 3.9 + j * 1.15, 1.6), SD, b=.05)
    k.box((.5, 10.6, .9), (s_ * 3.72, 6.4, -3.35), SD, b=.2); k.box((1.2, 11, .35), (s_ * 3.8, 6.4, -2.5), YD, b=.1)
    for j in range(7): k.cyl(.44, .7, (s_ * 3.85, 1.9 + j * 1.5, -3.4), ST_, 16, (0, 90, 0), b=.05); k.cyl(.17, .8, (s_ * 3.85, 1.9 + j * 1.5, -3.4), OR, 10, (0, 90, 0))
k.box((1.5, 1.7, .7), (0, 3.2, 4.25), YD, b=.16, seg=2); k.box((1.2, .1, .4), (0, 2.38, 4.35), BK, b=.03)          # a hatch on top
for i in range(40):                 # mud thrown up round the front
    a = rad(k.rng.uniform(-150, 150)); y = k.rng.uniform(.5, 5); r = k.rng.uniform(.1, .34); k.sph(r, (4.1 * sin(a), y, -4.1 * cos(a)), DIRT if i % 2 else DIRT2, 11, (1, 1, .22), rot=(0, -math.degrees(a), 0))

# ---- the face
k = part('g_face', Kit('g_face', 4)); k.lathe(PROF, (0, 0, 0), YE, 64, M=F, cap=False)
def sheet(k, f0, f1, st, off, n=40, m=8, x0=2.75):
    v, f = [], []
    for i in range(n + 1):
        u = -1 + 2 * i / n
        for j in range(m + 1): z = f0(u) + (f1(u) - f0(u)) * j / m; v.append((x0 * u, -dome(x0 * u, z) - off, z))
    for i in range(n):
        for j in range(m): a = i * (m + 1) + j; f.append((a, a + 1, a + m + 2, a + m + 1))
    k.commit(v, f, st)
sheet(k, top, bot, MOUTH, .03)
tongue = lambda u: bot(u) + .95 * max(0, 1 - (u / .72) ** 2) if abs(u) < .72 else bot(u)
lipU = [(2.75 * u, -dome(2.75 * u, top(u)) - .06, top(u) + .05) for u in np.linspace(-1, 1, 29)]; k.tube(lipU, [.13 + .06 * (1 - abs(u)) for u in np.linspace(-1, 1, 29)], OR, 10)
for i, u in enumerate(np.linspace(-.72, .72, 7)):             # seven big teeth, one of them gold
    x = 2.75 * u; w = .5; h = .56 + .1 * cos(u * 2); M = T(x, -dome(x, top(u) - .2) - .12, top(u) - h / 2 + .04) @ R(0, math.degrees(math.atan(1.0 * u / 2.75 * 1.)) * -1.1, u * 24); k.box((w, .24, h), (0, 0, 0), GOLD if i == 5 else WH, b=.09, seg=3, M=M)
for s_ in (-1, 1):
    x, z = s_ * 1.3, 1.22; d = dome(x, z); M = T(x, -d + .1, z) @ R(-16, 0, s_ * 17); k.lathe([(1.22, -.35), (1.24, .1), (1.16, .24), (1.02, .22)], (0, 0, 0), ST_, 36, M=M @ F, cap=False); k.lathe([(1.04, .14), (.9, .1), (0, .06)], (0, 0, 0), BK, 32, M=M @ F, cap=False)
    x, z = s_ * 2.82, .02; d = dome(x, z); k.sph(.42, (0, 0, 0), PK, 20, (1, .22, .8), M=T(x, -d - .02, z) @ R(0, 0, s_ * 45))      # cheeks
    for q in range(3): x = s_ * (2.15 + .42 * q); z = -2.1 + .62 * q; k.sph(.07, (x, -dome(x, z) - .02, z), ST_, 8)
k.box((.6, .2, .34), (0, -dome(0, .2) - .06, .16), YD, b=.1, seg=3)                                                          # a small nose, like a bonnet badge
for i in range(28): a = rad(i * 360 / 28); k.sph(.07, (3.5 * sin(a), -dome(3.5, 0) - .01, 3.5 * cos(a)), ST_, 6)

# ---- the lower jaw, hinged at the corners of the smile
k = part('g_jaw', Kit('g_jaw', 5)); us = np.linspace(-.97, .97, 27); k.tube([(2.75 * u, -dome(2.75 * u, bot(u)) - .12, bot(u) - .02) for u in us], [.17 + .13 * (1 - u * u) for u in us], OR, 10)
for i, u in enumerate(np.linspace(-.5, .5, 5)): x = 2.75 * u; k.box((.42, .22, .42), (0, 0, 0), WH, b=.09, seg=3, M=T(x, -dome(x, bot(u)) - .2, bot(u) + .24) @ R(0, u * 26, u * 20))

# ---- the drum of teeth turning inside the mouth
k = part('g_drum', Kit('g_drum', 6)); k.cyl(.5, 3.1, (0, 0, 0), SD, 24, (0, 90, 0), b=.06)
for i in range(30):
    a, x = i * 103., -1.42 + 2.84 * i / 29; M = R(a, 0, 0) @ T(x, 0, .5); k.box((.2, .26, .2), (0, 0, .05), SD, b=.04, M=M); k.cyl(.1, .34, (0, .05, .26), ST_, 8, (-28, 0, 0), r2=.02, M=M)

# ---- the ring of cutters that spins round the face
k = part('g_ring', Kit('g_ring', 7)); k.lathe([(3.72, -.32), (4.32, -.3), (4.42, -.05), (4.36, .3), (4.1, .42), (3.78, .34), (3.7, .1)], (0, 0, 0), SD, 64, M=F, cap=False)
for i in range(18):
    M = R(0, i * 20, 0)
    if i % 2: k.box((.5, .5, .42), (0, -.42, 4.08), OR, b=.08, M=M); k.lathe([(.42, -.09), (.5, 0), (.42, .09)], (0, -.72, 4.14), ST_, 20, (0, 90, 0), M=M)
    else:
        k.box((.62, .3, .5), (0, -.36, 4.12), YD, b=.07, M=M)
        for q in (-.18, .18): k.cyl(.13, .55, (q, -.66, 4.3), ST_, 9, (58, 0, 0), r2=.03, M=M)

# ---- eyes: ball, pupil, lid, brow
k = part('g_eye', Kit('g_eye', 8)); k.sph(.98, (0, 0, 0), WH, 40)
k = part('g_pupil', Kit('g_pupil', 9)); k.patch((0, 0, 0), (.98, .98, .98), 29, 31, St('#120d12', .12), 30, 7, 1.012, 2.); k.patch((0, 0, 0), (.98, .98, .98), 9, 9, St('#ffffff', .2, e=1.1), 16, 3, 1.02, 2., dth=9, dph=11); k.patch((0, 0, 0), (.98, .98, .98), 4.4, 4.4, St('#ffffff', .2, e=.8), 12, 3, 1.02, 2., dth=-9, dph=-10)
k = part('g_lid', Kit('g_lid', 10)); v = []; f = []; n, m = 28, 9
for i in range(n + 1):
    for j in range(m + 1):
        a, b = pi * i / n, pi * .5 * j / m; v.append((1.045 * cos(a), -1.045 * sin(a) * cos(b), 1.045 * sin(a) * sin(b)))
for i in range(n):
    for j in range(m): a = i * (m + 1) + j; f.append((a, a + 1, a + m + 2, a + m + 1))
k.commit(v, f, YD); k.tube([(1.05 * cos(pi * i / n), -1.05 * sin(pi * i / n), 0) for i in range(n + 1)], .05, OR, 8)
k = part('g_brow', Kit('g_brow', 11)); k.box((1.75, .3, .36), (0, 0, 0), BK, b=.12, seg=3)
for q in (-.5, 0, .5): k.box((.2, .32, .38), (q, 0, 0), YE, (0, 28, 0), b=.03)

# ---- a traffic cone for a hat, a turning light, and two short arms
k = part('g_hat', Kit('g_hat', 12)); k.box((2.3, 2.3, .2), (0, 0, .1), OR, b=.09, seg=2); k.lathe([(.86, .18), (.7, .72)], (0, 0, 0), OR, 32, cap=False); k.lathe([(.71, .72), (.53, 1.3)], (0, 0, 0), WH, 32, cap=False); k.lathe([(.53, 1.3), (.36, 1.85)], (0, 0, 0), OR, 32, cap=False); k.lathe([(.37, 1.85), (.25, 2.25)], (0, 0, 0), WH, 32, cap=False); k.lathe([(.25, 2.25), (.14, 2.6), (.05, 2.66)], (0, 0, 0), OR, 24)
k = part('g_beacon', Kit('g_beacon', 13)); k.cyl(.34, .2, (0, 0, .1), SD, 20, b=.04); k.lathe([(.27, .2), (.27, .5), (.18, .66), (0, .7)], (0, 0, 0), St('#ff9a1c', .2, e=2.2), 20)
k = part('g_arm', Kit('g_arm', 14)); k.sph(.44, (0, 0, 0), SD, 16); k.box((.44, 1.7, .5), (0, -.85, .28), YE, (-20, 0, 0), b=.12, seg=2); k.cyl(.09, 1.3, (0, -.85, .62), ST_, 10, (70, 0, 0)); k.cyl(.27, .56, (0, -1.7, .58), OR, 16, (0, 90, 0), b=.04)
k = part('g_fore', Kit('g_fore', 15)); k.box((.36, .4, 1.5), (0, 0, -.7), YE, b=.1, seg=2); M = T(0, -.12, -1.55)
k.prism([(-.62, .3), (.62, .3), (.5, -.42), (-.5, -.42)], .12, SD, M @ T(0, .35, 0)); k.box((1.24, .8, .1), (0, -.02, .28), SD, b=.03, M=M); k.box((1.1, .1, .6), (0, .3, -.05), SD, (18, 0, 0), b=.03, M=M)
for q in (-.42, -.14, .14, .42): k.box((.16, .42, .1), (q, -.42, -.28), ST_, (-24, 0, 0), b=.03, M=M)
k.box((1.12, .6, .1), (0, -.08, -.34), SD, (-14, 0, 0), b=.03, M=M)
k = part('g_lug', Kit('g_lug', 16))
for s_ in (-1, 1):
    for i in range(19): k.box((1.02, .34, .12), (s_ * 3.86, 1.05 + i * .6, -2.92), BK, b=.03); k.box((1.02, .34, .14), (s_ * 3.86, 1.05 + i * .6, -3.9), BK, b=.03)

# ---- pieces of road
for n in range(6):
    k = part(f'slab{n}', Kit(f'slab{n}', 20 + n)); g = k.rng; m = 6 + n % 3; r0 = (.55, .75, .95, 1.15, 1.35, .45)[n]; pts = [(r0 * (1 + g.uniform(-.28, .22)) * cos(2 * pi * i / m), r0 * (.8 + g.uniform(-.2, .2)) * sin(2 * pi * i / m)) for i in range(m)]
    top_, low = [(x, y, .14) for x, y in pts], [(x * .9, y * .9, -.06) for x, y in pts]; deep = [(x * .72 + g.uniform(-.06, .06), y * .72 + g.uniform(-.06, .06), -.3 - g.uniform(0, .16)) for x, y in pts]; k.commit(top_, [tuple(range(m))], ASPH); k.commit(top_ + low, [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)], ASPH2); k.commit(low + deep, [(i, i + m, (i + 1) % m + m, (i + 1) % m) for i in range(m)] + [tuple(range(m, 2 * m))[::-1]], DIRT if n % 2 else DIRT2)
    if n in (2, 4): k.box((.2, r0 * 1.35, .012), (.05, 0, .147), WH)
k = part('clod', Kit('clod', 30)); k.sph(.2, (0, 0, 0), DIRT, 7, (1.1, .9, .8))

# ---- the board, a signal, and the wedding band's things
k = part('board', Kit('board', 31))
for s_ in (-1, 1): k.box((.09, .09, 2.5), (s_ * 1.18, .06, 1.25), SD, b=.02); k.box((.5, .7, .08), (s_ * 1.18, .06, .04), SD, b=.02)
k.box((2.7, .08, 1.62), (0, 0, 1.68), OR, b=.04)
for i in range(10): k.box((.27, .1, .2), (-1.215 + i * .27, -.01, 2.62), BK if i % 2 else YE, b=.01)
k = part('signal', Kit('signal', 32)); k.cyl(.09, 4.4, (0, 0, 2.2), SD, 14); k.box((.62, .34, 1.75), (0, 0, 4.9), BK, b=.09, seg=2); k.cyl(.2, .12, (0, 0, .06), SD, 16)
for i in range(3): k.torus(.2, .035, (0, -.18, 5.42 - i * .52), SD, 20, 6, (90, 0, 0)); k.cyl(.19, .04, (0, -.165, 5.42 - i * .52), St('#2c2a2a', .4), 20, (90, 0, 0))
for n, c in (('sigR', '#ff0804'), ('sigG', '#08ff3a')): k = part(n, Kit(n, 33)); k.cyl(.19, .05, (0, -.2, 0), St(c, .2, e=1.5), 24, (90, 0, 0))
k = part('dhol', Kit('dhol', 34)); k.lathe([(.2, -.34), (.27, 0), (.2, .34)], (0, 0, 0), RD, 20, (0, 90, 0)); 
for s_ in (-1, 1): k.cyl(.205, .03, (s_ * .345, 0, 0), WH, 20, (0, 90, 0)); k.torus(.2, .02, (s_ * .33, 0, 0), GOLD, 20, 6, (0, 90, 0))
for i in range(8): a = rad(i * 45); k.tube([(-.33, .2 * cos(a), .2 * sin(a)), (0, .275 * cos(a + .2), .275 * sin(a + .2)), (.33, .2 * cos(a + .4), .2 * sin(a + .4))], .009, GOLD, 5)
k = part('trumpet', Kit('trumpet', 35)); k.tube([(0, 0, 0), (0, -.55, .05)], .018, GOLD, 8); k.lathe([(.02, 0), (.03, .12), (.07, .24), (.17, .32)], (0, -.5, .045), GOLD, 20, (85, 0, 0), cap=False); k.torus(.075, .016, (0, -.26, -.04), GOLD, 16, 6, (0, 90, 0), (1, 1.5, 1))

# ---- the three Stop Switches: run into the first, jump up to the second, slide under the third
def stripes(k, w, z, y, d=.1, h=.16, n=8):
    for i in range(n): k.box((w / n + .004, d, h), (-w / 2 + w / n * (i + .5), y, z), BK if i % 2 else YE, b=.008)
def housing(k, z, w=1.24, h=.84):
    k.box((w, .34, h), (0, .06, z), YE, b=.07, seg=3); k.box((w - .16, .05, h - .16), (0, -.125, z), BK, b=.03, seg=2); k.torus(.31, .045, (0, -.17, z), ST_, 32, 8, (90, 0, 0)); k.cyl(.3, .05, (0, -.16, z), SD, 32, (90, 0, 0))
    for s_ in (-1, 1):
        for q in (-1, 1): k.cyl(.035, .03, (s_ * (w / 2 - .13), -.16, z + q * (h / 2 - .13)), ST_, 8, (90, 0, 0))
def lampcap(k, x, z, r=.1): k.cyl(r * 1.25, .06, (x, .06, z), SD, 16); k.sph(r, (x, .06, z + .05), St('#ff7a12', .25, e=1.6), 14, (1, 1, 1.15))
k = part('stop1', Kit('stop1', 41)); k.box((1.1, .8, .1), (0, .1, .05), SD, b=.03, seg=2); k.lathe([(.2, .1), (.15, .2), (.12, .5), (.12, 1.0)], (0, .1, 0), OR, 18); housing(k, 1.36); stripes(k, 1.24, 1.86, .06, .36, .12); lampcap(k, -.48, 1.94); lampcap(k, .48, 1.94)
k = part('stop2', Kit('stop2', 42))
for s_ in (-1, 1): k.box((.46, .6, .12), (s_ * 1.16, .06, .06), SD, b=.03, seg=2); k.cyl(.075, 4.1, (s_ * 1.16, .06, 2.1), OR, 16); [k.cyl(.079, .22, (s_ * 1.16, .06, z), WH, 16) for z in (.9, 1.8, 2.7)]; k.tube([(s_ * 1.16, .06, 3.55), (s_ * .6, .06, 4.05)], .03, SD, 8)
k.box((2.6, .2, .16), (0, .06, 4.08), YE, b=.03, seg=2); stripes(k, 2.6, 4.24, .06, .22, .14, 14); housing(k, 3.32); [k.tube([(s_ * .4, .06, 3.7), (s_ * .4, .06, 4.04)], .035, SD, 8) for s_ in (-1, 1)]; lampcap(k, -1.16, 4.36); lampcap(k, 1.16, 4.36)
k = part('stop3', Kit('stop3', 43))
for s_ in (-1, 1): k.box((.4, .66, .12), (s_ * 1.18, .06, .06), SD, b=.03, seg=2); k.cyl(.075, 1.9, (s_ * 1.18, .06, .98), OR, 16); k.cyl(.079, .2, (s_ * 1.18, .06, .6), WH, 16)
k.box((2.5, .2, .16), (0, .06, 1.92), YE, b=.03, seg=2); stripes(k, 2.5, 2.07, .06, .22, .13, 14); housing(k, 1.44); lampcap(k, -1.18, 2.16); lampcap(k, 1.18, 2.16)
for n, c, e in (('stopr', '#ff1408', .55), ('stopg', '#12f04a', 1.3)): k = part(n, Kit(n, 44)); q = St(c, .22, e=e); k.lathe([(.1, 0), (.1, .1), (.27, .11), (.275, .16), (.24, .22), (.13, .255), (0, .265)], (0, 0, 0), q, 32, M=R(90, 0, 0), cap=False)
k = part('stopa', Kit('stopa', 45)); q = St('#ffd21a', .3, e=1.5); k.box((.26, .16, .62), (0, 0, .5), q, b=.03); k.commit([(-.46, -.08, .24), (.46, -.08, .24), (0, -.08, -.3), (-.46, .08, .24), (.46, .08, .24), (0, .08, -.3)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], q)

if __name__ == '__main__':
    reset(); O = {n: q.build() for n, q in P.items()}; POS = dict(g_ring=(0, 0, 0), g_drum=(0, -1.15, -1.92), g_hat=(.35, 1.4, 4.0))
    big = [O[n] for n in ('g_body', 'g_face', 'g_jaw', 'g_ring')]; bake_ao(big, ground=False, samples=20, dist=1.2, floor=.45); bake_ao([o for n, o in O.items() if o not in big], ground=False, samples=16, dist=.5, floor=.5)
    if 'stops' in sys.argv:
        for n, o in O.items(): o.hide_render = not n.startswith('stop')
        for i, (n, z) in enumerate((('stop1', 1.36), ('stop2', 3.32), ('stop3', 1.44))):
            O[n].location = ((i - 1) * 3.4, 0, 0)
            for q in (['stopr', 'stopg'][i == 2],): o = O[q].copy(); o.location = ((i - 1) * 3.4, -.17, z); bpy.context.scene.collection.objects.link(o)
        O['stopr'].hide_render = O['stopg'].hide_render = True; O['stopa'].location = (-3.4, 0, 2.9); preview('/tmp/stops.png', (3.5, -13, 3.2), (0, 0, 2.0), (1100, 640), 42, 32); sys.exit()
    if 'preview' in sys.argv:
        def cp(n, loc, rot=(0, 0, 0)): o = O[n].copy(); o.hide_render = False; o.location = loc; o.rotation_euler = [rad(a) for a in rot]; bpy.context.scene.collection.objects.link(o); return o
        for n, o in O.items(): o.hide_render = n not in ('g_body', 'g_face', 'g_jaw', 'g_ring', 'g_lug')
        cp('g_drum', (0, -1.0, -1.75)); cp('g_hat', (.5, 1.5, 4.0), (8, 9, 12)); cp('g_beacon', (-1.6, 1.4, 3.75), (0, -22, 0))
        for s_ in (-1, 1):
            x, z = s_ * 1.3, 1.22; d = dome(x, z); M = T(x, -d + .1, z) @ R(-16, 0, s_ * 17)
            for n, l in (('g_eye', T()), ('g_pupil', R(6, 0, 0)), ('g_lid', R(-38, 0, 0)), ('g_brow', T(0, -.75, 1.3) @ R(0, s_ * 9, 0))): cp(n, (0, 0, 0)).matrix_world = M @ T(0, .34, 0) @ l
            cp('g_arm', (s_ * 4.45, .9, .3), (0, 0, -s_ * 18)); cp('g_fore', (s_ * 4.95, -.75, .75), (-40, 0, -s_ * 18))
        preview('/tmp/g1.png', (5.5, -15, 1.5), (0, 0, .5), (900, 900), 42, 32); preview('/tmp/g2.png', (17, -11, 6), (0, 5, 0), (900, 700), 42, 24)
    else: export('thindi.glb', list(O.values()))
