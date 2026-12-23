// Прогон без графики: геометрия дороги + заезды ботом разной силы.
import { Track } from '../src/world/track.js';
import { Car } from '../src/game/car.js';
import { Run } from '../src/game/run.js';
import { Bot } from '../src/game/bot.js';
let bad = 0, gap = 0, minSep = 1e9, rmin = 1e9;
for (let seed = 1; seed <= 20; seed++) {
  const t = new Track(seed); t.extend(9000);
  for (let i = 1; i < t.x.length; i++) {
    gap = Math.max(gap, Math.abs(Math.hypot(t.x[i] - t.x[i - 1], t.z[i] - t.z[i - 1]) - 2), Math.abs(t.roadY(i * 2) - t.roadY(i * 2 - 2)) > 0.4 ? 9 : 0);
    if (t.z[i] <= t.z[i - 1]) bad++;
    rmin = Math.min(rmin, 1 / Math.abs(t.k[i] || 1e-9));
  }
  for (let i = 0; i < t.x.length; i += 6) for (let j = i + 40; j < Math.min(t.x.length, i + 200); j += 6) minSep = Math.min(minSep, Math.hypot(t.x[i] - t.x[j], t.z[i] - t.z[j]));
  for (let s = 0; s < 8800; s += 8) for (const v of [-300, -47, -20, -9, 9, 20, 47, 200]) {
    const a = t.pos(s, v, {}), b = t.pos(s + 1, v, {}), c = t.pos(s, v + 0.5, {});
    if ((b.x - a.x) * (c.z - a.z) - (b.z - a.z) * (c.x - a.x) <= 0) bad++;
  }
}
console.log(`дорога: 20 сидов по 9 км, разрыв ${gap.toFixed(3)} м, самопересечений/вывернутых ячеек ${bad}, мин. расстояние между витками ≥80 м пути: ${minSep.toFixed(0)} м, R мин ${rmin.toFixed(0)} м`);
const dt = 1 / 60;
for (const k of [0, 0.35, 0.6, 0.8, 1]) {
  const T = [], S = [], D = [], H = [], N = [], A = []; let cr = 0, hd = 0, bk = 0, sp = 0, n = 0;
  for (let seed = 1; seed <= 16; seed++) {
    const t = new Track(seed), c = new Car(t), r = new Run(t, c, seed), b = new Bot(k, seed);
    while (!r.over && r.time < 600) { r.update(dt, b.step(dt, c, r)); sp += c.V; n++; for (const e of r.events) { if (e.type === 'crash') cr++; if (e.type === 'headon' || e.type === 'rear') hd++; if (e.type === 'bank') bk++; } r.events.length = 0; if (!isFinite(c.x)) throw 'NaN'; }
    T.push(r.time); S.push(r.score); D.push(r.dist); H.push(r.drift / r.time); N.push(r.near); A.push(r.bestDrift * 57.3);
  }
  const m = (a) => a.sort((x, y) => x - y)[a.length >> 1]; m(T);
  console.log(`бот ${k}: время ${T[0].toFixed(0)}..${m(T).toFixed(0)}..${T.at(-1).toFixed(0)} с, очки ~${m(S)}, путь ~${m(D).toFixed(0)} м, v ${(sp / n * 3.6).toFixed(0)} км/ч, в заносе ${(m(H) * 100).toFixed(0)}%, угол макс ${m(A).toFixed(0)}°, на заезд: ударов ${(cr / 16).toFixed(1)}, ДТП ${(hd / 16).toFixed(1)}, связок ${(bk / 16).toFixed(1)}, впритирку ${m(N)}`);
}
