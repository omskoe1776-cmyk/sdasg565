// Небо: таблица рассеяния (Рэлей + Ми + озон), объёмные облака в панораме (обновляются по полосам), звёзды, луна, IBL.
import * as THREE from 'three';
import { U, SKY_GLSL, NOISE_GLSL, pass, draw, fsGeometry } from '../render/shared.js';
import { clamp, lerp, smooth } from './noise.js';

const RG = 6360, RT = 6430, BR = [5.802e-3, 13.558e-3, 33.1e-3], BM = 5.2e-3, BMA = 0.7e-3, BO = [0.65e-3, 1.881e-3, 0.085e-3];
export const E0 = 20;
export const AZ = -0.42; // азимут солнца от +Z в сторону моря (−X)
const dens = (h) => [Math.exp(-h / 8), Math.exp(-h / 1.2), Math.max(0, 1 - Math.abs(h - 25) / 15)];
export function transmittance(el, h0 = 0.05) {
  const y = Math.sin(el), r0 = RG + h0, b = r0 * y, disc = b * b - (r0 * r0 - RT * RT), L = -b + Math.sqrt(disc), N = 40, o = [0, 0, 0];
  let low = 1e9;
  for (let i = 0; i < N; i++) {
    const t = L * ((i + 0.5) / N) ** 2, dt = L * (2 * i + 1) / (N * N), h = Math.sqrt(r0 * r0 + t * t + 2 * r0 * t * y) - RG, d = dens(Math.max(0, h));
    low = Math.min(low, h); o[0] += d[0] * dt; o[1] += d[1] * dt; o[2] += d[2] * dt;
  }
  const sh = smooth(-1.5, 0.3, low);
  return BR.map((b, i) => Math.exp(-(b * o[0] + (BM + BMA) * o[1] + BO[i] * o[2])) * sh);
}
const LUT_F = /* glsl */`
uniform vec3 uSunD; uniform float uFloor;
const float RG=6360., RT=6430.; const vec3 BR=vec3(5.802e-3,13.558e-3,33.1e-3), BO=vec3(.65e-3,1.881e-3,.085e-3); const float BM=${BM}, BMA=${BMA};
vec3 dn(float h){ return vec3(exp(-h/8.),exp(-h/1.2),max(0.,1.-abs(h-25.)/15.)); }
vec3 ext(vec3 o){ return BR*o.x+(BM+BMA)*o.y+BO*o.z; }
vec3 sunOD(vec3 p, out float low){ float b=dot(p,uSunD), L=-b+sqrt(b*b-dot(p,p)+RT*RT); vec3 o=vec3(0.); low=1e9;
 for(int i=0;i<10;i++){ float f=(float(i)+.5)/10.; float h=length(p+uSunD*L*f*f)-RG; low=min(low,h); o+=dn(max(h,0.))*L*2.*f/10.; } return o; }
void main(){
 float az=vUv.x*3.14159265, e=vUv.y*2.-1., el=sign(e)*e*e*1.5707963;
 float below=smoothstep(0.,-.25,el); el=max(el,.002);
 vec3 d=vec3(sin(az)*cos(el),sin(el),cos(az)*cos(el));
 vec3 p0=vec3(0.,RG+.15,0.); float b=dot(p0,d), L=-b+sqrt(b*b-dot(p0,p0)+RT*RT);
 float mu=dot(d,uSunD), pr=.0596831*(1.+mu*mu), g=.78, g2=g*g;
 float pm=.1193662*(1.-g2)*(1.+mu*mu)/((2.+g2)*pow(1.+g2-2.*g*mu,1.5));
 vec3 od=vec3(0.), S=vec3(0.);
 for(int i=0;i<40;i++){ float f=(float(i)+.5)/40., t=L*f*f, dt=L*2.*f/40.; vec3 p=p0+d*t; float h=length(p)-RG; vec3 q=dn(max(h,0.));
  od+=q*dt; float low; vec3 so=sunOD(p,low); float sh=smoothstep(-2.,.6,low);
  vec3 T=exp(-ext(od-q*dt*.5)); vec3 Ts=exp(-ext(so))*sh;
  vec3 Tm=exp(-ext(so)*.32)*smoothstep(-45.,4.,low); // многократное рассеяние, мягкая аппроксимация
  S+=T*(Ts*(BR*q.x*pr+BM*q.y*pm)+Tm*(BR*q.x+BM*q.y)*.0215)*dt; }
 S*=${E0.toFixed(1)}; S+=uFloor*vec3(.22,.42,1.)*(.55+.45*exp(-el*3.));
 o=vec4(mix(S,S*.32,below),1.);
}`;
const N3_F = NOISE_GLSL + /* glsl */`
uniform float uZ;
vec3 h33(vec3 p,float n){ p=mod(p,n); p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }
float wor(vec3 p,float n){ p*=n; vec3 i=floor(p),f=fract(p); float m=9.; for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)for(int z=-1;z<2;z++){ vec3 g=vec3(x,y,z); vec3 r=g+h33(i+g,n)-f; m=min(m,dot(r,r)); } return 1.-clamp(sqrt(m),0.,1.); }
float gr(vec3 p,float n){ p*=n; vec3 i=floor(p),f=fract(p),u=f*f*f*(f*(f*6.-15.)+10.); float r[8]; int k=0;
 for(int z=0;z<2;z++)for(int y=0;y<2;y++)for(int x=0;x<2;x++){ vec3 g=vec3(x,y,z); r[k++]=dot(h33(i+g,n)*2.-1.,f-g); }
 return mix(mix(mix(r[0],r[1],u.x),mix(r[2],r[3],u.x),u.y),mix(mix(r[4],r[5],u.x),mix(r[6],r[7],u.x),u.y),u.z); }
void main(){ vec3 p=vec3(vUv,uZ);
 float pf=gr(p,4.)*.55+gr(p,8.)*.3+gr(p,16.)*.15; pf=clamp(pf*1.1+.5,0.,1.);
 float w=wor(p,4.)*.6+wor(p,8.)*.28+wor(p,16.)*.12, w2=wor(p,8.)*.55+wor(p,16.)*.3+wor(p,28.)*.15;
 o=vec4(clamp((pf-(1.-w)*.55)/(1.-(1.-w)*.55)*.8+w*.25,0.,1.),w2,pf,1.); }`;
const CLOUD_F = NOISE_GLSL + /* glsl */`
uniform sampler3D uN; uniform vec3 uSunD; uniform float uT; uniform vec2 uOff;
const float B=1300., Tp=3300., R=6.36e6;
float cov(vec2 p){ return textureLod(uN,vec3(p/52000.+uOff*.3,.31),0.).b*.65+textureLod(uN,vec3(p/19000.+uOff,.77),0.).b*.35; }
float den(vec3 p,float h,bool det){
 float c=smoothstep(.43,.66,cov(p.xz)); if(c<=0.) return 0.;
 float prof=smoothstep(0.,.12,h)*smoothstep(1.,.25+.5*c,h);
 vec3 q=vec3(p.xz/5200.+uOff*2.,p.y/3900.).xzy; float n=textureLod(uN,q,0.).r;
 float d=clamp(n*1.25-(1.-c*prof)*.92,0.,1.); if(d<=0.) return 0.;
 if(det){ float e=textureLod(uN,p/950.+vec3(uT*.01),0.).g; float e2=textureLod(uN,p/330.,0.).g; d=clamp(d-(1.-mix(e,e2,.3))*.32*(1.-d*.8),0.,1.); }
 return d*1.7;
}
float hg(float m,float g){ return .0796*(1.-g*g)/pow(1.+g*g-2.*g*m,1.5); }
void main(){
 float az=vUv.x*6.2831853, el=max(pow(vUv.y,1.7)*1.5707963,.004);
 vec3 d=vec3(sin(az)*cos(el),sin(el),cos(az)*cos(el));
 float b=R*d.y, t0=-b+sqrt(b*b+2.*R*B+B*B), t1=-b+sqrt(b*b+2.*R*Tp+Tp*Tp); t1=min(t1,t0+16000.);
 float mu=dot(d,uSunD), ph=mix(hg(mu,.72),hg(mu,-.18),.35)*4.; vec3 ld=normalize(vec3(uSunD.x,max(uSunD.y,.03)+.05,uSunD.z));
 float T=1., S=0., A=0.;
 if(t0<90000.){ int N=52; float dt=(t1-t0)/float(N), t=t0+dt*h21(gl_FragCoord.xy);
  for(int i=0;i<N;i++){ vec3 p=d*t; float alt=length(p+vec3(0,R,0))-R, h=(alt-B)/(Tp-B); p.y=alt;
   float x=den(p,h,true);
   if(x>.004){ float od=0., ls=90.; for(int j=0;j<6;j++){ vec3 q=p+ld*ls; od+=den(q,(q.y-B)/(Tp-B),false)*ls*.75; ls*=1.75; }
    float a=x*.0042, e=exp(-a*dt); float od2=od*.0042;
    float L=(exp(-od2)*ph+exp(-od2*.28)*.32+exp(-od2*.08)*.1)*(1.-.75*exp(-x*3.5)+.1);
    S+=T*(1.-e)*L; A+=T*(1.-e)*(.45+.55*clamp(h,0.,1.)); T*=e; if(T<.02) break; }
   t+=dt; } }
 // тонкие перистые выше
 float tc=-b+sqrt(b*b+2.*R*8000.+6.4e7); vec2 c=d.xz*tc; mat2 r=mat2(.8,.6,-.6,.8); vec2 cc=r*c;
 float ci=textureLod(uN,vec3(cc/vec2(46000.,30000.)+uOff,.5),0.).b; ci+=.5*(textureLod(uN,vec3(cc/vec2(15000.,9500.)+uOff*2.,.1),0.).b-.5)-.32*(textureLod(uN,vec3(cc/vec2(6200.,4300.),.6),0.).g-.4);
 ci=smoothstep(.46,.95,ci)*.42*smoothstep(.02,.2,d.y);
 S+=T*ci*(.35+ph*.55); A+=T*ci*.8; T*=1.-ci;
 float fade=smoothstep(.0,.03,el);
 o=vec4(sqrt(clamp(S*fade/4.,0.,1.)),A*fade,0.,(1.-T)*fade);
}`;
export const CLOUD_GLSL = SKY_GLSL + /* glsl */`
uniform sampler2D uCloud,uCloudB; uniform float uCloudMix; uniform vec3 uCloudC;
vec4 cloudTex(vec3 d,float lod){ float el=max(asin(clamp(d.y,-1.,1.)),0.); vec2 u=vec2(atan(d.x,d.z)/6.2831853,pow(el/1.5707963,1./1.7)); if(u.x<0.)u.x+=1.; u.y=clamp(u.y,.002,.998);
 return mix(textureLod(uCloud,u,lod),textureLod(uCloudB,u,lod),uCloudMix); }
vec3 skyCloud(vec3 d,float lod,out float a){ vec3 s=skyLut(d); vec4 c=cloudTex(d,lod);
 vec3 amb=skyLut(vec3(0,1,0))*1.3+skyLut(normalize(vec3(d.x,.35,d.z)))*.55;
 vec3 C=uCloudC*c.r*c.r*4.+amb*c.g*1.05; float far=1.-exp(-1./(max(d.y,0.)*14.+.16)*.42); C=mix(C,s*max(c.a,1e-3),far);
 a=c.a; return s*(1.-c.a)+C; }`;
const DOME_F = NOISE_GLSL + CLOUD_GLSL + /* glsl */`
uniform vec3 uSunC,uMoon; uniform float uNight,uTime,uEnv; in vec3 vD;
void main(){ vec3 d=normalize(vD); float a; vec3 c=skyCloud(d,0.,a);
 if(uEnv<.5){
  float m=dot(d,uSun), r=acos(clamp(m,-1.,1.)); float R=.0195;
  float disc=smoothstep(R,R*.9,r); float mu=sqrt(max(0.,1.-r*r/(R*R)));
  vec3 lim=pow(vec3(max(mu,.02)),vec3(.35,.5,.7));
  c+=uSunC*disc*lim*9.*(1.-a)*smoothstep(-.004,.002,d.y);
  c+=uSunC*(.10*exp(-r*22.)+.02*exp(-r*7.))*(1.-a*.6);
 }
 if(uEnv>.5){ // окружение для отражений: гора справа от дороги, земля и вода снизу
  float hill=smoothstep(.1,.75,d.x)*.34+.02*sin(atan(d.x,d.z)*9.); vec3 up=skyLut(vec3(0,1,0)); vec3 gl=(up*.9+uSunC*.05*max(uSun.y+.05,0.)*3.)*mix(vec3(.24,.20,.15),vec3(.20,.21,.12),smoothstep(-.1,.3,d.y));
  float side=smoothstep(-.15,.15,d.x+d.z*.1); vec3 low=mix(skyLut(normalize(vec3(d.x,-d.y+.05,d.z)))*.35,gl,max(side,smoothstep(-.12,-.3,d.y)));
  c=mix(c,low,smoothstep(hill+.015,hill-.015,d.y)); }
 if(uNight>.01 && d.y>-.02 && uEnv<.5){
  vec3 q=d*vec3(1.); vec2 g=vec2(atan(q.x,q.z)*cos(asin(q.y)*.98),asin(q.y))*70.; vec3 st=vec3(0.);
  for(int k=0;k<2;k++){ vec2 G=g*(1.+float(k)*1.1)+float(k)*17.; vec2 i=floor(G); vec2 h=h22(i+3.); vec2 f=fract(G)-.2-.6*h; float hh=h21(i+9.), b=pow(hh,300.)*2.4+pow(hh,60.)*.10;
   float w=fwidth(G.x)+fwidth(G.y); w=clamp(w,.02,.5); float tw=.75+.25*sin(uTime*(2.+4.*h.x)+h.y*40.); st+=b*exp(-dot(f,f)/(w*w*.13))*tw*mix(vec3(1.,.82,.65),vec3(.7,.82,1.),h.x); }
  float mw=fbm2(g*.055+3.); float band=exp(-pow(dot(d,normalize(vec3(.75,.35,-.2)))*3.2,2.)); c+=vec3(.5,.62,1.)*band*mw*mw*.012*uNight;
  c+=st*uNight*uNight*.30*(1.-a)*smoothstep(.0,.22,d.y);
  float r=acos(clamp(dot(d,uMoon),-1.,1.)), R=.0125; vec3 x=normalize(cross(uMoon,vec3(0,1,0))),y=cross(x,uMoon); vec2 p=vec2(dot(d,x),dot(d,y))/R;
  float ph=smoothstep(-.25,.5,p.x*.8+p.y*.35+sqrt(max(0.,1.-dot(p,p)))*.35); 
  if(uEnv<.5) c+=vec3(1.,.95,.86)*.42*smoothstep(1.,.93,length(p))*(.03+ph*(.72+.28*fbm2(p*2.2+4.)))*uNight*(1.-a);
  c+=vec3(.6,.72,1.)*.012*exp(-r*9.)*uNight;
 }
 o=vec4(min(c,vec3(600.)),1.);
}`;
const DOME_V = `out vec3 vD; void main(){ vec4 p=inverse(projectionMatrix)*vec4(position.xy,1.,1.); vD=(vec4(p.xyz/p.w,0.)*viewMatrix).xyz; gl_Position=vec4(position.xy,1.,1.); }`;

export class Sky {
  constructor(renderer, scene, q) {
    this.r = renderer; this.scene = scene;
    const hf = { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter };
    this.lut = new THREE.WebGLRenderTarget(192, 160, hf);
    this.lutM = pass(LUT_F, { uSunD: { value: new THREE.Vector3() }, uFloor: { value: 0 } });
    U.uSky.value = this.lut.texture;
    const n = 64, rt = new THREE.WebGL3DRenderTarget(n, n, n, { depthBuffer: false });
    Object.assign(rt.texture, { wrapS: 1000, wrapT: 1000, wrapR: 1000, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
    const nm = pass(N3_F, { uZ: { value: 0 } });
    for (let i = 0; i < n; i++) { nm.uniforms.uZ.value = (i + 0.5) / n; draw(renderer, nm, rt, i); }
    this.clouds(q.cloud);
    this.cM = pass(CLOUD_F, { uN: { value: rt.texture }, uSunD: { value: new THREE.Vector3() }, uT: { value: 0 }, uOff: { value: new THREE.Vector2(0.13, 0.42) } });
    this.strip = 0; this.strips = 48; this.full = true;
    const mk = (env) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: DOME_V, fragmentShader: 'precision highp float; out vec4 o;\n' + DOME_F, uniforms: { ...U, uEnv: { value: env } }, depthWrite: false, depthTest: !env, side: THREE.DoubleSide });
    this.dome = new THREE.Mesh(fsGeometry, mk(0)); this.dome.frustumCulled = false; this.dome.renderOrder = 5; scene.add(this.dome);
    this.envScene = new THREE.Scene(); const e = new THREE.Mesh(fsGeometry, mk(1)); e.frustumCulled = false; this.envScene.add(e);
    this.pm = new THREE.PMREMGenerator(renderer); this.lastEnv = -9; this.envT = 0;
  }
  clouds(w) { // при смене качества облака перерисовываются в новом размере
    if (this.cw === w) return; this.c?.forEach((t) => t.dispose()); this.cw = w; this.ch = w / 4; this.full = true; this.strip = 0;
    this.c = [0, 1, 2].map(() => { const t = new THREE.WebGLRenderTarget(this.cw, this.ch, { depthBuffer: false }); t.texture.wrapS = THREE.RepeatWrapping; return t; });
  }
  // sun 1→0: высота, цвета, экспозиция
  look(sun) {
    const pts = [[0, -6.5], [0.12, -3.4], [0.26, -0.5], [0.4, 1.9], [0.6, 5.2], [0.8, 9.6], [1, 15]];
    let i = 0; while (i < pts.length - 2 && sun > pts[i + 1][0]) i++;
    const el = lerp(pts[i][1], pts[i + 1][1], clamp((sun - pts[i][0]) / (pts[i + 1][0] - pts[i][0]))) * Math.PI / 180;
    const T = transmittance(el), L = (this.L = this.L || {});
    U.uSun.value.set(Math.sin(AZ) * Math.cos(el), Math.sin(el), Math.cos(AZ) * Math.cos(el));
    const mx = Math.max(...T, 1e-6), lo = smooth(0.13, 0.01, el) * 0.62; // у горизонта красный смягчаем до медового, иначе кадр монохромный
    [1, 0.56, 0.27].forEach((w, i) => (T[i] = mx * lerp(T[i] / mx, w, lo)));
    const T2 = transmittance(el + 0.012, 2.2), under = smooth(-0.075, -0.01, el);
    U.uCloudC.value.set(...T2.map((t) => t * E0 * 0.42 * under));
    U.uSunC.value.set(...T.map((t) => t * E0));
    L.el = el; L.T = T; L.night = smooth(0.02, -0.095, el); U.uNight.value = L.night;
    L.day = smooth(-0.012, 0.03, el);
    L.expo = Math.exp(lerp(Math.log(0.32), Math.log(0.5), smooth(0.24, 0.05, el)) + 1.62 * smooth(0.045, -0.03, el) + 1.15 * smooth(-0.02, -0.11, el));
    L.floor = 0.0022 + 0.02 * L.night;
    return L;
  }
  update(dt, sun, force) {
    const L = this.look(sun), r = this.r;
    this.lutM.uniforms.uSunD.value.set(0, Math.sin(L.el), Math.cos(L.el)); this.lutM.uniforms.uFloor.value = L.floor;
    if (force || Math.abs(sun - (this.lutS ?? -9)) > 0.0015) { draw(r, this.lutM, this.lut); this.lutS = sun; }
    if (this.full || force) { this.cM.uniforms.uSunD.value.copy(U.uSun.value); draw(r, this.cM, this.c[0]); draw(r, this.cM, this.c[1]); this.full = false; this.a = 0; this.b = 1; this.w = 2; this.mix = 1; this.strip = 0; }
    else {
      const w = this.c[this.w], sw = Math.ceil(this.cw / this.strips);
      if (this.strip === 0) { this.cM.uniforms.uSunD.value.copy(U.uSun.value); this.cM.uniforms.uOff.value.x += 0.0006; }
      w.scissorTest = true; w.scissor.set(this.strip * sw, 0, sw, this.ch); draw(r, this.cM, w); w.scissorTest = false;
      this.mix = Math.min(1, (this.strip + 1) / this.strips * 1.05);
      if (++this.strip >= this.strips) { const o = this.a; this.a = this.b; this.b = this.w; this.w = o; this.strip = 0; this.mix = 0; }
    }
    U.uCloud.value = this.c[this.a].texture; U.uCloudB.value = this.c[this.b].texture; U.uCloudMix.value = this.mix;
    this.envT += dt;
    if (force || (this.envT > (sun < 0.3 ? 0.35 : 0.8) && Math.abs(sun - this.lastEnv) > (sun < 0.3 ? 0.004 : 0.012)) || this.envT > 9) {
      const old = this.env; this.env = this.pm.fromScene(this.envScene, 0, 0.1, 10); this.scene.environment = this.env.texture; if (old) old.dispose();
      this.lastEnv = sun; this.envT = 0;
    }
    r.setRenderTarget(null); return L;
  }
}
