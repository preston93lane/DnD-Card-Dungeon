// The dungeon corridor behind the walk-through view: a seamless loop of
// pre-rendered frames that plays whenever you move.

const Scene = (() => {
  const canvas = document.getElementById('scene');
  const ctx = canvas.getContext('2d');
  const COUNT = 16, HORIZON = 0.43;
  const frames = Array.from({ length: COUNT }, (_, i) => {
    const img = new Image();
    img.src = `assets/art/walk/${String(i).padStart(2, '0')}.webp?v=4`;
    img.onload = () => { if (i === 0) draw(); };
    return img;
  });

  let pos = 0;              // fractional frame index
  let horizonY = null;      // where the game wants the horizon on screen

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return;
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    draw();
  }

  function paint(img, alpha, bob) {
    if (!img.complete || !img.naturalWidth) return;
    const W = canvas.width, H = canvas.height;
    const dpr = W / (canvas.clientWidth || W);
    const s = Math.max(W / img.naturalWidth, H / img.naturalHeight) * 1.28;
    const dw = img.naturalWidth * s, dh = img.naturalHeight * s;
    const want = (horizonY ?? canvas.clientHeight * HORIZON) * dpr;
    const dy = Math.min(0, Math.max(H - dh, want - dh * HORIZON));
    ctx.globalAlpha = alpha;
    ctx.drawImage(img, (W - dw) / 2, dy + bob * dpr, dw, dh);
  }

  function draw(bob = 0) {
    const i = ((Math.floor(pos) % COUNT) + COUNT) % COUNT;
    const t = pos - Math.floor(pos);
    paint(frames[i], 1, bob);
    if (t > 0.02) paint(frames[(i + 1) % COUNT], t, bob);
    ctx.globalAlpha = 1;
  }

  // Walk `arches` arches forward (negative runs back the way you came).
  function walk(arches = 1, duration = 950) {
    const from = pos, dist = arches * COUNT;
    const t0 = performance.now();
    return new Promise(resolve => {
      const step = now => {
        const k = Math.min(1, Math.max(0, (now - t0) / duration));
        const e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        pos = from + dist * e;
        const bob = Math.abs(Math.sin(k * Math.PI * 3)) * 9 * Math.sin(k * Math.PI);
        if (k >= 1) pos = Math.round(pos);
        draw(k >= 1 ? 0 : bob);
        if (k < 1) requestAnimationFrame(step); else resolve();
      };
      requestAnimationFrame(step);
    });
  }

  function setHorizon(y) {
    horizonY = y;
    resize();
  }

  window.addEventListener('resize', resize);
  return { walk, setHorizon, resize };
})();
