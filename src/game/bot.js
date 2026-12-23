// Автопилот: проверка проходимости и баланса, демо в меню, съёмка кадров.
import { clamp, rng } from '../world/noise.js';
export class Bot {
  constructor(skill = 1, seed = 1) { this.k = skill; this.r = rng(seed * 91 + 5); this.n = 0; this.nT = 0; this.lag = []; this.want = 0; }
  step(dt, car, run) {
    const tr = car.track, V = car.V, fr = {}, look = (d) => tr.frame(car.s + d, fr).k;
    let k = 0; for (let i = 0; i < 5; i++) k += look(4 + i * V * 0.14); k /= 5;
    let kFar = 0; for (let i = 0; i < 4; i++) { const q = look(V * (0.5 + i * 0.25)); if (Math.abs(q) > Math.abs(kFar)) kFar = q; }
    let tv = clamp(-k * -1 * 0 + -Math.sign(kFar) * Math.min(3.2, Math.abs(kFar) * 190), -3.4, 3.4) || 1.5; // к внутренней стороне
    if (run) for (const t of run.traffic.list) {
      const ds = t.s - car.s, close = V - t.dirS * t.V;
      if (!t.dead ? ds > -4 && ds < close * 1.9 + 8 : ds > -3 && ds < 30) {
        const need = 2.75 + (1.4 - this.k * 0.7) * 0.5; if (Math.abs(tv - t.v) < need) tv = t.v + (t.v < 0 ? need : -need) ;
      }
    }
    this.nT -= dt; if (this.nT <= 0) { this.nT = 0.5 + this.r(); this.n = (this.r() - 0.5) * 2 * (1 - this.k); }
    tv += this.n * 5;
    const f = tr.frame(car.s, fr), rel = Math.atan2(Math.sin(car.dir - f.h), Math.cos(car.dir - f.h)); // + влево
    const ev = tv - car.v; // + надо вправо
    const wantDir = clamp(-ev * 0.075, -0.3, 0.3);
    const need = k * V + (wantDir - rel) * 2.6; // требуемая скорость поворота траектории, + влево
    let steer, hand = false;
    if (!car.drift) {
      steer = clamp(-(need - f.k * V * 0.42) / 0.68, -1, 1);
      if (Math.abs(kFar) * V > 0.42 && Math.abs(need) > 0.3 && this.k > 0.3) { hand = true; steer = -Math.sign(need); }
    } else {
      const bw = clamp((need - f.k * V * 0.3) / 1.12, -0.86, 0.86);
      steer = clamp(-(Math.asin(bw) - car.beta) * 3.4 - need * 0.55 , -1, 1);
      if (car.driftT < 0.2) hand = true;
    }
    this.lag.push([steer, hand]); const d = Math.round((0.02 + (1 - this.k) * 0.16) / dt);
    while (this.lag.length > d + 1) this.lag.shift();
    return { steer: this.lag[0][0], hand: this.lag[0][1] };
  }
}
