// Постобработка: HDR + MSAA → AO → bloom → god rays → motion blur → AgX и цветокоррекция по фазе заката.
import * as THREE from 'three';
import { pass, draw } from './shared.js';
export class Post {
  constructor(r, q) {
    this.r = r; this.q = q; const hf = (o = {}) => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: 1006, magFilter: 1006, ...o });
    this.main = hf({ depthBuffer: true, samples: q.msaa }); this.main.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
    this.ao = hf({ type: THREE.UnsignedByteType }); this.ao2 = hf({ type: THREE.UnsignedByteType });
    this.mips = Array.from({ length: 6 }, () => hf()); this.ups = Array.from({ length: 5 }, () => hf()); this.ray = hf(); this.ray2 = hf();
    const u = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, { value: v }])), V2 = () => new THREE.Vector2(), M = () => new THREE.Matrix4();
    const DEP = `uniform sampler2D tD; uniform mat4 uIP; vec3 vp(vec2 u){ vec4 p=uIP*vec4(vec3(u,textureLod(tD,u,0.).r)*2.-1.,1.); return p.xyz/p.w; }`;
    this.aoM = pass(`${DEP} uniform vec2 uPx; uniform float uPr; void main(){ vec3 p=vp(vUv); if(p.z<-140.){ o=vec4(1.); return; }
 vec3 a=vp(vUv+vec2(uPx.x,0.))-p, b=p-vp(vUv-vec2(uPx.x,0.)), c=vp(vUv+vec2(0.,uPx.y))-p, e=p-vp(vUv-vec2(0.,uPx.y)); vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(e.z)?c:e));
 float rn=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); float R=mix(.9,2.6,smoothstep(4.,40.,-p.z)); float sr=min(R*uPr/-p.z,.14), oc=0.; p+=n*.01*(-p.z)*.4;
 for(int i=0;i<10;i++){ float f=(float(i)+rn)/10., t=(float(i)*2.399963+rn*6.283); vec2 q=vUv+vec2(cos(t)*uPx.x/uPx.y,sin(t))*sr*sqrt(f)*f; vec3 d=vp(q)-p; float l=dot(d,d); oc+=max(0.,dot(d,n)/sqrt(l+1e-4)-.12)*smoothstep(R*R*1.6,R*R*.1,l); }
 o=vec4(vec3(clamp(1.-oc/10.*2.3,0.,1.)),1.); }`, u({ tD: null, uIP: M(), uPx: V2(), uPr: 1 }));
    this.aoB = pass(`${DEP} uniform sampler2D tA; uniform vec2 uPx; void main(){ float z=vp(vUv).z, s=0., w=0.; for(int y=-2;y<2;y++)for(int x=-2;x<2;x++){ vec2 q=vUv+(vec2(x,y)+.5)*uPx; float k=exp(-abs(vp(q).z-z)*6./(1.+.05*abs(z))); s+=texture(tA,q).r*k; w+=k; } o=vec4(s/w); }`, u({ tD: null, uIP: M(), tA: null, uPx: V2() }));
    this.dn = pass(`uniform sampler2D tC; uniform vec2 uPx; uniform float uTh,uE; vec3 g(vec2 q){ vec3 c=min(texture(tC,vUv+q*uPx).rgb,400.); if(uTh>0.){ float l=max(c.r,max(c.g,c.b))*uE; c*=smoothstep(uTh,uTh*3.,l); c/=1.+.02*l; } return c; }
 void main(){ o=vec4((g(vec2(0.))*4.+g(vec2(-1,-1))*2.+g(vec2(1,-1))*2.+g(vec2(-1,1))*2.+g(vec2(1,1))*2.+g(vec2(-2,0))+g(vec2(2,0))+g(vec2(0,2))+g(vec2(0,-2)))/16.,1.); }`, u({ tC: null, uPx: V2(), uTh: 0, uE: 1 }));
    this.up = pass(`uniform sampler2D tC,tP; uniform vec2 uPx; uniform float uK; void main(){ vec3 s=vec3(0.); for(int y=-1;y<2;y++)for(int x=-1;x<2;x++) s+=texture(tP,vUv+vec2(x,y)*uPx).rgb*float((2-abs(x))*(2-abs(y))); o=vec4(texture(tC,vUv).rgb+s/16.*uK,1.); }`, u({ tC: null, tP: null, uPx: V2(), uK: 1 }));
    this.rM = pass(`uniform sampler2D tC,tD; uniform vec2 uS; uniform float uE; void main(){ vec2 d=(uS-vUv)/20.; float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))); vec3 s=vec3(0.); float w=0.; vec2 q=vUv+d*j; for(int i=0;i<20;i++){ float k=1.-float(i)/26.; float sky=step(.99999,texture(tD,q).r); vec3 c=min(texture(tC,q).rgb*uE,3.); s+=c*sky*k*smoothstep(.5,.0,distance(q,uS)); w+=k; q+=d; } o=vec4(s/w,1.); }`, u({ tC: null, tD: null, uS: V2(), uE: 1 }));
    this.fin = pass(`${DEP} uniform sampler2D tC,tA,tB,tR; uniform float uE,uAo,uRay,uMB,uT,uNight,uBl,uSpd,uFade; uniform mat4 uRP,uCarI,uCW; uniform vec2 uRes;
 vec3 agx(vec3 c){ const mat3 A=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859);
  const mat3 S=mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956); const mat3 Si=mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187);
  const mat3 Ao=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405);
  c=A*(S*c); c=clamp((log2(max(c,1e-10))+12.47393)/16.5,0.,1.); vec3 x2=c*c,x4=x2*x2; c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;
  // look: контраст и насыщенность
  c=pow(max(c,0.),vec3(1.12)); float l=dot(c,vec3(.2126,.7152,.0722)); c=l+(c-l)*mix(1.32,1.14,uNight);
  c=Ao*c; c=pow(max(c,0.),vec3(2.2)); return clamp(Si*c,0.,1.); }
 void main(){ vec2 u=vUv; vec3 c=texture(tC,u).rgb; float dz=texture(tD,u).r;
 if(uMB>0.){ vec3 p=vp(u); vec4 w=uCW*vec4(p,1.); vec3 l=(uCarI*w).xyz; float in_=step(abs(l.x),1.25)*step(abs(l.z),2.7)*step(l.y,1.9)*step(.03,l.y);
  if(in_<.5){ vec4 q=uRP*w; vec2 vel=clamp((u-(q.xy/q.w*.5+.5))*uMB,-.028,.028); float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))); vec3 s=c; float n=1.; for(int i=0;i<6;i++){ vec2 qq=u+vel*((float(i)+j)/6.-.5); vec4 w2=uCW*vec4(vp(qq),1.); vec3 l2=(uCarI*w2).xyz; float k=1.-step(abs(l2.x),1.2)*step(abs(l2.z),2.6)*step(l2.y,1.8)*step(.1,l2.y); s+=texture(tC,qq).rgb*k; n+=k; } c=s/n; } }
 float ao=mix(1.,texture(tA,u).r,uAo*(1.-step(.99999,dz))); c*=mix(vec3(ao),vec3(1.),vec3(.12,.05,.0)*(1.-ao));
 c+=texture(tB,u).rgb*uBl; c*=uE; c+=texture(tR,u).rgb*uRay;
 vec2 q=(u-.5)*vec2(uRes.x/uRes.y,1.)/max(1.,uRes.x/uRes.y); c*=1.-.62*pow(dot(q,q)*1.9,1.3); c=agx(c*1.06);
 // мягкий сплит-тон: тени в бирюзу, света в тёплый
 float l=dot(c,vec3(.3,.6,.1)); c+=(vec3(-.010,.004,.013)*(1.-l)*(1.-l)+vec3(.014,.004,-.012)*l)*(1.-.5*uNight)*smoothstep(0.,.1,l);
 c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c)); float g=fract(sin(dot(gl_FragCoord.xy+fract(uT)*61.,vec2(12.9898,78.233)))*43758.5453)-.5; c+=g*.016*(1.-l*.6); o=vec4(c*uFade,1.); }`,
      u({ tC: null, tD: null, tA: null, tB: null, tR: null, uIP: M(), uE: 1, uAo: q.ao ? 0.85 : 0, uRay: 0, uMB: 0, uT: 0, uNight: 0, uBl: 0.06, uSpd: 0, uFade: 1, uRP: M(), uCarI: M(), uCW: M(), uRes: V2() }));
    this.prev = M(); this.s = new THREE.Vector3();
    this.white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); this.white.needsUpdate = true;
    this.black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); this.black.needsUpdate = true;
  }
  size(w, h) {
    this.w = w; this.h = h; this.main.setSize(w, h); const a = Math.ceil(w / 2), b = Math.ceil(h / 2); this.ao.setSize(a, b); this.ao2.setSize(a, b);
    this.mips.forEach((m, i) => m.setSize(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1)))); this.ups.forEach((m, i) => m.setSize(Math.max(2, w >> (i + 1)), Math.max(2, h >> (i + 1))));
    this.ray.setSize(w >> 2, h >> 2); this.ray2.setSize(w >> 2, h >> 2);
  }
  dispose() { for (const t of [this.main, this.ao, this.ao2, this.ray, this.ray2, ...this.mips, ...this.ups]) t.dispose(); }
  render(scene, cam, L, sunDir, carI, dt, time, tun = 0) {
    const r = this.r, q = this.q, F = this.fin.uniforms; r.setRenderTarget(this.main); r.clear(); r.render(scene, cam);
    this.calls = r.info.render.calls; this.tris = r.info.render.triangles;
    const IP = cam.projectionMatrixInverse, D = this.main.depthTexture, C = this.main.texture;
    if (q.ao) { const m = this.aoM.uniforms; m.tD.value = D; m.uIP.value.copy(IP); m.uPx.value.set(2 / this.w, 2 / this.h); m.uPr.value = cam.projectionMatrix.elements[5] * 0.5; draw(r, this.aoM, this.ao); const b = this.aoB.uniforms; b.tD.value = D; b.uIP.value.copy(IP); b.tA.value = this.ao.texture; b.uPx.value.set(2 / this.w, 2 / this.h); draw(r, this.aoB, this.ao2); }
    const d = this.dn.uniforms; let src = C, sw = this.w, sh = this.h;
    this.mips.forEach((m, i) => { d.tC.value = src; d.uPx.value.set(1 / sw, 1 / sh); d.uTh.value = i ? 0 : 3.2; d.uE.value = L.expo; draw(r, this.dn, m); src = m.texture; sw = m.width; sh = m.height; });
    const p = this.up.uniforms; let hi = this.mips[5]; for (let i = 4; i >= 0; i--) { p.tC.value = this.mips[i].texture; p.tP.value = hi.texture; p.uPx.value.set(1 / hi.width, 1 / hi.height); p.uK.value = 0.85; draw(r, this.up, this.ups[i]); hi = this.ups[i]; }
    this.s.copy(sunDir).multiplyScalar(1000).add(cam.position).project(cam); const front = this.s.z < 1, sx = this.s.x * 0.5 + 0.5, sy = this.s.y * 0.5 + 0.5, off = Math.max(0, Math.abs(this.s.x) - 1, Math.abs(this.s.y) - 1);
    const ray = q.rays && front && off < 0.5 ? (1 - off * 2) * 0.17 * L.day * (1 - tun) : 0;
    if (ray > 0.004) { const m = this.rM.uniforms; m.tC.value = C; m.tD.value = D; m.uS.value.set(sx, sy); m.uE.value = L.expo; draw(r, this.rM, this.ray); d.uTh.value = 0; for (const [a, b] of [[this.ray, this.ray2], [this.ray2, this.ray]]) { d.tC.value = a.texture; d.uPx.value.set(1.4 / a.width, 1.4 / a.height); draw(r, this.dn, b); } }
    F.tC.value = C; F.tD.value = D; F.tA.value = q.ao ? this.ao2.texture : this.white; F.tB.value = this.ups[0].texture; F.tR.value = ray > 0.004 ? this.ray.texture : this.black; F.uRay.value = ray;
    F.uIP.value.copy(IP); F.uE.value = L.expo; F.uNight.value = L.night; F.uT.value = time; F.uRes.value.set(this.w, this.h); F.uCW.value.copy(cam.matrixWorld); F.uRP.value.copy(this.prev); F.uCarI.value.copy(carI);
    F.uMB.value = q.mb && dt > 0 ? Math.min(1, 0.5 / 60 / dt) : 0;
    draw(r, this.fin, null); this.prev.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  }
}
