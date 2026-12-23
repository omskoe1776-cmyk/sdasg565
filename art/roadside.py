"""Отбойник, каменная стенка, знак-шеврон."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from common import *
from foliage import color_normal
only = [a for a in sys.argv if a in ('guardrail', 'stone_wall', 'sign_chevron')] or ['guardrail', 'stone_wall', 'sign_chevron']

def ao_to_vcol(o, dist=.4, gnd=True, samples=96, k=(.35, 1)):
    """Запечь AO в COLOR_0 (умножая на имеющийся цвет)."""
    me = o.data; g = mesh_obj('g', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], [mat('gg')]) if gnd else None
    a = me.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = a; s = bpy.context.scene
    if not s.world: s.world = bpy.data.worlds.new('w')
    s.world.light_settings.distance = dist; s.cycles.samples = samples; activate(o); bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    n = len(me.loops); t = np.empty(n * 4, np.float32); me.color_attributes['AO'].data.foreach_get('color', t); t = t.reshape(-1, 4); t[:, :3] = k[0] + (k[1] - k[0]) * np.clip(t[:, :3], 0, 1)
    c = me.color_attributes.get('Col')
    if c:
        u = np.empty(n * 4, np.float32); c.data.foreach_get('color', u); t *= u.reshape(-1, 4); me.color_attributes.remove(c)
    t[:, 3] = 1; me.color_attributes['AO'].data.foreach_set('color', t.ravel())
    if g: bpy.data.objects.remove(g)
    return o

def metal_tex(name, base, rust, n=512, seed=1, amt=.5, rough=(.42, .85)):
    r = np.random.default_rng(seed)
    def fb(f):
        s = np.zeros((n, n)); yy, xx = np.mgrid[0:n, 0:n] / n
        for o in range(5):
            for _ in range(5): a, b = r.integers(-f * 2 ** o, f * 2 ** o + 1, 2); s += np.sin(6.283 * (a * xx + b * yy) + r.random() * 6.28) / 1.7 ** o
        return (s - s.min()) / (s.max() - s.min())
    a = fb(3); b = fb(9); k = np.clip((a * .6 + b * .5 - (1 - amt) * .95) * 6, 0, 1)[..., None]; v = (.82 + .30 * fb(5))[..., None]; col = np.array(base) * v * (1 - k) + np.array(rust) * (.6 + .7 * b[..., None]) * k
    ci, _ = color_normal(name, np.clip(col, 0, 1), a * .02, 1); rg = new_image(name + '_r', n); q = np.ones((n, n, 4)); q[..., 0] = 1; q[..., 1] = rough[0] + (rough[1] - rough[0]) * np.clip(k[..., 0] + .25 * b, 0, 1); q[..., 2] = 0; set_pixels(rg, q); save_img(rg, name + '_r'); return ci, rg

def box_uv(o, s=1.):
    me = o.data; l = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co; l.data[li].uv = ((c.y, c.z) if a == 0 else (c.x, c.z) if a == 1 else (c.y, c.x))[0] / s, ((c.y, c.z) if a == 0 else (c.x, c.z) if a == 1 else (c.y, c.x))[1] / s
    return o

if __name__ == '__main__' and 'guardrail' in only:
    reset(); ci, rg = metal_tex('galv', (.52, .53, .52), (.26, .11, .045), amt=.30); m = tex_mat(mat('metal', (1, 1, 1), .55, .5), ci, None, rg)
    red = mat('reflector', (.75, .05, .02), 0, .2); B = Builder()
    # W-профиль: толщина 6 мм, лицо к дороге = +X
    w = [(0, -.155), (.012, -.150), (.018, -.132), (.075, -.098), (.083, -.080), (.083, -.066), (.075, -.048), (.022, -.016), (.018, 0)]; w = w + [(a, -b) for a, b in reversed(w[:-1])]
    prof = w + [(a - .006, b) for a, b in reversed(w)]
    def rail(ys, dx=0): return sweep('rail', [(-a - dx, b) for a, b in prof], [V((.06, y, .60)) for y in ys], m, up=V((0, 0, 1)), sharp=32)
    r = rail([2, -2])
    if r.data.vertices[0].co.x < 0: pass
    B.add(box_uv(r, .9)); B.add(box_uv(rail([-1.72, -2], .007), .9)); B.add(box_uv(rail([2, 1.98], .007), .9))
    for y in (-1, 1):
        # C-стойка и амортизирующий блок
        c = [(-.055, -.05), (.055, -.05), (.055, .05), (.035, .05), (.035, -.042), (-.047, -.042), (-.047, .042), (.02, .042), (.02, .05), (-.055, .05)]
        o = mesh_obj('post', [(x - .10, y + q, z) for z in (-.35, .74) for x, q in c], [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)] + [tuple(range(10, 20))], [m]); recalc(o); sharp_angle(o, 30); B.add(box_uv(o, .9))
        o = rbox('blk', (.10, .11, .20), (.0, y, .60), m, .008, 1); B.add(box_uv(o, .9))
        o = lathe('bolt', [(0, .016), (.012, .015), (.018, .008), (.019, 0)], 8, m, 'X', (.078, y, .60)); recalc(o); B.add(box_uv(o, .9))
    for z in (-.10, .10):
        for y in (-1.94, -1.78): o = lathe('bolt', [(0, .012), (.012, .011), (.016, .004), (.016, 0)], 8, m, 'X', (.115, y, .60 + z * .9)); recalc(o); B.add(box_uv(o, .9))
    o = rbox('ref', (.03, .09, .06), (.10, 1, .60), red, .006, 1); B.add(box_uv(o, .9))
    o = B.build('guardrail'); ao_to_vcol(o, .25); dec = o.copy(); dec.data = o.data.copy(); link(dec); d = dec.modifiers.new('d', 'DECIMATE'); d.ratio = .25; apply_all(dec)
    export('guardrail', [o], 'barrier', 'Секция 4 м, стыкуется по Z с шагом step_z. Лицо к дороге = +X.', [dec], tex=512, extra={'step_z': 4})

if __name__ == '__main__' and 'sign_chevron' in only:
    reset(); n = 512; yy, xx = np.mgrid[0:n, 0:n] / n
    # щит 0.75 x 0.75: белые шевроны на тёмно-красном, выцветший, царапины
    u = xx - .5; v = np.abs(yy - .5); ch = ((u + v * .9 + .30) * 2.1) % 1; band = ((ch > .28) & (ch < .74)).astype(float); r = np.random.default_rng(4)
    ex = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)); band = np.where(ex < .035, 1., band)
    dirt = np.zeros((n, n))
    for o_ in range(6):
        for _ in range(6): a, b = r.integers(-3 * 2 ** o_, 3 * 2 ** o_ + 1, 2); dirt += np.sin(6.283 * (a * xx + b * yy) + r.random() * 6.28) / 1.7 ** o_
    dirt = (dirt - dirt.min()) / np.ptp(dirt); c = np.where(band[..., None] > .5, np.array((.78, .75, .68)), np.array((.42, .022, .018))) * (.80 + .32 * dirt[..., None]); k = np.clip((dirt - .80) * 9 + np.clip(.03 - ex, 0, 1) * 12 * dirt, 0, 1)[..., None]; c = c * (1 - k) + np.array((.20, .09, .04)) * k
    ci, _ = color_normal('chev', np.clip(c, 0, 1), dirt * 0, 1); face = tex_mat(mat('sign_face', (1, 1, 1), 0, .38), ci); g1, g2 = metal_tex('galv', (.50, .51, .50), (.26, .11, .045), 256, amt=.25); m = tex_mat(mat('metal', (1, 1, 1), .5, .5), g1, None, g2); B = Builder(); S = .39
    def plate_(z):
        o = rbox('pl', (.78, .012, .78), (0, 0, z), m, .0, 1); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.x - e.verts[1].co.x) < 1e-4 and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4], offset=.05, segments=4, affect='EDGES', profile=.5); bm.to_mesh(o.data); bm.free(); o.data.materials.append(face)
        l = o.data.uv_layers.new(name='UVMap')
        for p in o.data.polygons:
            f = p.normal.y < -.9; p.material_index = int(f); p.use_smooth = False
            for li in p.loop_indices: q = o.data.vertices[o.data.loops[li].vertex_index].co; l.data[li].uv = (q.x / .78 + .5, (q.z - z) / .78 + .5)
        return o
    B.add(plate_(1.42))
    for z in (1.20, 1.64):
        o = sweep('rib', [(-.02, 0), (.02, 0), (.014, .022), (-.014, .022)], [(-.33, .008, z), (.33, .008, z)], m, up=V((0, 1, 0)), sharp=30); B.add(box_uv(o, .5)); o = rbox('cl', (.10, .05, .035), (0, .040, z), m, .005, 1); B.add(box_uv(o, .5))
    o = lathe('post', [(.034, -.4), (.034, 1.84), (.030, 1.855), (0, 1.86)], 12, m, 'Z', (0, .045, 0)); recalc(o); B.add(box_uv(o, .5))
    o = lathe('foot', [(.13, -.1), (.13, .03), (.11, .05), (.035, .06)], 12, mat('concrete', (.42, .39, .34), 0, .92), 'Z', (0, .045, 0)); recalc(o); B.add(box_uv(o, .5))
    o = B.build('sign_chevron'); ao_to_vcol(o, .3); export('sign_chevron', [o], 'sign', 'Лицо в +Z, стрелка указывает влево по экрану (в -X); для другой стороны — зеркалить по X.', tex=512)
