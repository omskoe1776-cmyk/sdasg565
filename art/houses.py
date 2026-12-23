import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from arch import *
import arch
arch.S['lamp_glow'] = (1, 1)
only = os.environ.get('ONLY', 'a,b,c').split(',')
def glow(): arch._T['lamp_glow'] = mat('lamp_glow', (1, .8, .5), 0, .5, emit=(1, .62, .28, 2.0))

def house_a(lv):
    """Двухэтажный белёный дом: охристые углы, зелёные ставни, балкон, пристройка."""
    A = Arch(lv, 1, (.84, .78, .67)); och = (.60, .35, .11); gr = (.055, .15, .105); x0, x1, y0, y1, H = -4.2, 4.2, -3.2, 3.2, 5.7
    A.plinth(x0, x1, y0, y1, .32)
    w = lambda u, z, **k: dict(u=u, z=z, w=.95, h=1.35, shut=gr, **k)
    A.wall((x0, y0), (x1, y0), .3, H, [w(1.55, 1.05, box=1), dict(u=4.2, z=.34, w=1.15, h=2.45, kind='door', door=gr, surr=.17, surrm='stone', trim=STONE, cap=1), w(6.85, 1.05, lit=1), w(1.55, 3.75, lit=1), dict(u=4.2, z=3.12, w=1.15, h=2.15, kind='balc', shut=gr, balcony=(2.7, .9), cell=1), w(6.85, 3.75)])
    A.wall((x1, y0), (x1, y1), .3, H, [w(1.7, 3.75), w(4.7, 3.75, lit=1)], gable=(3.2, H + 1.65)); A.wall((x1, y1), (x0, y1), .3, H, [w(1.7, 3.75), w(6.6, 3.75), w(4.2, 1.05)]); A.wall((x0, y1), (x0, y0), .3, H, [w(1.7, 3.75, lit=1), w(4.7, 3.75)], gable=(3.2, H + 1.65))
    A.gable(x0, x1, y0, y1, H, H + 1.65)
    # охристые углы, пояс, цоколь
    c = A.weather(och, .3)
    for x in (x0, x1):
        for y in (y0, y1): A.box((.44, .44, H - .32), (x - math.copysign(.18, x), y - math.copysign(.18, y), (H + .30) / 2), 'stucco', c, .012)
    A.box((x1 - x0 + .02, .07, .20), (0, y0 - .02, 3.0), 'stucco', c, .01) if 0 else None
    for y in (y0, y1): A.box((x1 - x0 + .1, .10, .14), (0, y - math.copysign(.0, y), H - .30), 'misc', WHITE, .02); A.box((x1 - x0 - .4, .05, .55), (0, y, .58), 'stucco', c, .012)
    for x in (x0, x1): A.box((.05, y1 - y0 - .4, .55), (x, 0, .58), 'stucco', c, .012)
    # пристройка слева с односкатной крышей
    a0 = x0 - 2.7; A.plinth(a0, x0, -2.2, 2.6, .32); A.wall((a0, -2.2), (x0, -2.2), .3, 2.45, [dict(u=1.3, z=1.05, w=1.1, h=1.0, lit=1, trim=och)]); A.wall((x0, 2.6), (a0, 2.6), .3, 2.45); A.wall((a0, 2.6), (a0, -2.2), .3, 2.45, [dict(u=2.4, z=.34, w=.9, h=1.95, kind='door', door=(.10, .17, .13))])
    A.slope((a0 - .3, 2.85, 2.40), (a0 - .3, -2.45, 2.40), (x0, -2.45, 3.45), (x0, 2.85, 3.45))
    for y, q in ((-2.2, 1), (2.6, -1)):
        p = [(a0, y, 2.45), (x0, y, 2.45), (x0, y, 3.44), (a0, y, 2.50)]; A.add(quad('g', p if q > 0 else p[::-1], None), 'stucco', A.weather(A.wall_c))
    A.ridge((a0 - .3, -2.45, 2.44), (x0, -2.45, 3.49), .085); A.chimney(2.6, 1.1, H + .3, H + 2.05); A.pipe(x1 - .55, y0 - .09, H - .35); 
    A.box((1.9, .75, .17), (0, y0 - .40, .085), 'stone', STONE, .02); A.box((1.5, .40, .16), (0, y0 - .24, .25), 'stone', STONE, .02)
    F = Matrix.Translation((x0, y0, 0)); A.lamp(F, 5.15, 2.45); A.pot(-1.15, y0 - .38); A.pot(1.2, y0 - .36, r=.26, h=.42)
    # бугенвиллия по углу дома
    r = A.r; vp = [V((x0 + .15 + .55 * math.sin(i * .9) * min(1, i / 9) + i * .05, y0 - .16, .2 + i * .27)) for i in range(18)] + [V((x0 + .9 + i * .28, y0 - .2, 4.95 + .15 * math.sin(i * 1.3))) for i in range(8)]
    A.add(tube('vs', smooth_path(vp[:18:3], 4), .035, None, 5), 'misc', (.17, .11, .07)); A.vine(vp, .50, 7); A.vine([p + V((r.uniform(-.35, .5), 0, r.uniform(-.2, .3))) for p in vp[6:]], .46, 6, cells=(0, 1, 2, 3))
    return A.build('house_a')

def house_b(lv):
    """Терракотовый дом-терраса: башенка под черепицей, плоская кровля с парапетом, пергола, лестница снаружи."""
    A = Arch(lv, 2, (.74, .40, .25)); bl = (.055, .15, .22); x0, xm, x1, y0, y1 = -4.6, -.6, 4.4, -3.1, 3.1; h1, h2 = 3.35, 6.1
    A.plinth(x0, x1, y0, y1, .28); w = lambda u, z, **k: dict(u=u, z=z, **{**dict(w=1.0, h=1.3, shut=bl, frame=bl), **k})
    A.wall((x0, y0), (xm, y0), .26, h2, [w(1.95, 1.0, lit=1, box=1), w(1.95, 3.85, w=1.15, h=1.35, box=1)], gable=(2.0, h2 + 1.05)); A.wall((xm, y0), (xm, y1), h1, h2, [dict(u=1.6, z=h1 + .06, w=.95, h=2.05, kind='door', door=bl), w(4.4, 4.25, w=.8, h=1.0)]); A.wall((xm, y1), (x0, y1), .26, h2, [w(2.0, 3.9), w(2, 1.0)], gable=(2.0, h2 + 1.05)); A.wall((x0, y1), (x0, y0), .26, h2, [w(1.5, 3.9, lit=1), w(4.5, 3.9), w(3, 1.0)])
    A.gable(x0, xm, y0, y1, h2, h2 + 1.05, 'y')
    pz = h1 + .85
    A.wall((xm, y0), (x1, y0), .26, pz, [dict(u=1.25, z=.30, w=1.1, h=2.2, kind='door', door=bl, surr=.15), w(3.35, .95, w=1.5, h=1.45, lit=1, shut=None)], eave=False); A.wall((x1, y0), (x1, y1), .26, pz, [w(4.6, 1.0)], eave=False); A.wall((x1, y1), (xm, y1), .26, pz, [w(2.4, 1.0)], eave=False)
    # терраса: пол, парапет изнутри, крышка парапета
    A.box((x1 - xm - .1, y1 - y0 - .1, .1), ((x1 + xm) / 2, 0, h1), 'misc', (.42, .22, .13), 0)
    for a, b in (((x1 - .22, y0 + .2), (xm, y0 + .2)), ((x1 - .22, y1 - .2), (x1 - .22, y0 + .2)), ((xm, y1 - .2), (x1 - .22, y1 - .2))): A.wall(a, b, h1 + .04, pz, eave=False)
    for sz, lc in (((x1 - xm + .08, .32, .08), ((x1 + xm) / 2 + .02, y0 + .10, pz + .03)), ((x1 - xm + .08, .32, .08), ((x1 + xm) / 2 + .02, y1 - .10, pz + .03)), ((.32, y1 - y0 - .5, .08), (x1 - .11, 0, pz + .03))): A.box(sz, lc, 'stone', STONE, .02)
    # лестница снаружи справа
    n = 17; sx = x1 + .62; run = .27; ys = y0 - .2
    for i in range(n): zt = h1 * (i + 1) / n; A.box((1.15, run + .02, zt + 1.2 if lv else zt + 1.2), (sx, ys + run * (i + .5), (zt - 1.2) / 2), 'stucco', A.weather((.80, .72, .60)), .01)
    A.box((1.15, y1 - ys - n * run, h1 + 1.2), (sx, (ys + n * run + y1) / 2, (h1 - 1.2) / 2), 'stucco', A.weather((.80, .72, .60)), .01); A.rail(Matrix(), [(sx + .52, ys + .1, .15), (sx + .52, ys + n * run, h1), (sx + .52, y1 - .05, h1), (sx - .5, y1 - .05, h1)], .95, .16)
    # пергола
    px0, px1, py = xm + .1, x1 - .1, y0 - 2.4
    for x in (px0, (px0 + px1) / 2, px1): A.box((.34, .34, 2.75), (x, py, .975 + .0), 'stucco', A.weather((.82, .76, .66)), .02); A.box((.42, .42, .07), (x, py, 2.37), 'stone', STONE, .015)
    for y in (py, y0 - .05): A.box((px1 - px0 + .7, .13, .16), ((px0 + px1) / 2, y, 2.49), 'misc', WOOD, .012)
    for i in range(12): A.box((.07, 2.95, .13), (px0 - .15 + (px1 - px0 + .3) * i / 11, y0 - 1.25, 2.62), 'misc', tuple(c * A.r.uniform(.8, 1.3) for c in WOOD), .008, None, (0, 0, A.r.uniform(-.012, .012)))
    A.box((px1 - px0 + 1.0, 2.9, .5), ((px0 + px1) / 2, y0 - 1.45, -.17), 'stone', STONE, .03)
    vp = [V((px1 + .15 * math.sin(i), py - .1, .2 + i * .33)) for i in range(8)] + [V((px1 - A.r.uniform(0, 4.6), py + A.r.uniform(-.2, 2.1), 2.80 + A.r.uniform(-.05, .15))) for _ in range(26)] + [V((px1 - i * .42, py - .16, 2.62 + .1 * math.sin(i * 2))) for i in range(11)]
    A.add(tube('vs', smooth_path([p + V((-.05, -.12, 0)) for p in vp[:8:2]], 3), .04, None, 5), 'misc', (.17, .11, .07)); A.vine(vp, .52, 8, (0, -.4, 1), cells=(0, 1, 1, 3))
    # стол, лавки, горшки, бак
    tz = .08; A.box((1.7, .8, .06), (2.2, y0 - 1.5, tz + .75), 'misc', (.33, .19, .10), .01)
    for x in (1.5, 2.9): A.box((.08, .7, .74), (x, y0 - 1.5, tz + .37), 'misc', (.28, .16, .08), .008)
    for y in (-.75, .75): A.box((1.6, .28, .05), (2.2, y0 - 1.5 + y, tz + .45), 'misc', (.33, .19, .10), .008); [A.box((.07, .24, .43), (x, y0 - 1.5 + y, tz + .215), 'misc', (.28, .16, .08), 0) for x in (1.6, 2.8)]
    A.pot(-.25, y0 - .4, tz); A.pot(1.55, y0 - .35, tz, .2, .3); A.pot(x1 - .7, y0 + .75, h1 + .05); A.pot(x1 - .75, y0 + 1.5, h1 + .05, .18, .3); A.lamp(Matrix.Translation((xm, y0, 0)), .35, 2.1); A.chimney(-3.6, 1.4, h2 + .2, h2 + 1.5, .55, .5)
    # бельё на террасе
    A.add(tube('ln', [(xm, .6, h1 + 2.0), (x1 - .4, .6, h1 + 1.85)], .006, None, 3), 'misc', (.5, .5, .5)); A.add(tube('lp', [(x1 - .4, .6, h1), (x1 - .4, .6, h1 + 1.95)], .03, None, 6), 'misc', WOOD)
    for x, ww, hh, cc in ((.5, .8, 1.05, (.78, .75, .68)), (1.45, .55, .7, (.16, .30, .38)), (2.15, .7, 1.1, (.80, .77, .70)), (3.05, .5, .65, (.70, .30, .16))):
        vs = [(x + ww * i / 6, .6 + .03 * math.sin(i * 1.7) * j / 3 + .06 * j / 3, h1 + 1.96 - .03 * x - hh * j / 3) for j in range(4) for i in range(7)]; f = [(j * 7 + i, j * 7 + i + 1, j * 7 + i + 8, j * 7 + i + 7) for j in range(3) for i in range(6)]; o = two_sided('cl', vs, f); A.add(o, 'misc', cc)
    return A.build('house_b')

def house_c(lv):
    """Узкий трёхэтажный дом рыбацкого посёлка: лавка с маркизой, балконы, фронтон к улице."""
    A = Arch(lv, 3, (.82, .55, .20)); rd = (.30, .055, .035); x0, x1, y0, y1, H = -2.7, 2.7, -3.7, 3.7, 8.7
    A.plinth(x0, x1, y0, y1, .25); w = lambda u, z, **k: dict(u=u, z=z, **{**dict(w=.95, h=1.4, shut=rd), **k})
    st = []
    A.wall((x0, y0), (x1, y0), .23, H, [dict(u=1.75, z=.62, w=2.1, h=1.75, kind='shop', lit=1, nv=2, nh=0, surr=.12, frame=(.04, .09, .10), awn=((.60, .09, .05), (.80, .75, .64))), dict(u=4.25, z=.28, w=1.05, h=2.42, kind='door', door=(.04, .10, .11), surr=.14), dict(u=1.45, z=3.42, w=1.0, h=2.15, kind='balc', shut=rd, lit=1), dict(u=3.95, z=3.42, w=1.0, h=2.15, kind='balc', shut=rd, cell=0), w(1.45, 6.45, box=1), w(3.95, 6.45, lit=1, box=1)], gable=(2.7, H + 1.45))
    A.wall((x1, y0), (x1, y1), .23, H, [w(1.7, 3.9), w(5.4, 3.9), w(1.7, 6.5, lit=1), w(5.4, 6.5)]); A.wall((x1, y1), (x0, y1), .23, H, [w(1.45, 3.9), w(3.95, 3.9), w(2.7, 6.5)], gable=(2.7, H + 1.45)); A.wall((x0, y1), (x0, y0), .23, H, [w(2.0, 3.9), w(5.7, 3.9, lit=1), w(2, 6.5), w(5.7, 6.5)])
    A.gable(x0, x1, y0, y1, H, H + 1.45, 'y'); M = Matrix.Translation((x0, y0, 0)); A.balcony(M, 2.7, 3.40, 4.6, .8)
    for x in (x0, x1):
        for y in (y0, y1): A.box((.34, .34, H - .28), (x - math.copysign(.14, x), y - math.copysign(.14, y), (H + .2) / 2), 'misc', (.80, .74, .62), .012)
    for z in (3.10, 6.05): 
        for y in (y0, y1): A.box((x1 - x0 + .06, .12, .13), (0, y, z), 'misc', WHITE, .02)
        for x in (x0, x1): A.box((.12, y1 - y0 + .06, .13), (x, 0, z), 'misc', WHITE, .02)
    # круглое слуховое окно во фронтоне
    A.add(lathe('oc', [(.27, -.02), (.40, -.05), (.41, .0), (.41, .03)], 20 if lv else 10, None, 'Y', (0, y0 - .01, H + .45)), 'misc', WHITE); g = lathe('og', [(.001, 0), (.29, 0)], 16, None, 'Y', (0, y0 - .012, H + .45)); recalc(g); g.data.flip_normals() if g.data.polygons[0].normal.y > 0 else None; A.add(g, 'misc', (.03, .04, .05)); A.box((.03, .03, .56), (0, y0 - .03, H + .45), 'misc', WHITE, 0); A.box((.56, .03, .03), (0, y0 - .03, H + .45), 'misc', WHITE, 0)
    # вывеска-рыба на кронштейне
    A.add(tube('sg', [(x1 - .28, y0, 3.02), (x1 - .28, y0 - .95, 3.02)], .016, None, 5), 'misc', IRON); fs = [(0, 0), (.10, .10), (.26, .13), (.42, .08), (.52, .02), (.66, .13), (.62, 0), (.66, -.13), (.52, -.02), (.42, -.08), (.26, -.13), (.10, -.10)]
    o = mesh_obj('fish', [(x1 - .28 + q, y0 - .90 + a, 2.72 + b) for q in (-.02, .02) for a, b in fs], [tuple(range(12)), tuple(range(12, 24))[::-1]] + [(i, (i + 1) % 12, (i + 1) % 12 + 12, i + 12) for i in range(12)], smooth=False); recalc(o); A.add(o, 'misc', (.10, .28, .34))
    for q in (.2, .5): A.add(tube('ch', [(x1 - .28, y0 - .9 + q, 3.02), (x1 - .28, y0 - .9 + q, 2.80)], .006, None, 3), 'misc', IRON)
    # ящики с рыбой/фруктами у витрины
    for i, (x, zz, cc) in enumerate(((-1.75, 0, (.75, .28, .04)), (-1.05, 0, (.70, .52, .06)), (-.40, 0, (.28, .34, .08)))):
        T = Matrix.Translation((x, y0 - .62, .42)) @ Matrix.Rotation(rad(22), 4, 'X'); A.box((.60, .46, .16), (0, 0, 0), 'misc', (.42, .27, .14), .008, T)
        for a in range(5 if lv else 0):
            for b in range(4): A.add(lathe('fr', [(.001, -.055), (.05, -.02), (.055, .015), (.001, .06)], 6, None, 'Z', (-.22 + a * .11, -.16 + b * .107, .10 + A.r.uniform(0, .015))), 'misc', tuple(c * A.r.uniform(.8, 1.15) for c in cc), T)
        for q in (-.24, .24): A.box((.05, .05, .42), (x + q, y0 - .75, .19), 'misc', WOOD, 0); A.box((.05, .05, .50), (x + q, y0 - .45, .24), 'misc', WOOD, 0)
    A.box((1.5, .55, .2), (1.55, y0 - .3, .10), 'stone', STONE, .02); A.pipe(x0 + .42, y0 - .08, H - .1); A.lamp(M, 3.38, 2.75); A.chimney(1.5, 1.6, H + .2, H + 1.9); A.pot(2.35, y0 - .35)
    A.vine([V((x0 + .3 + i * .45, y0 - .72, 3.55 + .1 * math.sin(i * 2))) for i in range(5)], .40, 3, (0, -1, .2))
    # антенна
    A.add(tube('an', [(1.5, 1.6, H + 2.2), (1.5, 1.6, H + 3.3)], .014, None, 4), 'misc', IRON); [A.add(tube('ae', [(1.5 - q, 1.6 + .08 * i, H + 3.0 + i * .0), (1.5 + q, 1.6 + .08 * i, H + 3.0)], .007, None, 3), 'misc', IRON) for i, q in enumerate((.35, .3, .25, .2))] if lv else None
    return A.build('house_c')
for k, f in (('a', house_a), ('b', house_b), ('c', house_c)):
    if k not in only: continue
    arch._T.clear(); reset(); glow(); hi = f(1); lo = f(0)
    export('house_' + k, hi, 'building', f.__doc__.strip() + ' Фасад к +Z. Окна window_lit светятся (emissive), их можно усиливать к закату. Фундамент уходит под землю на 1.6 м.', lo, tex=512, q=62)
