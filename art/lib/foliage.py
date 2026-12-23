"""Листва: веточки моделируются в 3D, рендерятся в атлас (цвет+alpha), затем карточки собираются в крону."""
from common import *
R_ = random.Random

def leaf_mat(name, c1, c2, trans=.25):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    oi = nt.nodes.new('ShaderNodeVertexColor'); oi.layer_name = 'Col'
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*c1, 1); mx.inputs[7].default_value = (*c2, 1)
    nt.links.new(oi.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7
    return m

class Sprig:
    """накопитель листьев/хвоинок с цветом 0..1 в Col"""
    def __init__(s): s.v = []; s.f = []; s.c = []
    def blade(s, p, d, L, w, col, bend=0, up=V((0, 0, 1)), n=3, tip=0., shape=None):
        d = V(d).normalized(); sd = d.cross(up); sd = sd.normalized() if sd.length > 1e-3 else V((1, 0, 0)); u = sd.cross(d); b = len(s.v)
        for i in range(n + 1):
            t = i / n; ww = w * (shape(t) if shape else (1 - t * (1 - tip))); q = V(p) + d * L * t + u * bend * L * t * t
            s.v += [q - sd * ww / 2, q + sd * ww / 2]; s.c += [col] * 2
        s.f += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(n)]
    def obj(s, m):
        o = mesh_obj('sprig', s.v, s.f, [m]); a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', np.array([[c, c, c, 1] for c in s.c], np.float32).ravel()); return o

def render_atlas(name, cells, size=1024, grid=2, bg=(.05, .07, .02)):
    """cells: функции(rng)->[объекты] в кадре [-1,1] по X, [0,2] по Z (низ — основание). Возвращает image с alpha."""
    sc = bpy.context.scene; keep = list(sc.collection.objects)
    for o in keep: o.hide_render = True
    A = np.zeros((size, size, 4), np.float32); cs = size // grid
    w = bpy.data.worlds.new('aw'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    old = sc.world; sc.world = w
    cam = link(bpy.data.objects.new('c', bpy.data.cameras.new('c'))); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2; cam.location = (0, -10, 1); cam.rotation_euler = (rad(90), 0, 0); sc.camera = cam
    sc.render.resolution_x = sc.render.resolution_y = cs; sc.render.film_transparent = True; sc.cycles.samples = 48; sc.cycles.use_denoising = False
    sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    for i, fn in enumerate(cells):
        obs = fn(R_(100 + i)); fp = f'{WORK}/cell_{name}_{i}.png'; sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(fp); a = pixels(im); y, x = divmod(i, grid)
        A[y * cs:(y + 1) * cs, x * cs:(x + 1) * cs] = a
        for o in obs: bpy.data.objects.remove(o)
        bpy.data.images.remove(im)
    # распространить цвет под прозрачные пиксели
    rgb = A[..., :3].copy(); al = A[..., 3:]; acc = rgb * al; wgt = al.copy()
    for k in (1, 2, 4, 8, 16, 32):
        for ax in (0, 1):
            acc = acc + (np.roll(acc, k, ax) + np.roll(acc, -k, ax)) * .3; wgt = wgt + (np.roll(wgt, k, ax) + np.roll(wgt, -k, ax)) * .3
    fill = acc / np.maximum(wgt, 1e-5); fill[wgt[..., 0] < 1e-4] = bg
    A[..., :3] = np.where(al > .6, rgb, fill)
    im = new_image(name, size, srgb=True, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'; set_pixels(im, A); save_img(im, name)
    bpy.data.objects.remove(cam); sc.world = old; sc.render.film_transparent = False
    for o in keep: o.hide_render = False
    return im

def foliage_mat(name, im, rough=.78):
    m = mat(name, (1, 1, 1), 0, rough, double=True, spec=.25); tex_mat(m, color=im, alpha=True); return m

class Cards:
    """Карточки с нормалями от центра кроны и AO в COLOR_0."""
    def __init__(s, m): s.m = m; s.v = []; s.f = []; s.uv = []; s.n = []; s.c = []
    def card(s, p, d, up, w, h, cell, grid, center, ao=1., bend=.0, squash=(1, 1, 1), nmix=.8, tint=(1, 1, 1), flip=False, segs=1):
        d = V(d).normalized(); up = V(up); sd = d.cross(up)
        sd = sd.normalized() if sd.length > 1e-3 else V((1, 0, 0)); nf = sd.cross(d).normalized(); b = len(s.v); cy, cx = divmod(cell, grid); e = .004
        for i in range(segs + 1):
            t = i / segs
            for q in (-1, 1):
                co = V(p) + d * h * t + sd * w * q / 2 + nf * bend * h * t * t; s.v.append(co)
                o = co - V(center); o = V((o.x * squash[0], o.y * squash[1], o.z * squash[2])).normalized()
                s.n.append((o * nmix + nf * (1 - nmix) * (1 if nf.dot(o) > 0 else -1)).normalized())
                u = (cx + (e if (q < 0) != flip else 1 - e)) / grid; s.uv.append((u, (cy + e + (1 - 2 * e) * t) / grid))
                a = ao if not callable(ao) else ao(co); s.c.append((a * tint[0], a * tint[1], a * tint[2], 1))
        mo = V(p) + d * h * .5 - V(center); keep = nf.dot(mo) >= 0   # лицевая сторона карточки — наружу
        s.f += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) if keep else (b + 2 * i + 2, b + 2 * i + 3, b + 2 * i + 1, b + 2 * i) for i in range(segs)]
    def obj(s, name='foliage'):
        o = mesh_obj(name, s.v, s.f, [s.m]); me = o.data; uv = me.uv_layers.new(name='UVMap')
        li = [l.vertex_index for l in me.loops]; uv.data.foreach_set('uv', np.array([s.uv[i] for i in li]).ravel())
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.array(s.c, np.float32).ravel())
        me.normals_split_custom_set_from_vertices(s.n); return o

def bark_img(name, size=512, c0=(.10, .055, .035), c1=(.36, .20, .13), vert=5, plates=7):
    """Кора: процедурная, запечена в тайл цвет+normal."""
    n = size; rng = np.random.default_rng(3); yy, xx = np.mgrid[0:n, 0:n] / n
    def per(fx, fy, k=1):
        s = np.zeros((n, n))
        for _ in range(7):
            a, b = rng.integers(1, fx + 1), rng.integers(-fy, fy + 1); s += np.sin(2 * np.pi * (a * xx + b * yy) + rng.random() * 6.28)
        return s / 2.6
    wx = xx + .03 * per(3, 3); wy = yy + .05 * per(4, 2)
    pts = rng.random((plates * vert * 2, 2)); d1 = np.full((n, n), 9.); d2 = d1.copy(); idc = np.zeros((n, n)); va = rng.random(len(pts))
    for i, (px, py) in enumerate(pts):
        dx = np.abs(wx % 1 - px); dx = np.minimum(dx, 1 - dx) * plates; dy = np.abs(wy % 1 - py); dy = np.minimum(dy, 1 - dy) * vert; d = np.hypot(dx, dy)
        idc = np.where(d < d1, va[i], idc); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    crack = np.clip((d2 - d1) * 3.2, 0, 1) ** .6; h = crack * (.8 + .2 * idc) + .07 * per(20, 24) * crack
    t = np.clip(crack * (.55 + .5 * idc) + .10 * per(14, 20), 0, 1)[..., None]; col = np.array(c0) * (1 - t) + np.array(c1) * t
    return color_normal(name, col, h, 5.)

def color_normal(name, col, h, k):
    n = h.shape[0]; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    N = np.dstack([-gx, -gy, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True); o = np.ones((n, n, 1))
    a = new_image(name + '_c', n, srgb=True); s = np.where(col <= .0031308, col * 12.92, 1.055 * np.maximum(col, 1e-6) ** (1 / 2.4) - .055); set_pixels(a, np.dstack([s, o])); save_img(a, name + '_c')
    b = new_image(name + '_n', n); set_pixels(b, np.dstack([N * .5 + .5, o])); save_img(b, name + '_n'); return a, b

def limb(name, path, radii, m, sides=8, vs=1.2, ao=None, wob=.0, seed=0):
    """Ствол/ветка с UV и COLOR_0."""
    fr = frames(path); vs_ = []; fs = []; uv = []; c = []; L = 0; n = sides
    for i, (p, t, s, u, k) in enumerate(fr):
        if i: L += (p - fr[i - 1][0]).length
        for q in range(n + 1):
            a = 2 * math.pi * (q % n) / n; r = radii[i] * (1 + wob * noise.noise(V((math.cos(a) * 1.3 + seed, math.sin(a) * 1.3, L * .8))))
            co = p + (s * math.cos(a) + u * math.sin(a)) * r; vs_.append(co); uv.append((q / n * max(1, round(radii[0] * 6.28 / vs * 1.6)), L / vs)); g = ao(co) if ao else 1; c.append((g, g, g, 1))
    for i in range(len(fr) - 1):
        for q in range(n): a = i * (n + 1) + q; fs.append((a, a + 1, a + n + 2, a + n + 1))
    o = mesh_obj(name, vs_, fs, [m]); me = o.data; l = me.uv_layers.new(name='UVMap'); li = [x.vertex_index for x in me.loops]; l.data.foreach_set('uv', np.array([uv[i] for i in li]).ravel())
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.array(c, np.float32).ravel())
    # сгладить шов
    N = [v.normal.copy() for v in me.vertices]
    for i in range(len(fr)):
        a, b = i * (n + 1), i * (n + 1) + n; q = (N[a] + N[b]).normalized(); N[a] = N[b] = q
    cen = [f[0] for f in fr]
    if N[0].dot(vs_[0] - cen[0]) < 0: me.flip_normals(); N = [-x for x in N]
    me.normals_split_custom_set_from_vertices(N); return o
