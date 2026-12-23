import { Track } from './world/track.js';
import { Stage } from './stage.js';
import { U } from './render/shared.js';
import { Car } from './game/car.js';
import { Run } from './game/run.js';
import { Bot } from './game/bot.js';
const qp = new URLSearchParams(location.search), shot = qp.get('shot'), canvas = document.getElementById('c');
if (shot !== null) {
  const st = new Stage(canvas, qp.get('q') || 'high'), track = new Track(+(qp.get('seed') || 7)), s = +(qp.get('dist') || 200), sun = +(qp.get('sun') || 0.7);
  await st.load(track); st.setCar(qp.get('car') || 'car_coupe', +(qp.get('paint') || 0));
  const car = new Car(track), run = new Run(track, car, 1), bot = new Bot(+(qp.get('skill') || 1), 1); let fxT = 0; car.reset(Math.max(20, s - 220)); run.traffic.next = car.s + 90; run.traffic.next = Math.max(260, run.traffic.next);
  st.track = track; for (let i = 0; i < 3000 && car.s < s; i++) { run.update(1 / 60, bot.step(1 / 60, car, run)); run.sun = 1; run.over = false; st.chase.update(car, track, 1 / 60, i === 0); if (s - car.s < 60) { st.fx.car(car, 1 / 60); st.fx.update(1 / 60, st.cam, 0.3, 0); } }
  st.chase.update(car, track, 0, false); if (qp.get('orbit')) st.chase.orbit(car, 0, st.tall, +qp.get('orbit'));
  if (qp.get('free')) { const [v, h, yaw, pit] = qp.get('free').split(',').map(Number), p = track.pos(s, v, {}), f = track.frame(s, {}); st.cam.position.set(p.x, f.y + h, p.z); st.cam.rotation.set(pit || 0, f.h + Math.PI + yaw, 0, 'YXZ'); st.cam.updateMatrixWorld(); }
  U.uTime.value = 40; st.render(run, sun, 0, true);
  window.__info = { calls: st.post.calls, tris: st.post.tris, tex: st.r.info.memory.textures, geo: st.r.info.memory.geometries, s: car.s | 0, v: +car.v.toFixed(1), beta: +car.beta.toFixed(2), sec: track.sectionAt(car.s).type }; st.r.getContext().finish(); window.__ready = true;
}
