// Море: радиальная сетка за камерой, спектр волн в текстуре (наклоны + дисперсия), дорожка солнца, цвет по глубине, пена.
import * as THREE from 'three';
import { U, NOISE_GLSL, FOG_GLSL, pass, draw } from '../render/shared.js';
import { CLOUD_GLSL } from './sky.js';
import { rng } from './noise.js';
export class Sea {
  constructor(renderer, scene) {
    this.r = renderer; this.scene = scene;
    const r = rng(5); let w = '';
    for (let i = 0; i < 46; i++) {
      const k = 1.5 + Math.pow(r(), 1.6) * 34, a = (r() - 0.5) * 2.5 + 0.5, x = Math.round(k * Math.cos(a)), y = Math.round(k * Math.sin(a)), kk = Math.hypot(x, y) || 1, am = 0.075 / Math.pow(kk, 1.02);
      w += `W(vec2(${x}.,${y}.),${am.toFixed(5)},${(r() * 6.283).toFixed(3)});`;
    }
    this.wave = new THREE.WebGLRenderTarget(512, 512, { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: 1000, wrapT: 1000 });
    this.wave.texture.anisotropy = 8;
    draw(renderer, pass(`vec2 S=vec2(0.); float H=0.; void W(vec2 k,float a,float p){ float t=dot(k,vUv)*6.2831853+p; H+=a*sin(t); S+=k*a*6.2831853*cos(t)*.42; } void main(){ ${w} o=vec4(S*.35,H,dot(S,S)*.1225); }`), this.wave);
    this.shore = new THREE.WebGLRenderTarget(512, 512, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter });
    this.sc = new THREE.OrthographicCamera(-450, 450, 450, -450, 1, 1200); this.sc.layers.set(1); this.sc.up.set(0, 0, 1);
    this.sm = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, vertexShader: 'out float h; void main(){ vec4 w=modelMatrix*vec4(position,1.); h=w.y; gl_Position=projectionMatrix*viewMatrix*w; }', fragmentShader: 'precision highp float; in float h; out vec4 o; void main(){ o=vec4(h,0.,0.,1.); }' });
    this.sPos = new THREE.Vector3(1e9, 0, 0);
    const NR = 90, NA = 160, P = [], I = [];
    for (let i = 0; i <= NR; i++) { const R = i ? 1.5 * Math.pow(1.105, i) + i * 0.6 : 0; for (let j = 0; j <= NA; j++) { const a = j / NA * Math.PI * 2; P.push(Math.cos(a) * R, 0, Math.sin(a) * R); } }
    for (let i = 0; i < NR; i++) for (let j = 0; j < NA; j++) { const a = i * (NA + 1) + j; I.push(a, a + 1, a + NA + 1, a + 1, a + NA + 2, a + NA + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
    this.mat = new THREE.ShaderMaterial({
      glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { ...U, tW: { value: this.wave.texture }, tS: { value: this.shore.texture }, uS: { value: new THREE.Vector3() } },
      vertexShader: `out vec3 wp; uniform sampler2D tW; uniform float uTime; uniform vec3 uCam; void main(){ wp=(modelMatrix*vec4(position,1.)).xyz; float d=length(wp.xz-uCam.xz); float f=1./(1.+d*.012);
 wp.y+=f*2.2*(textureLod(tW,wp.xz/70.+uTime*vec2(.012,.007),2.).z+.6*textureLod(tW,wp.zx/43.-uTime*vec2(.011,.01),2.).z); gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.); }`,
      fragmentShader: `precision highp float; in vec3 wp; out vec4 o; uniform sampler2D tW,tS; uniform vec3 uS,uSunC,uMoon; uniform float uTime,uNight;
${NOISE_GLSL}${CLOUD_GLSL}${FOG_GLSL}
void main(){ vec3 V=uCam-wp; float d=length(V); V/=d; float t=uTime;
 vec4 a=texture(tW,wp.xz/61.+t*vec2(.011,.008)), b=texture(tW,wp.zx/19.-t*vec2(.021,.016)), c=texture(tW,(mat2(.8,.6,-.6,.8)*wp.xz)/6.3+t*vec2(.05,.03)), e=texture(tW,(mat2(.6,.8,-.8,.6)*wp.xz)/410.+t*.002);
 float gust=.55+.8*fbm2(wp.xz/170.+t*.01); vec2 S=(a.xy*.5+b.yx*.42+c.xy*.38*gust+e.xy*.22)*.62;
 float var=(max(a.w-dot(a.xy,a.xy),0.)*.25+max(b.w-dot(b.xy,b.xy),0.)*.18+max(c.w-dot(c.xy,c.xy),0.)*.145*gust*gust+max(e.w-dot(e.xy,e.xy),0.)*.05)*.385;
 vec2 su=(wp.xz-uS.xy)/900.+.5; su.x=1.-su.x; float inb=step(abs(su.x-.5),.495)*step(abs(su.y-.5),.495); float gh=mix(-14.,texture(tS,su).r,inb); float dep=max(wp.y-gh,0.); 
 S*=smoothstep(-.2,3.5,dep)*.75+.25;
 vec3 N=normalize(vec3(-S.x,1.,-S.y)); if(dot(N,V)<.02) N=normalize(N+V*(.02-dot(N,V)));
 float al=clamp(sqrt(var*2.+.0009),.03,.6), nv=max(dot(N,V),.001); float F=.02+.98*pow(1.-nv,5.*exp(-2.2*al))/(1.+14.*al*al);
 vec3 R=reflect(-V,N); R.y=abs(R.y)+al*.22; R=normalize(R); float ca; vec3 refl=skyCloud(R,1.+al*8.,ca);
 vec3 L=uSun; vec3 H=normalize(V+L); float nh=max(dot(N,H),0.), nl=max(dot(N,L),0.), a2=max(al*al*.55,.0012); float D=a2/(3.14159*pow(nh*nh*(a2-1.)+1.,2.)); float G=.25/mix(nl*nv+.02,1.,al*.5);
 vec3 spec=uSunC*min(D*G*nl,60.)*(.02+.98*pow(1.-max(dot(V,H),0.),5.));
 vec3 Lm=uMoon, Hm=normalize(V+Lm); float nm=max(dot(N,Hm),0.); spec+=uNight*vec3(.6,.75,1.)*.035*min(a2/(3.14159*pow(nm*nm*(a2-1.)+1.,2.))*.25,25.);
 vec3 amb=skyLut(vec3(0.,1.,0.))*2.4+uSunC*max(L.y,0.)*.55+skyLut(normalize(vec3(L.x,.25,L.z)))*.35;
 vec3 deep=vec3(.006,.055,.082), shal=vec3(.075,.33,.31); float k=1.-exp(-dep*.23); vec3 sand=vec3(.36,.31,.21); vec3 body=mix(mix(shal,deep,1.-exp(-dep*.11)),sand,exp(-dep*1.1)*.75);
 body+=vec3(.01,.09,.08)*max(0.,a.z+b.z)*1.6*pow(max(dot(-V,normalize(vec3(L.x,0.,L.z))),0.),2.);
 vec3 col=body*amb*.5; col=col*(1.-F)+refl*F+spec;
 // пена
 float fn=fbm2(wp.xz*.7+t*vec2(.12,.05)), fn2=fbm2(wp.xz*2.6-t*.1); float ph=dep*2.1-t*.55+fn*3.2; float band=pow(.5+.5*sin(ph),5.)*smoothstep(3.6,.4,dep); float foam=max(smoothstep(1.25,.1,dep+fn*.9-.3),band*.85)*smoothstep(.36,.62,fn2+.14*fn);
 float cap=smoothstep(.34,.6,(a.z*3.+b.z*2.4)*gust)*smoothstep(.45,.7,fn2)*.6*exp(-d*.0022); foam=clamp(foam+cap,0.,1.)*(1.-smoothstep(300.,1500.,d)); foam*=inb;
 col=mix(col,vec3(.82,.84,.84)*(amb*.45+uSunC*max(dot(vec3(0,1,0),L)+.15,0.)*.28),foam*.85);
 o=vec4(applyFog(col,wp,1.),1.); }`,
    });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 2; scene.add(this.mesh);
  }
  update(cam, fx, fz, terrainDirty) {
    this.mesh.position.set(cam.x, 0, cam.z);
    const cx = Math.round(fx / 8) * 8, cz = Math.round(fz / 8) * 8;
    if (terrainDirty || Math.hypot(cx - this.sPos.x, cz - this.sPos.z) > 90) {
      this.sPos.set(cx, 0, cz); this.mat.uniforms.uS.value.set(cx, cz, 0);
      this.sc.position.set(cx, 800, cz); this.sc.lookAt(cx, 0, cz); this.sc.updateMatrixWorld();
      const s = this.scene, r = this.r, bg = r.getClearColor(new THREE.Color()), sh = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
      s.overrideMaterial = this.sm; r.setRenderTarget(this.shore); r.setClearColor(new THREE.Color(-14, 0, 0), 1); /* где берега нет — глубина */ r.clear(); r.render(s, this.sc); s.overrideMaterial = null; r.setRenderTarget(null); r.setClearColor(bg); r.shadowMap.autoUpdate = sh;
    }
  }
}
