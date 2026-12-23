"""Рендер итогового GLB в Cycles.
blender -b -P art/lib/render.py -- out.jpg WxH views model[@x,y,rot] ...
views: f34,r34,side,front,rear,top,fclose,... через запятую -> склеиваются сеткой."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
a = sys.argv[sys.argv.index('--') + 1:]
out, wh, views, models = a[0], a[1], a[2].split(','), a[3:]
W, H = map(int, wh.split('x'))
S = int(os.environ.get('S', 48)); EL = float(os.environ.get('EL', 9)); AZ = float(os.environ.get('AZ', 215)); EXP = float(os.environ.get('EXP', -4.2))
s = reset()
allo = []
for i, m in enumerate(models):
    nm, _, pos = m.partition('@')
    p = [float(x) for x in pos.split(',')] if pos else [0, 0, 0]
    raw = f'{WORK}/{nm}.chk{i}.glb'
    subprocess.run(['node', f'{ROOT}/art/lib/pack.mjs', f'{MODELS}/{nm}.glb', raw, 'unpack'], check=True)
    bpy.ops.import_scene.gltf(filepath=raw)
    for o in list(bpy.context.selected_objects):
        if o.parent is None:
            o.rotation_mode = 'XYZ'
            o.matrix_world = Matrix.Translation((p[0], p[1], p[3] if len(p) > 3 else 0)) @ Matrix.Rotation(rad(p[2]), 4, 'Z') @ o.matrix_world
        allo.append(o)
bpy.context.view_layer.update()
# COLOR_0 в превью умножаем так же, как three.js
for m in bpy.data.materials:
    if not m.use_nodes: continue
    m.use_backface_culling = False
    if m.name.startswith('foliage'):   # листва в игре просвечивает: diffuse + translucent
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); out_ = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        d = nt.nodes.new('ShaderNodeBsdfDiffuse'); t = nt.nodes.new('ShaderNodeBsdfTranslucent'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); m2 = nt.nodes.new('ShaderNodeMixShader')
        bc = b.inputs['Base Color']
        for q in (d, t):
            q.inputs[0].default_value = bc.default_value
            if bc.links: nt.links.new(bc.links[0].from_socket, q.inputs[0])
        nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2])
        if b.inputs['Alpha'].links: nt.links.new(b.inputs['Alpha'].links[0].from_socket, m2.inputs[0])
        else: m2.inputs[0].default_value = 1
        nt.links.new(tr.outputs[0], m2.inputs[1]); nt.links.new(mx.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], out_.inputs[0])
pts = np.array([o.matrix_world @ V(c) for o in allo if o.type == 'MESH' for c in o.bound_box])
lo, hi = pts.min(0), pts.max(0)
if os.environ.get('FOCUS'):
    f = [float(x) for x in os.environ['FOCUS'].split(',')]
    c = V(f[:3]); R = f[3]
else:
    c = V((lo + hi) / 2); R = float(np.linalg.norm(hi - lo)) / 2
# земля
if not os.environ.get('NOGROUND'):
    g = mat('ground', tuple(float(x) for x in os.environ.get('GCOL', '.16,.14,.12').split(',')), rough=.85)
    gr = mesh_obj('g', [(-300, -300, 0), (300, -300, 0), (300, 300, 0), (-300, 300, 0)], [(0, 1, 2, 3)], [g])
    nt = g.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25
    tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], nt.nodes['Principled BSDF'].inputs['Normal'])
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'
sky.sun_elevation = rad(EL); sky.sun_rotation = rad(AZ); sky.sun_size = rad(1.5); sky.dust_density = .8; sky.air_density = 1.2; sky.sun_intensity = .55
nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .35
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = EXP + 4.2 - 1.2
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(cam); s.camera = cam
VIEW = {'f34': (-38, 12, 35), 'r34': (142, 12, 35), 'side': (90, 6, 50), 'sideR': (-90, 6, 50), 'front': (0, 8, 50), 'rear': (180, 8, 50), 'top': (-30, 60, 50),
        'game': (180, 14, 40), 'low34': (-50, 4, 28), 'f34R': (38, 10, 35), 'r34R': (-142, 16, 35), 'fl': (-20, 6, 50), 'fclose': (-25, 8, 85), 'inside': (30, 35, 50)}
s.render.resolution_x = W; s.render.resolution_y = H; s.cycles.samples = S; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 24
files = []
for i, v in enumerate(views):
    az, el, lens = VIEW[v] if v in VIEW else tuple(float(x) for x in v.split(':'))
    cam.data.lens = lens
    fov = 2 * math.atan(36 / 2 / lens); vf = 2 * math.atan(math.tan(fov / 2) * H / W)
    d = R / math.sin(min(fov, vf) / 2) * float(os.environ.get('ZOOM', .62))
    a_ = rad(az); e = rad(el)
    # az=0: смотрим на перёд (-Y)
    dirv = V((-math.sin(a_) * math.cos(e), -math.cos(a_) * math.cos(e), math.sin(e)))
    cam.location = c + dirv * d
    if cam.location.z < .15: cam.location.z = .15
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.clip_end = 2000
    fp = f'{WORK}/v{i}_{os.getpid()}.png'; s.render.filepath = fp
    bpy.ops.render.render(write_still=True); files.append(fp)
cols = 1 if len(files) == 1 else 2 if len(files) in (2, 4) else 3
subprocess.run(['montage', *files, '-tile', f'{cols}x', '-geometry', '+3+3', '-background', '#222', '-quality', '86', out], check=True)
for f in files: os.remove(f)
print('RENDERED', out)
