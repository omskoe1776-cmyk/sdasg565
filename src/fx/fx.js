// Дым/пыль с подсветкой солнцем, искры, следы шин.
import * as THREE from 'three';
import { U, NOISE_GLSL, FOG_GLSL, pass, draw } from '../render/shared.js';
export class Fx {
  constructor(renderer, scene) {
    this.puff = new THREE.WebGLRenderTarget(256, 256, { depthBuffer: false, generateMipmaps: true, minFilter: 1008 });
    draw(renderer, pass(NOISE_GLSL + `void main(){ vec2 c=floor(vUv*2.), p=fract(vUv*2.)*2.-1.; float s=c.x+c.y*2.; float n=fbm2(p*2.3+s*17.), n2=fbm2(p*5.5+s*31.+n); float d=length(p)+(.5-n)*.75; float a=smoothstep(.86,.12,d)*(.55+.6*n2); vec2 g=vec2(fbm2(p*2.6+s*17.+vec2(.12,0.))-fbm2(p*2.6+s*17.-vec2(.12,0.)),fbm2(p*2.6+s*17.+vec2(0.,.12))-fbm2(p*2.6+s*17.-vec2(0.,.12))); o=vec4((p*.5-g*1.6)*.5+.5,n2,clamp(a,0.,1.)*smoothstep(1.,.8,length(p))); }`), this.puff);
    const N = (this.N = 360), q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); q.setIndex([0, 1, 2, 0, 2, 3]);
    this.a = new Float32Array(N * 4); this.b = new Float32Array(N * 4); this.aA = new THREE.InstancedBufferAttribute(this.a, 4); this.bA = new THREE.InstancedBufferAttribute(this.b, 4); q.setAttribute('iA', this.aA); q.setAttribute('iB', this.bA); q.instanceCount = 0; this.g = q; this.p = []; this.free = 0;
    this.m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...U, tP: { value: this.puff.texture }, uHead: { value: 0 } },
      vertexShader: `in vec4 iA,iB; out vec2 u,c; out vec4 vB; out vec3 wp; out float vh; void main(){  float an=iB.z; vec2 p=mat2(cos(an),sin(an),-sin(an),cos(an))*position.xy; u=position.xy*.5+.5; c=p; vB=iB; vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), up=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); wp=iA.xyz+(r*p.x+up*p.y)*iA.w; vh=wp.y-(iA.y-fract(iB.w)*16.); gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.); }`,
      fragmentShader: `precision highp float; in vec2 u,c; in vec4 vB; in vec3 wp; in float vh; out vec4 o; uniform sampler2D tP; uniform vec3 uSunC; uniform float uHead; ${FOG_GLSL} void main(){ float s=floor(vB.w); vec2 q=(u+vec2(mod(s,2.),floor(s/2.)))*.5; vec4 t=texture(tP,q); float a=t.a*vB.x*smoothstep(0.,.75,vh); if(a<.004) discard; float an=vB.z; vec2 n=mat2(cos(an),sin(an),-sin(an),cos(an))*(t.xy*2.-1.);
 vec3 rd=normalize(wp-uCam); vec3 L=normalize(uSun); vec2 ls=(viewMatrix*vec4(L,0.)).xy; float back=pow(max(dot(rd,L),0.),6.); float li=.42+.5*dot(n,ls)+back*1.3*(1.-.6*t.a);
 vec3 al=mix(vec3(.80,.79,.77),vec3(.50,.39,.27),vB.y); vec3 amb=skyLut(vec3(0,1,0))*1.4+skyLut(normalize(vec3(rd.x,.2,rd.z)))*.7; vec3 col=al*(amb*(.7+.3*t.b)+uSunC*max(li,.04)*.33*smoothstep(-.06,.05,uSun.y)+vec3(1.,.8,.55)*uHead*.35); o=vec4(applyFog(col,wp,1.)*a,a); }` });
    this.mesh = new THREE.Mesh(q, this.m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 8; scene.add(this.mesh);
    // искры
    const S = (this.S = 90), sg = new THREE.BufferGeometry(); this.sp = new Float32Array(S * 6); this.sl = []; sg.setAttribute('position', new THREE.BufferAttribute(this.sp, 3)); this.sg = sg; sg.setDrawRange(0, 0);
    this.sm = new THREE.LineSegments(sg, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uE: { value: 1 } }, vertexShader: 'void main(){ gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: 'precision highp float; out vec4 o; uniform float uE; void main(){ o=vec4(vec3(1.,.55,.18)*uE,1.); }' })); this.sm.frustumCulled = false; this.sm.renderOrder = 9; scene.add(this.sm);
    // следы
    const K = (this.K = 700), kg = new THREE.BufferGeometry(); this.kp = new Float32Array(K * 2 * 4 * 3); this.ka = new Float32Array(K * 2 * 4 * 2); const I = []; for (let i = 0; i < K * 2; i++) { const a = i * 4; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    kg.setAttribute('position', new THREE.BufferAttribute(this.kp, 3)); kg.setAttribute('aA', new THREE.BufferAttribute(this.ka, 2)); kg.setIndex(I); this.kg = kg; this.ki = 0; this.kl = [null, null];
    this.km = new THREE.Mesh(kg, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, side: 2, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, uniforms: { ...U }, vertexShader: 'in vec2 aA; out vec2 a; out vec3 w; void main(){ a=aA; w=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: `precision highp float; in vec2 a; in vec3 w; out vec4 o; ${NOISE_GLSL}${FOG_GLSL} void main(){ float e=smoothstep(1.,.55,abs(a.y)); float n=.6+.4*vn(w.xz*7.); vec3 c=applyFog(vec3(.004),w,1.); o=vec4(c,a.x*e*n*.78); }` })); this.km.frustumCulled = false; this.km.renderOrder = 1; scene.add(this.km);
  }
  clear() { this.p.length = 0; this.sl.length = 0; this.kp.fill(0); this.ka.fill(0); this.kl = [null, null]; this.kg.attributes.position.needsUpdate = this.kg.attributes.aA.needsUpdate = true; }
  smoke(x, y, z, vx, vy, vz, size, life, alpha, dust) { if (this.p.length >= this.N) this.p.shift(); this.p.push({ x, y, z, vx, vy, vz, size, life, t: 0, alpha, dust, r: Math.random() * 6.28, w: (Math.random() - 0.5) * 1.6, k: (Math.random() * 4) | 0, g: y - 0.05 }); }
  sparks(x, y, z, vx, vz, n) { for (let i = 0; i < n && this.sl.length < this.S; i++) this.sl.push({ x, y: y + Math.random() * 0.4, z, vx: vx * (0.5 + Math.random() * 0.6) + (Math.random() - 0.5) * 7, vy: 1 + Math.random() * 5, vz: vz * (0.5 + Math.random() * 0.6) + (Math.random() - 0.5) * 7, t: 0.25 + Math.random() * 0.5 }); }
  skid(w, x, y, z, nx, nz, a) {
    const L = this.kl[w]; if (a <= 0.02) { this.kl[w] = null; return; } if (!L) { this.kl[w] = { x, y, z, nx, nz, a }; return; } if (Math.hypot(x - L.x, z - L.z) < 0.35) return;
    const i = (this.ki++ % (this.K * 2)) * 12, W = 0.12, P = this.kp, A = this.ka, j = (i / 3) * 2; const put = (o, q, sg) => { P[i + o] = q.x + q.nx * W * sg; P[i + o + 1] = q.y + 0.012; P[i + o + 2] = q.z + q.nz * W * sg; };
    const c = { x, y, z, nx, nz, a }; put(0, L, -1); put(3, L, 1); put(6, c, -1); put(9, c, 1); A.set([L.a, -1, L.a, 1, a, -1, a, 1], j); this.kl[w] = c; this.kd = true;
  }
  update(dt, cam, expo, head) {
    const P = this.p; for (let i = P.length - 1; i >= 0; i--) { const p = P[i]; p.t += dt; if (p.t > p.life) { P.splice(i, 1); continue; } const d = Math.exp(-2.1 * dt); p.vx = p.vx * d + 0.5 * dt; p.vz = p.vz * d; p.vy = p.vy * d + 0.35 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.r += p.w * dt; }
    const c = cam.position, o = P.map((p) => [-((p.x - c.x) ** 2 + (p.z - c.z) ** 2), p]).sort((a, b) => a[0] - b[0]); let n = 0;
    for (const [d, p] of o) { const k = p.t / p.life, i = n++ * 4, s = p.size * (0.35 + 1.9 * Math.sqrt(k)); this.a.set([p.x, p.y + s * 0.42, p.z, s], i); const top = Math.min(0.99, Math.max(0, p.y + s * 0.42 - p.g) / 16); this.b.set([p.alpha * Math.min(1, k * 9) * (1 - k) ** 1.5 * Math.min(1, Math.max(0, (-d - 3) / 14)), p.dust, p.r, p.k + top], i); }
    this.g.instanceCount = n; this.aA.needsUpdate = this.bA.needsUpdate = true; this.m.uniforms.uHead.value = head;
    let m = 0; for (let i = this.sl.length - 1; i >= 0; i--) { const s = this.sl[i]; s.t -= dt; if (s.t <= 0) { this.sl.splice(i, 1); continue; } s.vy -= 11 * dt; s.x += s.vx * dt; s.y += s.vy * dt; s.z += s.vz * dt; this.sp.set([s.x, s.y, s.z, s.x - s.vx * 0.022, s.y - s.vy * 0.022, s.z - s.vz * 0.022], m++ * 6); }
    this.sg.setDrawRange(0, m * 2); this.sg.attributes.position.needsUpdate = true; this.sm.material.uniforms.uE.value = 9 / expo * 0.6;
    if (this.kd) { this.kd = false; this.kg.attributes.position.needsUpdate = this.kg.attributes.aA.needsUpdate = true; }
  }
  // дым из-под задних колёс для машины c
  car(c, dt, night) {
    const s = c.slip, on = c.drift && s > 0.16 && c.V > 10, fx = Math.sin(c.yaw), fz = Math.cos(c.yaw), vx = Math.sin(c.dir) * c.V, vz = Math.cos(c.dir) * c.V;
    for (const w of [0, 1]) { const sd = w ? -1 : 1, x = c.x - fx * 1.25 + fz * 0.72 * sd, z = c.z - fz * 1.25 - fx * 0.72 * sd, off = Math.abs(c.v) > 5.7;
      this.skid(w, x, c.y, z, Math.cos(c.dir), -Math.sin(c.dir), on ? Math.min(1, s * 1.7) : c.hand ? 0.4 : 0);
      this.acc = (this.acc || 0) + dt * (on ? 34 + 70 * s : off ? 26 : 0); while (this.acc > 1) { this.acc -= 1; this.smoke(x + (Math.random() - 0.5) * 0.4, c.y + 0.05, z + (Math.random() - 0.5) * 0.4, vx * 0.26 + (Math.random() - 0.5) * 2.4, 0.5 + Math.random() * 1.1, vz * 0.26 + (Math.random() - 0.5) * 2.4, 0.62 + Math.random() * 0.5, on ? 1.1 + Math.random() * 1.3 : 0.9, on ? Math.min(0.5, 0.16 + s * 0.5) : 0.2, off ? 1 : 0.12); } }
    if (c.scrape > 0.7 && c.V > 12) this.sparks(c.x - Math.cos(c.dir) * c.hitSide * 0.95, c.y + 0.4, c.z + Math.sin(c.dir) * c.hitSide * 0.95, vx * 0.7, vz * 0.7, c.hit ? 26 : 2);
  }
}
