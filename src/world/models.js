// Загрузка моделей художника по manifest.json. Чего нет в манифесте — того просто нет в мире, заглушек не рисуем.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { MeshoptSimplifier } from 'three/addons/libs/meshopt_simplifier.module.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { attach } from '../render/shared.js';

export class Models {
  constructor() { this.l = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); this.m = {}; }
  async load(onp) {
    await MeshoptSimplifier.ready;
    this.man = await fetch('./models/manifest.json').then((r) => r.json()).catch(() => ({}));
    const jobs = []; for (const [k, v] of Object.entries(this.man)) { jobs.push([k, v.file, 0]); if (v.lod1) jobs.push([k, v.lod1, 1]); }
    let n = 0; await Promise.all(jobs.map(async ([k, f, l]) => {
      try { const g = await this.l.loadAsync('./models/' + f); g.scene.updateMatrixWorld(true); (this.m[k] ||= [])[l] = g.scene; } catch (e) { console.warn('модель', f, e.message); }
      onp?.(++n / jobs.length);
    }));
  }
  has(k) { return !!this.m[k]?.[0]; }
  names(re) { return Object.keys(this.m).filter((k) => re.test(k) && this.has(k)).sort(); }
  size(k) { return this.man[k]?.size || [1, 1, 1]; }
  // части модели, слитые по материалу — под InstancedMesh
  parts(k, l) {
    const root = this.m[k]?.[l]; if (!root) return null; const by = new Map();
    root.traverse((o) => { if (!o.isMesh) return; let g = o.geometry.clone(); for (const n of Object.keys(g.attributes)) { if (!['position', 'normal', 'uv', 'color'].includes(n)) g.deleteAttribute(n); else g.setAttribute(n, unpack(g.attributes[n])); }
      g.applyMatrix4(o.matrixWorld); if (g.index) g = g.toNonIndexed && g; const a = by.get(o.material) || []; a.push(g); by.set(o.material, a); });
    return [...by].map(([mat, gs]) => { const col = gs.some((g) => g.attributes.color); if (col) gs.forEach((g) => { if (!g.attributes.color) g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 3).fill(1), 3)); });
      if (gs.some((g) => !g.attributes.uv)) gs.forEach((g) => { if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); });
      return { mat, geo: gs.length > 1 ? mergeGeometries(gs) : gs[0] }; });
  }
}
// зеркало по X с правильным обходом граней
export function mirror(g) {
  const o = g.clone().scale(-1, 1, 1), n = o.attributes.position.count, I = o.index ? Array.from(o.index.array) : Array.from({ length: n }, (_, i) => i);
  for (let i = 0; i < I.length; i += 3) [I[i], I[i + 1]] = [I[i + 1], I[i]]; o.setIndex(I); return o;
}
// грубая версия для дали: те же вершины, меньше треугольников
export function coarse(g, k) {
  const p = g.attributes.position, n = p.count, src = g.index ? new Uint32Array(g.index.array) : Uint32Array.from({ length: n }, (_, i) => i); if (src.length < 240) return g;
  const [ix] = MeshoptSimplifier.simplify(src, p.array, 3, Math.floor(src.length * k / 3) * 3, 0.12, ['Permissive', 'Prune']); const o = new THREE.BufferGeometry();
  const map = new Int32Array(n).fill(-1), I = new Uint32Array(ix.length); let c = 0; for (let i = 0; i < ix.length; i++) { if (map[ix[i]] < 0) map[ix[i]] = c++; I[i] = map[ix[i]]; }
  for (const a in g.attributes) { const s = g.attributes[a], z = s.itemSize, d = new Float32Array(c * z); for (let i = 0; i < n; i++) if (map[i] >= 0) for (let j = 0; j < z; j++) d[map[i] * z + j] = s.array[i * z + j]; o.setAttribute(a, new THREE.BufferAttribute(d, z)); }
  o.setIndex(new THREE.BufferAttribute(I, 1)); return o;
}
function unpack(a) { // квантованные атрибуты → float, цвет всегда rgb
  const n = a.name === 'color' || a.itemSize === 4 ? 3 : a.itemSize, o = new Float32Array(a.count * n); const g = ['getX', 'getY', 'getZ'];
  for (let i = 0; i < a.count; i++) for (let k = 0; k < n; k++) o[i * n + k] = a[g[k]](i); return new THREE.BufferAttribute(o, n);
}
// материал пропса: плавное исчезновение по дальности, ветер и просвет листвы
export function propMaterial(src, far, height, imp) {
  const fol = /foliage|leaf|grass/i.test(src.name), m = src.clone(); 
  if (fol) { m.side = imp ? THREE.FrontSide : THREE.DoubleSide; m.alphaTest = m.alphaTest || (m.map ? 0.42 : 0); m.transparent = false; m.alphaToCoverage = false; m.roughness = Math.max(m.roughness, 0.75); m.metalness = 0; }
  if (/cliff/i.test(src.name)) m.side = THREE.DoubleSide;
  m.onBeforeCompile = (sh) => {
    attach(sh); sh.uniforms.uFar = far; if (imp) sh.uniforms.tNrm = { value: imp };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uFar,uTime,uWind; uniform vec3 uCam;' + (imp ? 'varying vec3 vRR;' : '')).replace('#include <begin_vertex>', `#include <begin_vertex>
#ifdef USE_INSTANCING
 vec3 io=instanceMatrix[3].xyz; ${imp ? 'vec2 dd=normalize(uCam.xz-io.xz); vRR=vec3(dd.y,0.,-dd.x); transformed=vRR*position.x+vec3(0.,position.y,0.);' : ''} float idd=distance(io.xz,uCam.xz); transformed*=1.-smoothstep(uFar*.86,uFar,idd);
 ${fol ? `{ float hh=clamp(position.y/${height.toFixed(2)},0.,1.); float ph=io.x*.31+io.z*.27; float gu=sin(uTime*.7+ph*.2)*.5+.5; vec2 sw=vec2(sin(uTime*1.3+ph),cos(uTime*1.05+ph*1.3))*(.35+.65*gu)*hh*hh*${Math.min(0.35, height * 0.028).toFixed(3)}; vec3 fl=sin(uTime*vec3(4.1,5.3,4.7)+position.yzx*5.+ph)*${Math.min(0.035, height * 0.012).toFixed(3)}*hh; transformed+=(vec3(sw.x,0.,sw.y)+fl)*uWind; }` : ''}
#endif`);
    if (imp) sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D tNrm; varying vec3 vRR;').replace('#include <normal_fragment_maps>', '{ vec3 q=texture(tNrm,vMapUv).xyz*2.-1.; q.y*=.6; q.z=abs(q.z)+.55; normal=normalize((viewMatrix*vec4(vRR*q.x+vec3(0.,q.y,0.)+vec3(-vRR.z,0.,vRR.x)*q.z,0.)).xyz); }');
    if (fol && m.map) sh.fragmentShader = sh.fragmentShader.replace('#include <alphatest_fragment>', '{ vec2 tx=vMapUv*vec2(textureSize(map,0)); float ml=.5*log2(max(dot(dFdx(tx),dFdx(tx)),dot(dFdy(tx),dFdy(tx)))+1e-6); diffuseColor.a*=1.+clamp(ml,0.,6.)*.28; }\n#include <alphatest_fragment>');
    if (fol && !imp) sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal=normalize(mix(normal,normalize(vViewPosition),.65*uNight));');
    if (fol) sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uSunC;').replace('#include <aomap_fragment>', `#include <aomap_fragment>
 { vec3 rd=normalize(vFogW-uCam); float tr=pow(max(dot(rd,normalize(uSun)),0.),3.); float front=dot(normal,(viewMatrix*vec4(uSun,0.)).xyz); reflectedLight.directDiffuse+=diffuseColor.rgb*vec3(.82,1.08,.42)*uSunC*(${imp ? '.012+.05*tr' : '.03+.12*tr'})*smoothstep(-.2,.06,uSun.y)*(1.-.5*clamp(front,0.,1.)); }`);
  };
  m.customProgramCacheKey = () => `prop${fol}${!!imp}${height.toFixed(2)}`;
  return m;
}
