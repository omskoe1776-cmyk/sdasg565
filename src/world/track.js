// Дорога и рельеф как чистая математика: ось дороги по длине s, поперечная координата v (вправо = к морю).
// Мир: Y вверх, генеральное направление +Z, море в сторону −X. Уровень моря y = 0.
import { rng, noise2, fbm, ridged, clamp, lerp, smooth } from './noise.js';

export const DS = 2, CHUNK = 64;
export const ROAD = 5.6;      // полуширина асфальта
export const SHOULDER = 7.3;  // край обочины
export const LIMIT = 6.75;    // центр машины не может уйти дальше
const EDGE = 7.7, HMAX = 1.08;

// d0 — полка до обрыва, w — ширина склона к морю, cut — высота врезки, cw — её ширина, sl — уклон горы, amp — рельеф
const B = {
  cliffs:     { d0: 3.5, w: 15, cut: 9,   cw: 5, sl: 0.62, amp: 26, rock: 1,   R: [44, 95],  A: [0.6, 1.5], st: [8, 40], len: [9, 11] },
  village:    { d0: 30,  w: 60, cut: 1.6, cw: 5, sl: 0.24, amp: 9,  rock: 0.1, R: [60, 130], A: [0.4, 1.0], st: [15, 50], len: [7, 8] },
  viaduct:    { d0: 6,   w: 30, cut: 5,   cw: 8, sl: 0.5,  amp: 20, rock: 0.7, R: [190, 260], A: [0.35, 0.7], st: [30, 60], len: [4, 5] },
  pines:      { d0: 12,  w: 48, cut: 2.4, cw: 7, sl: 0.3,  amp: 12, rock: 0.3, R: [42, 85],  A: [0.6, 1.6], st: [6, 28], len: [9, 11] },
  tunnel:     { d0: 5,   w: 20, cut: 11,  cw: 6, sl: 0.7,  amp: 26, rock: 1,   R: [130, 200], A: [0.35, 0.7], st: [15, 30], len: [4, 5] },
  lighthouse: { d0: 34,  w: 26, cut: 3.5, cw: 6, sl: 0.4,  amp: 14, rock: 0.6, R: [50, 100], A: [0.6, 1.4], st: [10, 40], len: [7, 8] },
};
export const BIOMES = ['cliffs', 'village', 'viaduct', 'pines', 'tunnel', 'lighthouse'];
const KEYS = ['d0', 'w', 'cut', 'cw', 'sl', 'amp', 'rock'];

export class Track {
  constructor(seed = 7) {
    this.seed = seed; this.r = rng(seed);
    this.x = [0]; this.y = [0]; this.z = [0]; this.h = [0]; this.k = [0];
    this.turn = { L: 130, p: 0, k: 0, e: 1 }; this.isTurn = false; this.lastSign = 1;
    this.sections = []; this.cycle = 0;
    this._f = { x: 0, y: 0, z: 0, h: 0, k: 0, bank: 0, sl: 0 };
    this.extend(1500);
  }
  extend(s) {
    while (this.sections.length === 0 || this.sections.at(-1).s1 < s + 600) this._section();
    while ((this.x.length - 1) * DS < s) this._step();
  }
  get length() { return (this.x.length - 1) * DS; }
  _section() {
    const i = this.sections.length, type = BIOMES[i % 6], b = B[type];
    const s0 = i ? this.sections[i - 1].s1 : 0, r = rng(this.seed * 131 + i * 7919);
    const s1 = s0 + CHUNK * Math.round(lerp(b.len[0], b.len[1], r()));
    this.sections.push({ i, type, s0, s1, b, pads: null, seed: this.seed * 977 + i * 31 });
  }
  sectionAt(s) {
    let lo = 0, hi = this.sections.length - 1;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (this.sections[m].s0 <= s) lo = m; else hi = m - 1; }
    return this.sections[lo];
  }
  _nextTurn(s, h) {
    const b = this.sectionAt(s + 20).b, r = this.r;
    this.isTurn = !this.isTurn;
    if (!this.isTurn) return { L: lerp(b.st[0], b.st[1], r() * r()), p: 0, k: 0, e: 1 };
    const hard = clamp(s / 5000);
    let sign = r() < 0.78 ? -this.lastSign : this.lastSign;
    if (Math.abs(h) > 0.55) sign = -Math.sign(h);
    const room = HMAX - sign * h;
    let ang = Math.min(lerp(b.A[0], b.A[1], r()), room);
    if (ang < 0.25) { sign = -sign; ang = lerp(b.A[0], b.A[1], r()); }
    this.lastSign = sign;
    let R = lerp(b.R[0], b.R[1], Math.pow(r(), 1 + hard));
    if (s < 420) R = Math.max(R, 85);
    const e = Math.min(24, (ang * R) * 0.45);
    return { L: ang * R + e, p: 0, k: sign / R, e };
  }
  _step() {
    const n = this.x.length - 1, s = n * DS;
    const t = this.turn;
    t.p += DS;
    const w = t.k ? smooth(0, t.e, t.p) * smooth(0, t.e, t.L - t.p) : 0;
    const k = t.k * w, h = this.h[n] + k * DS, hm = (h + this.h[n]) / 2;
    this.k.push(k); this.h.push(h);
    this.x.push(this.x[n] + Math.sin(hm) * DS); this.z.push(this.z[n] + Math.cos(hm) * DS);
    if (t.p >= t.L) this.turn = this._nextTurn(s, h);
  }
  // высота дороги — отдельная гладкая функция s
  roadY(s) { const o = this.seed * 3.7; return Math.max(11, 25 + 13 * noise2(s / 330 + 0.31, o) + 4.5 * noise2(s / 130, o + 9)); }
  frame(s, o = this._f) {
    if (s + 4 > this.length) this.extend(s + 400);
    const q = Math.max(0, s) / DS, i = Math.floor(q), f = q - i;
    o.x = lerp(this.x[i], this.x[i + 1], f); o.z = lerp(this.z[i], this.z[i + 1], f);
    o.h = lerp(this.h[i], this.h[i + 1], f); o.k = lerp(this.k[i], this.k[i + 1], f);
    if (s < 0) { o.x += Math.sin(o.h) * s; o.z += Math.cos(o.h) * s; }
    o.y = this.roadY(s); o.sl = (this.roadY(s + 1) - this.roadY(s - 1)) / 2;
    o.bank = clamp(o.k * 3.4, -0.07, 0.07); // + = правая сторона выше
    return o;
  }
  // плановая позиция точки (s,v): у дороги вдоль нормали, дальше лучи разворачиваются в ±X и поэтому не пересекаются
  pos(s, v, o = {}) {
    const f = this.frame(s, this._fp || (this._fp = {})), a = Math.abs(v), sg = v < 0 ? -1 : 1;
    const nx = -Math.cos(f.h), nz = Math.sin(f.h), a0 = Math.min(a, 9);
    let x = f.x + nx * sg * a0, z = f.z + nz * sg * a0;
    if (a > 9) {
      // ∫ mix(n, X, t), t линейно растёт 0..1 на участке 9..47
      const u = Math.min(a, 47) - 9, m = (u * u) / 76, rest = Math.max(0, a - 47);
      x += sg * (nx * (u - m) - m - rest); z += sg * nz * (u - m);
    }
    o.x = x; o.z = z; return o;
  }
  params(s) {
    const c = this.sectionAt(s), i = c.i, o = this._p || (this._p = {});
    let n = c, t = 0;
    if (s < c.s0 + 40 && i > 0) { n = this.sections[i - 1]; t = 0.5 - 0.5 * smooth(0, 40, s - c.s0); }
    else if (s > c.s1 - 40) { n = this.sections[i + 1] || c; t = 0.5 - 0.5 * smooth(0, 40, c.s1 - s); }
    for (const k of KEYS) o[k] = lerp(c.b[k], n.b[k], t);
    o.sec = c;
    const j = noise2(s / 70, this.seed + 4.4), j2 = noise2(s / 45, this.seed + 14.4);
    o.d0 *= 1 + 0.6 * j; o.w *= 1 + 0.35 * j2; o.cut *= Math.max(0.12, 1 + 0.85 * noise2(s / 55, this.seed + 24.4));
    o.valley = c.type === 'viaduct' ? smooth(6, 44, s - c.s0) * smooth(6, 44, c.s1 - s) : 0;
    o.cover = c.type === 'tunnel' ? Math.min(s - c.s0, c.s1 - s) : -1;
    return o;
  }
  // высота земли; covered=false на торце тоннеля даёт открытый профиль
  ground(s, v, x, z, covered = true) {
    const p = this.params(s), ry = this.roadY(s), a = Math.abs(v);
    if (x === undefined) { const q = this.pos(s, v, this._q || (this._q = {})); x = q.x; z = q.z; }
    const bank = this.frame(s).bank, edgeY = ry + bank * clamp(v, -EDGE, EDGE) * 1 - 0.09;
    let y;
    if (a <= EDGE) y = edgeY - 0.05 * smooth(ROAD, EDGE, a);
    else if (v > 0) {
      const t = v - EDGE, D = clamp((t - p.d0) / p.w), f0 = D * D * (3 - 2 * D), f = lerp(f0, 1 - Math.pow(1 - D, 2.6), 0.45 * p.rock);
      const beyond = t - p.d0 - p.w, bed = Math.max(-22, -1.6 - 0.09 * Math.max(0, beyond) - 0.0006 * beyond * Math.max(0, beyond)) + 2.4 * fbm(x / 23, z / 23, 2) * smooth(-30, 10, beyond);
      y = lerp(edgeY - 0.12 * Math.min(t, 6) * (1 - p.rock * 0.4), bed, f);
      const mid = 4 * f * (1 - f);
      y += mid * (p.rock * (7 * (ridged(x / 19, z / 19 + y * 0.03, 3) - 0.55)) + (1 - p.rock) * 3 * fbm(x / 26, z / 26, 3));
      y += smooth(0.5, 8, t) * (1 - f) * (0.9 * fbm(x / 13, z / 13, 3));
    } else {
      const t = -v - EDGE, ditch = -0.3 * smooth(0, 0.7, t) * smooth(2.2, 1.2, t);
      const ct = clamp((t - 1.3) / p.cw), c = lerp(ct * ct * (3 - 2 * ct), 1 - (1 - ct) * (1 - ct), 0.5) * p.cut;
      const u = Math.max(0, t - 1.3 - p.cw * 0.7), uc = 135 + 75 * noise2(s / 190, this.seed + 34.4), tt = u / uc, far = uc * 1.12 * tt / (1 + tt * tt);
      y = edgeY + ditch + c + far * p.sl + smooth(2, 90, t) * p.amp * (fbm(x / 95, z / 95, 4) * 1.6 + 0.35 * (ridged(x / 160, z / 160, 3) - 0.4) * smooth(40, 200, t) * 4);
      y += smooth(260, 760, t) * (15 + 330 * Math.max(0, ridged(x / 780 + 3, z / 780, 5) - 0.36)); // дальние вершины
      y += smooth(1.6, 5, t) * (p.rock * 2.6 * (ridged(x / 8.5, z / 8.5 + y * 0.05, 3) - 0.5) + 0.8 * fbm(x / 11, z / 11, 3)) * lerp(1, 0.55, smooth(10, 60, t));
    }
    if (v < -20 && y < 8) y = 5 + 3 * Math.exp((y - 8) / 3); // суша не уходит под море
    if (p.valley > 0) {
      const fl = -3.5 + Math.max(0, -v - 46) * 0.55 + 3 * fbm(x / 21, z / 21, 3) + Math.max(0, v - 60) * -0.05;
      const side = v < 0 ? smooth(230, 60, a) : 1;
      y = lerp(y, Math.min(fl, y), p.valley * side);
    }
    if (p.cover >= 0 && covered) {
      const c = p.cover, up = smooth(0, 46, c);
      const top = ry + 9.4 + up * (13 + 9 * fbm(x / 40, z / 40, 3)) + up * clamp(-v, 0, 40) * 0.5 + 1.2 * fbm(x / 9, z / 9, 2) * smooth(0, 8, c);
      const D = smooth(10, 14 + 26 + 10 * noise2(s / 30, 3.3), v), cov = lerp(top, Math.min(y, top), D);
      const g = Math.max(smooth(15.5, 11.5, a), up);
      y = lerp(y, Math.max(cov, y), g);
    }
    const pads = p.sec.pads, y0 = y, pk = smooth(EDGE + 0.4, EDGE + 3.2, a); // площадки домов не заходят на полотно
    if (pads && pk > 0) for (let i = 0; i < pads.length; i++) {
      const q = pads[i], ds = Math.max(0, Math.abs(s - q.s) - q.hs), dv = Math.max(0, Math.abs(v - q.v) - q.hv);
      const d = Math.hypot(ds, dv); if (d < q.f) y = lerp(q.y, y, smooth(0, q.f, d));
    }
    return lerp(y0, y, pk);
  }
  yard(s, v) { const P = this.sectionAt(s).pads; let k = 0; if (P) for (const q of P) { const d = Math.hypot(Math.max(0, Math.abs(s - q.s) - q.hs), Math.max(0, Math.abs(v - q.v) - q.hv)); if (d < 5) k = Math.max(k, 1 - smooth(1.2, 5, d)); } return k; }
  addPad(sec, s, v, hs, hv, f = 5, dy = 0) {
    const y = this.ground(s, v) + dy; (sec.pads || (sec.pads = [])).push({ s, v, hs, hv, f, y }); return y;
  }
  inTunnel(s) { const c = this.sectionAt(s); return c.type === 'tunnel' && s > c.s0 && s < c.s1; }
  // s ближайшей точки оси для позиции (x,z), начиная с прежнего s
  project(x, z, s) {
    const f = this._fj || (this._fj = {});
    for (let i = 0; i < 4; i++) {
      this.frame(s, f);
      const dx = x - f.x, dz = z - f.z, al = dx * Math.sin(f.h) + dz * Math.cos(f.h), lat = -dx * Math.cos(f.h) + dz * Math.sin(f.h);
      const den = clamp(1 + lat * f.k, 0.3, 3); // вправо при k>0 (поворот влево) — внешний радиус
      s += al / den; f.v = lat;
      if (Math.abs(al) < 0.002) break;
    }
    this.frame(s, f); f.v = -(x - f.x) * Math.cos(f.h) + (z - f.z) * Math.sin(f.h); f.s = s;
    return f;
  }
}
