// Рельеф: сетка в координатах дороги (s,v), два уровня детализации, материал по уклону.
import * as THREE from 'three';
import { attach, NOISE_GLSL } from '../render/shared.js';
import { CHUNK } from './track.js';
import { smooth, clamp } from './noise.js';

const cols = (near) => {
  const L = near ? [7.7, 8.6, 9.4, 10.2, 11, 12, 13, 14.2, 15.5, 17, 19, 21.5, 24.5, 28, 32, 37, 43, 50, 59, 70, 84, 102, 125, 155, 195, 250, 320, 400, 490, 600, 740, 900, 1150, 1500, 2100, 3000] : [7.7, 9.4, 11, 13, 15.5, 19, 24.5, 32, 43, 59, 84, 125, 195, 250, 320, 400, 490, 600, 740, 900, 1150, 1500, 2100, 3000];
  const R = near ? [7.7, 8.5, 9.4, 10.4, 11.5, 12.8, 14.2, 15.8, 17.5, 19.4, 21.5, 24, 27, 30.5, 34.5, 39, 44, 50, 57, 65, 75, 88, 105, 130, 170, 240] : [7.7, 9.4, 11.5, 14.2, 17.5, 21.5, 27, 34.5, 44, 57, 75, 105, 170, 240];
  return [...L.map((v) => -v).reverse(), 0, ...R];
};
const COLS = [cols(false), cols(true)];
// высота, на которой точка лежит на обеих сетках: вдали колонки редкие и срезают гребни
export function seat(track, s, v) {
  let y = track.ground(s, v); if (v > -43) return y;
  for (const C of COLS) { let j = 0; while (C[j + 1] < v) j++; const t = (v - C[j]) / (C[j + 1] - C[j]); y = Math.min(y, track.ground(s, C[j]) * (1 - t) + track.ground(s, C[j + 1]) * t); }
  return y;
}
const FAR = [-3000, -2100, -1500, -1150, -900, -740, -600, -480, -380, -290, -215, -155, -105, -68, -40, -19, -7.7, 7.7, 19, 32, 48, 75, 150];

export function buildChunk(track, ci, near) {
  const big = near === 2, C = big ? FAR : COLS[near ? 1 : 0], step = big ? 32 : near ? 1.6 : 8, nr = (big ? CHUNK * 8 : CHUNK) / step + 1, nc = C.length, s0 = ci * CHUNK;
  // с запасом в ряд с каждой стороны — для бесшовных нормалей
  const X = new Float32Array((nr + 2) * nc), Y = X.slice(), Z = X.slice(), q = {};
  const tun = !big && track.sectionAt(s0 + 1).type === 'tunnel';
  for (let i = -1; i <= nr; i++) {
    let s = s0 + i * step; if (tun) s = clamp(s, s0 + 0.01, s0 + CHUNK - 0.01); else if (i === nr - 1) s -= 0.001;
    for (let j = 0; j < nc; j++) {
      const k = (i + 1) * nc + j; track.pos(s, C[j], q); X[k] = q.x; Z[k] = q.z;
      Y[k] = track.ground(s, C[j], q.x, q.z);
    }
  }
  const f = track.frame(s0, {}), ox = f.x, oz = f.z, n = nr * nc;
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), dat = new Float32Array(n * 4), idx = [];
  for (let i = 0; i < nr; i++) for (let j = 0; j < nc; j++) {
    const k = (i + 1) * nc + j, m = (i * nc + j) * 3, a = k - nc, b = k + nc, c = j ? k - 1 : k, d = j < nc - 1 ? k + 1 : k;
    pos[m] = X[k] - ox; pos[m + 1] = Y[k]; pos[m + 2] = Z[k] - oz;
    const ux = X[b] - X[a], uy = Y[b] - Y[a], uz = Z[b] - Z[a], vx = X[d] - X[c], vy = Y[d] - Y[c], vz = Z[d] - Z[c];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; if (ny < 0) { nx = -nx; ny = -ny; nz = -nz; }
    const l = Math.hypot(nx, ny, nz) || 1; nor[m] = nx / l; nor[m + 1] = ny / l; nor[m + 2] = nz / l;
    const s = s0 + i * step, p = track.params(s), v = C[j];
    // затенение у подножия врезки
    const ao = v < 0 ? 1 - 0.4 * smooth(15, 8.5, -v) * clamp(p.cut / 9) : 1;
    const w = (i * nc + j) * 4; dat[w] = ao; dat[w + 1] = v; dat[w + 2] = p.rock; dat[w + 3] = big ? 0 : track.yard(s, v);
  }
    for (let i = 0; i < nr - 1; i++) for (let j = 0; j < nc - 1; j++) {
    const a = i * nc + j, b = a + 1, c = a + nc, d = c + 1;
    idx.push(a, b, c, b, d, c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setAttribute('aDat', new THREE.BufferAttribute(dat, 4)); g.setIndex(idx); g.computeBoundingSphere();
  return { g, ox, oz };
}

export function terrainMaterial(tex) {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.95, metalness: 0, side: THREE.DoubleSide });
  m.onBeforeCompile = (sh) => {
    attach(sh);
    for (const [k, t] of Object.entries({ tRc: 'cliff_c', tRn: 'cliff_n', tSc: 'strata_c', tSn: 'strata_n', tDc: 'dirt_c', tDn: 'dirt_n', tGc: 'grass_c', tGn: 'grass_n' })) sh.uniforms[k] = { value: tex[t] };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aDat; varying vec4 vDat; varying vec3 vNw;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvDat=aDat; vNw=normal;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D tRc,tRn,tSc,tSn,tDc,tDn,tGc,tGn; varying vec4 vDat; varying vec3 vNw; vec3 gN; float gR;
${NOISE_GLSL}
vec3 nm(vec3 t,float k){ vec2 q=(t.xy*2.-1.)*k; return vec3(q,1.); }`)
      .replace('#include <map_fragment>', /* glsl */`
 vec3 wp=vFogW, N=normalize(vNw), A=pow(abs(N),vec3(5.)); A/=A.x+A.y+A.z;
 float m1=fbm2(wp.xz/37.), m2=fbm2(wp.xz/9.+4.), m3=vn(wp.xz/2.3+wp.y*.4), dist=length(vViewPosition), nearK=1.-smoothstep(60.,260.,dist);
 // скала: две боковые проекции, крупный слой + пласты вблизи
 float warp=m2*2.5; vec2 ux=vec2(wp.z,wp.y+warp*.3)/15., uz=vec2(wp.x,wp.y+warp*.3)/15.;
 float wx=A.x/(A.x+A.z+1e-4); vec3 rc=mix(texture(tRc,uz).rgb,texture(tRc,ux).rgb,wx), r2=mix(texture(tSc,uz*2.7+.3).rgb,texture(tSc,ux*2.7+.3).rgb,wx);
 vec3 rnx=texture(tRn,ux).rgb, rnz=texture(tRn,uz).rgb, snx=texture(tSn,ux*2.7+.3).rgb, snz=texture(tSn,uz*2.7+.3).rgb;
 float sk=smoothstep(.35,.75,fbm2(vec2(wp.x+wp.z,wp.y*2.2)/26.+9.));
 { float fk=smoothstep(90.,420.,dist); vec3 fa=mix(texture(tRc,uz*.17).rgb,texture(tRc,ux*.17).rgb,wx); rc=mix(rc,fa,fk*.8); r2=mix(r2,fa,fk*.85); }
 float rl=dot(rc,vec3(.33)), sl=dot(r2,vec3(.33));
 vec3 rock=mix(rc*vec3(1.22,1.1,.93),r2*vec3(1.2,1.16,1.12),sk*.75); rock*=mix(vec3(1.),vec3(1.12,.93,.74),smoothstep(.4,.75,m1)*.8);
 rock*=.82+.4*vn(vec2(wp.y*.9+m2*3.,m1*4.)); // горизонтальные пласты
 float rh=mix(rnx.b*wx+rnz.b*(1.-wx),snx.b*wx+snz.b*(1.-wx),sk);
 vec2 g1=wp.xz/2.7, g2=mat2(.8,.6,-.6,.8)*wp.xz/9.3;
 vec3 dc=mix(texture(tDc,g1*.9).rgb,texture(tDc,g2).rgb,.45), dn=texture(tDn,g1*.9).rgb;
 vec3 gc=mix(texture(tGc,g1).rgb,texture(tGc,g2).rgb,.45), gn=texture(tGn,g1).rgb;
 gc*=mix(vec3(1.02,.95,.66),vec3(.62,.72,.40),smoothstep(.42,.68,m1+.25*(m2-.5))); dc*=vec3(1.05,.92,.76);
 float sh=smoothstep(4.5,.4,wp.y+m2*2.); // пляж и мокрый камень
 float slope=N.y+(m2-.5)*.22+(m3-.5)*.1;
 float wr=smoothstep(.80,.66,slope+(rh-.5)*-.18), wd=max(smoothstep(.93,.80,slope),smoothstep(.55,.72,m2)*.75); wd=max(wd,smoothstep(11.5,8.,abs(vDat.y)+m3*2.));
 wd=max(wd,sh); wd=smoothstep(.3,.7,wd+(dn.b-gn.b)*.35);
 float yd=smoothstep(.35,.6,vDat.w+(m2-.5)*.5+(m3-.5)*.25); wd=max(wd,yd);
 vec3 col=mix(gc,dc,wd); col=mix(col,vec3(.56,.45,.31)*(.55+.9*dc.g),yd*.8); col=mix(col,vec3(.62,.55,.43)*(.7+.5*dc.g),sh*.7*(1.-wr)); col=mix(col,rock,wr);
 float gv_=fbm2(wp.xz/11.+31.)*.55+vn(wp.xz/3.1)*.3+vn(wp.xz/1.3)*.15; float scr=smoothstep(.50,.57,gv_+(m1-.5)*.35)*(1.-wr)*(1.-sh)*smoothstep(35.,130.,dist)*smoothstep(12.,20.,abs(vDat.y)); col=mix(col,mix(vec3(.075,.095,.035),vec3(.13,.125,.045),vn(wp.xz/2.)),scr*.88);
 float wet=smoothstep(1.3,.1,wp.y+m2*.8); col*=1.-.55*wet;
 diffuseColor.rgb=pow(col,vec3(1.08))*.92;
 vec3 gt=mix(nm(gn,.9),nm(dn,1.),wd); vec3 nG=normalize(vec3(gt.x*nearK+N.x/max(N.y,.2),1.,-gt.y*nearK+N.z/max(N.y,.2)));
 vec3 tx=mix(nm(rnx,1.5),nm(snx,1.3),sk), tz=mix(nm(rnz,1.5),nm(snz,1.3),sk);
 vec3 nR=normalize(N+(vec3(0.,tx.y,tx.x)*wx+vec3(tz.x,tz.y,0.)*(1.-wx))*mix(.45,1.,nearK));
 gN=normalize(mix(nG,nR,wr)); gR=mix(mix(.95,.88,wr),.35,wet);
 float cav=mix(mix(gn.b,dn.b,wd),rh,wr); float aoT=vDat.x*mix(1.,.55+.6*cav,.75);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gR;')
      .replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(gN,0.)).xyz);')
      .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=aoT; reflectedLight.indirectSpecular*=aoT*.6; reflectedLight.directDiffuse*=mix(1.,aoT,.35);');
  };
  return m;
}
