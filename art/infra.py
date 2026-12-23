import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from arch import *
import arch
arch.S['lamp_glow'] = (1, 1)
only = os.environ.get('ONLY', 'lamp_post,power_pole,tunnel_portal,viaduct').split(',')
def glow(): arch._T['lamp_glow'] = mat('lamp_glow', (1, .8, .5), 0, .5, emit=(1, .62, .28, 3.0))
GR = (.035, .060, .052)
def ell(w, z0, h, n): return [(-w * math.cos(math.pi * i / n), z0 + h * math.sin(math.pi * i / n)) for i in range(n + 1)]
def stain(A, base, z0=0., soot=None, moss=1.):
    k = A.seed * 3.7
    def f(p, n):
        a = noise.noise(V((p.x * .22 + k, p.y * .22, p.z * .16))); b = noise.noise(V((p.x * .9, p.y * .9 + k, p.z * .13))); c = V(base) * (1 + .16 * a + .14 * b); d = max(0, 1 - (p.z - z0) / (2.4 + 1.5 * b)); c = c.lerp(V((.42, .43, .30)), min(1, max(0, d)) * .55 * moss)
        if soot: q = soot(p) * (1 + .5 * b); c = c * (1 - .55 * max(0, min(1, q)))
        return c
    return f

def lamp_post(lv):
    """Чугунный фонарь 5.3 м: литая тумба, кронштейн-завиток, подвесной фонарь. Рука смотрит в +Z."""
    A = Arch(lv, 8); sg = 14 if lv else 7
    pr = [(.24, -.3), (.24, .04), (.21, .07), (.21, .12), (.17, .17), (.15, .30), (.155, .62), (.18, .68), (.18, .73), (.13, .78), (.105, .86), (.085, 1.0), (.070, 2.6), (.085, 2.63), (.085, 2.70), (.064, 2.74), (.052, 4.55), (.075, 4.58), (.075, 4.66), (.050, 4.70), (.042, 5.12), (.07, 5.16), (.08, 5.23), (.05, 5.30), (.02, 5.36), (.001, 5.44)]
    A.add(lathe('p', pr, sg, None, 'Z', sharp=30), 'misc', GR); A.box((.56, .56, .4), (0, 0, -.17), 'stone', STONE, .02)
    if lv:
        for i in range(8): a = math.pi * i / 4; A.add(tube('fl', [(.162 * math.cos(a), .162 * math.sin(a), .22), (.165 * math.cos(a), .165 * math.sin(a), .60)], .014, None, 4), 'misc', GR)
    ar = smooth_path([(0, -.03, 4.62), (0, -.35, 5.02), (0, -.85, 5.16), (0, -1.28, 5.02), (0, -1.42, 4.86)], 6 if lv else 2); A.add(tube('ar', ar, .024, None, 7 if lv else 4), 'misc', GR)
    def spiral(c, r0, a0, tn, n, r1=.03): return [(0, c[0] + (r0 + (r1 - r0) * i / n) * math.cos(a0 + tn * i / n), c[1] + (r0 + (r1 - r0) * i / n) * math.sin(a0 + tn * i / n)) for i in range(n + 1)]
    A.add(tube('sc', smooth_path([(0, -.03, 4.12), (0, -.30, 4.28), (0, -.62, 4.68), (0, -.76, 5.145)], 5 if lv else 2), .016, None, 6 if lv else 4), 'misc', GR)
    if lv: A.add(tube('s1', spiral((-.33, 4.70), .225, rad(-60), rad(560), 26), .013, None, 5), 'misc', GR); A.add(tube('s2', spiral((-1.05, 4.965), .145, rad(80), rad(-500), 20), .011, None, 5), 'misc', GR)
    # фонарь: четырёхгранный, сужается вниз
    c = V((0, -1.42, 0)); L = [(.045, 4.86), (.05, 4.80), (.09, 4.76), (.24, 4.66), (.255, 4.63), (.255, 4.60), (.225, 4.585)]; k = 6
    A.add(lathe('hd', L, k, None, 'Z', c, sharp=20), 'misc', GR); A.add(lathe('gl', [(.205, 4.585), (.135, 4.20), (.001, 4.19)], k, None, 'Z', c, sharp=20), 'lamp_glow'); A.add(lathe('bt', [(.15, 4.21), (.155, 4.17), (.10, 4.14), (.03, 4.11), (.02, 4.06), (.001, 4.04)], k, None, 'Z', c, sharp=20), 'misc', GR)
    for i in range(k): a = 2 * math.pi * i / k; A.add(tube('rb', [c + V((.213 * math.cos(a), .213 * math.sin(a), 4.60)), c + V((.143 * math.cos(a), .143 * math.sin(a), 4.19))], .010, None, 4), 'misc', GR)
    return A.build('lamp_post', .4)

W_ = [(-1.0, 8.98), (-.62, 8.98), (.62, 8.98), (1.0, 8.98), (-.62, 8.18), (.62, 8.18)]
def power_pole(lv):
    """Деревянный столб линии электропередачи 9.4 м с траверсами и изоляторами. Провода идут вдоль Z."""
    A = Arch(lv, 9); wd = (.21, .155, .11); r = lambda z: .165 - .0075 * z
    def wc(p, n): g = noise.noise(V((math.atan2(p.y, p.x) * 3.5, p.z * .35, 3))); h = noise.noise(V((p.x * 3, p.y * 3, p.z * 1.5))); return V(wd) * (1 + .45 * g + .2 * h) * (.62 if p.z < 1.0 else 1)
    n = 14 if lv else 4; A.add(tube('p', [(.03 * math.sin(i / n * 2), .02 * math.sin(i / n * 3), -1.2 + 10.6 * i / n) for i in range(n + 1)], 1, None, 10 if lv else 6, scale=[r(-1.2 + 10.6 * i / n) for i in range(n + 1)]), 'misc', wc)
    A.add(lathe('cap', [(.11, -.03), (.125, -.03), (.12, .02), (.001, .07)], 9, None, 'Z', (.03, 0, 9.42)), 'misc', (.30, .31, .32))
    for z, w in ((8.75, 2.3), (7.95, 1.55)):
        A.box((w, .10, .13), (.03, -.15, z), 'misc', tuple(q * .9 for q in wd), .012); 
        for sd in (-1, 1): A.add(tube('br', [(.03 + sd * w * .32, -.12, z - .05), (.03, -.13, z - .55)], .014, None, 4), 'misc', (.22, .22, .22))
    for x, z in W_:
        A.add(tube('pn', [(x, -.15, z - .19), (x, -.15, z - .02)], .011, None, 4), 'misc', (.22, .22, .22)); A.add(lathe('in', [(.02, -.10), (.05, -.09), (.055, -.05), (.035, -.04), (.045, -.02), (.045, .02), (.025, .035), (.034, .055), (.001, .075)], 10 if lv else 5, None, 'Z', (x, -.15, z)), 'misc', (.20, .30, .26))
    # щиток, труба ввода, табличка, скобы, фонарик
    A.box((.30, .17, .42), (.02, -.22, 1.9), 'misc', (.33, .35, .34), .02); A.add(tube('cb', [(.02, -.17, 2.1), (.03, -.165, 5), (.03, -.13, 7.8)], .018, None, 5), 'misc', (.16, .16, .16)); A.box((.17, .012, .22), (.02, -.162, 2.6), 'misc', (.70, .52, .08), 0); o = mesh_obj('zz', [(-.015, -.170, 2.68), (.04, -.170, 2.68), (.015, -.170, 2.615), (.05, -.170, 2.615), (-.02, -.170, 2.52), (.005, -.170, 2.59), (-.03, -.170, 2.59)], [(0, 6, 5, 2, 1), (2, 5, 4, 3)], smooth=False); o.data.flip_normals() if o.data.polygons[0].normal.y > 0 else None; A.add(o, 'misc', (.03, .03, .03))
    for z in (2.35, 4.5, 6.5) if lv else (): A.add(lathe('bd', [(r(z) + .002, -.02), (r(z) + .012, -.02), (r(z) + .012, .02), (r(z) + .002, .02)], 10, None, 'Z', (.03 * math.sin((z + 1.2) / 10.6 * 2), 0, z)), 'misc', (.25, .25, .25))
    for i in range(10 if lv else 0): sd = 1 if i % 2 else -1; z = 3.0 + i * .42; A.add(tube('st', [(sd * .1, 0, z), (sd * (r(z) + .16), 0, z), (sd * (r(z) + .16), 0, z + .04)], .009, None, 4), 'misc', (.22, .22, .22))
    # трансформатор-бочка сзади
    A.add(lathe('tr', [(.001, -.42), (.20, -.42), (.235, -.38), (.235, .30), (.25, .31), (.25, .36), (.20, .40), (.001, .42)], 14 if lv else 7, None, 'Z', (.03, .42, 6.9)), 'misc', (.34, .37, .37)); A.box((.12, .30, .06), (.03, .16, 7.1), 'misc', (.22, .22, .22), 0); A.box((.12, .30, .06), (.03, .16, 6.7), 'misc', (.22, .22, .22), 0)
    for i in range(8 if lv else 0): a = rad(20 + 140 * i / 7); A.box((.015, .07, .50), (.03 + .26 * math.cos(a), .42 + .26 * math.sin(a), 6.86), 'misc', (.32, .35, .35), 0, None, (0, 0, a - math.pi / 2))
    for x in (-.12, .12): A.add(lathe('bs', [(.02, 0), (.045, .02), (.03, .05), (.045, .08), (.03, .11), (.04, .14), (.001, .18)], 8 if lv else 5, None, 'Z', (.03 + x, .42, 7.30)), 'misc', (.45, .30, .20)); A.add(tube('w', smooth_path([(.03 + x, .42, 7.47), (x * 2, .15, 7.75), (x * 5.2, -.15, 8.12)], 4), .008, None, 3), 'misc', (.05, .05, .05))
    return A.build('power_pole', .4)

def tunnel_portal(lv):
    """Каменный портал тоннеля: веер клиньев, пилястры, карниз, крылья, дата. Проём 15.7×6.8 м, лицо к +Z."""
    A = Arch(lv, 10); W, H0, HC, H = 7.85, 2.62, 4.18, 9.6; n = 28 if lv else 14; e = [(-W, -1.6)] + ell(W, H0, HC, n) + [(W, -1.6)]
    def soot(p): d = math.hypot(p.x / 1.25, max(0, p.z - 5.6)); return max(0, 1 - d / 4.2) * (1 if p.z > 5.5 else .4)
    c = stain(A, (.96, .92, .85), -.2, soot); X = 11.2
    out = [(-X, -1.6)] + [(-X + 2 * X * max(0, min(1, (i / n - .10) / .80)), H if .1 < i / n < .9 else H0 + (H - H0) * min(1, (i if i <= n / 2 else n - i) / (.1 * n + 1e-6))) for i in range(n + 1)] + [(X, -1.6)]
    A.ring(e, out, 0., 1.0, 'stone', c, None, True, cut=1.6 if lv else 4)
    A.voussoirs([(-W, H0 - .9), (-W, H0)][:1] + ell(W, H0, HC, 30 if lv else 16) + [(W, H0 - .9)], .72, -.13, .02, None, (1.10, 1.02, .90), 1.45)
    for sd in (-1, 1):   # нижние блоки проёма
        for i in range(5 if lv else 2): hh = (H0 - .9 + 1.6) / (5 if lv else 2); A.box((.72 + (.16 if i % 2 else 0), .16, hh - .02), (sd * (W + .36 + (.08 if i % 2 else 0)), -.06, -1.6 + hh * (i + .5)), 'stone', tuple(q * A.r.uniform(.95, 1.15) for q in (1.05, .98, .88)), .02)
        # пилястры
        A.box((1.35, .55, H + 1.5), (sd * (X - .35), -.12, (H - 1.5) / 2), 'stone', c, .03); A.box((1.65, .75, .5), (sd * (X - .35), -.16, .25), 'stone', STONE, .03); A.box((1.62, .80, .30), (sd * (X - .35), -.12, H - 1.02), 'stone', (1.1, 1.03, .92), .03); A.box((1.55, .95, .34), (sd * (X - .35), .05, H + .72), 'stone', (1.1, 1.03, .92), .03); A.box((1.3, .8, .8), (sd * (X - .35), .02, H + .2), 'stone', c, .03)
        A.add(lathe('bl', [(.001, .92), (.22, .84), (.36, .62), (.38, .42), (.30, .22), (.16, .12), (.24, .06), (.30, 0)], 16 if lv else 8, None, 'Z', (sd * (X - .35), .02, H + .88)), 'stone', (1.05, 1, .9))
        # крылья уступами
        x = X + .2
        for i, (ww, hh) in enumerate(((1.9, 7.4), (1.9, 5.7), (1.9, 4.0))): A.box((ww, .8, hh + 1.6), (sd * (x + ww / 2), .45 + .10 * i, (hh - 1.6) / 2), 'stone', c, .03); A.box((ww + .12, 1.02, .22), (sd * (x + ww / 2), .43 + .10 * i, hh + .10), 'stone', (1.08, 1.02, .92), .03); x += ww
        # фонарь у проёма
        F = Matrix.Translation((sd * (W + 1.55), -.02, 0)); A.add(tube('la', smooth_path([(0, 0, 4.1), (0, -.35, 4.32), (0, -.62, 4.15)], 5), .025, None, 6), 'misc', IRON, F); A.add(lathe('lh', [(.001, .10), (.10, .05), (.20, -.06), (.18, -.07)], 12 if lv else 6, None, 'Z', (0, -.62, 4.08)), 'misc', IRON, F); A.add(lathe('lb', [(.12, -.06), (.13, -.18), (.08, -.28), (.001, -.31)], 10 if lv else 6, None, 'Z', (0, -.62, 4.08)), 'lamp_glow', (1, 1, 1), F)
    # карниз, парапет
    A.box((2 * X - 1.4, .62, .30), (0, -.10, H - 1.02), 'stone', (1.1, 1.03, .92), .03); A.box((2 * X - 1.4, 1.15, .24), (0, .42, H + .10), 'stone', (1.1, 1.03, .92), .03)
    for i in range(int((2 * X - 3) / .8) if lv else 0): A.box((.26, .30, .30), (-X + 1.7 + i * .8 + .1, -.13, H - 1.30), 'stone', (1.02, .96, .86), .02)
    # дата
    A.box((2.3, .10, .72), (0, -.05, H - .46), 'stone', (1.15, 1.10, 1.0), .02) if 0 else None
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = '1934'; cu.size = .62; cu.extrude = .03; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 2; o = link(bpy.data.objects.new('t', cu)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); o = link(bpy.data.objects.new('t', me)); xform(o, Matrix.Translation((0, -.035, H - .45)) @ Matrix.Rotation(rad(90), 4, 'X')); A.add(o, 'misc', (.16, .13, .10))
    # плющ сверху и по крылу
    r = A.r; pv = [V((x, -.18 - .1 * r.random(), H + .30 - abs(r.gauss(0, .55)))) for x in [r.uniform(-X + 1, -2.5) for _ in range(34)] + [r.uniform(5.5, X - 1) for _ in range(12)]] + [V((-X - r.uniform(.2, 3.5), .0 - .1 * r.random(), 0)) for _ in range(20)]
    for i, p in enumerate(pv):
        if p.z == 0: d = -X - p.x; p.z = (7.4 if d < 2.1 else 5.7 if d < 4 else 4.0) + .25 - abs(r.gauss(0, .9))
    A.vine(pv, .8, 6, (0, -1, -.6), (2, 2, 3))
    return A.build('tunnel_portal', 1.4)

def viaduct(lv):
    """Секция каменного виадука 12 м: арка 9.4 м, опоры до −36 м, карниз на модульонах. Верх полотна y=0, стыкуется по Z."""
    A = Arch(lv, 11); X, sp, zs, R, Z = 7.7, 4.7, -6.6, 4.7, -36.; n = 20 if lv else 10; T = Matrix.Rotation(rad(90), 4, 'Z')
    c = stain(A, (.98, .93, .85), Z, None, .5); e = [(-sp, Z), (-sp, -22), (-sp, -12)] + ell(sp, zs, R, n) + [(sp, -12), (sp, -22), (sp, Z)]
    o = [(-6, Z), (-6, -22), (-6, -12)] + [(-6 + 12 * i / n, zs if i in (0, n) else -.45) for i in range(n + 1)] + [(6, -12), (6, -22), (6, Z)]; o[3 + 1] = (-6, -.45); o[3 + n - 1] = (6, -.45)
    A.ring(e, o, -X, X, 'stone', c, T, True, None, False, cut=2.4 if lv else 6)
    A.box((2 * X + .02, 12, .45), (0, 0, -.225), 'stone', c, 0)
    for sd in (-1, 1):
        Q = T if sd > 0 else Matrix.Rotation(rad(-90), 4, 'Z'); A.voussoirs(ell(sp, zs, R, 21 if lv else 11), .62, -X - .09, -X + .02, Q, (1.10, 1.03, .92), 1.35)
        A.box((.42, 12, .30), (sd * (X + .12), 0, -.17), 'stone', (1.10, 1.03, .92), 0); A.box((.26, 12, .16), (sd * (X + .05), 0, -.72), 'stone', (1.05, .98, .88), 0)
        for i in range(12 if lv else 0): A.box((.36, .30, .30), (sd * (X + .12), -5.5 + i, -.47), 'stone', (1.0, .94, .84), .02)
        # полупилястры на стыках, уширяются книзу
        for y in (-1, 1):
            yy = y * 5.55
            for z0, z1, w, d in ((-.80, -7.2, .9, .34), (-7.2, -18, .9, .62), (-18, -36, .9, .95)):
                k = 3 if lv else 1
                for i in range(k): a, b = z0 + (z1 - z0) * i / k, z0 + (z1 - z0) * (i + 1) / k; A.box((d, w, a - b), (sd * (X + d / 2 - .01), yy, (a + b) / 2), 'stone', c, 0)
            for z, d in ((-7.2, .74), (-18, 1.08)): A.box((d, .9, .24), (sd * (X + d / 2 - .01), yy, z), 'stone', (1.08, 1.01, .9), 0)
    # импосты под пятами арки
    for y in (-1, 1): A.box((2 * X + .3, .22, .34), (0, y * (sp + .02), zs - .15), 'stone', (1.08, 1.01, .9), .02 if lv else 0); A.box((2 * X + .16, .62, 18), (0, y * (sp + .15), -27), 'stone', c, 0)
    return A.build('viaduct', 1.6)

for f, kind, tex, ex in ((lamp_post, 'pole', 256, {'light': [0, 4.35, 1.42]}), (power_pole, 'pole', 256, {'wires': [[x, round(z + .06, 2), .15] for x, z in W_]}), (tunnel_portal, 'building', 512, {}), (viaduct, 'building', 512, {'step_z': 12})):
    if f.__name__ not in only: continue
    arch._T.clear(); reset(); glow(); hi = f(1); lo = f(0); export(f.__name__, hi, kind, f.__doc__.strip(), lo, tex=tex, q=62, extra=ex)
