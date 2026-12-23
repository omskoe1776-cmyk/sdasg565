import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from boxcar import *
reset()
M = car_mats(paint=(.055, .20, .19), paint2=(.70, .64, .50), rim=(.70, .64, .50)); WR = .325; FA, RA = -1.22, 1.24
Z = [.30, .42, .58, .93, 1.09, 1.60, 1.80]
b = Box(Z, .86, -2.12, 2.12, [('A', FA, WR, .425, .40, .375), -.70, .02, .12, ('B', RA, WR, .425, .40, .375)], inset=[.05, .01, 0, .0, .025, .085, .16],
        rf=[.10, .03, 0, .02, .07, .26, .40], rr=[-.06, -.02, 0, -.02, -.04, -.12, -.20], fx=(0, .36, .69), rx=(0, .34, .60), fc=(.10, .20), rc=(.09, .15), bow=.10, bowr=.04, crown=.10)
def panel(a, c, r):
    k = a[0]; up = 'up' if r >= 3 else 'lo'; f = k == 'F' and a != 'FD'
    if r == 5: return 'roof'
    if r == 4:
        if a in ('F0', 'F1'): return 'gl:ws'
        if a in ('A0', 'A1', 'A2', 'A3'): return 'gl:1'
        if a == 'S-0.7': return 'gl:2'
        if a == 'S0.12': return 'gl:3'
        if a in ('B1', 'B2', 'B3'): return 'gl:4'
        if a in ('R2', 'R1'): return 'gl:r'
    if f: return up + ':0nose'
    if a == 'FD' or k == 'A': return up + ':door' if (a != 'A4') else up + ':body'
    if a in ('S-0.7', 'S0.02'): return up + ':slide'
    if a in ('RC', 'R2', 'R1'): return up + (':hatch' if a != 'RC' else ':body')
    return up + ':body'
C = BoxCar(b, M, panel, 1, {3: .55, 4: .3, 6: .35, 1: .4}); B, G = C.B, C.G
C.belt(.935, 'chrome'); C.bumper(.44, .13); C.belt(1.795, 'paint2', [(-.01, -.012), (.022, -.010), (.026, .004), (.018, .008), (-.01, .006)])
C.lamp(.62, .765, .098); 
for x in (.62,): B.add(rbox('ind', (.13, .03, .045), (x, C.fy(x, .61) - .012, .605), M['lens_amber'], .010, 2), mirror=True)
# воздухозаборник и эмблема-солнце
for i in range(5): B.add(rbox('sl', (.66 - .02 * i, .03, .012), (0, C.fy(.1, .70) - .006, .665 + i * .026), M['chrome' if i in (0, 4) else 'trim'], .003, 1))
B.add(rbox('slb', (.64, .02, .13), (0, C.fy(.1, .70) + .006, .717), M['trim'], .004, 1))
o = lathe('em', [(0, -.014), (.060, -.014), (.070, -.006), (.072, .02)], 24, M['chrome'], 'Y', (0, C.fy(0, .855) - .004, .855)); recalc(o); B.add(o)
C.wipers(1.13, .42, ((.52, .06), (-.10, -.60))); C.mirror(-1.72, 1.15); C.handle(-.93, .86, x=.86); C.handle(-.58, .86, x=.86)
B.add(rbox('rail', (.012, 1.35, .028), (.862, .75, .90), M['trim'], .004, 1), mirror=True)
C.tails(.665, .775, .66, .90)
plate(B, M, (0, C.fy(.1, .62, 1) + .012, .62), 1, 'LEV 307'); plate(B, M, (0, C.fy(.1, .44) - .072, .44), -1, 'LEV 307')
B.add(rbox('hh', (.16, .03, .03), (0, C.fy(0, .80, 1) + .010, .80), M['chrome'], .010, 2))
for z in (1.18,): B.add(rbox('hn', (.05, .02, .03), (.40, C.fy(.4, 1.75, 1) + .012, 1.74), M['paint2'], .006, 1), mirror=True)
# жабры мотора на задней стойке
for i in range(6): B.add(rbox('g', (.012, .012, .15), (.835, 1.76 + i * .026, 1.20), M['trim'], .003, 1, (0, rad(-6), 0)), mirror=True)
C.floor(.42); C.under(.30, (FA, RA), .425, .55)
for a in (FA, RA): C.well(a, WR, .43, .55, .83)
C.bench(-1.05, .78, .52, .40, mir=True); C.bench(.25, .74, 1.4); C.bench(1.15, .74, 1.4); B.add(rbox('dash', (1.52, .30, .16), (0, -1.70, 1.02), M['interior'], .04, 2)); C.wheel_in(.40, -1.42, 1.12)
# багажник на крыше: доски и доска для сёрфа
wd = mat('wood', (.34, .19, .09), 0, .7); z = 1.955
for x in (-.55, .55): B.add(tube('r', [(x, -.55, z), (x, 1.65, z)], .013, M['chrome'], 6))
for i in range(9): B.add(rbox('pl', (1.16, .075, .016), (0, -.5 + i * .262, z + .014), wd, .003, 1))
for x in (-.55, .55):
    for y in (-.4, .55, 1.5): B.add(tube('l', [(x, y, z), (x * 1.22, y, z - .17)], .011, M['chrome'], 5))
def board(x, y, L, w, m, st, rz):
    n = 14; vs = []; 
    for i in range(n + 1):
        t = i / n; ww = w * (math.sin(math.pi * (.06 + .90 * t) ** .85)) ** .55; zz = .10 * max(0, .25 - t) ** 2 * 16 * .3
        for q, h in ((-1, .0), (-.75, .022), (0, .032), (.75, .022), (1, 0), (.75, -.018), (-.75, -.018)): vs.append((q * ww / 2, (t - .5) * L, h + zz))
    fs = [(i * 7 + k, i * 7 + (k + 1) % 7, i * 7 + 7 + (k + 1) % 7, i * 7 + 7 + k) for i in range(n) for k in range(7)] + [tuple(range(7)), tuple(range(n * 7, n * 7 + 7))]
    o = mesh_obj('bd', vs, fs, [m, st], [1 if (f[0] % 7) in (1, 2) and len(f) == 4 else 0 for f in fs]); recalc(o); xform(o, Matrix.Translation((x, y, z + .05)) @ Matrix.Rotation(rad(rz), 4, 'Z')); B.add(o)
board(-.20, .52, 2.35, .54, mat('board', (.72, .66, .52), 0, .3, coat=.5), mat('board2', (.62, .16, .05), 0, .3, coat=.5), 2)
for y in (-.05, 1.1): B.add(rbox('stp', (.62, .03, .006), (-.20, y, z + .086), M['trim'], .002, 1))
wheels = make_wheels(M, FA, RA, WR, .735, lambda M, WR: steel_wheel(M, WR, .09, holes=0 or 10, face='rim'))
finish('traffic_van', B, G, wheels, M, notes='Трафик: фургон с доской на крыше. paint низ, paint2 верх.', ao=1024, lod=True)
