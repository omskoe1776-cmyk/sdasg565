"""Общие инструменты для всех скриптов моделей SUNDRIFT (Blender 4.5, headless).
Blender: Z вверх, перёд машины смотрит в -Y  ->  glTF: Y вверх, перёд +Z."""
import bpy, bmesh, math, os, sys, json, random, subprocess
import numpy as np
from mathutils import Vector, Matrix, Euler, noise

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MODELS = os.path.join(ROOT, 'public', 'models')
WORK = os.environ.get('SUNDRIFT_WORK') or os.path.join(ROOT, '.cache', 'art')
os.makedirs(WORK, exist_ok=True)
V = Vector
rad = math.radians


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    return s


# ---------------------------------------------------------------- материалы
def mat(name, color=(.8, .8, .8), metal=0., rough=.5, emit=None, alpha=None, coat=0., coat_rough=.05,
        spec=.5, transmission=0., double=False):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = coat_rough
    if emit:
        b.inputs['Emission Color'].default_value = (*emit[:3], 1)
        b.inputs['Emission Strength'].default_value = emit[3] if len(emit) > 3 else 1
    if alpha is not None:
        b.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
    m.use_backface_culling = not double
    return m


# ---------------------------------------------------------------- объекты
def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def mesh_obj(name, verts, faces, mats=None, fmat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    for m in (mats or []):
        me.materials.append(m if not isinstance(m, str) else bpy.data.materials[m])
    if fmat is not None:
        me.polygons.foreach_set('material_index', fmat)
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    me.validate()
    me.update()
    return link(bpy.data.objects.new(name, me))


def activate(o):
    for x in bpy.context.selected_objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def apply_all(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear()
    o.data = me
    return o


def bevel(o, w, seg=2, angle=30, wn=True):
    m = o.modifiers.new('b', 'BEVEL')
    m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = rad(angle)
    m.harden_normals = False
    if wn:
        n = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); n.keep_sharp = True; n.weight = 60
    return o


def recalc(o, flip=False):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if flip:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return o


def rbox(name, size, loc=(0, 0, 0), m=None, bev=.01, seg=2, rot=(0, 0, 0), taper=None):
    """Бокс с фасками; taper=(kx,ky) масштаб верхней грани."""
    sx, sy, sz = [s / 2 for s in size]
    vs = [(x * sx, y * sy, z * sz) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
    if taper:
        vs = [(x * (taper[0] if z > 0 else 1), y * (taper[1] if z > 0 else 1), z) for x, y, z in vs]
    fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    o = mesh_obj(name, vs, fs, [m] if m else None)
    if bev:
        bevel(o, bev, seg)
    M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()
    apply_all(o); xform(o, M)
    return o


def xform(o, M):
    o.data.transform(M)
    if M.determinant() < 0:
        o.data.flip_normals()
    o.data.update()
    return o


def lathe(name, prof, seg=32, m=None, axis='X', loc=(0, 0, 0), closed=False, mats=None, seg_mats=None, arc=None, sharp=35):
    """prof: [(r, h)] вокруг оси."""
    n = len(prof); vs = []; fs = []; fm = []
    full = arc is None
    a0, a1 = (0, 2 * math.pi) if full else arc
    cnt = seg if full else seg + 1
    for i in range(cnt):
        a = a0 + (a1 - a0) * i / seg
        for r, h in prof:
            p = (h, r * math.cos(a), r * math.sin(a)) if axis == 'X' else \
                (r * math.cos(a), r * math.sin(a), h) if axis == 'Z' else (r * math.sin(a), h, r * math.cos(a))
            vs.append(V(p) + V(loc))
    for i in range(seg):
        j = (i + 1) % cnt
        for k in range(n if closed else n - 1):
            k2 = (k + 1) % n
            fs.append((i * n + k, i * n + k2, j * n + k2, j * n + k))
            fm.append(seg_mats[k] if seg_mats else 0)
    o = mesh_obj(name, vs, fs, mats or ([m] if m else None), fm)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(o.data); bm.free()
    sharp_angle(o, sharp)
    return o


def sharp_angle(o, deg):
    o.data.set_sharp_from_angle(angle=rad(deg))
    return o


def frames(path, up=V((0, 0, 1)), closed=False):
    P = [V(p) for p in path]; n = len(P); out = []
    for i in range(n):
        a = P[i - 1] if (i > 0 or closed) else P[i]
        b = P[(i + 1) % n] if (i < n - 1 or closed) else P[i]
        t = (b - a).normalized()
        # митра
        k = 1.0
        if (0 < i < n - 1) or closed:
            t1 = (P[i] - P[i - 1]).normalized()
            c = max(.35, t1.dot(t)); k = 1 / c
        s = t.cross(up)
        if s.length < 1e-4:
            s = t.cross(V((0, 1, 0)))
        s.normalize(); u = s.cross(t).normalized()
        out.append((P[i], t, s, u, k))
    return out


def sweep(name, prof, path, m=None, closed_prof=True, closed_path=False, up=V((0, 0, 1)), caps=True, scale=None,
          mats=None, seg_mats=None, sharp=40):
    """prof [(side, up)] вдоль пути."""
    n = len(prof); vs = []; fs = []; fm = []
    fr = frames(path, up, closed_path)
    for i, (p, t, s, u, k) in enumerate(fr):
        sc = scale[i] if scale else 1
        for a, b in prof:
            vs.append(p + s * a * k * sc + u * b * sc)
    L = len(fr)
    for i in range(L if closed_path else L - 1):
        j = (i + 1) % L
        for q in range(n if closed_prof else n - 1):
            q2 = (q + 1) % n
            fs.append((i * n + q, j * n + q, j * n + q2, i * n + q2)); fm.append(seg_mats[q] if seg_mats else 0)
    if caps and closed_prof and not closed_path:
        fs.append(tuple(range(n))); fm.append(0)
        fs.append(tuple((L - 1) * n + q for q in reversed(range(n)))); fm.append(0)
    o = mesh_obj(name, vs, fs, mats or ([m] if m else None), fm)
    if closed_prof:
        recalc(o)
    return sharp_angle(o, sharp)


def tube(name, path, r, m=None, sides=8, closed=False, scale=None, caps=True):
    prof = [(r * math.cos(2 * math.pi * i / sides), r * math.sin(2 * math.pi * i / sides)) for i in range(sides)]
    return sweep(name, prof, path, m, True, closed, caps=caps, scale=scale, sharp=60)


def smooth_path(pts, n=8, closed=False):
    """Catmull-Rom"""
    P = [V(p) for p in pts]; out = []; L = len(P)
    for i in range(L if closed else L - 1):
        p0 = P[i - 1] if (i > 0 or closed) else P[0] * 2 - P[1]
        p1 = P[i]; p2 = P[(i + 1) % L]
        p3 = P[(i + 2) % L] if (i + 2 < L or closed) else P[-1] * 2 - P[-2]
        for k in range(n):
            t = k / n
            out.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    if not closed:
        out.append(P[-1])
    return out


def interp(x, table):
    """Гладкая (PCHIP) интерполяция по таблице [(x, y)]."""
    xs = [a for a, _ in table]; ys = [b for _, b in table]
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return ys[-1]
    n = len(xs); h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [d[0]] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1]]
    i = max(j for j in range(n - 1) if xs[j] <= x)
    t = (x - xs[i]) / h[i]
    return (2 * t ** 3 - 3 * t * t + 1) * ys[i] + (t ** 3 - 2 * t * t + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t * t) * ys[i + 1] + (t ** 3 - t * t) * h[i] * m[i + 1]


# ---------------------------------------------------------------- сборщик: сливает части, сохраняя нормали
class Builder:
    def __init__(s):
        s.v = []; s.f = []; s.n = []; s.m = []; s.uv = []; s.c = []; s.mats = []; s.nv = 0
        s.has_uv = False; s.has_c = False; s.sym = False

    def add(s, o, M=None, mirror=False, keep=False):
        """Добавить объект (evaluated). mirror=True — добавить ещё и зеркальную по X копию."""
        dg = bpy.context.evaluated_depsgraph_get()
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        W = (M or Matrix()) @ o.matrix_world
        s.sym = mirror; s._add(me, W, o)
        if mirror:   # на оси симметрии нормали без X, иначе виден шов
            s._add(me, Matrix.Diagonal((-1, 1, 1, 1)) @ W, o)
        ev.to_mesh_clear()
        if not keep:
            bpy.data.objects.remove(o)
        return s

    def _add(s, me, W, o):
        nv = len(me.vertices); nl = len(me.loops)
        co = np.empty(nv * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        nr = np.empty(nl * 3); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)
        A = np.array(W); R = A[:3, :3]
        co = co @ R.T + A[:3, 3]
        nr = nr @ np.linalg.inv(R)
        nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
        if s.sym: co[np.abs(co[:, 0]) < 2.5e-3, 0] = 0   # торцы на оси точно в плоскость, иначе щель
        flip = np.linalg.det(R) < 0
        li = np.empty(nl, int); me.loops.foreach_get('vertex_index', li)
        if s.sym:
            k = (np.abs(co[li, 0]) < 1e-4) & (np.abs(nr[:, 0]) < .6); nr[k, 0] = 0; nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
        uv = np.zeros((nl, 2))
        if me.uv_layers:
            s.has_uv = True
            t = np.empty(nl * 2); me.uv_layers[0].data.foreach_get('uv', t); uv = t.reshape(-1, 2)
        col = np.ones((nl, 4))
        ca = me.color_attributes
        if len(ca):
            s.has_c = True; a = ca[0]
            t = np.empty(len(a.data) * 4); a.data.foreach_get('color', t); t = t.reshape(-1, 4)
            col = t[li] if a.domain == 'POINT' else t
        names = [m.original for m in me.materials]
        idx = []
        for m in names:
            if m not in s.mats: s.mats.append(m)
            idx.append(s.mats.index(m))
        s.v.append(co)
        for p in me.polygons:
            r = list(p.loop_indices)
            if flip: r = r[::-1]
            s.f.append([int(li[k]) + s.nv for k in r])
            s.n.append(nr[r]); s.uv.append(uv[r]); s.c.append(col[r])
            s.m.append(idx[p.material_index] if idx else 0)
        s.nv += nv

    def build(s, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(np.concatenate(s.v).tolist(), [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m)
        me.polygons.foreach_set('use_smooth', [True] * len(s.f))
        if s.has_uv:
            l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.concatenate(s.uv).ravel())
        if s.has_c:
            a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.concatenate(s.c).ravel())
        me.normals_split_custom_set(np.concatenate(s.n).tolist())
        me.update()
        return link(bpy.data.objects.new(name, me))


# ---------------------------------------------------------------- UV / запекание
def smart_uv(objs, angle=66, margin=.003):
    if not isinstance(objs, (list, tuple)): objs = [objs]
    activate(objs[0])
    for o in objs:
        o.select_set(True)
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=rad(angle), island_margin=margin, area_weight=0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')


def new_image(name, size, color=(1, 1, 1, 1), srgb=False, alpha=False, float_=False):
    im = bpy.data.images.new(name, size, size, alpha=alpha, float_buffer=float_)
    im.generated_color = color
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    return im


def _bake_target(objs, im):
    added = []
    for m in {sl.material for o in objs for sl in o.material_slots if sl.material}:
        nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im
        nt.nodes.active = n
        for x in nt.nodes: x.select = x == n
        added.append((nt, n))
    return added


def bake(objs, im, kind='AO', samples=64, margin=6, selected_from=None, dist=.6, ext=.02, clear=True, pass_filter=None):
    if not isinstance(objs, (list, tuple)): objs = [objs]
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.samples = samples
    s.cycles.use_denoising = False
    if not s.world: s.world = bpy.data.worlds.new('w')
    s.world.light_settings.distance = dist
    nodes = _bake_target(objs, im)
    for x in list(bpy.context.selected_objects): x.select_set(False)
    if selected_from:
        for o in selected_from: o.select_set(True)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    kw = dict(type=kind, margin=margin, use_clear=clear, use_selected_to_active=bool(selected_from), cage_extrusion=ext)
    if pass_filter: kw['pass_filter'] = pass_filter
    bpy.ops.object.bake(**kw)
    for nt, n in nodes: nt.nodes.remove(n)
    return im


def vert_ao(o, samples=48, dist=.8, k=(.35, 1.), skip=()):
    """Запечь AO в COLOR_0 (умножая на имеющийся цвет). skip — материалы, которые не трогать."""
    me = o.data; s = bpy.context.scene
    a = me.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = a
    if not s.world: s.world = bpy.data.worlds.new('w')
    s.world.light_settings.distance = dist; s.cycles.samples = samples; activate(o); bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    n = len(me.loops); t = np.empty(n * 4, np.float32); me.color_attributes['AO'].data.foreach_get('color', t); t = t.reshape(-1, 4)
    t[:, :3] = k[0] + (k[1] - k[0]) * np.clip(t[:, :3], 0, 1)
    sk = [i for i, m in enumerate(me.materials) if m.name.split('.')[0] in skip or m.name.startswith('foliage')]
    if sk:
        mi = np.empty(len(me.polygons), int); me.polygons.foreach_get('material_index', mi); lt = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_total', lt)
        t[np.repeat(np.isin(mi, sk), lt), :3] = 1
    c = me.color_attributes.get('Col')
    if c:
        u = np.empty(n * 4, np.float32); c.data.foreach_get('color', u); t *= u.reshape(-1, 4); me.color_attributes.remove(c)
    t[:, 3] = 1; me.color_attributes['AO'].data.foreach_set('color', t.ravel()); me.color_attributes.active_color = me.color_attributes['AO']; me.color_attributes.render_color_index = 0
    return o


def pixels(im):
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)


def set_pixels(im, a):
    im.pixels.foreach_set(a.astype(np.float32).ravel()); im.update()


def save_img(im, name):
    p = os.path.join(WORK, name + '.png')
    im.filepath_raw = p; im.file_format = 'PNG'; im.save()
    return p


def gltf_occlusion_group():
    g = bpy.data.node_groups.get('glTF Material Output')
    if not g:
        g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
        g.interface.new_socket('Occlusion', socket_type='NodeSocketFloat')
    return g


def set_ao(mats, im):
    for m in mats:
        nt = m.node_tree
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = im
        sp = nt.nodes.new('ShaderNodeSeparateColor')
        g = nt.nodes.new('ShaderNodeGroup'); g.node_tree = gltf_occlusion_group()
        nt.links.new(t.outputs['Color'], sp.inputs[0]); nt.links.new(sp.outputs[0], g.inputs['Occlusion'])


def tex_mat(m, color=None, normal=None, rough=None, alpha=False, strength=1.):
    """Подключить текстуры к Principled."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    if color:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = color
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if alpha:
            mr = nt.nodes.new('ShaderNodeMath'); mr.operation = 'ROUND'
            nt.links.new(t.outputs['Alpha'], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs['Alpha'])
    if normal:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = normal
        n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = strength
        nt.links.new(t.outputs['Color'], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    if rough:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = rough
        sp = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(t.outputs['Color'], sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs['Roughness'])
    return m


# ---------------------------------------------------------------- экспорт
def tris(objs):
    return sum(len(p.vertices) - 2 for o in objs if o.type == 'MESH' for p in o.data.polygons)


def export(name, objs, kind='prop', notes='', lod1=None, tex=1024, q=82, colors=True, extra=None, tangents=False):
    """objs — корневые/все объекты модели; lod1 — список объектов упрощённой версии."""
    def one(fn, obs, tex=tex, q=q):
        for x in list(bpy.context.selected_objects): x.select_set(False)
        for o in obs: o.select_set(True)
        raw = os.path.join(WORK, fn + '.raw.glb')
        bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=True, export_apply=False, export_yup=True,
                                  export_vertex_color='ACTIVE' if colors else 'NONE', export_all_vertex_colors=False,
                                  export_animations=False, export_extras=False, export_tangents=tangents, export_image_format='AUTO')
        out = os.path.join(MODELS, fn + '.glb')
        subprocess.run(['node', os.path.join(ROOT, 'art', 'lib', 'pack.mjs'), raw, out, str(tex), str(q)], check=True)
        return tris(obs), out
    dg = bpy.context.evaluated_depsgraph_get()
    lo = np.array([1e9] * 3); hi = -lo
    for o in objs:
        if o.type == 'MESH':
            co = np.array([o.matrix_world @ v.co for v in o.data.vertices]); lo = np.minimum(lo, co.min(0)); hi = np.maximum(hi, co.max(0))
    sz = hi - lo
    t, out = one(name, objs)
    e = {'file': name + '.glb', 'tris': t, 'size': [round(float(sz[0]), 3), round(float(sz[2]), 3), round(float(sz[1]), 3)], 'kind': kind, 'notes': notes}
    if lod1:
        tl, _ = one(name + '_lod1', lod1, max(64, tex // (4 if kind in ('car', 'traffic') else 2)), min(q, 74))   # LOD: текстуры вдвое меньше, у машин вчетверо
        e['lod1'] = name + '_lod1.glb'; e['lod1_tris'] = tl
    if extra: e.update(extra)
    e['kb'] = round(os.path.getsize(out) / 1024)
    os.makedirs(os.path.join(WORK, 'man'), exist_ok=True)
    json.dump(e, open(os.path.join(ROOT, 'art', 'manifest', name + '.json'), 'w'), ensure_ascii=False, indent=1)
    man = {}
    for f in sorted(os.listdir(os.path.join(ROOT, 'art', 'manifest'))):
        man[f[:-5]] = json.load(open(os.path.join(ROOT, 'art', 'manifest', f)))
    json.dump(man, open(os.path.join(MODELS, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
    print('EXPORT', name, 'tris', t, 'kb', e['kb'], 'size', e['size'], 'lod1', e.get('lod1_tris'))
