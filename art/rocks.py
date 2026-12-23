"""Скалы: high-poly известняк со слоистостью и трещинами -> remesh/decimate -> запечённые normal, AO, цвет."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from common import *
only = [a for a in sys.argv if a.startswith(('rock', 'cliff'))]
N = noise

def rock_shader():
    """Цвет известняка для запекания: слои, охристые потёки, тёмные впадины, светлые рёбра."""
    m = bpy.data.materials.new('hi'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links
    nd = lambda t, **k: nt.nodes.new(t)
    tc = nd('ShaderNodeTexCoord'); g = nd('ShaderNodeNewGeometry')
    def nz(sc, det=6, z=1.):
        mp = nd('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, z); L.new(tc.outputs['Object'], mp.inputs[0]); n = nd('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L.new(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def ramp(f, stops):
        r = nd('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1) if len(c) == 3 else c
        L.new(f, r.inputs[0]); return r.outputs[0]
    def mix(f, a, b_, mode='MIX'):
        x = nd('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode
        if isinstance(f, (int, float)): x.inputs[0].default_value = f
        else: L.new(f, x.inputs[0])
        for s, v in ((6, a), (7, b_)):
            if isinstance(v, tuple): x.inputs[s].default_value = (*v, 1)
            else: L.new(v, x.inputs[s])
        return x.outputs[2]
    base = ramp(nz(.55, 5), [(.30, (.36, .30, .22)), (.50, (.52, .46, .355)), (.70, (.62, .57, .465))])
    layer = ramp(nz(1.0, 4, 5.), [(.36, (.56, .44, .31)), (.5, (1, 1, 1)), (.64, (.80, .74, .64))]); c = mix(.75, base, layer, 'MULTIPLY')
    c = mix(ramp(nz(.8, 8, .35), [(.54, (0, 0, 0)), (.66, (1, 1, 1))]), c, (.44, .27, .12))
    c = mix(ramp(nz(1.7, 9, .5), [(.58, (0, 0, 0)), (.70, (.7, .7, .7))]), c, (.24, .22, .18))
    c = mix(.55, c, ramp(nz(9, 8), [(.35, (.62, .60, .56)), (.6, (1.0, 1.0, 1.0))]), 'MULTIPLY')
    pt = g.outputs['Pointiness']; c = mix(ramp(pt, [(.42, (1, 1, 1)), (.495, (0, 0, 0))]), c, (.16, .12, .08)); c = mix(ramp(pt, [(.505, (0, 0, 0)), (.58, (.75, .75, .75))]), c, (.72, .67, .56))
    sx = nd('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], sx.inputs[0]); mm = nd('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(sx.outputs[2], mm.inputs[0]); L.new(nz(1.2, 7), mm.inputs[1])
    c = mix(ramp(mm.outputs[0], [(.46, (0, 0, 0)), (.60, (.8, .8, .8))]), c, (.30, .27, .12))   # лишайник/сухой мох сверху
    L.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; return m

def facet(p, n, seed, k):
    """Срезы плоскостями: крупные скульптурные грани."""
    r = random.Random(seed)
    for i in range(n):
        d = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .7))).normalized(); h = r.uniform(.62, .92) * k; q = p.dot(d)
        if q > h: p = p - d * (q - h) * .93
    return p

def strata(p, amp, f, seed, tilt=(.12, .06)):
    """Слои: ступенчатый профиль вдоль наклонной высоты."""
    z = p.z + p.x * tilt[0] + p.y * tilt[1] + .22 / f * N.noise(p * .9 + V((seed, 0, 0))); u = z * f; i = math.floor(u); t = u - i
    w = .5 + .5 * N.cell(V((i * 7.31 + seed, 3.3, 1.7))); ed = min(t, 1 - t); g = -math.exp(-(ed / .10) ** 2) * .9
    return amp * ((w - .5) * 1.5 + g)

def crack(p, sc, seed):
    d, _ = N.voronoi(p * sc + V((seed, seed * .7, 0))); e = d[1] - d[0]; return -math.exp(-(e / .05) ** 2)

def finish_rock(hi, name, target, kind, notes, size=1024, lod=.22, q=80, flat_uv=False, extra=None, dec=None):
    sh = rock_shader(); hi.data.materials.clear(); hi.data.materials.append(sh)
    lo = hi.copy(); lo.data = hi.data.copy(); link(lo); lo.name = name; lo.data.materials.clear(); m = mat('rock_' + name, (1, 1, 1), 0, .92, spec=.3); lo.data.materials.append(m)
    d = lo.modifiers.new('d', 'DECIMATE'); d.ratio = target / tris([hi]); d.use_collapse_triangulate = True; apply_all(lo)
    lo.data.polygons.foreach_set('use_smooth', [True] * len(lo.data.polygons)); lo.data.set_sharp_from_angle(angle=rad(180)); smart_uv(lo, 60, .006)
    col = new_image(name + '_c', size, srgb=True); nor = new_image(name + '_n', size, (.5, .5, 1, 1)); ao = new_image(name + '_ao', size)
    ext = max(hi.dimensions) * .03; g = mesh_obj('gnd', [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)], [mat('gg')]); g.hide_render = kind == 'cliff'
    bake([lo], col, 'DIFFUSE', 8, 8, [hi], ext=ext, pass_filter={'COLOR'}); bake([lo], nor, 'NORMAL', 8, 8, [hi], ext=ext); lo.hide_render = True
    lo.hide_render = False; bake([lo], ao, 'AO', 96, 8, [hi], ext=ext, dist=max(hi.dimensions) * .35)
    a, o = pixels(col), pixels(ao); occ = np.clip(o[..., :3], 0, 1); k = .30 + .70 * occ ** 1.1; k[..., 0] = k[..., 0] ** .88; a[..., :3] *= k; set_pixels(col, a)
    bpy.data.objects.remove(g); save_img(col, name + '_c'); save_img(nor, name + '_n'); tex_mat(m, col, nor)
    l1 = lo.copy(); l1.data = lo.data.copy(); link(l1); dd = l1.modifiers.new('d', 'DECIMATE'); dd.ratio = lod; apply_all(l1); bpy.data.objects.remove(hi)
    export(name, [lo], kind, notes, [l1], tex=size, q=q, colors=False, extra=extra)

def rock(name, seed, dims, tgt, nf=16):
    reset(); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7, radius=1); o = bpy.context.object; D = V(dims)
    for v in o.data.vertices:
        p = v.co.copy(); s = V((seed * 3.1, seed, 0)); p *= 1 + .30 * N.noise(p * .8 + s); p = facet(p, nf, seed, 1.); n = p.normalized()
        q = V((p.x * D.x, p.y * D.y, p.z * D.z)); a = min(D)
        lat = 1 - abs(n.z) * .7; q += n * lat * strata(q, .055 * a, 3.2 / a, seed); q += n * (.10 * a * crack(q, .9 / a, seed) + .05 * a * N.fractal(q * 2.2 / a + s, 1, 2, 5) + .014 * a * N.fractal(q * 11 / a, 1, 2, 3))
        q.z += D.z * .55; q.z = max(q.z, -.12 * D.z); v.co = q
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.update(); finish_rock(o, name, tgt, 'rock', 'Известняк, низ утоплен в землю.', 512, .25)

def cliff(name, seed, L, H, D, tgt):
    """Секция скалы: длина L вдоль Y(Blender)=Z(glTF), стена смотрит в +X. Края по Y совпадают у всех секций -> стыкуются."""
    reset(); nu, nv = 420, 300; vs = []; per = L
    # профиль (x назад, z) — подножие-осыпь, стена с нависанием, полка, верх
    pr = [(2.6, -.8), (1.9, .3), (1.1, 1.0), (.75, 1.8), (.55, H * .35), (.40, H * .55), (-.10, H * .62), (-.35, H * .80), (-.7, H * .93), (-1.5, H), (-D * .6, H * 1.03), (-D, H * 1.0)]
    pts = smooth_path([(x, 0, z) for x, z in pr], 24); Ls = [0]
    for a, b in zip(pts, pts[1:]): Ls.append(Ls[-1] + (b - a).length)
    def at(t):
        t *= Ls[-1]; i = min(len(pts) - 2, max(0, int(np.searchsorted(Ls, t)) - 1)); return pts[i].lerp(pts[i + 1], (t - Ls[i]) / max(1e-6, Ls[i + 1] - Ls[i]))
    def disp(p, sd):
        s = V((sd, 0, 0)); big = 1.15 * N.noise(V((0, p.y * .22, p.z * .10)) + s) + .7 * N.noise(V((p.x * .2, p.y * .5, p.z * .22)) + s * 2)
        c, _ = N.voronoi(V((p.x * .3, p.y * .42, p.z * .20)) + s); block = (N.cell(V((_[0].x * 9.1, _[0].y * 7.7, _[0].z * 5.3))) - .5) * .50 - .42 * math.exp(-((c[1] - c[0]) / .15) ** 2)
        return big + block + strata(p, .34, .62, sd, (.0, .10)) + .10 * strata(p, 1., 2.1, sd + 9, (.0, .10)) + .05 * crack(p, .55, sd) + .22 * N.fractal(p * .9 + s, 1, 2, 5) + .05 * N.fractal(p * 4.5, 1, 2, 4)
    P0 = [at(j / nv) for j in range(nv + 1)]; T = []
    for j in range(nv + 1):
        a, b = P0[max(0, j - 1)], P0[min(nv, j + 1)]; t = (b - a).normalized(); T.append(V((t.z, 0, -t.x)))
    sm = lambda t: t * t * (3 - 2 * t)
    for i in range(nu + 1):
        y = L * i / nu; e = min(y, L - y); w = sm(min(1, e / 2.2))
        for j in range(nv + 1):
            p = V((P0[j].x, y, P0[j].z)); edge_y = y if y < L / 2 else y - L
            d = disp(p, seed) * w + (disp(V((p.x, edge_y, p.z)), 77) * (1 - w) if w < 1 else 0)
            top = sm(min(1, max(0, (j / nv - .72) / .12))); low = .5 + .5 * sm(min(1, j / nv / .2)); q = p + T[j] * d * (1 - .72 * top) * low; q.y -= L / 2; vs.append(q)
    fs = [(i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j) for i in range(nu) for j in range(nv)]
    o = mesh_obj('hi', vs, fs)
    o.data.update(); f = o.data.polygons[nu // 2 * nv + nv // 2]
    if f.normal.x < 0: o.data.flip_normals()
    finish_rock(o, name, tgt, 'cliff', 'Секция скалы. Стена смотрит в +X, стыкуется по Z с шагом step_z. Для левой/правой стороны дороги поворачивать на 180° вокруг Y.', 2048 if False else 1024, .25, 82, extra={'step_z': L})
J = {'rock_a': lambda: rock('rock_a', 3, (1.25, 1.0, .85), 1500), 'rock_b': lambda: rock('rock_b', 8, (.75, .95, 1.15), 1300), 'rock_c': lambda: rock('rock_c', 14, (2.1, 1.35, .75), 1700, 22),
     'cliff_a': lambda: cliff('cliff_a', 5, 12, 11, 5, 7000), 'cliff_b': lambda: cliff('cliff_b', 31, 12, 11, 5, 7000)}
for k, f in J.items():
    if not only or k in only: f()
