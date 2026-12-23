import * as THREE from 'three';
import { attach } from '../render/shared.js';
export const PAINTS = [['Коралл', 'Coral', 0xb01a0c], ['Лагуна', 'Lagoon', 0x05616b], ['Слоновая кость', 'Ivory', 0xd8c9a4], ['Охра', 'Ochre', 0xc07a10], ['Кипарис', 'Cypress', 0x12402b], ['Полночь', 'Midnight', 0x0d1d38]];
const TR = [0xb9b3a2, 0x35566b, 0x8a2f22, 0x6f7a52, 0xc9a24a, 0x3d4247, 0xd6d0c2, 0x7d8f98];
export class Vehicle {
  constructor(models, name, color, hero) {
    this.root = new THREE.Group(); this.root.rotation.order = 'YXZ'; this.tilt = new THREE.Group(); this.root.add(this.tilt); this.wheels = {}; this.mats = {}; this.name = name;
    this.lods = models.m[name].map((sc, l) => {
      const src = sc.clone(true), moved = [], G = [src];
      src.traverse((o) => {
        if (/^wheel_/.test(o.name)) moved.push(o);
        if (!o.isMesh) return; o.castShadow = hero ? (l ? /^paint|trim|rubber/ : /^(?!.*(glass|light|lens|plate))/).test(o.material.name) : /^paint/.test(o.material.name) || (!l && /rubber|trim/.test(o.material.name) && !/^wheel/.test(o.parent.name)); o.receiveShadow = true;
        // задний ход сделан тем же материалом, что и фары: светить должно только то, что смотрит вперёд
        if (o.material.name === 'light_head' && !o.geometry.attributes.aFr) { src.updateMatrixWorld(true); const P = o.geometry.attributes.position, F = new Float32Array(P.count), v = new THREE.Vector3(); for (let i = 0; i < P.count; i++) F[i] = v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld).z > 0 ? 1 : 0; o.geometry.setAttribute('aFr', new THREE.BufferAttribute(F, 1)); }
        const n = o.material.name; if (!this.mats[n]) this.mats[n] = this.make(o.material, n, color, hero); o.material = this.mats[n]; if (/glass/.test(n)) o.renderOrder = 6;
      });
      for (const w of moved) { const p = new THREE.Group(), wp = w.getWorldPosition(new THREE.Vector3()); p.position.copy(wp); w.position.set(0, 0, 0); p.rotation.order = 'YXZ'; p.add(w); this.root.add(p); G.push(p); this.wheels[w.name.replace(/_lod\d$/i, '') + l] = { p, w, r: Math.max(0.2, wp.y) }; }
      this.tilt.add(src); return G;
    });
    this.lod(0);
  }
  lod(l) { if (!this.lods[l]) l = 0; if (this.cl === l) return; this.cl = l; this.lods.forEach((G, i) => G.forEach((o) => { o.visible = i === l; })); }
  make(m, n, color, hero) {
    let o;
    if (/^paint/.test(n)) { o = new THREE.MeshPhysicalMaterial({ color: n === 'paint' ? color : m.color, map: null, aoMap: m.aoMap, vertexColors: m.vertexColors, roughness: hero ? 0.36 : 0.42, metalness: hero && n === 'paint' ? 0.55 : 0.1, clearcoat: hero ? 1 : 0.6, clearcoatRoughness: hero ? 0.035 : 0.15 }); }
    else if (/glass/.test(n)) o = new THREE.MeshPhysicalMaterial({ color: 0x0a1012, roughness: 0.04, metalness: 0, transparent: true, opacity: 0.62, clearcoat: 1, depthWrite: false });
    else { o = m.clone(); if (n === 'chrome') { o.roughness = 0.14; o.metalness = 1; } if (n === 'rim') { o.metalness = 0.9; o.roughness = 0.28; } }
    o.name = n; o.onBeforeCompile = (sh) => { attach(sh); if (n === 'light_head') { sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aFr; varying float vFr;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFr=aFr;'); sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vFr;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance*=vFr;'); } }; if (n === 'light_head') o.customProgramCacheKey = () => 'lhead'; return o;
  }
  color(c) { this.mats.paint?.color.set(c); }
  env(tex, k) { for (const n in this.mats) { const m = this.mats[n]; m.envMap = tex; m.envMapIntensity = k; } }
  lights(head, brake, night) {
    const h = this.mats.light_head, t = this.mats.light_tail; if (h) { h.emissive.setRGB(1, 0.86, 0.62); h.emissiveIntensity = head * 9; } if (t) { t.emissive.setRGB(1, 0.03, 0.012); t.emissiveIntensity = night * 0.14 + brake * 0.8; } }
  pose(x, y, z, yaw, pitch, bank, spin, steer) {
    this.root.position.set(x, y, z); this.root.rotation.set(-pitch, yaw, bank);
    for (const n in this.wheels) { const w = this.wheels[n]; w.w.rotation.x = spin * 0.31 / w.r; if (/F/.test(n.slice(6, 7)) && steer !== undefined) w.p.rotation.y = steer; }
  }
}
export class TrafficView {
  constructor(scene, models) { this.scene = scene; this.M = models; this.act = new Map(); this.pool = {}; }
  update(run, env, kEnv, night, pools) {
    const T = run.track, seen = new Set(), q = {}, f = {};
    for (const c of run.traffic.list) {
      if (!this.M.has(c.type)) continue; seen.add(c.id); let v = this.act.get(c.id);
      if (!v) { v = (this.pool[c.type] ||= []).pop() || new Vehicle(this.M, c.type, 0xffffff, false); v.color(TR[(c.ci * TR.length) | 0]); v.type = c.type; this.scene.add(v.root); this.act.set(c.id, v); }
      T.pos(c.s, c.v, q); T.frame(c.s, f); const back = c.dirS < 0 && !c.dead || c.back; if (c.dirS < 0) c.back = true;
      v.pose(q.x, f.y + f.bank * c.v, q.z, f.h + (back ? Math.PI : 0) + c.yaw, Math.atan(f.sl) * (back ? -1 : 1), -f.bank * Math.cos(c.yaw) * (back ? -1 : 1), c.spin, 0);
      v.lod(Math.hypot(q.x - run.car.x, q.z - run.car.z) > 26 ? 1 : 0); if (v.envT !== env || v.k !== kEnv) { v.env(env, kEnv); v.envT = env; v.k = kEnv; } v.lights(c.dead ? 0 : Math.max(0.12, night), c.dead ? 1 : 0, night);
      if (night > 0.05 && pools.length < 5 && c.s > run.car.s - 10 && c.s < run.car.s + 170) pools.push([c.s, c.v, back ? -1 : 1, night]);
    }
    for (const [id, v] of this.act) if (!seen.has(id)) { this.scene.remove(v.root); this.pool[v.type].push(v); this.act.delete(id); }
  }
  clear() { for (const v of this.act.values()) { this.scene.remove(v.root); this.pool[v.type].push(v); } this.act.clear(); }
}
