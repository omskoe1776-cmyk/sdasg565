import * as THREE from 'three';
import { Track } from './world/track.js';
import { World, loadTextures } from './world/world.js';
import { U } from './render/shared.js';
import { Post } from './render/post.js';
import { Car } from './game/car.js';
import { Run } from './game/run.js';
import { Bot } from './game/bot.js';
import { damp, clamp } from './world/noise.js';

const Q = { low: { msaa: 0, ao: 0, rays: 0, mb: 0, cloud: 1024, shadow: 1024, shadowFar: 90, ahead: 9, px: 0.85 }, medium: { msaa: 2, ao: 1, rays: 1, mb: 1, cloud: 2048, shadow: 1536, shadowFar: 130, ahead: 12, px: 1 }, high: { msaa: 4, ao: 1, rays: 1, mb: 1, cloud: 3072, shadow: 2048, shadowFar: 170, ahead: 15, px: 1.5 } };
const qp = new URLSearchParams(location.search), shot = qp.get('shot');
const q = Q[qp.get('q') || (shot ? 'high' : 'medium')];
const canvas = document.getElementById('c'); Object.assign(document.body.style, { margin: 0, background: '#0c1417', overflow: 'hidden' }); canvas.style.cssText = 'width:100vw;height:100dvh;display:block';
const r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.info.autoReset = false; r.toneMapping = THREE.NoToneMapping;
const tex = await loadTextures(Math.min(8, r.capabilities.getMaxAnisotropy()));
const track = new Track(+(qp.get('seed') || 7)), world = new World(r, track, tex, q), post = new Post(r, q);
const cam = new THREE.PerspectiveCamera(62, 1, 0.3, 12000);
const car = new Car(track), run = new Run(track, car, 1), bot = new Bot(1, 1);
const g = new THREE.Mesh(new THREE.BoxGeometry(1.7, 1.1, 4.1), new THREE.MeshPhysicalMaterial({ color: 0xc2301a, roughness: 0.4, clearcoat: 1 })); g.castShadow = true; g.geometry.translate(0, 0.7, 0); world.scene.add(g);
function size() { const w = innerWidth, h = innerHeight, p = Math.min(devicePixelRatio, q.px); r.setPixelRatio(p); r.setSize(w, h, false); cam.aspect = w / h; cam.fov = w < h ? 74 : 60; cam.updateProjectionMatrix(); post.size(Math.round(w * p), Math.round(h * p)); } addEventListener('resize', size); size();
const cs = { yaw: 0 };
function camera(dt, snap) {
  const y = car.dir + car.beta * 0.3; cs.yaw = snap ? y : cs.yaw + Math.atan2(Math.sin(y - cs.yaw), Math.cos(y - cs.yaw)) * (1 - Math.exp(-6 * dt));
  cam.position.set(car.x - Math.sin(cs.yaw) * 6.2, car.y + 2.15, car.z - Math.cos(cs.yaw) * 6.2); cam.lookAt(car.x + Math.sin(cs.yaw) * 9, car.y + 1.0, car.z + Math.cos(cs.yaw) * 9); cam.updateMatrixWorld();
}
const place = () => { g.position.set(car.x, car.y, car.z); g.rotation.set(0, car.yaw, 0); g.updateMatrixWorld(); };
const inv = new THREE.Matrix4();
if (shot !== null) {
  const s = +(qp.get('dist') || 200), sun = +(qp.get('sun') || 0.7);
  car.reset(Math.max(20, s - 160)); for (let i = 0; i < 2000 && car.s < s; i++) run.update(1 / 60, bot.step(1 / 60, car, run)), run.sun = 1;
  if (qp.get('free')) { const [v, h, yaw, pit] = qp.get('free').split(',').map(Number), p = track.pos(s, v, {}), f = track.frame(s, {}); cam.position.set(p.x, f.y + h, p.z); cam.rotation.set(pit || 0, f.h + Math.PI + yaw, 0, 'YXZ'); cam.updateMatrixWorld(); } else camera(0, true);
  place(); U.uTime.value = 40; const L = world.update(0, sun, car.s, cam, true); r.info.reset(); post.render(world.scene, cam, L, U.uSun.value, inv.copy(g.matrixWorld).invert(), 0, 0);
  window.__info = { calls: post.calls, tris: post.tris, tex: r.info.memory.textures, geo: r.info.memory.geometries, s: car.s, v: car.v, beta: car.beta }; r.getContext().finish(); window.__ready = true;
} else {
  let last = performance.now(), acc = 0; const keys = {}; addEventListener('keydown', (e) => (keys[e.code] = 1)); addEventListener('keyup', (e) => (keys[e.code] = 0));
  camera(0, true); world.update(0, 1, car.s, cam, true);
  r.setAnimationLoop((t) => { const dt = Math.min(0.05, (t - last) / 1000); last = t; acc += dt; while (acc > 1 / 120) { run.update(1 / 120, { steer: (keys.ArrowRight || keys.KeyD ? 1 : 0) - (keys.ArrowLeft || keys.KeyA ? 1 : 0), hand: keys.Space }); acc -= 1 / 120; } U.uTime.value += dt; camera(dt); place(); const L = world.update(dt, run.sun, car.s, cam); r.info.reset(); post.render(world.scene, cam, L, U.uSun.value, inv.copy(g.matrixWorld).invert(), dt, t / 1000); });
}
