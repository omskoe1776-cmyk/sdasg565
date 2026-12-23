// Сцена целиком: рендер, мир, модели, машина игрока, трафик, эффекты.
import * as THREE from 'three';
import { World, loadTextures } from './world/world.js';
import { Models } from './world/models.js';
import { Props } from './world/props.js';
import { U } from './render/shared.js';
import { Post } from './render/post.js';
import { Vehicle, TrafficView, PAINTS } from './game/vehicles.js';
import { Fx } from './fx/fx.js';
import { Chase } from './game/camera.js';
import { lerp, smooth, damp } from './world/noise.js';
export const Q = {
  low: { msaa: 2, ao: 0, rays: 0, mb: 0, cloud: 1024, shadow: 1024, shadowFar: 90, ahead: 9, px: 1.3, lod: 0.55, dens: 0.3 },
  medium: { msaa: 2, ao: 1, rays: 1, mb: 1, cloud: 2048, shadow: 1536, shadowFar: 120, ahead: 12, px: 1, lod: 0.8, dens: 0.7 },
  high: { msaa: 4, ao: 1, rays: 1, mb: 1, cloud: 3072, shadow: 2048, shadowFar: 160, ahead: 15, px: 1.5, lod: 1, dens: 1 },
};
// рисунок фар: два мягких пятна, вниз и в стороны спадает плавно, сверху — светотеневая граница
function beam() {
  const n = 128, d = new Uint8Array(n * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const u = (x + 0.5) / n * 2 - 1, v = (y + 0.5) / n * 2 - 1, g = (cx, cy, sx, sy) => Math.exp(-(((u - cx) / sx) ** 2) - ((v - cy) / sy) ** 2);
    const up = v > 0.02 ? Math.exp(-(((v - 0.02) / 0.13) ** 2)) : 1, rim = Math.max(0, 1 - (u * u + v * v)) ** 0.5; let k = (0.62 * g(-0.09, 0, 0.17, 0.11) + 0.62 * g(0.09, 0, 0.17, 0.11) + 0.16 * g(0, -0.1, 0.5, 0.26)) * (0.25 + 0.75 * up) * rim;
    const i = (y * n + x) * 4; d[i] = d[i + 1] = d[i + 2] = Math.min(255, k * 255); d[i + 3] = 255; }
  const t = new THREE.DataTexture(d, n, n); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
export class Stage {
  constructor(canvas, qn) {
    this.qn = qn; this.q = { ...Q[qn] }; const r = (this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' }));
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false; r.toneMapping = THREE.NoToneMapping; this.cam = new THREE.PerspectiveCamera(58, 1, 0.25, 12000); this.chase = new Chase(this.cam); this.inv = new THREE.Matrix4(); this.scale = 1; this.fade = 1; this.kEnv = 1;
  }
  async load(track, onp) {
    const r = this.r, q = this.q; let a = 0, b = 0; const t = loadTextures(Math.min(8, r.capabilities.getMaxAnisotropy())).then((x) => ((a = 1), onp?.(0.5 * a + 0.5 * b), x)); this.models = new Models(); await this.models.load((k) => { b = k; onp?.(0.5 * a + 0.5 * b); }); this.tex = await t;
    this.world = new World(r, track, this.tex, q); this.scene = this.world.scene; this.post = new Post(r, q); this.props = new Props(this.scene, track, this.models, q, r); this.world.listeners.push(this.props); this.world.prep = (c) => this.props.prepare(c); this.fx = new Fx(r, this.scene); this.tv = new TrafficView(this.scene, this.models);
    this.head = new THREE.SpotLight(0xffe2b8, 0, 110, 0.8, 1, 0.9); this.head.map = beam(); this.headT = new THREE.Object3D(); this.head.target = this.headT; this.tl = new THREE.PointLight(0xffa050, 0, 20, 1.6); this.scene.add(this.head, this.headT, this.tl); this.setCar('car_coupe', 0); this.resize();
  }
  cars() { return this.models.names(/^car_/); }
  setCar(name, paint) {
    if (!this.models.has(name)) name = this.cars()[0]; const v = ((this.garage ||= {})[name] ||= new Vehicle(this.models, name, 0xffffff, true)); if (this.hero !== v) { if (this.hero) this.scene.remove(this.hero.root); this.hero = v; this.scene.add(v.root); this.envT = null; } v.color(PAINTS[paint][2]);
  }
  setTrack(t) { this.track = t; this.props.setTrack(t); this.world.setTrack(t); this.tv.clear(); this.fx.clear(); }
  setQuality(n) { if (n === this.qn) return; this.qn = n; const o = Q[n], q = this.q; Object.assign(q, o); const s = this.world.sun.shadow; s.mapSize.set(o.shadow, o.shadow); s.camera.far = o.shadowFar; s.map?.dispose(); s.map = null; this.world.ahead = o.ahead; this.world.sky.clouds(o.cloud); const old = this.post; this.post = new Post(this.r, q); old.dispose?.(); this.resize(); }
  resize() { const w = innerWidth, h = innerHeight, p = Math.min(devicePixelRatio, this.q.px) * this.scale; this.r.setPixelRatio(p); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.chase.tall = this.tall = w < h * 0.85; this.cam.updateProjectionMatrix(); this.post.size(Math.max(2, Math.floor(w * p)), Math.max(2, Math.floor(h * p))); }
  place(car, run) { this.hero.pose(car.x, car.y, car.z, car.yaw, car.roadPitch, -car.bank * Math.cos(car.beta), car.spin, -car.wheel); this.hero.tilt.rotation.set(car.pitch, 0, car.roll); this.hero.root.updateMatrixWorld(true); }
  render(run, sun, dt, force) {
    const car = run.car, T = run.track, U_ = U, cam = this.cam; this.track = T; U.uTime.value += dt; this.place(car, run);
    const L = this.world.update(dt, sun, car.s, cam, force), tun = T.sectionAt(car.s), inT = tun.type === 'tunnel' ? smooth(-2, 22, Math.min(car.s - tun.s0, tun.s1 - car.s)) : 0, dark = Math.max(L.night, inT);
    this.kEnv = lerp(1.5, 0.05, inT); const env = this.scene.environment; if (this.envT !== env || Math.abs(this.kE - this.kEnv) > 0.01) { this.hero.env(env, this.kEnv); this.envT = env; this.kE = this.kEnv; }
    this.hero.lod(this.live && this.q.lod < 0.7 ? 1 : 0); const on = smooth(0.12, 0.5, dark); this.hero.lights(Math.max(0.05, on) / Math.max(0.35, L.expo), car.hand || car.V < car.vmax() * 0.6 ? 1 : 0, Math.max(0.35, on));
    // свет фар и ламп: в единицах сцены, поэтому делим на экспозицию
    const sf = Math.sin(car.yaw), cf = Math.cos(car.yaw); this.head.intensity = on * 640 / L.expo; this.head.position.set(car.x + sf * 1.7, car.y + 1.15, car.z + cf * 1.7); this.headT.position.set(car.x + sf * 24, car.y + 0.45 + Math.tan(car.roadPitch) * 24, car.z + cf * 24); this.headT.updateMatrixWorld(); this.head.updateMatrixWorld();
    if (inT > 0) { const s = tun.s0 + (Math.floor((car.s - tun.s0) / 16) + 0.5) * 16, p = T.pos(s, 0, {}); this.tl.position.set(p.x, T.roadY(s) + 5.8, p.z); this.tl.intensity = inT * 90 * Math.exp(-((s - car.s) ** 2) / 30); this.tl.updateMatrixWorld(); } else this.tl.intensity = 0; U.uTun.value.z = 0.75 / L.expo;
    const Bl = U.uBlob.value; let nb = 0; Bl[nb++].set(car.x, car.z, Math.sin(car.yaw) * 2.05, Math.cos(car.yaw) * 2.05); const pools = []; this.tv.update(run, env, this.kEnv, dark, pools); for (const v of this.tv.act.values()) if (nb < 6) { const p = v.root.position, y = v.root.rotation.y, l = this.models.size(v.name)[2] / 2; Bl[nb++].set(p.x, p.z, Math.sin(y) * l, Math.cos(y) * l); } while (nb < 6) Bl[nb++].set(0, 0, 0, 0); const Pl = U.uPool.value; let n = 0, q = {}; for (const [s, v, d, k] of pools) { T.pos(s + d * 9, v, q); Pl[n++].set(q.x, q.z, 8, 0.35 * k / L.expo); } for (const l of this.props.nearLamps(car.s)) if (n < 8) Pl[n++].set(l.x, l.z, 8.5, 0.55 * L.night / L.expo); while (n < 8) Pl[n++].w = 0; this.props.night(L.night / L.expo);
    this.props.beacon(L.night * 0.22 / L.expo, U.uTime.value, car.s); this.props.gulls(1 - L.night, U.uTime.value, car.s); this.props.update(car.s, cam); this.fx.update(dt, cam, L.expo, on * 0.3 / L.expo); this.r.info.reset(); this.L = L;
    this.post.render(this.scene, cam, L, U.uSun.value, this.inv.copy(this.hero.root.matrixWorld).invert(), dt, U.uTime.value, inT);
  }
}
