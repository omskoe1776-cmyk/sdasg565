import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from foliage import *

def needles(rng):
    """Ветка пинии: несколько пучков длинной хвои на веточках."""
    m = leaf_mat('nd', (.060, .125, .028), (.30, .38, .085)); s = Sprig(); tw = mat('twig', (.16, .09, .05), 0, .9); obs = []
    def tuft(p, d, n, L):
        for _ in range(n):
            v = (V(d) * rng.uniform(.3, 1.2) + V((rng.gauss(0, .55), rng.gauss(0, .55), rng.gauss(0, .5) + .15))).normalized(); s.blade(p, v, L * rng.uniform(.65, 1.1), .017, rng.random() ** 1.2, rng.uniform(-.12, .12), n=2, tip=.25)
    main = smooth_path([(0, 0, 0), (rng.uniform(-.1, .1), 0, .6), (rng.uniform(-.12, .12), 0, 1.25)], 5); obs.append(tube('t', main, .022, tw, 5))
    for i in range(13):
        t = i / 12; p = main[int(t * (len(main) - 1))]; sd = 1 if i % 2 else -1; L = (.62 - .32 * abs(t - .4)) ; q = p + V((sd * L * rng.uniform(.6, 1), rng.uniform(-.2, .2), rng.uniform(.12, .38)))
        if t > .12: obs.append(tube('t', [p, p.lerp(q, .5) + V((0, 0, -.02)), q], .011, tw, 4)); tuft(q, (q - p), 85, .36); tuft(p.lerp(q, .5), (q - p), 45, .30)
    tuft(main[-1], (0, 0, 1), 130, .42)
    return obs + [s.obj(m)]

def pine(name, seed, H, lean, crown_r, tiers):
    reset(); rng = R_(seed)
    im = render_atlas('pine_needles', [needles] * 4, 1024, 2); fm = foliage_mat('foliage_pine', im)
    bc, bn = bark_img('bark_pine', 512, (.035, .018, .012), (.25, .125, .075)); bm_ = tex_mat(mat('bark', (1, 1, 1), 0, .9), bc, bn)
    B = Builder(); hc = H * .66
    path = smooth_path([(0, 0, -.35), (lean * .02, .02, H * .12), (lean * .30, .10, H * .34), (lean * .75, -.06, H * .52), (lean * 1.0, .05, hc)], 5)
    n = len(path); r0 = H * .030
    rad_ = [r0 * (1.75 if i == 0 else 1.35 if i == 1 else 1.12 if i == 2 else 1) * (1 - .42 * i / n) for i in range(n)]
    aof = lambda p: .55 + .45 * min(1, max(0, p.z) / .7) if p.z < 1 else max(.42, 1 - max(0, p.z - hc) * .22)
    B.add(limb('trunk', path, rad_, bm_, 12, 1.1, aof, .16, seed))
    top = path[-1]; C = Cards(fm); clumps = []; cc = top + V((lean * .15, 0, H * .17))
    # скелетные ветви зонтом
    nb = 9
    for i in range(nb):
        a = 2 * math.pi * (i + rng.uniform(-.25, .25)) / nb; rr = crown_r * rng.uniform(.62, .86) * (1 if i % 3 else .6); z = H * .25 * (1 - .35 * (rr / crown_r) ** 2) + rng.uniform(-.2, .2)
        st = path[-1 - (i % 4)]; e = top + V((math.cos(a) * rr, math.sin(a) * rr, z)); pth = smooth_path([st, st.lerp(e, .35) + V((0, 0, .02 * H)), st.lerp(e, .7) + V((rng.uniform(-.2, .2), rng.uniform(-.2, .2), .01 * H)), e], 3)
        B.add(limb('br', pth, [r0 * .46 * (1 - .8 * k / len(pth)) for k in range(len(pth))], bm_, 6, 1.0, lambda p: .5, .1, i))
        clumps.append((e, crown_r * rng.uniform(.32, .40)))
        for s_ in range(2):
            m = pth[int(len(pth) * (.5 + .2 * s_))]; a2 = a + rng.choice((-1, 1)) * rng.uniform(.4, .8); e2 = m + V((math.cos(a2) * crown_r * .34, math.sin(a2) * crown_r * .34, H * rng.uniform(.05, .10)))
            B.add(limb('br2', [m, m.lerp(e2, .5) + V((0, 0, .1)), e2], [r0 * .2, r0 * .14, r0 * .06], bm_, 5, 1.0, lambda p: .5)); clumps.append((e2, crown_r * rng.uniform(.26, .34)))
    for i in range(7):   # купол: заполняет середину зонта
        a = i * 2.4; q = crown_r * .13 * math.sqrt(i) * 1.55; clumps.append((top + V((math.cos(a) * q, math.sin(a) * q, H * (.275 - .05 * (q / crown_r) ** 2))), crown_r * rng.uniform(.34, .40)))
    zmax = max(c.z + r * .45 for c, r in clumps); zmin = min(c.z for c, r in clumps)
    L1 = Cards(fm)
    for c, r in clumps:
        for k in range(tiers):
            # плоские «подушки»: точки на верхней полусфере, сплюснутой по Z
            u = rng.random(); th = rng.uniform(0, 6.283); el = math.asin(rng.uniform(-.12, 1)) ; d = V((math.cos(th) * math.cos(el), math.sin(th) * math.cos(el), math.sin(el)))
            p = c + V((d.x * r, d.y * r, d.z * r * .46)) * rng.uniform(.25, .72); dd = (V((d.x, d.y, d.z * .55 + .30)) + V((rng.gauss(0, .25), rng.gauss(0, .25), rng.gauss(0, .2)))).normalized()
            up = V((rng.gauss(0, .5), rng.gauss(0, .5), 1)); s_ = r * rng.uniform(.72, .98)
            ao = lambda q, c=c, r=r: min(1, max(.40, .55 + .38 * (q.z - c.z) / (r * .46) + .22 * (q - c).length / r)) * (.80 + .20 * (q.z - zmin) / (zmax - zmin))
            g = rng.uniform(.88, 1.1); tint = (g * rng.uniform(.95, 1.1), g, g * .95); cell = rng.randrange(4)
            C.card(p, dd, up, s_, s_, cell, 2, c - V((0, 0, r * .5)), ao, -.12, (1, 1, 1.5), .85, tint, rng.random() < .5)
            if k % 3 == 0: L1.card(p, dd, up, s_ * 1.55, s_ * 1.55, cell, 2, c - V((0, 0, r * .5)), ao, 0, (1, 1, 1.5), .85, tint)
    tr = B.build('trunk'); fo = C.obj()
    t1 = tr.copy(); t1.data = tr.data.copy(); link(t1); m = t1.modifiers.new('d', 'DECIMATE'); m.ratio = .28; apply_all(t1); f1 = L1.obj('foliage1')
    export(name, [tr, fo], 'tree', 'Зонтичная сосна. foliage* качать ветром.', [t1, f1], tex=1024, q=80, extra={'trunk_radius': round(r0, 2)})
pine('pine_umbrella_a', 4, 9.0, .9, 3.3, 30)
pine('pine_umbrella_b', 11, 6.8, -1.5, 2.7, 30)
