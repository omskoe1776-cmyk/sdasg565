import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from arch import *
import arch
only = os.environ.get('ONLY', 'gull,umbrella_beach,kiosk').split(',')
CR, OR, TE = (.80, .74, .62), (.66, .17, .035), (.05, .24, .26); WD = (.34, .20, .10)
def loft(name, rings, cap=True):
    n = len(rings[0]); vs = [p for r in rings for p in r]; fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    if cap: fs += [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]
    o = mesh_obj(name, vs, fs); recalc(o); return o

def gull(lv):
    """Чайка в полёте, размах 1.35 м. Узлы body, wing_L, wing_R: махать поворотом крыльев вокруг оси Z (вперёд)."""
    A = Arch(lv, 1); W = (.86, .85, .82); G = (.10, .115, .135); K = (.035, .035, .04); n = 12 if lv else 6
    st = [(-.315, .012, .010, .030), (-.29, .026, .027, .032), (-.255, .040, .044, .034), (-.215, .043, .046, .030), (-.17, .046, .050, .018), (-.10, .066, .068, .002), (-.01, .078, .078, -.006), (.09, .066, .062, .002), (.18, .040, .036, .014), (.25, .022, .016, .020)]
    def bc(p, nn): return V(G) if p.z > .035 and -.10 < p.y < .14 else V(W)
    A.add(loft('b', [[(rx * math.cos(2 * math.pi * j / n), y, z + rz * math.sin(2 * math.pi * j / n)) for j in range(n)] for y, rx, rz, z in st]), 'misc', bc)
    A.add(loft('bk', [[(r * .7 * math.cos(a), y, z + r * math.sin(a)) for a in [2 * math.pi * j / 6 for j in range(6)]] for y, r, z in ((-.305, .013, .028), (-.345, .010, .025), (-.372, .009, .020), (-.385, .002, .008))]), 'misc', (.80, .42, .04))
    for sd in (-1, 1): A.add(lathe('e', [(.001, .004), (.006, .003), (.008, -.003)], 6, None, 'X', (sd * .0385, -.268, .046)) if sd > 0 else xform_(lathe('e', [(.001, .004), (.006, .003), (.008, -.003)], 6, None, 'X'), Matrix.Translation((-.0385, -.268, .046)) @ Matrix.Rotation(math.pi, 4, 'Z')), 'misc', K); A.add(tube('ft', [(sd * .022, .10, -.045), (sd * .024, .20, -.022), (sd * .026, .245, -.018)], .006, None, 4), 'misc', (.62, .34, .10))
    vs = []; k = 7 if lv else 4
    for i in range(k): a = rad(-24 + 48 * i / (k - 1)); vs += [(.014 * (i / (k - 1) * 2 - 1), .20, .020), (math.sin(a) * .20, .20 + math.cos(a) * .165, .022 + .004 * (i % 2))]
    A.add(two_sided('tl', vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k - 1)], .006), 'misc', W); out = A.build('body', .15)
    for sd, nm in ((1, 'wing_L'), (-1, 'wing_R')):
        A = Arch(lv, 2); T = [(0, -.105, .085, .000, .017), (.10, -.125, .075, .030, .016), (.22, -.155, .055, .055, .013), (.31, -.165, .040, .058, .011), (.42, -.130, .055, .046, .008), (.53, -.065, .075, .026, .006), (.61, .010, .095, .008, .004), (.655, .075, .110, -.004, .002)]
        if not lv: T = T[::2] + T[-1:]
        R = [[(sd * x, a + (b - a) * t, z + th * h) for t, h in ((0, 0), (.12, .8), (.4, 1), (1, .0), (.4, -.35), (.12, -.5))] for x, a, b, z, th in T]
        def wc(p, nn, sd=sd):
            x = abs(p.x); tr = p.y > interp(x, [(q[0], q[2]) for q in T]) - .012
            return V(K) if x > .46 else V(W) if nn.z < 0 or tr else V(G)
        A.add(loft('w', R), 'misc', wc)
        if lv:   # маховые перья ступенькой
            for i in range(6): t = i / 5; x = .47 + .16 * t; y = .06 + .05 * t; A.add(loft('f', [[(sd * (x + (.030 if q else -.030) * (1 - .62 * e) + .085 * e), y - .045 + .078 * e * (1 + .1 * t), interp(x, [(q_[0], q_[3]) for q_ in T]) + s_ * .0015 - .006 - .001 * i) for q, s_ in ((0, -1), (1, -1), (1, 1), (0, 1))] for e in (0, .6, 1)]), 'misc', K)
        o = A.build(nm, .15)[0]; o.location = (sd * .045, -.02, .030); out.append(o)
    return out
def xform_(o, M): xform(o, M); return o

def umbrella_beach(lv):
    """Пляжный зонт с лежаком и полотенцем."""
    A = Arch(lv, 3); T = Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(rad(9), 4, 'Y') @ Matrix.Rotation(rad(-5), 4, 'X'); H = 2.25; n = 8; sub = 6 if lv else 2; R = 1.28
    A.add(tube('p', [(0, 0, -.35), (0, 0, 1.1), (0, 0, H + .03)], .021, None, 10 if lv else 6), 'misc', (.62, .46, .28), T); A.add(lathe('kn', [(.026, 0), (.034, .02), (.024, .05), (.032, .075), (.001, .11)], 10, None, 'Z', (0, 0, H)), 'misc', WD, T); A.add(lathe('cl', [(.022, 0), (.034, .005), (.034, .10), (.022, .105)], 10, None, 'Z', (0, 0, 1.08)), 'misc', (.55, .54, .52), T)
    def pt(a, r, lo):   # между спицами ткань провисает
        k = abs(((a / (2 * math.pi) * n) % 1) * 2 - 1); return V((math.cos(a) * r * (1 - .055 * (1 - k ** 2) * r / R), math.sin(a) * r * (1 - .055 * (1 - k ** 2) * r / R), H - .50 * (r / R) ** 1.75 - .02 * (1 - k ** 2) * r / R - lo))
    rr = (0.03, .35, .7, 1.0, R) if lv else (.03, .7, R)
    for g in range(n):
        vs = []; m = len(rr) + 2
        for i in range(sub + 1):
            a = 2 * math.pi * (g + i / sub) / n; vs += [pt(a, r, 0) for r in rr]; e = pt(a, R + .012, 0); q = i / sub; vs += [e - V((0, 0, .07)), e - V((0, 0, .13 + .045 * math.sin(math.pi * q)))]
        A.add(two_sided('c', vs, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(sub) for j in range(m - 1)], .006), 'misc', (CR, OR)[g % 2], T)
        a = 2 * math.pi * g / n; A.add(tube('r', [pt(a, r, .016) for r in rr], .006, None, 4), 'misc', (.60, .58, .55), T)
        if lv: A.add(tube('s', [V((math.cos(a) * .03, math.sin(a) * .03, 1.55)), pt(a, .72, .02)], .005, None, 4), 'misc', (.60, .58, .55), T)
    # лежак: рама, рейки, поднятая спинка
    L = Matrix.Translation((.95, .1, 0)) @ Matrix.Rotation(rad(6), 4, 'Z'); wc = lambda k: tuple(q * k for q in (.46, .29, .15)); r = A.r
    for x in (-.31, .31):
        A.box((.045, 1.95, .075), (x, 0, .30), 'misc', wc(.9), .008, L)
        for y in (-.80, .30, .85): A.box((.055, .055, .32), (x * .97, y, .12), 'misc', wc(.8), .006, L)
    for i in range(12 if lv else 5): k = 12 if lv else 5; A.box((.64, 1.14 / k - .018, .018), (0, -.92 + 1.14 * (i + .5) / k, .347), 'misc', wc(r.uniform(.85, 1.15)), 0, L)
    B_ = L @ Matrix.Translation((0, .24, .35)) @ Matrix.Rotation(rad(38), 4, 'X')
    for i in range(8 if lv else 4): k = 8 if lv else 4; A.box((.60, .74 / k - .018, .018), (0, .74 * (i + .5) / k, 0), 'misc', wc(r.uniform(.85, 1.15)), 0, B_)
    for x in (-.27, .27): A.box((.035, .74, .04), (x, .37, -.03), 'misc', wc(.8), 0, B_); A.add(tube('pr', [B_ @ V((x, .50, -.04)), L @ V((x, .80, .30))], .012, None, 5), 'misc', wc(.7))
    # полотенце поверх лежака и подушка
    N = 26 if lv else 9; w = .25; q = [(-.98, .13), (-.965, .30), (-.94, .362), (-.4, .364), (.20, .364), (.30, .42), (.80, .81), (.845, .835)]; q = smooth_path([(0, y, z) for y, z in q], 4)
    for j in range(5): x0, x1 = -w + 2 * w * j / 5, -w + 2 * w * (j + 1) / 5; vs = [V((x, p[1], p[2] + .004 * math.sin(p[1] * 9 + x * 11))) for p in q for x in (x0, x1)]; A.add(two_sided('tw', vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(q) - 1)], .010), 'misc', (TE, CR, (.62, .40, .10), CR, TE)[j], L)
    # сланцы, корзина
    for x, a in ((.50, 12), (.63, -8)): A.box((.095, .25, .022), (x, -.75, .012), 'misc', OR, .008 if lv else 0, L, (0, 0, rad(a)))
    A.add(lathe('bs', [(.001, .01), (.13, .01), (.17, .24), (.175, .25), (.155, .25), (.12, .05), (.001, .05)], 14 if lv else 7, None, 'Z', (-.42, -.35, 0)), 'misc', (.52, .36, .17)); A.add(tube('hn', smooth_path([(-.58, -.35, .24), (-.55, -.35, .42), (-.42, -.35, .48), (-.29, -.35, .42), (-.26, -.35, .24)], 3), .009, None, 5), 'misc', (.40, .25, .12)); A.add(rbox('tw', (.18, .12, .12), (-.43, -.36, .27), None, .03, 2, (0, .2, .4)), 'misc', (.75, .70, .60))
    return A.build('umbrella_beach', .7)

def txt(A, s_, size, M4, col):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s_; cu.size = size; cu.extrude = .012; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 2 if A.lv else 1; o = link(bpy.data.objects.new('t', cu)); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); o = link(bpy.data.objects.new('t', me)); o.data.materials.clear(); xform(o, M4 @ Matrix.Rotation(rad(90), 4, 'X')); A.add(o, 'misc', col)

def kiosk(lv):
    """Пляжный киоск из досок: прилавок, лимонад, фрукты, гирлянда, стулья. Окно выдачи смотрит в +Z."""
    A = Arch(lv, 4); r = A.r; X, Y, H = 1.75, 1.15, 2.45; I = Matrix(); b = lambda size, loc, col, bev=0, **k: A.box(size, loc, 'misc', col, bev, None, **k)
    pc = lambda base, k=.12: tuple(q * r.uniform(1 - k, 1 + k) for q in base); PA = (.74, .70, .61)
    b((2 * X + .5, 2 * Y + .9, .14), (0, -.2, .07), (.40, .27, .16))
    for i in range(17 if lv else 6): k = 17 if lv else 6; w = (2 * X + .56) / k; b((w - .012, 2 * Y + .96, .03), (-X - .28 + w * (i + .5), -.2, .155), pc((.44, .30, .18)))
    for x in (-X, X):
        for y in (-Y, Y): b((.10, .10, H + (.32 if y < 0 else 0)), (x, y, .15 + (H + (.32 if y < 0 else 0)) / 2), TE, .008)
    # стены: горизонтальная доска внахлёст
    np_ = 15 if lv else 5
    for i in range(np_):
        h = (H - .02) / np_; z = .17 + h * (i + .5); ta = (rad(-5), 0, 0)
        b((2 * X - .1, .022, h + .012), (0, Y, z), pc(PA, .06), rot=(rad(5), 0, 0))
        for sd in (-1, 1): b((.022, 2 * Y - .1, h + .012), (sd * X, 0, z), pc(PA, .06), rot=(0, rad(-5 * sd), 0))
        if z < 1.0: b((2 * X - .1, .022, h + .012), (0, -Y, z), pc(TE, .10), rot=ta)
    b((2 * X - .1, .04, .42), (0, -Y, 2.70), TE, .008)
    for sd in (-1, 1): b((.022, 2 * Y - .1, .2), (sd * X, 0, H + .20), PA, 0, rot=(rad(-3.8), 0, 0))
    b((2 * X - .12, 2 * Y - .1, .02), (0, 0, .18), (.24, .16, .10))
    # прилавок и крыша
    b((2 * X + .25, .52, .055), (0, -Y - .10, 1.10), (.42, .25, .12), .012); b((2 * X - .1, .05, .06), (0, -Y - .02, 1.04), CR)
    for x in (-1.3, 0, 1.3): b((.05, .26, .05), (x, -Y - .15, .97), (.42, .25, .12), rot=(rad(-40), 0, 0))
    n = 13 if lv else 5
    for i in range(n): w = (2 * X + .7) / n; b((w - .01, 2 * Y + .75, .035), (-X - .35 + w * (i + .5), .0, H + .345), pc((.38, .27, .17), .16), rot=(rad(-5.2), 0, 0))
    for y, z in ((-Y - .37, H + .345 + .137), (Y + .37, H + .345 - .137)): b((2 * X + .74, .03, .13), (0, y, z - .02), TE, .006)
    A.awning(Matrix.Translation((0, -Y - .03, 0)), 0, 2.50, 2 * X + .1, OR, CR, 1.05, .36)
    # вывеска
    b((2.3, .05, .46), (0, -Y - .50, 3.10), CR, .012); b((2.38, .03, .54), (0, -Y - .485, 3.10), TE, .012); txt(A, 'LIMONADA', .33, Matrix.Translation((0, -Y - .53, 3.09)), OR)
    for x in (-.8, .8): b((.05, .05, .5), (x, -Y - .44, 2.88), TE)
    # полки, бутылки, фрукты
    cols = [(.72, .50, .05), (.62, .14, .03), (.10, .30, .16), (.70, .62, .40), (.45, .05, .06)]
    for z in (1.35, 1.80): 
        b((2 * X - .3, .26, .03), (0, Y - .17, z), (.40, .26, .14))
        for i in range(17 if lv else 7): x = -X + .30 + i * (2 * X - .6) / (16 if lv else 6); c = cols[(i // 3 + int(z)) % 5]; A.add(lathe('bt', [(.034, 0), (.036, .02), (.036, .15), (.014, .20), (.013, .26), (.001, .262)], 8 if lv else 4, None, 'Z', (x, Y - .17 + r.uniform(-.03, .03), z + .015)), 'misc', c)
    for k, (x, c) in enumerate(((-1.30, (.80, .28, .02)), (-.82, (.80, .62, .05)))):
        b((.42, .30, .11), (x, -Y - .13, 1.185), (.50, .34, .18), 0)
        for i in range(14 if lv else 6): A.add(lathe('fr', [(.001, -.042), (.030, -.030), (.043, 0), (.030, .030), (.001, .042)], 7 if lv else 5, None, 'Z', (x - .15 + .075 * (i % 5) + .03 * (i // 5 % 2), -Y - .22 + .085 * (i // 5), 1.262 + .012 * (i % 2))), 'misc', pc(c, .15))
    A.add(lathe('jar', [(.001, 0), (.10, 0), (.115, .03), (.115, .24), (.085, .29), (.085, .31), (.001, .315)], 14 if lv else 7, None, 'Z', (.35, -Y - .08, 1.128)), 'misc', (.80, .60, .12)); A.add(lathe('lid', [(.095, .30), (.095, .335), (.02, .35), (.02, .375), (.001, .38)], 12 if lv else 6, None, 'Z', (.35, -Y - .08, 1.128)), 'misc', (.55, .55, .55))
    for i in range(4): A.add(lathe('gl', [(.026, 0), (.034, .11), (.029, .11), (.022, .01)], 8 if lv else 5, None, 'Z', (.58 + i * .085, -Y - .10, 1.128)), 'misc', (.70, .76, .74))
    # меню-доска, стулья, ящик со льдом
    b((.62, .03, .86), (1.32, -Y - .78, .58), (.32, .19, .10), .006, rot=(rad(-14), 0, 0)); b((.52, .01, .74), (1.32, -Y - .80, .585), (.035, .045, .042), 0, rot=(rad(-14), 0, 0)); b((.62, .03, .86), (1.32, -Y - .56, .58), (.32, .19, .10), .006, rot=(rad(14), 0, 0))
    for i, w in enumerate((.34, .40, .30, .38, .26)): b((w, .006, .018), (1.30 - (.40 - w) / 2, -Y - .808 + (.80 - i * .11 - .585) * .25, .80 - i * .11), (.78, .76, .70) if i else OR, 0, rot=(rad(-14), 0, 0))
    for x in (-1.0, -.25):
        o_ = (x, -Y - .72); A.add(lathe('st', [(.001, .76), (.165, .755), (.175, .735), (.165, .71), (.001, .71)], 14 if lv else 7, None, 'Z', (*o_, .0)), 'misc', OR); A.add(lathe('rg', [(.15, .34), (.162, .345), (.15, .35), (.14, .345)], 12 if lv else 6, None, 'Z', (*o_, 0), closed=True), 'misc', IRON)
        for i in range(4): a = rad(45 + 90 * i); A.add(tube('lg', [(o_[0] + math.cos(a) * .11, o_[1] + math.sin(a) * .11, .72), (o_[0] + math.cos(a) * .19, o_[1] + math.sin(a) * .19, .0)], .012, None, 5), 'misc', IRON)
    # гирлянда ламп под навесом
    P = [V((-X + 2 * X * i / 24, -Y - 1.06, 2.30 - .10 * abs(math.sin(math.pi * i / 8)))) for i in range(25)]; A.add(tube('gw', P if lv else P[::4], .006, None, 3), 'misc', IRON)
    for i in range(1, 24, 2): A.add(lathe('gb', [(.012, 0), (.030, -.04), (.024, -.07), (.001, -.08)], 7 if lv else 4, None, 'Z', P[i]), 'lamp_glow')
    A.pot(-X - .02, -Y - .62, .17); 
    # спасательный круг и доска для сёрфинга на боковой стене
    for i in range(8): A.add(tube('lb', [(X + .06, -.25 + .27 * math.cos(a), 1.55 + .27 * math.sin(a)) for a in [2 * math.pi * (i + j / 3) / 8 for j in range(4)]], .055, None, 8 if lv else 5, caps=False), 'misc', (CR, OR)[i % 2])
    S_ = Matrix.Translation((-X - .16, .25, 1.18)) @ Matrix.Rotation(rad(7), 4, 'Y') @ Matrix.Rotation(rad(-4), 4, 'X'); T = [(-1.02, .02), (-.98, .10), (-.80, .19), (-.4, .25), (0, .27), (.5, .24), (.85, .13), (1.02, .02)]
    A.add(loft('sf', [[(s_ * .028 * (1 if w > .05 else .4), w * q, z) for q, s_ in ((-1, 0), (-.6, -1), (.6, -1), (1, 0), (.6, 1), (-.6, 1))] for z, w in T]), 'misc', lambda p, n: V(OR) if abs(p.z - 1.75) < .28 else V((.78, .72, .58)), S_)
    return A.build('kiosk', .8)
for f, kind, ex in ((gull, 'bird', {}), (umbrella_beach, 'prop', {}), (kiosk, 'building', {})):
    if f.__name__ not in only: continue
    arch._T.clear(); reset(); arch.S['lamp_glow'] = (1, 1); arch._T['lamp_glow'] = mat('lamp_glow', (1, .8, .5), 0, .5, emit=(1, .62, .28, 3.0)); hi = f(1); lo = f(0); export(f.__name__, hi, kind, f.__doc__.strip(), lo, tex=256, q=62, extra=ex)
