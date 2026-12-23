import '@fontsource-variable/sofia-sans-extra-condensed'; import '@fontsource-variable/sofia-sans-condensed'; import './ui.css';
import { T, num } from './i18n.js';
import { PAINTS } from '../game/vehicles.js';
const el = (h) => { const d = document.createElement('div'); d.innerHTML = h.trim(); return d.firstChild; };
export class UI {
  constructor(root, act, cfg) { this.root = root; this.act = act; this.cfg = cfg; this.build(); }
  get t() { return T(this.cfg.lang); }
  build(state) {
    const t = this.t, c = this.cfg, st = state || this.state || 'load', hex = (x) => '#' + ({ 0: 'c2321d', 1: '17767f', 2: 'e6dabb', 3: 'd2922a', 4: '2a5f43', 5: '27406b' }[x]);
    const opts = `<button class="opt" data-a="sound">${t.sound}: <b>${c.sound ? t.on : t.off}</b></button><button class="opt" data-a="quality">${t.quality}: <b>${t[c.quality]}</b></button><button class="opt" data-a="lang"><b>${c.lang === 'ru' ? 'English' : 'Русский'}</b></button>`;
    const sunSvg = (id) => `<svg viewBox="0 0 340 74"><defs><clipPath id="k${id}"><rect x="0" y="-20" width="340" height="80"/></clipPath></defs><g clip-path="url(#k${id})"><circle class="ds" cx="170" cy="30" r="22" fill="#ffb24d"/></g><path class="hz" d="M0 60H340" stroke="#f6ecdb" stroke-width="2"/><path class="gn" d="M170 60H170" stroke="#ffb24d" stroke-width="5"/></svg>`;
    this.root.innerHTML = `
<section class="scr load" data-s="load"><div>${sunSvg('l')}<p>${t.loading}</p></div></section>
<section class="scr menu shade" data-s="menu"><div><h1>SUNDRIFT</h1><p class="tag">${t.tag}</p></div>
 <div class="low"><button class="go" data-a="drive">${t.drive}</button>
 ${c.cars.length > 1 ? `<div class="cars">${c.cars.map((n) => `<button data-car="${n}" class="${n === c.car ? 'on' : ''}">${CAR[n]?.[c.lang] || n}</button>`).join('')}</div>` : ''}
 <div class="sw">${PAINTS.map((p, i) => `<button data-p="${i}" aria-label="${p[c.lang === 'ru' ? 0 : 1]}" class="${i === c.paint ? 'on' : ''}"><i style="--c:${hex(i)}"></i></button>`).join('')}<span class="swn">${PAINTS[c.paint][c.lang === 'ru' ? 0 : 1]}</span></div>
 <div class="row"><span>${c.best ? `${t.best}: ${num(c.best)}` : t.nobest}</span>${opts}</div></div></section>
<section class="scr hud" data-s="play"><div class="sun">${sunSvg('h')}</div><div class="sc"><span>0</span><small></small></div><div class="ch"><span></span><b></b></div><div class="note"></div><div class="sp"><span>0</span><small>${t.kmh}</small></div><button class="pz" data-a="pause" aria-label="${t.paused}"></button><div class="hint"></div></section>
<section class="scr pause shade" data-s="pause"><h2>${t.paused}</h2><button class="go" data-a="resume">${t.resume}</button><div class="row"><button class="lnk" data-a="again">${t.again}</button><button class="lnk" data-a="menu">${t.menu}</button></div><div class="row">${opts}</div></section>
<section class="scr end shade" data-s="over"></section><div class="toast"></div><div class="fade"></div>`;
    const $ = (s) => this.root.querySelector(s); this.e = { sc: $('.sc span'), di: $('.sc small'), ch: $('.ch'), cs: $('.ch span'), cm: $('.ch b'), no: $('.note'), sp: $('.sp span'), ds: $('.hud .ds'), hz: $('.hud .hz'), gn: $('.hud .gn'), hint: $('.hint'), over: $('[data-s=over]'), toast: $('.toast'), fade: $('.fade'), lds: $('.load .ds') };
    this.root.onclick = (e) => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.a) this.act(b.dataset.a); if (b.dataset.p) this.act('paint', +b.dataset.p); if (b.dataset.car) this.act('car', b.dataset.car); };
    this.v = {}; this.hs = undefined; if (this.res) this.result(this.res); this.show(st);
  }
  show(s) { this.state = s; this.root.querySelectorAll('[data-s]').forEach((x) => x.classList.toggle('on', x.dataset.s === s)); }
  progress(k) { this.e.lds.setAttribute('cy', 90 - 62 * k); }
  set(k, n, v) { if (this.v[k] !== v) { this.v[k] = v; n.textContent = v; } }
  hud(run, car, dt) {
    const e = this.e, t = this.t, d = run.dist, s = run.sun; this.set('sc', e.sc, num(run.score)); this.set('di', e.di, d < 1000 ? `${Math.floor(d / 10) * 10} ${t.m}` : `${(d / 1000).toFixed(1).replace('.', this.cfg.lang === 'ru' ? ',' : '.')} ${t.km}`); this.set('sp', e.sp, String(Math.round(car.V * 3.6)));
    this.sun = this.sun === undefined ? s : this.sun + (s - this.sun) * Math.min(1, dt * 7); e.ds.setAttribute('cy', (84 - 62 * this.sun).toFixed(1)); e.ds.setAttribute('fill', s < 0.25 ? '#ff6a3a' : '#ffb24d');
    this.g = Math.max(0, (this.g || 0) - dt * 0.8); const w = this.g * 170; e.gn.setAttribute('d', `M${170 - w} 60H${170 + w}`);
    const on = run.chain > 60; e.ch.classList.toggle('on', on); if (on) { this.set('cs', e.cs, num(run.chain)); this.set('cm', e.cm, `×${run.mult}`); }
  }
  pop() { const b = this.e.cm; b.classList.remove('pop'); void b.offsetWidth; b.classList.add('pop'); }
  note(s) { const n = this.e.no; n.textContent = s; n.classList.remove('go1'); void n.offsetWidth; n.classList.add('go1'); }
  gain(k) { this.g = Math.min(1, k * 4.5); }
  hint(s) { if (this.hs === s) return; this.hs = s; if (s) this.e.hint.textContent = s; this.e.hint.classList.toggle('on', !!s); }
  toast(s) { const n = this.e.toast; n.textContent = s; n.classList.add('on'); clearTimeout(this.tt); this.tt = setTimeout(() => n.classList.remove('on'), 2200); }
  fade(on) { this.e.fade.classList.toggle('on', on); }
  result(r) {
    this.res = r; const t = this.t, m = Math.floor(r.time / 60), s = String(Math.floor(r.time % 60)).padStart(2, '0');
    this.e.over.innerHTML = `<div><h2>${t.over}</h2><div class="big">${num(r.score)}</div><p class="rec ${r.rec ? 'new' : ''}" style="margin-bottom:0">${r.rec ? t.newbest : `${t.best}: ${num(r.best)}`}</p></div>
<div class="low cols"><dl class="st"><dt>${t.time}</dt><dd>${m}:${s}</dd><dt>${t.dist}</dt><dd>${num(r.dist)} ${t.m}</dd><dt>${t.chain}</dt><dd>${num(r.chain)}</dd><dt>${t.near}</dt><dd>${r.near}</dd></dl>
<div class="low"><button class="go" data-a="again">${t.again}</button><div class="row"><button class="lnk" data-a="share">${t.share}</button><button class="lnk" data-a="menu">${t.menu}</button></div></div></div>`;
  }
}
export const CAR = { car_coupe: { ru: 'Купе', en: 'Coupe' }, car_roadster: { ru: 'Родстер', en: 'Roadster' }, car_rally: { ru: 'Ралли', en: 'Rally' }, car_hatch: { ru: 'Хэтчбек', en: 'Hatch' } };
