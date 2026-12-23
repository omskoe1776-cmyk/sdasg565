"""Подпорная стенка из бутового камня, 4 м: каждый камень отдельно, швы, крышка; запекание на low-poly."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import builtins
sys.argv.append('rock_none')
from rocks import *
reset(); rng = random.Random(3); B = Builder(); L = 4.; H = .78; T = .46
def stone(c, s, sd):
    o = rbox('s', s, (0, 0, 0), None, min(s) * .22, 2); m = o.modifiers.new('s', 'SUBSURF'); m.subdivision_type = 'SIMPLE'; m.levels = 3; apply_all(o); a = min(s)
    for v in o.data.vertices: p = v.co.copy(); w = V(c) + p; v.co = p + p.normalized() * (.10 * a * N.noise(w * 5 + V((sd, 0, 0))) + .05 * a * N.fractal(w * 14, 1, 2, 4)) ; v.co += V(c)
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
for sx in (-1, 1):
    z = -.12; row = 0
    while z < H - .05:
        h = rng.uniform(.13, .21); y = -L / 2 - (0 if row % 2 else .15)
        h = min(h, H - z) if H - z - h > .08 else H - z
        first = True; ys = [-L / 2]
        while ys[-1] < L / 2 - .5: ys.append(ys[-1] + rng.uniform(.18, .46))
        ys = ys[:-1] + [L / 2] if L / 2 - ys[-1] < .14 else ys + [L / 2]
        for a, b in zip(ys, ys[1:]): B.add(stone((sx * (T / 2 - .10 + rng.uniform(-.012, .018)), (a + b) / 2, z + h / 2), (.22, b - a - .018, h - .016), rng.random() * 50))
        z += h; row += 1
ys = [-2, -1.36, -.70, .02, .66, 1.31, 2]
for a, b in zip(ys, ys[1:]): B.add(stone((rng.uniform(-.008, .008), (a + b) / 2, H + .05), (T + .10, b - a - .012, .115), rng.random() * 50))
B.add(rbox('mortar', (T - .035, L, H + .15), (0, 0, H / 2 - .06), None, 0))
hi = B.build('hi'); g = 64
# low: профиль стены с мягким рельефом
vs = []; ny = 24; pr = [(-T / 2 - .005, -.14), (-T / 2 - .005, .2), (-T / 2 - .005, .45), (-T / 2 - .005, H - .012), (-T / 2 - .055, H), (-T / 2 - .055, H + .085), (-T / 2 - .03, H + .108)]; pr = pr + [(-a, b) for a, b in reversed(pr)]
o = sweep('stone_wall', pr, [(0, 2, 0), (0, -2, 0)], None, closed_prof=False, sharp=40); recalc(o)
if o.data.polygons[1].normal.x * o.data.polygons[1].center.x < 0: o.data.flip_normals()
o.modifiers.new('s', 'SUBSURF').subdivision_type = 'SIMPLE'; o.modifiers['s'].levels = 3; m_ = o.modifiers.new('sw', 'SHRINKWRAP'); m_.target = hi; m_.wrap_method = 'NEAREST_SURFACEPOINT'; m_.wrap_mode = 'ON_SURFACE'
apply_all(o)
for v in o.data.vertices:
    if abs(abs(v.co.y) - 2) < .06: v.co.y = math.copysign(2, v.co.y)
sh = rock_shader(); hi.data.materials.clear(); hi.data.materials.append(sh); 
for n in sh.node_tree.nodes:
    if n.type == 'TEX_NOISE': n.inputs['Scale'].default_value *= 2.2
m = mat('stone_wall', (1, 1, 1), 0, .92, spec=.3); o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=rad(180)); smart_uv(o, 60, .004)
sz = 1024; col = new_image('sw_c', sz, srgb=True); nor = new_image('sw_n', sz, (.5, .5, 1, 1)); ao = new_image('sw_ao', sz)
gnd = mesh_obj('gnd', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], [mat('gg')])
bake([o], col, 'DIFFUSE', 8, 6, [hi], ext=.05, pass_filter={'COLOR'}); bake([o], nor, 'NORMAL', 8, 6, [hi], ext=.05); bake([o], ao, 'AO', 64, 6, [hi], ext=.05, dist=.15)
a, q = pixels(col), pixels(ao); a[..., :3] *= .66 + .34 * np.clip(q[..., :3], 0, 1) ** .7; set_pixels(col, a); tex_mat(m, col, nor); bpy.data.objects.remove(gnd); bpy.data.objects.remove(hi)
l1 = o.copy(); l1.data = o.data.copy(); link(l1); d = l1.modifiers.new('d', 'DECIMATE'); d.ratio = .12; apply_all(l1)
export('stone_wall', [o], 'barrier', 'Секция 4 м, стыкуется по Z с шагом step_z.', [l1], tex=1024, colors=False, extra={'step_z': 4})
