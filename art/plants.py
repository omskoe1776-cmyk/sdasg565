"""Кипарис, агава, кусты, трава."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from foliage import *
only = [a for a in sys.argv[1:] if a in ('cypress', 'agave', 'bush', 'grass')] or ['cypress', 'agave', 'bush', 'grass']

if 'cypress' in only:
    reset(); rng = R_(5)
    def spray(r):
        m = leaf_mat('cy', (.030, .085, .030), (.17, .29, .085)); s = Sprig()
        def br(p, d, L, dep):
            d = V(d).normalized(); n = int(L / .035)
            for i in range(n):
                q = V(p) + d * L * i / n; t = i / n
                for sd in (-1, 1):
                    v = (d + V((d.z * sd, 0, -d.x * sd)) * r.uniform(.35, .8) + V((0, r.gauss(0, .4), 0))).normalized(); s.blade(q, v, .085 * (1 - .4 * t), .036, r.random() * (.5 + .5 * t), n=2, tip=.5)
                if dep and i % 3 == 1: sd = 1 if (i // 3) % 2 else -1; br(q, d + V((d.z * sd, 0, -d.x * sd)) * r.uniform(.5, .85) + V((0, r.uniform(-.3, .3), 0)), L * (.52 - .25 * t), dep - 1)
        for a in (-.42, -.2, 0, .2, .42): br((a * .35, 0, 0), (a, 0, 1), 1.7 - abs(a) * .9, 2)
        return [s.obj(m)]
    im = render_atlas('cypress_leaf', [spray] * 4, 1024, 2); fm = foliage_mat('foliage_cypress', im)
    bc, bn = bark_img('bark_cyp', 256, (.05, .035, .025), (.24, .17, .12), 3, 9); bm_ = tex_mat(mat('bark', (1, 1, 1), 0, .9), bc, bn)
    H = 8.6; Rm = .92; prof = lambda t: Rm * interp(t, [(0, .52), (.10, .86), (.28, 1), (.55, .84), (.80, .47), (.93, .19), (1, .03)])
    C = Cards(fm); L1 = Cards(fm); N = 620; z0 = .45
    core = lathe('core', [(prof(t) * .62, z0 + .1 + (H - z0 - .5) * t) for t in [i / 9 for i in range(10)]], 9, mat('foliage_core', (.022, .045, .016), 0, .95), 'Z'); recalc(core)
    for v in core.data.vertices: v.co += V((noise.noise(v.co * .9), noise.noise(v.co * .9 + V((9, 0, 0))), 0)) * .22
    for i in range(N):
        t = ((i + .5) / N) ** .86; a = i * 2.39996 + rng.uniform(-.3, .3); lump = 1 + .20 * noise.noise(V((math.cos(a) * 1.5, math.sin(a) * 1.5, t * 6))); r = prof(t) * lump; z = z0 + (H - z0) * t * .93
        o = V((math.cos(a), math.sin(a), 0)); p = o * r * rng.uniform(.52, .72) + V((0, 0, z - .15)); s_ = (.62 + .5 * r / Rm) * rng.uniform(.8, 1.15) * (1 if t < .85 else .8)
        d = (V((0, 0, 1)) + o * rng.uniform(.10, .42) + V((rng.gauss(0, .10), rng.gauss(0, .10), 0)))
        ao = lambda q, r=r: min(1, max(.35, .30 + .85 * (math.hypot(q.x, q.y) / max(r, .1)) ** 1.6)) * (.72 + .28 * min(1, q.z / 2.2)); g = rng.uniform(.82, 1.12)
        up = o + V((-o.y, o.x, 0)) * rng.uniform(-.75, .75)
        ce = V((0, 0, p.z - .35)); C.card(p, d, up, s_ * .82, s_ * 1.12, rng.randrange(4), 2, ce, ao, .06, (1, 1, .5), .8, (g * rng.uniform(.95, 1.12), g, g), rng.random() < .5)
        if i % 3 == 0: L1.card(p, d, up, s_ * 1.5, s_ * 1.6, rng.randrange(4), 2, ce, ao, 0, (1, 1, .5), .8, (g, g, g))
    B = Builder(); B.add(limb('trunk', smooth_path([(0, 0, -.3), (.02, 0, .3), (0, .02, 1.2), (0, 0, 2.5)], 2), [.24, .20, .15, .14, .12, .1, .06], bm_, 8, .8, lambda p: .5 + .4 * min(1, abs(p.z)), .2)); tr = B.build('trunk'); fo = C.obj()
    B = Builder(); B.add(core); co = B.build('foliage_core')
    c1 = co.copy(); c1.data = co.data.copy(); link(c1); t1 = tr.copy(); t1.data = tr.data.copy(); link(t1); m = t1.modifiers.new('d', 'DECIMATE'); m.ratio = .4; apply_all(t1)
    export('cypress', [tr, fo, co], 'tree', 'Кипарис, плотное пламя.', [t1, L1.obj('f1'), c1], tex=1024, q=60, extra={'trunk_radius': .2})

if 'agave' in only:
    reset(); rng = R_(2)
    n = 256; yy, xx = np.mgrid[0:n, 0:n] / n; e = np.abs(xx - .5) * 2; r_ = np.random.default_rng(1); st = np.repeat(r_.random((1, n)), n, 0); st = (st + np.roll(st, 1, 1) + np.roll(st, 2, 1)) / 3
    base = np.array((.13, .24, .19)); lt = np.array((.33, .46, .36)); ye = np.array((.60, .52, .22)); t = np.clip(.25 + .5 * yy + .35 * (st - .5), 0, 1)[..., None]; col = base * (1 - t) + lt * t
    k = np.clip((e - .80) * 9, 0, 1)[..., None]; col = col * (1 - k) + ye * k; k = np.clip((yy - .95) * 30, 0, 1)[..., None]; col = col * (1 - k) + np.array((.10, .05, .03)) * k; k = np.clip((.12 - yy) * 8, 0, 1)[..., None]; col = col * (1 - k) + np.array((.55, .58, .42)) * k
    ci, cn = color_normal('agave', col, st * .02, 3); m = tex_mat(mat('agave', (1, 1, 1), 0, .52, spec=.4), ci)
    def make(N, seg, wd):
        vs = []; fs = []; uv = []; c = []
        for i in range(N):
            u = i / (N - 1); a = i * 2.39996 + rng.uniform(-.15, .15); el = rad(84 - 70 * u ** .8 + rng.uniform(-6, 6)); L = (.62 + .52 * min(1, u * 1.8)) * rng.uniform(.88, 1.1); w = .125 * rng.uniform(.9, 1.1); o = V((math.cos(a), math.sin(a), 0)); sd = V((-o.y, o.x, 0)); p = V((0, 0, .05)) + o * .05 * u; droop = rng.uniform(.25, .75) * u; b = len(vs)
            for j in range(seg + 1):
                t = j / seg; ang = el - droop * t * t * 1.3 + .30 * t * (1 - u) - .15; d = o * math.cos(ang) + V((0, 0, math.sin(ang))); nn = sd.cross(d) * -1 if sd.cross(d).z < 0 else sd.cross(d)
                if j: p = p + d * L / seg
                hw = w * interp(t, [(0, .72), (.15, .62), (.45, 1), (.75, .66), (.94, .16), (1, .015)]); cup = hw * (.55 - .25 * t); tk = .030 * (1 - t) ** .7 + .003
                for q, (x, h) in enumerate(((-1, cup), (-.5, cup * .22), (0, 0), (.5, cup * .22), (1, cup)) if wd else ((-1, cup), (0, 0), (1, cup))):
                    vs.append(p + sd * hw * x + nn * h); uv.append((.5 + .49 * x, t)); g = min(1, .28 + 1.0 * t + .25 * (1 - u)); c.append((g, g, g, 1))
                vs.append(p - nn * tk + nn * cup * .1); uv.append((.35, t * .9)); g = min(1, .22 + .6 * t); c.append((g, g, g, 1))
            k = 6 if wd else 4
            for j in range(seg):
                for q in range(k - 1): fs.append((b + j * k + q, b + (j + 1) * k + q, b + (j + 1) * k + q + 1, b + j * k + q + 1)) if False else fs.append((b + j * k + q, b + j * k + q + 1, b + (j + 1) * k + q + 1, b + (j + 1) * k + q))
                fs.append((b + j * k + k - 1, b + j * k, b + (j + 1) * k, b + (j + 1) * k + k - 1))
        # последний столбец — «спинка»: q=k-2 -> k-1 замыкает нижнюю сторону
        o = mesh_obj('agave', vs, fs, [m]); me = o.data; l = me.uv_layers.new(name='UVMap'); li = [x.vertex_index for x in me.loops]; l.data.foreach_set('uv', np.array([uv[i] for i in li]).ravel())
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.array(c, np.float32).ravel()); recalc(o); sharp_angle(o, 50); return o
    export('agave', [make(38, 7, True)], 'plant', 'Агава 1.9 м в диаметре.', [make(20, 4, False)], tex=256, q=85)

if 'bush' in only:
    def leaves(c1, c2, L, w, dens, flower=None):
        def fn(r):
            m = leaf_mat('lf', c1, c2); s = Sprig(); tw = mat('twig', (.13, .08, .045), 0, .9); obs = []; fl = Sprig(); shp = lambda t: math.sin(math.pi * min(1, t * .93 + .05)) ** .8
            for a in (-.75, -.5, -.25, 0, .22, .5, .78):
                Lb = r.uniform(1.25, 1.7) * (1 - .25 * abs(a)); path = smooth_path([(a * .15, 0, 0), (a * .5, r.uniform(-.1, .1), Lb * .5), (a * r.uniform(.9, 1.1), 0, Lb)], 6); obs.append(tube('t', path, .012, tw, 4))
                for i, p in enumerate(path[1:]):
                    d = (p - path[i]).normalized()
                    for k in range(dens): v = (d * r.uniform(.2, 1) + V((r.gauss(0, .8), r.gauss(0, .8), r.gauss(0, .4)))).normalized(); s.blade(p, v, L * r.uniform(.7, 1.15), w, min(1, max(0, r.gauss(.45 + .2 * p.z / 2, .25))), r.uniform(-.3, .3), up=V((r.gauss(0, .4), -1, r.gauss(0, .4))), n=4, shape=shp)
                    if flower and i > 6:
                        for k in range(5): v = V((r.gauss(0, 1), r.gauss(0, 1) - .6, r.gauss(0, 1) + .5)).normalized(); fl.blade(p, v, .085, .055, r.random(), .2, up=V((r.gauss(0, .5), -1, 0)), n=3, shape=shp)
            obs.append(s.obj(m))
            if flower: obs.append(fl.obj(leaf_mat('fl', *flower)))
            return obs
        return fn
    def bush(name, seed, fn, blobs, n, sz, note):
        reset(); rng = R_(seed); im = render_atlas(name + '_leaf', [fn] * 4, 512, 2); fm = foliage_mat('foliage_' + name, im); C = Cards(fm); L1 = Cards(fm); zt = max(b[2] + b[3] for b in blobs)
        for bx, by, bz, r in blobs:
            for i in range(n):
                th = rng.uniform(0, 6.283); el = math.asin(rng.uniform(-.25, 1)); d = V((math.cos(th) * math.cos(el), math.sin(th) * math.cos(el), math.sin(el))); c = V((bx, by, bz)); p = c + V((d.x, d.y, d.z * .8)) * r * rng.uniform(.15, .5); p.z = max(p.z, -.02); s_ = r * rng.uniform(.72, .95) * sz
                ao = lambda q, c=c, r=r: min(1, max(.52, .48 + .55 * (q - c).length / r)) * (.72 + .28 * min(1, max(0, q.z) / (zt * .7))); g = rng.uniform(.85, 1.12); up = V((rng.gauss(0, 1), rng.gauss(0, 1), .4)); dd = d + V((0, 0, .45)); cell = rng.randrange(4); cen = V((bx * .6, by * .6, bz * .3))
                C.card(p, dd, up, s_, s_, cell, 2, cen, ao, -.1, (1, 1, 1), .85, (g, g, g * .95))
                if i % 3 == 0: L1.card(p, dd, up, s_ * 1.5, s_ * 1.4, cell, 2, cen, ao, 0, (1, 1, 1), .85, (g, g, g * .95))
            for i in range(n // 3):   # юбка у земли, чтобы куст не висел
                a = rng.uniform(0, 6.283); o = V((math.cos(a), math.sin(a), 0)); p = V((bx, by, -.10)) + o * r * rng.uniform(.25, .75); s_ = r * rng.uniform(.75, .95) * sz; g = rng.uniform(.8, 1.0)
                C.card(p, o * .55 + V((0, 0, 1)), o + V((rng.gauss(0, .4), rng.gauss(0, .4), 0)), s_ * 1.1, s_, rng.randrange(4), 2, V((bx * .6, by * .6, -.3)), lambda q: min(1, .55 + .45 * max(0, q.z) / (zt * .6)), .1, (1, 1, 1), .85, (g, g, g))
                if i % 2 == 0: L1.card(p, o * .5 + V((0, 0, 1)), o, s_ * 1.6, s_ * 1.2, rng.randrange(4), 2, V((bx * .6, by * .6, -.3)), lambda q: min(1, .55 + .45 * max(0, q.z) / (zt * .6)))
        export(name, [C.obj()], 'plant', note, [L1.obj('f1')], tex=512, q=82)
    bush('bush_a', 3, leaves((.085, .155, .040), (.36, .43, .15), .17, .06, 7), [(0, 0, .32, .72), (.62, .15, .22, .52), (-.5, .35, .25, .55), (.1, -.5, .2, .48)], 42, 1.0, 'Куст мастикового дерева.')
    bush('bush_b', 9, leaves((.10, .175, .06), (.40, .47, .22), .20, .042, 6, ((.55, .035, .11), (.85, .20, .30))), [(0, 0, .75, .72), (.45, .25, .45, .58), (-.45, .1, .42, .60), (.05, -.42, .38, .55)], 40, 1.05, 'Цветущий олеандр.')

if 'grass' in only:
    reset(); rng = R_(8); vs = []; fs = []; c = []; ns = []; m = mat('foliage_grass', (1, 1, 1), 0, .85, double=True, spec=.2)
    nt = m.node_tree; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; nt.links.new(vc.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    def make(N, seg, wk):
        vs = []; fs = []; c = []; ns = []
        for i in range(N):
            a = rng.uniform(0, 6.283); r = .20 * math.sqrt(rng.random()); o = V((math.cos(a), math.sin(a), 0)); p = o * r; L = rng.uniform(.28, .62) * (1.15 - r * 1.5); el = rad(rng.uniform(62, 88)) - r * 1.2; ben = rng.uniform(.3, 1.35); sd = V((-o.y, o.x, 0)) + V((rng.gauss(0, .5), rng.gauss(0, .5), 0)); sd.normalize(); w = rng.uniform(.0035, .0075) * wk; b = len(vs)
            tip = V((.62, .47, .22)).lerp(V((.42, .37, .15)), rng.random()); bs = V((.20, .19, .06)); hd = rng.random() < .22
            for j in range(seg + 1):
                t = j / seg; ang = el - ben * t * t; 
                if j: p = p + (o * math.cos(ang) + V((0, 0, math.sin(ang)))) * L / seg
                ww = w * (1 - .85 * t) if not hd else w * (.35 if t < .7 else 1.0 if t < .99 else .2)
                k = bs.lerp(tip, min(1, t * 1.25)) * (.45 + .55 * t)
                for s_ in (-1, 1): vs.append(p + sd * ww * s_); c.append((*k, 1)); ns.append((o * .35 + V((0, 0, 1))).normalized())
            fs += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2) for j in range(seg)]
        o = mesh_obj('g', vs, fs, [m]); at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.array(c, np.float32).ravel()); o.data.normals_split_custom_set_from_vertices(ns); return o
    export('grass_clump', [make(110, 4, 1)], 'plant', 'Пучок сухой травы, цвет целиком в COLOR_0.', [make(30, 2, 2.6)], tex=256)
