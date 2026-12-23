// Карточка результата 1080×1350: кадр лучшего заноса и цифры.
import { T, num } from './i18n.js';
export class Moment {
  constructor() { this.c = document.createElement('canvas'); this.x = this.c.getContext('2d'); this.reset(); }
  reset() { this.v = 0; this.t = 0; this.ok = false; }
  // вызывать сразу после рендера: берём кадр, когда занос красивее прежнего
  take(src, val, dt) { this.t -= dt; if (this.t > 0 || val < this.v * 1.15 + 1) return; this.v = val; this.t = 1.6; const k = Math.min(1, 1350 / src.height), w = (this.c.width = Math.round(src.width * k)), h = (this.c.height = Math.round(src.height * k)); this.x.drawImage(src, 0, 0, w, h); this.ok = true; }
}
export async function card(moment, src, r, lang) {
  const t = T(lang), W = 1080, H = 1350, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'), im = moment.ok ? moment.c : src, PH = 930, k = Math.max(W / im.width, PH / im.height), F = "'Sofia Sans Extra Condensed Variable'", B = "'Sofia Sans Condensed Variable'";
  await Promise.all([document.fonts.load(`800 200px ${F}`, '0Оч'), document.fonts.load(`500 40px ${B}`, '0Оч')]).catch(() => 0);
  x.fillStyle = '#17120f'; x.fillRect(0, 0, W, H); x.save(); x.beginPath(); x.rect(0, 0, W, PH); x.clip(); x.imageSmoothingQuality = 'high'; x.drawImage(im, (W - im.width * k) / 2, (PH - im.height * k) * 0.55, im.width * k, im.height * k); x.restore();
  x.fillStyle = '#f6ecdb'; x.textBaseline = 'alphabetic'; x.font = `800 104px ${F}`; x.shadowColor = '#0008'; x.shadowBlur = 24; x.fillText('SUNDRIFT', 60, 128); x.shadowBlur = 0;
  x.font = `800 268px ${F}`; x.fillText(num(r.score), 52, 1148); x.save(); x.beginPath(); x.rect(0, 0, W, PH); x.clip(); x.fillStyle = '#ffb24d'; x.beginPath(); x.arc(912, PH + 14, 76, 0, 7); x.fill(); x.restore();
  const m = Math.floor(r.time / 60), s = String(Math.floor(r.time % 60)).padStart(2, '0'), cols = [[t.time, `${m}:${s}`], [t.dist, `${num(r.dist)} ${t.m}`], [t.chain, num(r.chain)]]; let X = 60;
  for (const [a, b] of cols) { x.font = `500 34px ${B}`; x.fillStyle = '#f6ecdba8'; x.fillText(a, X, 1226); const w = x.measureText(a).width; x.font = `700 56px ${B}`; x.fillStyle = '#f6ecdb'; x.fillText(b, X, 1288); X += Math.max(w, x.measureText(b).width) + 62; }
  return new Promise((res) => c.toBlob((b) => res({ blob: b, canvas: c }), 'image/jpeg', 0.92));
}
