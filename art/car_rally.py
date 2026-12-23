import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from sedan import *
reset()
M = car_mats(paint=(.74, .71, .63), paint2=(.020, .022, .024), rim=(.60, .42, .16))
D1 = mat('decal_a', (.70, .13, .015), 0, .4, coat=.5); D2 = mat('decal_b', (.010, .10, .13), 0, .4, coat=.5)
G_ = {'Sb2': ((.715, .575, .837), (.577, .560, 1.240)), 'Sc': ((.706, 1.30, .848), (.563, 1.10, 1.232)), 'D': ((.690, 1.68, .852), (.548, 1.36, 1.218)),
      'R2': ((.610, 1.80, .858), (.488, 1.420, 1.238)), 'R1': ((.31, 1.86, .866), (.258, 1.445, 1.254)), 'R0': ((0, 1.88, .868), (0, 1.453, 1.258))}
def sm(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def det(B, G, M, W, Z4, Z3, tail):
    B.add(rbox('h0', (.006, .165, .046), on_side(W, .40, .705, -.003), M['trim'], .002, 1), mirror=True); B.add(rbox('h1', (.020, .135, .020), on_side(W, .40, .711, .008), M['trim'], .005, 2), mirror=True)
    mc = V((.885, -.485, .905)); B.add(rbox('mir', (.17, .075, .105), mc, M['paint2'], .02, 3), mirror=True); B.add(rbox('mg', (.14, .004, .08), mc + V((0, .038, 0)), M['chrome'], .001, 1), mirror=True); B.add(tube('ms', [mc + V((-.06, 0, -.03)), mc + V((-.19, 0, -.075))], .010, M['trim'], 6), mirror=True)
    for x0, x1 in ((.50, -.02), (-.06, -.52)):
        ws = lambda x, k: V((x, interp(abs(x), [(0, -.785), (.32, -.765), (.62, -.665)]) + .73 * k, interp(abs(x), [(0, .862), (.32, .859), (.62, .846)]) + .434 * k)); nn = V((0, -.46, .89))
        B.add(sweep('wb', [(-.004, -.010), (.004, -.010), (.004, .006), (-.004, .006)], [ws(x0 + (x1 - x0) * i / 4, .05) + nn * .016 for i in range(5)], M['trim'], up=nn)); B.add(sweep('wa', [(-.006, 0), (.006, 0), (.004, .008), (-.004, .008)], [ws(x0, 0) + V((0, -.03, .01)), ws((x0 + x1) / 2, .055) + nn * .026], M['trim'], up=nn))
def post(B, G, M, W, Z4, Z3, tail, nose):
    # ---- наклейки до навесного: чёрный капот, три косые полосы по борту, круг с номером
    up = 2.2; fr = lambda u: interp(u, [(0, -1.86), (1, -.80)])
    decal(B, patch(lambda u, v: (-.50 + 1.0 * v * 1.0, fr(u), up), 20, 10, M['trim']), (0, 0, -1), .0025)
    for sd in (-1, 1):
        for k, m in enumerate((D1, D2, D1)):
            w = (.062, .042, .020)[k]; o0 = (0, .076, .130)[k]
            f = lambda u, v: (sd * 1.6, -.83 + .5 * (o0 + w * v) + (2.93 - .5 * (o0 + w * v)) * u, .425 + .275 * sm(0, 1, (u - .04) / .56) + o0 + w * v)
            decal(B, patch(f, 110, 2, m), (-sd, 0, 0), .0025)
        n = 28; vs = [(sd * 1.6, .0, .585)] + [(sd * 1.6, .0 + r * math.cos(2 * math.pi * i / n), .585 + r * math.sin(2 * math.pi * i / n)) for r in (.07, .14, .185) for i in range(n)]
        fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + q * n + i, 1 + q * n + (i + 1) % n, 1 + (q + 1) * n + (i + 1) % n, 1 + (q + 1) * n + i) for q in (0, 1) for i in range(n)]
        decal(B, mesh_obj('c', vs, fs, [M['plate']]), (-sd, 0, 0), .005)
        decal(B, text('27', .27, Matrix.Translation((sd * 1.6, .0, .585)) @ Matrix.Rotation(rad(90 * sd), 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'X'), M['trim']), (-sd, 0, 0), .008)
        # пластина под номером
    decal(B, patch(lambda u, v: (-.24 + .48 * v, .34 + .46 * u, up), 8, 8, M['plate']), (0, 0, -1), .003); decal(B, text('27', .42, Matrix.Translation((0, .57, up)), M['trim']), (0, 0, -1), .006)
    # ---- люстра: четыре фары на трубе
    B.add(tube('bar', smooth_path([(-.60, -2.0, .47), (-.50, -2.10, .475), (.50, -2.10, .475), (.60, -2.0, .47)], 4), .014, M['trim'], 8))
    for x, r in ((.135, .092), (.37, .092)):
        yy = -2.135 + .04 * (x / .4) ** 2; zz = .600; o = lathe('can', [(0, yy + .125), (r * .55, yy + .115), (r * .92, yy + .06), (r * 1.10, yy + .02), (r * 1.14, yy)], 22, M['trim'], 'Y', (x, 0, zz)); recalc(o); B.add(o, mirror=True); round_lamp(B, M, x, yy + .002, zz, r); B.add(tube('lg', [(x, yy + .05, zz - r), (x, -2.10, .475)], .010, M['chrome'], 6), mirror=True)
        for a in (0, 90): B.add(rbox('x', (2 * r, .003, .010), (x, yy - .012, zz), M['trim'], 0, 1, (0, rad(a + 45), 0)), mirror=True)
    # воздухозаборник на крыше и два на капоте
    o = rbox('sc', (.34, .34, .075), (0, .16, 1.318), M['paint'], .0, 1)
    for v in o.data.vertices:
        if v.co.y > .2: v.co.z -= .045 if v.co.z > 1.31 else 0; v.co.x *= .8
    bevel(o, .015, 2); apply_all(o); B.add(o); B.add(rbox('si', (.28, .012, .038), (0, -.012, 1.327), M['trim'], .004, 1))
    for i in range(4): B.add(rbox('lv', (.20, .036, .008), (.27, -1.36 + i * .06, Z4(-1.3) + .036), M['paint2'], .002, 1, (rad(20), rad(2), 0)), mirror=True)
    for y, x in ((-1.80, .42), (-.95, .46)): o = lathe('pin', [(0, .020), (.007, .018), (.007, .004), (.022, .003), (.023, 0)], 12, M['chrome'], 'Z', (x, y, Z4(y) + .018)); recalc(o); B.add(o, mirror=True)
    # антикрыло на крыше
    P = [V((x, 1.50 - .05 * (x / .56) ** 2, 1.290 - .012 * (x / .56) ** 2)) for x in (-.56, -.42, -.2, 0, .2, .42, .56)]
    B.add(sweep('wing', [(-.13, -.012), (.10, .018), (.115, .050), (.100, .052), (.0, .022), (-.13, .004)], P, M['paint2'], up=V((0, 0, 1)), caps=True, sharp=35)); B.add(rbox('wp', (.018, .22, .10), (.565, 1.46, 1.285), M['paint2'], .006, 1), mirror=True)
    B.add(rbox('ws', (.016, .10, .07), (.30, 1.44, 1.268), M['paint2'], .003, 1), mirror=True)
    # брызговики
    for y in (-.87, 1.67): B.add(rbox('mf', (.20, .010, .24), (.735, y + .02, .215), D1, .003, 1, (rad(-7), 0, 0)), mirror=True)
    # буксирная петля, шноркель антенны, сдвоенный выхлоп
    B.add(tube('tow', smooth_path([(-.42, -1.98, .30), (-.44, -2.09, .30), (-.40, -2.12, .30), (-.36, -2.09, .30), (-.38, -1.98, .30)], 4), .011, D1, 6)); p = V((.0, 1.10, 1.30)); B.add(tube('ant', [p, p + V((0, .10, .22)), p + V((0, .26, .50))], .0035, M['trim'], 5))
sedan('car_rally', M, 'Раллийный хэтч: широкие арки, люстра, номер 27.', lv=2, gh_over=G_, flare=(.082, .094), gut_end=False, detail_fn=det, post=post, track=.765, ao=1024,
      wheel=lambda M, WR: wheel_builder(M, WR, hw=.118, spokes=lambda M: spokes8(M, n=6, w0=.062, w1=.046)),
      fy=pl((-1.86, -1.74), (-1.66, -1.58), (-.86, -.78), (.86, .74), (1.66, 1.54), (1.96, 1.68)), fz=pl((.70, .70), (.86, .88), (1.30, 1.385)), sc=.97)
