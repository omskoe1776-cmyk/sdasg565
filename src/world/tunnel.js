// Обделка тоннеля, торцевые стены и лампы. Порталы — модель художника.
import * as THREE from 'three';
import { U, attach, NOISE_GLSL } from '../render/shared.js';
const W = 7.95, H0 = 2.7, H1 = 6.9; // полуширина, высота прямой стены, замок свода
const arch = (v) => H0 + (H1 - H0) * Math.sqrt(Math.max(0, 1 - (v / W) ** 2));
export class Tunnels {
  constructor(scene, tex) {
    this.scene = scene; this.m = new Map();
    this.mat = new THREE.MeshStandardMaterial({ roughness: 0.85, side: THREE.DoubleSide });
    this.mat.onBeforeCompile = (sh) => {
      attach(sh); sh.uniforms.tS = { value: tex.stone_c }; sh.uniforms.tN = { value: tex.stone_n };
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aT; varying vec4 vT; varying vec3 vNw;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvT=aT; vNw=normal;');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D tS,tN; uniform vec3 uTun; varying vec4 vT; varying vec3 vNw; ${NOISE_GLSL}`)
        .replace('#include <map_fragment>', `float s=vT.x, l=vT.y, in_=vT.z; vec2 q=vec2(s,l)/3.4; vec3 c=texture(tS,q).rgb; vec3 n0=texture(tN,q).xyz; float st=fbm2(vec2(s/2.2,l/9.)), rb=smoothstep(.5,.0,abs(fract(s/8.)*8.-4.)-.25);
 vec3 con=mix(vec3(.34,.32,.29),vec3(.44,.42,.38),st)*(.82+.25*fbm2(vec2(s,l)*3.)); con*=1.-.5*smoothstep(.5,.75,fbm2(vec2(s/1.1,l/14.)+4.)); con=mix(con,vec3(.62,.58,.5)*(.7+.4*st),step(l,1.25)*.7); con*=1.-.45*line0(l-1.25)-.35*line0(fract(s/8.)*8.-4.);
 float h=vT.w; diffuseColor.rgb=mix(c*vec3(1.02,.94,.82)*(.7+.5*st),con,in_)*(.55+.45*smoothstep(0.,1.,h));`)
        .replace('#include <normal_fragment_maps>', 'normal=normalize(normal+(viewMatrix*vec4((n0.x*2.-1.)*.5*(1.-in_),(n0.y*2.-1.)*.5*(1.-in_),0.,0.)).xyz);')
        .replace('#include <aomap_fragment>', `float a_=min(s-uTun.x,uTun.y-s), tk=in_*smoothstep(-4.,24.,a_); reflectedLight.indirectDiffuse*=1.-.97*tk; reflectedLight.indirectSpecular*=1.-tk; gVis=1.-tk;
 float p=(fract((s-uTun.x)/16.)-.5)*16.; reflectedLight.indirectDiffuse+=in_*diffuseColor.rgb*vec3(1.,.55,.2)*uTun.z*(exp(-p*p/22.)*(.35+.9*smoothstep(1.,9.,l)))*smoothstep(0.,6.,a_);`);
      sh.fragmentShader = sh.fragmentShader.replace('void main() {', 'float line0(float x){ return 1.-smoothstep(.02,.02+fwidth(x)+.02,abs(x)); }\nvoid main() {');
    };
    this.lamp = new THREE.MeshBasicMaterial({ color: new THREE.Color(16, 8.6, 3.2), fog: true }); this.lamp.onBeforeCompile = (sh) => attach(sh);
  }
  clear() { for (const g of this.m.values()) this.drop(g); this.m.clear(); }
  drop(g) { this.scene.remove(g); g.traverse((o) => o.geometry?.dispose()); }
  update(track, s) {
    let cur = null;
    for (const c of track.sections) if (c.type === 'tunnel') { const near = c.s1 > s - 60 && c.s0 < s + 900; if (near && !this.m.has(c.i)) { const g = this.build(track, c); this.m.set(c.i, g); this.scene.add(g); } if (near && !cur) cur = c; if (!near && this.m.has(c.i)) { this.drop(this.m.get(c.i)); this.m.delete(c.i); } }
    if (cur) U.uTun.value.set(cur.s0, cur.s1, 2.1); else U.uTun.value.set(-1e6, -1e6, 0);
  }
  build(track, c) {
    const P = [], N = [], T = [], I = [], q = {}, f = {}, G = new THREE.Group(); const prof = [[-W, 0]]; for (let i = 0; i <= 14; i++) { const a = Math.PI * (1 - i / 14); prof.push([Math.cos(a) * W, H0 + Math.sin(a) * (H1 - H0)]); } prof.push([W, 0]);
    const np = prof.length, len = []; let L = 0; prof.forEach((p, i) => { if (i) L += Math.hypot(p[0] - prof[i - 1][0], p[1] - prof[i - 1][1]); len.push(L); });
    const n = (c.s1 - c.s0) / 4;
    for (let i = 0; i <= n; i++) { const s = c.s0 + i * 4; track.frame(s, f); prof.forEach(([v, h], j) => { track.pos(s, v, q); P.push(q.x, f.y - 0.15 + h, q.z); const a = prof[Math.max(0, j - 1)], b = prof[Math.min(np - 1, j + 1)]; let nv = b[1] - a[1], ny = -(b[0] - a[0]); const l = Math.hypot(nv, ny); nv /= l; ny /= l; N.push(-Math.cos(f.h) * nv, ny, Math.sin(f.h) * nv); T.push(s, Math.min(len[j], L - len[j]), 1, 1); if (i < n && j < np - 1) { const k = i * np + j; I.push(k, k + 1, k + np, k + 1, k + np + 1, k + np); } }); }
    // торцы: от открытого профиля до насыпи, с проёмом под свод
    for (const [s, sg] of [[c.s0, -1], [c.s1, 1]]) {
      track.frame(s, f); const b0 = P.length / 3, V = []; for (let v = -24; v <= 24; v += 1) V.push(v); V.push(-W, W); V.sort((a, b) => a - b); const s2 = s - sg * 0.02;
      V.forEach((v, i) => { track.pos(s, v, q); const op = track.ground(s2, v, q.x, q.z, false) - 0.4, hi = Math.max(op, track.ground(s2, v, q.x, q.z, true) + 0.12), lo = Math.abs(v) < W ? f.y - 0.15 + arch(v) : op, nn = [Math.sin(f.h) * sg, 0, Math.cos(f.h) * sg];
        P.push(q.x, Math.min(lo, hi), q.z, q.x, hi, q.z); N.push(...nn, ...nn); T.push(v, lo - f.y, 0, Math.abs(v) < W ? 1 : 0, v, hi - f.y, 0, 1); if (i < V.length - 1) { const k = b0 + i * 2; I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } });
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aT', new THREE.Float32BufferAttribute(T, 4)); g.setIndex(I); const m = new THREE.Mesh(g, this.mat); m.receiveShadow = true; G.add(m);
    // светильники
    const cnt = Math.floor((c.s1 - c.s0) / 16), lm = new THREE.InstancedMesh(new THREE.BoxGeometry(0.32, 0.1, 1.5), this.lamp, cnt * 2), M = new THREE.Matrix4(); let k = 0;
    for (let i = 0; i < cnt; i++) for (const v of [-3.2, 3.2]) { const s = c.s0 + 8 + i * 16; track.frame(s, f); track.pos(s, v, q); M.makeRotationY(f.h).setPosition(q.x, f.y - 0.3 + arch(v), q.z); lm.setMatrixAt(k++, M); } lm.frustumCulled = false; G.add(lm); return G;
  }
}
