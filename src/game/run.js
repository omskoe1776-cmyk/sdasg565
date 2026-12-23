// Правила заезда: солнце, связки, трафик. Чистая логика, её же гоняет бот.
import { rng, clamp } from '../world/noise.js';
import { CHUNK } from '../world/track.js';

const TYPES = [['traffic_hatch', 4.0, 1.7, 1], ['traffic_van', 4.9, 1.95, 0.6], ['traffic_trike', 3.2, 1.45, 0.45], ['traffic_bus', 9.2, 2.45, 0.28]];
export class Traffic {
  constructor(track, seed) { this.track = track; this.r = rng(seed * 17 + 3); this.list = []; this.next = 260; this.id = 0; }
  update(dt, s) {
    this.track.extend(s + 900);
    while (this.next < s + 520) {
      const r = this.r, on = r() < 0.66, w = r() * 2.33; let a = 0, i = 0;
      for (; i < 3; i++) { a += TYPES[i][3]; if (w < a) break; }
      const [type, len, wid] = TYPES[i];
      this.list.push({ id: this.id++, type, len, wid, s: this.next, v: on ? -2.8 : 2.9, dirS: on ? -1 : 1, V: on ? 13 + r() * 6 : 12 + r() * 5, near: false, dead: 0, spin: 0, ci: r(), off: 0, offV: 0, yaw: 0, yawV: 0 });
      this.next += (95 + 150 * r()) * (1 - 0.45 * clamp(s / 6000));
    }
    for (const c of this.list) {
      if (c.dead) { c.dead += dt; c.V *= Math.exp(-1.8 * dt); c.off += c.offV * dt; c.offV *= Math.exp(-3 * dt); c.yaw += c.yawV * dt; c.yawV *= Math.exp(-2.5 * dt); c.v = clamp(c.v + c.offV * dt, -6.2, 6.2); }
      c.s += c.dirS * c.V * dt; c.spin += c.V / 0.32 * dt;
    }
    for (let i = this.list.length - 1; i >= 0; i--) if (this.list[i].s < s - 60 || this.list[i].s > s + 700) this.list.splice(i, 1);
  }
}

export class Run {
  constructor(track, car, seed = 1) {
    this.track = track; this.car = car; this.traffic = new Traffic(track, seed);
    Object.assign(this, { time: 0, sun: 1, score: 0, chain: 0, mult: 1, chainT: 0, best: 0, bestDrift: 0, near: 0, over: false, events: [], driftSeg: 0, lastDir: 0, s0: car.s, inv: 0, drift: 0, nearT: 0 });
  }
  get dist() { return Math.max(0, this.car.s - this.s0); }
  emit(type, d) { this.events.push({ type, ...d }); }
  bump() { this.mult = Math.min(8, this.mult + 1); }
  bank() {
    if (this.chain < 60) { this.chain = 0; this.mult = 1; return; }
    const pts = Math.round(this.chain * this.mult), gain = 0.27 * (1 - Math.exp(-pts / 2000));
    this.score += pts; this.sun = Math.min(1, this.sun + gain); this.best = Math.max(this.best, pts);
    this.emit('bank', { pts, gain, mult: this.mult }); this.chain = 0; this.mult = 1; this.driftSeg = 0;
  }
  fail(why, dmg) {
    if (this.chain > 60) this.emit('lost', { pts: Math.round(this.chain * this.mult) });
    this.chain = 0; this.mult = 1; this.driftSeg = 0; this.sun = Math.max(0, this.sun - dmg); this.emit(why, { dmg });
  }
  update(dt, inp) {
    if (this.over) return;
    const c = this.car; this.time += dt; this.inv = Math.max(0, this.inv - dt);
    c.update(dt, inp); this.traffic.update(dt, c.s);
    const drifting = c.drift && c.slip > 0.17 && c.V > 12;
    // солнце садится всё быстрее; пока держишь занос, оно почти стоит
    const rate = (1 / 84) * (1 + this.time / 150);
    this.sun -= rate * (drifting ? 0.35 : 1) * dt;
    if (drifting) {
      const d = Math.sign(c.beta);
      if (d !== this.lastDir || this.driftSeg === 0) { if (this.chain > 120) { this.bump(); this.emit('link', { mult: this.mult }); } this.lastDir = d; this.driftSeg = 0; }
      const p = (c.slip * 57.3) * c.V * dt * 0.42; this.chain += p; this.driftSeg += p; this.drift += dt; this.bestDrift = Math.max(this.bestDrift, c.slip);
      this.chainT = 1.5;
    } else if (this.chain > 0) { this.chainT -= dt; if (this.chainT <= 0) this.bank(); }
    if (c.hit) { if (c.hit > 5.5) this.fail('crash', 0.035 + Math.min(0.04, c.hit * 0.004)); else if (this.chain) this.fail('tap', 0.02); }
    for (const t of this.traffic.list) {
      const ds = Math.abs(t.s - c.s), dv = Math.abs(t.v - c.v);
      if (ds > 14) continue;
      const hl = (t.len + 4.1) / 2 - 0.25, hw = (t.wid + 1.72) / 2 + 0.55 * Math.abs(Math.sin(c.beta)) - 0.18;
      if (!t.dead && ds < hl && dv < hw && this.inv <= 0) {
        const rel = Math.abs(c.V - t.dirS * t.V), head = t.dirS < 0;
        const side = Math.sign(c.v - t.v) || 1;
        t.dead = 0.01; t.offV = -side * rel * 0.14; t.yawV = side * rel * 0.05 * (this.traffic.r() < 0.5 ? 1 : 1.5); t.V = head ? t.V * 0.2 : t.V + rel * 0.5; if (head) t.dirS = 1;
        c.V = Math.max(8, c.V * (head ? 0.42 : 0.62)); c.dir += -side * 0.12; c.drift = false; c.yaw = c.dir; c.beta = 0;
        this.inv = 1.2; this.fail(head ? 'headon' : 'rear', head ? 0.13 : 0.07); this.emit('impact', { rel });
      } else if (!t.near && !t.dead && ds < hl && dv < hw + 1.25) { t.near = true; t.nearD = dv - hw; }
      else if (t.near === true && !t.dead && ds > hl) {
        t.near = 2; this.near++; this.chain += 130; this.chainT = Math.max(this.chainT, 1.5); this.bump(); this.sun = Math.min(1, this.sun + 0.012);
        this.emit('near', { side: Math.sign(t.v - c.v), mult: this.mult });
      }
    }
    if (this.sun <= 0) { this.sun = 0; if (this.chain > 60) this.bank(); if (this.sun <= 0.001) { this.sun = 0; this.over = true; this.emit('over', {}); } }
  }
}
