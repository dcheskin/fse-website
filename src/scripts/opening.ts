// The opening: rotor → window → track (spec: specs/04-track-app.md).
//   0.0  the last frame of the clip; a drawn ring takes over from the filmed one
//   0.1  the hub dissolves: the race car appears inside the glowing ring
//   0.5  the window opens until the photo fills the screen, pushed by a wave of heat;
//        at the same time the ring thins out, drops and bends into the track
//   1.3  the track cools from the far side of the lap towards the start line; the last hot
//        point stays as the red dot. The S in the corner draws itself and cools the same way
//   2.1  the real map takes over (same shape, same place) and dives to the dot
// One canvas draws all of it, so phones only composite a single layer.
type Pt = [number, number];
type Hooks = { lapOnScreen: () => Pt[]; land: (hold: number) => void };

// The glowing ring in the last frame of the clip, as a share of the clip's width.
const RING_R = 0.243, RING_W = 0.074;
const LINE = 4.5, DOT = 8;

const clamp = (v: number) => Math.max(0, Math.min(1, v));
const span = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
const inOut = (x: number) => (x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2);
const out = (x: number) => 1 - (1 - x) ** 3;
const inOutSoft = (x: number) => x * x * (3 - 2 * x);

export function runOpening(intro: HTMLElement, { lapOnScreen, land }: Hooks): void {
  const html = document.documentElement;
  const canvas = intro.querySelector('canvas')!, video = intro.querySelector('video')!, skipBtn = intro.querySelector('button')!;
  const ctx = canvas.getContext('2d')!;
  const css = getComputedStyle(html);
  const rgb = (name: string) => { const h = css.getPropertyValue(name).trim(); const full = h.length === 4 ? h.replace(/[^#]/g, '$&$&') : h; return [1, 3, 5].map((i) => parseInt(full.slice(i, i + 2), 16)); };
  const EMBER = rgb('--color-ember'), HEAT = rgb('--color-heat'), BRAND = rgb('--color-brand'), INK = rgb('--color-ink'), WHITE = [255, 255, 255];
  const mix = (a: number[], b: number[], t: number) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
  const color = (c: number[], a = 1) => `rgb(${c[0]} ${c[1]} ${c[2]} / ${a})`;
  /** 1 = yellow hot, then orange, then white line. */
  const glow = (h: number) => (h > 0.55 ? mix(HEAT, EMBER, (h - 0.55) / 0.45) : mix(WHITE, HEAT, h / 0.55));

  let W = 0, H = 0, side = 0, track: Pt[] = [], ring: Pt[] = [];
  const measure = () => {
    const dpr = Math.min(devicePixelRatio || 1, 1.5);
    W = innerWidth; H = innerHeight; side = Math.min(W, H) * 1.25;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    ctx.setTransform(canvas.width / W, 0, 0, canvas.height / H, 0, 0);
    track = lapOnScreen();
    // Same number of points round the ring, starting at the angle of the start line, so nothing twists.
    const cx = track.reduce((s, p) => s + p[0], 0) / track.length, cy = track.reduce((s, p) => s + p[1], 0) / track.length;
    const a0 = Math.atan2(track[0][1] - cy, track[0][0] - cx);
    ring = track.map((_, i) => { const a = a0 + (i / track.length) * Math.PI * 2; return [W / 2 + Math.cos(a) * RING_R * side, H / 2 + Math.sin(a) * RING_R * side]; });
  };
  measure();
  window.addEventListener('resize', measure);

  let ignited = 0, film = false, finished = false, raf = 0;

  function draw(t: number) {
    const n = track.length, R = RING_R * side, RW = RING_W * side;
    const lead = film ? 0 : 0.45;                      // no clip: the ring first has to light up
    const u = t - lead;
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = 1;
    ctx.fillStyle = 'black';
    ctx.fillRect(0, 0, W, H);
    // the filmed ring stays until the drawn one, already thinning, has taken over
    const filmOn = film ? 1 - inOutSoft(span(u, 0.46, 0.82)) : 0;
    if (filmOn > 0) { ctx.globalAlpha = filmOn; ctx.drawImage(video, (W - side) / 2, (H - side) / 2, side, side); ctx.globalAlpha = 1; }

    // the window: a soft-edged hole in the black
    const peek = inOutSoft(span(u, 0.1, 0.6)), wide = inOut(span(u, 0.42, 1.5));
    const hub = R - RW * 0.42, far = Math.hypot(W, H) / 2, r = hub + (far * 1.35 - hub) * wide, soft = RW * 0.3 + far * 0.2 * Math.sin(Math.PI * Math.min(1, wide * 1.1));
    if (peek > 0) {
      const g = ctx.createRadialGradient(W / 2, H / 2, Math.max(0, r - soft), W / 2, H / 2, r);
      g.addColorStop(0, 'black'); g.addColorStop(1, 'transparent');
      ctx.globalCompositeOperation = 'destination-out';
      ctx.globalAlpha = peek; ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(W / 2, H / 2, r, 0, 7); ctx.fill();
      ctx.globalAlpha = 1;
    }
    // heat pushed outwards by the opening window
    const wave = Math.sin(Math.PI * span(u, 0.5, 1.35)) * 0.75;
    if (wave > 0.01) {
      const a = Math.max(0, r - soft * 1.1), b = r + soft * 0.35, g = ctx.createRadialGradient(W / 2, H / 2, a, W / 2, H / 2, b);
      g.addColorStop(0, color(HEAT, 0)); g.addColorStop(0.45, color(HEAT, wave * 0.22)); g.addColorStop(0.75, color(HEAT, wave)); g.addColorStop(1, color(HEAT, 0));
      ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    }

    // the ring, thinning, dropping and bending into the track, start line first
    const on = film ? inOutSoft(span(u, 0.3, 0.62)) : span(t, 0, 0.4), bend = span(u, 0.5, 1.6), thin = inOut(span(u, 0.34, 1.25));
    const d = (i: number) => Math.min(i, n - i) / (n / 2);
    const pts = track.map((p, i): Pt => { const m = inOut(clamp(bend * 1.22 - d(i) * 0.22)), q = ring[i]; return [q[0] + (p[0] - q[0]) * m, q[1] + (p[1] - q[1]) * m]; });
    const w = RW * (1 - 0.06 * Math.sin(Math.PI * span(u, 0.05, 0.4))) * (1 - thin) + LINE * thin;
    const cool = span(u, 1.15, 2.0), heat = (i: number) => clamp((1 - cool) * 1.7 - d(i) * 0.7);
    const path = (from: number, to: number) => { ctx.beginPath(); for (let i = from; i <= to; i++) { const p = pts[i % n]; if (i === from) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]); } };
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    const warm = 1 - inOutSoft(span(u, 1.0, 1.9));
    if (warm > 0) {
      ctx.globalCompositeOperation = 'lighter';
      path(0, n); ctx.closePath();
      for (let j = 1; j <= 10; j++) { ctx.strokeStyle = color(HEAT, 0.055 * warm * on); ctx.lineWidth = w + (RW * 1.9 * (1 - thin) + 40 * thin) * (j / 10) ** 1.5; ctx.stroke(); }
    }
    ctx.globalCompositeOperation = 'source-over';
    ctx.lineWidth = w; ctx.globalAlpha = on;
    if (cool <= 0) { path(0, n); ctx.closePath(); for (let j = 0; j < 5; j++) { ctx.strokeStyle = color(mix(HEAT, EMBER, j / 4)); ctx.lineWidth = w * (1 - j * 0.07 * (1 - thin)); ctx.stroke(); } }
    else for (let i = 0; i < n; i += 5) { path(i, i + 5); ctx.strokeStyle = color(glow(heat(i + 2))); ctx.stroke(); }
    ctx.globalAlpha = 1;

    // what stays hot: the red dot on the start line
    const dot = out(span(u, 1.45, 1.95));
    if (dot > 0) {
      ctx.beginPath(); ctx.arc(pts[0][0], pts[0][1], (DOT + 10 * (1 - dot)) * Math.min(1, dot * 3), 0, 7);
      ctx.fillStyle = color(mix(EMBER, BRAND, span(u, 1.55, 2.0))); ctx.fill();
      ctx.lineWidth = 3 * dot; ctx.strokeStyle = color(INK, dot); ctx.stroke();
    }
    if (u > 0.42) html.classList.add('reveal');
    if (u > 1.0) html.classList.add('mark');
    return u >= 2.1;
  }

  function end(hold: number) {
    if (finished) return;
    finished = true;
    cancelAnimationFrame(raf);
    window.removeEventListener('resize', measure);
    document.removeEventListener('keydown', onKey);
    window.removeEventListener('wheel', skip);
    window.removeEventListener('touchmove', skip);
    video.pause();
    land(hold);
  }
  function ignite(withFilm: boolean) {
    if (ignited || finished) return;
    film = withFilm;
    ignited = performance.now();
    draw(0);
    intro.classList.add('live');
    video.style.display = 'none';
    const loop = (now: number) => {
      if (finished) return;
      if (draw((now - ignited) / 1000)) { end(140); intro.remove(); } else raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
  }
  function skip() {
    if (finished) return;
    html.classList.add('reveal');
    end(0);
    intro.style.pointerEvents = 'none';
    intro.style.display = 'block';
    intro.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 400, easing: 'ease-out', fill: 'forwards' }).finished.then(() => intro.remove());
  }
  function onKey(e: KeyboardEvent) { if (['Escape', 'Enter', ' '].includes(e.key)) skip(); }

  // ── the clip ──
  let started = false;
  const watch = () => {
    if (ignited || finished) return;
    if (video.duration && video.currentTime >= video.duration - 0.2) ignite(true); else requestAnimationFrame(watch);
  };
  watch();
  video.addEventListener('ended', () => ignite(true));
  video.addEventListener('error', () => ignite(false));
  video.addEventListener('playing', () => { started = true; video.style.opacity = '1'; });
  video.play()?.catch(() => ignite(false));
  // Not moving after 2.5 s (slow network, Low Power Mode)? Don't keep people staring at black.
  setTimeout(() => { if (!started) { video.pause(); ignite(false); } }, 2500);
  skipBtn.addEventListener('click', skip);
  document.addEventListener('keydown', onKey);
  window.addEventListener('wheel', skip, { passive: true });
  window.addEventListener('touchmove', skip, { passive: true });
}
