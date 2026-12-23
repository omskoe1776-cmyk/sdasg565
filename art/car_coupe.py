import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from common import *
from carbody import *
from carparts import *
reset()
M = car_mats(paint=(.62, .028, .012), paint2=(.018, .018, .02))
FA, RA, WR = -1.27, 1.27, .308          # оси и радиус колеса
RI, RM, RO = .352, .382, .412           # арка: кромка, перегиб, корень расширителя
B = Builder(); G = Builder()

# ------------------------------------------------------------------ КУЗОВ
c = Cage()
W = lambda y: interp(y, [(-1.95, .735), (-1.6, .775), (-.8, .792), (.2, .80), (1.0, .80), (1.7, .782), (2.12, .745)])
Z4 = lambda y: interp(y, [(-2.06, .735), (-1.27, .822), (-.72, .868), (.55, .898), (1.5, .912), (2.16, .905)])
Z3 = lambda y: interp(y, [(-2.06, .69), (-1.27, .765), (-.72, .80), (.55, .815), (1.27, .81), (2.16, .77)])
R = 5
XL = [0, .20, .39, .655]
nose = lambda x, r: -2.075 + .16 * (x / .74) ** 2.6 + [.075, .03, .01, -.012, .02][r]
tail = lambda x, r: 2.175 - .12 * (x / .74) ** 3 + [-.10, -.045, 0, -.012, .012][r]
zf = [.20, .30, .545, .69, .738]; zr = [.24, .33, .565, .765, .908]
dx = [-.05, -.004, 0, -.012, -.05]
cols = []
def col(name, pts):
    for r, p in enumerate(pts): c.pt((name, r), p)
    cols.append(name)
for i, x in enumerate(XL): col(f'F{i}', [(x * (1 if r else .97), nose(x, r), zf[r]) for r in range(R)])
col('FC', [(.735 + dx[r], -1.945 + [.04, .015, 0, 0, .025][r], zf[r] + (.004 if r > 2 else 0)) for r in range(R)])
def arch(nm, cy, ys34):
    angs = [(-19.5, -7, 31), (62,), (90,), (118,), (149, 187, 199.5)]
    sgn = -1
    for k, an in enumerate(angs):
        an3 = an if k == 0 else (an[0],) * 3 if len(an) == 1 else (an[2], an[1], an[0])
        pts = []
        for r in range(3):
            t = rad(an3[r]); y = cy - RO * math.cos(t); z = .31 + RO * math.sin(t)
            pts.append((W(y) + (dx[r] if k in (0, 4) else 0), y, z))
        y = ys34[k]
        pts += [(W(y) + dx[3], y, Z3(y)), (W(y) + dx[4], y, Z4(y))]
        if k in (1, 2, 3):
            c.pt((f'{nm}{k}', 2), pts[2])
            for r in (3, 4): c.pt((f'{nm}{k}', r), pts[r])
            cols.append(f'{nm}{k}')
        else: col(f'{nm}{k}', pts)
    seq = [(f'{nm}0', 0), (f'{nm}0', 1), (f'{nm}0', 2), (f'{nm}1', 2), (f'{nm}2', 2), (f'{nm}3', 2), (f'{nm}4', 2), (f'{nm}4', 1), (f'{nm}4', 0)]
    A = [-19.5, -7, 31, 62, 90, 118, 149, 187, 199.5]
    for q, (rr, bulge) in enumerate(((RM, .040), (RI, .046))):
        for i, a in enumerate(A):
            y = cy - rr * math.cos(rad(a)); z = .31 + rr * math.sin(rad(a))
            low = -.03 if i in (0, 8) else 0
            c.pt((nm, 'mi'[q], i), (W(y) + bulge + low, y, z))
    return seq
aseq = arch('A', FA, [-1.62, -1.47, -1.27, -1.07, -.91])
for nm, y in (('D0', -.72), ('D1', -.29), ('D2', .13), ('D3', .55)):
    z = [.175, .275, .53, Z3(y), Z4(y)]
    col(nm, [(W(y) + dx[r], y, z[r]) for r in range(R)])
bseq = arch('B', RA, [.90, 1.07, 1.27, 1.47, 1.63])
col('S', [(W(1.88) + dx[r], 1.88, [.215, .315, .565, Z3(1.88), Z4(1.88)][r]) for r in range(R)])
col('RC', [(.745 + dx[r], 2.085 + [-.07, -.03, 0, 0, .0][r], zr[r]) for r in range(R)])
for i, x in reversed(list(enumerate(XL))): col(f'R{i}', [(x * (1 if r else .97), tail(x, r), zr[r]) for r in range(R)])
P = dict(fender=1, door=2, quarter=3, sill=4, hood=5, trunk=6, cowl=7, valF=8, lampF=9, grille=10, valR=11, lampR=12, garnish=13, flare=14)
def side_panel(a, r):
    if a[0] == 'F':
        i = 'F0 F1 F2 F3'.split().index(a) if a in ('F0', 'F1', 'F2', 'F3') else 4
        if i < 4 and r == 0: return 'valF'
        if i < 3: return {1: 'fender', 2: 'grille' if i < 2 else 'lampF', 3: 'hood'}[r]
        return 'valF' if r == 0 else 'fender'
    if a in ('A4', 'D0', 'D1', 'D2') and r == 0: return 'sill' if a != 'A4' else 'fender'
    if a in ('D0', 'D1', 'D2'): return 'door'
    if a[0] == 'A': return 'fender'
    if a[0] in 'DBS': return 'quarter' if not (a == 'S' and r == 0) else 'valR'
    i = 'RC R3 R2 R1'.split().index(a)
    if r == 0: return 'valR'
    if i == 0: return 'quarter'
    return {1: 'quarter', 2: 'lampR' if i == 1 else 'garnish', 3: 'trunk'}[r]
for a, b in zip(cols, cols[1:]):
    for r in range(R - 1):
        if (a, r) in c.k and (b, r) in c.k and (a, r + 1) in c.k and (b, r + 1) in c.k:
            if r < 2 and a[0] == b[0] and a[0] in 'AB': continue
            c.quad((a, r), (b, r), (b, r + 1), (a, r + 1), P[side_panel(a, r)])
for nm, seq in (('A', aseq), ('B', bseq)):
    pn = P['fender'] if nm == 'A' else P['quarter']
    for i in range(8):
        c.quad(seq[i], seq[i + 1], (nm, 'm', i + 1), (nm, 'm', i), pn)
        c.quad((nm, 'm', i), (nm, 'm', i + 1), (nm, 'i', i + 1), (nm, 'i', i), pn)
    c.crease([seq[i] for i in range(9)], .45); c.crease([(nm, 'm', i) for i in range(9)], .62)
# капот / крышка багажника
def deck(names_edge, sides, zc, ypull, panels):
    rows = [names_edge]
    for j, sd in enumerate(sides):
        y = c.v[c.k[(sd, 4)]].y; zz = c.v[c.k[(sd, 4)]].z
        row = []
        for i, x in enumerate(XL):
            row.append(c.pt(('dk', sd, i), (x, y + ypull(j) * (1 - (x / .75) ** 2), zz + zc(j, i)))[0:] and ('dk', sd, i))
        rows.append(row + [(sd, 4)])
    for j in range(len(rows) - 1):
        for i in range(4): c.quad(rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i], P[panels(j, i)])
    return rows
hood_z = lambda j, i: [.030, .031, .018, .006][i] * (.55 + .45 * min(1, (j + 1) / 3))
hr = deck([(f'F{i}', 4) for i in range(4)] + [('FC', 4)], ['A0', 'A1', 'A2', 'A3', 'A4', 'D0'], hood_z,
          lambda j: [0, 0, 0, 0, .06, -.01][j], lambda j, i: 'fender' if i == 3 else 'cowl' if j == 5 else 'hood')
tr = deck([(f'R{i}', 4) for i in range(4)] + [('RC', 4)], ['S', 'B4', 'B3'], lambda j, i: [.018, .017, .012, .004][i],
          lambda j: [.02, -.05, -.02][j], lambda j, i: 'quarter' if i == 3 or j == 2 else 'trunk')
# полка под остеклением
prev = ('dk', 'D0', 3)
led = ['D0', 'D1', 'D2', 'D3', 'B0', 'B1', 'B2', 'B3']
for a, b in zip(led, led[1:]):
    k = ('dk', b, 3)
    if k not in c.k:
        q = c.v[c.k[(b, 4)]]; c.pt(k, (.64, q.y, q.z + .004))
    c.quad((a, 4), (b, 4), k, ('dk', a, 3), P['door'] if a in ('D0', 'D1', 'D2') else P['quarter'])
rowk = lambda r, cs=cols: [(q, r) for q in cs if (q, r) in c.k]
c.crease(rowk(4), .72); c.crease(rowk(3), .5)
c.crease([(q, 1) for q in cols[:6]], .55); c.crease([(q, 1) for q in ('A4', 'D0', 'D1', 'D2', 'D3', 'B0')], .62); c.crease([(q, 1) for q in cols[-7:] if (q, 1) in c.k], .5)
c.crease([(q, 2) for q in ('F0', 'F1', 'F2', 'F3')], .8)
c.crease([(q, 2) for q in ('R3', 'R2', 'R1', 'R0')], .7); c.crease([(q, 3) for q in ('R3', 'R2', 'R1', 'R0')], .7)
c.crease([('FC', r) for r in range(5)], .35); c.crease([('RC', r) for r in range(5)], .45)
c.crease([(f'F2', 4)] + [('dk', s_, 2) for s_ in ('A0', 'A1', 'A2', 'A3', 'A4')], .5)   # грань на капоте
for q in ('F3', 'F2'): c.crease([(q, 2), (q, 3)], .9)
for q in ('R3', 'R2'): c.crease([(q, 2), (q, 3)], .9)
body = c.build('body', 2, lambda p: V((p.x * 1.4, p.y * .35, (p.z - .55) * 1.2)))
# точный круг арок
for v in body.data.vertices:
    for cy in (FA, RA):
        d = V((v.co.y - cy, v.co.z - .31)); L = d.length
        if v.co.x > .70 and L < RM + .02:
            tgt = RI if L < (RI + RM) / 2 - .008 and L < RI + .006 else None
            if tgt: v.co.y = cy + d.x / L * tgt; v.co.z = .31 + d.y / L * tgt
def free(p):
    for cy in (FA, RA):
        if math.hypot(p.y - cy, p.z - .31) < RI + .012: return .035
    if p.z < .36: return .05
    return None
S = lambda m, **k: dict(mat=M[m], **k)
spec = {P['fender']: S('paint'), P['door']: S('paint'), P['quarter']: S('paint'), P['hood']: S('paint'), P['trunk']: S('paint'), P['sill']: S('paint2', gap=.003),
        P['cowl']: S('trim', off=.012, gap=.002), P['valF']: S('paint2', gap=.002), P['valR']: S('paint2', gap=.002)}
parts, _ = panelize(body, spec, free=free)
for o in parts.values(): B.add(o, mirror=True)
_, lp = panelize(body, {P[k]: S('trim', gap=0) for k in ('lampF', 'lampR', 'grille', 'garnish')})
bpy.data.objects.remove(bpy.data.objects['body'])
for o in [o for o in bpy.data.objects if o.name.startswith('p')]: bpy.data.objects.remove(o)

# ------------------------------------------------------------------ КРЫША И СТОЙКИ
g = Cage(); H = 4
gc = []
def gcol(nm, base, top, bul=0):
    base, top = V(base), V(top); gc.append(nm)
    for r, t in enumerate((0, .035, .955, 1) if nm[0] in 'WR' else (0, .06, .925, 1)):
        p = base.lerp(top, t); s_ = 4 * t * (1 - t)
        g.pt((nm, r), p + V((bul * s_, 0, 0)))
gcol('W0', (0, -.785, .885), (0, -.045, 1.268)); gcol('W1', (.31, -.765, .883), (.27, -.03, 1.263)); gcol('W2', (.605, -.665, .872), (.485, .025, 1.247))
gcol('A', (.688, -.585, .862), (.540, .075, 1.228), .01)
gcol('Sa', (.700, -.485, .868), (.555, .135, 1.232), .012)
gcol('Sm', (.708, .02, .882), (.566, .31, 1.236), .014)
gcol('Sb', (.708, .49, .893), (.568, .485, 1.235), .014); gcol('Sb2', (.707, .565, .895), (.566, .555, 1.234), .014)
gcol('Sc', (.692, 1.03, .908), (.548, .80, 1.224), .012)
gcol('D', (.668, 1.38, .914), (.525, .90, 1.215), .008)
gcol('R2', (.565, 1.47, .920), (.455, .945, 1.232)); gcol('R1', (.29, 1.52, .930), (.24, .965, 1.248)); gcol('R0', (0, 1.535, .932), (0, .97, 1.252))
GP = dict(frame=1, ws=2, dg=3, qg=4, rg=5, roof=6, bp=7)
for a, b in zip(gc, gc[1:]):
    for r in range(3):
        p = 'frame'
        if r == 1:
            if a in ('W0', 'W1'): p = 'ws'
            if a in ('Sa', 'Sm'): p = 'dg'
            if a == 'Sb2': p = 'qg'
            if a in ('R2', 'R1'): p = 'rg'
        if a == 'Sb': p = 'bp' if r == 1 else 'frame'
        g.quad((a, r), (b, r), (b, r + 1), (a, r + 1), GP[p])
xs = ['W0', 'W1', 'W2']; rs = ['R0', 'R1', 'R2']; sd = ['Sa', 'Sm', 'Sb', 'Sb2', 'Sc']
rows = [[(q, 3) for q in xs] + [('A', 3)]]
for j, q in enumerate(sd):
    e = g.v[g.k[(q, 3)]]; row = []
    for i, x in enumerate((0, .26, .475)):
        g.pt(('rf', q, i), (x, e.y, 1.297 - .0 - [.0, .006, .030][i] - [.012, .002, .002, .004, .018][j])); row.append(('rf', q, i))
    rows.append(row + [(q, 3)])
rows.append([(q, 3) for q in rs] + [('D', 3)])
for j in range(len(rows) - 1):
    for i in range(3): g.quad(rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i], GP['roof'])
g.crease([(q, 3) for q in ('A', 'Sa', 'Sm', 'Sb', 'Sb2', 'Sc', 'D')], .55); g.crease([(q, 3) for q in ('W0', 'W1', 'W2', 'A')], .3); g.crease([(q, 3) for q in ('R0', 'R1', 'R2', 'D')], .5)
g.crease([('A', r) for r in range(4)], .45); g.crease([('D', r) for r in range(4)], .55)
gh = g.build('gh', 2, lambda p: V((p.x * 1.6, (p.y - .35) * .5, (p.z - .9) * 1.6)))
gs = {GP['frame']: S('paint', gap=.0), GP['roof']: S('paint', gap=0), GP['bp']: S('trim', gap=.004, off=.001),
      GP['ws']: S('glass', off=.007, gap=.006, depth=.012), GP['dg']: S('glass', off=.009, gap=.006, depth=.013), GP['qg']: S('glass', off=.009, gap=.006, depth=.013), GP['rg']: S('glass', off=.007, gap=.006, depth=.012)}
gf = Cage()
# рамка и крыша — единая панель, без шва
la = gh.data.attributes['panel']
for d in la.data:
    if d.value == GP['roof']: d.value = GP['frame']
parts, gl = panelize(gh, gs, depth=.03)
for k, o in parts.items():
    (G if k in (GP['ws'], GP['dg'], GP['qg'], GP['rg']) else B).add(o, mirror=True)
seal = [(-.006, .0035), (.004, .0045), (.014, .0005), (.016, -.012), (-.004, -.012)]
for k in ('ws', 'dg', 'qg', 'rg'):
    for ch, cl in gl[GP[k]]: B.add(strip('seal', ch, cl, seal, M['trim']), mirror=True)
# потолок изнутри
inn = gh.copy(); inn.data = gh.data.copy(); link(inn)
bm = bmesh.new(); bm.from_mesh(inn.data); lpn = bm.faces.layers.int['panel']
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lpn] not in (1, 7)], context='FACES')
for v in bm.verts: v.co -= v.normal * .022
bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(inn.data); bm.free()
inn.data.materials.clear(); inn.data.materials.append(M['interior'])
dm = inn.modifiers.new('d', 'DECIMATE'); dm.ratio = .35
B.add(inn, mirror=True); bpy.data.objects.remove(gh)
# водосток и молдинг по поясу
top = [g.v[g.k[(q, 3)]] for q in ('A', 'Sa', 'Sm', 'Sb', 'Sb2', 'Sc', 'D')]
base = [g.v[g.k[(q, 0)]] for q in ('A', 'Sa', 'Sm', 'Sb', 'Sb2', 'Sc', 'D')]
B.add(sweep('gut', [(-.006, -.004), (.006, -.004), (.008, .003), (-.004, .006)], [p + V((.007, 0, -.012)) for p in smooth_path([base[0].lerp(top[0], .12) + V((.004, -.01, 0)), base[0].lerp(top[0], .6) + V((.006, -.006, .003))] + top + [base[-1].lerp(top[-1], .7) + V((.004, .004, 0))], 4)], M['trim']), mirror=True)
belt = [V((p.x + .012, p.y, p.z + .006)) for p in smooth_path(base, 5)]
B.add(sweep('belt', [(-.012, -.018), (.012, -.018), (.010, .004), (.002, .010), (-.010, .010)], belt, M['trim']), mirror=True)
for nms in (('W0', 'W1', 'W2', 'A'), ('R0', 'R1', 'R2', 'D')):
    pth = smooth_path([g.v[g.k[(q, 0)]] for q in nms], 5)
    B.add(sweep('b2', [(-.016, -.03), (.016, -.03), (.012, .004), (-.012, .008)], pth, M['trim']), mirror=True)

# ------------------------------------------------------------------ ДЕТАЛИ
lamps_front(B, G, M, lp[P['lampF']]); grille(B, M, lp[P['grille']]); lamps_rear(B, G, M, lp[P['lampR']], lp[P['garnish']])
bumpers(B, M, nose, tail)
details(B, G, M, W, Z4, Z3)
interior(B, M)
underbody(B, M, FA, RA)
wheels = make_wheels(M, FA, RA, WR, .735)
finish('car_coupe', B, G, wheels, M, notes='Герой: заднеприводное купе 80-х. База 2.54 м, радиус колеса 0.308 м.')
