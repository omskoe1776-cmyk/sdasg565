"""Архитектура: тайловые текстуры (штукатурка, черепица, камень), стены с проёмами, окна, двери, ставни, крыши.
Локальная система стены: x вдоль стены, y внутрь, z вверх. Снаружи = -y."""
from common import *
from foliage import color_normal, Sprig, leaf_mat, render_atlas, foliage_mat, Cards, R_
from noise_tex import *
_T = {}
def M_(name):
    if name in _T: return _T[name]
    if name == 'stucco': m = mat('stucco', (1, 1, 1), 0, .92, spec=.25); tex_mat(m, *plaster())
    elif name == 'roof': m = mat('roof', (1, 1, 1), 0, .85, spec=.3); tex_mat(m, *rooftiles())
    elif name == 'stone': m = mat('stone', (1, 1, 1), 0, .9, spec=.3); tex_mat(m, *masonry())
    elif name == 'misc': m = mat('misc', (1, 1, 1), 0, .62, spec=.4)
    elif name in ('window', 'window_lit'):
        m = mat(name, (1, 1, 1), 0, .10); c = _T.get('_w') or windows(); _T['_w'] = c; tex_mat(m, c)
        if name == 'window_lit':
            nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = c; nt.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .55
    _T[name] = m; return m
S = {'stucco': (3., 3.), 'roof': (1.76, 1.60), 'stone': (2.4, 2.4), 'misc': (1, 1), 'window': (1, 1), 'window_lit': (1, 1)}
WHITE = (.80, .76, .68); IRON = (.030, .030, .032); WOOD = (.20, .11, .055); STONE = (.95, .92, .86)

def tint(o, c):
    """COLOR_0: цвет или функция (точка, нормаль)->rgb"""
    me = o.data; a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); f = c if callable(c) else None; t = np.ones((len(me.loops), 4), np.float32)
    if f: 
        for i, l in enumerate(me.loops): t[i, :3] = f(me.vertices[l.vertex_index].co, me.corner_normals[i].vector)
    else: t[:, :3] = c
    a.data.foreach_set('color', t.ravel()); return o
def boxuv(o, sc):
    me = o.data; l = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for i in p.loop_indices:
            c = me.vertices[me.loops[i].vertex_index].co; l.data[i].uv = ((c.y if ax == 0 else c.x) / sc[0], (c.y if ax == 2 else c.z) / sc[1])
    return o
def quad(name, p, m, uv=None):
    o = mesh_obj(name, p, [tuple(range(len(p)))], [m], smooth=False)
    if uv: l = o.data.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', uv[i]) for i in range(len(p))]
    return o

def two_sided(name, vs, ff, t=.008):
    """Ткань: лицо и изнанка, разнесённые на толщину (без мерцания)."""
    a = mesh_obj(name, vs, ff); N = [v.normal.copy() for v in a.data.vertices]; bpy.data.objects.remove(a); n = len(vs)
    return mesh_obj(name, list(map(V, vs)) + [V(v) - q * t for v, q in zip(vs, N)], ff + [tuple(i + n for i in reversed(f)) for f in ff], smooth=True)

class Arch:
    def __init__(s, lv=1, seed=1, wall=(.86, .79, .68)):
        s.B = Builder(); s.lv = lv; s.r = random.Random(seed); s.wall_c = wall; s.seed = seed
    def add(s, o, m, col=(1, 1, 1), M=None, uv=True):
        o.data.materials.clear(); o.data.materials.append(M_(m)); 
        for p in o.data.polygons: p.material_index = 0
        if uv: boxuv(o, S[m])
        if M is not None: o.data.transform(M)
        if col is not None: tint(o, col)
        s.B.add(o)
    def box(s, size, loc, m='misc', col=WHITE, bev=.012, M=None, rot=(0, 0, 0), taper=None, seg=1):
        s.add(rbox('b', size, loc, None, bev if s.lv and min(size) > .052 else 0, seg, rot, taper), m, col, M)
    def weather(s, col, z0=0., eave=None):
        """Штукатурка: грязь у земли, потёки, выгоревшие пятна"""
        k = s.seed * 7.3
        def f(p, n):
            a = noise.noise(V((p.x * .35 + k, p.y * .35, p.z * .22))); b = noise.noise(V((p.x * 1.7, p.y * 1.7 + k, p.z * .25))); c = V(col) * (1 + .10 * a + .06 * b)
            d = max(0, 1 - (p.z - z0) / (1.0 + .5 * b)) if p.z > z0 - .1 else 1; c = c.lerp(V((col[0] * .55, col[1] * .47, col[2] * .38)), min(1, d) ** 1.6 * .75)
            if eave: e = max(0, 1 - (eave - p.z) / (.9 + .8 * b)); c = c * (1 - .22 * min(1, e) ** 2)
            return c
        return f
    # ------------------------------------------------------------ стена
    def wall(s, p0, p1, z0, z1, ops=(), col=None, gable=None, m='stucco', step=.7, eave=True, depth=.18):
        p0, p1 = V((*p0, 0)), V((*p1, 0)); L = (p1 - p0).length; d = (p1 - p0) / L; M = Matrix.Translation(p0) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z')
        col = col or s.wall_c; st = step if s.lv else 1.6
        def cuts(a, b, extra):
            q = sorted({a, b, *[x for x in extra if a < x < b]}); out = [q[0]]
            for x in q[1:]:
                n = max(1, round((x - out[-1]) / st)); g = out[-1]; out += [g + (x - g) * (i + 1) / n for i in range(n)]
            return out
        us = cuts(0, L, [o['u'] + k * o['w'] / 2 for o in ops for k in (-1, 1)] + ([gable[0]] if gable else [])); zs = cuts(z0, z1, [o['z'] + k * o['h'] for o in ops for k in (0, 1)])
        nu = len(us); vs = [(u, 0, z) for z in zs for u in us]; fs = []
        for j in range(len(zs) - 1):
            for i in range(nu - 1):
                cu, cz = (us[i] + us[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
                if any(abs(cu - o['u']) < o['w'] / 2 and o['z'] < cz < o['z'] + o['h'] for o in ops): continue
                a = j * nu + i; fs.append((a, a + 1, a + nu + 1, a + nu))
        if gable:
            gu, gz = gable; f = lambda u: z1 + (gz - z1) * (u / gu if u <= gu else (L - u) / (L - gu)); b = len(vs); top = (len(zs) - 1) * nu
            vs += [(u, 0, f(u)) for u in us]
            for i in range(nu - 1):
                q = [top + i, top + i + 1, b + i + 1, b + i]
                if i == 0: q = [top, top + 1, b + 1]
                if i == nu - 2: q = [top + i, top + i + 1, b + i]
                fs.append(tuple(q))
        w = mesh_obj('w', vs, fs, smooth=False); s.add(w, m, s.weather(col, 0, z1 if eave else None) if m == 'stucco' else col, M)
        for o in ops: s.opening(M, o, col, m, depth)
        return M
    def opening(s, M, o, col, wm, dp):
        u, z, w, h = o['u'], o['z'], o['w'], o['h']; k = o.get('kind', 'win'); a, b, c, d = u - w / 2, u + w / 2, z, z + h; lit = o.get('lit'); trim = o.get('trim', WHITE); fc = o.get('frame', WHITE)
        rv = mesh_obj('r', [(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d), (a, dp, c), (b, dp, c), (b, dp, d), (a, dp, d)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], smooth=False)
        s.add(rv, wm, tuple(x * .93 for x in col), M)
        # наличник и подоконник
        t = o.get('surr', .13); pr = .035
        if t:
            sm = o.get('surrm', 'misc'); 
            for sz, lc in (((t, .06, h + t), (a - t / 2, .03 - pr, c + (h + t) / 2)), ((t, .06, h + t), (b + t / 2, .03 - pr, c + (h + t) / 2)), ((w, .06, t), (u, .03 - pr, d + t / 2))): s.box(sz, lc, sm, trim, .008, M)
            if s.lv and o.get('cap'): s.box((w + 2 * t + .14, .16, .06), (u, -.04, d + t + .03), sm, trim, .012, M)
        if k in ('win', 'shop'): s.box((w + 2 * t + .10, .20, .06), (u, -.03, c - .03), 'stone', STONE, .01, M)
        else: s.box((w + 2 * t + .1, .34, .10), (u, -.06, c - .05), 'stone', STONE, .015, M)
        yg = dp - .035; cell = o.get('cell', s.r.randrange(2)) + (2 if lit else 0); cx, cy = (cell % 2) * .5, (cell // 2) * .5
        if k in ('win', 'shop', 'balc'):
            z2 = c
            if k == 'balc': z2 = c + .42; s.box((w, .05, .42), (u, yg, c + .21), 'misc', fc, .006, M)
            g = quad('g', [(a, yg, z2), (b, yg, z2), (b, yg, d), (a, yg, d)], None, [(cx + .01, cy + .01), (cx + .49, cy + .01), (cx + .49, cy + .49), (cx + .01, cy + .49)]); s.add(g, 'window_lit' if lit else 'window', (1, 1, 1), M, uv=False)
            f = .055
            for x in (a + f / 2, b - f / 2): s.box((f, .05, d - z2), (x, yg - .02, (z2 + d) / 2), 'misc', fc, .006, M)
            for zz in (z2 + f / 2, d - f / 2): s.box((w - 2 * f, .05, f), (u, yg - .02, zz), 'misc', fc, .006, M)
            nv = o.get('nv', max(1, round(w / .55) - 1)); nh = o.get('nh', 2 if h > 1 else 1)
            for i in range(nv): x = a + w * (i + 1) / (nv + 1); s.box((.06 if i == nv // 2 else .03, .045, d - z2 - 2 * f), (x, yg - .02, (z2 + d) / 2), 'misc', fc, .006 if s.lv else 0, M)
            if s.lv:
                for i in range(nh): s.box((w - 2 * f, .035, .028), (u, yg - .018, z2 + (d - z2) * (i + 1) / (nh + 1)), 'misc', fc, 0, M)
        if k == 'door':
            dc = o.get('door', (.05, .12, .12)); top = .42 if h > 2.3 else 0
            s.box((w, .05, h - top), (u, yg, c + (h - top) / 2), 'misc', dc, .004, M)
            if top:
                g = quad('g', [(a, yg, d - top), (b, yg, d - top), (b, yg, d), (a, yg, d)], None, [(.51, .55), (.99, .55), (.99, .9), (.51, .9)]); s.add(g, 'window_lit', (1, 1, 1), M, uv=False); s.box((w, .06, .06), (u, yg - .02, d - top), 'misc', dc, .008, M)
            if s.lv:
                n = 2 if w > 1.05 else 1; pw = w / n
                for i in range(n):
                    x = a + pw * (i + .5)
                    for zz, hh in ((.42, .52), (1.02, .46), (1.60, .50)): s.box((pw * .66, .03, hh), (x, yg - .03, c + zz), 'misc', tuple(q * 1.15 for q in dc), .012, M)
                s.box((.03, .06, .14), (u + (.05 if n == 2 else w * .36), yg - .055, c + 1.05), 'misc', (.5, .36, .12), .008, M)
        sc = o.get('shut')
        if sc:
            sw = w / 2 + .02; an = o.get('ang', (s.r.uniform(4, 16), s.r.uniform(4, 16)))
            for sd in (-1, 1):
                R = M @ Matrix.Translation((u + sd * w / 2, -.05, c)) @ Matrix.Rotation(rad(sd * -an[0 if sd < 0 else 1]), 4, 'Z')
                if s.lv:
                    for sz, lc in (((.06, .035, h), (sd * .03, 0, h / 2)), ((.06, .035, h), (sd * (sw - .03), 0, h / 2)), ((sw - .12, .035, .07), (sd * sw / 2, 0, .035)), ((sw - .12, .035, .07), (sd * sw / 2, 0, h - .035)), ((sw - .12, .035, .06), (sd * sw / 2, 0, h * .5))): s.box(sz, lc, 'misc', sc, .005, R)
                    n = max(6, int((h - .2) / .085))
                    vs = []; fs = []
                    for i in range(n):
                        zz = .09 + (h - .18) * (i + .5) / n; b0 = len(vs); x0, x1 = sorted((sd * .055, sd * (sw - .055))); vs += [(x0, -.016, zz - .03), (x1, -.016, zz - .03), (x1, .012, zz + .03), (x0, .012, zz + .03)]; fs.append((b0, b0 + 1, b0 + 2, b0 + 3))
                    s.add(mesh_obj('sl', vs, fs, smooth=False), 'misc', tuple(q * .85 for q in sc), R)
                    s.add(mesh_obj('sb', [(min(sd * .05, sd * (sw - .05)), .014, .07), (max(sd * .05, sd * (sw - .05)), .014, .07), (max(sd * .05, sd * (sw - .05)), .014, h - .07), (min(sd * .05, sd * (sw - .05)), .014, h - .07)], [(3, 2, 1, 0), (0, 1, 2, 3)][:1], smooth=False), 'misc', tuple(q * .6 for q in sc), R)
                else: s.box((sw, .03, h), (sd * sw / 2, 0, h / 2), 'misc', tuple(q * .85 for q in sc), 0, R)
        if o.get('awn'): s.awning(M, u, d + .28, w + .5, *o['awn'])
        if o.get('balcony'): s.balcony(M, u, c - .02, *o['balcony'])
        if o.get('box') and s.lv: s.flowerbox(M, u, c, w)
    # ------------------------------------------------------------ детали
    def balcony(s, M, u, z, w=2.2, dp=.85):
        s.box((w, dp, .13), (u, -dp / 2, z - .065), 'stone', STONE, .02, M); s.box((w - .12, dp - .06, .07), (u, -dp / 2 + .03, z - .165), 'misc', WHITE, .015, M)
        for x in (-w * .36, w * .36): s.box((.13, dp * .7, .24), (u + x, -dp * .33, z - .30), 'misc', WHITE, .03, M, taper=(1, 1.25))
        s.rail(M, [(u - w / 2 + .05, -.02, z), (u - w / 2 + .05, -dp + .06, z), (u + w / 2 - .05, -dp + .06, z), (u + w / 2 - .05, -.02, z)])
    def rail(s, M, pts, h=1.0, gap=.13, col=IRON):
        up = V((0, 0, 1))
        for a, b in zip(pts, pts[1:]):
            a, b = V(a), V(b); 
            for zz, r in ((h, .022), (.10, .012)) if s.lv else ((h, .03), (.1, .02)): s.add(tube('r', [a + up * zz, b + up * zz], r, None, 6 if s.lv else 4), 'misc', col, M)
            n = max(1, int((b - a).length / (gap if s.lv else gap * 2.5)))
            for i in range(n + 1):
                p = a.lerp(b, i / n); t = .016 if i in (0, n) else .008
                if s.lv or i % 1 == 0: s.add(tube('p', [p + up * .02, p + up * h], t * (1 if s.lv else 1.5), None, 4 if i not in (0, n) else 6, caps=False), 'misc', col, M)
                if s.lv and i % 4 == 2: s.add(lathe('k', [(.001, -.03), (.022, 0), (.001, .03)], 5, None, 'Z', p + up * h * .55), 'misc', col, M)
    def awning(s, M, u, z, w, c1=(.62, .10, .05), c2=(.82, .77, .66), dp=1.25, dr=.55):
        n = int(w / .22) | 1; vs = []; fs = []; cols = []
        for i in range(n):
            x0, x1 = u - w / 2 + w * i / n, u - w / 2 + w * (i + 1) / n; b = len(vs); sag = -.03
            for x in (x0, x1): vs += [(x, -.02, z), (x, -dp * .5, z - dr * .5 + sag), (x, -dp, z - dr), (x, -dp - .01, z - dr - .22 + (.0 if s.lv else 0))]
            vs.append(((x0 + x1) / 2, -dp - .01, z - dr - .27)); fs += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 8, b + 7, b + 6)]; cols += [i % 2] * 3
        for k in (0, 1):
            ff = [f for f, q in zip(fs, cols) if q == k]; o = two_sided('aw', vs, ff)
            if o.data.polygons[0].normal.z < 0: pass
            o.data.update(); s.add(o, 'misc', (c1, c2)[k], M)
        for sd in (-1, 1): s.add(tube('aa', [(u + sd * (w / 2 - .03), -.02, z - dr - .15), (u + sd * (w / 2 - .03), -dp, z - dr)], .014, None, 5), 'misc', IRON, M)
    def flowerbox(s, M, u, z, w):
        s.box((w * .9, .20, .17), (u, -.17, z + .06), 'misc', (.36, .14, .07), .012, M, taper=(1.05, 1.15)); r = s.r; vs = []
        s.vine([M @ V((u + (i / 7 - .5) * w * .85, -.18, z + .20 + r.uniform(0, .05))) for i in range(8)], .20, n=2, out=(M.to_3x3() @ V((0, -1, .8))))
    def pot(s, x, y, z=0, r=.22, h=.36, plant=True, col=(.42, .17, .08)):
        s.add(lathe('pot', [(.001, 0), (r * .62, 0), (r * .95, h * .82), (r * 1.08, h * .84), (r * 1.08, h), (r * .9, h), (r * .86, h * .86), (.001, h * .86)], 14 if s.lv else 8, None, 'Z', (x, y, z)), 'misc', col)
        if plant: s.vine([V((x + s.r.uniform(-.1, .1), y + s.r.uniform(-.1, .1), z + h + .10 + .12 * i)) for i in range(3)], .34, n=5, out=(0, 0, 1))
    def lamp(s, M, u, z):
        s.add(tube('la', smooth_path([(u, 0, z), (u, -.16, z + .10), (u, -.28, z + .04)], 4), .012, None, 5), 'misc', IRON, M)
        s.add(lathe('lb', [(.001, .06), (.06, .02), (.115, -.05), (.10, -.05)], 10, None, 'Z', (u, -.28, z)), 'misc', IRON, M); o = lathe('lc', [(.001, -.02), (.045, -.05), (.04, -.10), (.001, -.12)], 8, None, 'Z', (u, -.28, z)); s.add(o, 'lamp_glow' if 'lamp_glow' in S else 'misc', (1, .72, .38), M)
    # ------------------------------------------------------------ крыша
    def slope(s, a, b, c, d, th=.07, eave=True, col=(1, 1, 1)):
        """a-b низ (карниз), c-d верх; a,b,c,d против часовой если смотреть снаружи."""
        a, b, c, d = map(V, (a, b, c, d)); ux = (b - a).normalized(); L = (b - a).length; n = (b - a).cross(d - a).normalized(); uy = n.cross(ux); H = (d - a).dot(uy)
        nu = max(1, round(L / (.8 if s.lv else 2.5))); nv = max(1, round(H / (.8 if s.lv else 2.5))); vs = []; uv = []
        for j in range(nv + 1):
            for i in range(nu + 1): p = a.lerp(b, i / nu).lerp(d.lerp(c, i / nu), j / nv); vs.append(p + n * th); uv.append(((p - a).dot(ux) / S['roof'][0], (p - a).dot(uy) / S['roof'][1]))
        fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        o = mesh_obj('sl', vs, fs); l = o.data.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', uv[x.vertex_index]) for i, x in enumerate(o.data.loops)]; k = s.seed * 3.1
        s.add(o, 'roof', lambda p, q: V(col) * (1 + .22 * noise.noise(V((p.x * .5 + k, p.y * .5, p.z * .5)))) , None, uv=False)
        o = mesh_obj('un', [a, b, c, d, a + n * th, b + n * th, c + n * th, d + n * th], [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], smooth=False); s.add(o, 'misc', (.42, .30, .20))
        if eave and s.lv:
            nb = int(L / .22 + .5)
            for i in range(nb):
                p = a + ux * (.22 * (i + .5)); 
                if (p - a).length > L - .05: break
                R = Matrix((( *ux.to_tuple(), 0), (*uy.to_tuple(), 0), (*n.to_tuple(), 0), (0, 0, 0, 1))).transposed(); g = s.r.uniform(.75, 1.2); t = lathe('bt', [(.066, .30), (.082, -.05), (.066, -.05)], 6, None, 'Y', (0, 0, 0), arc=(rad(-90), rad(90)))
                s.add(t, 'misc', (.40 * g, .155 * g, .075 * g), Matrix.Translation(p + n * (th - .012)) @ R)
    def ridge(s, a, b, r=.12):
        a, b = V(a), V(b); L = (b - a).length; d = (b - a) / L; n = max(1, round(L / .40)) if s.lv else 1; Q = d.to_track_quat('Y', 'Z').to_matrix().to_4x4()
        for i in range(n):
            g = s.r.uniform(.8, 1.2); t = lathe('rt', [(r, -.02), (r * .86, L / n + .02)] if s.lv else [(r, 0), (r, L)], 6 if s.lv else 4, None, 'Y', arc=(rad(-100), rad(100))); s.add(t, 'misc', (.40 * g, .155 * g, .075 * g), Matrix.Translation(a + d * (i * L / n)) @ Q)
            if s.lv and i in (0, n - 1): pass
        for p, sg in ((a, -1), (b, 1)):
            o = lathe('rc', [(.001, 0), (r * .98, 0)], 6, None, 'Y', arc=(rad(-100), rad(100))); s.add(o, 'misc', (.40, .30, .22), Matrix.Translation(p + d * sg * .012) @ Q @ (Matrix.Rotation(math.pi, 4, 'Z') if sg < 0 else Matrix()))
    def gable(s, x0, x1, y0, y1, ze, zr, axis='x', ov=.38, og=.22, col=(1, 1, 1)):
        """Двускатная крыша. axis — направление конька."""
        if axis == 'x':
            ym = (y0 + y1) / 2; k = (zr - ze) / (ym - y0); za = ze - ov * k
            s.slope((x0 - og, y0 - ov, za), (x1 + og, y0 - ov, za), (x1 + og, ym, zr), (x0 - og, ym, zr), col=col); s.slope((x1 + og, y1 + ov, za), (x0 - og, y1 + ov, za), (x0 - og, ym, zr), (x1 + og, ym, zr), col=col)
            s.ridge((x0 - og - .03, ym, zr + .045), (x1 + og + .03, ym, zr + .045))
            for sx, sg in ((x0 - og, -1), (x1 + og, 1)):
                for y in (y0 - ov, y1 + ov): s.ridge(V((sx, y, za + .035)), V((sx, ym, zr + .035)), .085)
            if s.lv:
                for i in range(int((x1 - x0) / .62) + 1):
                    x = x0 + .1 + i * .62
                    for y, sg in ((y0, -1), (y1, 1)): s.box((.09, ov * .92, .11), (x, y + sg * ov * .46, ze - ov * .46 * k - .075), 'misc', WOOD, 0, None, (sg * -math.atan(k), 0, 0))
        else:
            xm = (x0 + x1) / 2; k = (zr - ze) / (xm - x0); za = ze - ov * k
            s.slope((x0 - ov, y1 + og, za), (x0 - ov, y0 - og, za), (xm, y0 - og, zr), (xm, y1 + og, zr), col=col); s.slope((x1 + ov, y0 - og, za), (x1 + ov, y1 + og, za), (xm, y1 + og, zr), (xm, y0 - og, zr), col=col)
            s.ridge((xm, y0 - og - .03, zr + .045), (xm, y1 + og + .03, zr + .045))
            for y in (y0 - og, y1 + og):
                for x in (x0 - ov, x1 + ov): s.ridge(V((x, y, za + .035)), V((xm, y, zr + .035)), .085)
            if s.lv:
                for i in range(int((y1 - y0) / .62) + 1):
                    y = y0 + .1 + i * .62
                    for x, sg in ((x0, -1), (x1, 1)): s.box((ov * .92, .09, .11), (x + sg * ov * .46, y, ze - ov * .46 * k - .075), 'misc', WOOD, 0, None, (0, sg * math.atan(k), 0))
    def chimney(s, x, y, z0, z1, w=.62, d=.5):
        c = s.weather(s.wall_c, -9); s.box((w, d, z1 - z0), (x, y, (z0 + z1) / 2), 'stucco', c, .015); s.box((w + .14, d + .14, .08), (x, y, z1 + .02), 'misc', WHITE, .015)
        for a in (-1, 1):
            for b in (-1, 1): s.box((.09, .09, .26), (x + a * (w / 2 - .06), y + b * (d / 2 - .06), z1 + .19), 'stucco', c, .01)
        s.box((w - .1, d - .1, .02), (x, y, z1 + .07), 'misc', (.03, .025, .02), 0)
        s.slope((x - w / 2 - .08, y - d / 2 - .08, z1 + .30), (x + w / 2 + .08, y - d / 2 - .08, z1 + .30), (x + w / 2 + .08, y, z1 + .48), (x - w / 2 - .08, y, z1 + .48), .04, False); s.slope((x + w / 2 + .08, y + d / 2 + .08, z1 + .30), (x - w / 2 - .08, y + d / 2 + .08, z1 + .30), (x - w / 2 - .08, y, z1 + .48), (x + w / 2 + .08, y, z1 + .48), .04, False)
    def pipe(s, x, y, z, sx=0, sy=-1):
        s.add(tube('dp', [(x, y, z), (x, y, .12), (x + sx * .12, y + sy * .12, .04)], .045, None, 7 if s.lv else 4), 'misc', (.30, .27, .22))
        if s.lv:
            for zz in (.8, z * .5, z - .4): s.add(lathe('cl', [(.05, -.02), (.056, -.02), (.056, .02), (.05, .02)], 8, None, 'Z', (x, y, zz)), 'misc', IRON)
    def plinth(s, x0, x1, y0, y1, h=.35, e=.06, z0=-1.6):
        s.box((x1 - x0 + 2 * e, y1 - y0 + 2 * e, h - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (h + z0) / 2), 'stone', STONE, .03)
    def tower(s, rz, z0, z1, m='stucco', col=(1, 1, 1), seg=28, step=.9, c=(0, 0), caps=False):
        """Круглая башня: rz(z) -> радиус; UV по окружности."""
        seg = seg if s.lv else max(10, seg // 2); nz = max(1, round((z1 - z0) / (step if s.lv else step * 3))); zs = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]; k = max(1, round(2 * math.pi * rz((z0 + z1) / 2) / S[m][0])); vs = []; fs = []; uv = []
        for j, z in enumerate(zs):
            for i in range(seg + 1): a = 2 * math.pi * i / seg; vs.append((c[0] + rz(z) * math.cos(a), c[1] + rz(z) * math.sin(a), z)); uv.append((k * i / seg, z / S[m][1]))
        for j in range(nz):
            for i in range(seg): q = j * (seg + 1) + i; fs.append((q, q + 1, q + seg + 2, q + seg + 1))
        o = mesh_obj('tw', vs, fs); l = o.data.uv_layers.new(name='UVMap'); [setattr(l.data[i], 'uv', uv[x.vertex_index]) for i, x in enumerate(o.data.loops)]
        N = [v.normal.copy() for v in o.data.vertices]
        for j in range(nz + 1): a, b = j * (seg + 1), j * (seg + 1) + seg; n = (N[a] + N[b]).normalized(); N[a] = N[b] = n
        o.data.normals_split_custom_set_from_vertices(N); s.add(o, m, col, None, uv=False)
    def ring(s, inner, outer, y0, y1, m='stucco', col=(1, 1, 1), M=None, back=True, soffit=None, outer_face=True, cut=0):
        """Стенка между двумя контурами (x,z) одинаковой длины: лицо y0, изнанка y1, свод, верх."""
        n = len(inner); sm = soffit or m
        def strip(a, b, fl):
            vs = [*a, *b]; k = len(a); f = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]; o = mesh_obj('rg', vs, f if not fl else [q[::-1] for q in f], smooth=False); return o
        I0, O0, I1, O1 = [(x, y0, z) for x, z in inner], [(x, y0, z) for x, z in outer], [(x, y1, z) for x, z in inner], [(x, y1, z) for x, z in outer]
        def cutg(o):
            if cut:
                bm = bmesh.new(); bm.from_mesh(o.data)
                for ax in (0, 2):
                    q = [v.co[ax] for v in bm.verts]; a_, b_ = min(q), max(q)
                    for i in range(1, int((b_ - a_) / cut) + 1): no = [0, 0, 0]; no[ax] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=[(a_ + i * cut) * k for k in no], plane_no=no, dist=1e-3)
                bm.to_mesh(o.data); bm.free()
            return o
        a = strip(I0, O0, False); fl = a.data.polygons[n // 2].normal.y > 0; bpy.data.objects.remove(a)
        s.add(cutg(strip(I0, O0, fl)), m, col, M)
        if back: s.add(cutg(strip(I1, O1, not fl)), m, col, M)
        so = strip(I0, I1, not fl); s.arcuv(so, inner, S[sm]); so.data.polygons.foreach_set('use_smooth', [True] * len(so.data.polygons)); sharp_angle(so, 40); s.add(so, sm, col, M, uv=False)
        if outer_face: s.add(strip(O0, O1, fl), m, col, M)
    def voussoirs(s, pts, w, y0, y1, M=None, col=STONE, key=None, m='stone'):
        """Клинья вдоль контура pts [(x,z)] толщиной w наружу; каждый камень отдельный."""
        P = [V((x, 0, z)) for x, z in pts]; n = len(P) - 1; cz = min(p.z for p in P)
        def nr(i): t = P[min(n, i + 1)] - P[max(0, i - 1)]; q = V((t.z, 0, -t.x)).normalized(); c = P[i] - V((0, 0, cz - 1)); return q if q.dot(c) > 0 else -q
        for i in range(n):
            k = i == n // 2 and key; ww = w * (key or 1) if k else w * s.r.uniform(.94, 1.08); e = s.r.uniform(-.015, .02) + (.07 if k else 0); g = (P[i + 1] - P[i]).normalized() * .008; a, b = P[i] + g, P[i + 1] - g; c, d = P[i + 1] + nr(i + 1) * ww - g, P[i] + nr(i) * ww + g; r = s.r.uniform(.82, 1.12)
            o = mesh_obj('vs', [q + V((0, y, 0)) for y in (y0 - e, y1) for q in (a, b, c, d)], [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], smooth=False); recalc(o)
            if s.lv and m == 'stone': bevel(o, .018, 1, 30, False); apply_all(o)
            s.add(o, m, tuple(q * r for q in col), M)
    def arcuv(s, o, pts, sc):
        L = [0]; 
        for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        n = len(pts); l = o.data.uv_layers.new(name='UVMap')
        for i, x in enumerate(o.data.loops): l.data[i].uv = (o.data.vertices[x.vertex_index].co.y / sc[0], L[x.vertex_index % n] / sc[1])
    # ------------------------------------------------------------ зелень
    def vine(s, pts, size=.5, n=3, out=(0, -1, .3), cells=(0, 1)):
        c = s.cards(); n = n if s.lv else max(1, n // 3); size = size if s.lv else size * 1.6; o_ = V(out).normalized()
        for p in pts:
            for i in range(n):
                q = V(p) + V((s.r.gauss(0, 1), s.r.gauss(0, 1), s.r.gauss(0, 1))) * size * .28; d = (o_ + V((s.r.gauss(0, .6), s.r.gauss(0, .6), s.r.gauss(-.1, .6)))).normalized(); t = s.r.uniform(.8, 1.1)
                c.card(q - d * size * .3, d, V((s.r.gauss(0, 1), s.r.gauss(0, 1), 1)), size * .9, size, s.r.choice(cells), 2, V(p) - o_ * size, ao=s.r.uniform(.7, 1), nmix=.7, tint=(t, t, t))
    def cards(s):
        if not hasattr(s, '_c'):
            if '_f' not in _T: _T['_f'] = foliage_mat('foliage_vine', bougain())
            s._c = Cards(_T['_f'])
        return s._c
    def build(s, name, ao=.55, samples=40):
        o = s.B.build(name); o.data.materials.foreach_set if 0 else None
        vert_ao(o, samples if s.lv else 24, ao, (.42, 1.), ('window', 'window_lit', 'lamp_glow'))
        out = [o]
        if hasattr(s, '_c') and s._c.v: v = s._c.obj('foliage_vine'); out.append(v)
        return out

def bougain():
    lm = leaf_mat('vl', (.045, .11, .022), (.13, .24, .05)); fm = leaf_mat('vf', (.38, .015, .16), (.80, .10, .42)); wood = leaf_mat('vw', (.10, .06, .04), (.16, .10, .06))
    def cell(fl):
        def f(r):
            A, F, W = Sprig(), Sprig(), Sprig()
            for k in range(11):
                a = rad(r.uniform(-62, 62)); L = r.uniform(.8, 1.75) * math.cos(a * .55); p = V((0, 0, .02)); d = V((math.sin(a), r.uniform(-.3, .3), math.cos(a))); W.blade(p, d, L, .022, .5, bend=-.1)
                for i in range(13):
                    t = .15 + .85 * i / 12; q = p + d * L * t; g = d * .5 + V((r.uniform(-1, 1), r.uniform(-1, -.1), r.uniform(-.5, .8)))
                    if r.random() < fl * (.35 + .75 * t):
                        for j in range(3): b = rad(120 * j + r.uniform(-20, 20)); F.blade(q + V((0, -.05, 0)), V((math.cos(b), -.5, math.sin(b))), r.uniform(.15, .21), .15, r.random(), n=3, shape=lambda t: math.sin(math.pi * (t * .8 + .15)) )
                    else: A.blade(q, g, r.uniform(.20, .30), .15, r.random(), bend=-.2, n=3, shape=lambda t: math.sin(math.pi * (t * .85 + .1)))
            return [A.obj(lm), F.obj(fm), W.obj(wood)] if F.v else [A.obj(lm), W.obj(wood)]
        return f
    return render_atlas('bougain', [cell(.62), cell(.30), cell(0.), cell(.08)], 512)
