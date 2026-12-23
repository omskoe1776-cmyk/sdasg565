import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from boxcar import *
reset()
M = car_mats(paint=(.36, .50, .53), paint2=(.36, .50, .53), rim=(.70, .66, .55)); WR = .245; FA, RA = -1.02, .82
Z = [.27, .38, .56, .82, .95, 1.42, 1.58]
b = Box(Z, .60, -1.42, -.26, [-.88, -.44], inset=[.10, .02, 0, .015, .03, .075, .14], rf=[.16, .05, 0, .03, .07, .20, .34], rr=[0, 0, 0, 0, 0, -.02, -.06], fx=(0, .22, .43), rx=(0, .22, .44), fc=(.16, .24), rc=(.05, .07), bow=.13, bowr=.0, crown=.08)
def panel(a, c, r):
    if r == 5: return 'roof'
    if r == 4:
        if a in ('F0', 'F1'): return 'gl:ws'
        if a == 'S-0.88': return 'gl:d'
        if a in ('R2', 'R1'): return 'gl:r'
    if a == 'S-0.88': return 'lo:door'
    return 'lo:0'
C = BoxCar(b, M, panel, 1, {3: .3, 6: .35, 1: .4}); B, G = C.B, C.G; T = M['trim']
C.belt(.825, 'paint', [(-.006, -.008), (.007, -.006), (.007, .006), (-.006, .008)], n=1); C.belt(1.575, 'paint', [(-.01, -.010), (.016, -.008), (.018, .004), (-.01, .006)], n=1)
C.lamp(.34, .66, .075); B.add(rbox('ind', (.05, .03, .05), (.47, C.fy(.47, .56) - .010, .53), M['lens_amber'], .012, 2), mirror=True)
B.add(rbox('nose', (.10, .035, .20), (0, C.fy(0, .60) - .006, .62), M['chrome'], .016, 2)); 
for i in range(4): B.add(rbox('ns', (.22, .02, .010), (0, C.fy(.05, .44) - .010, .42 + i * .024), T, .003, 1))
B.add(sweep('bf', [(-.015, -.03), (.02, -.026), (.028, 0), (.02, .026), (-.015, .03)], [p + V((0, -.03, 0)) for p in C.b.outline(.345, part='front', n=3) if p.y < -.98], M['chrome'], sharp=40, caps=False), mirror=True)
C.wipers(.98, .36, ((.10, -.28),)); C.mirror(-.93, 1.05, x=.57, big=.72); C.handle(-.54, .74, x=.592); plate(B, M, (0, C.fy(.1, .345) - .065, .345), -1, 'APE 03') if 0 else None
o_ = [V((p.x * .86, p.y * .86 - .07, .29)) for p in C.b.outline(.30, part='front', n=3)]; o_ = [p for p in o_ if p.y < -.36]; o_ = sorted(o_, key=lambda p: p.x); pl_ = [(-p.x, p.y, .29) for p in o_ if p.x > .01][::-1] + [tuple(p) for p in o_ if p.x > .01] + [(.50, -.34, .29), (-.50, -.34, .29)]; u_ = mesh_obj('u', pl_, [tuple(range(len(pl_)))], [T], smooth=False); u_.data.polygons[0].normal.z > 0 and u_.data.flip_normals(); B.add(u_); f_ = mesh_obj('u2', [(x * .92, y * .92, .37) for x, y, z in pl_], [tuple(range(len(pl_)))[::-1]], [T], smooth=False); f_.data.polygons[0].normal.z < 0 and f_.data.flip_normals(); B.add(f_); C.bench(-.68, .60, .92, h=.36); C.wheel_in(0, -.98, .98, .15, -35); B.add(rbox('dash', (1.0, .16, .10), (0, -1.12, .90), M['interior'], .03, 2))
o = lathe('mud', [(.27, -.07), (.285, 0), (.27, .07)], 12, T, 'X', (0, FA, WR), arc=(rad(-10), rad(190))); xform(o, Matrix.Translation((0, FA, WR)) @ Matrix.Rotation(rad(0), 4, 'X') @ Matrix.Translation((0, -FA, -WR))); B.add(o)
for s_ in (-1, 1): B.add(rbox('fk', (.03, .05, .34), (s_ * .085, FA, .36), T, .008, 1))
# рама и кузов из досок
wd = mat('wood', (.36, .20, .095), 0, .75); wd2 = mat('wood2', (.27, .145, .07), 0, .8); y0, y1 = -.20, 1.36; hw = .66; zb = .52
for x in (-.30, .30): B.add(rbox('fr', (.06, 1.85, .08), (x, .45, .40), T, .008, 1))
for y in (-.1, .45, 1.2): B.add(rbox('cr', (1.2, .05, .06), (0, y, .465), T, .006, 1))
rng = random.Random(3)
for i in range(9):
    w = 2 * hw / 9; B.add(rbox('d', (w - .006, y1 - y0, .025), (-hw + w * (i + .5), (y0 + y1) / 2, zb), wd if i % 2 else wd2, .003, 1))
def side(p, q, n=3, h=.105):
    p, q = V(p), V(q); L = (q - p).length; a = math.atan2(q.y - p.y, q.x - p.x); m = (p + q) / 2
    for i in range(n): B.add(rbox('s', (L, .022, h - .008), (m.x, m.y, zb + .03 + h * (i + .5)), M['paint'] if i == 1 else wd if i else wd2, .004, 1, (rng.uniform(-.006, .006), 0, a)))
    for t in (.04, .5, .96):
        c = p.lerp(q, t); nrm = V((math.sin(a), -math.cos(a), 0)); B.add(rbox('p', (.05, .03, n * h + .07), c + nrm * .022 + V((0, 0, zb + n * h / 2)), T, .005, 1, (0, 0, a)))
side((-hw, y0, 0), (hw, y0, 0)); side((hw, y0, 0), (hw, y1, 0)); side((hw, y1, 0), (-hw, y1, 0)); side((-hw, y1, 0), (-hw, y0, 0))
# задние крылья, фонари, номер
for s_ in (1,):
    o = sweep('fd', [(-.09, 0), (.09, 0), (.10, -.03), (.092, -.03), (.082, -.010), (-.09, -.010)], [(.60, RA + .285 * math.cos(rad(a)), WR + .285 * math.sin(rad(a))) for a in range(10, 171, 16)], M['paint'], up=V((0, 0, 1)), sharp=40); B.add(o, mirror=True)
    B.add(rbox('tl', (.10, .05, .11), (.50, y1 + .03, .40), M['chrome'], .012, 2), mirror=True); B.add(rbox('tl1', (.082, .02, .052), (.50, y1 + .056, .378), M['light_tail'], .008, 2), mirror=True); B.add(rbox('tl2', (.082, .02, .034), (.50, y1 + .056, .427), M['lens_amber'], .008, 2), mirror=True)
B.add(rbox('rb', (1.16, .05, .07), (0, y1 - .02, .40), T, .01, 1)); plate(B, M, (0, y1 + .028, .39), 1, 'TRE 03'); B.add(tube('ax', [(-.5, RA, WR), (.5, RA, WR)], .035, T, 8)); B.add(rbox('eng', (.40, .40, .22), (0, RA - .1, .32), T, .04, 2)); B.add(tube('ex', [(.18, .7, .24), (.20, 1.1, .23), (.22, 1.42, .23)], .022, M['chrome'], 8))
# ящики с апельсинами и лимонами
cr = mat('crate', (.50, .33, .17), 0, .8); org = mat('orange', (.80, .26, .025), 0, .45); lem = mat('lemon', (.82, .58, .06), 0, .42); leaf = mat('leaf', (.06, .15, .03), 0, .6, double=True)
def fruit(c, r, m):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1 if r < .03 else 2, radius=r); me = bpy.data.meshes.new('f'); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = link(bpy.data.objects.new('f', me)); xform(o, Matrix.Translation(c)); B.add(o)
def crate(x, y, z, rz, m, w=.40, d=.32, h=.20):
    R = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z')
    def add(o): xform(o, R); B.add(o)
    for i in range(3):
        zz = h * (i + .5) / 3
        for s_ in (-1, 1): add(rbox('c', (w, .012, h / 3 - .014), (0, s_ * d / 2, zz), cr, 0, 1)); add(rbox('c', (.012, d, h / 3 - .014), (s_ * w / 2, 0, zz), cr, 0, 1))
    for a in (-1, 1):
        for b_ in (-1, 1): add(rbox('c', (.03, .03, h), (a * (w / 2 - .018), b_ * (d / 2 - .018), h / 2), wd2, 0, 1))
    add(rbox('cb', (w * .95, d * .95, h * .7), (0, 0, h * .36), T, 0, 1))
    n = 4; k = 3
    for i in range(n):
        for j in range(k): fruit(R @ V((-w * .36 + i * w * .24 + rng.uniform(-.01, .01), -d * .31 + j * d * .31 + rng.uniform(-.01, .01), h * .80 + rng.uniform(0, .03))), .048 * rng.uniform(.9, 1.08), m)
    for _ in range(3):
        c = R @ V((rng.uniform(-.13, .13), rng.uniform(-.1, .1), h * .80 + .055)); a = rng.uniform(0, 6); d_ = V((math.cos(a), math.sin(a), .3)) * .05; s2 = V((-math.sin(a), math.cos(a), 0)) * .018; B.add(mesh_obj('lf', [c, c + d_ * .5 + s2, c + d_, c + d_ * .5 - s2], [(0, 1, 2, 3)], [leaf]))
zc = zb + .013
for x, y, z, r, m in ((-.42, .02, 0, .02, org), (.02, .0, 0, -.03, lem), (.44, .03, 0, .04, org), (-.42, .40, 0, -.04, lem), (.03, .41, 0, .03, org), (.43, .42, 0, 0, org), (-.40, .80, 0, .05, org), (.05, .80, 0, -.05, lem), (-.22, .04, .215, .10, org), (.24, .22, .215, -.12, lem)): crate(x, y, zc + z, r, m)
B.add(rbox('sack', (.42, .36, .34), (.36, 1.02, zc + .17), mat('burlap', (.38, .27, .15), 0, .95), .12, 4, (0, .05, .2)))
W = steel_wheel(M, WR, .062, WR * .58, 22, holes=6); L = W.build('wheelL'); R = L.copy(); R.data = L.data.copy(); link(R); A = Matrix.Rotation(math.pi, 4, 'Z'); n = [A.to_3x3() @ V(c.vector) for c in R.data.corner_normals]; R.data.transform(A); R.data.normals_split_custom_set(n)
F = L.copy(); link(F); L.name = 'wheel_RL'; R.name = 'wheel_RR'; F.name = 'wheel_F'; L.location = (.60, RA, WR); R.location = (-.60, RA, WR); F.location = (0, FA, WR)
finish('traffic_trike', B, G, [L, R, F], M, notes='Трафик: трёхколёсный грузовичок с фруктами. Переднее колесо wheel_F.', ao=1024, lod=True)
