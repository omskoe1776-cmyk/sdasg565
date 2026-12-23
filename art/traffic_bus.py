import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from boxcar import *
reset()
M = car_mats(paint=(.50, .085, .035), paint2=(.72, .66, .53), rim=(.72, .66, .53)); WR = .48; FA, RA = -2.75, 2.55
Z = [.40, .60, .82, 1.24, 1.42, 2.36, 2.66]; HW = 1.20
S1 = [-1.98, -1.06, -.98, -.06, .02, .94, 1.02, 1.80]
b = Box(Z, HW, -4.65, 4.65, [-3.86, -3.78, ('A', FA, WR, .60, .57, .54)] + S1 + [('B', RA, WR, .60, .57, .54), 3.30, 3.38, 3.98], inset=[.06, .015, 0, .0, .02, .09, .20],
        rf=[.12, .03, 0, .03, .08, .40, .62], rr=[-.10, -.03, 0, -.03, -.06, -.24, -.42], fx=(0, .46, .90), rx=(0, .46, .86), fc=(.18, .30), rc=(.18, .30), bow=.14, bowr=.10, crown=.17)
glz = {'S-3.78': 'gl:a', 'A0': 'gl:a', 'A1': 'gl:b', 'A2': 'gl:b', 'A3': 'gl:b', 'S-1.98': 'gl:c', 'S-0.98': 'gl:d', 'S0.02': 'gl:e', 'S1.02': 'gl:f', 'B0': 'gl:g', 'B1': 'gl:g', 'B2': 'gl:g', 'B3': 'gl:g', 'S3.38': 'gl:h'}
def panel(a, c, r):
    k = a[0]; up = 'up' if r >= 3 else 'lo'
    if r == 5: return 'roof'
    if r == 4:
        if a == 'F0' or a == 'F1': return 'gl:ws'
        if a == 'F2': return 'gl:wc'
        if a == 'FD': return 'gl:dr'
        if a in glz: return glz[a]
        if a in ('R2', 'R1'): return 'gl:r'
    if a == 'FD': return up + ':door'
    if a in ('S3.38',) and r < 3: return 'lo:eng'
    if a in ('S-1.98', 'S-0.98', 'S0.02', 'S1.02') and r < 3: return 'lo:lug' + a
    if a in ('R2', 'R1') and r < 4: return up + ':hatch'
    return up + ':0body'
C = BoxCar(b, M, panel, 1, {3: .5, 4: .3, 6: .3, 1: .4, 5: .2}, seal=.018); B, G = C.B, C.G
C.belt(1.245, 'chrome', [(-.006, -.022), (.010, -.020), (.016, 0), (.010, .020), (-.006, .022)]); C.belt(.86, 'chrome', [(-.006, -.010), (.008, -.008), (.008, .008), (-.006, .010)]); C.bumper(.52, .20, out=.08)
C.belt(2.655, 'paint2', [(-.01, -.016), (.028, -.014), (.034, .004), (.022, .012), (-.01, .010)])
for x in (.72, .98): C.lamp(x, .93, .085 if x > .9 else .10)
B.add(rbox('ind', (.16, .035, .06), (.80, C.fy(.8, .735) - .012, .735), M['lens_amber'], .012, 2), mirror=True)
B.add(rbox('gb', (1.02, .03, .30), (0, C.fy(.2, .92) - .002, .92), M['trim'], .01, 1))
for i in range(7): B.add(rbox('gs', (1.0, .03, .016), (0, C.fy(.2, .92) - .016, .795 + i * .042), M['chrome'], .005, 1))
o = lathe('em', [(0, -.02), (.085, -.02), (.10, -.008), (.10, .03)], 24, M['chrome'], 'Y', (0, C.fy(0, 1.33) - .004, 1.33)); recalc(o); B.add(o)
C.wipers(1.50, .72, ((.70, .06), (-.16, -.82))); C.mirror(-4.08, 1.75, x=1.14, big=1.7)
# маршрутный указатель
yb = C.fy(.1, 2.50) - .02; B.add(rbox('rt', (1.10, .10, .22), (0, yb + .03, 2.52), M['trim'], .02, 2, (rad(-22), 0, 0))); lb = mat('sign_text', (.85, .62, .22), 0, .6, emit=(.85, .55, .15, .6))
o0 = len(B.v); C.text('12  PORTO', (0, 0, 0), .15, lb); T = np.array(Matrix.Translation((0, yb - .075, 2.505)) @ Matrix.Rotation(rad(-22), 4, 'X')); 
for q in range(o0, len(B.v)): B.v[q] = B.v[q] @ T[:3, :3].T + T[:3, 3]
C.handle(-3.94, 1.10, x=HW); C.tails(.90, 1.02, .78, 1.12); plate(B, M, (0, C.fy(.1, .74, 1) + .012, .74), 1, 'PRT 012'); plate(B, M, (0, C.fy(.1, .52) - .10, .52), -1, 'PRT 012')
for i in range(8): B.add(rbox('vs', (.92, .02, .018), (0, C.fy(.2, 1.02, 1) + .008, .90 + i * .036), M['trim'], .004, 1))
for i in range(9): B.add(rbox('sv', (.014, .50, .018), (HW + .001, 3.80, .66 + i * .052), M['trim'], .003, 1), mirror=True)
for y in (-1.5, -.5, .5, 1.4): B.add(rbox('lh', (.02, .12, .03), (HW + .004, y, .74), M['chrome'], .006, 1), mirror=True)
# люки и лестница на крыше, багажные рейлинги
for y in (-1.6, 1.2): B.add(rbox('ht', (.70, .70, .07), (0, y, 2.845), M['paint2'], .025, 2))
for x in (-.74, .74):
    B.add(tube('rr', smooth_path([(x, 1.9, 2.72), (x, 1.96, 2.90), (x, 2.4, 2.91), (x, 3.5, 2.90), (x, 3.56, 2.70)], 3), .016, M['chrome'], 6))
for y in (2.1, 2.7, 3.3): B.add(tube('rc', [(-.74, y, 2.90), (.74, y, 2.90)], .013, M['chrome'], 5))
lea = mat('leather', (.18, .07, .03), 0, .6); can = mat('canvas', (.13, .17, .13), 0, .85)
B.add(rbox('c1', (.70, .45, .24), (-.25, 2.42, 3.03), lea, .03, 2, (0, 0, .06))); B.add(rbox('c2', (.55, .42, .18), (.40, 2.95, 3.0), can, .03, 2, (0, 0, -.1))); B.add(rbox('c3', (.60, .40, .22), (-.3, 3.05, 3.02), can, .04, 2, (0, 0, .15)))
C.floor(.82); C.under(.40, (FA, RA), .60, .74)
for a in (FA, RA): C.well(a, WR, .61, .74, 1.16)
for i in range(8): C.bench(-2.5 + i * .83, 1.24, .86, .62, h=.72, mir=True)
C.bench(-3.55, 1.20, .50, .62, h=.62); C.wheel_in(.62, -3.98, 1.52, .24, -30); B.add(rbox('dash', (2.0, .34, .22), (0, -4.18, 1.36), M['interior'], .05, 2))
wheels = make_wheels(M, FA, RA, WR, 1.03, lambda M, WR: steel_wheel(M, WR, .13, WR * .60, 28, holes=8))
finish('traffic_bus', B, G, wheels, M, notes='Трафик: рейсовый автобус 60-х.', ao=1024, lod=True)
