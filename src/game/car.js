// Аркадная физика: отдельно курс кузова (yaw) и направление движения (dir). Их разность — угол сноса.
import { clamp, damp, lerp } from '../world/noise.js';
import { LIMIT } from '../world/track.js';
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

export class Car {
  constructor(track, tune = {}) {
    this.track = track;
    this.t = { grip: 1, top: 1, slide: 1, ...tune };
    this.reset(20);
  }
  reset(s = 20, v = 2.6) {
    const f = this.track.frame(s), p = this.track.pos(s, v, {});
    Object.assign(this, { s, v, x: p.x, z: p.z, y: f.y + f.bank * v, roadPitch: Math.atan(f.sl), bank: f.bank, yaw: f.h, dir: f.h, V: 24, st: 0, beta: 0, drift: false, driftT: 0, hold: 0, kick: 0, kickS: 0,
      yawRate: 0, ax: 0, ay: 0, roll: 0, pitch: 0, rollV: 0, pitchV: 0, wheel: 0, spin: 0, rpm: 0.4, gear: 3, hit: 0, hitSide: 0, scrape: 0, boost: 0, t0: 0, hand: false });
  }
  get slip() { return Math.abs(this.beta); }
  vmax() { return (35 + 9 * (1 - Math.exp(-this.s / 4500))) * this.t.top + this.boost * 6; }
  update(dt, inp) {
    const tr = this.track, f0 = tr.frame(this.s), k = f0.k, V0 = this.V;
    this.t0 += dt; this.hit = 0;
    const target = clamp(inp.steer, -1, 1);
    const rate = target === 0 ? 11 : Math.sign(target) !== Math.sign(this.st) && Math.abs(this.st) > 0.05 ? 14 : 7.5;
    this.st += clamp(target - this.st, -rate * dt, rate * dt);
    const st = this.st, hand = !!inp.hand; this.hand = hand;
    // --- вход в занос: ручник или долго выжатый до упора руль на скорости
    this.hold = Math.abs(st) > 0.92 && this.V > 22 ? this.hold + dt : 0;
    if (!this.drift && this.V > 14 && ((hand && Math.abs(st) > 0.12) || this.hold > 0.34)) {
      this.drift = true; this.driftT = 0; this.kick = hand ? 0.22 : 0.12; this.kickS = -Math.sign(st);
    }
    let yawR, dirR;
    if (this.drift) {
      this.driftT += dt;
      const b = this.beta, inc = -st * b > 0; // руль увеличивает угол
      const bm = hand ? 1.28 : 1.1;
      const lim = inc ? Math.max(0, 1 - (b / bm) ** 2) : 1.12;
      yawR = -st * (hand ? 1.75 : 1.55) * lim;
      if (this.kick > 0) { yawR += this.kickS * (hand ? 2.3 : 1.5); this.kick -= dt; }
      const G = (hand ? 0.72 : 1.12) * this.t.grip;
      dirR = G * Math.sin(b);
      if (st === 0 && !hand) yawR -= b * 0.35;
      const as = k * this.V * 0.3; yawR += as; dirR += as;
      if (Math.abs(b) < 0.1 && this.driftT > 0.35 && this.kick <= 0 && !(hand && Math.abs(st) > 0.1)) { this.drift = false; this.hold = 0; }
    } else {
      const cap = lerp(1.05, 0.6, clamp(this.V / 42)) * this.t.grip;
      yawR = -st * cap;
      dirR = this.beta * 9;
      const as = k * this.V * 0.42; yawR += as; dirR += as;
    }
    this.yawRate = damp(this.yawRate, yawR, this.drift ? 13 : 16, dt);
    this.yaw += this.yawRate * dt; this.dir += dirR * dt;
    this.beta = clamp(wrap(this.yaw - this.dir), -1.4, 1.4); this.yaw = this.dir + this.beta;
    // --- скорость
    const slip = Math.abs(Math.sin(this.beta));
    this.boost = Math.max(0, this.boost - dt);
    const vt = this.vmax() * (1 - 0.2 * slip * this.t.slide) * (hand ? 0.72 : 1);
    this.V += clamp((vt - this.V) * (vt > this.V ? 0.62 : 0.8), -10, 9) * dt;
    this.x += Math.sin(this.dir) * this.V * dt; this.z += Math.cos(this.dir) * this.V * dt;
    let p = tr.project(this.x, this.z, this.s + this.V * dt);
    this.s = p.s; this.v = p.v;
    // --- ограждение
    this.scrape = Math.max(0, this.scrape - dt * 4);
    if (Math.abs(this.v) > LIMIT) {
      const sg = Math.sign(this.v), rel = wrap(this.dir - p.h); // rel>0 = влево
      const vn = -Math.sin(rel) * sg * this.V, vt2 = Math.cos(rel) * this.V;
      const q = tr.pos(this.s, sg * (LIMIT - 0.01), this._q || (this._q = {})); this.x = q.x; this.z = q.z; this.v = sg * (LIMIT - 0.01);
      if (vn > 0) {
        const out = vn * 0.28 + 0.6;
        this.dir = p.h + Math.atan2(sg * out, Math.max(6, vt2));
        this.V = Math.max(9, vt2 * (1 - Math.min(0.42, vn * 0.022)));
        const yr = wrap(this.yaw - p.h); this.yaw = p.h + yr * (vn > 5 ? 0.25 : 0.7) + sg * 0.02;
        this.beta = clamp(wrap(this.yaw - this.dir), -1.4, 1.4);
        this.scrape = 1; this.hitSide = sg;
        if (vn > 3.2) { this.hit = vn; if (vn > 5.5) { this.drift = false; this.hold = 0; } this.yawRate *= 0.3; }
      }
    }
    // угол кузова в заносе не проходит сквозь ограду: мягко отжимаем
    const ra = wrap(this.yaw - p.h), wall = 7.05 - Math.abs(Math.sin(ra)) * 1.95 - Math.abs(Math.cos(ra)) * 0.78, ov = Math.abs(this.v) - Math.max(3.8, wall);
    if (ov > 0) { const v2 = this.v - Math.sign(this.v) * ov * Math.min(1, dt * 16), q = tr.pos(this.s, v2, this._q || (this._q = {})); this.x = q.x; this.z = q.z; this.v = v2; }
    this.y = p.y + p.bank * this.v;
    // --- для глаза: крен/тангаж на пружинах, колёса, обороты
    const ay = this.V * dirR, ax = (this.V - V0) / dt;
    this.ax = damp(this.ax, ax, 8, dt); this.ay = damp(this.ay, ay, 10, dt);
    this.rollV += ((-this.ay * 0.0042 - this.roll) * 120 - this.rollV * 11) * dt; this.roll += this.rollV * dt;
    this.pitchV += ((-this.ax * 0.0042 + p.sl * 0 - this.pitch) * 130 - this.pitchV * 11) * dt; this.pitch += this.pitchV * dt;
    this.roadPitch = damp(this.roadPitch || 0, Math.atan(p.sl), 14, dt); this.bank = damp(this.bank || 0, p.bank, 10, dt);
    this.wheel = damp(this.wheel, clamp(this.drift ? -this.beta * 0.95 - st * 0.22 : st * 0.34, -0.72, 0.72), 14, dt);
    this.spin += (this.V / 0.31) * dt;
    const g = this.V < 12 ? 2 : this.V < 22 ? 3 : this.V < 33 ? 4 : 5, lo = [0, 0, 4, 9, 17, 27][g], hi = [0, 0, 16, 27, 39, 52][g];
    this.gear = g; this.rpm = damp(this.rpm, clamp((this.V - lo) / (hi - lo)) * 0.72 + 0.22 + (this.drift ? 0.22 : 0), 7, dt);
  }
}
