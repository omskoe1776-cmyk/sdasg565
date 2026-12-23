import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from sedan import *
reset()
M = car_mats(paint=(.60, .50, .30), paint2=(.03, .03, .03), rim=(.55, .54, .50))
G_ = {'Sb2': ((.715, .575, .837), (.577, .560, 1.240)), 'Sc': ((.706, 1.36, .848), (.563, 1.16, 1.230)), 'D': ((.690, 1.74, .852), (.548, 1.44, 1.214)),
      'R2': ((.610, 1.845, .858), (.488, 1.500, 1.236)), 'R1': ((.31, 1.905, .866), (.258, 1.525, 1.252)), 'R0': ((0, 1.925, .868), (0, 1.533, 1.256))}
def det(B, G, M, W, Z4, Z3, tail):
    pr = [(-.004, -.012), (.007, -.010), (.007, .008), (-.004, .012)]
    B.add(sweep('mold', pr, [on_side(W, -.845 + 1.69 * i / 6, .520, .001) for i in range(7)], M['chrome'], sharp=30), mirror=True)
    B.add(rbox('h1', (.022, .13, .020), on_side(W, .40, .715, .010), M['chrome'], .006, 1), mirror=True)
    o = lathe('fuel', [(0, .004), (.055, .004), (.060, -.004)], 16, M['paint2'], 'X', on_side(W, 1.62, .735, -.002)); recalc(o); B.add(o)
    mc = V((.880, -.485, .900)); o = rbox('mir', (.15, .06, .095), mc, M['chrome'], .016, 2); B.add(o, mirror=True); B.add(tube('ms', [mc + V((-.06, 0, -.03)), mc + V((-.18, .0, -.07))], .008, M['chrome'], 6), mirror=True)
    for x0, x1 in ((.46, .02), (-.08, -.50)):
        ws = lambda x, k: V((x, interp(abs(x), [(0, -.785), (.32, -.765), (.62, -.665)]) + .73 * k, interp(abs(x), [(0, .862), (.32, .859), (.62, .846)]) + .434 * k)); nn = V((0, -.46, .89))
        B.add(sweep('wb', [(-.004, -.010), (.004, -.010), (.004, .006), (-.004, .006)], [ws(x0 + (x1 - x0) * i / 3, .05) + nn * .016 for i in range(4)], M['trim'], up=nn)); B.add(sweep('wa', [(-.006, 0), (.006, 0), (.004, .008), (-.004, .008)], [ws(x0, 0) + V((0, -.03, .01)), ws((x0 + x1) / 2, .055) + nn * .026], M['trim'], up=nn))
    # ручка и стеклоочиститель задней двери
    B.add(rbox('hh', (.14, .02, .022), (0, 2.115, .79), M['chrome'], .006, 1))
def rack(B, G, M, W, Z4, Z3, tail, nose):
    # багажник на крыше с чемоданами
    z = 1.345
    for x in (-.44, .44): B.add(tube('r', [(x, .10, z), (x, 1.32, z)], .011, M['chrome'], 6))
    for i in range(6): B.add(tube('r', [(-.44, .14 + i * .23, z), (.44, .14 + i * .23, z)], .008, M['chrome'], 5))
    for x in (-.44, .44):
        for y in (.18, 1.2): B.add(tube('l', [(x, y, z), (x * 1.16, y, z - .10)], .010, M['chrome'], 5))
    lea = mat('leather', (.20, .075, .030), 0, .6); can = mat('canvas', (.10, .14, .12), 0, .85)
    B.add(rbox('s1', (.62, .42, .17), (-.05, .42, z + .098), lea, .025, 2, (0, 0, rad(3)))); B.add(rbox('s2', (.50, .34, .14), (.10, .92, z + .083), can, .025, 2, (0, 0, rad(-6))))
    for x in (-.18, .10): B.add(rbox('st', (.03, .43, .176), (x, .42 + x * .05, z + .099), M['trim'], .004, 1, (0, 0, rad(3))))
    B.add(rbox('hd', (.10, .02, .02), (-.04, .20, z + .10), M['trim'], .005, 1))
sedan('traffic_hatch', M, 'Трафик: малолитражка с багажником. Перекрашивать paint.', lv=1, gh_over=G_, flare=(.026, .030), gut_end=False, lamps=lamps_single, tail_fn=tail_stack, detail_fn=det, post=rack,
      wheel=lambda M, WR: steel_wheel(M, WR), full=False, sc=.93, track=.705,
      fy=pl((-1.86, -1.68), (-1.66, -1.56), (-.86, -.76), (.86, .76), (1.66, 1.56), (1.96, 1.70)), fz=pl((.70, .70), (.86, .895), (1.30, 1.45)))
