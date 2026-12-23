// Полотно дороги: асфальт с заплатками, трещинами, битумными швами, накатом, разметкой и осыпающейся обочиной.
import * as THREE from 'three';
import { attach, NOISE_GLSL } from '../render/shared.js';
import { CHUNK, SHOULDER } from './track.js';
const V = [-SHOULDER - 0.9, -SHOULDER, -6.4, -5.6, -3.6, -1.2, 1.2, 3.6, 5.6, 6.4, SHOULDER, SHOULDER + 0.9];
export function buildRoad(track, ci) {
  const step = 2, nr = CHUNK / step + 1, nc = V.length, s0 = ci * CHUNK, f0 = track.frame(s0, {}), q = {};
  const P = new Float32Array(nr * nc * 3), N = P.slice(), D = P.slice(), idx = [];
  for (let i = 0; i < nr; i++) {
    const s = s0 + i * step, f = track.frame(s, {});
    for (let j = 0; j < nc; j++) {
      const m = (i * nc + j) * 3, v = V[j], e = j === 0 || j === nc - 1; track.pos(s, v, q);
      P[m] = q.x - f0.x; P[m + 1] = f.y + f.bank * v + 0.015 * (1 - (v / 5.6) ** 2) - (e ? 0.5 : 0); P[m + 2] = q.z - f0.z;
      const nx = Math.cos(f.h) * f.bank - Math.sin(f.h) * f.sl, nz = -Math.sin(f.h) * f.bank - Math.cos(f.h) * f.sl, l = Math.hypot(nx, 1, nz);
      N[m] = nx / l; N[m + 1] = 1 / l; N[m + 2] = nz / l; D[m] = v; D[m + 1] = s; D[m + 2] = f.k;
      if (i < nr - 1 && j < nc - 1) { const a = i * nc + j; idx.push(a, a + nc, a + 1, a + 1, a + nc, a + nc + 1); }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('aDat', new THREE.BufferAttribute(D, 3)); g.setIndex(idx); g.computeBoundingSphere();
  return { g, ox: f0.x, oz: f0.z };
}
export function roadMaterial(tex) {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.8, metalness: 0, side: THREE.DoubleSide });
  m.onBeforeCompile = (sh) => {
    attach(sh);
    for (const [k, t] of Object.entries({ tA: 'asphalt_c', tAn: 'asphalt_n', tB: 'asphalt2_c', tBn: 'asphalt2_n', tG: 'gravel_c', tGn: 'gravel_n', tD: 'dirt_c' })) sh.uniforms[k] = { value: tex[t] };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 aDat; varying vec3 vR; varying vec3 vNw;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvR=aDat; vNw=normal;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D tA,tAn,tB,tBn,tG,tGn,tD; varying vec3 vR; varying vec3 vNw; vec3 gN; float gR;
${NOISE_GLSL}
uniform vec3 uTun; uniform vec4 uBlob[6];
float blobs(vec2 w){ float a=1.; for(int i=0;i<6;i++){ vec4 b=uBlob[i]; if(b.z==0.&&b.w==0.) continue; vec2 d=w-b.xy; float l=length(b.zw), len=l; vec2 n=b.zw/l; vec2 q=abs(vec2(dot(d,vec2(n.y,-n.x)),dot(d,n)))-vec2(.62,len-.35); float e=length(max(q,0.))+min(max(q.x,q.y),0.); a*=1.-.86*smoothstep(.62,-.35,e); } return a; }
float tunK(float s){ float a=min(s-uTun.x,uTun.y-s); return smoothstep(-1.,26.,a); }
vec3 tunLamp(float s,float lat){ float p=(fract((s-uTun.x)/16.)-.5)*16.; return vec3(1.,.55,.2)*exp(-p*p/26.)*(1.-.35*lat)*smoothstep(0.,6.,min(s-uTun.x,uTun.y-s)); }
float crack(vec2 p){ vec2 i=floor(p),f=fract(p); float a=9.,b=9.; for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){ vec2 g=vec2(x,y); vec2 r=g+h22(i+g)-f; float d=dot(r,r); if(d<a){b=a;a=d;}else if(d<b)b=d; } return sqrt(b)-sqrt(a); }
float line(float x,float w,float aa){ return 1.-smoothstep(w-aa,w+aa,abs(x)); }`)
      .replace('#include <map_fragment>', /* glsl */`
 float v=vR.x, s=vR.y; vec2 p=vec2(v,s); float av=abs(v), aa=max(fwidth(v),.004), aas=max(fwidth(s),.01);
 float n1=fbm2(p/vec2(5.,17.)), n2=fbm2(p/1.3+3.), n3=fbm2(p/vec2(1.1,30.)+8.);
 vec2 u1=p/2.6, u2=mat2(.8,.6,-.6,.8)*p/7.1;
 vec3 c=mix(texture(tA,u1).rgb,texture(tA,u2).rgb,.4); vec3 nn=texture(tAn,u1).rgb; vec2 nxy=(nn.xy*2.-1.)*.75;
 float lum=dot(c,vec3(.33)); c=mix(vec3(lum),c,.6)*.74*(.78+.5*n1); float r=.84;
 // накат: две колеи на полосу
 float tr=exp(-pow((abs(av-2.8)-.82)/.36,2.)); c*=1.-.2*tr*(.5+n3); r-=.16*tr*(.6+.6*n3); nxy*=1.-.35*tr;
 // заплатки
 float lane=step(0.,v); vec2 pc=vec2(lane*7.+3.,floor(s/11.)); float ph=h21(pc);
 if(ph<.17){ vec2 o=h22(pc+5.), hs=vec2(.42+.7*o.x,.6+1.7*o.y), ct=vec2((lane*2.-1.)*(2.7+(o.y-.5)*1.2),(pc.y+.5)*11.+(o.x-.5)*3.); vec2 q=abs(p-ct+(vec2(vn(p*2.2),vn(p*2.2+9.))-.5)*.3+(vec2(vn(p*9.),vn(p*9.+5.))-.5)*.12)-hs+.22; float d=length(max(q,0.))+min(max(q.x,q.y),0.)-.22;
  float in_=smoothstep(aa,-aa,d); vec3 c2=texture(tB,p/2.1+o).rgb*(ph<.08?.6:.78); vec2 b2=(texture(tBn,p/2.1+o).xy*2.-1.)*.8; c=mix(c,c2,in_*.8); nxy=mix(nxy,b2,in_); r=mix(r,.8,in_); float seam=line(d,.028,aa)*(.35+.65*n2); c=mix(c,vec3(.022),seam*.7); r=mix(r,.66,seam); }
 // трещины и битумные швы
 float cm=smoothstep(.6,.8,fbm2(p/vec2(5.,13.)+20.)); float cr=crack(p*vec2(.95,.6)+n2*1.3+n3*.5); float cl=(1.-smoothstep(0.,.011+aa*.8,cr))*cm; c*=1.-.4*cl; r=mix(r,.97,cl); nxy*=1.-cl;
 float sx=(fbm2(vec2(s/5.,floor(s/60.)))-.5)*1.7+(h21(vec2(floor(s/60.),2.))-.5)*7.; float tar=line(v-sx,.035+.03*n2,aa)*step(.45,h21(vec2(floor(s/60.),7.))); 
 float jn=line(v-.06*sin(s*.7)-.18,.02,aa)*.7; tar=max(tar,jn); c=mix(c,vec3(.016),tar*.85); r=mix(r,.6,tar);
 // разметка
 float wear=smoothstep(.22,.62,texture(tAn,p/1.7).b*.5+n2*.62-tr*.12+.1); float curve=smoothstep(.003,.006,abs(vR.z));
 float dash=smoothstep(-aas,aas,abs(fract(s/9.)*9.-4.5)-2.25); float mid=mix(line(v,.065,aa)*dash,max(line(v-.13,.055,aa),line(v+.13,.055,aa)),curve);
 float mk=max(mid,line(av-5.12,.07,aa))*mix(.55,.96,wear)*smoothstep(-.1,.25,wear); c=mix(c,vec3(.70,.67,.60)*(.8+.2*n2),mk*.9); r=mix(r,.6,mk);
 // обочина
 float e=5.62+(n2-.5)*.55+(fbm2(p*vec2(2.,.55))-.5)*.5; float sd=smoothstep(-.10,.16,av-e);
 vec3 gv=mix(texture(tG,p/1.9).rgb*vec3(.72,.62,.48),texture(tD,p/2.4).rgb*vec3(.86,.72,.56),smoothstep(.35,.65,n1)); vec2 gb=(texture(tGn,p/1.9).xy*2.-1.)*1.2;
 float du=smoothstep(4.2,5.7,av)*n2*.75; c=mix(c,gv*.72,du*.55); r=mix(r,.92,du);
 c=mix(c,gv,sd); nxy=mix(nxy,gb,sd); r=mix(r,.95,sd); c*=1.-.35*exp(-pow((av-e-.05)*9.,2.));
 diffuseColor.rgb=c; gR=clamp(r,.2,1.);
 vec3 N=normalize(vNw); vec3 T=normalize(cross(N,normalize(dFdx(vFogW)*dFdy(s)-dFdy(vFogW)*dFdx(s)+1e-9))); T=normalize(cross(vec3(0.,0.,1.),N)); 
 float fk=1./(1.+dot(vViewPosition,vViewPosition)*.0006)*mix(1.,.3,uNight)*mix(1.,.3,tunK(s)); gN=normalize(N+vec3(nxy.x,0.,nxy.y)*fk*.8); gR=clamp(gR+.0*fk,.2,1.);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gR;')
      .replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(gN,0.)).xyz);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <aomap_fragment>', 'float tk=tunK(vR.y); reflectedLight.indirectDiffuse*=1.-.97*tk; reflectedLight.indirectSpecular*=1.-.94*tk; gVis=1.-tk; float bl=blobs(vFogW.xz); reflectedLight.indirectDiffuse*=bl; reflectedLight.indirectSpecular*=bl; reflectedLight.directDiffuse*=mix(1.,bl,.6); reflectedLight.indirectDiffuse+=diffuseColor.rgb*tunLamp(vR.y,abs(vR.x)/9.)*uTun.z;');
  };
  return m;
}
