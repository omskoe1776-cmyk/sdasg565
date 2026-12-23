// Дальний план: грубый рельеф за пределами подробных кусков и острова в море — чтобы горизонт не был пустым.
import * as THREE from 'three';
import { CHUNK } from './track.js';
import { buildChunk } from './terrain.js';
import { rng, fbm, ridged, smooth } from './noise.js';
const SUP = CHUNK * 8, STEP = 900;
export class Far {
  constructor(scene, mat) { this.scene = scene; this.mat = mat; this.a = new Map(); this.isl = new Map(); }
  clear() { for (const M of [this.a, this.isl]) { for (const m of M.values()) if (m) { this.scene.remove(m); m.geometry.dispose(); } M.clear(); } }
  add(g, x, y, z) { const m = new THREE.Mesh(g, this.mat); m.position.set(x, y, z); m.updateMatrixWorld(); m.matrixAutoUpdate = false; this.scene.add(m); return m; }
  sync(M, a, b, make) { for (const [i, m] of M) if (i < a || i > b) { if (m) { this.scene.remove(m); m.geometry.dispose(); } M.delete(i); } for (let i = a; i <= b; i++) if (!M.has(i)) { M.set(i, make(i)); if (M.size > 3) return; } }
  update(track, s, ahead) {
    const j0 = Math.ceil((s + (ahead - 8) * CHUNK) / SUP); track.extend((j0 + 7) * SUP + 700);
    this.sync(this.a, j0, j0 + 6, (j) => { const d = buildChunk(track, j * 8, 2); return this.add(d.g, d.ox, -2.5, d.oz); });
    const z = track.frame(s, {}).z, k0 = Math.floor(z / STEP) - 1;
    this.sync(this.isl, k0, k0 + 6, (k) => this.island(track, k));
  }
  island(track, k) {
    const r = rng(track.seed * 311 + k * 53); if (r() < 0.25 && k > 1) return null;
    // x дороги на этом z ищем по оси
    let lo = 0, hi = track.x.length - 1; const z = (k + r()) * STEP; while (lo < hi) { const m = (lo + hi) >> 1; if (track.z[m] < z) lo = m + 1; else hi = m; }
    const far = 520 + r() * r() * 1700, cx = track.x[lo] - far, W = 90 + r() * 200 + far * 0.1, D = W * (0.8 + r() * 1.3), H = W * (0.22 + r() * 0.3), n = 44, P = [], I = [], A = [];
    for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) {
      const x = (i / n * 2 - 1) * W, zz = (j / n * 2 - 1) * D, e = Math.hypot(x / W, zz / D) + 0.42 * fbm((x + k * 777) / W * 1.7, zz / W * 1.7, 4), b = smooth(0.92, 0.55, e);
      P.push(x, -8 + b * (12 + H * smooth(0.85, 0.05, e) * (0.55 + 0.75 * ridged((x + k * 99) / W * 1.5, zz / W * 1.5, 4))) + b * 7 * fbm(x / 24, zz / 24, 3), zz); A.push(1, 220, 0.8, 0);
      if (i < n && j < n) { const a = i * (n + 1) + j; I.push(a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aDat', new THREE.Float32BufferAttribute(A, 4)); g.setIndex(I); g.computeVertexNormals(); g.computeBoundingSphere();
    return this.add(g, cx, 0, z);
  }
}
