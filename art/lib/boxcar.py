"""Вагонный кузов (фургон, автобус, кабина трицикла): сетка «обёрнута» вокруг кузова, ряды по высоте, крыша закрывает верх."""
from common import *
from carbody import *
from carparts import *

class Box:
    """cfg:
    z      — высоты рядов [низ, перегиб, верх арки/пояс, подоконник, верх окна, карниз]
    hw     — полуширина; inset[r] — завал борта внутрь по рядам
    yf, yr — нос и корма; rf[r], rr[r] — наклон носа/кормы по рядам (назад/вперёд)
    fx, fc — полуширины колонок носа и скругление угла (dx, dy)
    st     — станции борта между углами: [y], arch = (yc, ro, ri) | None"""
    def __init__(s, z, hw, yf, yr, st, inset, rf, rr, fx=(0, .3, .58), rx=(0, .3, .58), fc=(.10, .16), rc=(.07, .10), arches=(), bow=.06, bowr=.03, crown=.09, ro=None):
        s.__dict__.update(z=z, hw=hw, yf=yf, yr=yr, st=st, inset=inset, rf=rf, rr=rr, bow=bow, bowr=bowr); c = s.c = Cage(); R = s.R = len(z); s.cols = []; s.pid = {}; s.crown = crown
        def col(nm, x, y, wf, wr):
            for r in range(R):
                k = 1 - inset[r] / hw; c.pt((nm, r), (x * k, y + rf[r] * wf + rr[r] * wr, z[r] + (crown * .30 * (1 - (x / hw) ** 2) if r == R - 1 and max(wf, wr) == 1 else 0)))
            s.cols.append(nm)
        s.front = lambda x: yf + bow * (x / hw) ** 2.4; s.rear = lambda x: yr - bowr * (x / hw) ** 2.4
        for i, x in enumerate(fx): col(f'F{i}', x, s.front(x), 1, 0)
        col('FC', hw - fc[0] * .30, yf + bow + fc[1] * .30, .72, 0); col('FD', hw, yf + bow + fc[1], .28, 0)
        for y in st:
            if isinstance(y, tuple): s.arch(*y)
            else: col(f'S{y}', hw, y, 0, 0)
        col('RD', hw, yr - bowr - rc[1], 0, .28); col('RC', hw - rc[0] * .30, yr - bowr - rc[1] * .3, 0, .72)
        for i in reversed(range(len(rx))): col(f'R{i}', rx[i], s.rear(rx[i]), 0, 1)
    def arch(s, nm, yc, zc, ro, rm, ri, bulge=.03):
        c = s.c; z = s.z; hw = s.hw; an = [None, 45, 90, 135, None]; lo = [math.degrees(math.asin(max(-1, (z[r] - zc) / ro))) for r in (0, 1)]
        ys = [yc - ro * 1.0, yc - ro * .72, yc, yc + ro * .72, yc + ro * 1.0]; c33, s33 = math.cos(rad(33)), math.sin(rad(33))
        for k in range(5):
            for r in range(s.R):
                if k in (1, 2, 3) and r < 2: continue
                sg = -1 if k < 2 else 1
                if r < 2: y, zz = yc + sg * ro * math.cos(rad(lo[r])), z[r]
                elif r == 2 and k in (1, 2, 3): y, zz = yc - ro * math.cos(rad((62, 90, 118)[k - 1])), zc + ro * math.sin(rad((62, 90, 118)[k - 1]))
                elif r == 2: y, zz = yc + sg * ro * c33, zc + ro * s33
                else: y, zz = ys[k], z[r]
                c.pt((f'{nm}{k}', r), (hw - s.inset[r], y, zz))
            s.cols.append(f'{nm}{k}')
        seq = [(f'{nm}0', 0), (f'{nm}0', 1), (f'{nm}0', 2)] + [(f'{nm}{k}', 2) for k in (1, 2, 3)] + [(f'{nm}4', 2), (f'{nm}4', 1), (f'{nm}4', 0)]
        s.__dict__.setdefault('A', []).append((nm, seq, yc, zc, ro, rm, ri, bulge))
    def build(s, panel, lv=2, crease=None, roofid=1, roof_rows=None):
        """panel(colA, colB, row) -> id"""
        c = s.c; R = s.R
        for a, b in zip(s.cols, s.cols[1:]):
            for r in range(R - 1):
                if all((q, t) in c.k for q in (a, b) for t in (r, r + 1)): c.quad((a, r), (b, r), (b, r + 1), (a, r + 1), panel(a, b, r))
        for nm, seq, yc, zc, ro, rm, ri, bl in getattr(s, 'A', []):
            pn = panel(f'{nm}1', f'{nm}2', 2)
            for q, (rr, b_) in enumerate(((rm, bl * .8), (ri, bl))):
                for i, k in enumerate(seq):
                    p = c.v[c.k[k]]; d = V((0, p.y - yc, p.z - zc)).normalized() * rr; c.pt((nm, 'mi'[q], i), (p.x + b_, yc + d.y, zc + d.z))
            for i in range(8):
                pp = panel(f'{nm}0', f'{nm}1', 0) if i < 2 else panel(f'{nm}3', f'{nm}4', 0) if i > 5 else pn
                c.quad(seq[i], seq[i + 1], (nm, 'm', i + 1), (nm, 'm', i), pn); c.quad((nm, 'm', i), (nm, 'm', i + 1), (nm, 'i', i + 1), (nm, 'i', i), pn)
            c.crease(seq, .5); c.crease([(nm, 'm', i) for i in range(9)], .6)
        # крыша: ряды поперёк, от носа к корме
        T = R - 1; side = [q for q in s.cols if q[0] not in 'FR' or q in ('FD', 'RD')]; nf = [q for q in s.cols if q[0] == 'F' and q[1:].isdigit()]; nr = [q for q in s.cols if q[0] == 'R' and q[1:].isdigit()][::-1]
        n = len(nf); rows = [[(q, T) for q in nf] + [('FC', T)]]
        for q in side:
            e = c.v[c.k[(q, T)]]; rw = []
            for i in range(n):
                x = c.v[c.k[(nf[i], T)]].x; k = (x / s.hw) ** 2; h = s.crown * (1 - k) * (.62 if q in ('FD', 'RD') else 1); c.pt(('rf', q, i), (x, e.y + ((s.front(x) - s.front(s.hw)) * .4 if q == 'FD' else (s.rear(x) - s.rear(s.hw)) * .4 if q == 'RD' else 0), e.z + h)); rw.append(('rf', q, i))
            rows.append(rw + [(q, T)])
        rows.append([(q, T) for q in nr] + [('RC', T)])
        for a, b in zip(rows, rows[1:]):
            for i in range(n): c.quad(a[i], a[i + 1], b[i + 1], b[i], roofid)
        for r, w in (crease or {}).items(): c.crease([(q, r) for q in s.cols if (q, r) in c.k], w)
        ym = (s.yf + s.yr) / 2; L = (s.yr - s.yf); zm = (s.z[0] + s.z[-1]) / 2
        o = c.build('body', lv, lambda p: V((p.x * 2, (p.y - ym) * 2 * (s.hw * 2 / L) ** 2, (p.z - zm) * 1.2)))
        for v in o.data.vertices:
            for nm, seq, yc, zc, ro, rm, ri, bl in getattr(s, 'A', []):
                d = V((v.co.y - yc, v.co.z - zc)); l = d.length
                if v.co.x > s.hw * .8 and l < ri + (rm - ri) * .4: v.co.y = yc + d.x / l * ri; v.co.z = zc + d.y / l * ri
        s.o = o; return o
    def outline(s, z, out=0., part='all', n=2):
        """Контур кузова в плане на высоте z (для бамперов, молдингов). part: front / side / rear / all"""
        r = max(i for i in range(s.R) if s.z[i] <= z + 1e-6); r = min(r, s.R - 2); t = (z - s.z[r]) / (s.z[r + 1] - s.z[r]); pts = []
        for q in s.cols:
            if (q, r) in s.c.k and (q, r + 1) in s.c.k: pts.append(s.c.v[s.c.k[(q, r)]].lerp(s.c.v[s.c.k[(q, r + 1)]], t))
        ym = (s.yf + s.yr) / 2
        if part == 'front': pts = [p for p in pts if p.y < s.yf + s.bow + .55 * s.hw * .6]
        if part == 'rear': pts = [p for p in pts if p.y > s.yr - s.bowr - .4 * s.hw]
        return [V((p.x, p.y, z)) for p in smooth_path(pts, n)]


class BoxCar:
    """Сборка: панели, стёкла с уплотнителями, внутренняя обшивка, типовые детали."""
    def __init__(s, box, M, panel, lv=1, crease=None, seal=.012):
        s.b = box; s.M = M; B = s.B = Builder(); G = s.G = Builder(); ids = {}
        def pid(a, b, r):
            n = panel(a, b, r); return ids.setdefault(n, len(ids) + 2)
        ids['roof'] = 1; o = box.build(pid, lv, crease)
        def free(p):
            return .04
        spec = {}
        for n, i in ids.items():
            k = n.split(':')[0]
            spec[i] = dict(mat=M['glass'], off=.008, gap=.006, depth=.012) if k == 'gl' else dict(mat=M[{'lo': 'paint', 'up': 'paint2', 'roof': 'paint2', 'dk': 'trim'}[k]], gap=0 if ':0' in n or n == 'roof' else .006, depth=.018)
        parts, loops = panelize(o, spec, free=free)
        gi = {i for n, i in ids.items() if n[:2] == 'gl'}
        for i, q in parts.items(): (G if i in gi else B).add(q, mirror=True)
        pr = [(-.006, .002), (seal * .4, .006), (seal * 1.4, .001), (.004, -.012)]
        for i in gi:
            for ch, cl in loops[i]: B.add(strip('seal', ch, cl, pr, M['trim']), mirror=True)
        bm = bmesh.new(); bm.from_mesh(o.data); lp = bm.faces.layers.int['panel']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lp] in gi], context='FACES'); bm.normal_update()
        for v in bm.verts: v.co -= v.normal * .03
        bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); o.data.materials.append(M['interior']); B.add(o, mirror=True)
    def fy(s, x, z, sg=-1):
        """y носа (sg=-1) / кормы на высоте z"""
        b = s.b; t = [(b.z[r], (b.rf if sg < 0 else b.rr)[r]) for r in range(b.R)]; return (b.front(x) if sg < 0 else b.rear(x)) + float(np.interp(z, [q[0] for q in t], [q[1] for q in t]))
    def belt(s, z, m, pr=None, part='all', off=0., n=2):
        pts = s.b.outline(z, part=part, n=n); pr = pr or [(-.006, -.014), (.008, -.012), (.012, 0), (.008, .012), (-.006, .014)]
        o = sweep('bl', pr, [p for p in pts], s.M[m], caps=True, sharp=35); c = sum(((f.normal.x * f.center.x) for f in o.data.polygons), 0); s.B.add(o, mirror=True)
    def bumper(s, z, h, m='chrome', out=.05, y_side=.35):
        for part in ('front', 'rear'):
            pts = s.b.outline(z, part=part, n=3); pr = [(-.01 + out * .2, -h / 2), (out * .8, -h * .46), (out, -h * .2), (out, h * .2), (out * .8, h * .46), (-.01 + out * .2, h / 2)]
            s.B.add(sweep('bu', pr, pts, s.M[m], caps=True, sharp=40), mirror=True)
            for x in (.38 * s.b.hw,):
                sg = -1 if part == 'front' else 1; y = s.fy(x, z, sg) + sg * (out + .012); s.B.add(rbox('ovr', (.05, .05, h * 1.35), (x, y, z), s.M[m], .016, 2), mirror=True)
    def lamp(s, x, z, r, sg=-1, ring='chrome'): round_lamp(s.B, s.M, x, s.fy(x, z, sg) - sg * (-.012), z, r, sg, ring)
    def handle(s, y, z, m='chrome', x=None): s.B.add(rbox('h', (.024, .13, .022), ((x or s.b.hw) + .008, y, z), s.M[m], .007, 2), mirror=True)
    def mirror(s, y, z, x=None, big=1.):
        x = x or s.b.hw; M = s.M; s.B.add(rbox('mr', (.05 * big, .035, .17 * big), (x + .20, y - .04, z + .05), M['trim'], .012, 2), mirror=True); s.B.add(rbox('mg', (.17 * big * .75, .012, .24 * big), (x + .17, y - .02, z + .05), M['trim'], .005, 2), mirror=True); s.B.add(rbox('mgg', (.17 * big * .64, .004, .21 * big), (x + .17, y - .011, z + .05), M['chrome'], .001, 1), mirror=True)
        s.B.add(tube('ma', [(x - .03, y, z - .06), (x + .12, y - .03, z - .08), (x + .17, y - .03, z + .0)], .009, M['chrome'], 6), mirror=True)
    def wipers(s, z0, L, xs=((.45, .05), (-.08, -.5))):
        for a, b in xs:
            f = lambda x, z: V((x, s.fy(abs(x), z) - .022, z)); s.B.add(tube('w', [f(a, z0 - .05), f((a + b) / 2, z0 + L * .55)], .006, s.M['trim'], 5)); s.B.add(sweep('wb', [(-.005, -.008), (.005, -.008), (.005, .008), (-.005, .008)], [f(a - (a - b) * .12, z0 + L * .22), f((a + b) / 2, z0 + L * .55), f(b, z0 + L * .80)], s.M['trim'], up=V((0, -1, 0))))
    def tails(s, x0, x1, z0, z1, parts=((.68, 1, 'lens_amber', 3), (.24, .66, 'light_tail', 4), (0, .22, 'light_head', 2))):
        yf = lambda x: s.fy(x, (z0 + z1) / 2, 1) + .022; H = z1 - z0
        s.B.add(rbox('tb', (x1 - x0 + .024, .05, H + .024), ((x0 + x1) / 2, (yf(x0) + yf(x1)) / 2 - .028, (z0 + z1) / 2), s.M['chrome'], .010, 2, (0, 0, -math.atan2(yf(x0) - yf(x1), x1 - x0))), mirror=True)
        for a, b, m, n in parts: s.B.add(cell(x0, x1, z0 + H * a, z0 + H * b, yf, s.M[m], n, 3), mirror=True)
    def floor(s, z, y0=None, y1=None):
        b = s.b; s.B.add(rbox('fl', (b.hw * 1.86, (y1 or b.yr) - (y0 or b.yf) - .3, .05), (0, ((y1 or b.yr) + (y0 or b.yf)) / 2, z), s.M['interior'], 0, 1))
    def under(s, z, arches, R, xi):
        b = s.b; T = s.M['trim']; y0, y1 = b.yf + .18, b.yr - .12; ys = [y0] + [q for a in arches for q in (a - R, a + R)] + [y1]
        s.B.add(mesh_obj('u', [(-xi, y0, z), (xi, y0, z), (xi, y1, z), (-xi, y1, z)], [(0, 3, 2, 1)], [T], smooth=False))
        for a, c in zip(ys[::2], ys[1::2]): s.B.add(mesh_obj('u', [(xi, a, z), (b.hw * .92, a, z), (b.hw * .92, c, z), (xi, c, z)], [(0, 3, 2, 1)], [T], smooth=False), mirror=True)
    def well(s, cy, cz, R, xi, x1):
        T = s.M['trim']; n = 12; A = [rad(-2 + 184 * i / n) for i in range(n + 1)]; vs = [(x, cy + R * math.cos(a), cz + R * math.sin(a)) for x in (xi, x1) for a in A]
        o = mesh_obj('wl', vs, [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)], [T]); f = o.data.polygons[n // 2]
        if f.normal.z > 0: o.data.flip_normals()
        s.B.add(o, mirror=True); o = mesh_obj('wd', vs[:n + 1], [tuple(range(n + 1))], [T], smooth=False)
        if o.data.polygons[0].normal.x < 0: o.data.flip_normals()
        s.B.add(o, mirror=True); s.B.add(tube('ax', [(-xi - .1, cy, cz), (xi + .1, cy, cz)], .04, T, 6))
    def bench(s, y, z, w=1.2, x=0, m='interior', h=.52, mir=False):
        s.B.add(rbox('be', (w, .44, .13), (x, y, z), s.M[m], .035, 1), mirror=mir); s.B.add(rbox('bb', (w, .11, h), (x, y + .24, z + h * .52), s.M[m], .035, 1, (rad(-10), 0, 0)), mirror=mir)
    def wheel_in(s, x, y, z, r=.2, tilt=-50):
        T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(tilt), 4, 'X'); o = tube('sw', [(r * math.cos(2 * math.pi * i / 20), 0, r * math.sin(2 * math.pi * i / 20)) for i in range(20)], .013, s.M['trim'], 6, closed=True); xform(o, T); s.B.add(o)
        for a in (0, 120, 240): o = tube('sp', [(0, .02, 0), (r * math.cos(rad(a)), 0, r * math.sin(rad(a)))], .008, s.M['chrome'], 5); xform(o, T); s.B.add(o)
    def text(s, t, loc, size, m, sg=-1, depth=0):
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 1
        q = link(bpy.data.objects.new('t', cu)); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(q.evaluated_get(dg)); bpy.data.objects.remove(q); me.materials.clear(); me.materials.append(s.M[m] if isinstance(m, str) else m); o = link(bpy.data.objects.new('tx', me))
        xform(o, Matrix.Translation(loc) @ Matrix.Rotation(math.pi if sg > 0 else 0, 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'X')); s.B.add(o)
