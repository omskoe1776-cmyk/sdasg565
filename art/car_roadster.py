import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from sedan import *
reset()
M = car_mats(paint=(.008, .068, .058), paint2=(.008, .068, .058), rim=(.72, .71, .68)); M['interior'] = mat('interior', (.27, .115, .045), 0, .62)
def wires(M):
    W = Builder(); n = 20
    for q, (r0, h0, r1, h1, tw) in enumerate(((.034, .070, .186, .040, .36), (.034, .070, .186, .040, -.36), (.040, .012, .188, .055, .30), (.040, .012, .188, .055, -.30))):
        for i in range(n): a = 2 * math.pi * (i + .25 * q) / n; b = a + tw; W.add(tube('w', [(h0, r0 * math.cos(a), r0 * math.sin(a)), (h1, r1 * math.cos(b), r1 * math.sin(b))], .0021, M['chrome'], 3))
    o = lathe('kn', [(0, .098), (.016, .096), (.024, .088), (.028, .072), (.036, .066), (.038, .01)], 18, M['chrome'], 'X', sharp=35); recalc(o); W.add(o)
    for sd in (-1, 1): W.add(rbox('ear', (.012, .052, .018), (.090, sd * .034, 0), M['chrome'], .005, 1))
    return W.build('wires')
def bump(B, M, nose, tail):
    pr = [(-.012, -.030), (.006, -.026), (.016, -.008), (.016, .008), (.006, .026), (-.012, .030)]
    xs = (0, .2, .4, .56, .68)
    for y, z, sg in ((lambda x: nose(x, 1) - .055, .385, -1), (lambda x: tail(x, 1) + .055, .455, 1)):
        P = [V((x, y(x), z)) for x in xs] + [V((.765, y(.70) - sg * .10, z)), V((.80, y(.70) - sg * .24, z))]; P = smooth_path(P, 4); P = P if sg < 0 else P[::-1]; P = P[::-1]
        B.add(sweep('bm', pr, P, M['chrome'], sharp=40), mirror=True)
        B.add(rbox('ov', (.045, .055, .15), (.30, y(.3) + sg * .012, z + .02), M['chrome'], .02, 3), mirror=True); B.add(rbox('br', (.03, .12, .03), (.45, y(.45) - sg * .06, z), M['trim'], .004, 1), mirror=True)
    # нижние юбки, чтобы под бампером не было пустоты
def tail_r(B, G, M, loops, gar):
    from carbody import strip
    ch = loops[0][0]; P = [p for p, n in ch]; x1 = max(p.x for p in P); x0 = min(p.x for p in P); z0, z1 = min(p.z for p in P), max(p.z for p in P); e0, e1 = edge_y(ch, 0), edge_y(ch, 1); yf = lambda x: min(e0(x), e1(x)) - .003
    B.add(bucket(ch, .03, M['paint']), mirror=True); B.add(cell(x0 - .004, x1 + .001, z0 - .003, z1 + .003, yf, M['paint'], 1, 6, .0005), mirror=True)
    for x, r, m in ((x1 - .085, .056, 'light_tail'), (x1 - .225, .040, 'lens_amber')):
        y = yf(x) + .012; o = lathe('tr', [(r * 1.2, y - .02), (r * 1.2, y + .006), (r * 1.1, y + .014), (r, y + .010)], 22, M['chrome'], 'Y', (x, 0, (z0 + z1) / 2), sharp=40); recalc(o); B.add(o, mirror=True)
        o = lathe('tl', [(0, y + .034), (r * .5, y + .030), (r * .85, y + .020), (r, y + .008)], 18, M[m], 'Y', (x, 0, (z0 + z1) / 2)); recalc(o); B.add(o, mirror=True)
    ch = gar[0][0]; e0, e1 = edge_y(ch, 0), edge_y(ch, 1); yg = lambda x: min(e0(x), e1(x)) - .003; xx = max(p.x for p, n in ch); B.add(cell(0, xx + .004, z0 - .004, z1 + .004, yg, M['paint'], 1, 6, .0005), mirror=True); plate(B, M, (0, yg(.1) + .014, (z0 + z1) / 2 - .02), 1, 'SOL 163')
def grl(B, M, loops): grille(B, dict(M, trim=M['chrome'], paint=M['chrome'], paint2=M['chrome']), loops, 5)
def det(B, G, M, W, Z4, Z3, tail):
    B.add(rbox('h1', (.022, .12, .018), on_side(W, .40, .735, .012), M['chrome'], .006, 2), mirror=True); o = lathe('lk', [(0, .012), (.012, .010), (.014, -.004)], 12, M['chrome'], 'X', on_side(W, .33, .735, .0)); recalc(o); B.add(o, mirror=True)
    B.add(sweep('mold', [(-.004, -.007), (.006, -.005), (.006, .005), (-.004, .007)], [on_side(W, -.845 + 1.69 * i / 8, .205, -.045) for i in range(9)], M['chrome'], sharp=30), mirror=True)
    # ветровое стекло: гнутое, в хромированной рамке
    b = [V((0, -.80, .872)), V((.30, -.785, .868)), V((.52, -.715, .858)), V((.645, -.610, .848))]; t = [V((0, -.60, 1.165)), V((.27, -.588, 1.160)), V((.47, -.530, 1.145)), V((.585, -.440, 1.120))]
    b, t = smooth_path(b, 5), smooth_path(t, 5); n = len(b)
    for off, fl in ((.002, False), (-.003, True)):
        vs = [p.lerp(q, k) + V((0, -.85, .5)) * (off + .018 * 4 * k * (1 - k)) for p, q in zip(b, t) for k in (0, .25, .5, .75, 1)]; fs = [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(n - 1) for j in range(4)]; G.add(mesh_obj('ws', vs, [f[::-1] for f in fs] if fl else fs, [M['glass']]), mirror=True)
    fr = b + [b[-1].lerp(t[-1], k) for k in (.3, .7)] + t[::-1]; B.add(tube('fr', b, .011, M['chrome'], 6), mirror=True); B.add(tube('fr', smooth_path([b[-1] + V((.0, .0, -.03)), b[-1].lerp(t[-1], .5) + V((.006, 0, 0)), t[-1], *t[::-1][4::5]], 4), .012, M['chrome'], 8), mirror=True)
    B.add(tube('vent', smooth_path([b[-1] + V((.0, .02, .0)), b[-1] + V((-.004, .22, .0)), b[-1].lerp(t[-1], .75) + V((0, .10, 0)), t[-1] + V((0, .005, -.02))], 4), .007, M['chrome'], 6), mirror=True)
    for x in (.34, -.12): p = V((x, -.835, .885)); q = p + V((-.30, .085, .10)); B.add(tube('wa', [p, q], .005, M['chrome'], 5)); B.add(tube('wb', [q + V((-.15, .015, -.055)), q + V((.12, -.0, .055))], .006, M['trim'], 5))
    B.add(rbox('rvm', (.17, .02, .05), (0, -.55, 1.105), M['chrome'], .008, 2))
    # круглые зеркала
    c = V((.80, -.50, .96)); o = lathe('mi', [(0, -.035), (.030, -.030), (.052, -.010), (.056, .006), (.050, .008), (0, .006)], 20, M['chrome'], 'Y', c, sharp=40); recalc(o); B.add(o, mirror=True); B.add(tube('ms', [c + V((-.01, -.01, -.045)), c + V((-.06, 0, -.115))], .007, M['chrome'], 6), mirror=True)
    # хром по кромке салона
    e = smooth_path([V((.655, -.58, .846)), V((.668, 0, .850)), V((.665, .50, .855)), V((.640, .66, .866))], 5); B.add(tube('coam', e, .011, M['interior'], 8), mirror=True)
    # крышка за сиденьями с обтекателями
    sm3 = lambda a: a * a * (3 - 2 * a)
    def dz(x, y): k = max(0, min(1, (1.50 - y) / .84)); return Z4(y) + .012 + .018 * (1 - (x / .64) ** 2) + .125 * math.exp(-((abs(x) - .345) / .135) ** 2) * sm3(k)
    nx, ny = 32, 14; X = [-.655 + 1.31 * i / nx for i in range(nx + 1)]; Y = [.655 + .845 * j / ny for j in range(ny + 1)]
    vs = [(x, .645, .40) for x in X] + [(x, .648, dz(x, .66) - .022) for x in X] + [(x, y, dz(x, y) - (.05 if abs(x) > .65 else 0) - (.02 if j == ny else 0)) for j, y in enumerate(Y) for x in X]; k = nx + 1
    o = mesh_obj('ton', vs, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(ny + 2) for i in range(nx)], [M['paint'], M['interior']]); 
    for f in o.data.polygons: f.material_index = 1 if f.index < nx else 0
    sharp_angle(o, 45); B.add(o)
    # багажная решётка и чемодан
    z = .905; R = [(-.40, 1.62, z), (-.40, 1.96, z - .006), (.40, 1.96, z - .006), (.40, 1.62, z)]
    B.add(tube('rk', smooth_path(R, 1), .009, M['chrome'], 6, closed=True))
    for i in range(5): x = -.26 + i * .13; B.add(tube('rk', [(x, 1.62, z), (x, 1.96, z - .006)], .006, M['chrome'], 5))
    for x in (-.36, .36):
        for y in (1.64, 1.94): B.add(tube('rl', [(x, y, z), (x, y, Z4(y) - .0)], .008, M['chrome'], 5))
    lea = mat('leather', (.20, .075, .030), 0, .55); B.add(rbox('cs', (.56, .29, .15), (0, 1.79, z + .086), lea, .024, 3)); B.add(rbox('cs2', (.565, .295, .008), (0, 1.79, z + .105), M['trim'], .002, 1))
    for x in (-.17, .17): B.add(rbox('st', (.030, .298, .158), (x, 1.79, z + .086), M['trim'], .006, 2)); B.add(rbox('bk', (.022, .008, .03), (x, 1.94, z + .10), M['chrome'], .002, 1))
    # крышка бака, выхлоп
    o = lathe('fc', [(0, .024), (.030, .022), (.040, .014), (.044, 0)], 18, M['chrome'], 'Z', (-.60, 1.66, Z4(1.66) + .004), sharp=40); recalc(o); B.add(o)
sedan('car_roadster', M, 'Открытый родстер 60-х: спицованные колёса, хром, кожа.', lv=2, flare=(.012, .016), lamps=lamps_single, tail_fn=tail_r, grille_fn=grl, detail_fn=det, bump_fn=bump, roof=False, soft=.45, cowl='paint', rear=False, ub=(-1.74, 1.86), ao=1024, track=.700,
      wheel=lambda M, WR: wheel_builder(M, WR, hw=.084, spokes=wires, lugs=0), fy=pl((-1.86, -1.84), (-1.66, -1.64), (-.86, -.84), (.86, .72), (1.66, 1.52), (1.96, 1.76)), fz=pl((.70, .70), (.86, .83)), sc=.93)
