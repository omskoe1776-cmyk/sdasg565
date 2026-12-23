"""Детали машин: оптика, решётка, бамперы, салон, колёса, сборка."""
from common import *

def car_mats(paint, paint2, rim=(.62, .60, .56)):
    return dict(paint=mat('paint', paint, .0, .34, coat=1., coat_rough=.04), paint2=mat('paint2', paint2, 0, .42, coat=.3),
                glass=mat('glass', (.012, .018, .02), 0, .04, alpha=.52, spec=.7), trim=mat('trim', (.018, .018, .019), 0, .55),
                chrome=mat('chrome', (.78, .77, .75), 1, .16), rubber=mat('rubber', (.017, .016, .016), 0, .82),
                rim=mat('rim', rim, .9, .30), interior=mat('interior', (.045, .034, .028), 0, .8),
                light_head=mat('light_head', (.86, .87, .84), .0, .12), light_tail=mat('light_tail', (.30, .006, .005), 0, .12, coat=.7), lens_red=mat('lens_red', (.105, .003, .004), 0, .16, coat=.7),
                lens_amber=mat('lens_amber', (.52, .115, .006), 0, .16, coat=.6), plate=mat('plate', (.80, .79, .74), 0, .4))

def bucket(chain, depth, m, inset=.002):
    """Короб внутрь по контуру + дно."""
    P = [p for p, n in chain]; c = sum(P, V((0, 0, 0))) / len(P); n = len(P)
    sg = -1 if c.y < 0 else 1
    yb = (min if sg > 0 else max)(p.y for p in P) - sg * depth
    a = [p + (c - p).normalized() * inset for p in P]
    b = [V((c.x + (p.x - c.x) * .95 if abs(p.x) > 1e-4 else 0, yb, c.z + (p.z - c.z) * .93)) for p in P]
    vs = a + b; fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))]
    o = mesh_obj('bk', vs, fs, [m]); sharp_angle(o, 40)
    recalc(o, flip=True)
    return o

def pane(chain, off, m, inset=.003):
    P = [p for p, n in chain]; c = sum(P, V((0, 0, 0))) / len(P); n = len(P); nn = sum((q for p, q in chain), V((0, 0, 0))).normalized()
    vs = [c - nn * off]; vs[0] += nn * .004
    for k in (.6, 1): vs += [c + (p - c) * k * (1 - inset * 8) - nn * off + nn * (.003 if k < 1 else 0) for p in P]
    fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
    o = mesh_obj('pane', vs, fs, [m]); bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    if sum((f.normal for f in bm.faces), V((0, 0, 0))).dot(nn) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); return o

def fluted(cx, cz, y, r, m, n=7, sg=-1, amp=.0045):
    """Рифлёное стекло фары: вертикальные цилиндрические линзы, обрезанные кругом."""
    vs = []; fs = []; w = 2 * r / n
    for i in range(n):
        for k in range(5):
            x = -r + w * (i + k / 4); h = math.sqrt(max(r * r - x * x, 1e-8)); d = amp * math.sin(math.pi * k / 4) + .012 * (1 - (x / r) ** 2)
            for q in (-1, -.5, .5, 1): vs.append((cx + x, y + sg * (d * (1 if abs(q) < 1 else .7)), cz + q * h))
        b = i * 20
        for k in range(4):
            for q in range(3): fs.append((b + k * 4 + q, b + k * 4 + 4 + q, b + k * 4 + 5 + q, b + k * 4 + 1 + q))
    o = mesh_obj('fl', vs, fs, [m])
    if sg > 0: o.data.flip_normals()
    return o

def round_lamp(B, M, x, y, z, r, sg=-1, ring='chrome'):
    f = lambda pr: [(a, y + sg * h) for a, h in pr]
    o = lathe('rl', f([(r * 1.16, -.03), (r * 1.16, .006), (r * 1.10, .012), (r * 1.02, .008), (r, -.004)]), 20, M[ring], 'Y', (x, 0, z)); recalc(o)
    B.add(o, mirror=True); B.add(fluted(x, z, y - .001 * sg, r, M['light_head'], sg=sg), mirror=True)

def lamps_front(B, G, M, loops):
    ch = loops[0][0]; P = [p for p, n in ch]
    x0, x1 = min(p.x for p in P), max(p.x for p in P); z0, z1 = min(p.z for p in P), max(p.z for p in P); y = sum(p.y for p in P) / len(P)
    B.add(bucket(ch, .055, M['trim']), mirror=True)
    r = min((z1 - z0) * .43, (x1 - x0) * .225)
    zc = (z0 + z1) / 2
    for i, k in enumerate((.265, .735)): round_lamp(B, M, x0 + (x1 - x0) * k, y + .028 + .022 * (k > .5), zc, r)
    from carbody import strip
    B.add(strip('lb', ch, True, [(-.002, .001), (.003, .004), (.009, .001), (.009, -.012), (-.002, -.012)], M['trim']), mirror=True)
    G.add(pane(ch, .004, M['glass_lamp'] if 'glass_lamp' in M else M['glass']), mirror=True)

def grille(B, M, loops, slats=6):
    ch = loops[0][0]; P = [p for p, n in ch]
    z0, z1 = min(p.z for p in P), max(p.z for p in P); x1 = max(p.x for p in P)
    ed = sorted({(round(p.x, 4), round(p.y, 4)) for p in P if p.z < z0 + .004}) or [(0, min(p.y for p in P)), (x1, max(p.y for p in P))]
    yf = lambda x: interp(x, ed) if len(ed) > 1 else ed[0][1]
    xs = [x1 * k / 6 for k in range(7)]
    b = [(x, yf(x) + .05, z) for z in (z0 - .02, z1 + .02) for x in xs]
    o = mesh_obj('gb', b, [(i, i + 1, i + 8, i + 7) for i in range(6)], [M['trim']]); B.add(o, mirror=True)
    for i in range(slats):
        z = z0 + (z1 - z0) * (i + .5) / slats
        o = sweep('sl', [(-.03, -.004), (.0, -.0055), (.006, -.002), (.006, .003), (0, .005), (-.03, .008)], [V((x, yf(x) + .012, z)) for x in xs], M['paint2'], caps=False)
        B.add(o, mirror=True)
    for x in (x1 * .36, x1 * .70): B.add(rbox('gv', (.006, .02, z1 - z0), (x, yf(x) + .022, (z0 + z1) / 2), M['trim'], .001, 1), mirror=True)
    from carbody import strip
    B.add(strip('gf', ch, loops[0][1], [(-.003, .001), (.001, .0065), (.009, .006), (.011, .001), (.011, -.02), (-.003, -.012)], M['chrome']), mirror=True)
    # эмблема: полусолнце над волнами (своя)
    zc = (z0 + z1) / 2; y0 = yf(0) + .002; r = .040
    o = lathe('em', [(0, y0 - .010), (r * .98, y0 - .010), (r * 1.1, y0 - .007), (r * 1.12, y0 + .01)], 28, M['trim'], 'Y', (0, 0, zc)); recalc(o); B.add(o)
    vs = []; fs = []
    A = [(r * .80 * math.cos(math.pi * i / 14), r * .80 * math.sin(math.pi * i / 14)) for i in range(15)]
    vs = [(x, y0 - .0128, zc + z - .004) for x, z in A]; o = mesh_obj('s', vs, [tuple(range(15))], [M['chrome']], smooth=False)
    if o.data.polygons[0].normal.y > 0: o.data.flip_normals()
    B.add(o)
    for i, w in enumerate((.78, .60, .34)): B.add(rbox('w', (r * 2 * w * .95, .004, .0042), (0, y0 - .0115, zc - .010 - i * .0085), M['chrome'], .001, 1))

def cell(x0, x1, z0, z1, yf, m, ribs=6, nx=4, amp=.006, sg=1):
    prof = []
    for i in range(ribs):
        for k, h in ((0, 0), (.3, .8), (.7, 1), (1, .15)):
            if k == 0 and i: continue
            prof.append(((i + k) / ribs, h))
    vs = []; n = len(prof)
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        for t, h in prof: vs.append((x, yf(x) + sg * h * amp, z0 + (z1 - z0) * t))
    fs = [(i * n + k, (i + 1) * n + k, (i + 1) * n + k + 1, i * n + k + 1) for i in range(nx) for k in range(n - 1)]
    o = mesh_obj('cell', vs, fs, [m])
    if o.data.polygons[0].normal.y * sg < 0: o.data.flip_normals()
    sharp_angle(o, 35)
    return o

def edge_y(chain, zsel):
    P = [p for p, n in chain]; z0 = min(p.z for p in P); z1 = max(p.z for p in P); zt = z0 if zsel == 0 else z1
    e = sorted({round(p.x, 4): round(p.y, 4) for p in P if abs(p.z - zt) < .012}.items())
    return lambda x: interp(x, e)

def lamps_rear(B, G, M, loops, gar):
    from carbody import strip
    ch = loops[0][0]; P = [p for p, n in ch]; x0, x1 = min(p.x for p in P) + .008, max(p.x for p in P) - .010; z0, z1 = min(p.z for p in P) + .010, max(p.z for p in P) - .012
    e0, e1 = edge_y(ch, 0), edge_y(ch, 1); yf = lambda x: min(e0(x), e1(x)) - .022; H = z1 - z0
    B.add(bucket(ch, .05, M['trim']), mirror=True)
    cs = [x0, x0 + (x1 - x0) * .40, x0 + (x1 - x0) * .81, x1]; gp = .005; R_ = M.get('lens_red', M['light_tail'])
    # тёмные ребристые стёкла в глубине, поверх круглые линзы ламп (только они light_tail)
    for a, b, k0, k1, m, n in ((0, 1, .34, 1, R_, 5), (0, 1, 0, .29, M['light_head'], 3), (1, 2, 0, 1, R_, 8), (2, 3, 0, 1, M['lens_amber'], 8)):
        B.add(cell(cs[a] + gp, cs[b] - gp, z0 + H * k0, z0 + H * k1, yf, m, n, 4, .009), mirror=True)
    for a, zc, r in ((0, z0 + H * .67, H * .27), (1, z0 + H * .5, min(H * .40, (cs[2] - cs[1]) * .42))):
        x = (cs[a] + cs[a + 1]) / 2; y = yf(x); f = lambda pr: [(r * q, y + h) for q, h in pr]
        o = lathe('rr', f([(1.14, -.004), (1.14, .016), (1.09, .020), (1.0, .017), (.98, .004)]), 24, M['chrome'], 'Y', (x, 0, zc), sharp=40); recalc(o); B.add(o, mirror=True)
        o = lathe('rl', f([(0, .022), (.24, .021), (.30, .014), (.36, .020), (.54, .018), (.60, .011), (.66, .016), (.86, .013), (1.0, .005)]), 24, M['light_tail'], 'Y', (x, 0, zc), sharp=30); recalc(o); B.add(o, mirror=True)
    for c in cs[1:3]: B.add(rbox('fin', (.007, .030, H), (c, yf(c) + .004, (z0 + z1) / 2), M['trim'], .002, 1), mirror=True)
    B.add(rbox('fin', (cs[1] - cs[0], .026, .007), ((cs[0] + cs[1]) / 2, yf((cs[0] + cs[1]) / 2) + .003, z0 + H * .315), M['trim'], .002, 1), mirror=True)
    B.add(strip('lb', ch, True, [(-.002, .001), (.002, .005), (.009, .003), (.010, -.014), (-.002, -.012)], M['trim']), mirror=True)
    ch = gar[0][0]; e0, e1 = edge_y(ch, 0), edge_y(ch, 1); yg = lambda x: min(e0(x), e1(x)) - .016
    x1 = max(p.x for p, n in ch)
    B.add(cell(0, x1, z0 - .02, z1 + .025, yg, M['trim'], 10, 5, .005), mirror=True)
    B.add(strip('gb', ch, gar[0][1], [(-.002, .001), (.002, .005), (.009, .003), (.010, -.02), (-.002, -.012)], M['trim']), mirror=True)
    plate(B, M, (0, yg(.08) + .014, (z0 + z1) / 2 - .005), 1)

def plate(B, M, loc, sg, text='SUN 085'):
    B.add(rbox('pl', (.40, .008, .105), loc, M['plate'], .003, 1)); B.add(rbox('plb', (.414, .006, .119), (loc[0], loc[1] - sg * .003, loc[2]), M['trim'], .003, 1))
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = .098; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 2; cu.space_character = 1.12
    t = link(bpy.data.objects.new('t', cu)); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(t.evaluated_get(dg)); bpy.data.objects.remove(t)
    me.materials.clear(); me.materials.append(M['trim']); o = link(bpy.data.objects.new('tx', me))
    xform(o, Matrix.Translation((loc[0], loc[1] + sg * .0052, loc[2] - .003)) @ Matrix.Rotation(math.pi if sg > 0 else 0, 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'X') @ Matrix.Diagonal((.92, .92, 1, 1)))
    B.add(o)

BP = [(-.05, -.115), (.012, -.118), (.040, -.100), (.050, -.060), (.052, -.032), (.046, -.029), (.046, .006), (.052, .009), (.050, .050), (.030, .078), (-.05, .084)]
def bumpers(B, M, nose, tail, mats=('paint', 'trim')):
    sm = [0] * 5 + [1] + [0] * 5
    f = [V((x, nose(x, 2) + .012, .395)) for x in (0, .2, .39, .55)] + [V(p) for p in ((.655, -1.872, .395), (.722, -1.810, .395), (.752, -1.745, .395), (.768, -1.668, .395))]
    f = f[:3] + smooth_path(f[3:], 3)
    r = [V(p) for p in ((.772, 1.672, .462), (.766, 1.82, .462), (.75, 1.945, .462), (.70, 2.030, .462), (.62, 2.062, .462))] + [V((x, tail(x, 2) - .012, .462)) for x in (.5, .36, .17, 0)]
    r = smooth_path(r[:5], 3)[:-1] + r[4:]
    for p in (f, r):
        o = sweep('bmp', BP, p, None, caps=True, mats=[M[mats[0]], M[mats[1]]], seg_mats=sm, sharp=35)
        B.add(o, mirror=True)
        o = sweep('rub', [(.044, -.026), (.054, -.024), (.060, -.012), (.054, .003), (.044, .004)], p, M['trim'], sharp=30); B.add(o, mirror=True)
    # поворотники в переднем бампере и ПТФ
    B.add(cell(.47, .60, .422, .456, lambda x: interp(x, [(.47, nose(.47, 2) - .036), (.60, nose(.60, 2) - .024)]), M['lens_amber'], 3, 3, .005, -1), mirror=True)
    sp = [p * 1 for p in f]
    o = sweep('split', [(-.10, -.012), (.045, -.014), (.056, -.006), (.050, .004), (-.10, .012)], [V((p.x, p.y + .035, .172)) for p in sp], M['trim'], sharp=30); B.add(o, mirror=True)
    # воздухозаборник
    for i in range(3):
        o = sweep('int', [(-.02, -.004), (.006, -.004), (.006, .004), (-.02, .006)], [V((x, nose(x, 1) - .004, .212 + i * .028)) for x in (0, .13, .26, .38)], M['trim']); B.add(o, mirror=True)
    round_lamp(B, M, .50, nose(.5, 1) - .012, .238, .034, ring='trim')
    # нижний фартук с диффузором, сквозь него выходит сдвоенный выхлоп
    ap = [V((p.x * .97, p.y - .030, .292)) for p in r if p.y > 1.93]
    o = sweep('apr', [(-.16, -.075), (-.03, -.070), (-.006, -.050), (.008, .035), (-.05, .06), (-.16, .06)], ap, M['trim'], sharp=30); B.add(o, mirror=True)
    for x in (.07, .20): B.add(rbox('df', (.010, .15, .055), (x, tail(x, 2) - .085, .212), M['trim'], .002, 1), mirror=True)
    ye = tail(.46, 2)
    o = rbox('exb', (.178, .05, .082), (.452, ye - .040, .262), M['trim'], .020, 3); B.add(o)
    for x in (.412, .492):
        o = lathe('ex', [(.027, ye - .25), (.032, ye - .25), (.032, ye + .014), (.0335, ye + .020), (.031, ye + .024), (.027, ye + .020), (.026, ye - .06), (0, ye - .06)], 20, M['chrome'], 'Y', (x, 0, .262), sharp=40); recalc(o); B.add(o)
        o = lathe('exi', [(.0262, ye + .004), (.0258, ye - .05), (0, ye - .052)], 16, M['trim'], 'Y', (x, 0, .262)); o.data.flip_normals() if o.data.polygons[-1].normal.y < 0 else None; B.add(o)

def on_side(W, y, z, out=0): return V((W(y) + out, y, z))

def details(B, G, M, W, Z4, Z3, tail):
    # молдинг по борту
    pr = [(-.004, -.017), (.006, -.015), (.011, -.004), (.009, .010), (-.004, .015)]
    for a, b in ((-.845, .845),):
        pts = [on_side(W, a + (b - a) * i / 8, .500, .001) for i in range(9)]
        B.add(sweep('mold', pr, pts, M['trim'], sharp=30), mirror=True)
    # ручки дверей в нишах
    y = .40; z = .705
    B.add(rbox('h0', (.006, .165, .046), on_side(W, y, z, -.003), M['trim'], .002, 1), mirror=True)
    B.add(rbox('h1', (.020, .135, .020), on_side(W, y, z + .006, .008), M['trim'], .005, 2), mirror=True)
    o = lathe('lk', [(0, .006), (.009, .006), (.011, .002), (.011, -.004)], 12, M['chrome'], 'X', on_side(W, y + .055, z - .038, -.004)); recalc(o); B.add(o, mirror=True)
    # лючок бака
    o = lathe('fuel', [(0, .0035), (.062, .0035), (.066, .0015), (.066, -.006)], 28, M['paint'], 'X', on_side(W, 1.76, .690, -.004)); recalc(o); B.add(o)
    o = lathe('fuel2', [(.067, .001), (.071, .001)], 28, M['trim'], 'X', on_side(W, 1.76, .690, -.002)); recalc(o); B.add(o)
    # жабры за передней аркой
    for i in range(4): B.add(rbox('gill', (.012, .013, .085), on_side(W, -.845 + i * .024, .610, .0), M['trim'], .003, 1, (rad(12), 0, rad(24))), mirror=True)
    # зеркала
    mc = V((.900, -.485, .905))
    o = rbox('mir', (.185, .085, .112), (0, 0, 0), M['paint'], .0, 1)
    for v in o.data.vertices:
        if v.co.y < 0: v.co.x *= .80; v.co.z *= .72; v.co.x += .004
        if v.co.x < 0: v.co.z *= .90
    bevel(o, .018, 3); apply_all(o); xform(o, Matrix.Translation(mc) @ Matrix.Rotation(rad(-10), 4, 'Z')); B.add(o, mirror=True)
    o = rbox('mg', (.158, .004, .086), (0, .0435, 0), M['chrome'], .0015, 1); xform(o, Matrix.Translation(mc) @ Matrix.Rotation(rad(-10), 4, 'Z')); B.add(o, mirror=True)
    B.add(sweep('ma', [(-.020, -.011), (.020, -.011), (.016, .011), (-.016, .011)], [mc + V((-.06, .0, -.03)), mc + V((-.13, .005, -.045)), mc + V((-.20, .0, -.075))], M['trim'], up=V((0, 1, 0))), mirror=True)
    # дворники
    for x0, x1 in ((.50, -.02), (-.06, -.52)):
        ws = lambda x, k: V((x, interp(abs(x), [(0, -.785), (.32, -.765), (.62, -.665)]) + .73 * k, interp(abs(x), [(0, .862), (.32, .859), (.62, .846)]) + .434 * k))
        nn = V((0, -.46, .89)); piv = ws(x0, .0) + V((0, -.045, -.012))
        o = lathe('wp', [(0, .022), (.012, .02), (.014, 0)], 10, M['trim'], 'Z', piv); recalc(o); B.add(o)
        mid = ws((x0 + x1) / 2 - .02, .055) + nn * .026
        B.add(sweep('wa', [(-.007, 0), (.007, 0), (.004, .008), (-.004, .008)], [piv + V((0, 0, .018)), piv.lerp(mid, .3) + nn * .006, mid], M['trim'], up=nn))
        B.add(sweep('wb', [(-.0035, -.012), (.0035, -.012), (.006, .003), (0, .008), (-.006, .003)], [ws(x0 + (x1 - x0) * (.08 + .92 * i / 6) - .0, .035 + .02 * i / 6) + nn * .016 for i in range(7)], M['trim'], up=nn))
    # утиный хвост
    zd = Z4(2.05) + .004
    pth = [V((x, 2.062 - .115 * (x / .74) ** 3, zd + .020)) for x in (0, .18, .36, .50, .60)] + [V((.665, 1.965, zd + .014)), V((.695, 1.90, zd + .002))]
    sc = [1, 1, 1, .97, .9, .72, .40]
    pth = pth[::-1]; sc = sc[::-1]   # от борта к центру: наружу = назад
    # низ утоплен в крышку, поэтому щели под хвостом нет
    o = sweep('duck', [(-.13, -.030), (.030, -.060), (.056, .036), (.050, .046), (.036, .046), (-.035, .008)][::-1], pth, M['paint'], up=V((0, 0, 1)), scale=sc, caps=True, sharp=30)
    B.add(o, mirror=True)
    # антенна
    p = V((-.70, 1.72, .853)); B.add(tube('ant', [p, p + V((-.02, .06, .20)), p + V((-.05, .16, .52))], .0032, M['trim'], 5)); B.add(rbox('antb', (.03, .04, .018), p, M['trim'], .006, 2))
    # жалюзи на капоте
    zz = lambda x, y: Z4(y) + .031 * .95
    for i in range(5):
        y = -1.30 + i * .052
        B.add(rbox('lv', (.17, .034, .006), (.29, y, Z4(y) + .033), M['paint2'], .002, 1, (rad(17), rad(2), 0)), mirror=True)

def seat(M, loc, B, mir=False):
    def cush(size, l, rot=(0, 0, 0), m='interior', cr=0):
        o = rbox('c', size, (0, 0, 0), M[m], min(size) * .33, 2); xform(o, Matrix.Translation(V(loc) + V(l)) @ Euler(rot).to_matrix().to_4x4()); B.add(o, mirror=mir)
    t = rad(-17)
    cush((.40, .48, .13), (0, 0, 0), (rad(6), 0, 0)); cush((.08, .46, .16), (.20, 0, .03)); cush((.08, .46, .16), (-.20, 0, .03))
    cush((.40, .12, .58), (0, .30, .30), (t, 0, 0)); cush((.075, .16, .50), (.205, .265, .29), (t, 0, 0)); cush((.075, .16, .50), (-.205, .265, .29), (t, 0, 0))
    cush((.25, .085, .16), (0, .405, .645), (t, 0, 0))

def interior(B, M, sx=.36, sy=.02, floor=.27, wheel=True, roof=True, y0=-.72, y1=1.5, xw=.655, dash_z=.815, rear=True):
    I = M['interior']
    vs = [(-xw, y0, floor), (xw, y0, floor), (xw, y1, floor), (-xw, y1, floor), (-xw, y0, .82), (xw, y0, .82), (xw, y1, .84), (-xw, y1, .84)]
    B.add(mesh_obj('tub', vs, [(0, 1, 2, 3), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)], [I], smooth=False))
    o = sweep('dash', [(-.02, -.30), (.16, -.30), (.24, -.12), (.255, -.02), (.21, .025), (.05, .045), (-.12, .03), (-.12, -.30)], [(xw, -.62, dash_z), (-xw, -.62, dash_z)], I, sharp=35)
    B.add(o)
    B.add(rbox('bin', (.36, .20, .09), (sx, -.44, dash_z + .045), I, .022, 3))
    for q in (-.085, .085):
        o = lathe('gau', [(0, -.336), (.052, -.336), (.056, -.330)], 18, M['trim'], 'Y', (sx + q, 0, dash_z + .045)); recalc(o); B.add(o)
    seat(M, (sx, sy, floor + .16), B, True)
    B.add(rbox('tun', (.20, 1.5, .17), (0, .12, floor + .08), I, .03, 2)); B.add(tube('gear', [(0, -.20, .42), (0, -.23, .60)], .008, M['chrome'], 8)); B.add(rbox('knob', (.04, .04, .055), (0, -.232, .62), M['trim'], .018, 3))
    if rear: B.add(rbox('rb', (1.16, .42, .16), (0, .84, floor + .20), I, .05, 3)); B.add(rbox('rbb', (1.16, .13, .46), (0, 1.09, floor + .43), I, .05, 3, (rad(-20), 0, 0)))
    if rear: B.add(rbox('shelf', (1.26, .42, .02), (0, 1.32, .832), I, .004, 1))
    # руль
    C = V((sx, -.235, dash_z - .02)); T = Matrix.Translation(C) @ Matrix.Rotation(rad(-24), 4, 'X')
    r = .178
    o = tube('sw', [(r * math.cos(2 * math.pi * i / 28), 0, r * math.sin(2 * math.pi * i / 28)) for i in range(28)], .0135, M['trim'], 8, closed=True); xform(o, T); B.add(o)
    for a in (90 + 180, 0, 180):
        d = V((math.cos(rad(a)), 0, math.sin(rad(a))))
        o = sweep('sp', [(-.018, -.004), (.018, -.004), (.018, .004), (-.018, .004)], [d * .03 + V((0, -.012, 0)), d * r], M['chrome'], up=V((0, 1, 0))); xform(o, T); B.add(o)
    o = lathe('hub', [(0, .004), (.03, .004), (.042, -.006), (.042, -.03), (.02, -.2)], 18, M['trim'], 'Y'); recalc(o); xform(o, T); B.add(o)
    # каркас безопасности
    hoop = smooth_path([(.60, .50, floor), (.605, .50, .85), (.52, .53, 1.17), (.40, .535, 1.205), (0, .54, 1.215)], 5)
    if roof:
        B.add(tube('cage', hoop, .019, M['paint2'], 8), mirror=True)
        B.add(tube('cage2', [(.60, .50, .78), (-.60, .50, .78)], .017, M['paint2'], 8)); B.add(tube('cage3', [(.50, .53, 1.165), (.55, 1.25, .82)], .017, M['paint2'], 8), mirror=True)

def underbody(B, M, FA, RA, xi=.50, zf=.205, y0=-1.90, y1=2.0, R=.40, ztop=.31):
    T = M['trim']
    for a, b, x0, x1 in ((y0, RA + R, -xi, xi), (FA + R, RA - R, xi, .755), (y0 + .03, FA - R, xi, .70)):
        o = mesh_obj('fl', [(x0, a, zf), (x1, a, zf), (x1, b, zf), (x0, b, zf)], [(0, 3, 2, 1)], [T]); B.add(o, mirror=x0 > 0)
    # за задней осью днище поднимается: из погони видно колёса
    zr = zf + .085; o = mesh_obj('flr', [(-.70, RA + R - .02, zf + .02), (.70, RA + R - .02, zf + .02), (.70, y1, zr), (-.70, y1, zr)], [(0, 3, 2, 1)], [T]); B.add(o)
    for cy in (FA, RA):
        # подкрылок
        o = lathe('well', [(R, xi), (R, .79)], 14, T, 'X', (0, cy, ztop), arc=(rad(-105), rad(105))); xform(o, Matrix.Translation((0, cy, ztop)) @ Matrix.Rotation(rad(0), 4, 'X') @ Matrix.Translation((0, -cy, -ztop)))
        # ось lathe: a=0 -> +Y; нам нужно вверх
        xform(o, Matrix.Translation((0, cy, ztop)) @ Matrix.Rotation(rad(90), 4, 'X') @ Matrix.Translation((0, -cy, -ztop)))
        c = V((.65, cy, ztop)); bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
        bm.faces.ensure_lookup_table(); f = bm.faces[0]
        if f.normal.dot(c - f.calc_center_median()) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free(); B.add(o, mirror=True)
        n = 14; vs = [(xi, cy + R * math.sin(rad(-105 + 210 * i / n)), ztop + R * math.cos(rad(-105 + 210 * i / n))) for i in range(n + 1)] + [(xi, cy, zf)]
        o = mesh_obj('wd', vs, [(i, i + 1, n + 1) for i in range(n)], [T], smooth=False)
        if o.data.polygons[3].normal.x < 0: o.data.flip_normals()
        B.add(o, mirror=True)
        B.add(tube('axle', [(-.6, cy, .30), (.6, cy, .30)], .028, T, 8))
        # суппорт
        o = rbox('cal', (.05, .055, .13), (.70, cy + .115 * (1 if cy < 0 else -1), .335), M['paint2'], .012, 2); B.add(o, mirror=True)
    B.add(rbox('diff', (.24, .30, .20), (0, RA, .30), T, .06, 3)); B.add(tube('exp', [(.18, -.6, .19), (.2, .9, .19), (.3, 1.6, .22), (.45, 1.98, .272)], .026, T, 8))

def spokes8(M, r0=.045, r1=.186, n=8, h0=.052, h1=.040, w0=.040, w1=.030, th=.026):
    vs = []; fs = []
    st = 5
    for i in range(n):
        a = 2 * math.pi * i / n; d = V((0, math.cos(a), math.sin(a))); t = V((0, -math.sin(a), math.cos(a))); b = len(vs)
        for k in range(st):
            u = k / (st - 1); r = r0 + (r1 - r0) * u; w = w0 + (w1 - w0) * u + .012 * max(0, u - .75) * 4 * .5; h = h0 + (h1 - h0) * u + .010 * math.sin(math.pi * u); H = th * (1 + .3 * u)
            for q, e in ((-.5, -H), (-.5, -.006), (-.34, 0), (.34, 0), (.5, -.006), (.5, -H)): vs.append(d * r + t * w * q + V((h + e, 0, 0)))
        for k in range(st - 1):
            for q in range(5): fs.append((b + k * 6 + q, b + k * 6 + q + 1, b + k * 6 + 7 + q, b + k * 6 + 6 + q))
    o = mesh_obj('spk', vs, fs, [M['rim']]); bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    for f in bm.faces:
        if f.normal.x < -.3: pass
    # ориентация: верхняя грань должна смотреть в +X
    if [f for f in bm.faces if abs(f.normal.x) > .7][0].normal.x < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); return sharp_angle(o, 30)

def wheel_builder(M, WR, hw=.102, rr=.202, spokes=spokes8, seg=36, lip='chrome', lugs=4):
    W = Builder(); k = WR
    t = [(rr - .004, -hw * .80), (rr + .006, -hw * .93), (rr + .030, -hw), (WR - .045, -hw * 1.03), (WR - .018, -hw * .97), (WR - .004, -hw * .84)]
    g = [(WR, -hw * .70)]
    for c in (-.30, .30): g += [(WR, c * hw - .007), (WR - .007, c * hw - .005), (WR - .007, c * hw + .005), (WR, c * hw + .007)]
    side = [(WR - .004, hw * .84), (WR - .018, hw * .97), (WR - .045, hw * 1.03), (WR - .052, hw * 1.045), (WR - .058, hw * 1.03), (rr + .030, hw), (rr + .020, hw * .985), (rr + .006, hw * .93), (rr - .004, hw * .82)]
    o = lathe('tyre', t + g + [(WR, hw * .70)] + side, seg, M['rubber'], 'X', sharp=40); recalc(o); W.add(o)
    # поперечные ламели плеча протектора
    for sgn in (-1, 1):
        vs = []; fs = []
        for i in range(seg):
            a = 2 * math.pi * (i + .5 * (sgn > 0)) / seg; da = 2 * math.pi / seg * .33
            for q, (r_, h) in enumerate(((WR + .0025, .60), (WR + .001, .82), (WR - .013, .955))):
                for s_ in (-1, 1): vs.append((sgn * h * hw, r_ * math.cos(a + s_ * da), r_ * math.sin(a + s_ * da)))
            b = i * 6; fs += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4)]
        o = mesh_obj('lug', vs, fs, [M['rubber']], smooth=False); bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
        for f in bm.faces:
            c = f.calc_center_median()
            if f.normal.dot(V((c.x * .3, c.y, c.z))) < 0: f.normal_flip()
        bm.to_mesh(o.data); bm.free(); W.add(o)
    lp = [(rr - .010, -hw * .86), (rr + .003, -hw * .86), (rr + .003, -hw * .82)]
    o = lathe('barrel', [(rr + .002, -hw * .9), (rr - .010, -hw * .88), (rr - .018, -hw * .5), (rr - .020, hw * .30)], seg, M['rim'], 'X', sharp=40); W.add(_inward(o))
    o = lathe('lip', [(rr - .020, hw * .30), (rr - .015, hw * .72), (rr - .008, hw * .86), (rr - .002, hw * .94), (rr + .005, hw * .955), (rr + .008, hw * .92), (rr + .006, hw * .84)], seg, M[lip], 'X', sharp=50)
    W.add(_face(o)); W.add(spokes(M))
    o = lathe('hub', [(0, .062), (.020, .062), (.024, .058), (.025, .050), (.050, .052), (.060, .046), (.064, .020), (.064, -.01)], 24, M['rim'], 'X', sharp=30); W.add(recalc(o))
    for i in range(lugs):
        a = 2 * math.pi * (i + .5) / lugs; o = lathe('ln', [(0, .066), (.0065, .066), (.0085, .062), (.0085, .045)], 6, M['chrome'], 'X', (0, .040 * math.cos(a), .040 * math.sin(a)), sharp=20); W.add(recalc(o))
    o = lathe('disc', [(.06, .0), (.142, .0), (.142, -.016), (.06, -.016)], 24, M['chrome'], 'X', sharp=30, closed=True); W.add(recalc(o))
    o = lathe('back', [(0, -.03), (.155, -.03)], 20, M['trim'], 'X'); W.add(_face(o))
    return W

def _face(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    if sum(f.normal.x * f.calc_area() for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); return o
def _inward(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()

    s = sum((f.normal.dot(V((0, f.calc_center_median().y, f.calc_center_median().z))) for f in bm.faces))
    if s > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free(); return o

def make_wheels(M, FA, RA, WR, track, builder=None, names=None):
    L = (builder or wheel_builder)(M, WR).build('wheelL')
    R = L.copy(); R.data = L.data.copy()
    # правое колесо: поворот на 180° вокруг Z, чтобы диск смотрел наружу
    A = Matrix.Rotation(math.pi, 4, 'Z'); n = [A.to_3x3() @ V(c.vector) for c in R.data.corner_normals]
    R.data.transform(A); R.data.normals_split_custom_set(n); R.data.name = 'wheelR'; link(R)
    out = [L, R]
    L.name = 'wheel_FL'; R.name = 'wheel_FR'
    a = L.copy(); link(a); a.name = 'wheel_RL'; b = R.copy(); link(b); b.name = 'wheel_RR'
    for o, x, y in ((L, track, FA), (R, -track, FA), (a, track, RA), (b, -track, RA)): o.location = (x, y, WR)
    return [L, R, a, b]

def finish(name, B, G, wheels, M, notes='', kind='car', ao=2048, lod=False, ratio=.22, extra=None):
    import collections; cnt = collections.Counter()
    for f, m_ in zip(B.f, B.m): cnt[B.mats[m_].name] += len(f) - 2
    print('DBG body', dict(cnt), 'wheel', tris(wheels[:1]))
    body = B.build('body'); glass = G.build('body_glass'); wheels = list(wheels)
    uniq = list({o.data.name: o for o in wheels}.values())
    smart_uv([body] + uniq, 60, .0015)
    if '--fast' in sys.argv: smp, size = 12, 1024
    else: smp, size = 96, ao
    im = new_image('ao', size); gnd = mesh_obj('gnd', [(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [(0, 1, 2, 3)], [mat('gg')])
    glass.hide_render = True
    bake(body, im, 'AO', smp, 4, dist=.55)
    body.hide_render = True; gnd.hide_render = True
    for o in wheels:
        if o not in uniq: o.hide_render = True
    bake(uniq, im, 'AO', smp, 4, dist=.12, clear=False)
    for o in [body, glass] + wheels: o.hide_render = False
    bpy.data.objects.remove(gnd)
    save_img(im, name + '_ao')
    set_ao([m for m in body.data.materials] + [m for m in uniq[0].data.materials if m not in list(body.data.materials)], im)
    glass.parent = body
    L1 = None
    if lod:
        L1 = []
        for o in [body, glass] + wheels:
            c = o.copy(); link(c); c.parent = None; c.name = o.name + '_l1'
            c.data = o.data.copy(); m = c.modifiers.new('d', 'DECIMATE'); m.ratio = ratio if o is body else .5 if o is glass else .28
            apply_all(c); sharp_angle(c, 45); L1.append(c)
        L1[1].parent = L1[0]
    export(name, [body, glass] + wheels, kind, notes, lod1=L1, tex=ao, q=58, colors=False, extra=extra)

# ---------------------------------------------------------------- варианты для трафика
def steel_wheel(M, WR, hw=.082, rr=None, seg=24, cap='chrome', holes=8, face='rim'):
    """Штампованный диск с колпаком: лёгкое колесо трафика."""
    W = Builder(); rr = rr or WR * .64; k = WR / .3
    o = lathe('ty', [(rr - .004, -hw * .8), (rr + .02 * k, -hw), (WR - .02 * k, -hw * .98), (WR, -hw * .72), (WR, -.012), (WR - .007 * k, -.006), (WR - .007 * k, .006), (WR, .012), (WR, hw * .72), (WR - .02 * k, hw * .98), (WR - .045 * k, hw * 1.03), (rr + .02 * k, hw), (rr - .004, hw * .8)], seg, M['rubber'], 'X', sharp=40); recalc(o); W.add(o)
    o = lathe('st', [(rr - .002, hw * .84), (rr + .006 * k, hw * .93), (rr + .002, hw * .98), (rr - .010 * k, hw * .90), (rr - .016 * k, hw * .45), (rr * .84, hw * .38), (rr * .66, hw * .62), (rr * .46, hw * .66), (rr * .40, hw * .56), (0, hw * .56)], seg, M[face], 'X', sharp=40); W.add(_face(o))
    if cap:
        o = lathe('cap', [(rr * .47, hw * .56), (rr * .46, hw * .74), (rr * .38, hw * .90), (rr * .20, hw * 1.0), (0, hw * 1.02)], seg // 2 * 2 - 4, M[cap], 'X', sharp=50); W.add(_face(o))
    for i in range(holes):
        a = 2 * math.pi * i / holes; c = V((hw * .505, rr * .755 * math.cos(a), rr * .755 * math.sin(a))); t = V((0, -math.sin(a), math.cos(a))); r_ = V((-.0 , math.cos(a), math.sin(a)))
        vs = [c + t * (rr * .13 * math.cos(b)) + r_ * (rr * .06 * math.sin(b)) + V((.006 - rr * .0 - math.sin(b) * hw * .105, 0, 0)) for b in [2 * math.pi * q / 8 for q in range(8)]]
        W.add(_face(mesh_obj('h', vs, [tuple(range(8))], [M['trim']], smooth=False)))
    W.add(_face(lathe('bk', [(0, -hw * .3), (rr, -hw * .3)], seg // 2, M['trim'], 'X'))); return W

def lamps_single(B, G, M, loops):
    """Одна круглая фара и поворотник сбоку."""
    from carbody import strip
    ch = loops[0][0]; P = [p for p, n in ch]; x0, x1 = min(p.x for p in P), max(p.x for p in P); z0, z1 = min(p.z for p in P), max(p.z for p in P); y = sum(p.y for p in P) / len(P)
    B.add(bucket(ch, .05, M['trim']), mirror=True); r = (z1 - z0) * .46; round_lamp(B, M, x1 - r * 1.35, y + .026, (z0 + z1) / 2, r)
    e = edge_y(ch, 0); B.add(cell(x0 + .012, x1 - r * 2.7, z0 + .02, z1 - .02, lambda x: e(x) + .016, M['lens_amber'], 4, 3, .005, -1), mirror=True)
    B.add(strip('lb', ch, True, [(-.002, .001), (.003, .005), (.010, .003), (.010, -.012), (-.002, -.012)], M['chrome']), mirror=True)

def tail_stack(B, G, M, loops, gar, text='MAR 214'):
    """Фонари столбиком: янтарь / красный / белый; крышка между ними цвета кузова."""
    from carbody import strip
    ch = loops[0][0]; P = [p for p, n in ch]; x0, x1 = min(p.x for p in P) + .06, max(p.x for p in P) - .008; z0, z1 = min(p.z for p in P) + .01, max(p.z for p in P) - .01
    e0, e1 = edge_y(ch, 0), edge_y(ch, 1); yf = lambda x: min(e0(x), e1(x)) - .010; B.add(bucket(ch, .03, M['paint']), mirror=True); H = z1 - z0; xm = x0 + (x1 - x0) * .30
    for a, b, m, n in ((.66, 1, 'lens_amber', 3), (.24, .64, 'light_tail', 4), (0, .22, 'light_head', 2)): B.add(cell(xm, x1, z0 + H * a, z0 + H * b, yf, M[m], n, 3), mirror=True)
    B.add(cell(x0 - .06, xm - .006, z0 - .012, z1 + .012, lambda x: yf(x) + .006, M['paint'], 1, 2, .001), mirror=True)
    ch = gar[0][0]; e0, e1 = edge_y(ch, 0), edge_y(ch, 1); yg = lambda x: min(e0(x), e1(x)) - .010; xx = max(p.x for p, n in ch)
    B.add(cell(0, xx, z0 - .02, z1 + .025, yg, M['paint'], 1, 5, .001), mirror=True); B.add(strip('gb', ch, gar[0][1], [(-.002, .001), (.001, .004), (.006, .003), (.007, -.02), (-.002, -.012)], M['trim']), mirror=True)
    plate(B, M, (0, yg(.1) + .012, (z0 + z1) / 2 - .02), 1, text); B.add(rbox('pll', (.20, .03, .022), (0, yg(.1) + .022, (z0 + z1) / 2 + .062), M['chrome'], .006, 2))
