"""Тайловые текстуры на numpy: периодический шум через FFT, высота -> normal, полости -> затемнение."""
import numpy as np
from common import new_image, set_pixels, save_img
from foliage import color_normal

def band(n, lo, hi, seed, ax=1., ay=1.):
    """Периодический шум с частотами lo..hi (циклов на тайл), std=1."""
    r = np.random.default_rng(seed).normal(size=(n, n)); f = np.fft.fft2(r); k = np.fft.fftfreq(n) * n; ky, kx = np.meshgrid(k, k, indexing='ij'); q = np.hypot(kx * ax, ky * ay)
    w = np.where((q >= lo) & (q <= hi), 1 / np.maximum(q, 1), 0); o = np.real(np.fft.ifft2(f * w)); return (o - o.mean()) / o.std()
def blur(a, s):
    n = a.shape[0]; k = np.fft.fftfreq(n); ky, kx = np.meshgrid(k, k, indexing='ij'); return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (kx ** 2 + ky ** 2))))
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]

def plaster(n=512):
    a, b, c, t = band(n, 2, 7, 1), band(n, 8, 40, 2), band(n, 40, 180, 3), band(n, 6, 70, 4, 1.8, .5)
    p = sm(2.6, 2.75, a + .25 * b) * .7   # отпавшая краска
    h = .30 * b + .16 * c + .22 * t; h = h * (1 - p * .4) - p * 1.3; cav = np.clip((h - blur(h, 5)) * .35, -.25, .15)
    g = .90 + .035 * a + .018 * b + .014 * c + cav * .28; col = np.dstack([g, g * (.985 + .01 * a), g * (.965 + .015 * a)]); col = col * (1 - p[..., None]) + np.array([.60, .50, .39]) * (.95 + .08 * c[..., None]) * p[..., None]
    return color_normal('t_plaster', np.clip(col, .02, .98), h, .16 * n / 512)
def rooftiles(n=512, cols=8, rows=4):
    r = np.random.default_rng(5); y, x = np.mgrid[0:n, 0:n] / n; yy = y * rows; u0 = x * cols; ro = np.floor(yy).astype(int) % rows; v = yy % 1; jit = r.uniform(-.06, .06, (rows, cols)); ci = np.floor(u0).astype(int) % cols
    v = (yy + r.uniform(-.07, .07, (rows, cols))[ro, ci]); ro = np.floor(v).astype(int) % rows; v = v % 1; u = u0 % 1 - .5 + jit[ro, ci] * .5; wd = .37 - .045 * v
    barrel = np.sqrt(np.clip(1 - (u / wd) ** 2, 0, 1)); on = np.abs(u) < wd; ch = -.35 + 1.2 * (np.abs(u) - .5) ** 2 * 0; h = np.where(on, .30 + .75 * barrel, -.25 - .3 * (1 - ((.5 - np.abs(u)) / .13).clip(0, 1) ** 2) * 0) + (1 - v) * .30
    nb, nc = band(n, 10, 60, 6), band(n, 60, 220, 7); h = h + .025 * nb + .02 * nc
    pal = np.array([(.44, .150, .062), (.52, .215, .095), (.36, .120, .060), (.56, .290, .150), (.40, .175, .095), (.48, .165, .070)]); idx = r.integers(0, len(pal), (2, rows, cols)); c = np.where(on[..., None], pal[idx[0][ro, ci]], pal[idx[1][ro, ci]] * .62)
    cav = h - blur(h, 6); ao = np.clip(1 + 1.0 * np.minimum(cav, 0), .25, 1) * (.72 + .28 * sm(.0, .10, v) ** .7) * (1 - .55 * sm(.93, 1., v)); c = c * ao[..., None] * (1 + .07 * nb + .06 * nc)[..., None]
    li = sm(1.2, 1.9, band(n, 5, 30, 8) + .5 * nb) * on; c = mix(c, (.42, .36, .22), li * .55); dk = sm(.9, 2.0, band(n, 2, 10, 9)); c = mix(c, c * .62, dk)
    return color_normal('t_roof', np.clip(c, .01, .95), blur(h, .8), 5.2 * n / 512)
def masonry(n=512, courses=8, seed=11, pal=((.50, .42, .31), (.42, .35, .27), (.56, .48, .37), (.38, .33, .28), (.47, .37, .26), (.52, .46, .39))):
    r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n] / n; w1, w2 = band(n, 3, 14, seed + 1), band(n, 3, 14, seed + 2); X = (x + .0045 * w1) % 1; Y = (y + .0045 * w2) % 1
    hs = r.uniform(.8, 1.35, courses); ed = np.concatenate([[0], np.cumsum(hs / hs.sum())]); D = np.full((n, n), -1.); C = np.zeros((n, n, 3)) + np.array([.40, .345, .27]); T = np.zeros((n, n)); pal = np.array(pal)
    for i in range(courses):
        k = r.integers(4, 7); ws = r.uniform(.7, 1.5, k); xe = np.concatenate([[0], np.cumsum(ws / ws.sum())]) + r.random()
        for j in range(k):
            cx, cy, hw, hh = (xe[j] + xe[j + 1]) / 2 % 1, (ed[i] + ed[i + 1]) / 2, (xe[j + 1] - xe[j]) / 2 - .006, (ed[i + 1] - ed[i]) / 2 - .006; dx = np.abs(X - cx); dx = np.minimum(dx, 1 - dx); dy = np.abs(Y - cy); dy = np.minimum(dy, 1 - dy); q = .016
            d = -(np.hypot(np.maximum(dx - hw + q, 0), np.maximum(dy - hh + q, 0)) + np.minimum(np.maximum(dx - hw + q, dy - hh + q), 0) - q); m = d > 0; D = np.maximum(D, d); C[m] = pal[r.integers(len(pal))] * r.uniform(.85, 1.15); T[m] = r.uniform(-.25, .25)
    e = sm(0, .013, D); b, c = band(n, 8, 50, seed + 3), band(n, 50, 220, seed + 4); h = e * (1.0 + T + .10 * b + .05 * c) + .06 * c; ao = .45 + .55 * sm(-.003, .010, D); C = C * (1 + .09 * b + .07 * c)[..., None] * ao[..., None]; C = mix(C, C * np.array([.75, .72, .60]), sm(.6, 2, band(n, 2, 8, seed + 5)))
    return color_normal(f't_stone{seed}', np.clip(C, .01, .95), blur(h, 1.1), 3.8 * n / 512)
def windows(n=256):
    """Атлас 2x2: 0,1 тёмные окна; 2,3 с тёплым светом."""
    A = np.zeros((n, n, 3)); k = n // 2; y, x = np.mgrid[0:k, 0:k] / k
    for c in range(4):
        lit = c > 1; r = np.random.default_rng(c + 3)
        base = np.dstack([.018 + .03 * y, .024 + .035 * y, .030 + .042 * y]) if not lit else np.dstack([1.0 * (.35 + .55 * np.exp(-((x - .55) ** 2 + (y - .68) ** 2) * 6)), .52 * (.30 + .60 * np.exp(-((x - .55) ** 2 + (y - .68) ** 2) * 7)), .17 * (.25 + .6 * np.exp(-((x - .55) ** 2 + (y - .68) ** 2) * 9))])
        w = .24 + .05 * np.sin(y * 3 + c) if c != 1 else .12 + .30 * y ** 2; fold = .72 + .28 * np.sin(x * (70 + 9 * c) + 2 * np.sin(y * 2)); m = (np.minimum(x, 1 - x) < w)[..., None]; cur = (np.array([.24, .215, .18]) if not lit else np.array([.78, .40, .14])) * fold[..., None]; base = np.where(m, cur, base)
        if c in (0, 2): base = np.where((y < .30)[..., None] & ((x > .42) & (x < .62))[..., None], base * .5, base)
        A[(c // 2) * k:(c // 2 + 1) * k, (c % 2) * k:(c % 2 + 1) * k] = base
    im = new_image('t_window', n, srgb=True); s = np.where(A <= .0031308, A * 12.92, 1.055 * np.maximum(A, 1e-6) ** (1 / 2.4) - .055); set_pixels(im, np.dstack([np.clip(s, 0, 1), np.ones((n, n, 1))])); save_img(im, 't_window'); return im
