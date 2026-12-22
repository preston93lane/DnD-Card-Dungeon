// Visual + audio effects: particle canvas, floating text, slashes, shake, synth sounds, haptics.

const FX = (() => {
  const canvas = document.getElementById('fx');
  const ctx = canvas.getContext('2d');
  let W = 0, H = 0, dpr = 1;
  const parts = [];
  let running = false;

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth; H = window.innerHeight;
    canvas.width = W * dpr; canvas.height = H * dpr;
    canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  window.addEventListener('resize', resize);
  resize();

  const rand = (a, b) => a + Math.random() * (b - a);
  const pick = arr => arr[(Math.random() * arr.length) | 0];

  function loop() {
    ctx.clearRect(0, 0, W, H);
    for (let i = parts.length - 1; i >= 0; i--) {
      const p = parts[i];
      p.age += 1;
      if (p.age > p.life) { parts.splice(i, 1); continue; }
      const k = p.age / p.life;
      if (p.target) {
        // home in on a point, accelerating as we go
        const dx = p.target.x - p.x, dy = p.target.y - p.y;
        const d = Math.hypot(dx, dy) || 1;
        const pull = 0.6 + k * 2.4;
        p.vx = p.vx * 0.9 + (dx / d) * pull;
        p.vy = p.vy * 0.9 + (dy / d) * pull;
        if (d < 12) { p.age = p.life; }
      } else {
        p.vx *= p.drag; p.vy *= p.drag;
        p.vy += p.gravity;
      }
      p.x += p.vx; p.y += p.vy;
      p.rot += p.spin;
      const alpha = p.fade ? Math.max(0, 1 - k) : (k < 0.8 ? 1 : (1 - k) * 5);
      const size = p.size * (p.shrink ? (1 - k * 0.8) : (p.grow ? 1 + k * 2 : 1));
      ctx.globalAlpha = alpha * (p.alpha ?? 1);
      ctx.globalCompositeOperation = p.add ? 'lighter' : 'source-over';
      ctx.fillStyle = p.color;
      if (p.shape === 'rect') {
        ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot);
        ctx.fillRect(-size / 2, -size / 4, size, size / 2);
        ctx.restore();
      } else if (p.shape === 'spark') {
        ctx.strokeStyle = p.color; ctx.lineWidth = Math.max(1, size / 3); ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(p.x - p.vx * 3, p.y - p.vy * 3); ctx.stroke();
      } else if (p.shape === 'ring') {
        ctx.strokeStyle = p.color; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.arc(p.x, p.y, size, 0, Math.PI * 2); ctx.stroke();
      } else if (p.shape === 'heart') {
        ctx.save(); ctx.translate(p.x, p.y); ctx.scale(size / 10, size / 10);
        ctx.beginPath(); ctx.moveTo(0, 3);
        ctx.bezierCurveTo(-10, -5, -4, -12, 0, -6);
        ctx.bezierCurveTo(4, -12, 10, -5, 0, 3);
        ctx.fill(); ctx.restore();
      } else {
        ctx.beginPath(); ctx.arc(p.x, p.y, size, 0, Math.PI * 2); ctx.fill();
      }
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    if (parts.length) requestAnimationFrame(loop); else { running = false; ctx.clearRect(0, 0, W, H); }
  }

  function add(p) {
    parts.push(Object.assign({
      x: 0, y: 0, vx: 0, vy: 0, gravity: 0, drag: 0.98, size: 3, life: 60, age: 0,
      color: '#fff', shape: 'dot', rot: 0, spin: 0, fade: false, shrink: true, add: false,
    }, p));
    if (!running) { running = true; requestAnimationFrame(loop); }
  }

  function center(el) {
    const r = el.getBoundingClientRect();
    return { x: r.left + r.width / 2, y: r.top + r.height / 2, r };
  }

  // Explosion of particles from a point
  function burst(x, y, o = {}) {
    const n = o.count ?? 30;
    const spread = o.spread ?? 0.6;
    for (let i = 0; i < n; i++) {
      const a = o.angle != null ? o.angle + rand(-spread, spread) : rand(0, Math.PI * 2);
      const sp = rand(o.minSpeed ?? 1, o.speed ?? 6);
      add({
        x: x + rand(-(o.jitter ?? 0), o.jitter ?? 0), y: y + rand(-(o.jitter ?? 0), o.jitter ?? 0),
        vx: Math.cos(a) * sp, vy: Math.sin(a) * sp,
        gravity: o.gravity ?? 0.15, drag: o.drag ?? 0.96,
        size: rand(o.minSize ?? 1.5, o.size ?? 4), life: rand(o.minLife ?? 30, o.life ?? 60),
        color: pick(o.colors ?? ['#fff']), shape: o.shape ?? 'dot', add: o.add ?? true,
        spin: rand(-0.2, 0.2), fade: o.fade ?? false, shrink: o.shrink ?? true, grow: o.grow,
        alpha: o.alpha,
      });
    }
  }

  // Particles that spawn across a rect (card disintegration)
  function dissolve(rect, o = {}) {
    const n = o.count ?? 70;
    for (let i = 0; i < n; i++) {
      add({
        x: rand(rect.left, rect.right), y: rand(rect.top, rect.bottom),
        vx: rand(-1.2, 1.2) + (o.windX ?? 0), vy: rand(-3, -0.5) + (o.windY ?? 0),
        gravity: o.gravity ?? -0.03, drag: 0.97,
        size: rand(1.5, o.size ?? 4), life: rand(40, o.life ?? 90),
        color: pick(o.colors ?? ['#ff9a3c', '#ffcf5c', '#ff5a36', '#2b1a12']),
        shape: o.shape ?? 'rect', add: o.add ?? true, spin: rand(-0.3, 0.3), fade: true,
      });
    }
  }

  // Particles that stream from a rect to a target element
  function stream(rect, targetEl, o = {}) {
    const t = center(targetEl);
    const n = o.count ?? 40;
    for (let i = 0; i < n; i++) {
      setTimeout(() => add({
        x: rand(rect.left, rect.right), y: rand(rect.top, rect.bottom),
        vx: rand(-4, 4), vy: rand(-5, 1),
        target: { x: t.x, y: t.y }, size: rand(2, o.size ?? 5), life: 120,
        color: pick(o.colors ?? ['#ff6b8b', '#ffb3c6', '#fff']), shape: o.shape ?? 'dot',
        add: true, shrink: false,
      }), i * (o.stagger ?? 12));
    }
  }

  function floatText(text, x, y, cls = '') {
    const el = document.createElement('div');
    el.className = 'float-text ' + cls;
    el.textContent = text;
    el.style.left = x + 'px'; el.style.top = y + 'px';
    document.getElementById('fxLayer').appendChild(el);
    el.animate([
      { transform: 'translate(-50%,-50%) scale(.4)', opacity: 0 },
      { transform: 'translate(-50%,-90%) scale(1.25)', opacity: 1, offset: 0.2 },
      { transform: 'translate(-50%,-140%) scale(1)', opacity: 1, offset: 0.7 },
      { transform: 'translate(-50%,-200%) scale(.9)', opacity: 0 },
    ], { duration: 1400, easing: 'cubic-bezier(.2,.8,.2,1)' }).finished.then(() => el.remove());
  }

  function shake(intensity = 10, duration = 400) {
    const app = document.getElementById('app');
    const frames = [];
    const steps = 8;
    for (let i = 0; i <= steps; i++) {
      const k = 1 - i / steps;
      frames.push({ transform: i === steps ? 'none' : `translate(${rand(-1, 1) * intensity * k}px, ${rand(-1, 1) * intensity * k}px) rotate(${rand(-1, 1) * k * 0.6}deg)` });
    }
    return app.animate(frames, { duration, easing: 'linear' }).finished;
  }

  function flash(color = 'rgba(255,0,0,.45)', duration = 450) {
    const el = document.createElement('div');
    el.className = 'flash';
    el.style.background = `radial-gradient(ellipse at center, transparent 30%, ${color} 100%)`;
    document.getElementById('fxLayer').appendChild(el);
    el.animate([{ opacity: 0 }, { opacity: 1, offset: 0.15 }, { opacity: 0 }], { duration, easing: 'ease-out' })
      .finished.then(() => el.remove());
  }

  // Weapon slash: a bright arc drawn across a rect
  function slash(rect, o = {}) {
    const svgNS = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(svgNS, 'svg');
    svg.setAttribute('class', 'slash-svg');
    const pad = rect.width * 0.25;
    svg.style.left = (rect.left - pad) + 'px'; svg.style.top = (rect.top - pad) + 'px';
    const w = rect.width + pad * 2, h = rect.height + pad * 2;
    svg.setAttribute('width', w); svg.setAttribute('height', h);
    const lines = o.lines ?? 1;
    const color = o.color ?? '#fff6c2';
    const glow = o.glow ?? '#ffc93c';
    svg.innerHTML = `<defs><filter id="sg" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`;
    const paths = [];
    for (let i = 0; i < lines; i++) {
      const p = document.createElementNS(svgNS, 'path');
      const off = (i - (lines - 1) / 2) * w * 0.16;
      const d = o.claw
        ? `M ${w * 0.25 + off} ${h * 0.12} Q ${w * 0.5 + off + 10} ${h * 0.5} ${w * 0.62 + off} ${h * 0.9}`
        : `M ${w * 0.05} ${h * 0.15 + off} Q ${w * 0.55} ${h * 0.35 + off} ${w * 0.95} ${h * 0.85 + off}`;
      p.setAttribute('d', d);
      p.setAttribute('fill', 'none');
      p.setAttribute('stroke', color);
      p.setAttribute('stroke-width', o.width ?? 7);
      p.setAttribute('stroke-linecap', 'round');
      p.setAttribute('filter', 'url(#sg)');
      p.style.color = glow;
      svg.appendChild(p);
      paths.push(p);
    }
    document.getElementById('fxLayer').appendChild(svg);
    const anims = paths.map((p, i) => {
      const len = p.getTotalLength();
      p.style.strokeDasharray = len;
      p.style.strokeDashoffset = len;
      return p.animate([
        { strokeDashoffset: len, opacity: 1, strokeWidth: (o.width ?? 7) * 0.4 },
        { strokeDashoffset: 0, opacity: 1, strokeWidth: o.width ?? 7, offset: 0.35 },
        { strokeDashoffset: -len, opacity: 0, strokeWidth: 1 },
      ], { duration: o.duration ?? 520, delay: i * 70, easing: 'cubic-bezier(.3,.9,.3,1)', fill: 'both' }).finished;
    });
    return Promise.all(anims).then(() => svg.remove());
  }

  function confetti() {
    const colors = ['#ffd166', '#ef476f', '#06d6a0', '#118ab2', '#f78c6b', '#ffffff'];
    for (let i = 0; i < 160; i++) {
      add({
        x: rand(0, W), y: rand(-H * 0.4, -10), vx: rand(-1.5, 1.5), vy: rand(2, 6),
        gravity: 0.05, drag: 0.995, size: rand(6, 11), life: rand(160, 260),
        color: pick(colors), shape: 'rect', spin: rand(-0.25, 0.25), add: false, shrink: false,
      });
    }
  }

  // ---------- Sound (tiny WebAudio synth, no files) ----------
  const Sound = {
    ctx: null,
    on: localStorage.getItem('scoundrel.sound') !== 'off',
    init() {
      try {
        if (!this.ctx) this.ctx = new (window.AudioContext || window.webkitAudioContext)();
        if (this.ctx.state === 'suspended') this.ctx.resume();
      } catch { /* no audio */ }
    },
    tone(freq, dur, { type = 'sine', vol = 0.15, to = null, delay = 0, attack = 0.005 } = {}) {
      if (!this.on || !this.ctx) return;
      const c = this.ctx, t0 = c.currentTime + delay;
      const o = c.createOscillator(), g = c.createGain();
      o.type = type; o.frequency.setValueAtTime(freq, t0);
      if (to) o.frequency.exponentialRampToValueAtTime(to, t0 + dur);
      g.gain.setValueAtTime(0.0001, t0);
      g.gain.exponentialRampToValueAtTime(vol, t0 + attack);
      g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      o.connect(g).connect(c.destination);
      o.start(t0); o.stop(t0 + dur + 0.05);
    },
    noise(dur, { vol = 0.2, freq = 2000, to = 400, delay = 0, q = 1, type = 'bandpass' } = {}) {
      if (!this.on || !this.ctx) return;
      const c = this.ctx, t0 = c.currentTime + delay;
      const len = Math.ceil(c.sampleRate * dur);
      const buf = c.createBuffer(1, len, c.sampleRate);
      const d = buf.getChannelData(0);
      for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
      const src = c.createBufferSource(); src.buffer = buf;
      const f = c.createBiquadFilter(); f.type = type; f.Q.value = q;
      f.frequency.setValueAtTime(freq, t0); f.frequency.exponentialRampToValueAtTime(to, t0 + dur);
      const g = c.createGain();
      g.gain.setValueAtTime(vol, t0); g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
      src.connect(f).connect(g).connect(c.destination);
      src.start(t0);
    },
    play(name) {
      if (!this.on) return;
      this.init();
      switch (name) {
        case 'deal': this.noise(0.08, { vol: 0.12, freq: 3000, to: 1200, q: 0.7 }); break;
        case 'step':
          this.tone(85, 0.12, { type: 'sine', vol: 0.16, to: 45 });
          this.noise(0.09, { vol: 0.08, freq: 500, to: 150, type: 'lowpass' });
          break;
        case 'flip': this.noise(0.05, { vol: 0.08, freq: 5000, to: 2500 }); break;
        case 'slash':
          this.noise(0.25, { vol: 0.35, freq: 6000, to: 600, q: 0.8 });
          this.tone(1400, 0.2, { type: 'triangle', vol: 0.05, to: 500 });
          break;
        case 'hit':
          this.tone(140, 0.35, { type: 'sawtooth', vol: 0.2, to: 45 });
          this.noise(0.3, { vol: 0.35, freq: 800, to: 100, type: 'lowpass' });
          break;
        case 'roar':
          this.tone(90, 0.5, { type: 'sawtooth', vol: 0.12, to: 60 });
          this.tone(95, 0.5, { type: 'square', vol: 0.06, to: 55 });
          break;
        case 'equip':
          this.tone(880, 0.5, { type: 'triangle', vol: 0.12 });
          this.tone(1320, 0.6, { type: 'sine', vol: 0.08, delay: 0.06 });
          this.tone(1760, 0.7, { type: 'sine', vol: 0.05, delay: 0.12 });
          this.noise(0.15, { vol: 0.1, freq: 8000, to: 4000 });
          break;
        case 'shatter':
          this.noise(0.4, { vol: 0.25, freq: 7000, to: 2000, q: 2 });
          [2200, 2900, 3500].forEach((f, i) => this.tone(f, 0.15, { type: 'square', vol: 0.03, delay: i * 0.04 }));
          break;
        case 'heal':
          [523, 659, 784, 1047].forEach((f, i) => this.tone(f, 0.45, { type: 'sine', vol: 0.1, delay: i * 0.08 }));
          this.noise(0.6, { vol: 0.05, freq: 3000, to: 6000 });
          break;
        case 'bubble':
          for (let i = 0; i < 5; i++) this.tone(300 + Math.random() * 500, 0.08, { vol: 0.06, to: 900, delay: i * 0.07 });
          break;
        case 'fizzle':
          this.noise(0.6, { vol: 0.15, freq: 4000, to: 300, q: 0.5 });
          this.tone(400, 0.4, { type: 'sine', vol: 0.05, to: 120 });
          break;
        case 'flee':
          this.noise(0.4, { vol: 0.18, freq: 1500, to: 5000, q: 0.6 });
          break;
        case 'death':
          [392, 330, 262, 196].forEach((f, i) => this.tone(f, 0.6, { type: 'triangle', vol: 0.12, delay: i * 0.22 }));
          this.tone(60, 1.8, { type: 'sawtooth', vol: 0.08, to: 30 });
          break;
        case 'win':
          [523, 659, 784, 1047, 784, 1047, 1319].forEach((f, i) => this.tone(f, 0.35, { type: 'triangle', vol: 0.1, delay: i * 0.11 }));
          break;
        case 'deny':
          this.tone(180, 0.15, { type: 'square', vol: 0.06 });
          this.tone(140, 0.2, { type: 'square', vol: 0.06, delay: 0.1 });
          break;
        case 'tap': this.tone(700, 0.05, { type: 'sine', vol: 0.04 }); break;
      }
    },
  };

  function buzz(pattern) { try { navigator.vibrate && navigator.vibrate(pattern); } catch { } }

  return { burst, dissolve, stream, floatText, shake, flash, slash, confetti, center, Sound, buzz, rand };
})();
