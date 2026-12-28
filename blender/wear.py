"""Traditional dress of Karnataka for Kavya and Kiran, cut and draped the way it is really worn.
Cloth below the waist hangs from a ring of 'sk' bones that the game swings clear of the legs."""
from nbk import *

W = '#ffffff'
SI, S2, S3, CL, TP, LO = (St(W, mat=m) for m in ('silk', 'silk2', 'silk3', 'c_cloth', 'c_top', 'c_low'))
GO, WH, SH2, GL, DK = (St(W, mat=m) for m in ('c_gold', 'c_white', 'c_shell2', 'c_glow', 'c_dark'))
NC = 12
ANG = [2 * pi * c / NC for c in range(NC)]            # 0 = her left (+x), going round by the back; 270 degrees = front
smooth = lambda x: max(0., min(1., x)) ** 2 * (3 - 2 * max(0., min(1., x)))


def ring(d):
    """Skirt ring: waist ellipse, top and bottom heights, joints per chain."""
    return dict(rx=.136 if d['f'] else .146, ry=.121 if d['f'] else .126, z0=.93, z1=.075 if d['f'] else .45, n=4 if d['f'] else 3, slope=.07)


def skirt_bones(b, d):
    r = ring(d); L = (r['z0'] - r['z1']) / r['n']
    for c, a in enumerate(ANG):
        o = Vector((cos(a), sin(a), 0)); p = Vector((r['rx'] * cos(a), r['ry'] * sin(a) + .004, r['z0']))
        for i in range(r['n']): b(f'sk{c}_{i}', p + (o * r['slope'] - Vector((0, 0, 1))) * L * i, p + (o * r['slope'] - Vector((0, 0, 1))) * L * (i + 1), 'hips' if i == 0 else f'sk{c}_{i - 1}')


def sway(d, a, z):
    """Weights of a cloth point at angle a (radians) and height z."""
    r = ring(d); L = (r['z0'] - r['z1']) / r['n']; h = smooth((z - .86) / .1); x = (a / (2 * pi) * NC) % NC; c = int(x); w = x - c; s = max(0., min(r['n'] - 1., (r['z0'] - z) / L - .5)); i = int(s); q = smooth(s - i); o = {}
    if h > 0: o['hips'] = h
    for cc, wc in ((c % NC, 1 - w), ((c + 1) % NC, w)):
        for ii, wi in ((i, 1 - q), (min(i + 1, r['n'] - 1), q)):
            k = f'sk{cc}_{ii}'; o[k] = o.get(k, 0) + wc * wi * (1 - h)
    return {k: v for k, v in sorted(o.items(), key=lambda t: -t[1])[:4] if v > .004}


def cloth(k, rows, st, uv=None, wt=None, loop=False, flip=False):
    """One layer of cloth from rows of points; the material draws both faces."""
    n = len(rows[0]); v = [p for r in rows for p in r]; f, uu = [], []; m = n if loop else n - 1
    for i in range(len(rows) - 1):
        for j in range(m):
            j2 = (j + 1) % n; q = [i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j]; f.append(q if not flip else q[::-1])
            if uv: u = [uv(i, j), uv(i, j + 1), uv(i + 1, j + 1), uv(i + 1, j)]; uu.append(u if not flip else u[::-1])
    k.commit(v, f, st, uvs=uu if uv else ([[(.3, .5)] * 4] * len(f) if st.mat.startswith('silk') else None), weights=[w for r in wt for w in r] if wt else None)


def yoke(k, d, st, q, top=None, uv=None):
    """Shoulder of a garment: joins the sleeve cap to the body so the two read as one piece of cloth. It is round where it meets the arm, so the arm can turn in any direction inside it."""
    n = 24; zs = d['zsh']; top = top or (1.396 if d['f'] else 1.446)
    for x, sd in ((1, 'L'), (-1, 'R')):
        sx = d['sx'] * x + x * .003; xi = x * (.052 if d['f'] else .074); rows, wt = [], []; ez = .054 * q
        for i in range(8):
            t = i / 7; h = smooth(t * 1.15); rz = .044 * q + (.0005 + .01 * q) * h; ry = .05 * q + (.0005 + .006 * q) * h; zt = (top - .004) + (zs + ez + .0005 - top + .004) * h; X = xi + (sx - xi) * t
            rows.append([Vector((X, ry * cos(2 * pi * j / n), zt - rz + rz * sin(2 * pi * j / n))) for j in range(n)]); w = smooth((t - .25) / .6); wt.append([{b: v for b, v in {'shoulder.' + sd: w, 'chest': 1 - w}.items() if v > .004}] * n)
        cloth(k, rows, st, uv, wt, True, flip=x < 0)


def fold(x): return abs(((x % 1) * 2) - 1) * 2 - 1      # knife pleat, -1..1


class Wear:
    def __init__(s, g, d, arm, surf, torso, arms):
        s.g, s.d, s.arm, s.surf, s.torso, s.arms, s.f = g, d, arm, surf, torso, arms, d['f']; s.out = []; s.r = ring(d)

    def done(s, k): s.out.append(k.build(arm=s.arm))

    def box(s, k, *a, **q): n = len(k.luv); k.box(*a, **q); k.luv[n:] = [(.3, .5)] * (len(k.luv) - n)

    def up(s, z):   # weights above the hip line
        u = smooth((z - 1.0) / .14); h = smooth((z - .93) / .08); return {q: w for q, w in {'chest': u, 'spine': (1 - u) * h, 'hips': (1 - u) * (1 - h)}.items() if w > .004}

    def base(s, a, z, o=0.):
        """The skirt's own surface: waist ellipse opening slightly toward the hem."""
        r = s.r; t = max(0, r['z0'] - z) * r['slope']; w = max(0., z - r['z0']) / .1; c, e = cos(a), sin(a)
        q = .86 + .1 * min(1, t / .02); return Vector(((r['rx'] * (1 - .13 * w) + t + o) * abs(c) ** q * (1 if c > 0 else -1), (r['ry'] * (1 - .13 * w) + t + o) * abs(e) ** q * (1 if e > 0 else -1) + .004, z))

    def tube(s, k, st, z0, z1, off, uv, n=120, m=22, a0=0., a1=360.):
        """Cloth hanging from the waist, from height z0 down to z1. off(a, t) = distance from the plain cone."""
        full = a1 - a0 >= 360; q = n if full else n + 1; A = [rad(a0 + (a1 - a0) * j / n) for j in range(q)]; 
        zz = (lambda i, a: z0 + (z1(a % (2 * pi)) - z0) * i / m) if callable(z1) else (lambda i, a: z0 + (z1 - z0) * i / m)
        rows = [[s.base(a, zz(i, a), off(a % (2 * pi), i / m)) for a in A] for i in range(m + 1)]
        wt = [[(s.up(p.z) if p.z > .96 else sway(s.d, a, p.z)) for a, p in zip(A, r)] for r in rows]
        cloth(k, rows, st, lambda i, j: uv(rad(a0 + (a1 - a0) * j / n), i / m), wt, full, flip=True)

    # ------------------------------------------------------------------ sarees
    def saree(s):
        """Nivi drape to the ankle: plain round the body, six knife pleats tucked in at the front."""
        k = Kit('acc_saree'); F = rad(270)
        def pl(a):   # how much of the pleat fan is here
            return smooth(1 - (abs(a - F) - rad(17)) / rad(9))
        def off(a, t):
            p = pl(a); return .004 + p * (.007 + .011 * t) * (1 + fold((a - F) / rad(7.2))) + (1 - p) * (.006 * sin(a * 5 + t * 3.2) + .004 * sin(a * 13 + t * 5)) * t ** .7 + .02 * t * t
        s.tube(k, SI, 1.035, .062, off, lambda a, t: (a / (2 * pi) * 4.2 + .9 * fold((a - F) / rad(7.2)) * .1 * pl(a % (2 * pi)), .008 + .86 * t_inv(t)), 168, 26)
        s.done(k)

    def langa(s):
        """Langa: a long gathered skirt with a broad border, wider than a saree."""
        k = Kit('acc_langa')
        s.tube(k, SI, 1.03, .085, lambda a, t: .004 + .075 * t ** .8 + (.004 + .013 * t) * sin(a * 26) + .006 * sin(a * 7 + 1) * t, lambda a, t: (a / (2 * pi) * 6, .008 + .97 * t_inv(t)), 208, 22)
        k.bone = 'hips'; r = s.r; k.loft([(1.008, r['rx'] * .93 + .008, r['ry'] * .93 + .008, 0, .004, 2), (1.036, r['rx'] * .9 + .008, r['ry'] * .9 + .008, 0, .004, 2)], S3, 44, 2, cap=False)
        s.done(k)

    def kachche(s):
        """Kachche: the cloth goes between the legs and tucks in at the back, so the legs run free. Hers for the Ilkal saree, his panche."""
        f = s.f; k = Kit('acc_kachche'); d = s.d
        for x, sd in ((1, 'L'), (-1, 'R')):
            hx = d['hx'] * x; m, n = 30, 46; Z = np.linspace(.965, .125 if f else .15, m + 1); rows, wt = [], []
            for i, z in enumerate(Z):
                R = np.interp(z, [.12, .2, .32, .485, .62, .8, .93, .97], [.054, .066, .079, .09, .101, .104, .092, .08] if f else [.058, .072, .086, .096, .105, .108, .097, .088]); t = i / m; row, w = [], []
                for j in range(n):
                    a = 2 * pi * j / n; c, e = cos(a), sin(a); sag = .0075 * sin((z * 21 + (1 - c * x) * 1.6 + e * .7) * 2.1) * min(1, t * 4) * min(1, (1 - t) * 6 + .35) + .003 * sin(a * 9 + z * 30) * min(1, t * 4)
                    ry = R * 1.07 + sag; rx = R + sag; inn = max(0, -c * x) * smooth((z - .6) / .2) * .3; row.append(Vector((hx + x * .006 + rx * c * (1 - inn), .006 + ry * e, z)))
                    kn = smooth((.56 - z) / .15); h = smooth((z - .84) / .1); w.append({q: v for q, v in {'hips': h, 'thigh.' + sd: (1 - h) * (1 - kn), 'shin.' + sd: (1 - h) * kn}.items() if v > .004})
                rows.append(row); wt.append(w)
            cloth(k, rows, SI, lambda i, j: (j / n * 2.6, .01 + .74 * (1 - i / m)), wt, True, flip=True)
        # waist wrap over both legs, with the seat drape pulled up to the back tuck
        s.tube(k, SI, 1.03, .85, lambda a, t: .006 + .012 * t + .003 * sin(a * 11 + t * 4), lambda a, t: (a / (2 * pi) * 3, .55 + .3 * t_inv(t)), 72, 6)
        rows, wt = [], []
        for i in range(11):   # gathered cloth running from between the legs up to the waist at the back
            t = i / 10; z = .8 + (.235 if f else .2) * t; y = .062 + .066 * sin(min(1, t * 1.35) * pi / 2) + (.018 if f else .012); hw = .02 + .03 * (1 - t) ** 1.4; rows.append([Vector((hw * (j / 12 * 2 - 1), y + .008 * fold(j / 12 * 3) - .004, z)) for j in range(13)]); wt.append([{'hips': 1.}] * 13)
        cloth(k, rows, SI, lambda i, j: (i / 10 * .5, j / 12 * .3), wt)
        # front pleats: a fan that hangs to the shin and swings
        rows, wt = [], []; A0 = 270
        for i in range(19):
            t = i / 18; z = 1.02 - (.68 if f else .54) * t; hw = (.044 if f else .034) + (.05 if f else .04) * t; row, w = [], []
            for j in range(29):
                u = j / 28; xx = hw * (u * 2 - 1); b = s.base(rad(270), z, 0); row.append(Vector((xx, b.y - (.018 if f else .008) - .012 * t - (.005 + .01 * t) * fold(u * 5) - (.03 if f else .018) * t * (1 - (u * 2 - 1) ** 2), z))); w.append(s.up(z) if z > .96 else sway(d, rad(270) + xx * 2.4, z))
            rows.append(row); wt.append(w)
        cloth(k, rows, SI, lambda i, j: (j / 28 * 2, .01 + .74 * (1 - i / 18)), wt, flip=True); s.done(k)

    def pallu(s, name='acc_pallu', body=SI, fall=S2):
        """Across the chest from the right hip, pleated on the left shoulder, then loose down the back."""
        k = Kit(name); T_ = s.torso; d = s.d; n = 24; rows, wt = [], []; N1 = 34; fr = lambda x, X, Y: float(np.interp(x, X, Y))
        for i in range(N1 + 1):
            t = i / N1; a = fr(t, [0, .3, .62, .85, 1], [-268, -186, -112, -70, -53]); lo = fr(t, [0, .3, .5, .66, .8, .9, 1], [.985, .982, .99, 1.05, 1.17, 1.275, 1.352]); hi = fr(t, [0, .15, .32, .5, .72, .88, 1], [1.0, 1.05, 1.2, 1.288, 1.348, 1.37, 1.378]); sp = fr(t, [0, .5, .8, 1], [0, 0, 9, 17]); row, w = [], []
            for j in range(n + 1):
                v = j / n; z = lo + (hi - lo) * v; aa = a - sp * (v * 2 - 1); o = .02 + .006 * smooth(1 - v * 6) + (.0035 + .003 * t) * sin((v * 5.2 + t * .5) * 2 * pi) * (.4 + .6 * t); p = T_(max(z, .95), aa, o); p.z = z; row.append(p); w.append(s.up(z))
            rows.append(row); wt.append(w)
        cloth(k, rows, body, lambda i, j: (i / N1 * 1.5, .008 + .95 * j / n), wt, flip=True)
        # over the shoulder and down the back
        tp = d['tail']; TBn = [f'tail{i}' for i in range(1, 5)]; e0, e1 = rows[-1][0], rows[-1][-1]; back = []; bw = []; sx = d['sx']; zt = d['zsh'] + .058
        S = [(None, None)] + [((sx * .66, y, zt + dz), w) for y, dz, w in ((-.036, -.004, .118), (.0, .004, .122), (.04, 0, .126), (.074, -.018, .132))]
        for i, (c, w) in enumerate(S):
            if c is None: back.append(list(rows[-1])); bw.append([{'chest': 1.}] * (n + 1)); continue
            back.append([Vector((c[0] - (j / n - .5) * w, c[1], c[2] - .02 * (abs(j / n - .5) * 2) ** 2.4 + .004 * sin(j / n * 10 * pi))) for j in range(n + 1)]); bw.append([{'chest': 1.}] * (n + 1))
        L = sum((tp[i + 1] - tp[i]).length for i in range(4)); M = 22
        for i in range(1, M + 1):
            t = i / M; q = t * 4; ii = min(3, int(q)); c = tp[ii].lerp(tp[ii + 1], q - ii); wd = .134 + .15 * t ** .8; cx = c.x - .03 * t; ch = q - .5; a = int(max(0, math.floor(ch))); g = smooth(max(0., ch) - a); w = {TBn[min(3, a)]: 1 - g}; b2 = TBn[min(3, a + 1)]; w[b2] = w.get(b2, 0) + g
            back.append([Vector((cx - (j / n - .5) * wd, c.y + .012 + (.007 + .008 * t) * sin(j / n * 9 * pi) * (1 - .25 * t) + .02 * t * (abs(j / n - .5) * 2) ** 2, c.z)) for j in range(n + 1)]); bw.append([w] * (n + 1))
        dist = [0.]
        for i in range(1, len(back)): dist.append(dist[-1] + (back[i][n // 2] - back[i - 1][n // 2]).length)
        sp = len(S) + 3        # body cloth over the shoulder, the woven pallu from there down
        cloth(k, back[:sp + 1], body, lambda i, j: (1.5 + dist[i] * 2, .008 + .95 * j / n), bw[:sp + 1], flip=True)
        end = dist[-1]; cloth(k, back[sp:], fall, lambda i, j: ((end - dist[i + sp]) * 2 + .02, .008 + .95 * j / n), bw[sp:], flip=True)
        for j in range(0, n + 1, 2):   # knotted fringe
            p = back[-1][j]; k.commit(*drop((p.x, p.y, p.z - .012), .0045, .024), GO, weights=[{'tail4': 1.}] * 13)
        s.done(k)

    def choli(s):
        """Fitted blouse to the waist with short bordered sleeves."""
        k = Kit('acc_choli'); T_ = s.torso; n, m = 48, 13; Z = np.linspace(1.03, 1.352, m + 1); A = [-90 + 360 * j / n for j in range(n)]
        cloth(k, [[T_(z, a, .009) for a in A] for z in Z], S3, lambda i, j: (j / n * 3, .2 + .7 * i / m), [[s.up(z)] * n for z in Z], True)
        k.bone = 'chest'; p0, p1 = T_(1.35, 0, .011).x, abs(T_(1.35, 90, .011).y); k.loft([(1.343, p0, p1, 0, -.004, 2.3), (1.357, p0, p1, 0, -.004, 2.3)], GO, 44, 2, cap=False)
        s.short(k, S3, .125, 1.)
        s.done(k)

    def short(s, k, st, ln, q, vb=.62, flare=1.):
        zsh = s.d['zsh']
        for x, sd in ((1, 'L'), (-1, 'R')):
            sx = s.d['sx'] * x; n = 28; Z = [zsh + .0525 * q, zsh + .049 * q, zsh + .039 * q, zsh + .022 * q, zsh, zsh - ln * .5, zsh - ln]; R = [.003, .019, .0355, .0475, .0515, .049 * (1 + (flare - 1) * .5), .047 * flare]; rows = []
            for i, (z, r) in enumerate(zip(Z, R)): rows.append([Vector((sx + x * .005 + r * q * cos(2 * pi * j / n), r * q * 1.06 * sin(2 * pi * j / n), z)) for j in range(n)])
            if x < 0: yoke(k, s.d, st, q * .97, 1.36, lambda i, j: (j / 24 * 1.2, .3 + .05 * i))
            c = {'arm.' + sd: 1.}; cloth(k, rows, st, lambda i, j: (j / n * 1.2, .01 + vb * (Z[i] - Z[-1]) / (Z[0] - Z[-1])), [[c] * n] * len(Z), True, flip=True)

    def jewel(s):
        """Dasara jewellery: long haara, a dabu waist belt and vanki armlets."""
        k = Kit('acc_jewel'); k.bone = 'chest'; T_ = s.torso
        for ln, r, st, cnt in ((.105, .0056, GO, 30), (.165, .0066, GO, 38)):
            for i in range(cnt + 1):
                u = i / cnt * 2 - 1; z = 1.362 - ln * (1 - abs(u) ** 2.2); k.sph(r, T_(z, -90 + u * 46 * (1 - .1 * (1 - abs(u))), .036), st if i % 3 else SH2, 8)
        p = T_(1.188, -90, .04); k.lathe([(0, 0), (.018, 0), (.021, .004), (.014, .009), (0, .01)], p, GO, 18, (90, 0, 0)); k.sph(.007, (p.x, p.y - .01, p.z), SH2, 10)
        for i in range(5): k.sph(.0042, (p.x + (i - 2) * .008, p.y - .003, p.z - .024 + abs(i - 2) * .003), WH, 8)
        r = s.r; k.bone = 'hips'; k.loft([(.992, r['rx'] * .95 + .022, r['ry'] * .95 + .024, 0, .002, 2.1), (1.022, r['rx'] * .92 + .022, r['ry'] * .92 + .024, 0, .002, 2.1)], GO, 48, 2, cap=False)
        for i in range(30): a = 2 * pi * i / 30; k.sph(.0062, ((r['rx'] * .94 + .025) * cos(a), (r['ry'] * .94 + .027) * sin(a) + .002, 1.007), SH2 if i % 2 else WH, 8)
        y = -(r['ry'] * .94 + .03); k.lathe([(0, 0), (.026, 0), (.03, .005), (.02, .012), (0, .013)], (0, y + .006, 1.007), GO, 20, (90, 0, 0)); k.sph(.009, (0, y - .007, 1.007), SH2, 12)
        for x, sd in ((1, 'L'), (-1, 'R')):
            k.bone = 'arm.' + sd; sx = s.d['sx'] * x; z = s.d['zsh'] - .15; k.torus(.043, .0045, (sx, 0, z), GO, 26, 6, s=(1, 1.08, 1)); k.torus(.043, .0036, (sx, 0, z - .012), GO, 26, 6, s=(1, 1.08, 1)); k.sph(.009, (sx + x * .043, 0, z - .006), SH2, 10)
        s.done(k)

    # ------------------------------------------------------------------ him
    def upper(s, k, st, z0, o, uv=None, n=56, gap=None, off=None, hip=.02):
        """Coat or kurta: follows the body to the waist, hangs from the skirt ring below it. gap(z) = half opening at the front, in degrees."""
        T_ = s.torso; top = 1.4 if s.f else 1.447; m = 32 if z0 < .8 else 20; stiff = z0 > .8; Z = [z0 + (top - z0) * i / m for i in range(m + 1)]; rows, wt = [], []
        for z in Z:
            g = gap(z) if gap else 0; row, w = [], []
            for j in range(n + 1):
                a = -90 + g + (360 - 2 * g) * j / n; ar = rad(a) % (2 * pi); q = o + (off(ar, z) if off else 0.)
                if z > 1.09: p = T_(z, a, q)
                else: h = smooth((1.09 - z) / .2); p = T_(max(z, .9), a, q).lerp(s.base(ar, z, q + hip + .05 * (.93 - min(z, .93))), h); p.z = z
                row.append(p); w.append(s.up(z) if z > .96 or stiff else sway(s.d, ar, z))
            rows.append(row); wt.append(w)
        cloth(k, rows, st, uv and (lambda i, j: uv(j / n, i / m)), wt); return rows

    def neckband(s, k, st, o, h=.018, z=1.44):
        k.bone = 'chest'; T_ = s.torso; p = T_(z, 0, o); q = T_(z, 90, o); k.loft([(z, abs(p.x), abs(q.y), 0, 0, 2.6), (z + h, abs(p.x) * .97, abs(q.y) * .97, 0, 0, 2.6)], st, 40, 2, cap=False)

    def kupya(s):
        """Kodava kupya: collarless black wrap to the knee, open in a V over the white shirt, short loose sleeves."""
        k = Kit('acc_kupya'); gap = lambda z: 33 * smooth((z - 1.06) / .4) ** .75
        wav = lambda a, z: .004 * sin(a * 8) * max(0, .95 - z) / .4
        r = s.upper(k, CL, .485, .027, gap=gap, off=wav)
        # the right side laps over the left, all the way down
        T_ = s.torso; rows, wt = [], []
        for i in range(17):
            z = 1.1 - .612 * i / 16; row, w = [], []
            for j in range(9):
                a = -90 - 4 + 42 * j / 8; ar = rad(a) % (2 * pi); q = .034 + .004 * sin(j); p = T_(z, a, q) if z > 1.09 else T_(max(z, .9), a, q).lerp(s.base(ar, z, q + .02 + .05 * (.93 - min(z, .93))), smooth((1.09 - z) / .2)); p.z = z; row.append(p); w.append(s.up(z) if z > .96 else sway(s.d, ar, z))
            rows.append(row); wt.append(w)
        cloth(k, rows, CL, None, wt, flip=True)
        for e in (0, -1): k.ribbon([(q[e] + Vector((0, -.002, 0)), (.8, 0, .3 if e else -.3)) for q in r[-17:]], .016, CL, thick=.006, nw=1, bones=lambda t: s.up(1.05 + .37 * t))
        k.bone = 'chest'; p, q = T_(1.445, 0, .029), T_(1.445, 90, .029); v = [(abs(p.x) * cos(rad(a)), abs(q.y) * sin(rad(a)), 1.447) for a in np.linspace(-90 + 33, 270 - 33, 21)]; k.tube(v, .007, CL, 7)
        s.sleeve(k, CL, .17, 1.32); s.done(k)

    def sleeve(s, k, st, ln, q, trim=None):
        zsh = s.d['zsh']
        for x, sd in ((1, 'L'), (-1, 'R')):
            sx = s.d['sx'] * x; n = 28; Z = [zsh + .0545 * q, zsh + .051 * q, zsh + .0405 * q, zsh + .023 * q, zsh, zsh - ln * .6, zsh - ln]; R = [.003, .0195, .037, .0495, .0545, .056, .059]; rows = [[Vector((sx + x * .006 + r * q * cos(2 * pi * j / n), r * q * 1.05 * sin(2 * pi * j / n), z)) for j in range(n)] for z, r in zip(Z, R)]
            cloth(k, rows, st, None, [[{'arm.' + sd: 1.}] * n] * 7, True, flip=True)
            if x < 0: yoke(k, s.d, st, q)
            if trim: k.bone = 'arm.' + sd; k.loft([(zsh - ln - .002, .061 * q, .064 * q, sx + x * .006, 0, 2), (zsh - ln + .014, .061 * q, .064 * q, sx + x * .006, 0, 2)], trim, 28, 2, cap=False)

    def chele(s, name='acc_chele', wd=.105, ends=2):
        """Broad brocade sash, wound twice and knotted, with long tasselled ends in front."""
        k = Kit(name); n = 56; T_ = s.torso; zc = 1.02
        for lay, (dz, o) in enumerate(((0, .05), (.014, .056))):
            rows = [[T_(zc + dz + wd * (i / 5 - .5) * (1 - .16 * lay), 360 * j / n, o + .0035 * sin(i / 5 * 3 * pi) + .003 * sin(rad(360 * j / n * 3) + lay)) for j in range(n)] for i in range(6)]
            cloth(k, rows, S2, lambda i, j: (j / n * 3.2, .01 + .98 * i / 5), [[s.up(max(1.0, q.z)) for q in r] for r in rows], True)
        k.bone = 'spine'; kp = T_(zc, -66, .075); k.loft([(-.036, .012, .014, 0, 0, 2), (-.02, .03, .022, 0, 0, 2.2), (.02, .03, .022, 0, 0, 2.2), (.036, .012, .014, 0, 0, 2)], S2, 16, 3, T(*kp) @ R(0, 90, 24), uvs=True)
        for e in range(ends):
            rows, wt = [], []; N = 14; ln = (.46, .36)[e]
            for i in range(N + 1):
                t = i / N; z = zc - .01 - ln * t; a = -66 + (10 if e else -6) + (8 if e else -5) * t; w_ = .05 + .03 * t; c = T_(max(z, .9), a, .066).lerp(s.base(rad(a), z, .07 + .06 * (.93 - min(z, .93))), smooth((1.0 - z) / .1)); sd = Vector((-sin(rad(a)), cos(rad(a)), 0)); ot = Vector((cos(rad(a)), sin(rad(a)), 0))
                rows.append([Vector((*(c + sd * w_ * (j / 8 - .5) + ot * (.006 * sin(j / 8 * 3 * pi) + .008 * e)).to_2d(), z)) for j in range(9)]); wt.append([s.up(z) if z > .96 else sway(s.d, rad(a) % (2 * pi), z)] * 9)
            cloth(k, rows, S2, lambda i, j: (i / N * ln * 3, .01 + .98 * j / 8), wt)
            for j in range(9): p = rows[-1][j]; k.commit(*drop((p.x, p.y, p.z - .02), .0055, .042), GO, weights=[wt[-1][0]] * 13)
        s.done(k)

    def peta(s, name, kalgi=False):
        """The Mysuru peta, after the 2017 India Post stamp and real ones: white silk with a broad gold stripe, wound in two sets of loops tilted
        left and right. They cross over the forehead, leave an upside-down V below, come down to the ears, and swell out above them."""
        k = Kit(name); k.bone = 'head'; H = s.d['head']; n = 72; cy = .012
        P = np.array([(H - .04, .1, .112), (H + .0, .118, .126), (H + .03, .136, .138), (H + .07, .156, .15), (H + .105, .166, .157), (H + .14, .158, .15), (H + .168, .132, .128), (H + .188, .09, .09), (H + .198, .04, .042), (H + .2, .002, .002)])
        rad_ = lambda z: (np.interp(z, P[:, 0], P[:, 1]), np.interp(z, P[:, 0], P[:, 2]))
        k.loft([(z, x * .985, y * .985, 0, cy, 2.1) for z, x, y in P[3:]], S3, 48, 3, uvs=False)   # the crown under the folds
        L = 4; tilt = .054; one = [[{'head': 1.}] * n]
        def band(sg, z0, wd, off, m0, m1, v0, v1, kt):   # one tilted loop between two heights of its own width
            rows = []
            for e in range(5):
                v = m0 + (m1 - m0) * e / 4; row = []
                for j in range(n):
                    a = 2 * pi * j / n; front = max(0, -sin(a)); z = z0 + sg * kt * cos(a) - .016 * (1 - front) * (1 - min(1, (z0 - H) / .12)) + wd * v; z = min(H + .1985, z); rx, ry = rad_(z); o = off + .0075 * sin(pi * v) ** .8 + .0035 * (1 - v)
                    row.append(Vector(((rx + o) * cos(a), cy + (ry + o) * sin(a), z)))
                rows.append(row)
            cloth(k, rows, S3, lambda q, j: (j / n * 6, v0 + (v1 - v0) * q / 4), one * 5, True)
        for i in reversed(range(L)):
            t = i / (L - 1); z0 = H + .052 + .037 * i; wd = .053 - .006 * t; kt = tilt * (1 - .6 * t)
            for sg, up in ((-1, 0), (1, .0055)):   # the loop that goes up to the runner's left lies on top
                off = .006 + up + .0035 * (1 - t)
                g0, g1 = (.42, .68) if i == 0 else (.66, .84); band(sg, z0, wd, off, .0, g0 + .03, .46, .54, kt); band(sg, z0, wd, off + .0008, g0, g1, .005, .29, kt); band(sg, z0, wd, off, g1 - .03, 1., .46, .5, kt)   # the sheet of weaves reads from the top: gold first, plain silk in the middle
        # a rolled hem closes the lower edge, following whichever loop hangs lower
        k.tube([Vector(((rad_(z)[0] + .008) * cos(a), cy + (rad_(z)[1] + .008) * sin(a), z)) for a in np.linspace(0, 2 * pi, n + 1) for z in [H + .052 - tilt * abs(cos(a)) - .016 * (1 - max(0, -sin(a))) * (1 - .052 / .12) + .001]], .0055, TP, 7)
        # tucked inside, so that no gap shows the head
        rows = []
        for e in range(3):
            row = []
            for j in range(n):
                a = 2 * pi * j / n; z = H + .052 - tilt * abs(cos(a)) - .016 * (1 - max(0, -sin(a))) * (1 - .052 / .12) + .02 * e; rx, ry = rad_(z); q = -.004 + .004 * e; row.append(Vector(((rx + q) * cos(a), cy + (ry + q) * sin(a), z)))
            rows.append(row)
        cloth(k, rows, S3, lambda q, j: (j / n * 6, .46 + .04 * q), one * 3, True)
        if kalgi:   # jewelled crest with an egret plume, above the crossing
            y = cy - .176; k.lathe([(0, 0), (.025, 0), (.029, .006), (.019, .013), (0, .015)], (0, y + .004, H + .096), GO, 20, (84, 0, 0)); k.sph(.011, (0, y - .012, H + .098), SH2, 12)
            for i in range(8): a = 2 * pi * i / 8; k.sph(.0042, (.022 * cos(a), y - .008, H + .097 + .022 * sin(a)), WH, 8)
            for i in range(7): a = (i - 3) * 9; k.loft([(0, .0025, .002, 0, 0, 2), (.05, .008, .003, 0, .004, 2), (.1 - abs(i - 3) * .008, .006, .002, 0, .014, 2), (.12 - abs(i - 3) * .008, .001, .001, 0, .022, 2)], WH, 8, 3, T(0, y + .012, H + .122) @ R(-6, a, 0))
        s.done(k)

    def turban(s, name, zari=True, kalgi=False, flat=False):
        """Mysuru peta: cloth laid in overlapping slanting folds that cross at the front, broad over the ears, with the zari edge showing. flat = the Kodava mande tuni."""
        if not flat: s.peta(name, kalgi); return
        k = Kit(name); k.bone = 'head'; H = s.d['head']; n = 64; cy = .012
        prof = [(H + .02, .112, .124), (H + .035, .137, .147), (H + .07, .152, .16), (H + .11, .146, .153), (H + .145, .118, .126), (H + .166, .07, .078), (H + .172, .002, .002)]
        if flat: prof = [(H + .02, .112, .124), (H + .034, .131, .142), (H + .062, .14, .15), (H + .098, .138, .148), (H + .122, .124, .134), (H + .13, .08, .09), (H + .131, .002, .002)]
        k.loft([(z, x, y, 0, cy, 2.05) for z, x, y in prof], S3, 48, 3, uvs=False)
        P = np.array(prof); rad_ = lambda z: (np.interp(z, P[:, 0], P[:, 1]), np.interp(z, P[:, 0], P[:, 2])); L = 7 if not flat else 6
        for i in range(L):
            t = i / (L - 1); sg = 1 if i % 2 else -1; zc = H + (.036 + (.088 if not flat else .062) * t); amp = (.021 if not flat else .007) * (1 - .35 * t); wd = .05 if not flat else .034; rows = []
            for e in range(5):
                v = e / 4; row = []
                for j in range(n):
                    a = 2 * pi * j / n; z = zc + sg * amp * cos(a) + (.012 * max(0, -sin(a)) if not flat else 0) + wd * (v - .3); rx, ry = rad_(max(H + .021, min(prof[-2][0], z))); o = .011 * (1 - v) ** .7 + .0025 + .006 * sin(v * pi) - .002 * t; row.append(Vector(((rx + o) * cos(a), cy + (ry + o) * sin(a), z)))
                rows.append(row)
            cloth(k, rows, S3, lambda q, j: (j / n * 3.4, (.004 + .96 * q / 4) if not flat else .3 + .3 * q / 4), [[{'head': 1.}] * n] * 5, True)
        if not flat:   # the broad band that crosses the front
            rows = []
            for e in range(5):
                v = e / 4; rows.append([])
                for j in range(n):
                    a = 2 * pi * j / n; z = H + .062 + .03 * cos(a) + .05 * (v - .5); rx, ry = rad_(z); rows[-1].append(Vector(((rx + .0125 + .005 * sin(v * pi)) * cos(a), cy + (ry + .0125 + .005 * sin(v * pi)) * sin(a), z)))
            cloth(k, rows, S3, lambda q, j: (j / n * 3.4, .02 + .25 * q / 4), [[{'head': 1.}] * n] * 5, True)
        else: k.ribbon([(Vector((.03 + .02 * t, .15 + .015 * t, H + .06 - .13 * t)), (1, .1, 0)) for t in np.linspace(0, 1, 7)], [.035 + .025 * t for t in np.linspace(0, 1, 7)], S3, thick=.006, urep=2, nw=4, sag=.004)
        if kalgi:   # jewelled crest with an egret plume
            y = cy - .186; k.lathe([(0, 0), (.025, 0), (.029, .006), (.019, .013), (0, .015)], (0, y + .008, H + .074), GO, 20, (82, 0, 0)); k.sph(.011, (0, y - .008, H + .076), SH2, 12)
            for i in range(8): a = 2 * pi * i / 8; k.sph(.0042, (.022 * cos(a), y - .004, H + .075 + .022 * sin(a)), WH, 8)
            for i in range(7): a = (i - 3) * 9; k.loft([(0, .0025, .002, 0, 0, 2), (.05, .008, .003, 0, .004, 2), (.1 - abs(i - 3) * .008, .006, .002, 0, .014, 2), (.12 - abs(i - 3) * .008, .001, .001, 0, .022, 2)], WH, 8, 3, T(0, y + .02, H + .1) @ R(-6, a, 0))
        s.done(k)

    def shalya(s, name='acc_shalya'):
        """Folded shalya on the left shoulder, pressed flat, down to the waist in front and behind."""
        k = Kit(name); d = s.d; n = 10; wd = .125; x0 = d['sx'] * .66; rows, wt = [], []; T_ = s.torso
        for i in range(14):   # front, from the waist up
            t = i / 13; z = .99 + .42 * t; c = T_(max(z, 1.0), -57 + 3 * t, .058); row = [Vector((x0 + (j / n - .5) * wd, 0, z)) for j in range(n + 1)]
            for p in row:
                a = -math.degrees(math.acos(max(-1, min(1, p.x / .235)))); q = T_(z, a, .05); p.y = min(c.y + .012, q.y) - .004
            rows.append(row); wt.append([s.up(max(z, 1.02))] * (n + 1))
        for y, z in ((-.05, d['zsh'] + .066), (0, d['zsh'] + .08), (.05, d['zsh'] + .066)): rows.append([Vector((x0 + (j / n - .5) * wd, y, z - .016 * (abs(j / n - .5) * 2) ** 2.5)) for j in range(n + 1)]); wt.append([{'chest': 1.}] * (n + 1))
        tp = d['tail']; B = [f'tail{i}' for i in range(1, 5)]
        for i in range(17):
            t = i / 16; q = t * 4; ii = min(3, int(q)); c = tp[ii].lerp(tp[ii + 1], q - ii); ch = max(0., q - .5); a = int(ch); g = smooth(ch - a); w = {B[min(3, a)]: 1 - g}; b2 = B[min(3, a + 1)]; w[b2] = w.get(b2, 0) + g
            rows.append([Vector((x0 + (j / n - .5) * wd, c.y + .014 + .003 * sin(j / n * 4 * pi), c.z + .012)) for j in range(n + 1)]); wt.append([w] * (n + 1))
        dist = [0.]
        for i in range(1, len(rows)): dist.append(dist[-1] + (rows[i][5] - rows[i - 1][5]).length)
        cloth(k, rows, S2, lambda i, j: (dist[i] * 2, .008 + .984 * j / n), wt); s.done(k)

    def lungi(s):
        """Checked lungi, folded up to the knee: a doubled layer in front, tucked in at the waist."""
        k = Kit('acc_lungi'); F = rad(270); near = lambda a, w: smooth(1 - abs(a - F) / rad(w)); ir = lambda a, t: (.006 * sin(a * 3 + 1.1) + .0035 * sin(a * 8 + t * 4)) * t
        s.tube(k, SI, 1.0, lambda a: .49 + .035 * near(a, 60), lambda a, t: .002 + ir(a, t), lambda a, t: (a / (2 * pi) * 1.9, .02 + .5 * t_inv(t)), 96, 14)
        s.tube(k, SI, 1.03, lambda a: .565 + .085 * near(a, 95) + .02 * sin(a + .6), lambda a, t: .01 + .008 * t + ir(a + .7, t) + .007 * near(a, 55) * sin((a - F) * 16 / (1 + 1.2 * t)) * (1 - .5 * t), lambda a, t: (a / (2 * pi) * 1.9 + .3, .98 - .46 * t_inv(t)), 120, 14)
        rows, wt = [], []   # the corner that hangs from the tuck
        for i in range(11):
            z = 1.02 - .3 * i / 10; hw = .03 + .035 * i / 10; row = [s.base(F + rad(10), z, .03 + .03 * i / 10 + .007 * fold(j / 10 * 2.5)) + Vector((hw * (j / 5 - 1), 0, .05 * (j / 10) * i / 10)) for j in range(11)]; rows.append(row); wt.append([(s.up(z) if z > .96 else sway(s.d, rad(280), z))] * 11)
        cloth(k, rows, SI, lambda i, j: (j / 10 * .3, .02 + .4 * (1 - i / 10)), wt, flip=True)
        k.bone = 'hips'; kp = s.base(F + rad(10), 1.012, .03); k.sph(.022, kp, SI, 14, (1.5, .8, 1)); r = s.r
        k.loft([(1.0, r['rx'] * .9 + .016, r['ry'] * .9 + .016, 0, .004, 2.2), (1.018, r['rx'] * .89 + .022, r['ry'] * .89 + .022, 0, .004, 2.2), (1.036, r['rx'] * .87 + .012, r['ry'] * .87 + .012, 0, .004, 2.2)], SI, 48, 3, cap=False, uvs=True, urep=1.9, vrep=.1); s.done(k)

    def muttale(s):
        """Muttale, the coastal farmer's cap folded from an areca palm sheath."""
        k = Kit('acc_muttale'); k.bone = 'head'; H = s.d['head']
        k.loft([(H + .03, .121, .134, 0, .008, 2.1), (H + .08, .118, .131, 0, .01, 2.1), (H + .13, .098, .115, 0, .012, 2.1), (H + .175, .055, .085, 0, .014, 2.2), (H + .19, .012, .05, 0, .014, 2.4)], S3, 40, 4, uvs=True); k.luv = [(u, .5) for u, _ in k.luv]
        k.loft([(H + .026, .125, .138, 0, .008, 2.1), (H + .052, .126, .139, 0, .008, 2.1)], GO, 40, 2, cap=False); k.tube([(0, -.128, H + .05), (0, -.1, H + .13), (0, -.04, H + .188), (0, .06, H + .188), (0, .125, H + .12), (0, .145, H + .05)], .0035, GO, 6); s.done(k)

    def jubba(s):
        """Long collarless jubba with an embroidered placket and cuffs, slit at the sides."""
        k = Kit('acc_jubba'); T_ = s.torso; s.upper(k, TP, .56, .018, hip=.05, off=lambda a, z: .005 * sin(a * 7 + 1) * max(0, .95 - z) / .3 + .004 * sin(z * 34 + a * 2) * smooth((1.12 - z) / .1) * .5); s.neckband(k, S2, .02)
        rows = [[T_(z, -90 + 15 * (j / 6 * 2 - 1), .0205) for j in range(7)] for z in np.linspace(1.12, 1.437, 12)]; cloth(k, rows, S2, lambda i, j: (i / 11 * .62, .16 + .68 * j / 6), [[s.up(r[0].z)] * 7 for r in rows])
        for z in np.linspace(1.17, 1.41, 5): k.bone = 'chest'; k.sph(.0052, T_(z, -90, .0245), GO, 8)
        for x, sd in ((1, 'L'), (-1, 'R')):   # embroidered cuffs
            sx = s.d['sx'] * x; zw = s.d['zwr']; n = 26; rows = [[Vector((sx + r * cos(2 * pi * j / n), r * 1.09 * sin(2 * pi * j / n), z)) for j in range(n)] for z, r in ((zw + .06, .0515), (zw + .09, .0525), (zw + .125, .0545))]; cloth(k, rows, S2, lambda i, j: (j / n * .8, .1 + .3 * i / 2), [[{'fore.' + sd: 1.}] * n] * 3, True)
        s.done(k)

    def achkan(s):
        """Durbar coat: closed collar, zari woven through, gold buttons, to the knee."""
        k = Kit('acc_achkan'); T_ = s.torso; s.upper(k, SI, .53, .026, uv=lambda u, v: (u * 3.6, .05 + 1.6 * v), off=lambda a, z: .004 * sin(a * 8) * max(0, .95 - z) / .4); s.neckband(k, SI, .028, .032, 1.436); s.neckband(k, GO, .029, .005, 1.466)
        k.ribbon([(T_(z, -88, .031), (1, 0, 0)) for z in np.linspace(1.08, 1.445, 12)], .014, GO, thick=.004, nw=1, bones=lambda t: s.up(1.08 + .365 * t))
        k.bone = 'chest'
        for z in np.linspace(1.15, 1.4, 7): k.sph(.0072, T_(z, -91, .033), GO, 10)
        rows = [[s.base(rad(270 + 3), z, .052 + .05 * (.93 - z)) + Vector((dx, 0, 0)) for dx in (-.007, .007)] for z in np.linspace(.95, .533, 9)]; cloth(k, rows, GO, None, [[sway(s.d, rad(273), r[0].z)] * 2 for r in rows], flip=True)
        s.done(k)

    def pearls(s):
        k = Kit('acc_pearls'); k.bone = 'chest'
        for ln, r, cnt in ((.12, .0072, 26), (.17, .0076, 32), (.225, .008, 38)):
            for i in range(cnt + 1): u = i / cnt * 2 - 1; z = 1.405 - ln * (1 - abs(u) ** 2.2); k.sph(r, s.torso(z, -90 + u * 44, .046), WH, 9)
        p = s.torso(1.165, -90, .052); k.lathe([(0, 0), (.02, 0), (.024, .005), (.016, .011), (0, .012)], p, GO, 20, (90, 0, 0)); k.sph(.009, (p.x, p.y - .011, p.z), SH2, 12); s.done(k)

    # ------------------------------------------------------------------ today's clothes
    def rib(s, k, st, z0, z1, o, n=60, puff=0., hip=.02):
        """Ribbed knit band round the body."""
        T_ = s.torso; rows = []
        for i in range(4):
            z = z0 + (z1 - z0) * i / 3; h = smooth((1.09 - z) / .2); rows.append([(lambda a, q: (T_(max(z, .9), a, q).lerp(s.base(rad(a) % (2 * pi), z, q + hip), h)))(360 * j / (n * 2), o + (.0022 if j % 2 else 0) + puff * sin(i / 3 * pi)) for j in range(n * 2)])
            for p in rows[-1]: p.z = z
        cloth(k, rows, st, None, [[s.up(z0)] * (n * 2)] * 4, True)

    def cuffs(s, k, st, q=1.):
        for x, sd in ((1, 'L'), (-1, 'R')):
            sx = s.d['sx'] * x; zw = s.d['zwr']; n = 40; r = (.0375 if s.f else .046) * q; k_ = [[Vector((sx + (r + (.0016 if j % 2 else 0)) * cos(2 * pi * j / n), (r * 1.1 + (.0016 if j % 2 else 0)) * sin(2 * pi * j / n), z)) for j in range(n)] for z in (zw + .042, zw + .06, zw + .085)]; cloth(k, k_, st, None, [[{'fore.' + sd: 1.}] * n] * 3, True)

    def hoodie(s):
        """Zip hoodie: ribbed hem and cuffs, half-open zip, kangaroo pockets, soft hood and cords."""
        f = s.f; k = Kit('acc_hoodie'); T_ = s.torso; top = 1.4 if f else 1.447; zz = 1.2 if f else 1.23; o = .024
        gap = lambda z: 20 * smooth((z - zz) / (top - zz)) ** .8 + .6
        r = s.upper(k, CL, .925, o, gap=gap, off=lambda a, z: .004 * sin(a * 6 + z * 30) + .005 * smooth((1.05 - z) / .1)); s.rib(k, S3, .872, .928, o + .001)
        for e, sg in ((0, 1), (-1, -1)): k.ribbon([(q[e] + Vector((sg * .003, -.003, 0)), (1, 0, 0)) for q in r], .011, GO, thick=.003, nw=1, bones=lambda t: s.up(.925 + (top - .925) * t))
        k.bone = 'chest'; p = T_(zz, -90, o + .008); k.box((.01, .005, .02), p, GO, b=.002); s.cuffs(k, S3)
        for x in (1, -1):   # slanting pockets
            rows = [[T_(z, -90 + x * (14 + 40 * v - 14 * u * (v > .5)), o + .0075 + .004 * sin(v * pi)) for v in np.linspace(0, 1, 7)] for u, z in zip(np.linspace(0, 1, 5), np.linspace(.965, 1.085, 5))]; cloth(k, rows, CL, None, [[s.up(q[0].z)] * 7 for q in rows], flip=x < 0)
            k.tube([T_(1.085 - .12 * t, -90 + x * (54 - 14 * (1 - t)), o + .012) for t in np.linspace(0, 1, 5)], .0028, GO, 5)
            a = -90 + x * 17; k.bone = 'chest'; pts = [T_(top - .02 - .035 * i, a + x * 1.2 * sin(i), o + .012) for i in range(5)]; k.tube(pts, .0032, WH, 6); k.sph(.0052, pts[-1], GO, 8)
        # hood lying on the back
        zc = top - .004; R = .068 if f else .083; rows = []
        for i in range(9):
            t = i / 8; rows.append([])
            for j in range(33):
                a = rad(-62 + 304 * j / 32); bk = smooth((sin(a) + .25) / 1.1); w = .016 + .03 * bk; ph = t * 1.5 * pi - .35 * pi; rr = R + w * (1 + cos(ph)) * .9; z = zc + .012 + w * .8 * sin(ph) - .035 * bk * (1 - cos(ph - .6)) * .7; rows[-1].append(Vector((rr * cos(a), .006 + rr * .92 * sin(a) + .012 * bk, z)))
        cloth(k, rows, CL, None, [[{'chest': 1.}] * 33] * 9, flip=True); s.done(k)

    def bomber(s):
        """Short padded bomber: ribbed collar, cuffs and hem, zip, lit piping down the sleeves."""
        f = s.f; k = Kit('acc_bomber'); T_ = s.torso; top = 1.4 if f else 1.447; o = .027
        gap = lambda z: 9 * smooth((z - 1.12) / .26) + .5
        r = s.upper(k, CL, .985, o, gap=gap, off=lambda a, z: .007 * abs(sin(z * 38)) + .008 * smooth((1.08 - z) / .08)); s.rib(k, S3, .93, .99, o - .002, hip=.012); s.cuffs(k, S3, 1.02)
        for e, sg in ((0, 1), (-1, -1)): k.ribbon([(q[e] + Vector((sg * .003, -.004, 0)), (1, 0, 0)) for q in r], .013, GO, thick=.003, nw=1, bones=lambda t: s.up(.985 + (top - .985) * t))
        R = .062 if f else .078; n = 72; A = [rad(-78 + 336 * j / n) for j in range(n + 1)]; cloth(k, [[Vector(((R + q + (.0018 if j % 2 else 0)) * cos(a), .005 + (R + q) * .92 * sin(a), top - .006 + z)) for j, a in enumerate(A)] for q, z in ((.012, 0), (.013, .014), (.009, .03), (.0, .036))], S3, None, [[{'chest': 1.}] * (n + 1)] * 4, flip=False)
        k.bone = 'chest'
        rows = [[T_(z, -90 + q, o + .0085) for q in (26, 32, 38, 44)] for z in (1.25, 1.262)]; cloth(k, rows, GL, None, [[{'chest': 1.}] * 4] * 2)
        rows = [[T_(1.292 if f else 1.3, a, .0) for a in ()]]
        for z in ((1.15, 1.185) if f else (1.15, 1.19)): cloth(k, [[T_(z + dz, 45 + 90 * j / 16, o + .0095) for j in range(17)] for dz in (0, .011)], GL, None, [[{'chest': 1.}] * 17] * 2)
        q = 1. if f else 1.2
        for x, sd in ((1, 'L'), (-1, 'R')):
            sx = s.d['sx'] * x; ze = s.d['zel']; zs = s.d['zsh']; k.bone = 'arm.' + sd; k.tube([(sx + x * (.062 * q), .0, z) for z in np.linspace(zs - .01, ze + .035, 5)], .0036, GL, 6); k.bone = 'fore.' + sd; k.tube([(sx + x * .054 * q, 0, ze - .035), (sx + x * .05 * q, 0, s.d['zwr'] + .09)], .0036, GL, 6)
        s.done(k)

    def leg_at(s, x, z, a, o):
        """A point on the trouser leg, for pockets and seams."""
        kr = 1. if s.f else 1.08; Z = [.1, .2, .36, .5, .64, .79, .905]; rx = np.interp(z, Z, [.05, .051, .058, .057, .066, .0755, .066]) * kr + o; ry = np.interp(z, Z, [.058, .06, .07, .068, .077, .09, .084]) * kr + o; return Vector((s.d['hx'] * x + x * .003 + rx * cos(rad(a)), np.interp(z, [.1, .36, .5, .8, .9], [-.002, .009, -.004, .002, .004]) + ry * sin(rad(a)), z))

    def legw(s, sd, z):
        kn = smooth((.545 - z) / .12); h = smooth((z - .82) / .1) * .8; return {q: w for q, w in {'hips': h, 'thigh.' + sd: (1 - h) * (1 - kn), 'shin.' + sd: (1 - h) * kn}.items() if w > .004}

    def denim(s):
        """What makes trousers read as jeans: stitched side seams, back pockets and turn-ups."""
        k = Kit('acc_denim')
        for x, sd in ((1, 'L'), (-1, 'R')):
            out = 0 if x > 0 else 180; Z = np.linspace(.88, .15, 16)
            for da in (-5, 5): k.v0 = 0; cloth(k, [[s.leg_at(x, z, out + da + e, .002) for e in (-.7, .7)] for z in Z], WH, None, [[s.legw(sd, z)] * 2 for z in Z], flip=True)
            c = 90 + x * 6; P = [[s.leg_at(x, z, c + x * -w * hw, .006) for hw in np.linspace(-1, 1, 6)] for z, w in ((.875, 27), (.83, 27), (.8, 25), (.782, 9))]; cloth(k, P, LO, None, [[s.legw(sd, q[0].z)] * 6 for q in P], flip=x > 0)
            for i in (0, -1): k.bone = 'hips'; cloth(k, [[q[i] + Vector((0, .0015, 0)), q[i] + Vector((.003, .0015, 0))] for q in P[:3]], GO, None, [[s.legw(sd, q[0].z)] * 2 for q in P[:3]])
            k.bone = 'shin.' + sd; hx = s.d['hx'] * x + x * .003; kr = 1. if s.f else 1.08; k.loft([(.108, .054 * kr, .062 * kr, hx, -.002, 2.2), (.112, .058 * kr, .066 * kr, hx, -.002, 2.2), (.15, .058 * kr, .066 * kr, hx, -.002, 2.2), (.155, .053 * kr, .061 * kr, hx, -.002, 2.2)], S3, 28, 2, cap=False)
        s.done(k)

    def cargo(s):
        """Cargo joggers: thigh pockets with flaps, straps, gathered ankles."""
        k = Kit('acc_cargo')
        for x, sd in ((1, 'L'), (-1, 'R')):
            out = 0 if x > 0 else 180
            for (z0, z1, w, o) in ((.60, .735, 44, .016), (.715, .752, 47, .021)):
                Z = [z0, z0 + .006, (z0 + z1) / 2, z1 - .006, z1]; O = [.002, o, o, o, .002]; P = [[s.leg_at(x, z, out + a, oo if abs(a) < w else .002) for a in np.linspace(-w - 3, w + 3, 9)] for z, oo in zip(Z, O)]; cloth(k, P, LO, None, [[s.legw(sd, q[0].z)] * 9 for q in P])
            k.bone = 'thigh.' + sd; k.sph(.0065, s.leg_at(x, .728, out, .023), GO, 8); P = [[s.leg_at(x, z, out + a, .004) for a in np.linspace(0, 360, 25)[:-1]] for z in (.575, .59)]; cloth(k, P, DK, None, [[s.legw(sd, .58)] * 24] * 2, True)
            P = [[s.leg_at(x, z, a, .003 + (.0016 if j % 2 else 0)) for j, a in enumerate(np.linspace(0, 360, 49)[:-1])] for z in (.105, .13, .165)]; cloth(k, P, S3, None, [[{'shin.' + sd: 1.}] * 48] * 3, True)
            for z in (.4, .3): P = [[s.leg_at(x, z + dz, out + a, .003) for a in np.linspace(-60, 60, 9)] for dz in (0, .008)]; cloth(k, P, GL, None, [[s.legw(sd, z)] * 9] * 2)
        s.done(k)

    def rain(s):
        """Hooded raincoat to the knee with a storm flap, snaps and flap pockets."""
        f = s.f; k = Kit('acc_rain'); T_ = s.torso; top = 1.4 if f else 1.447; H = s.d['head']; o = .03
        s.upper(k, CL, .5, o, hip=.03, off=lambda a, z: .006 * sin(a * 6 + .4) * max(0, .98 - z) / .4 + .026 * smooth((sin(a) - .55) / .35) * smooth((z - 1.02) / .12) * smooth((1.42 - z) / .06))
        flap = lambda z, a: (T_(max(z, .9), a, o + .007).lerp(s.base(rad(a) % (2 * pi), z, o + .007 + .03 + .05 * (.93 - min(z, .93))), smooth((1.09 - z) / .2)))
        rows, wt = [], []
        for z in np.linspace(.503, top - .02, 26):
            row = [flap(z, a) for a in (-97, -94, -90, -86, -83)]
            for q in row: q.z = z
            rows.append(row); wt.append([s.up(z) if z > .96 else sway(s.d, rad(270), z)] * 5)
        cloth(k, rows, CL, None, wt)
        for z in np.linspace(.62, top - .06, 6): v0 = len(k.v); k.sph(.008, flap(z, -90) + Vector((0, -.002, 0)) if z < 1.09 else T_(z, -90, o + .009), SH2, 10, (1, .6, 1)); k.vb[v0:] = [s.up(z) if z > .96 else sway(s.d, rad(270), z)] * (len(k.v) - v0)
        for x in (1, -1):
            for (z0, z1, e) in ((.80, .93, .004), (.905, .945, .01)):
                P = []
                for z in (z0, (z0 + z1) / 2, z1):
                    row = [s.base(rad(270 + x * a), z, o + .037 + e + .05 * (.93 - min(z, .93))) for a in np.linspace(24, 58, 7)]; P.append(row)
                cloth(k, P, CL, None, [[sway(s.d, rad(270 + x * 40) % (2 * pi), q[0].z)] * 7 for q in P], flip=x < 0)
        # the hood, up
        n = 30; rows = []
        for i in range(13):
            ph = rad(-26 + 116 * i / 12); row = []
            for j in range(n + 1):
                a = rad(-90 + 41 + 278 * j / n) if i < 10 else rad(-90 + 41 * (1 - (i - 9) / 3) ** .6 + (360 - 82 * (1 - (i - 9) / 3) ** .6) * j / n); c = cos(ph) ** .8; rx = (.139 if f else .146) * c; ry = (.146 if f else .152) * c; row.append(Vector((rx * cos(a), .014 + ry * sin(a) + .018 * max(0, sin(a)) * c, H + .012 + (.152 if f else .16) * sin(ph))))
            rows.append(row)
        cloth(k, rows, CL, None, [[{'head': 1.}] * (n + 1)] * 13)
        rim = [r[0] for r in rows[:10]] + [r[-1] for r in rows[:10]][::-1]; k.bone = 'head'; fr = rows[9][0]; fl = rows[9][-1]; arch = [fr.lerp(fl, t) + Vector((0, -.022 * sin(t * pi), .034 * sin(t * pi))) for t in np.linspace(0, 1, 9)]
        cloth(k, [arch, [p + Vector((0, .05, .012)) for p in arch], [Vector((p.x * .6, .03, H + .152 if f else H + .16)) for p in arch]], CL, None, [[{'head': 1.}] * 9] * 3, flip=True)
        k.tube([r[0] for r in rows[:10]] + arch[1:-1] + [r[-1] for r in rows[:10]][::-1], .0055, SH2, 7)
        n = 40; rows = []   # neck of the hood, down to the shoulders
        for z, rx, ry, yy in ((H - .028, .129, .138, .022), (H - .058, .1265, .136, .0275), (H - .085, .125, .135, .023), (H - .12, .117, .126, .018), (top + .022, .108, .108, .012), (top - .008, .113, .1, .008)): rows.append([Vector((rx * cos(rad(-90 + 44 + 272 * j / n)), yy + ry * sin(rad(-90 + 44 + 272 * j / n)), z)) for j in range(n + 1)])
        cloth(k, rows, CL, None, [[{'head': 1.}] * (n + 1), [{'head': 1.}] * (n + 1), [{'head': .85, 'chest': .15}] * (n + 1), [{'head': .5, 'chest': .5}] * (n + 1), [{'chest': 1.}] * (n + 1), [{'chest': 1.}] * (n + 1)], flip=True); s.cuffs(k, CL, 1.12); s.done(k)

    def gumboots(s):
        k = Kit('acc_gumboots'); q3 = 1. if s.f else 1.1
        for x, sd in ((1, 'L'), (-1, 'R')):
            hx = s.d['hx'] * x; k.bone = 'shin.' + sd; w = 1. if s.f else 1.1
            k.loft([(.085, .056 * w, .067 * w, hx, .003, 2.2), (.13, .058 * w, .068 * w, hx, .003, 2.2), (.2, .061 * w, .068 * w, hx, .006, 2.2), (.3, .069 * w, .078 * w, hx, .01, 2.2), (.36, .074 * w, .083 * w, hx, .012, 2.2)], SH2, 28, 3, cap=False); k.loft([(.35, .0755 * w, .0845 * w, hx, .012, 2.2), (.372, .077 * w, .086 * w, hx, .012, 2.2)], GO, 28, 2, cap=False)
            y2 = T(hx, 0, 0) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); toe = lambda t, sd=sd: {'toe.' + sd: 1.} if t > .74 else ({'foot.' + sd: 1.} if t < .6 else {'foot.' + sd: (.74 - t) / .14, 'toe.' + sd: (t - .6) / .14})
            k.loft([(-.094, .012, .014, 0, .05, 2.2), (-.09, .036 * q3, .04, 0, .058, 2.4), (-.045, .049 * q3, .06, 0, .068, 2.5), (.0, .051 * q3, .064, 0, .071, 2.4), (.045, .052 * q3, .05, 0, .06, 2.4), (.1, .057 * q3, .038, 0, .05, 2.5), (.15, .054 * q3, .032, 0, .045, 2.5), (.186, .035 * q3, .023, 0, .04, 2.3), (.197, .008, .008, 0, .036, 2)], SH2, 24, 4, y2, bones=toe)
            k.loft([(-.099, .02, .012, 0, .014, 3), (-.094, .04 * q3, .0155, 0, .016, 3.5), (-.045, .053 * q3, .017, 0, .016, 4), (.03, .054 * q3, .017, 0, .016, 4), (.1, .061 * q3, .016, 0, .016, 4), (.155, .057 * q3, .0155, 0, .0165, 3.6), (.194, .036 * q3, .013, 0, .02, 3), (.203, .012, .007, 0, .022, 2.4)], DK, 24, 3, y2, bones=toe)
        s.done(k)

    def uniform(s):
        """Metro crew details on the shirt: epaulettes, name plate, shoulder patch and a proper belt. The operators wear it open at the neck, with a dark cap."""
        f = s.f; k = Kit('acc_uniform'); T_ = s.torso; top = 1.396 if f else 1.446
        k.bone = 'chest'
        p = T_(1.285 if f else 1.3, -90 - (36 if f else 30), .024); k.box((.052, .005, .016), p, GO, (0, 0, -30 if f else -20), b=.002)
        q = 1. if f else 1.2
        for x, sd in ((1, 'L'), (-1, 'R')):
            sx = s.d['sx'] * x; zs = s.d['zsh']; k.bone = 'arm.' + sd; e = [[Vector((sx + x * (.004 + dx), dy, zs + (.0595 * q) * math.sqrt(max(.05, 1 - (dx / (.062 * q)) ** 2)))) for dy in (-.02, 0, .02)] for dx in np.linspace(-.03, .036, 6)]; cloth(k, e, S2, None, [[{'arm.' + sd: 1.}] * 3] * 6, flip=x < 0)
            for dx in (.012, .022): z = zs + .0595 * q * math.sqrt(1 - (dx / (.062 * q)) ** 2) + .002; s.box(k, (.005, .04, .003), (sx + x * (.004 + dx), 0, z), GO, b=.001)
            k.lathe([(0, 0), (.017, 0), (.0185, .003), (.0, .004)], (sx + x * .06 * q, 0, zs - .035), S2, 20, (0, 90 * x, 0)); k.torus(.013, .0018, (sx + x * (.06 * q + .004), 0, zs - .035), WH, 20, 5, (0, 90, 0))
        hw = .128 if f else .132; k.bone = 'hips'; k.loft([(.972, hw * 1.1, .114, 0, .004, 2.6), (1.004, hw * 1.05, .108, 0, .003, 2.6)], DK, 44, 2, cap=False); k.box((.042, .008, .03), (0, -.113, .988), GO, b=.004)
        for a in (-140, -115, -65, -40, 0, 60, 120, 180): c, e = cos(rad(a)), sin(rad(a)); k.box((.009, .005, .042), (hw * 1.09 * abs(c) ** .77 * (1 if c > 0 else -1), .004 + .113 * abs(e) ** .77 * (1 if e > 0 else -1), .988), LO, (0, 0, a + 90), b=.0015)
        s.done(k)

    def ushirt(s):
        """Pressed uniform shirt, tucked in, with a stiff collar and pocket flaps."""
        f = s.f; k = Kit('acc_ushirt'); T_ = s.torso; top = 1.396 if f else 1.446; s.upper(k, TP, .985, .015, hip=-.004, off=lambda a, z: .009 * smooth((1.1 - z) / .05) * smooth((z - .985) / .05) + .002 * sin(a * 9) * smooth((1.12 - z) / .08)); s.neckband(k, TP, .017, .016, top - .008)
        k.bone = 'chest'
        for x in (1, -1):
            k.ribbon([(T_(top + .008 - .052 * t, -90 + x * (4 + 21 * (1 - t)), .023), (x * .9, -.1, .45)) for t in np.linspace(0, 1, 5)], [.036, .038, .034, .02, .005], TP, thick=.005, nw=2)
            for z0, z1, e in ((1.215, 1.27, .004), (1.262, 1.28, .0075)): cloth(k, [[T_(z, -90 + x * a, .017 + e) for a in np.linspace(24, 50, 6)] for z in (z0, z1)], TP, None, [[{'chest': 1.}] * 6] * 2, flip=x < 0)
            k.sph(.0045, T_(1.266, -90 + x * 37, .027), GO, 8)
        k.ribbon([(T_(z, -90, .0195), (1, 0, 0)) for z in np.linspace(1.0, top - .012, 12)], .024, TP, thick=.004, nw=2, bones=lambda t: s.up(1.0 + (top - 1.01) * t))
        for z in np.linspace(1.05, top - .05, 6): k.sph(.0045, T_(z, -90, .023), WH, 8)
        s.done(k)

    def peak(s):
        """Peaked service cap."""
        k = Kit('acc_peak'); k.bone = 'head'; H = s.d['head']; q = 1. if s.f else 1.02
        k.loft([(H + .052, .113 * q, .124 * q, 0, .01, 2.1), (H + .092, .115 * q, .126 * q, 0, .01, 2.1)], DK, 44, 2, cap=False); k.loft([(H + .062, .1155 * q, .1265 * q, 0, .01, 2.1), (H + .08, .1165 * q, .1275 * q, 0, .01, 2.1)], S2, 44, 2, cap=False)
        k.loft([(H + .09, .114 * q, .125 * q, 0, .01, 2.1), (H + .112, .138 * q, .146 * q, 0, .004, 2.1), (H + .126, .142 * q, .15 * q, 0, .002, 2.1), (H + .14, .126 * q, .135 * q, 0, .006, 2.1), (H + .148, .06, .07, 0, .01, 2), (H + .149, .002, .002, 0, .01, 2)], CL, 48, 3); k.torus(.141 * q, .0032, (0, .002, H + .126), S2, 48, 6, s=(1, 1.055, 1))
        n = 21; A = np.linspace(rad(200), rad(340), n); inn = [Vector((.113 * q * cos(a), .01 + .124 * q * sin(a), H + .056)) for a in A]; ou = [p + Vector((.02 * cos(a), -.062 * (-sin(a)) ** 1.6, -.03 * (-sin(a)) ** 1.2)) for p, a in zip(inn, A)]; cloth(k, [inn, [p.lerp(o, .5) + Vector((0, 0, .006)) for p, o in zip(inn, ou)], ou], DK, None, [[{'head': 1.}] * n] * 3); k.tube(ou, .0026, GO, 6)
        k.lathe([(0, 0), (.017, 0), (.019, .004), (.012, .009), (0, .01)], (0, .01 - .1265 * q, H + .098), GO, 20, (82, 0, 0)); k.sph(.006, (0, -.004 - .1265 * q, H + .099), GL, 10); s.done(k)

    def jersey(s):
        """Team shirt printed all over: city name in front, number behind."""
        k = Kit('acc_jersey'); T_ = s.torso; s.upper(k, SI, .905, .017, uv=lambda u, v: (u, 1 - v), off=lambda a, z: .003 * sin(a * 7 + z * 20) * smooth((1.12 - z) / .15) + .034 * smooth((sin(a) - .5) / .4) * smooth((z - 1.05) / .12) * smooth((1.44 - z) / .05)); k.bone = 'chest'
        s.neckband(k, S2, .02, .022, 1.44); s.sleeve(k, S2, .165, 1.2)
        for x, sd in ((1, 'L'), (-1, 'R')):
            sx = s.d['sx'] * x; k.bone = 'arm.' + sd
            for dz in (.012, .026): k.torus(.0715, .0022, (sx + x * .006, 0, s.d['zsh'] - .165 + dz), GO, 30, 5, s=(1, 1.05, 1.6))
        s.done(k)

    def bat(s):
        """Cricket bat slung across the back."""
        k = Kit('acc_bat'); k.bone = 'chest'; M = T(-.142, .175, 1.24) @ R(0, -7, 0); s.box(k, (.082, .03, .44), (0, 0, -.12), S3, b=.012, seg=2, M=M); s.box(k, (.03, .018, .42), (0, .016, -.12), S3, b=.008, M=M); k.loft([(.09, .03, .014, 0, 0, 2.4), (.13, .015, .013, 0, 0, 2), (.36, .0145, .0135, 0, 0, 2), (.368, .012, .011, 0, 0, 2)], SH2, 16, 3, M)
        for z in np.linspace(.15, .34, 7): k.torus(.0152, .0022, M @ Vector((0, 0, z)), WH, 14, 5, (0, 28, 0))
        for z in (-.02, -.2): s.box(k, (.086, .034, .02), (0, 0, z), S2, b=.003, M=M)
        pts = [M @ Vector((.0, -.012, .07)), Vector((-.128, .085, 1.475)), Vector((-.125, .0, 1.482)), s.torso(1.4, -142, .034), s.torso(1.3, -152, .036), s.torso(1.18, -166, .036), s.torso(1.12, 172, .04), M @ Vector((-.02, -.014, -.2))]; k.tube(pts, .007, DK, 7); s.done(k)

    def petti(s):
        """Plain underskirt cloth on the legs in the saree's colour, so a lifted leg never shows as bare metal."""
        k = Kit('acc_petti'); d = s.d
        for x, sd in ((1, 'L'), (-1, 'R')):
            hx = d['hx'] * x; n = 22; Z = [.9, .85, .78, .7, .62, .56, .5, .44, .36, .27, .19, .115]; rows, wt = [], []
            for z in Z:
                r = np.interp(z, [.11, .2, .34, .5, .64, .78, .9], [.045, .05, .062, .056, .062, .074, .05]); rows.append([Vector((hx + r * cos(2 * pi * j / n), .003 + r * 1.14 * sin(2 * pi * j / n), z)) for j in range(n)]); kn = smooth((.545 - z) / .12); wt.append([{q: v for q, v in {'thigh.' + sd: 1 - kn, 'shin.' + sd: kn}.items() if v > .004}] * n)
            cloth(k, rows, LO, None, wt, True, flip=True)
        s.done(k)

    def all(s):
        if s.f: s.petti(); s.saree(); s.langa(); s.kachche(); s.pallu(); s.pallu('acc_davani', S2, S2); s.choli(); s.jewel()
        else: s.kachche(); s.kupya(); s.chele(); s.turban('acc_peta'); s.turban('acc_rajpeta', kalgi=True); s.turban('acc_mande', flat=True); s.shalya(); s.lungi(); s.muttale(); s.jubba(); s.achkan(); s.pearls()
        s.hoodie(); s.bomber(); s.denim(); s.cargo(); s.uniform(); s.ushirt(); s.peak()
        if s.f: s.rain(); s.gumboots()
        else: s.jersey(); s.bat()
        return s.out


def t_inv(t): return 1 - t


def drop(p, r, h):
    v = [(p[0], p[1], p[2] + h / 2)] + [(p[0] + r * cos(a), p[1] + r * sin(a), p[2]) for a in np.arange(6) * pi / 3] + [(p[0] + r * .6 * cos(a), p[1] + r * .6 * sin(a), p[2] - h * .5) for a in np.arange(6) * pi / 3]
    return v, [(0, 1 + i, 1 + (i + 1) % 6) for i in range(6)] + [(1 + i, 7 + i, 7 + (i + 1) % 6, 1 + (i + 1) % 6) for i in range(6)] + [tuple(range(12, 6, -1))]
