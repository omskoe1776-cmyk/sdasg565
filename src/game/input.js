// Клавиатура, касания, геймпад → { steer −1..1, hand }
export class Input {
  constructor(el, on) {
    this.k = new Set(); this.p = new Map(); this.on = on; this.last = 'key'; this.pad = {};
    addEventListener('keydown', (e) => { if (/^(Arrow|Space)/.test(e.code) && !/^(INPUT|BUTTON|A)$/.test(document.activeElement?.tagName)) e.preventDefault(); if (e.repeat) return; this.last = 'key'; this.k.add(e.code); on.key(e.code, e); });
    addEventListener('keyup', (e) => this.k.delete(e.code)); addEventListener('blur', () => { this.k.clear(); this.p.clear(); });
    const up = (e) => this.p.delete(e.pointerId);
    el.addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse' && e.button) return; e.preventDefault(); this.last = e.pointerType === 'mouse' ? 'key' : 'touch'; this.p.set(e.pointerId, e.clientX); }, { passive: false });
    el.addEventListener('pointermove', (e) => { if (this.p.has(e.pointerId)) this.p.set(e.pointerId, e.clientX); }); addEventListener('pointerup', up); addEventListener('pointercancel', up); el.addEventListener('contextmenu', (e) => e.preventDefault());
  }
  read() {
    const k = this.k, h = (...a) => a.some((c) => k.has(c)); let s = (h('ArrowRight', 'KeyD') ? 1 : 0) - (h('ArrowLeft', 'KeyA') ? 1 : 0), hand = h('Space', 'ShiftLeft', 'ArrowDown', 'KeyS');
    const P = [...this.p.values()]; if (P.length) { s = P[0] < innerWidth / 2 ? -1 : 1; if (P.length > 1) hand = true; }
    const g = [...(navigator.getGamepads?.() || [])].find((x) => x?.connected);
    if (g) { const a = g.axes[0] || 0, d = (g.buttons[15]?.pressed ? 1 : 0) - (g.buttons[14]?.pressed ? 1 : 0); if (Math.abs(a) > 0.14 || d) { s = d || Math.sign(a) * Math.min(1, (Math.abs(a) - 0.14) / 0.72); this.last = 'pad'; } if (g.buttons[0]?.pressed || g.buttons[5]?.pressed || g.buttons[7]?.value > 0.4) hand = true;
      for (const [i, c] of [[9, 'Escape'], [0, 'Enter'], [3, 'KeyR']]) { const p = !!g.buttons[i]?.pressed; if (p && !this.pad[i]) this.on.key(c, null, true); this.pad[i] = p; } }
    return { steer: s, hand };
  }
}
