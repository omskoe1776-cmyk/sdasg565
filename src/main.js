import { Track } from './world/track.js';
import { Stage } from './stage.js';
import { U } from './render/shared.js';
import { Car } from './game/car.js';
import { Run } from './game/run.js';
import { Bot } from './game/bot.js';
import { UI } from './ui/ui.js';
import { lang0, num, T } from './ui/i18n.js';
import { Input } from './game/input.js';
import { Audio } from './audio/audio.js';
import { Moment, card } from './ui/card.js';
const qp = new URLSearchParams(location.search), shot = qp.get('shot'), canvas = document.getElementById('c');
if (shot !== null) {
  const st = new Stage(canvas, qp.get('q') || 'high'), track = new Track(+(qp.get('seed') || 7)), s = +(qp.get('dist') || 200), sun = +(qp.get('sun') || 0.7);
  await st.load(track); st.setCar(qp.get('car') || 'car_coupe', +(qp.get('paint') || 0));
  const car = new Car(track), run = new Run(track, car, 1), bot = new Bot(+(qp.get('skill') || 1), 1); let fxT = 0; car.reset(Math.max(20, s - 220)); run.traffic.next = car.s + 90; run.traffic.next = Math.max(260, run.traffic.next);
  st.track = track; for (let i = 0; i < 3000 && car.s < s; i++) { run.update(1 / 60, bot.step(1 / 60, car, run)); run.sun = 1; run.over = false; st.chase.update(car, track, 1 / 60, i === 0); if (s - car.s < 60) { st.fx.car(car, 1 / 60); st.fx.update(1 / 60, st.cam, 0.3, 0); } }
  st.chase.update(car, track, 0, false); if (qp.get('orbit')) st.chase.orbit(car, 0, st.tall, +qp.get('orbit'));
  if (qp.get('ring')) { const [a, d, h, fv, sd] = qp.get('ring').split(',').map(Number), c = st.cam, y = car.yaw + a, p = track.project(car.x + Math.sin(y) * d, car.z + Math.cos(y) * d, car.s); c.position.set(car.x + Math.sin(y) * d, Math.max(car.y + h, track.roadY(p.s) + 0.35), car.z + Math.cos(y) * d); c.up.set(0, 1, 0); c.lookAt(car.x - Math.cos(y) * (sd || 0), car.y + 0.75, car.z + Math.sin(y) * (sd || 0)); c.fov = fv || 45; c.updateProjectionMatrix(); c.updateMatrixWorld(); }
  if (qp.get('free')) { const [v, h, yaw, pit] = qp.get('free').split(',').map(Number), p = track.pos(s, v, {}), f = track.frame(s, {}); st.cam.position.set(p.x, f.y + h, p.z); st.cam.rotation.set(pit || 0, f.h + Math.PI + yaw, 0, 'YXZ'); st.cam.updateMatrixWorld(); }
  if (qp.get('traf')) { run.traffic.list.length = 0; for (const q of qp.get('traf').split(';')) { const [t, d, on] = q.split(','); run.traffic.list.push({ id: 900 + +d, type: 'traffic_' + t, len: 4, wid: 1.8, s: car.s + +d, v: +on ? -2.8 : 2.9, dirS: +on ? -1 : 1, V: 14, dead: 0, spin: 0, ci: (+d * 0.37) % 1, yaw: 0 }); } }
  U.uTime.value = 40; st.render(run, sun, 0, true);
  window.__info = { calls: st.post.calls, tris: st.post.tris, tex: st.r.info.memory.textures, geo: st.r.info.memory.geometries, s: car.s | 0, v: +car.v.toFixed(1), beta: +car.beta.toFixed(2), sec: track.sectionAt(car.s).type }; st.r.getContext().finish(); window.__ready = true;
} else play().catch((e) => { console.error(e); document.getElementById('ui').innerHTML = `<p style="position:absolute;inset:0;display:grid;place-items:center;text-align:center;padding:30px">${T(lang0).err}</p>`; });

async function play() {
  const KEY = 'sundrift1', save = (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } })(), mob = matchMedia('(pointer:coarse)').matches;
  const cfg = { lang: lang0, sound: true, quality: 'auto', autoQ: mob ? 'low' : 'medium', paint: 0, car: 'car_coupe', best: 0, runs: 0, ...save, cars: [] };
  const store = () => { const { cars, ...o } = cfg; try { localStorage.setItem(KEY, JSON.stringify(o)); } catch { /* приватный режим */ } };
  document.documentElement.lang = cfg.lang; const snd = new Audio(); snd.on = cfg.sound; const mo = new Moment(), ui = new UI(document.getElementById('ui'), act, cfg), input = new Input(canvas, { key });
  const st = new Stage(canvas, cfg.quality === 'auto' ? cfg.autoQ : cfg.quality), newSeed = () => 1 + ((Math.random() * 1e6) | 0); let seed = +(qp.get('seed') || 0) || (cfg.runs ? newSeed() : 7), track = new Track(seed), run, car, mode = 'load', tr = 1, clock = 0, overT = 0, vis = 1, from = null, res = null;
  await st.load(track, (k) => ui.progress(k)); cfg.cars = st.cars(); if (!cfg.cars.includes(cfg.car)) cfg.car = cfg.cars[0]; st.setCar(cfg.car, cfg.paint); st.track = track;
  function fresh(v, V) { car = new Car(track); run = new Run(track, car, seed); car.reset(150, v); car.V = V; run.s0 = car.s; st.tv.clear(); st.fx.clear(); mo.reset(); ui.sun = 1; vis = 1; res = null; }
  function toMenu(rebuild) { if (rebuild) { seed = newSeed(); track = new Track(seed); st.setTrack(track); } fresh(3.1, 0); car.wheel = 0.35; mode = 'menu'; ui.res = null; ui.build('menu'); st.chase.orbit(car, clock, st.tall); st.world.update(0, 0.62, car.s, st.cam, true); }
  function begin() { snd.start(); snd.set(cfg.sound); cfg.runs++; store(); mode = 'play'; tr = 0; from = { p: st.cam.position.clone(), q: st.cam.quaternion.clone(), f: st.cam.fov }; st.chase.update(car, track, 0, true); ui.show('play'); }
  function again() { ui.fade(true); setTimeout(() => { seed = newSeed(); track = new Track(seed); st.setTrack(track); fresh(2.7, 20); st.chase.update(car, track, 0, true); st.world.update(0, 1, car.s, st.cam, true); begin(); tr = 1; ui.fade(false); last = performance.now(); }, 150); }
  function finish() { const rec = run.score > cfg.best; if (rec) cfg.best = Math.round(run.score); store(); res = { score: Math.round(run.score), best: cfg.best, rec: rec && run.score > 0, time: run.time, dist: run.dist, chain: run.best, near: run.near }; mode = 'over'; ui.result(res); ui.show('over'); }
  async function share() { const r = res; if (!r) return; const { blob } = await card(mo, canvas, r, cfg.lang), f = new File([blob], 'sundrift.jpg', { type: 'image/jpeg' }), text = T(cfg.lang).shareText(num(r.score)), url = /^http/.test(location.href) ? location.href.split(/[?#]/)[0] : undefined; if (navigator.canShare?.({ files: [f] }) && mob) { try { await navigator.share({ files: [f], text, url }); return; } catch (e) { if (e.name === 'AbortError') return; } } const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'sundrift.jpg'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); navigator.clipboard?.writeText(`${text} ${url || ''}`).catch(() => 0); ui.toast(T(cfg.lang).saved); }
  function act(a, v) {
    if (a === 'drive') { if (mode === 'menu') begin(); } else if (a === 'again') { if (mode !== 'load') again(); } else if (a === 'menu') { ui.fade(true); setTimeout(() => { toMenu(true); ui.fade(false); last = performance.now(); }, 160); } else if (a === 'pause') { if (mode === 'play') { mode = 'pause'; ui.show('pause'); } } else if (a === 'resume') { if (mode === 'pause') { mode = 'play'; ui.show('play'); last = performance.now(); } } else if (a === 'share') share();
    else { if (a === 'sound') { cfg.sound = !cfg.sound; snd.start(); snd.set(cfg.sound); } if (a === 'lang') { cfg.lang = cfg.lang === 'ru' ? 'en' : 'ru'; document.documentElement.lang = cfg.lang; } if (a === 'paint') { cfg.paint = v; st.setCar(cfg.car, v); } if (a === 'car') { cfg.car = v; st.setCar(v, cfg.paint); } if (a === 'quality') { const L = ['auto', 'low', 'medium', 'high']; cfg.quality = L[(L.indexOf(cfg.quality) + 1) % 4]; st.scale = 1; st.setQuality(cfg.quality === 'auto' ? cfg.autoQ : cfg.quality); st.resize(); } store(); ui.build(); }
    if (document.activeElement?.blur) document.activeElement.blur();
  }
  function key(c, e, pad) { if (c === 'Escape' || c === 'KeyP') act(mode === 'play' ? 'pause' : 'resume'); else if (c === 'KeyM' && !pad) act('sound'); else if (c === 'KeyR' && (mode === 'play' || mode === 'over' || mode === 'pause')) again(); else if ((c === 'Enter' || (c === 'Space' && mode !== 'over')) && (pad || document.activeElement?.tagName !== 'BUTTON')) { if (mode === 'menu') act('drive'); else if (mode === 'over' && overT > 1.2) again(); else if (mode === 'pause') act('resume'); } }
  addEventListener('resize', () => st.resize()); document.addEventListener('visibilitychange', () => { if (document.hidden) { act('pause'); snd.x?.suspend(); } else snd.x?.resume(); });
  // события заезда → картинка и звук
  function events() { const t = T(cfg.lang); for (const e of run.events) {
    if (e.type === 'link') ui.pop(); if (e.type === 'bank') { ui.note(`+${num(e.pts)}`); ui.gain(e.gain); snd.bank(Math.min(1, e.pts / 4000)); } if (e.type === 'near') { ui.note(t.close); ui.pop(); snd.whoosh(e.side); st.chase.kick(0.16); }
    if (e.type === 'lost') ui.note(t.lost); if (e.type === 'crash' || e.type === 'tap') { st.chase.kick(e.type === 'crash' ? 0.8 : 0.35); snd.hit(e.type === 'crash' ? 0.7 : 0.3); } if (e.type === 'impact') { st.chase.kick(1.3); snd.hit(1); const x = car.x + Math.sin(car.yaw) * 2, z = car.z + Math.cos(car.yaw) * 2; st.fx.sparks(x, car.y + 0.5, z, 0, 0, 40); for (let i = 0; i < 12; i++) st.fx.smoke(x, car.y + 0.4, z, (Math.random() - 0.5) * 7, 1.5, (Math.random() - 0.5) * 7, 0.8, 1.2, 0.3, 0.5); if (navigator.vibrate) navigator.vibrate(60); } if (e.type === 'over') { overT = 0; mode = 'end'; }
  } run.events.length = 0; }
  // подбор качества по времени кадра
  const M = { n: 0, t: 0, skip: 60, tried: false }; function tuneQ(dt) { if (cfg.quality !== 'auto' || document.hidden) return; if (M.skip-- > 0) return; M.n++; M.t += dt; if (M.n < 100) return; const a = M.t / M.n * 1000; M.n = M.t = 0; const L = ['low', 'medium', 'high'], i = L.indexOf(st.qn);
    if (a > 21.5) { if (st.scale > 0.8) st.scale = +(st.scale - 0.12).toFixed(2); else if (i > 0) { st.setQuality(L[i - 1]); st.scale = 1; M.tried = true; } else if (st.scale > 0.6) st.scale = +(st.scale - 0.1).toFixed(2); else return; cfg.autoQ = st.qn; store(); st.resize(); M.skip = 60; } else if (a < 17.4 && !M.tried && !mob && i < 2 && ++M.ok > 3) { M.tried = true; st.setQuality(L[i + 1]); cfg.autoQ = st.qn; store(); M.skip = 60; } }
  M.ok = 0; let last = performance.now(), acc = 0, slow = 1; toMenu(false); if (qp.get('auto')) { cfg.bot = new Bot(+(qp.get('skill') || 1), 1); }
  function frame(now, fixed) {
    const raw = fixed || (now - last) / 1000, dt = Math.min(0.05, raw); last = now; clock += dt; let sun = 0.62 + 0.1 * Math.sin(clock * 0.05);
    if (mode === 'pause') { input.read(); snd.frame({ play: false, car, tun: 0, sun: run.sun, pause: true }); return; }
    st.live = mode !== 'menu';
    if (mode === 'play' || mode === 'end' || mode === 'over') {
      const live = mode === 'play'; slow += ((live ? 1 : 0.35) - slow) * Math.min(1, dt * 2); acc += dt * slow; const inp = live ? (cfg.bot ? null : input.read()) : (input.read(), { steer: 0, hand: true });
      while (acc > 1 / 120) { acc -= 1 / 120; if (live) { run.update(1 / 120, inp || cfg.bot.step(1 / 120, car, run)); events(); if (mode !== 'play') break; } else if (car.V > 0.4) { car.update(1 / 120, { steer: 0, hand: false }); car.V *= 1 - 0.9 / 120; if (car.V < 9) car.V = Math.max(0, car.V - 5 / 120); run.traffic.update(1 / 120, car.s); } }
      st.fx.car(car, dt * slow); vis += (run.sun - vis) * (1 - Math.exp(-1.7 * dt)); sun = vis; st.chase.update(car, track, dt, false);
      if (tr < 1) { tr = Math.min(1, tr + dt / 1.25); const k = tr * tr * (3 - 2 * tr), c = st.cam, p = c.position.clone(), q = c.quaternion.clone(), f = c.fov; c.position.lerpVectors(from.p, p, k); c.position.y += Math.sin(k * Math.PI) * 0.5; c.quaternion.slerpQuaternions(from.q, q, k); c.fov = from.f + (f - from.f) * k; c.updateProjectionMatrix(); c.updateMatrixWorld(); c.fov = f; }
      if (mode === 'end' || mode === 'over') { overT += dt; if (mode === 'end' && overT > 1.1) finish(); }
      if (live) { ui.hud(run, car, dt); const h = T(cfg.lang), tch = input.last === 'touch' || (mob && input.last !== 'pad'), n = run.time; ui.hint(cfg.runs <= 3 ? (n > 0.8 && n < 5 ? (tch ? h.hTouch : h.hKey) : n > 5.4 && n < 9 ? (tch ? h.hTouch2 : h.hKey2) : n > 11 && n < 15 ? h.hSun : '') : ''); }
    } else if (mode === 'menu') { input.read(); st.chase.orbit(car, clock, st.tall); }
    st.render(run, sun, dt); if (mode === 'play' && car.drift && car.slip > 0.3 && Math.abs(car.v) < 6.2) mo.take(canvas, car.slip * 10 + run.mult * 2 + (sun < 0.6 ? 2 : 0), dt);
    if (mode === 'over' && !mo.ok) mo.take(canvas, 1, 9); // заезд без заноса: на карточку идёт финальный кадр
    snd.frame({ play: mode === 'play', car, tun: track.inTunnel(car.s) ? 1 : 0, sun }); if (!fixed) tuneQ(raw);
  }
  window.__game = { frame, act, get mode() { return mode; }, get run() { return run; }, st, cfg, mo, card: () => card(mo, canvas, res, cfg.lang) };
  if (!qp.get('manual')) st.r.setAnimationLoop((t) => frame(t)); window.__ready = true;
}
