// Дальние деревья: модель художника один раз снимается в атлас (цвет + нормаль), дальше рисуются два треугольника с живым светом.
import * as THREE from 'three';
export function bake(r, parts, size) {
  const w = Math.max(size[0], size[2]) * 1.06, h = size[1] * 1.04, H = 256, W = Math.max(64, Math.round((H * w) / h / 32) * 32), sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-w / 2, w / 2, h, 0, 0.1, 60); cam.position.set(0, 0, 30); const out = [];
  const old = r.getRenderTarget(), cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha(), am = r.info.autoReset;
  for (const mode of [0, 1]) {
    const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: 4 }); sc.clear();
    for (const p of parts) { const m = p.mat; sc.add(new THREE.Mesh(p.geo, new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexColors: !!p.geo.attributes.color, uniforms: { t: { value: m.map }, c: { value: m.color }, k: { value: m.map ? 1 : 0 } },
      vertexShader: 'varying vec2 u; varying vec3 n,vc; void main(){ u=uv; n=normal; vc=vec3(1.);\n#ifdef USE_COLOR\n vc=color.rgb;\n#endif\n gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `uniform sampler2D t; uniform vec3 c; uniform float k; varying vec2 u; varying vec3 n,vc; void main(){ vec4 q=mix(vec4(1.),texture2D(t,u),k); if(q.a<.4) discard; gl_FragColor=${mode ? 'vec4(normalize(n)*.5+.5,1.)' : 'vec4(q.rgb*c*vc,1.)'}; }` }))); }
    r.setRenderTarget(rt); r.setClearColor(mode ? 0x80a0e0 : 0x26301a, 0); r.clear(); const s = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.render(sc, cam); r.shadowMap.autoUpdate = s; out.push(rt.texture); sc.traverse((o) => o.material?.dispose());
  }
  r.setRenderTarget(old); r.setClearColor(cc, ca); r.info.autoReset = am;
  const geo = new THREE.PlaneGeometry(w, h); geo.translate(0, h / 2, 0); const mat = new THREE.MeshStandardMaterial({ name: 'foliage_far', map: out[0], alphaTest: 0.4, roughness: 0.9 }); return { geo, mat, nrm: out[1] };
}
