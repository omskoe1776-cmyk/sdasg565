// Камера: пружинит за машиной, заглядывает в поворот, расширяет угол на скорости, вздрагивает от ударов.
import * as THREE from 'three';
import { clamp, damp, lerp, noise2 } from '../world/noise.js';
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
export class Chase {
  constructor(cam) { this.cam = cam; this.yaw = 0; this.dist = 5.4; this.h = 1.75; this.fov = 58; this.roll = 0; this.sh = 0; this.lat = 0; this.t = 0; this.l = new THREE.Vector3(); this.y = 0; this.tall = false; }
  kick(a) { this.sh = Math.min(1.4, this.sh + a); }
  update(car, track, dt, snap) {
    this.t += dt; const c = this.cam, A = (a, b, l) => (snap ? b : damp(a, b, l, dt)), f = track.frame(car.s, (this._f ||= {})), f2 = track.frame(car.s + 16 + car.V * 0.55, (this._g ||= {}));
    const want = car.dir + car.beta * 0.34 + clamp(wrap(f2.h - car.dir), -0.6, 0.6) * 0.2; this.yaw = snap ? want : this.yaw + wrap(want - this.yaw) * (1 - Math.exp(-(car.drift ? 5.2 : 7) * dt));
    const sp = clamp((car.V - 14) / 30); this.dist = A(this.dist, (this.tall ? 6.4 : 4.9) + sp * 0.9 + (car.slip > 0.2 ? 0.35 : 0), 3); this.h = A(this.h, (this.tall ? 2.35 : 1.46) + sp * 0.12, 3); this.y = snap ? car.y : damp(this.y, car.y, 11, dt);
    this.fov = A(this.fov, (this.tall ? 72 : 56) + sp * 13 + (car.drift ? 3 : 0), 3.2); this.roll = A(this.roll, clamp(-car.beta * 0.055 - f.k * 1.1, -0.07, 0.07), 4); this.sh = Math.max(0, this.sh - dt * 2.6); this.lat = A(this.lat, clamp(car.beta, -0.8, 0.8) * 0.75, 3.5);
    const s = Math.sin(this.yaw), k = Math.cos(this.yaw), gy = Math.tan(clamp(car.roadPitch, -0.2, 0.2)) * this.dist * 0.75;
    let x = car.x - s * this.dist - k * this.lat, z = car.z - k * this.dist + s * this.lat, y = this.y + this.h - gy;
    const p = track.project(x, z, car.s - this.dist), lim = track.inTunnel(p.s) ? 6.6 : 7.6; if (Math.abs(p.v) > lim) { const q = track.pos(p.s, Math.sign(p.v) * lim, (this._q ||= {})); x = q.x; z = q.z; }
    y = Math.max(y, track.roadY(p.s) + 1.05); const n = (o) => noise2(this.t * 13, o) * (this.sh * 0.16) + noise2(this.t * 21, o + 5) * 0.011 * sp * sp;
    c.position.set(x + n(1), y + n(2), z + n(3)); this.l.set(car.x + s * 7 , this.y + 1.02 + gy * 1.1, car.z + k * 7 ); c.up.set(0, 1, 0); c.lookAt(this.l); c.rotateZ(this.roll + n(4) * 0.25);
    if (Math.abs(c.fov - this.fov) > 0.02) { c.fov = this.fov; c.updateProjectionMatrix(); } c.updateMatrixWorld();
  }
  // меню: медленный облёт припаркованной машины
  orbit(car, t, tall, yawOff = 0) {
    const c = this.cam, a = car.yaw + 2.42 + Math.sin(t * 0.09) * 0.34 + yawOff, d = tall ? 9.6 : 6.3; c.position.set(car.x + Math.sin(a) * d, car.y + 1.02 + 0.16 * Math.sin(t * 0.13), car.z + Math.cos(a) * d); c.up.set(0, 1, 0);
    const side = tall ? -0.25 : -1.3; this.l.set(car.x + Math.cos(a) * side, car.y + (tall ? 0.1 : 0.92), car.z - Math.sin(a) * side); c.lookAt(this.l); c.fov = tall ? 56 : 42; c.updateProjectionMatrix(); c.updateMatrixWorld();
  }
}
