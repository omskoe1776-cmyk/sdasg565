// Расстановка: семейства моделей по биомам, группами и с просветами; InstancedMesh + два LOD.
import * as THREE from 'three';
import { CHUNK } from './track.js';
import { seat } from './terrain.js';
import { rng, noise2, lerp, clamp, smooth } from './noise.js';
import { propMaterial, coarse, mirror } from './models.js';
import { attach } from '../render/shared.js';
import { bake } from './impostor.js';
const LOD = { grass: [13, 74, 0], bush: [38, 190, 1], agave: [24, 150, 1], tree: [48, 800, 2], rock: [32, 330, 1], cliff: [55, 900, 2], rail: [24, 330, 2], sign: [90, 420, 1], build: [36, 950, 2], pole: [90, 700, 2] };
const kindOf = (k) => /grass/.test(k) ? 'grass' : /bush/.test(k) ? 'bush' : /agave/.test(k) ? 'agave' : /pine|cypress/.test(k) ? 'tree' : /^rock/.test(k) ? 'rock' : /cliff/.test(k) ? 'cliff' : /guard|wall/.test(k) ? 'rail' : /sign/.test(k) ? 'sign' : /pole|lamp/.test(k) ? 'pole' : 'build';
const SPAN = 42;
export class Props {
  constructor(scene, track, models, q, r) {
    this.scene = scene; this.track = track; this.M = models; this.q = q; this.ch = new Map(); this.types = {}; this.lastS = -1e9; this.lamps = [];
    const names = models.names(/^(?!car_|traffic_)/); if (models.has('sign_chevron')) names.push('sign_chevron~'); // ~ зеркальная пара
    for (const k of names) {
      const kind = kindOf(k), [l1, far, sh] = LOD[kind], src = k.replace('~', ''), sz = models.size(src), t = { kind, l0: l1, f0: far, far: { value: far }, sets: [] }; t.scale = () => { t.l1 = l1 * (q.lod < 0.7 ? 0.28 : q.lod); t.far.value = far * (far < 200 ? q.lod : kind === 'build' || kind === 'tree' ? (q.lod < 0.7 ? 0.62 : Math.min(1, 0.45 + 0.55 * q.lod)) : 1); if (t.l2) t.l2 = q.lod < 0.7 ? (t.imp ? 70 : 48) : (t.imp ? 150 : 170) * q.lod; };
      for (const l of [0, 1]) { const p = models.parts(src, l); if (p) t.sets[l] = p.map((x) => ({ geo: src === k ? x.geo : mirror(x.geo), mat: propMaterial(x.mat, t.far, sz[1]), sh: sh > l || (sh && !l), im: null, cap: 0 })); }
      // третий уровень: LOD1 без теней за пределами карты теней, у деревьев — снимок
      if (kind === 'tree' && r) { const p = bake(r, models.parts(k, 0), sz); t.l2 = 150; t.sets[2] = [{ geo: p.geo, mat: propMaterial(p.mat, t.far, sz[1], p.nrm), sh: false, im: null, cap: 0 }]; t.imp = true; }
      if (/build|cliff|rail|rock|pole|sign|agave/.test(kind) && t.sets[1]) { t.l2 = 170; t.sets[2] = t.sets[1].map((x) => ({ ...x, geo: coarse(x.geo, kind === 'build' ? 0.3 : 0.35), sh: false, im: null, cap: 0 })); }
      t.scale(); this.types[k] = t;
    }
    const n = (re) => models.names(re);
    this.f = { pine: n(/^pine/), cyp: n(/^cypress/), bush: n(/^bush/), grass: n(/^grass/), agave: n(/^agave/), rock: n(/^rock/), cliff: n(/^cliff/), house: n(/^house/) };
  }
  setTrack(t) { for (const i of [...(this.wires?.keys() || [])]) this.unwire(i); this.track = t; this.ch.clear(); this.lamps = []; this.lastS = -1e9; }
  removeChunk(i) { this.unwire(i); this.ch.delete(i); this.lamps = this.lamps.filter((l) => l.ci !== i); }
  addChunk(i) { this.ch.set(i, this.place(i)); this.dirty = true; this.wire(i); }
  // столбы ЛЭП с шагом SPAN по всей дороге, кроме мест, где им негде стоять
  pole(n) {
    const T = this.track, s = n * SPAN, t = T.sectionAt(s).type; if (s < 0 || !this.types.power_pole || t === 'cliffs' || t === 'viaduct' || t === 'tunnel') return null;
    const v = t === 'village' ? -9.35 : -14 - 4 * noise2(s / 90, 2.2), p = T.pos(s, v, {}); return { s, v, x: p.x, z: p.z, h: T.frame(s, {}).h, y: T.ground(s, v, p.x, p.z) - 0.3 };
  }
  // провисающие провода между соседними столбами
  wire(ci) {
    const P = [], W = this.M.man.power_pole?.wires; if (!W) return;
    for (let n = Math.ceil(ci * CHUNK / SPAN); n * SPAN < (ci + 1) * CHUNK; n++) { const a = this.pole(n), b = a && this.pole(n + 1); if (!b) continue;
      for (const [x, y, z] of W) { const at = (p) => [p.x + Math.cos(p.h) * x + Math.sin(p.h) * z, p.y + y, p.z - Math.sin(p.h) * x + Math.cos(p.h) * z], A = at(a), B = at(b); let l = A; for (let i = 1; i <= 12; i++) { const t = i / 12, q = [0, 1, 2].map((j) => A[j] + (B[j] - A[j]) * t); q[1] -= 4 * t * (1 - t) * (0.75 + x * 0.06); P.push(...l, ...q); l = q; } } }
    if (!P.length) return; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); const m = new THREE.LineSegments(g, (this.wm ||= new THREE.LineBasicMaterial({ color: 0x0b0a09 }))); this.scene.add(m); (this.wires ||= new Map()).set(ci, m);
  }
  unwire(i) { const m = this.wires?.get(i); if (m) { this.scene.remove(m); m.geometry.dispose(); this.wires.delete(i); } }
  place(ci) {
    const T = this.track, r = rng(T.seed * 7717 + ci * 104729), out = {}, s0 = ci * CHUNK, sec = T.sectionAt(s0 + 1), type = sec.type, q = {}, f = {}, F = this.f, last = s0 + CHUNK >= sec.s1, local = (s0 - sec.s0) / CHUNK;
    if (s0 < -70) return out;
    const e = new THREE.Euler(), Q = new THREE.Quaternion(), Mx = new THREE.Matrix4(), P = new THREE.Vector3(), S = new THREE.Vector3();
    const add = (k, s, v, o = {}) => {
      if (o.flip) k += '~';
      if (!k || !this.types[k]) return; T.pos(s, v, q); const y = o.y ?? T.ground(s, v, q.x, q.z) - (o.sink || 0); if (o.minY !== undefined && y < o.minY) return;
      e.set(o.pitch || 0, o.ry ?? r() * 6.283, o.roll || 0, 'YXZ'); const sc = o.sc || 1; S.set(sc, sc * (o.sy || 1), sc * (o.sz || 1)); Mx.compose(P.set(q.x, y, q.z), Q.setFromEuler(e), S);
      const b = 1 + (r() - 0.5) * (o.tv ?? 0.3), h = (r() - 0.5) * (o.tv ?? 0.3) * 0.5; (out[k] ||= []).push({ m: Mx.toArray(), s, x: q.x, z: q.z, c: [b * (1 + h), b, b * (1 - h)] });
    };
    const pick = (a) => a[(r() * a.length) | 0];
    // локальный уклон: крупное не сажаем на стену
    const slope = (s, v) => Math.abs(T.ground(s, v + 1) - T.ground(s, v - 1)) / 2;
    // за центром кривизны поворота ряды рельефа складываются — там ничего не ставим
    const fold = (s, v) => { for (const d of [-20, 0, 20]) if (T.frame(s + d, {}).k * v < -0.62) return true; return false; };
    const tun = type === 'tunnel', via = type === 'viaduct', deep = (s) => via && s > sec.s0 + 14 && s < sec.s1 - 14;
    // --- ограждения
    const railR = via || type === 'village' || type === 'lighthouse' ? 'stone_wall' : 'guardrail';
    for (let s = s0 + 2; s < s0 + CHUNK; s += 4) {
      T.frame(s, f); const y = (v) => T.roadY(s) + f.bank * v - 0.1;
      // секция тянется между своими концами, поэтому стыки сходятся и на вираже, и на уклоне
      const rail = (k, v, o) => { const e0 = T.frame(s - 2, {}), e1 = T.frame(s + 2, {}), a = T.pos(s - 2, v, {}), b = T.pos(s + 2, v, {}), dy = e1.y + e1.bank * v - e0.y - e0.bank * v, dh = Math.hypot(b.x - a.x, b.z - a.z), back = v < 0; add(k, s, v, { ry: Math.atan2(b.x - a.x, b.z - a.z) + (back ? Math.PI : 0), y: (e0.y + e0.bank * v + e1.y + e1.bank * v) / 2 - 0.1, sz: Math.hypot(dh, dy) / 4 + 0.004, pitch: Math.atan2(dy, dh) * (back ? 1 : -1), tv: 0.12, ...o }); };
      if (!tun) rail(railR, 7.42);
      if (deep(s) || (!tun && f.k < -0.0045 && type !== 'cliffs') || (type === 'village' && noise2(s / 26, 5.5) > -0.1)) rail(deep(s) || type === 'village' ? 'stone_wall' : 'guardrail', -7.42);
      // шевроны на внешней стороне крутых поворотов
      if (Math.abs(f.k) > 0.0085 && !tun && Math.round(s / 4) % 3 === 0) { const v = Math.sign(f.k) * 8.5; add('sign_chevron', s, v, { ry: f.h + Math.PI + Math.sign(f.k) * -0.25, y: Math.max(T.ground(s, v), y(v)) - 0.05, tv: 0.05, flip: f.k > 0 }); }
    }
    // концы каменной стенки: последняя секция отворачивает от дороги и уходит в землю, торца не видно
    const stone = (s, d) => { const c = T.sectionAt(s), t = c.type; if (s < 0 || t === 'tunnel') return false; const dv = t === 'viaduct' && s > c.s0 + 14 && s < c.s1 - 14; return d > 0 ? t === 'viaduct' || t === 'village' || t === 'lighthouse' : dv || (t === 'village' && noise2(s / 26, 5.5) > -0.1); };
    for (let s = s0 + 2; s < s0 + CHUNK; s += 4) for (const d of [1, -1]) if (stone(s, d)) for (const w of [1, -1]) if (!stone(s + 4 * w, d)) {
      const sa = s + 2 * w, sb = sa + 3.3 * w, va = 7.42 * d, vb = 9.5 * d, fa = T.frame(sa, {}), a = T.pos(sa, va, {}), b = T.pos(sb, vb, {}), ya = fa.y + fa.bank * va - 0.1, yb = Math.min(ya, T.ground(sb, vb)) - 1.12, dh = Math.hypot(b.x - a.x, b.z - a.z), X = Math.atan2((b.x - a.x) * w, (b.z - a.z) * w);
      add('stone_wall', (sa + sb) / 2, (va + vb) / 2, { ry: X + (d < 0 ? Math.PI : 0), y: (ya + yb) / 2, sz: Math.hypot(dh, yb - ya) / 4 + 0.02, pitch: Math.atan2((yb - ya) * w, dh) * (d < 0 ? 1 : -1), tv: 0.12 });
    }
    // --- столбы и фонари
    if (type === 'village' && !tun) for (let s = s0 + 16; s < s0 + CHUNK; s += 32) { T.frame(s, f); add('lamp_post', s, 8.15, { ry: f.h + Math.PI / 2, tv: 0.05 }); this.lampAt(ci, s); }
    for (let n = Math.ceil(s0 / SPAN); n * SPAN < s0 + CHUNK; n++) { const p = this.pole(n); if (p) add('power_pole', p.s, p.v, { ry: p.h, y: p.y, tv: 0.1 }); }
    // --- уникальные объекты
    if (type === 'lighthouse' && local === Math.floor((sec.s1 - sec.s0) / CHUNK / 2)) add('lighthouse', s0 + 34, 37, { ry: 1.9, tv: 0, sink: 0.3 });
    if (type === 'village' && local === 2) add('chapel', s0 + 40, -25, { ry: T.frame(s0 + 40, f).h - Math.PI / 2, tv: 0, sink: 0.1 });
    if (tun && local === 0) { T.frame(sec.s0 + 0.2, f); add('tunnel_portal', sec.s0 + 0.2, 0, { ry: f.h + Math.PI, y: f.y - 0.05, tv: 0 }); }
    if (tun && last) { T.frame(sec.s1 - 0.2, f); add('tunnel_portal', sec.s1 - 0.2, 0, { ry: f.h, y: f.y - 0.05, tv: 0 }); }
    if (via) for (let n = 0; ; n++) { const s = sec.s0 + 6 + n * 12; if (s >= Math.min(sec.s1, s0 + CHUNK)) break; if (s < s0) continue; T.frame(s, f); add('viaduct', s, 0, { ry: f.h, y: f.y - 0.12, pitch: -Math.atan(f.sl), tv: 0.05 }); }
    // --- дома: площадки уже вшиты в рельеф (см. prepare)
    if (sec.houses) for (const h of sec.houses) if (h.s >= s0 && h.s < s0 + CHUNK) { this.yard(h, add, pick, r); add(F.house[h.i % Math.max(1, F.house.length)], h.s, h.v, { ry: h.ry, y: h.y, tv: 0.14 }); }
    if (F.house.length && !tun && !via) for (let i = 0; i < 2; i++) if (r() < 0.35) { const s = s0 + r() * CHUNK, v = -90 - r() * 130; if (slope(s, v) < 0.45 && !fold(s, v)) add(pick(F.house), s, v, { sink: 1.2 }); }
    if (sec.kiosk && sec.kiosk.s >= s0 && sec.kiosk.s < s0 + CHUNK) { const k = sec.kiosk, h = T.frame(k.s, f).h; add('kiosk', k.s, k.v, { ry: h + Math.PI / 2, y: k.y, tv: 0 }); for (const [a, b, w] of [[-6.2, 1.5, 0.3], [-5.4, 5, -0.2], [6, 2.4, -0.4], [2, 5.4, 0.1]]) add('umbrella_beach', k.s + a, k.v + b, { ry: h - Math.PI / 2 + w, y: k.y, tv: 0.25 }); }
    // --- море
    for (let i = 0; i < 2; i++) if (r() < 0.4) add(r() < 0.5 ? 'sailboat' : 'fishing_boat', s0 + r() * CHUNK, 110 + r() * 130, { y: 0.02, minY: -1, tv: 0.2 });
    // --- скальные бока и камни
    const p0 = T.params(s0 + 30), rock = p0.rock;
    if (F.cliff.length && !via && !tun && rock > 0.45) for (let s = s0 + 6; s < s0 + CHUNK; s += 10.5) { const g = noise2(s / 46, 61); if (g < -0.12) continue; T.frame(s, f); const sc = 0.75 + 0.3 * r(), top = T.ground(s, -21), y = Math.min(top - 11.6 * sc, T.ground(s, -9) - 1.2); add(pick(F.cliff), s, -13.2 - r() * 1.6, { ry: f.h + Math.PI + (r() - 0.5) * 0.35, sc, y, tv: 0.12 }); }
    for (let i = 0; i < 26; i++) { const s = s0 + r() * CHUNK, big = r() < 0.3; let v = r() < 0.6 ? -9.6 - r() * r() * 34 : 10 + r() * 46; if (deep(s)) v = v < 0 ? v - 25 : v; const g = noise2(s / 15, v / 11 + 70); if (g < 0.05 - rock * 0.35) continue; const sc = big ? 0.8 + r() * 1.3 : 0.18 + r() * 0.5; if (T.yard(s, v) > 0.05 || fold(s, v) || slope(s, v) > (big ? 0.55 : 0.85) || (v > 0 && big && T.ground(s, v) - T.ground(s, v + 3) > 1.6)) continue; add(pick(F.rock), s, v, { sc, sink: 0.36 * sc, pitch: (r() - 0.5) * 0.4, roll: (r() - 0.5) * 0.4, sy: 0.75 + r() * 0.5 }); }
    if (tun) return out;
    // --- деревья рощами
    const N = { cliffs: 10, village: 12, viaduct: 12, pines: 46, lighthouse: 9 }[type] || 8;
    for (let i = 0; i < N * 2.2; i++) {
      const s = s0 + r() * CHUNK, left = r() < 0.66; let v = left ? -11.5 - Math.pow(r(), 1.5) * 130 : 10.6 + r() * (type === 'pines' ? 42 : 34);
      const dens = noise2(s / 34, v / 30 + 200); if (dens < (type === 'pines' ? -0.28 : 0.08)) continue; if (!left && type !== 'pines' && r() < 0.55) continue; // вид на море
      if (slope(s, v) > 0.85 || fold(s, v) || deep(s) && Math.abs(v) < 60) continue; if (sec.houses && sec.houses.some((h) => Math.hypot(h.s - s, h.v - v) < 10)) continue; if (type === 'lighthouse' && Math.hypot(s - (sec.s0 + Math.floor((sec.s1 - sec.s0) / CHUNK / 2) * CHUNK + 34), v - 37) < 13) continue;
      const gy = seat(T, s, v); if (T.ground(s, v) - gy > 2.5) continue;
      const cy = type === 'village' ? 0.6 : type === 'pines' ? 0.06 : 0.25; add(r() < cy ? pick(F.cyp) : pick(F.pine), s, v, { sc: 0.72 + r() * 0.62, y: gy - 0.15, minY: 1.6, pitch: (r() - 0.5) * 0.09, roll: (r() - 0.5) * 0.09, tv: 0.34 });
    }
    // кипарисовый ряд вдоль дороги в посёлке
    if (type === 'village' && F.cyp.length) for (let s = s0 + 5; s < s0 + CHUNK; s += 9 + r() * 5) if (noise2(s / 40, 33) > 0.1) add(pick(F.cyp), s, -10.4 - r(), { sc: 0.8 + r() * 0.35, sink: 0.1 });
    // --- кусты, агавы
    for (let i = 0; i < 120 * this.q.dens; i++) { const s = s0 + r() * CHUNK, left = r() < 0.6, v = left ? -9.2 - r() * r() * 75 : 8.9 + r() * r() * 48; const g = noise2(s / 12, v / 9 + 40); if (g < 0.02 || deep(s) && Math.abs(v) < 40 || slope(s, v) > 1.15) continue; add(r() < 0.16 ? pick(F.agave) : pick(F.bush), s, v, { sc: 0.45 + r() * 0.85, sink: 0.06, minY: 1.2, tv: 0.42 }); }
    // --- трава пятнами
    if (F.grass.length) for (let i = 0; i < 1500 * this.q.dens; i++) { const s = s0 + r() * CHUNK, a = 7.9 + Math.pow(r(), 1.7) * 34, v = r() < 0.55 ? -a - 0.8 : a; const g = noise2(s / 9, v / 6 + 90) + 0.35 * noise2(s / 2.4, v / 2.4); if (g < 0.05 + (type === 'cliffs' ? 0.12 : 0) || deep(s)) continue; if (slope(s, v) > 0.8) continue; add(pick(F.grass), s, v, { sc: 0.55 + r() * 0.8, sink: 0.03, minY: 1, tv: 0.5 }); }
    return out;
  }
  // двор: ограда с проходом, цветущие кусты у стен, пара кипарисов
  // луч маяка: два вращающихся конуса света
  beacon(k, time, s) {
    if (!this.bm) { const g = new THREE.CylinderGeometry(0.9, 15, 190, 64, 1, true).translate(0, -95, 0).rotateX(-Math.PI / 2), m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { k: { value: 0 } }, vertexShader: 'varying float d; varying vec3 n,w; void main(){ d=-position.z/190.; n=position; vec4 p=modelMatrix*vec4(position,1.); w=(vec4(p.xyz-cameraPosition,0.)*modelMatrix).xyz; gl_Position=projectionMatrix*viewMatrix*p; }', fragmentShader: 'varying float d; varying vec3 n,w; uniform float k; void main(){ float a=abs(d); float f=abs(dot(normalize(vec3(n.xy,.074*length(n.xy))),normalize(w))); gl_FragColor=vec4(vec3(1.,.86,.6)*k*pow(1.-a,2.6)*f*f*f/(.12+a*2.4)*smoothstep(6.,70.,length(w)),1.); }' }); this.bm = new THREE.Group(); for (const r of [0, Math.PI]) { const x = new THREE.Mesh(g, m); x.rotation.y = r; x.frustumCulled = false; x.renderOrder = 7; this.bm.add(x); } this.bk = m.uniforms.k; this.scene.add(this.bm); }
    let L = null; if (k > 0.02) for (const o of this.ch.values()) if (o.lighthouse) for (const i of o.lighthouse) if (i.s > s - 60) L = i;
    this.bm.visible = !!L; if (L) { this.bm.position.set(L.m[12], L.m[13] + 20.5, L.m[14]); this.bm.rotation.y = time * 0.55; this.bk.value = k; }
  }
  // чайки над водой: стая кружит рядом с машиной, крылья машут в вершинном шейдере
  gulls(k, time, s) {
    if (!this.gl) { this.gl = []; for (const p of this.M.parts('gull', 1) || []) { const m = p.mat.clone(); m.side = THREE.DoubleSide; m.onBeforeCompile = (sh) => { attach(sh); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTime;').replace('#include <begin_vertex>', '#include <begin_vertex>\n{ float ph=float(gl_InstanceID)*1.7, w=max(abs(position.x)-.07,0.), g=smoothstep(-.3,.5,sin(uTime*.6+ph)); transformed.y+=w*(sin(uTime*8.5+ph)*.75*g+.12); }'); }; const im = new THREE.InstancedMesh(p.geo, m, 14); im.frustumCulled = false; this.scene.add(im); this.gl.push(im); } }
    const T = (this.gt ||= new THREE.Object3D()); T.rotation.order = 'YXZ';
    const n = Math.floor((s - 10) / 170), C = [n, n + 1].map((j) => { const q = j * 170 + 60, tn = this.track.inTunnel(q), p = this.track.pos(q, 26 + 14 * noise2(j * 1.7, 8.8), {}); p.y = tn ? -500 : this.track.roadY(q); return p; });
    for (const im of this.gl) { im.visible = k > 0.05; if (!im.visible) continue; for (let i = 0; i < im.count; i++) { const R = 15 + (i * 7.3) % 17, w = (i % 2 ? 1 : -1) * (0.32 + (i % 3) * 0.05), a = time * w + i * 2.1, c = C[i % 2]; T.position.set(c.x + Math.cos(a) * R, c.y + 7 + (i * 3.1) % 9 + Math.sin(a * 1.7 + i) * 1.6, c.z + Math.sin(a) * R); T.rotation.set(0, Math.atan2(-Math.sin(a) * w, Math.cos(a) * w), w > 0 ? -0.35 : 0.35); T.updateMatrix(); im.setMatrixAt(i, T.matrix); } im.instanceMatrix.needsUpdate = true; }
  }
  yard(h, add, pick, r) {
    const F = this.f, sg = Math.sign(h.v), sz = this.M.size(F.house[h.i % F.house.length]), hs = sz[0] / 2, hv = sz[2] / 2, near = Math.abs(h.v) < 26, front = h.v - sg * (hv + 2.1), f = this.track.frame(h.s, {});
    if (near) for (let i = -1; i <= 1; i++) if (i !== (h.i % 3) - 1) add('stone_wall', h.s + i * 4, front, { ry: f.h + (sg < 0 ? 0 : Math.PI), sink: 0.35, tv: 0.12 });
    for (let i = 0; i < 7; i++) { const side = r() < 0.5 ? -1 : 1, fr = r() < 0.6; add(pick(F.bush), h.s + (fr ? side * (1.6 + r() * hs) : side * (hs + 0.9)), fr ? h.v - sg * (hv + 0.9) : h.v + (r() - 0.5) * hv * 2, { sc: 0.4 + r() * 0.42, sink: 0.05, tv: 0.4 }); }
    if (F.cyp.length) for (const side of [-1, 1]) if (r() < 0.55) add(pick(F.cyp), h.s + side * (hs + 1.5), h.v + sg * (r() - 0.2) * hv, { sc: 0.7 + r() * 0.45, sink: 0.1 });
    if (r() < 0.6 && F.agave.length) add(pick(F.agave), h.s + (r() - 0.5) * hs * 2, front + sg * 0.6, { sc: 0.4 + r() * 0.35, sink: 0.03 });
  }
  lampAt(ci, s) { const T = this.track, p = T.pos(s, 6.6, {}); this.lamps.push({ ci, s, x: p.x, z: p.z }); }
  nearLamps(s) { return this.lamps.filter((l) => l.s > s - 25 && l.s < s + 110).slice(0, 4); }
  night(k) { for (const n in this.types) for (const set of this.types[n].sets) for (const p of set || []) if (/glow|lamp|window|light/i.test(p.mat.name)) p.mat.emissiveIntensity = k * (/window/i.test(p.mat.name) ? 3.2 : 5); }
  // площадки под дома — до постройки рельефа секции
  prepare(sec) {
    if (sec.ready) return; sec.ready = true; const T = this.track, r = rng(sec.seed + 5), f = {};
    if (sec.type === 'village' && this.f.house.length) {
      sec.houses = []; let k = (r() * 9) | 0;
      const cs = sec.s0 + CHUNK * 2 + 40; T.addPad(sec, cs, -25, 4.4, 8, 5);
      const ks = sec.s0 + CHUNK * 3 + 24; if (this.types.kiosk) sec.kiosk = { s: ks, v: 14.5, y: T.addPad(sec, ks, 15.5, 8.5, 6, 5, 0) };
      const put = (s, v, yaw) => { if (Math.hypot(s - cs, v + 25) < 17 || (sec.kiosk && Math.hypot(s - ks, v - 15) < 19) || sec.houses.some((h) => Math.hypot(h.s - s, h.v - v) < 13)) return; const sz = this.M.size(this.f.house[k % this.f.house.length]), y = T.addPad(sec, s, v, sz[0] / 2 + 0.6, sz[2] / 2 + 0.6, 4.5, 0); sec.houses.push({ s, v, y, i: k++, ry: T.frame(s, f).h + yaw }); };
      for (let s = sec.s0 + 22; s < sec.s1 - 18; s += 13.2 + r() * 4) {
        if (r() < 0.9) put(s, -16.5 - r() * 3.5, -Math.PI / 2); if (r() < 0.8) put(s + 6, -32 - r() * 8, -Math.PI / 2 + (r() - 0.5) * 0.4); if (r() < 0.6) put(s + 2, -50 - r() * 14, -Math.PI / 2 + (r() - 0.5) * 0.7); if (r() < 0.35) put(s + 9, -74 - r() * 22, -Math.PI / 2 + (r() - 0.5) * 0.9);
        if (r() < 0.5) put(s + 3, 18.5 + r() * 5, Math.PI / 2); if (r() < 0.5) put(s + 8, 37 + r() * 10, Math.PI / 2 + (r() - 0.5) * 0.5); }
    }
    if (sec.type === 'lighthouse') T.addPad(sec, sec.s0 + Math.floor((sec.s1 - sec.s0) / CHUNK / 2) * CHUNK + 34, 37, 6, 6, 8);
  }
  update(s, cam) {
    if (!this.dirty && Math.abs(s - this.lastS) < 7) return; this.lastS = s; this.dirty = false; if (this.lodQ !== this.q.lod) { this.lodQ = this.q.lod; for (const k in this.types) { this.types[k].scale(); for (const st of this.types[k].sets) for (const p of st || []) if (p.im?.userData.rail) p.im.castShadow = p.sh && this.q.lod >= 0.7; } }
    const cx = cam.position.x, cz = cam.position.z, L = {};
    for (const o of this.ch.values()) for (const k in o) { const t = this.types[k], a = (L[k] ||= [[], [], []]), f2 = t.far.value ** 2, n2 = t.l1 * t.l1, m2 = t.l2 ? t.l2 * t.l2 : 1e12; for (const i of o[k]) { if (i.s < s - 34) continue; const d = (i.x - cx) ** 2 + (i.z - cz) ** 2; if (d > f2) continue; a[d > m2 ? 2 : d < n2 || !t.sets[1] ? 0 : 1].push(i); } }
    for (const k in this.types) { const t = this.types[k]; t.sets.forEach((set, l) => { const list = L[k]?.[l] || []; for (const p of set) {
      if (list.length > p.cap) { if (p.im) { this.scene.remove(p.im); p.im.dispose(); } p.cap = Math.ceil(list.length * 1.4) + 8; const im = (p.im = new THREE.InstancedMesh(p.geo, p.mat, p.cap)); im.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(p.cap * 3), 3); im.frustumCulled = false; im.castShadow = p.sh; im.userData.rail = t.kind === 'rail' || (t.kind === 'build' && /misc/.test(p.mat.name)) || (l === 1 && t.kind !== 'build' && t.kind !== 'tree'); if (im.userData.rail && this.q.lod < 0.7) im.castShadow = false; im.receiveShadow = true; im.matrixAutoUpdate = false; this.scene.add(im); }
      if (!p.im) continue; p.im.count = list.length; p.im.visible = list.length > 0; const A = p.im.instanceMatrix.array, C = p.im.instanceColor.array; for (let i = 0; i < list.length; i++) { A.set(list[i].m, i * 16); if (l === 2 && t.imp) { const m = list[i].m, j = i * 16, sx = Math.hypot(m[0], m[1], m[2]), sy = Math.hypot(m[4], m[5], m[6]); A[j] = A[j + 10] = sx; A[j + 5] = sy; A[j + 1] = A[j + 2] = A[j + 4] = A[j + 6] = A[j + 8] = A[j + 9] = 0; } C.set(list[i].c, i * 3); }
      p.im.instanceMatrix.needsUpdate = true; p.im.instanceColor.needsUpdate = true; } }); }
  }
}
