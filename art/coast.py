import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from arch import *
import arch
arch.S['lamp_glow'] = (1, 1)
only = os.environ.get('ONLY', 'lighthouse,chapel,sailboat,fishing_boat').split(',')
def glow(): arch._T['lamp_glow'] = mat('lamp_glow', (1, .8, .5), 0, .5, emit=(1, .62, .28, 3.0)); arch._T['glass'] = mat('glass', (.10, .13, .14), 0, .05, alpha=.32)
arch.S['glass'] = (1, 1)
RED = (.50, .085, .045)
def arc(cx, cz, r, n=12, a0=180, a1=0, ry=None): return [(cx + r * math.cos(rad(a0 + (a1 - a0) * i / n)), cz + (ry or r) * math.sin(rad(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def lighthouse(lv):
    """Маяк 24 м с домиком смотрителя: белая башня, выцветшая красная полоса, галерея, линза."""
    A = Arch(lv, 4, (.86, .82, .74)); H = 18.6; R = lambda z: 2.75 - .95 * (z / H) ** .82
    A.tower(lambda z: 3.35 - .05 * z, -2.2, 1.5, 'stone', STONE, 28); A.add(lathe('b0', [(3.28, 1.5), (3.36, 1.5), (3.36, 1.66), (3.2, 1.72), (2.6, 1.74)], 28 if lv else 14, None, 'Z'), 'stone', STONE)
    w = A.weather((.86, .82, .74), 1.6); rd = A.weather(RED, -9)
    def col(p, n): c = w(p, n); k = noise.noise(V((p.x * 1.1, p.y * 1.1, p.z * .22))); return V(c) * (1 - .10 * max(0, k))
    for a, b, c in ((1.7, 7.0, col), (7.0, 11.6, rd), (11.6, H - .7, col)): A.tower(R, a, b, 'stucco', c, 28, .75)
    for z in (7.0, 11.6): A.add(lathe('bd', [(R(z), -.10), (R(z) + .06, -.07), (R(z) + .06, .07), (R(z), .10)], 28 if lv else 12, None, 'Z', (0, 0, z)), 'misc', WHITE)
    # карниз на кронштейнах, галерея
    A.add(lathe('cn', [(R(H - .7), -.75), (R(H - .7) + .10, -.70), (R(H - .7) + .10, -.55), (R(H) + .25, -.30), (R(H) + .35, -.22), (2.75, -.16), (2.80, -.14), (2.80, .06), (2.74, .10), (1.3, .12)], 28 if lv else 14, None, 'Z', (0, 0, H)), 'misc', WHITE)
    for i in range(14 if lv else 0): a = 2 * math.pi * i / 14; A.box((.62, .15, .50), (0, 0, 0), 'misc', WHITE, .03, Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((R(H) + .52, 0, H - .42)), taper=(1.5, 1))
    n = 14; P = [V((2.66 * math.cos(2 * math.pi * i / n), 2.66 * math.sin(2 * math.pi * i / n), H + .08)) for i in range(n + 1)]; A.rail(Matrix(), P, 1.05, .2)
    # фонарное помещение
    z = H + .1; A.tower(lambda q: 1.36, z, z + .85, 'misc', RED, 16); A.add(lathe('fl', [(1.36, .85), (1.46, .87), (1.46, .95), (1.2, .97)], 16, None, 'Z', (0, 0, z)), 'misc', WHITE); g0, g1 = z + .95, z + 3.05; ns = 10
    for i in range(ns):
        a = 2 * math.pi * i / ns; b = 2 * math.pi * (i + 1) / ns; p, q = V((1.32 * math.cos(a), 1.32 * math.sin(a), 0)), V((1.32 * math.cos(b), 1.32 * math.sin(b), 0)); u = V((0, 0, 1))
        A.add(tube('mn', [p + u * g0, p + u * g1], .04, None, 5 if lv else 4, caps=False), 'misc', RED); 
        for k in (1, 2) if lv else (): A.add(tube('mh', [p + u * (g0 + (g1 - g0) * k / 3), q + u * (g0 + (g1 - g0) * k / 3)], .018, None, 4, caps=False), 'misc', RED)
        A.add(quad('gl', [p + u * g0, q + u * g0, q + u * g1, p + u * g1], None, [(0, 0), (1, 0), (1, 1), (0, 1)]), 'glass')
    A.add(lathe('ls', [(.001, 0), (.34, 0), (.34, .12)] + [(.42 + .13 * math.sin(math.pi * i / 9) + (.035 if i % 2 else 0), .16 + 1.25 * i / 9) for i in range(10)] + [(.34, 1.45), (.001, 1.50)], 18 if lv else 8, None, 'Z', (0, 0, g0 + .15), sharp=15), 'lamp_glow'); A.add(lathe('lp', [(.30, -.2), (.30, .15)], 10, None, 'Z', (0, 0, g0)), 'misc', IRON)
    dome = [(1.30, -.06), (1.62, -.06), (1.66, 0), (1.62, .08), (1.50, .14)] + [(1.46 * math.cos(rad(a)), .16 + 1.05 * math.sin(rad(a))) for a in range(12, 82, 12)] + [(.17, 1.24), (.15, 1.34), (.24, 1.44), (.26, 1.56), (.18, 1.70), (.001, 1.76)]; A.add(lathe('dm', dome, 20 if lv else 10, None, 'Z', (0, 0, g1)), 'misc', RED)
    for i in range(10 if lv else 0): a = 2 * math.pi * i / 10; A.add(tube('rb', [(math.cos(a) * (r + .015), math.sin(a) * (r + .015), g1 + h) for r, h in dome[4:11]], .022, None, 4), 'misc', tuple(c * .8 for c in RED))
    A.add(tube('ro', [(0, 0, g1 + 1.7), (0, 0, g1 + 3.0)], .02, None, 5), 'misc', IRON); A.box((.75, .02, .03), (0, 0, g1 + 2.4), 'misc', IRON, 0); o = mesh_obj('vn', [(.2, 0, -.03), (.62, 0, -.17), (.55, 0, 0), (.62, 0, .17), (.2, 0, .03)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], smooth=False); A.add(o, 'misc', IRON, Matrix.Translation((0, 0, g1 + 2.65)))
    # окна башни
    for zz, an in ((5.0, -90), (9.2, -90), (13.4, -90), (7.0, 60), (12.0, 60)):
        T = Matrix.Rotation(rad(an + 90), 4, 'Z') @ Matrix.Translation((0, -R(zz) + .05, zz)); sl = math.atan((R(zz) - R(zz + 1.1)) / 1.1); T = T @ Matrix.Rotation(-sl, 4, 'X')
        A.box((.92, .22, 1.40), (0, -.03, .60), 'misc', WHITE, .02, T); A.box((.62, .10, 1.06), (0, -.10, .60), 'misc', (.03, .035, .04), 0, T); A.add(quad('wg', [(-.29, -.155, .09), (.29, -.155, .09), (.29, -.155, 1.11), (-.29, -.155, 1.11)], None, [(.05, .05), (.45, .05), (.45, .45), (.05, .45)] if an > 0 else [(.05, .55), (.45, .55), (.45, .95), (.05, .95)]), 'window' if an > 0 else 'window_lit', (1, 1, 1), T, uv=False)
        A.box((.04, .04, 1.04), (0, -.165, .60), 'misc', WHITE, 0, T); A.box((.6, .04, .04), (0, -.165, .62), 'misc', WHITE, 0, T); A.box((1.08, .30, .08), (0, -.07, -.10), 'stone', STONE, .01, T)
    # домик смотрителя справа, маленькая пристройка-вход
    x0, x1, y0, y1 = 2.2, 8.6, -2.3, 2.5; A.plinth(x0, x1, y0, y1, .45, z0=-2.2); gr = (.10, .25, .28); W = lambda u, z, **k: dict(u=u, z=z, **{**dict(w=.95, h=1.3, shut=gr), **k})
    A.wall((x0, y0), (x1, y0), .42, 3.4, [dict(u=2.2, z=.46, w=1.05, h=2.15, kind='door', door=gr, surrm='stone', trim=STONE, surr=.16), W(4.6, 1.15, lit=1)]); A.wall((x1, y0), (x1, y1), .42, 3.4, [W(2.4, 1.15)], gable=(2.4, 4.75)); A.wall((x1, y1), (x0, y1), .42, 3.4, [W(1.6, 1.15), W(4.2, 1.15, lit=1)])
    A.gable(x0, x1, y0, y1, 3.4, 4.75); A.chimney(7.1, .95, 3.6, 5.4, .6, .5); A.box((1.6, .8, .22), (4.4, y0 - .38, .11), 'stone', STONE, .02); A.box((1.4, .42, .2), (4.4, y0 - .22, .33), 'stone', STONE, .02); A.lamp(Matrix.Translation((x0, y0, 0)), 1.2, 2.5); A.pot(5.3, y0 - .35); A.pot(3.5, y0 - .35, 0, .18, .3)
    # дверь башни
    T = Matrix.Translation((-1.6, -2.72, 0)) @ Matrix.Rotation(rad(-30.5), 4, 'Z'); A.box((1.7, 1.9, 3.0), (0, .50, 1.6), 'stucco', A.weather((.86, .82, .74)), .02, T); A.box((1.86, 2.0, .12), (0, .46, 3.15), 'stone', STONE, .02, T); A.box((1.0, .06, 2.05), (0, -.47, 1.45), 'misc', gr, .01, T); [A.box((.13, .10, 2.2), (sx * .57, -.47, 1.5), 'stone', STONE, .01, T) for sx in (-1, 1)]; A.box((1.27, .10, .16), (0, -.47, 2.58), 'stone', STONE, .01, T); [A.box((1.7, .34 + .3 * i, .2), (0, -.45 - .02 - .15 * i, .33 - .2 * i), 'stone', STONE, .02, T) for i in range(3)]
    # подпорная площадка
    A.add(lathe('pl', [(6.4, -2.4), (6.2, -.02), (6.0, .0), (.5, .02)], 26 if lv else 14, None, 'Z', (1.8, 0, 0)), 'stone', STONE)
    return A.build('lighthouse', .8)

def chapel(lv):
    """Белая часовня с колокольней-звонницей, синяя кайма, арочная дверь, розетка."""
    A = Arch(lv, 5, (.88, .84, .76)); bl = (.075, .19, .34); x0, x1, y0, y1, H = -2.9, 2.9, -4.2, 4.0, 4.6; Zr = H + 2.0
    A.plinth(x0, x1, y0, y1, .4); c = A.weather(A.wall_c); aw = lambda u, **k: dict(u=u, z=2.0, w=.62, h=1.5, trim=bl, surr=.12, nv=1, nh=3, frame=(.30, .28, .24), **k)
    A.wall((x0, y0), (x1, y0), .38, H, [dict(u=2.9, z=.44, w=1.5, h=2.3, kind='door', door=(.13, .065, .035), surr=0)], gable=(2.9, Zr), eave=False); A.wall((x1, y0), (x1, y1), .38, H, [aw(2.2, lit=1), aw(5.8)]); A.wall((x1, y1), (x0, y1), .38, H, [], gable=(2.9, Zr)); A.wall((x0, y1), (x0, y0), .38, H, [aw(2.4), aw(6.0, lit=1)])
    A.gable(x0, x1, y0 + .42, y1, H, Zr, 'y', .32, 0)
    # фронтон-щипец выше крыши: ступени-волюты
    fr = [(x0 - .10, H - .05), (x0 - .10, H + .75), (-1.55, Zr + .35), (-1.55, Zr + .75), (1.55, Zr + .75), (1.55, Zr + .35), (x1 + .10, H + .75), (x1 + .10, H - .05)]; k = len(fr); vs = [(x, y0 - .06, z) for x, z in fr] + [(x, y0 + .44, z) for x, z in fr]
    o = mesh_obj('fr', vs, [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)], smooth=False); recalc(o); bm = bmesh.new(); bm.from_mesh(o.data)
    for ax, a0, a1 in ((0, -3, 3), (2, H - .4, Zr + .7)):
        for i in range(1, 8): q = a0 + (a1 - a0) * i / 8; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(q if ax == 0 else 0, 0, q if ax == 2 else 0), plane_no=(ax == 0, 0, ax == 2), dist=1e-4)
    bm.to_mesh(o.data); bm.free(); A.add(o, 'stucco', c)
    cop = lambda a, b: A.box((math.hypot(b[0] - a[0], b[1] - a[1]) + .14, .66, .10), ((a[0] + b[0]) / 2, y0 + .19, (a[1] + b[1]) / 2 + .05), 'stucco', A.weather(bl, -9), .02, None, (0, -math.atan2(b[1] - a[1], b[0] - a[0]), 0))
    cop(fr[1], fr[2]); cop(fr[5], fr[6])
    # звонница
    bz = Zr + .75; A.box((3.3, .72, .16), (0, y0 + .19, bz + .04), 'stucco', A.weather(bl, -9), .03); w2, ow, sp = 1.25, .55, 1.15; n = 14 if lv else 8
    inner = [(-ow, bz + .1)] + arc(0, bz + .1 + sp, ow, n) + [(ow, bz + .1)]; outer = [(-w2, bz + .1)] + [(-w2 + 2 * w2 * i / n, bz + .1 + sp + .95) if 0 < i < n else (-w2 if i == 0 else w2, bz + .1 + sp + .95) for i in range(n + 1)] + [(w2, bz + .1)]; A.ring(inner, outer, y0 - .02, y0 + .40, 'stucco', A.weather(A.wall_c, -9))
    zt = bz + .1 + sp + .95; A.box((2 * w2 + .24, .64, .12), (0, y0 + .19, zt + .05), 'stucco', A.weather(bl, -9), .025); o = mesh_obj('pd', [(-w2 - .02, y, zt + .10) for y in (y0 - .04, y0 + .42)] + [(w2 + .02, y, zt + .10) for y in (y0 - .04, y0 + .42)] + [(0, y, zt + .85) for y in (y0 - .04, y0 + .42)], [(0, 2, 4), (1, 5, 3), (0, 4, 5, 1), (2, 3, 5, 4)], smooth=False); A.add(o, 'stucco', c)
    for sd in (-1, 1): A.box((1.50, .60, .09), (sd * w2 / 2, y0 + .19, zt + .52), 'stucco', A.weather(bl, -9), .02, None, (0, sd * math.atan(.75 / w2), 0)); A.add(lathe('fn', [(.001, .52), (.05, .44), (.13, .30), (.10, .18), (.06, .12), (.13, .05), (.13, 0)], 10 if lv else 6, None, 'Z', (sd * (w2 - .02), y0 + .19, zt + .11)), 'misc', WHITE)
    A.box((.09, .09, 1.05), (0, y0 + .19, zt + 1.35), 'misc', IRON, .008); A.box((.60, .09, .09), (0, y0 + .19, zt + 1.52), 'misc', IRON, .008)
    bell = [(.001, .42), (.10, .41), (.16, .35), (.19, .18), (.24, .04), (.31, -.06), (.30, -.10), (.26, -.08), (.15, .15), (.001, .25)]; A.add(lathe('bl', bell, 18 if lv else 8, None, 'Z', (0, y0 + .19, bz + .82)), 'misc', (.30, .19, .07)); A.box((1.14, .12, .13), (0, y0 + .19, bz + 1.32), 'misc', WOOD, .01); A.add(tube('rp', [(0, y0 + .19, bz + .75), (.05, y0 + .1, bz + .3), (.45, y0 - .05, bz - .1)], .012, None, 4), 'misc', (.35, .28, .18))
    # арочный портал и розетка
    pts = [(-.75, .44)] + arc(0, 2.74, .75, n, 180, 0) + [(.75, .44)]; po = [(-1.02, .44)] + arc(0, 2.74, 1.02, n, 180, 0) + [(1.02, .44)]; A.ring(pts, po, y0 - .10, y0 + .02, 'stone', STONE, None, False)
    a = arc(0, 2.74, .75, n, 0, 180); A.add(mesh_obj('tp', [(x, y0 - .012, z) for x, z in a], [tuple(range(len(a)))], smooth=False), 'misc', (.13, .19, .22)); [A.add(tube('tb', [(0, y0 - .03, 2.76), (.72 * math.cos(rad(q)), y0 - .03, 2.74 + .72 * math.sin(rad(q)))], .02, None, 4), 'misc', WHITE) for q in (30, 60, 90, 120, 150)]; A.box((.20, .16, .34), (0, y0 - .10, 3.66), 'stone', STONE, .02, taper=(1.25, 1))
    A.add(lathe('rs', [(.44, -.02), (.62, -.09), (.66, .0)], 24 if lv else 12, None, 'Y', (0, y0 - .06, 5.05)), 'stucco', bl); g = lathe('rg', [(.001, 0), (.46, 0)], 20 if lv else 12, None, 'Y', (0, y0 - .075, 5.05)); g.data.flip_normals() if g.data.polygons[0].normal.y > 0 else None; A.add(g, 'lamp_glow', (.75, .55, .40)); [A.add(tube('rp', [(0, y0 - .09, 5.05), (.45 * math.cos(rad(q)), y0 - .09, 5.05 + .45 * math.sin(rad(q)))], .022, None, 4), 'misc', WHITE) for q in range(0, 360, 45)]; A.add(lathe('rh', [(.10, -.03), (.16, -.03), (.16, 0)], 12, None, 'Y', (0, y0 - .085, 5.05)), 'misc', WHITE)
    # синяя кайма, контрфорсы, апсида
    b = A.weather(bl, .4)
    for x in (x0, x1): A.box((.05, y1 - y0 - .2, .55), (x, (y0 + y1) / 2, .68), 'stucco', b, .01)
    for sx in (-1, 1): A.box((1.6, .05, .55), (sx * 2.0, y0, .68), 'stucco', b, .01); A.box((.54, .66, H + .78 - .3), (sx * 2.78, y0 + .19, (H + 1.08) / 2), 'stucco', c, .02); A.add(lathe('pn', [(.001, .75), (.06, .62), (.17, .40), (.11, .22), (.08, .16), (.2, .08), (.2, 0)], 10 if lv else 6, None, 'Z', (sx * 2.78, y0 + .19, H + .92)), 'misc', WHITE)
    for sx in (-1, 1):
        for y in (-1.2, 2.4): A.box((.55, .50, 3.3), (sx * 3.05, y, 1.65), 'stucco', c, .02, taper=(.45, .9))
    A.tower(lambda z: 1.9, -1.6, 3.2, 'stucco', A.weather(A.wall_c, 0), 20, .8, (0, y1)); 
    ap = 10 if lv else 6; 
    for i in range(ap):
        q0, q1 = rad(180 * i / ap), rad(180 * (i + 1) / ap); p, r = V((2.15 * math.cos(q0), y1 + 2.15 * math.sin(q0), 3.15)), V((2.15 * math.cos(q1), y1 + 2.15 * math.sin(q1), 3.15)); t = V((0, y1, 4.15)); o = mesh_obj('ar', [r, p, t], [(0, 1, 2)]); o.data.flip_normals() if o.data.polygons[0].normal.z < 0 else None; L = (r - p).length; l = o.data.uv_layers.new(name='UVMap'); [setattr(l.data[j], 'uv', ((0, 0) if v.vertex_index == 0 else (L / 1.76, 0) if v.vertex_index == 1 else (L / 3.5, 1.5))) for j, v in enumerate(o.data.loops)]; A.add(o, 'roof', (1, 1, 1), None, uv=False)
        if lv: A.ridge(p + V((0, 0, .02)), t + V((0, 0, .02)), .07)
    # паперть
    for i in range(3): A.box((3.4 + .7 * i, 1.0 + .38 * i, .147), (0, y0 - .5 - .19 * i + .0, .367 - .147 * i), 'stone', STONE, .02)
    A.box((7.2, 2.8, 1.6), (0, y0 - 2.2, -.78), 'stone', STONE, .03); A.pot(-1.75, y0 - .45, .0, .3, .48, True); A.pot(1.75, y0 - .45, .0, .3, .48, True); A.lamp(Matrix.Translation((0, y0, 0)), 1.35, 2.7)
    return A.build('chapel', .8)

# ---------------------------------------------------------------- лодки (z=0 — ватерлиния)
def hull(A, L, sta, bands, nt=22, stem=None, up=0.):
    """sta(t)->(полуширина, z борта, z киля, y, полнота). bands: [(высота доля/абс z, цвет)] снизу вверх по абсолютной высоте."""
    nt = nt if A.lv else 10; ns = 12 if A.lv else 6; vs = []; fs = []; T = [i / nt for i in range(nt + 1)]
    for t in T:
        b, zs, zk, y, p = sta(t)
        for j in range(ns + 1): q = j / ns; x = b * (math.sin(q * math.pi / 2) ** p * .92 + .08 * q); vs.append((max(x, .012), y - (zs - (zk + (zs - zk) * q)) * (.0 if t > .3 else (.3 - t) * -1.6), zk + (zs - zk) * q ** 1.15))
    k = ns + 1
    for i in range(nt):
        for j in range(ns): a = i * k + j; fs.append((a, a + 1, a + k + 1, a + k))
    o = mesh_obj('h', vs, fs); recalc(o)
    if o.data.polygons[len(fs) // 2].normal.x < 0: o.data.flip_normals()
    if stem:   # форштевень по линии носа
        P = [V((0, vs[j][1] - .03, vs[j][2])) for j in range(k)]; d = (P[-1] - P[-2]).normalized(); P.append(P[-1] + d * up); A.add(sweep('st', [(-.055, -.06), (-.055, .07), (.055, .07), (.055, -.06)], P, None, up=V((0, -1, 0)), sharp=30), 'misc', stem)
    # цвет по высоте: разрезать сетку по границам полос
    bm = bmesh.new(); bm.from_mesh(o.data)
    for f_, cc in bands[:-1]:
        for i in range(0, 1): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, f_), plane_no=(0, 0, 1), dist=1e-4) if not callable(f_) else None
    bm.to_mesh(o.data); bm.free(); me = o.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    for f in me.polygons:
        z = f.center.z; c = next((c for lim, c in bands if z < lim), bands[-1][1]); w = 1 + .10 * noise.noise(V((f.center.y * 1.3, z * 5, 1)))
        for l in f.loop_indices: a.data[l].color = (*[q * w for q in c], 1)
    m = o.copy(); m.data = o.data.copy(); link(m); xform(m, Matrix.Diagonal((-1, 1, 1, 1))); A.add(o, 'misc', None); A.add(m, 'misc', None)
    b, zs, zk, y, p = sta(1); tr = [V(v) for v in vs[-k:]]; ring_ = tr + [V((-v.x, v.y, v.z)) for v in tr[::-1]]; o = mesh_obj('tr', ring_, [tuple(range(len(ring_)))], smooth=False); o.data.flip_normals() if o.data.polygons[0].normal.y < 0 else None; A.add(o, 'misc', bands[-1][1]); return [V(vs[i * k + ns]) for i in range(nt + 1)]
def deck(A, edge, dz, col, inset=.03):
    P = [V((max(p.x - inset, .005), p.y, p.z - dz)) for p in edge]; n = len(P); o = mesh_obj('dk', P + [V((-p.x, p.y, p.z)) for p in P], [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)]); o.data.flip_normals() if o.data.polygons[2].normal.z < 0 else None; A.add(o, 'misc', col)
def cap_rail(A, edge, w, h, col, dz=0): 
    for sd in (-1, 1): A.add(sweep('cr', [(-w, 0), (-w, h), (w, h), (w, 0)], [V((sd * p.x, p.y, p.z + dz)) for p in edge], None, sharp=30), 'misc', col)
def sail(A, a, b, c, bulge, col, n=9, seams=True):
    """треугольный парус: a — галс, b — шкот, c — фал; bulge вектор пуза"""
    n = n if A.lv else 4; a, b, c = map(V, (a, b, c)); vs = []; ix = {}
    for j in range(n + 1):
        for i in range(n + 1 - j): u, v = i / n, j / n; w = 1 - u - v; ix[i, j] = len(vs); vs.append(a * w + b * u + c * v + V(bulge) * (4 * u * w + 2.4 * v * (1 - v) * (u + .25) * (1 - u - v + .1) * 2) * .8)
    fs = [(ix[i, j], ix[i + 1, j], ix[i, j + 1]) for j in range(n) for i in range(n - j)] + [(ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]) for j in range(n) for i in range(n - j - 1)]
    o = two_sided('sail', vs, fs, .012); A.add(o, 'misc', lambda p, q: V(col) * (1 - (.10 if seams and (p.z * 1.05) % 1 < .12 else 0)))

def sailboat(lv):
    """Парусный шлюп 9 м под гротом и стакселем. Ноль — ватерлиния, нос к +Z."""
    A = Arch(lv, 6); nv = (.035, .07, .13); wd = (.36, .20, .095)
    def sta(t): b = 1.42 * math.sin(min(1, t * 1.55 + .012) * math.pi / 2) ** .85 * (1 - .30 * max(0, t - .6) ** 1.3 * 2.2); return b, .92 + .42 * (1 - t) ** 2 + .05 * t, -.45 * math.sin(min(1, t * 1.8 + .1) * math.pi / 2) * (1 - max(0, t - .6) * 1.7), -4.5 + 9 * t, .62
    e = hull(A, 9, sta, [(.02, (.33, .06, .04)), (.12, (.78, .74, .66)), (.80, (.82, .79, .72)), (.92, nv), (9, (.82, .79, .72))], stem=(.82, .79, .72)); deck(A, e, .03, (.44, .28, .15)); cap_rail(A, e, .035, .06, wd)
    # рубка, кокпит
    cab = [(-.62, 0), (-.66, .0), (-.58, .36), (-.40, .43), (.40, .43), (.58, .36), (.66, 0)]
    A.box((1.36, 3.0, .46), (0, -.45, 1.17), 'misc', (.82, .79, .72), .07, None, (0, 0, 0), (.86, .94), 2); A.box((1.0, .75, .07), (0, .35, 1.43), 'misc', wd, .02); A.box((.55, .55, .10), (0, -1.45, 1.42), 'misc', (.05, .07, .08), .03)
    for sd in (-1, 1):
        for y in (-1.3, -.55, .2): A.box((.02, .48, .15), (sd * .655, y, 1.20), 'misc', (.02, .03, .04), .0, None, (0, sd * -.21, 0))
        A.add(tube('hr', [(sd * .5, -1.7, 1.44), (sd * .5, -1.6, 1.50), (sd * .5, .6, 1.50), (sd * .5, .7, 1.44)], .014, None, 5), 'misc', wd); A.box((.38, 2.0, .10), (sd * .72, 2.45, .98), 'misc', wd, .02); A.box((.06, 2.3, .34), (sd * .98, 2.35, 1.08), 'misc', (.80, .77, .70), .02)
    A.box((1.05, 2.0, .04), (0, 2.45, .93), 'misc', (.26, .15, .08), 0); A.add(tube('tl', smooth_path([(0, 4.2, 1.10), (0, 3.5, 1.30), (0, 2.6, 1.35)], 4), .024, None, 6), 'misc', wd); A.box((.05, .42, 1.15), (0, 4.62, .45), 'misc', (.80, .77, .70), .015)
    # рангоут, паруса чуть отдалены вправо
    my = -1.05; mt = 11.2; A.add(tube('ms', [(0, my, .9), (0, my, 6), (0, my + .08, mt)], .065, None, 8, scale=[1, 1, .55]), 'misc', (.62, .60, .55)); ba = rad(14); be = V((math.sin(ba) * 4.2, my + math.cos(ba) * 4.2, 1.95)); A.add(tube('bm', [(0, my + .05, 1.9), be], .05, None, 7), 'misc', (.62, .60, .55)); cr = (.86, .80, .68)
    sail(A, (0.02, my + .12, 2.05), be + V((-.02, -.12, .12)), (.02, my + .14, mt - .25), (.55, .05, 0), cr, 10); sail(A, (0, -4.35, 1.65), (.62, my + .75, 1.75), (.02, my - .10, 9.2), (.50, .1, 0), cr, 9)
    for z in (5.6,): A.add(tube('sp', [(-.72, my + .1, z), (0, my, z + .05), (.72, my + .1, z)], .022, None, 5), 'misc', (.62, .60, .55))
    ln = [((0, -4.45, 1.45), (0, my - .05, 9.35)), ((0, 4.45, 1.05), (0, my + .08, mt))] + [((sd * 1.28, my + .35, 1.05), (sd * .70, my + .1, 5.62)) for sd in (-1, 1)] + [((sd * .70, my + .1, 5.62), (0, my + .06, 9.3)) for sd in (-1, 1)]
    for a, b in ln: A.add(tube('ln', [a, b], .009, None, 3, caps=False), 'misc', (.25, .25, .25))
    # леера
    for sd in (-1, 1):
        q = [e[int(len(e) * k)] for k in (.04, .22, .42, .62, .80, .97)]; P = [V((sd * (p.x - .06), p.y, p.z)) for p in q]
        for p in P: A.add(tube('st', [p, p + V((0, 0, .60))], .012, None, 4), 'misc', (.6, .6, .58))
        for h in (.34, .58): A.add(tube('lf', [p + V((0, 0, h)) for p in P], .006 if h < .5 else .008, None, 3), 'misc', (.55, .55, .53))
    fl = [(0, 4.45 + .07 * i, 1.9 - .05 * i) for i in range(2)]; A.add(tube('fs', [(0, 4.42, .95), (0, 4.75, 2.05)], .014, None, 4), 'misc', wd); A.add(two_sided('fg', [(.04 * math.sin(i * 1.4), 4.73 + .11 * i, 2.02 - .33 * j - .03 * i) for j in range(2) for i in range(6)], [(i, i + 1, i + 7, i + 6) for i in range(5)]), 'misc', (.62, .10, .05))
    for y in (-2.0, .8, 3.0): A.add(lathe('fd', [(.001, -.26), (.07, -.22), (.09, -.1), (.09, .1), (.07, .22), (.001, .26)], 8, None, 'Z', (-1.42 * (.93 if y < 0 else 1.0) - .02, y, .55)), 'misc', nv)
    return A.build('sailboat', .5)

def fishing_boat(lv):
    """Деревянный рыбацкий баркас 7.5 м: высокий нос, рубка, сети, буи, ящики. Ноль — ватерлиния, нос к +Z."""
    A = Arch(lv, 7); bl = (.045, .20, .34); yl = (.72, .42, .06); rd = (.46, .07, .035); wh = (.80, .77, .69); wd = (.33, .19, .10)
    def sta(t): b = 1.28 * math.sin(min(1, t * 1.7 + .012) * math.pi / 2) ** .75 * (1 - .55 * max(0, t - .62) ** 1.4 * 2); return b, .72 + 1.05 * (1 - t) ** 3 + .28 * max(0, t - .55) ** 1.5 * 2, -.42 * math.sin(min(1, t * 2 + .1) * math.pi / 2) * (1 - max(0, t - .7) * 1.6), -3.75 + 7.5 * t, .55
    e = hull(A, 7.5, sta, [(.03, rd), (.12, wh), (.58, bl), (9, wh)], stem=yl, up=.42); cap_rail(A, e, .05, .07, rd); deck(A, e, .36, (.36, .23, .13), .05)
    # внутренний борт
    for sd in (-1, 1): P = [V((sd * (p.x - .05), p.y, p.z)) for p in e]; Q = [p - V((0, 0, .37)) for p in P]; n = len(P); o = mesh_obj('ib', P + Q, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); o.data.flip_normals() if o.data.polygons[n // 2].normal.x * sd > 0 else None; A.add(o, 'misc', (.62, .58, .48))
    for sd in (-1, 1): A.add(sweep('rb', [(-.02, -.035), (.035, -.03), (.035, .03), (-.02, .035)] if sd < 0 else [(-.035, -.03), (.02, -.035), (.02, .035), (-.035, .03)], [V((sd * (p.x + .0), p.y, p.z - .20)) for p in e], None), 'misc', yl)
    [A.add(tube('kn', [(sd * .75, -2.3, 1.05), (sd * .75, -2.3, 1.32)], .05, None, 7), 'misc', wd) for sd in (-1, 1)]
    # рубка ближе к корме
    y0, y1, w, z0, z1 = .75, 2.25, 1.35, .45, 2.35; 
    A.box((w, y1 - y0, z1 - z0), (0, (y0 + y1) / 2, (z0 + z1) / 2), 'misc', wh, .04, None, (0, 0, 0), (.92, .92), 2); A.box((w + .30, y1 - y0 + .45, .09), (0, (y0 + y1) / 2 - .06, z1 + .03), 'misc', rd, .03); A.box((w + .06, y1 - y0 + .04, .26), (0, (y0 + y1) / 2, .92), 'misc', bl, .02)
    for x in (-.31, .31): A.box((.50, .05, .52), (x, y0 + .035, 1.90), 'misc', yl, .01, None, (rad(-3), 0, 0)); A.box((.41, .05, .43), (x, y0 + .022, 1.90), 'misc', (.025, .035, .042), 0, None, (rad(-3), 0, 0))
    for sd in (-1, 1): A.box((.05, .85, .50), (sd * .625, 1.45, 1.90), 'misc', yl, .01, None, (0, sd * -.03, 0)); A.box((.05, .76, .41), (sd * .637, 1.45, 1.90), 'misc', (.025, .035, .042), 0, None, (0, sd * -.03, 0))
    A.box((.62, .05, 1.45), (.1, y1 - .02, 1.30), 'misc', bl, .01, None, (rad(3), 0, 0)); A.add(tube('ms', [(0, 1.9, z1), (0, 1.95, 4.5)], .04, None, 7), 'misc', wd); A.add(tube('gf', [(0, 1.93, 2.95), (0, 3.65, 3.75)], .03, None, 6), 'misc', wd)
    for a, b in (((0, 1.95, 4.45), (0, -3.75, 2.05)), ((0, 1.95, 4.45), (0, 3.65, 3.75)), ((0, 1.95, 4.4), (1.05, 2.9, 1.0)), ((0, 1.95, 4.4), (-1.05, 2.9, 1.0)), ((0, 3.65, 3.75), (0, 3.7, 1.1))): A.add(tube('ln', [a, b], .008, None, 3, caps=False), 'misc', (.28, .24, .18))
    A.add(lathe('lt', [(.001, .1), (.07, .08), (.07, -.08), (.001, -.1)], 8, None, 'Z', (0, y0 - .02, z1 + .20)), 'lamp_glow'); A.add(lathe('ex', [(.05, 0), (.05, .7), (.065, .7), (.065, .85), (.001, .85)], 8, None, 'Z', (.45, 1.9, z1)), 'misc', IRON)
    r = A.r
    # флажки на вантах
    for i in range(9 if lv else 5): t = .12 + .09 * i * (1 if lv else 1.8); p = V((0, 1.95, 4.45)).lerp(V((0, -3.75, 2.05)), t); c = (rd, yl, bl, wh)[i % 4]; A.add(two_sided('f', [p + V((0, -.12, .02)), p + V((0, .12, .05)), p + V((.05, 0, -.28))], [(0, 1, 2)], .004), 'misc', c)
    # сети: мятая куча, верёвка, поплавки
    def heap(x, y, z, rx, ry, h, c):
        n = 14 if lv else 7; k = 6 if lv else 3; vs = [(x, y, z + h)]; 
        for j in range(1, k + 1):
            for i in range(n): a = 2 * math.pi * i / n; q = j / k; w = 1 + .22 * noise.noise(V((math.cos(a) * 2 + x, math.sin(a) * 2, q * 3))); vs.append((x + rx * q * math.cos(a) * w, y + ry * q * math.sin(a) * w, z + h * (1 - q ** 2.2) * (1 + .5 * noise.noise(V((math.cos(a) * 3 * q, math.sin(a) * 3 * q, y))))))
        f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, k) for i in range(n)]; o = mesh_obj('nt', vs, f); recalc(o); o.data.flip_normals() if sum(q.normal.z for q in o.data.polygons) < 0 else None; A.add(o, 'misc', lambda p, q: V(c) * (.75 + .5 * abs(math.sin(p.x * 31 + p.z * 40) * math.sin(p.y * 29))))
    zd = .42; heap(-.35, -.9, zd, .62, .75, .42, (.07, .22, .20)); heap(.45, -1.55, zd + .05, .42, .5, .30, (.34, .16, .05)); heap(.15, 3.05, zd + .02, .55, .4, .30, (.07, .20, .22))
    for i in range(16 if lv else 6): a = r.uniform(0, 6.28); q = r.uniform(.2, .9); A.add(lathe('fl', [(.001, -.06), (.05, -.035), (.06, 0), (.05, .035), (.001, .06)], 7, None, 'Z', (-.35 + .6 * q * math.cos(a), -.9 + .72 * q * math.sin(a), zd + .45 * (1 - q ** 2.2) + .03)), 'misc', (.72, .25, .04))
    for x, y, zz, rt in ((.62, -.35, 0, .1), (.60, .25, 0, -.06), (.62, -.05, .24, .2)):
        T = Matrix.Translation((x, y, zd + zz)) @ Matrix.Rotation(rt, 4, 'Z'); c = (.05, .22, .36) if zz == 0 else (.62, .42, .10)
        for sz, lc in (((.42, .03, .22), (0, -.24, .11)), ((.42, .03, .22), (0, .24, .11)), ((.03, .5, .22), (-.2, 0, .11)), ((.03, .5, .22), (.2, 0, .11)), ((.4, .46, .03), (0, 0, .03))): A.box(sz, lc, 'misc', c, 0, T)
        if lv: [A.add(lathe('fi', [(.001, -.17), (.03, -.10), (.035, .02), (.012, .12), (.035, .18)], 5, None, 'Y', (r.uniform(-.13, .13), r.uniform(-.08, .08), .10 + .03 * (i % 3))), 'misc', (.42, .45, .47), T @ Matrix.Rotation(r.uniform(-.5, .5), 4, 'Z')) for i in range(8)]
    for i, (y, c) in enumerate(((-2.0, (.75, .20, .04)), (-1.2, (.80, .77, .68)), (-.3, (.75, .20, .04)))): A.add(lathe('by', [(.001, .24), (.03, .20), (.10, .14), (.16, 0), (.12, -.13), (.001, -.18)], 12 if lv else 6, None, 'Z', (-(1.28 * math.sin(min(1, ((y + 3.75) / 7.5) * 1.7) * math.pi / 2) ** .75) - .15, y, .50)), 'misc', c)
    for y in (.6, 2.0): 
        x = 1.36 if y < 1 else 1.26; o = lathe('ty', [(.15, -.06), (.19, -.075), (.26, -.06), (.28, 0), (.26, .06), (.19, .075), (.15, .06)], 16 if lv else 8, None, 'X', (x, y, .42), closed=True); A.add(o, 'misc', (.03, .03, .03)); A.add(tube('tr', [(x - .05, y, .65), (x - .08, y, .98)], .012, None, 4), 'misc', (.45, .36, .22))
    A.add(lathe('co', [(.10, 0), (.20, 0), (.22, .03), (.20, .06), (.21, .09), (.19, .12), (.10, .12)], 14 if lv else 7, None, 'Z', (0, -2.45, .78)), 'misc', (.50, .40, .24))
    return A.build('fishing_boat', .5)

for f, kind, tex, note in ((lighthouse, 'building', 512, 'Дверь к +Z. Линза lamp_glow светится; луч добавляет код. Высота линзы 20.5 м. Основание уходит на 2.2 м под землю.'), (chapel, 'building', 512, 'Фасад к +Z. Витражи светятся.'), (sailboat, 'boat', 256, ''), (fishing_boat, 'boat', 256, '')):
    if f.__name__ not in only: continue
    arch._T.clear(); reset(); glow(); hi = f(1); lo = f(0); export(f.__name__, hi, kind, (f.__doc__.strip() + ' ' + note).strip(), lo, tex=tex, q=62)
