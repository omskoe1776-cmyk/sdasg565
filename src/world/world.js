import * as THREE from 'three';
import { SunLight } from 'three/addons/lights/SunLight.js';
import { U } from '../render/shared.js';
import { Sky, E0 } from './sky.js';
import { Sea } from './sea.js';
import { buildChunk, terrainMaterial } from './terrain.js';
import { buildRoad, roadMaterial } from './road.js';
import { CHUNK } from './track.js';
import { Far } from './far.js';
import { Tunnels } from './tunnel.js';

export async function loadTextures(aniso) {
  const L = new THREE.TextureLoader(), o = {};
  await Promise.all(['cliff', 'strata', 'dirt', 'grass', 'asphalt', 'asphalt2', 'stone', 'gravel'].flatMap((k) => ['c', 'n'].map(async (t) => {
    const x = await L.loadAsync(`./tex/${k}_${t}.webp`); x.wrapS = x.wrapT = THREE.RepeatWrapping; x.anisotropy = aniso; if (t === 'c') x.colorSpace = THREE.SRGBColorSpace; o[`${k}_${t}`] = x;
  })));
  return o;
}
export class World {
  constructor(renderer, track, tex, q) {
    this.r = renderer; this.track = track; this.q = q; this.scene = new THREE.Scene(); this.scene.fog = new THREE.Fog(0, 1, 2);
    this.sky = new Sky(renderer, this.scene, q);
    this.sun = new SunLight(0xffffff, 1); this.sun.castShadow = true; this.sun.shadow.mapSize.set(q.shadow, q.shadow); this.sun.shadow.camera.far = q.shadowFar; this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.06; this.sun.shadow.radius = 1.6;
    this.scene.add(this.sun);
    this.sea = new Sea(renderer, this.scene);
    this.tm = terrainMaterial(tex); this.rm = roadMaterial(tex); this.chunks = new Map(); this.tex = tex;
    this.ahead = q.ahead; this.listeners = []; this.far = new Far(this.scene, this.tm); this.tun = new Tunnels(this.scene, tex);
  }
  setTrack(t) { this.track = t; for (const c of this.chunks.values()) this.drop(c); this.chunks.clear(); this.far.clear(); this.tun.clear(); this.dirty = true; }
  drop(c) { for (const m of [c.far, c.near, c.road]) if (m) { this.scene.remove(m); m.geometry.dispose(); } this.listeners.forEach((l) => l.removeChunk(c.i)); }
  mesh(d, mat, terrain) { const m = new THREE.Mesh(d.g, mat); m.position.set(d.ox, 0, d.oz); m.receiveShadow = true; m.castShadow = terrain; if (terrain) m.layers.enable(1); m.updateMatrixWorld(); m.matrixAutoUpdate = false; this.scene.add(m); return m; }
  // постройка по бюджету, чтобы не было рывков
  stream(s, all) {
    const c0 = Math.max(-1, Math.floor(s / CHUNK) - 2), c1 = Math.floor(s / CHUNK) + this.ahead; this.track.extend((c1 + 2) * CHUNK); if (this.prep) for (const c of this.track.sections) if (!c.ready && c.s0 < (c1 + 2) * CHUNK) this.prep(c);
    for (const [i, c] of this.chunks) if (i < c0 || i > c1) { this.drop(c); this.chunks.delete(i); }
    let budget = all ? 999 : 1;
    for (let i = c0; i <= c1 && budget > 0; i++) {
      let c = this.chunks.get(i); const near = i * CHUNK - s < 210;
      if (!c) { c = { i }; this.chunks.set(i, c); this.listeners.forEach((l) => l.addChunk(i)); if (!near) { c.far = this.mesh(buildChunk(this.track, i, false), this.tm, true); } c.road = this.mesh(buildRoad(this.track, i), this.rm, false); budget--; this.dirty = true; }
      if (near && !c.near) { c.near = this.mesh(buildChunk(this.track, i, true), this.tm, true); if (c.far) { this.scene.remove(c.far); c.far.geometry.dispose(); c.far = null; } budget--; }
    }
  }
  update(dt, sun, s, cam, force) {
    U.uCam.value.copy(cam.position); this.stream(s, force); this.far.update(this.track, s, this.ahead); this.tun.update(this.track, s);
    const L = this.sky.update(dt, sun, force), l = this.sun;
    if (L.day > 0.001) { l.position.copy(U.uSun.value); l.position.y = Math.max(l.position.y, 0.035); l.color.setRGB(...L.T); l.intensity = E0 * L.day * 0.92; }
    else { l.position.copy(U.uMoon.value); l.color.setRGB(0.5, 0.68, 1); l.intensity = 0.2 * L.night; }
    this.scene.environmentIntensity = 1.8 + 0.8 * L.day; l.position.normalize(); l.updateMatrixWorld();
    const f = this.track.frame(s, {}); this.sea.update(cam.position, f.x, f.z + 260, this.dirty && (force || (this.dc = (this.dc || 0) + 1) % 20 === 0)); if (force) this.dirty = false;
    return L;
  }
}
