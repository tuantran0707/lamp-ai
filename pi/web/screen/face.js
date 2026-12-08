// Procedural robot face for the 5" screen. No images, just canvas drawing.
const PRESETS = {
  idle:      { eyeH: 1.0,  eyeW: 1.0,  lid: 0,    happy: 0, brow: 0,    mouth: 0.42,  open: 0,    rgb: [133, 229, 239] },
  speaking:  { eyeH: 1.0,  eyeW: 1.0,  lid: 0,    happy: 0, brow: 0,    mouth: 0.3,   open: 0,    rgb: [94, 231, 255] },
  happy:     { eyeH: 1.0,  eyeW: 1.05, lid: 0,    happy: 1, brow: 0,    mouth: 0.85,  open: 0.12, rgb: [125, 255, 178] },
  listening: { eyeH: 1.18, eyeW: 1.08, lid: 0,    happy: 0, brow: 0.42, mouth: 0.22,  open: 0.08, rgb: [94, 231, 255] },
  thinking:  { eyeH: 0.8,  eyeW: 1.0,  lid: 0.15, happy: 0, brow: 0.3,  mouth: 0,     open: 0,    rgb: [182, 156, 255] },
  concerned: { eyeH: 0.92, eyeW: 0.95, lid: 0.1,  happy: 0, brow: -0.8, mouth: -0.35, open: 0,    rgb: [255, 195, 94] },
  sleepy:    { eyeH: 0.24, eyeW: 1.0,  lid: 0.55, happy: 0, brow: 0,    mouth: 0,     open: 0,    rgb: [94, 143, 255] },
  surprised: { eyeH: 1.3,  eyeW: 1.1,  lid: 0,    happy: 0, brow: 0.8,  mouth: 0,     open: 0.6,  rgb: [94, 231, 255] },
};
const BG = '#0b1020';

export class Face {
  constructor(canvas, { lowPower = false } = {}) {
    this.c = canvas;
    this.ctx = canvas.getContext('2d');
    this.lowPower = lowPower;
    this.frameInterval = lowPower ? 49 : 33;
    this.expr = 'idle';
    this.speaking = false;
    this.p = structuredClone(PRESETS.idle);
    this.look = { x: 0, y: 0 };
    this.lookTarget = { x: 0, y: 0 };
    this.nextLook = 0;
    this.nextBlink = performance.now() + 2500;
    this.blinkStart = -1;
    this.last = 0;
    this.resize();
    window.addEventListener('resize', () => this.resize());
  }

  resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, this.lowPower ? 1 : 2);
    const r = this.c.getBoundingClientRect();
    this.c.width = Math.max(1, Math.round(r.width * dpr));
    this.c.height = Math.max(1, Math.round(r.height * dpr));
  }

  setExpression(expr) { this.expr = PRESETS[expr] ? expr : 'idle'; }
  setSpeaking(on) { this.speaking = !!on; }

  start() {
    const tick = (now) => {
      if (now - this.last >= this.frameInterval) {
        this.draw(now, Math.min(0.1, (now - this.last) / 1000));
        this.last = now;
      }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }

  update(now, dt) {
    const target = PRESETS[this.expr];
    const k = Math.min(1, dt * 8);
    for (const key of Object.keys(target)) {
      if (key === 'rgb') this.p.rgb = this.p.rgb.map((v, i) => v + (target.rgb[i] - v) * k);
      else this.p[key] += (target[key] - this.p[key]) * k;
    }
    if (this.expr === 'thinking') this.lookTarget = { x: 0.6, y: -0.6 };
    else if (now > this.nextLook) {
      this.lookTarget = { x: (Math.random() - 0.5) * 1.2, y: (Math.random() - 0.5) * 0.6 };
      this.nextLook = now + 2000 + Math.random() * 3000;
    }
    this.look.x += (this.lookTarget.x - this.look.x) * Math.min(1, dt * 6);
    this.look.y += (this.lookTarget.y - this.look.y) * Math.min(1, dt * 6);
    if (now > this.nextBlink && this.expr !== 'sleepy') {
      this.blinkStart = now;
      this.nextBlink = now + 2500 + Math.random() * 3500;
    }
  }

  blinkFactor(now) {
    if (this.blinkStart < 0) return 1;
    const t = (now - this.blinkStart) / 160;
    if (t >= 1) { this.blinkStart = -1; return 1; }
    return Math.max(0.06, 1 - Math.sin(t * Math.PI));
  }

  draw(now, dt) {
    this.update(now, dt);
    const { ctx } = this;
    const W = this.c.width, H = this.c.height, p = this.p;
    const u = Math.min(W / 2.1, H / 1.25);
    const cx = W / 2, cy = H * 0.44;
    const col = (a = 1) => `rgba(${p.rgb.map(Math.round).join(',')},${a})`;
    const t = now / 1000;
    ctx.fillStyle = BG;
    ctx.fillRect(0, 0, W, H);

    const blink = this.blinkFactor(now);
    const ew = u * 0.3 * p.eyeW, eh = u * 0.38 * p.eyeH * blink;
    const lx = this.look.x * u * 0.06, ly = this.look.y * u * 0.05;
    const eyeY = cy - u * 0.08 + ly;
    for (const side of [-1, 1]) {
      const x = cx + side * u * 0.42 + lx;
      ctx.save();
      ctx.shadowColor = col(0.8);
      ctx.shadowBlur = this.lowPower ? 0 : u * 0.025;
      if (p.happy < 0.98) {  // normal rounded eye
        ctx.globalAlpha = 1 - p.happy;
        ctx.fillStyle = col();
        ctx.beginPath();
        ctx.ellipse(x, eyeY, ew / 2, eh / 2, 0, 0, Math.PI * 2);
        ctx.fill();
        if (eh > ew * 0.42) {
          ctx.shadowBlur = 0;
          ctx.fillStyle = '#183248';
          ctx.beginPath();
          ctx.ellipse(x + lx * 0.4, eyeY, ew * 0.26, eh * 0.33, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = '#fff9ee';
          ctx.beginPath();
          ctx.ellipse(x + lx * 0.4 - ew * 0.08, eyeY - eh * 0.13, ew * 0.08, eh * 0.07, 0, 0, Math.PI * 2);
          ctx.fill();
          ctx.beginPath();
          ctx.arc(x + lx * 0.4 + ew * 0.1, eyeY + eh * 0.15, ew * 0.035, 0, Math.PI * 2);
          ctx.fill();
        }
      }
      if (p.happy > 0.02) {  // ^ ^ happy eyes
        ctx.globalAlpha = p.happy;
        ctx.strokeStyle = col();
        ctx.lineWidth = u * 0.06;
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.arc(x, eyeY + ew * 0.25, ew * 0.45, Math.PI * 1.12, Math.PI * 1.88);
        ctx.stroke();
      }
      ctx.restore();
      ctx.fillStyle = `rgba(251, 153, 175, ${0.44 + 0.32 * p.happy})`;
      ctx.beginPath();
      ctx.ellipse(x + side * ew * 0.48, cy + u * 0.16, ew * 0.34, u * 0.035, side * -0.14, 0, Math.PI * 2);
      ctx.fill();
      if (p.lid > 0.02) {  // eyelid
        ctx.fillStyle = BG;
        ctx.fillRect(x - ew, eyeY - eh / 2 - u * 0.2, ew * 2, u * 0.2 + eh * p.lid);
      }
      if (Math.abs(p.brow) > 0.12) {  // eyebrows
        const yb = eyeY - u * 0.38 * p.eyeH / 2 - u * 0.1;
        const inner = x - side * ew * 0.55, outer = x + side * ew * 0.55;
        const yi = p.brow < 0 ? yb + p.brow * u * 0.09 : yb - p.brow * u * 0.06;
        const yo = p.brow < 0 ? yb - p.brow * u * 0.03 : yb - p.brow * u * 0.06;
        ctx.strokeStyle = col(0.9);
        ctx.lineWidth = u * 0.035;
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(inner, yi);
        ctx.quadraticCurveTo(x, Math.min(yi, yo) - u * 0.045, outer, yo);
        ctx.stroke();
      }
    }

    // mouth
    let open = p.open;
    if (this.speaking) open = Math.max(open, 0.1 + 0.3 * Math.abs(Math.sin(t * 13) * Math.sin(t * 7.3 + 1)));
    const my = cy + u * 0.31, mw = u * (0.14 + 0.09 * p.happy), curve = p.mouth * u * 0.20;
    ctx.save();
    ctx.shadowColor = col(0.6);
    ctx.shadowBlur = this.lowPower ? 0 : u * 0.05;
    ctx.beginPath();
    ctx.moveTo(cx - mw, my);
    ctx.quadraticCurveTo(cx, my + curve, cx + mw, my);
    if (open > 0.03) {
      ctx.quadraticCurveTo(cx, my + curve + open * u * 0.38, cx - mw, my);
      ctx.fillStyle = col();
      ctx.fill();
    } else {
      ctx.strokeStyle = col();
      ctx.lineWidth = u * 0.045;
      ctx.lineCap = 'round';
      ctx.stroke();
    }
    ctx.restore();

    // extras
    ctx.fillStyle = col(0.9);
    if (this.expr === 'thinking') {
      for (let i = 0; i < 3; i++) {
        const a = 0.3 + 0.7 * Math.max(0, Math.sin(t * 5 - i * 0.8));
        ctx.globalAlpha = a;
        ctx.beginPath();
        ctx.arc(cx + u * 0.75 + i * u * 0.09, cy - u * 0.45 - i * u * 0.05, u * 0.03, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.globalAlpha = 1;
    } else if (this.expr === 'listening') {
      for (let i = 0; i < 5; i++) {
        const h = u * (0.04 + 0.08 * Math.abs(Math.sin(t * 9 + i * 1.3)));
        ctx.beginPath();
        ctx.roundRect(cx + (i - 2) * u * 0.065 - u * 0.014, my + u * 0.22 - h / 2, u * 0.028, h, u * 0.014);
        ctx.fill();
      }
    } else if (this.expr === 'sleepy') {
      ctx.font = `${Math.round(u * 0.12)}px sans-serif`;
      for (let i = 0; i < 3; i++) {
        const ph = (t * 0.4 + i / 3) % 1;
        ctx.globalAlpha = 1 - ph;
        ctx.fillText('z', cx + u * 0.65 + ph * u * 0.25, cy - u * 0.3 - ph * u * 0.35);
      }
      ctx.globalAlpha = 1;
    }
  }
}
