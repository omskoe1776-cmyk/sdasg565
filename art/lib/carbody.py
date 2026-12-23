"""Кузов: контрольная сетка -> Catmull-Clark с creases -> панели с настоящими зазорами и отбортовкой."""
from common import *


class Cage:
    def __init__(s):
        s.v = []; s.k = {}; s.f = []; s.p = []; s.cr = {}

    def pt(s, key, co):
        s.k[key] = len(s.v); s.v.append(V(co)); return key

    def quad(s, a, b, c, d, panel):
        f = [s.k[q] for q in (a, b, c, d)]
        f = [x for i, x in enumerate(f) if x != f[i - 1]]
        s.f.append(f); s.p.append(panel)

    def crease(s, keys, w):
        for a, b in zip(keys, keys[1:]):
            s.cr[frozenset((s.k[a], s.k[b]))] = w

    def build(s, name, levels, out_dir):
        """out_dir(center)->направление наружу для ориентации граней"""
        bm = bmesh.new()
        lp = bm.faces.layers.int.new('panel'); lc = bm.edges.layers.float.new('crease_edge')
        vs = [bm.verts.new(v) for v in s.v]
        bm.verts.index_update()
        for f, p in zip(s.f, s.p):
            fc = bm.faces.new([vs[i] for i in f]); fc[lp] = p; fc.smooth = True
        for e in bm.edges:
            w = s.cr.get(frozenset((e.verts[0].index, e.verts[1].index)))
            if w: e[lc] = w
        bm.normal_update()
        for fc in bm.faces:
            if fc.normal.dot(out_dir(fc.calc_center_median())) < 0: fc.normal_flip()
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        o = link(bpy.data.objects.new(name, me))
        m = o.modifiers.new('s', 'SUBSURF'); m.levels = levels; m.render_levels = levels
        m.boundary_smooth = 'PRESERVE_CORNERS'
        return apply_all(o)


def panelize(o, spec, gap=.0055, r=.0045, depth=.022, free=None, normal_mirror=True):
    """Разрезать по границам панелей. spec[id] = dict(mat, off=утопление, gap=False).
    free(co) -> (сделать_отбортовку, глубина) для свободных краёв. Возвращает {id: объект} и контуры границ."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    lp = bm.faces.layers.int['panel']
    # на оси симметрии нормаль без X
    bm.normal_update()
    N = {}
    for v in bm.verts:
        n = v.normal.copy()
        if abs(v.co.x) < 1e-5: n.x = 0; n.normalize()
        N[v] = n
    groups = {}
    for f in bm.faces: groups.setdefault(f[lp], []).append(f)
    out = {}; loops = {}
    for pid, fs in groups.items():
        sp = spec.get(pid)
        if not sp: continue
        off = sp.get('off', 0); fset = set(fs)
        be = {}  # граничные рёбра этой панели
        for f in fs:
            for l in f.loops:
                e = l.edge
                if abs(e.verts[0].co.x) < 1e-5 and abs(e.verts[1].co.x) < 1e-5: continue
                oth = [g for g in e.link_faces if g is not f]
                if any(g in fset for g in oth): continue
                isfree = not oth
                if isfree:
                    d = free(((e.verts[0].co + e.verts[1].co) / 2)) if free else None
                    if d is None: continue
                    be[e] = (l, f, 0, d)
                else:
                    be[e] = (l, f, sp.get('gap', gap) / 2, sp.get('depth', depth))
        vin = {}
        for e, (l, f, g, d) in be.items():
            a, b = l.vert, l.link_loop_next.vert
            t = (b.co - a.co).normalized(); n = f.normal
            inn = n.cross(t).normalized()
            for v in (a, b): vin.setdefault(v, []).append((inn, g, d))
        vs = []; ns = []; idx = {}; faces = []

        def add(co, n): vs.append(co); ns.append(n); return len(vs) - 1
        for f in fs:
            for v in f.verts:
                if v in idx: continue
                n = N[v]; co = v.co - n * off
                if v in vin:
                    L = vin[v]; g = max(x[1] for x in L)
                    dirs = [L[0][0]] + [x[0] for x in L[1:] if x[0].dot(L[0][0]) < .985]
                    if len(dirs) == 1:
                        m = V((0, 0, 0))
                        for x in L: m += x[0]
                        m.normalize(); k = 1
                    else:
                        m = (dirs[0] + dirs[1]); k = 2 / max(m.length_squared, .5); m = m * 1.0
                    m = m - n * m.dot(n)
                    dp = max(x[2] for x in L)
                    if abs(v.co.x) < 1e-5: m.x = 0
                    A = add(co + m * k * (g + r), n)
                    B = add(co + m * k * (g + r * .25) - n * r * .3, (n * .75 - m.normalized() * .6).normalized())
                    C = add(co + m * k * g - n * r * 1.2, (n * .12 - m.normalized()).normalized())
                    D = add(co + m * k * g - n * dp, -m.normalized())
                    idx[v] = (A, B, C, D)
                else:
                    idx[v] = (add(co, n),)
        for f in fs: faces.append([idx[v][0] for v in f.verts])
        for e, (l, f, g, d) in be.items():
            a, b = l.vert, l.link_loop_next.vert
            A, B = idx[a], idx[b]
            for q in range(3): faces.append([B[q], A[q], A[q + 1], B[q + 1]])
        me = bpy.data.meshes.new(f'p{pid}')
        me.from_pydata(vs, [], faces); me.materials.append(sp['mat'])
        me.polygons.foreach_set('use_smooth', [True] * len(faces))
        me.normals_split_custom_set_from_vertices(ns); me.update()
        out[pid] = link(bpy.data.objects.new(f'p{pid}', me))
        # упорядоченный контур границы (исходные координаты + нормали)
        nxt = {l.vert: l.link_loop_next.vert for e, (l, f, g, d) in be.items()}
        chains = []; starts = [v for v in nxt if v not in set(nxt.values())]
        seen = set()
        for st in starts + list(nxt):
            if st in seen: continue
            ch = [st]; seen.add(st)
            while ch[-1] in nxt and nxt[ch[-1]] not in seen:
                ch.append(nxt[ch[-1]]); seen.add(ch[-1])
            closed = nxt.get(ch[-1]) is st
            if ch[-1] in nxt and not closed: ch.append(nxt[ch[-1]])
            chains.append(([(v.co.copy(), N[v].copy()) for v in ch], closed))
        loops[pid] = chains
    bm.free()
    return out, loops


def strip(name, chain, closed, prof, m):
    """Уплотнитель/молдинг по контуру: prof [(внутрь панели, по нормали)]"""
    n = len(chain); vs = []; fs = []; q = len(prof)
    for i, (p, nn) in enumerate(chain):
        a = chain[i - 1][0] if i or closed else p
        b = chain[(i + 1) % n][0] if i < n - 1 or closed else p
        t1 = (p - a).normalized() if (p - a).length > 1e-6 else (b - p).normalized()
        t2 = (b - p).normalized() if (b - p).length > 1e-6 else t1
        t = (t1 + t2).normalized(); inn = nn.cross(t).normalized(); k = 1 / max(.5, t.dot(t1))
        if abs(p.x) < 1e-5 and not closed: inn.x = 0; nn = V((0, nn.y, nn.z)).normalized()
        for u, w in prof: vs.append(p + inn * u * k + nn * w)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for a in range(q):
            b = (a + 1) % q; fs.append((i * q + a, i * q + b, j * q + b, j * q + a))
    o = mesh_obj(name, vs, fs, [m]); recalc(o); sharp_angle(o, 50)
    return o
