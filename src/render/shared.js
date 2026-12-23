// Общие uniform'ы и единая воздушная перспектива для всех материалов.
import * as THREE from 'three';
const v3 = (x = 0, y = 0, z = 0) => ({ value: new THREE.Vector3(x, y, z) });
export const U = {
  uSky: { value: null }, uCloud: { value: null }, uCloudB: { value: null }, uCloudMix: { value: 0 },
  uSun: v3(0, 0.2, 1), uSunC: v3(1, 1, 1), uCloudC: v3(1, 1, 1), uMoon: v3(0.3, 0.6, -0.5),
  uFog: { value: new THREE.Vector4(1 / 2600, 90, 1, 0) }, uTime: { value: 0 }, uNight: { value: 0 }, uWind: { value: 1 },
  uCam: v3(), uSunVis: { value: 1 },
  uPool: { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, 0, 1, 0)) }, uBlob: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, 0, 0, 0)) }, uTun: { value: new THREE.Vector3(-1e6, -1e6, 0) },
};
export const SKY_GLSL = /* glsl */`
#ifndef SKYFN
#define SKYFN
uniform sampler2D uSky; uniform vec3 uSun;
vec3 skyLut(vec3 d){
  float el = asin(clamp(d.y,-1.,1.)); float v = .5+.5*sign(el)*sqrt(abs(el)/1.5707963);
  vec2 a = normalize(d.xz+vec2(1e-5,0.)), b = normalize(uSun.xz);
  return textureLod(uSky, vec2(acos(clamp(dot(a,b),-1.,1.))/3.14159265, clamp(v,.004,.996)), 0.).rgb;
}
#endif
`;
export const FOG_GLSL = SKY_GLSL + /* glsl */`
uniform vec4 uFog; uniform vec3 uCam;
vec3 applyFog(vec3 c, vec3 wp, float vis){
  vec3 r = wp-uCam; float d = length(r); vec3 rd = r/max(d,1e-3);
  float hm = max(0.,.5*(wp.y+uCam.y));
  float dens = uFog.x*(.35+.65*exp(-hm/uFog.y))*d;
  vec3 T = exp(-dens*vec3(.72,1.,1.42));
  vec3 L = skyLut(normalize(vec3(rd.x, max(rd.y,0.)*.6+.035, rd.z)));
  return c*T + L*(1.-T)*mix(1.,vis,exp(-d*.02))*uFog.z;
}`;
const C = THREE.ShaderChunk;
C.fog_pars_vertex = `#ifdef USE_FOG\nvarying vec3 vFogW;\n#endif`;
C.fog_vertex = `#ifdef USE_FOG
 vec4 fogW = vec4(transformed,1.);
 #ifdef USE_INSTANCING
  fogW = instanceMatrix*fogW;
 #endif
 vFogW = (modelMatrix*fogW).xyz;
#endif`;
C.fog_pars_fragment = `#ifdef USE_FOG\nvarying vec3 vFogW;\nfloat gVis = 1.;\n${FOG_GLSL}\nuniform vec4 uPool[8]; uniform float uNight;\nvec3 pools(vec3 w){ vec3 s=vec3(0.); for(int i=0;i<8;i++){ vec4 q=uPool[i]; if(q.w<=0.) continue; vec2 d=(w.xz-q.xy)/q.z; s+=q.w*exp(-dot(d,d)*2.6); } return s*vec3(1.,.68,.36); }\n#endif`;
C.fog_fragment = `#ifdef USE_FOG\n if(uNight>.02) gl_FragColor.rgb += diffuseColor.rgb*pools(vFogW);\n gl_FragColor.rgb = applyFog(gl_FragColor.rgb, vFogW, gVis);\n#endif`;
export const attach = (sh) => { for (const k in U) sh.uniforms[k] = U[k]; };
// по умолчанию любой встроенный материал получает общие uniform'ы
THREE.Material.prototype.onBeforeCompile = function (sh) { attach(sh); };

const tri = new THREE.BufferGeometry();
tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), sc = new THREE.Scene(), mesh = new THREE.Mesh(tri);
mesh.frustumCulled = false; sc.add(mesh);
export const FS_V = `out vec2 vUv; void main(){ vUv = position.xy*.5+.5; gl_Position = vec4(position.xy,1.,1.); }`;
export function pass(frag, uniforms = {}, o = {}) {
  return new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: FS_V, fragmentShader: `precision highp float; precision highp sampler3D; in vec2 vUv; out vec4 o;\n` + frag, uniforms, depthTest: false, depthWrite: false, ...o });
}
export function draw(renderer, mat, target, layer) {
  mesh.material = mat; const p = renderer.autoClear; renderer.autoClear = false;
  renderer.setRenderTarget(target, layer); renderer.render(sc, cam); renderer.autoClear = p;
}
export const fsGeometry = tri;
export const NOISE_GLSL = /* glsl */`
float h21(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec2 h22(vec2 p){ vec3 q = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973)); q += dot(q,q.yzx+33.33); return fract((q.xx+q.yz)*q.zy); }
float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float fbm2(vec2 p){ float s=0.,a=.5; for(int i=0;i<4;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p+7.1; a*=.5; } return s/.94; }`;
