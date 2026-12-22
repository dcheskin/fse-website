// The opening: rotor → wheel → formula car → track → page (spec: specs/05-formula-opening.md).
// A pre-rendered clip tells the story; its last frames show the lap of the menu lying flat on black, with the
// car standing on the start line as a red point. From there this script takes over on one canvas: it draws the
// same lap in the same place, flies it down into the menu and uncovers the page from the top. Then the real map
// takes over (same shape, same place) and dives to the dot.
import { lap, type Pt } from '../lib/circuit';
type Hooks = { lapOnScreen: () => Pt[]; land: (hold: number) => void };

// Where the lap lies in the last frames: pixels per lap unit and height of its centre, as shares of the frame
// height (SV and CY in tools/tire-intro/anim.py). Widths in lap units: the filmed road, the filmed red point.
const WIDE = { scale: 1.15 / 1080, y: 0.56, aspect: 16 / 9 }, TALL = { scale: 0.615 / 1440, y: 0.55, aspect: 9 / 16 };
const CENTRE: Pt = [503, 209], ROAD = 10.45;
const LINE = 4.5, DOT = 8;             // the same line and dot in the menu, in px
const STILL = 0.28;                    // the last part of the clip stands still: take over there

const clamp = (v: number) => Math.max(0, Math.min(1, v));
const span = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
const inOut = (x: number) => (x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2);
const soft = (x: number) => x * x * (3 - 2 * x);

export function runOpening(intro: HTMLElement, { lapOnScreen, land }: Hooks): void {
  const html = document.documentElement;
  const canvas = intro.querySelector('canvas')!, video = intro.querySelector('video')!, skipBtn = intro.querySelector('button')!;
  const ctx = canvas.getContext('2d')!;
  const css = getComputedStyle(document.querySelector('.mw') ?? html);     // the colours the menu has on the page underneath
  const rgb = (name: string) => { const h = css.getPropertyValue(name).trim(); const full = h.length === 4 ? h.replace(/[^#]/g, '$&$&') : h; return [1, 3, 5].map((i) => parseInt(full.slice(i, i + 2), 16)); };
  const HEAT = rgb('--color-heat'), BRAND = rgb('--color-brand'), MARK = rgb('--color-mark'), INK = rgb('--color-ink'), PAPER = rgb('--color-paper'), WHITE = [255, 255, 255];
  const mix = (a: number[], b: number[], t: number) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
  const color = (c: number[], a = 1) => `rgb(${c[0]} ${c[1]} ${c[2]} / ${a})`;

  let W = 0, H = 0, menu = { x: 0, y: 0, s: 1 }, shot = { x: 0, y: 0, s: 1 };
  const measure = () => {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    W = innerWidth; H = innerHeight;
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    ctx.setTransform(canvas.width / W, 0, 0, canvas.height / H, 0, 0);
    // the map of the page: scale and centre of the lap on this screen
    const on = lapOnScreen(), far = lap.reduce((best, p, i) => (p[0] < lap[best][0] ? i : best), 0), right = lap.reduce((best, p, i) => (p[0] > lap[best][0] ? i : best), 0);
    const s = (on[right][0] - on[far][0]) / (lap[right][0] - lap[far][0]);
    menu = { s, x: on[0][0] + (CENTRE[0] - lap[0][0]) * s, y: on[0][1] + (CENTRE[1] - lap[0][1]) * s };
    // the clip fills the screen like object-fit: cover
    const f = W > H ? WIDE : TALL, h = Math.max(H, W / f.aspect);
    shot = { s: f.scale * h, x: W / 2, y: H / 2 + (f.y - 0.5) * h };
  };
  measure();
  window.addEventListener('resize', measure);

  let ignited = 0, film = false, finished = false, raf = 0;

  function draw(t: number) {
    const lead = film ? 0 : 1.1;                       // no clip: the red point first drives the lap
    const u = t - lead, drawn = film ? 1 : inOut(span(t, 0, lead));
    const fly = inOut(span(u, 0.05, 1.05)), s = shot.s * (menu.s / shot.s) ** fly;
    // the move follows the scale, so the lap travels in a straight line towards the menu
    const k = Math.abs(menu.s - shot.s) < 1e-4 ? fly : (s - shot.s) / (menu.s - shot.s);
    const cx = shot.x + (menu.x - shot.x) * k, cy = shot.y + (menu.y - shot.y) * k;
    const at = (p: Pt): Pt => [cx + (p[0] - CENTRE[0]) * s, cy + (p[1] - CENTRE[1]) * s];

    ctx.clearRect(0, 0, W, H);
    // the black lifts: the page appears from the top down
    const open = soft(span(u, 0.1, 1.1)), edge = H * (-0.65 + 1.7 * open);
    if (open < 1) {
      const g = ctx.createLinearGradient(0, edge, 0, edge + H * 0.65);
      for (let j = 0; j <= 6; j++) g.addColorStop(j / 6, `rgb(0 0 0 / ${soft(j / 6)})`);
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    }

    const n = lap.length, last = Math.round(n * drawn), width = ROAD * s + (LINE - ROAD * menu.s) * fly;
    ctx.beginPath();
    for (let i = 0; i <= last; i++) { const p = at(lap[i % n]); if (i) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); }
    if (drawn >= 1) ctx.closePath();
    ctx.lineJoin = ctx.lineCap = 'round';
    const halo = 1 - soft(span(u, 0, 0.8));
    if (halo > 0) for (let j = 1; j <= 5; j++) { ctx.strokeStyle = `rgb(255 255 255 / ${0.022 * halo})`; ctx.lineWidth = width + j * j * 2.2; ctx.stroke(); }
    // white on the black, the menu's own colour on the page: the line changes where the black lifts
    if (open < 1) {
      const g = ctx.createLinearGradient(0, edge, 0, edge + H * 0.65);
      for (let j = 0; j <= 12; j++) g.addColorStop(j / 12, color(mix(PAPER, WHITE, soft(span(soft(j / 12), 0.2, 0.5)))));
      ctx.strokeStyle = g;
    } else ctx.strokeStyle = color(PAPER);
    ctx.lineWidth = width; ctx.stroke();

    const [x, y] = at(lap[last % n]), cool = soft(span(u, 0.2, 0.9)), r = DOT + (ROAD * shot.s - DOT) * 0.5 * (1 - fly);
    if (cool < 1) for (let j = 1; j <= 5; j++) { ctx.beginPath(); ctx.arc(x, y, r + j * 5, 0, 7); ctx.fillStyle = color(mix(HEAT, BRAND, 0.6), 0.12 * (1 - cool)); ctx.fill(); }
    ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fillStyle = color(mix(mix(HEAT, BRAND, 0.45), MARK, cool)); ctx.fill();
    if (cool > 0) { ctx.lineWidth = 3 * cool; ctx.strokeStyle = color(INK, cool); ctx.stroke(); }

    if (u > 0.05) html.classList.add('reveal');
    return u >= 1.4;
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
    if (video.duration && video.currentTime >= video.duration - STILL) ignite(true); else requestAnimationFrame(watch);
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
