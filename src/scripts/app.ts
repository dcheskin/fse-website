// Drives the app: scroll, drag, swipe, arrow keys or a tap on a name takes the red dot round the lap to the
// next page. At rest you see only the piece of track around you; point at it (or drag it) and the view zooms
// out to the whole lap. Physics: two springs, one for the position on the lap, one for the zoom.
import { lap, stopsAt, STEPS, lapPath } from '../lib/circuit';
import type { showcase as Showcase } from './showcase';
import type { Lag } from './lag';

const html = document.documentElement;
const root = document.querySelector<HTMLElement>('[data-app]')!;
const $ = <T extends Element = HTMLElement>(s: string) => root.querySelector<T>(s)!;
const $$ = <T extends Element = HTMLElement>(s: string) => Array.from(root.querySelectorAll<T>(s));
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const smooth = (x: number) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

const N = stopsAt.length;
const marks = [...stopsAt, STEPS];
const wrap = (i: number) => ((i % N) + N) % N;
const views = $$('.view'), names = $$<HTMLAnchorElement>('.nm');
const mapWindow = $('.mw'), map = $<SVGSVGElement>('.mv');
const core = $<SVGPathElement>('.core'), fades = $$<SVGPathElement>('.fd'), strokes = $$<SVGPathElement>('.rd'), tail = $<SVGPathElement>('.tl');
const startLine = $<SVGPathElement>('.sf'), dots = $$<SVGCircleElement>('.sd'), car = $<SVGCircleElement>('.cr');

let W = 0, H = 0, phone = false, gap = 150;
const size = () => { W = root.clientWidth; H = root.clientHeight; phone = W < 700; gap = phone ? 122 : 150; widths.clear(); };
const widths = new Map<HTMLElement, number>();

let cur = Number(root.dataset.start);       // page shown now
let target = cur, pos = cur, vel = 0;       // place on the lap, in pages (0 = Motorsport, 1 = Store…)
let zoomTo = 0, zoom = 0, zoomVel = 0;      // 0 = piece of track, 1 = whole lap
let zoomSpring = 150;
let hover = -1, locked = html.classList.contains('opening');
let camX: number | undefined, camY = 0;
const grow = dots.map(() => 0);

// ───────── the scroll story on Motorsport (src/scripts/showcase.ts, loaded on its own) ─────────
let story: ReturnType<typeof Showcase> | undefined, fromEnd = false, settled = 0;
const tone = (top: string, low: string) => { root.dataset.top = top; root.dataset.low = low; };
/** Scroll by `delta` px inside the story. False = nothing left in that direction, so the page may change. */
function tell(delta: number): boolean {
  if (cur !== 0 || Math.round(target) % N !== 0 || !story) return false;
  if (!story.done(delta)) { story.push(delta); settled = performance.now(); return true; }
  return delta < 0 || performance.now() - settled < 700;      // the push that reached the end does not also change the page; there is nothing before the start
}
let asked: Promise<unknown> | undefined;                       // fetched the first time Motorsport is on screen
const loadStory = () => (asked ??= import('./showcase').then(({ showcase }) => {
  story = showcase($('[data-showcase]'), still, {
    tone,
    // the dot rolls along the track while the story plays
    progress: (part) => { if (cur !== 0 || drag || Math.abs(target - Math.round(target / N) * N) > 0.45) return; const to = Math.round(target / N) * N + part * 0.42; if (Math.abs(to - target) > 0.0005) { target = to; wake(); } },
  });
  if (cur === 0) { story.enter(fromEnd); fromEnd = false; }
  return story;
}).catch((err) => { console.error('showcase failed', err); }));

// ───────── pages ─────────
type Url = 'push' | 'replace' | 'none';
function show(stop: number, how: Url) {
  const view = views[stop];
  cur = stop;
  names.forEach((n, i) => (i === stop ? n.setAttribute('aria-current', 'page') : n.removeAttribute('aria-current')));
  views.forEach((v) => { v.hidden = v !== view; });
  document.title = view.dataset.title!;
  if (stop === 0) { tone('light', 'light'); if (story) { story.enter(fromEnd); fromEnd = false; } else void loadStory(); }
  else { story?.leave(); fromEnd = false; tone('', ''); }
  if (how !== 'none') history[how === 'push' ? 'pushState' : 'replaceState'](null, '', view.dataset.href!);
}
/** Drive to a place on the lap. `live` = still dragging. */
function drive(to: number, how: Url = 'replace', live = false) {
  if (!live) target = to;
  const i = wrap(Math.round(to));
  wake();
  if (i !== cur) show(i, how);
}
const go = (i: number, how: Url = 'push') => { if (i === 0 && cur === 0) story?.rewind(); const c = Math.round(target); drive(c + ((((i - c) % N) + N * 2 + 1) % N) - 1, how); };

// ───────── frame ─────────
const lapAt = (f: number) => { const a = ((f % N) + N) % N, i = Math.floor(a); return marks[i] + (marks[i + 1] - marks[i]) * (a - i); };
const point = (k: number) => { const i = Math.floor(k), a = lap[((i % STEPS) + STEPS) % STEPS], b = lap[(((i + 1) % STEPS) + STEPS) % STEPS], t = k - i; return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; };
const line = (from: number, to: number) => { let p = ''; for (let j = Math.ceil(from); j <= to; j++) { const g = lap[((j % STEPS) + STEPS) % STEPS]; p += `${p ? 'L' : 'M'}${g[0]} ${g[1]}`; } return p || 'M0 0'; };
const scaleAt = (w: number) => (phone ? 0.56 * (0.31 / 0.56) ** w : 0.66 * (0.43 / 0.66) ** w);

let raf = 0, last = 0, shown = 0;
function wake() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } }
function tick(now: number) {
  raf = 0;
  const dt = clamp((now - last) / 1000, 0.001, 0.05);
  last = now;
  if (frame(dt)) raf = requestAnimationFrame(tick);
}
function frame(dt: number): boolean {
  let live = false;
  for (let s = 0; s < 4; s++) {
    const h = dt / 4;
    vel += ((target - pos) * 46 - vel * 13) * h; pos += vel * h;
    zoomVel += ((zoomTo - zoom) * zoomSpring - zoomVel * 2 * Math.sqrt(zoomSpring)) * h; zoom += zoomVel * h;
  }
  if (still) { pos = target; zoom = zoomTo; vel = zoomVel = 0; }
  if (Math.abs(target - pos) + Math.abs(vel) > 0.0008) live = true; else { pos = target; vel = 0; }
  if (Math.abs(zoomTo - zoom) + Math.abs(zoomVel) > 0.002) live = true; else { zoom = zoomTo; zoomVel = 0; zoomSpring = 150; }
  const e = clamp(zoom, 0, 1), k = lapAt(pos), [x, y] = point(k), s = scaleAt(zoom), px = 1 / s;

  // camera
  if (camX === undefined || still) { camX = x; camY = y; }
  const ease = 1 - Math.exp(-dt * 16);
  camX += (x - camX) * ease; camY += (y - camY) * ease;
  if (Math.hypot(x - camX, y - camY) > 0.3) live = true;
  const ax = camX + (503 - camX) * e, ay = camY + (209 - camY) * e, oy = 196 - 62 * e;
  map.style.transform = `translate(${(550 - ax * s).toFixed(2)}px,${(oy - ay * s).toFixed(2)}px) scale(${s.toFixed(4)})`;
  mapWindow.style.setProperty('--x', `${((phone ? 188 : 236) + 320 * e).toFixed(0)}px`);
  mapWindow.style.setProperty('--y', `${(66 + 114 * e).toFixed(0)}px`);
  mapWindow.style.setProperty('--cy', `${oy.toFixed(0)}px`);
  if (e !== shown) { shown = e; root.style.setProperty('--lap', e.toFixed(2)); }      // big words step back while the whole lap is open

  // names
  names.forEach((n, i) => {
    const q = (((i - pos) % N) + N * 1.5) % N - N / 2, off = q * gap;
    if (!widths.has(n)) widths.set(n, n.offsetWidth);
    const o = smooth((N / 2 - Math.abs(q)) / 0.36) * (1 - 0.26 * smooth(Math.abs(q) * 1.4) * (hover === i ? 0 : 1));
    n.style.transform = `translateX(${(W / 2 + off - widths.get(n)! / 2).toFixed(1)}px)`;
    n.style.opacity = o.toFixed(2);
  });

  // the piece of track around the dot, fading at both ends; the whole lap when zoomed out
  const half = 20 + 182 * e * e, whole = half >= STEPS / 2;
  core.setAttribute('d', whole ? lapPath : line(k - half, k + half));
  fades.forEach((p, j) => { const n = Math.min(STEPS / 2 - 1, half + 2.6 * (j + 1)); p.setAttribute('d', whole ? 'M0 0' : line(k - n, k + n)); });
  strokes.forEach((p) => { p.style.strokeWidth = (4.5 * px).toFixed(1); });
  const near = (m: number) => { const q = Math.abs(((m - k) % STEPS + STEPS * 1.5) % STEPS - STEPS / 2); return clamp((half + 24 - q) / 18, 0, 1); };
  startLine.style.strokeWidth = (2 * px).toFixed(1);
  startLine.style.opacity = near(0).toFixed(2);
  car.setAttribute('cx', x.toFixed(1)); car.setAttribute('cy', y.toFixed(1)); car.setAttribute('r', (8 * px).toFixed(1));
  car.style.strokeWidth = (3 * px).toFixed(1);
  const len = Math.min(70, Math.abs(vel) * 26);
  tail.setAttribute('d', len > 1.5 ? (vel > 0 ? line(k - len, k) : line(k, k + len)) : 'M0 0');
  tail.style.opacity = len > 1.5 ? '1' : '0';
  dots.forEach((c, i) => {
    const g = hover === i && i !== cur ? 1 : 0;
    grow[i] += (g - grow[i]) * (1 - Math.exp(-dt * 14));
    if (Math.abs(g - grow[i]) > 0.01) live = true;
    c.setAttribute('r', ((2.4 + grow[i] * 5) * px).toFixed(1));
    c.style.strokeWidth = (grow[i] * 2.6 * px).toFixed(1);
    c.style.opacity = near(stopsAt[i]).toFixed(2);
  });
  return live;
}
/** Step on the lap under the pointer (searched around the dot, so it never jumps across the infield). */
function under(x: number, y: number, win: number): [number, number] {
  const r = map.getBoundingClientRect(), s = r.width / 1000, c = Math.round(lapAt(target));
  let best = c, d = 1e9;
  for (let j = -win; j <= win; j++) { const g = lap[(c + j + STEPS * 2) % STEPS], q = Math.hypot(r.left + g[0] * s - x, r.top + g[1] * s - y); if (q < d) { d = q; best = (c + j + STEPS * 2) % STEPS; } }
  return [best, d];
}
const pageAt = (k: number) => { let i = 0; while (i < N - 1 && marks[i + 1] <= k) i++; const a = i + (k - marks[i]) / (marks[i + 1] - marks[i]); return a + N * Math.round((target - a) / N); };

// ───────── purchase menu ─────────
const buy = $<HTMLButtonElement>('[data-buy]'), veil = $('.veil'), sheet = $('.sh');
const buying = () => buy.getAttribute('aria-expanded') === 'true';
let closing = 0, lag: Lag, arrived = false;
function panel(on: boolean) {
  if (on === buying()) return;
  clearTimeout(closing);
  buy.setAttribute('aria-expanded', String(on));
  veil.classList.toggle('out', !on);
  sheet.inert = !on;
  if (on) veil.hidden = sheet.hidden = false;
  if (arrived) lag?.menu(on);
  if (!on) closing = window.setTimeout(() => { veil.hidden = sheet.hidden = true; }, still ? 0 : lag ? 420 : 200);
}
buy.addEventListener('click', () => panel(!buying()));
veil.addEventListener('click', () => panel(false));
sheet.addEventListener('click', (e) => {
  const a = (e.target as Element).closest<HTMLElement>('[data-stop-link]');
  if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  e.preventDefault();
  panel(false); buy.focus({ preventScroll: true });
  go(Number(a.dataset.stopLink));
});

/** The neighbouring page; scrolling back into Motorsport opens the story at its end. */
function turn(dir: 1 | -1) { const to = Math.round(target) + dir; fromEnd = dir < 0 && wrap(to) === 0; drive(to); }

// ───────── input ─────────
type Drag = { x: number; y: number; ly: number; vy: number; told: boolean; far: number; from: number; nav: boolean; track: boolean; moved: boolean; v: number; t: number; lx: number };
let drag: Drag | null = null, swallow = false;
const SWIPE = 2.6;                           // story px per finger px
const inPanel = (e: Event) => (e.target as Element).closest('.pk,.veil');

root.addEventListener('pointerdown', (e) => {
  swallow = false;
  if (locked || inPanel(e) || !e.isPrimary || e.button) return;
  const nav = e.clientY > H - (zoom > 0.5 ? 74 : 184);
  drag = { x: e.clientX, y: e.clientY, ly: e.clientY, vy: 0, told: false, far: 0, from: target, nav, track: zoom > 0.9 && under(e.clientX, e.clientY, 80)[1] < 34, moved: false, v: 0, t: performance.now(), lx: e.clientX };
  if (nav && e.pointerType === 'touch') zoomTo = 1;
  story?.grip(true);
  wake();
});
window.addEventListener('pointermove', (e) => {
  if (locked || !e.isPrimary) return;
  if (!drag) {
    if (e.pointerType === 'touch') return;
    const x = Math.abs(e.clientX - W / 2), y = H - e.clientY;
    zoomTo = !inPanel(e) && (zoomTo ? y < 290 && x < 420 : y < 184 && x < 270) ? 1 : 0;
    const n = (e.target as Element).closest?.<HTMLElement>('.nm');
    hover = n ? Number(n.dataset.go) : -1;
    return wake();
  }
  const d = drag, now = performance.now();
  d.far = Math.max(d.far, Math.hypot(e.clientX - d.x, e.clientY - d.y));
  d.v = d.v * 0.6 + ((e.clientX - d.lx) / Math.max(6, now - d.t)) * 0.4;
  // a finger (or the mouse) pulling up plays the story
  if (!d.nav && !d.track && cur === 0 && (d.told || (d.far > 8 && Math.abs(e.clientY - d.y) > Math.abs(e.clientX - d.x)))) { const dy = (d.ly - e.clientY) * SWIPE; if (dy && tell(dy)) d.told = true; d.vy = d.vy * 0.6 + (dy / Math.max(6, now - d.t)) * 0.4; }
  d.t = now; d.lx = e.clientX; d.ly = e.clientY;
  if (d.far > 5 && (d.track || d.nav)) {
    d.moved = true;
    target = d.track ? pageAt(under(e.clientX, e.clientY, 50)[0]) : d.from - (e.clientX - d.x) / gap;
    drive(target, 'replace', true);
  }
  wake();
});
const release = (e: PointerEvent) => {
  const d = drag;
  if (!d || !e.isPrimary) return;
  drag = null;
  if (d.nav && e.pointerType === 'touch') setTimeout(() => { if (!drag) { zoomTo = 0; wake(); } }, still ? 0 : 900);
  swallow = d.far > 8;
  if (d.moved) { drive(Math.round(target - (d.track || e.type === 'pointercancel' ? 0 : clamp((d.v * 130) / gap, -1, 1)))); return; }
  if (d.told) { if (Math.abs(d.vy) > 0.4) tell(clamp(d.vy * 160, -700, 700)); return; }
  if (e.type === 'pointercancel') return;
  const dx = e.clientX - d.x, dy = e.clientY - d.y, v = Math.abs(dx) > Math.abs(dy) ? dx : dy;
  if (Math.abs(v) > 40 && !(v === dy && v > 0 && cur === 0)) turn(v < 0 ? 1 : -1);
};
window.addEventListener('pointerup', release);
window.addEventListener('pointercancel', release);

root.addEventListener('click', (e) => {
  const a = (e.target as Element).closest('a');
  if (!a || inPanel(e)) return;
  if (swallow) { e.preventDefault(); return; }       // the end of a drag is not a click
  if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  if (a.dataset.go) { e.preventDefault(); go(Number(a.dataset.go)); }
  else if (a.dataset.logo !== undefined) { e.preventDefault(); go(0, 'none'); history.pushState(null, '', root.dataset.home!); document.title = root.dataset.homeTitle!; }
});

let sum = 0, quiet = 0, lastWheel = 0;
root.addEventListener('wheel', (e) => {
  if (e.ctrlKey) return;                              // pinch zoom on a trackpad
  e.preventDefault();
  if (locked || buying()) return;
  const now = performance.now();
  const fresh = now - lastWheel > 180;
  if (fresh) sum = 0;
  lastWheel = now;
  if (now < quiet) return;
  const px = e.deltaY * (e.deltaMode === 1 ? 18 : e.deltaMode === 2 ? H : 1);
  if (!drag) story?.grip(false);
  if (Math.abs(e.deltaY) >= Math.abs(e.deltaX) && tell(clamp(px, -260, 260))) { sum = 0; return; }
  sum += Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY;
  if (Math.abs(sum) > 50) { turn(sum > 0 ? 1 : -1); sum = 0; quiet = now + 900; }
}, { passive: false });

document.addEventListener('keydown', (e) => {
  if (locked) return;
  if (e.key === 'Escape') { if (buying()) { panel(false); buy.focus(); } return; }
  if (buying() || e.metaKey || e.ctrlKey || e.altKey || (e.target as Element).closest('input')) return;
  const step = { ArrowRight: 1, ArrowDown: 1, PageDown: 1, ' ': 1, ArrowLeft: -1, ArrowUp: -1, PageUp: -1 }[e.key] as 1 | -1 | undefined;
  if (!step || (e.key === ' ' && (e.target as Element).closest('a,button'))) return;
  e.preventDefault();
  const sideways = e.key === 'ArrowRight' || e.key === 'ArrowLeft';
  if (!sideways && cur === 0 && story) { if (!story.done(step)) return story.step(step); if (step < 0) return; }
  turn(step);
});
root.addEventListener('focusin', (e) => {
  const t = e.target as Element;
  if (locked || !t.matches(':focus-visible')) return;
  zoomTo = t.closest('.nm') ? 1 : 0; wake();
});

window.addEventListener('popstate', () => {
  const path = location.pathname.replace(/\.html$/, '').replace(/\/$/, '');
  const i = Math.max(0, names.findIndex((n) => new URL(n.href).pathname === path));
  if (i !== cur) go(i, 'none');
});
window.addEventListener('resize', () => { size(); wake(); });

// ───────── the logo and Purchase arrive once the page is up (src/scripts/lag.ts); near the pointer the mark leans toward it ─────────
async function arrive() {
  const box = $('.sb'), hover = matchMedia('(hover: hover)').matches, up = () => { root.classList.add('ready'); arrived = true; };
  if (hover && !still) addEventListener('pointermove', (e) => {
    const r = box.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2), near = Math.hypot(dx, dy) < 140;
    box.style.setProperty('--mx', near ? `${(dx * 0.12).toFixed(1)}px` : '0px'); box.style.setProperty('--my', near ? `${(dy * 0.12).toFixed(1)}px` : '0px');
  }, { passive: true });
  if (still) return up();
  try {
    const [{ cyberlag }] = await Promise.all([import('./lag'), document.fonts.load('600 38px "Inter Tight"', 'Purchase')]);
    lag = cyberlag(root);
    if (!lag) return up();
    lag.arrive(() => { if (!buying()) lag?.warm(); });
    if (buying()) up(); else { lag.greet(900, () => {}); up(); }
  } catch (err) { console.error('cyberlag failed', err); lag = undefined; root.querySelectorAll('.lagging').forEach((el) => el.classList.remove('lagging')); return up(); }
  if (!hover) return;
  box.addEventListener('pointerenter', () => lag?.flip());
  buy.addEventListener('pointerenter', () => lag?.point($(buying() ? '.lz .off' : '.lz .on')));
  sheet.querySelectorAll<HTMLElement>('.bx').forEach((a) => a.addEventListener('pointerenter', () => { if (buying()) lag?.point(a.querySelector<HTMLElement>('.wd')!); }));
}

// ───────── start ─────────
size();
if (cur === 0) { tone('light', 'light'); void loadStory(); }
document.fonts?.ready.then(() => { widths.clear(); wake(); });
const begin = () => { setTimeout(() => void arrive(), 300); };
const intro = document.querySelector<HTMLElement>('[data-intro]');
if (locked && intro) {
  try { sessionStorage.setItem('fse-intro', '1'); } catch { /* private mode: the opening simply plays again */ }
  // The app waits underneath, zoomed out to the whole lap: the lap of the clip lands exactly there.
  zoom = zoomTo = 1;
  frame(0.016);
  const land = (hold: number) => {
    locked = false;
    html.classList.remove('opening', 'reveal');
    frame(0.016);
    setTimeout(() => { zoomSpring = 34; zoomTo = 0; wake(); begin(); }, hold);
  };
  const lapOnScreen = () => { const r = map.getBoundingClientRect(), s = r.width / 1000; return lap.map(([x, y]) => [r.left + x * s, r.top + y * s] as [number, number]); };
  import('./opening')
    .then(({ runOpening }) => runOpening(intro, { lapOnScreen, land }))
    .catch((err) => { console.error('opening failed', err); intro.remove(); land(0); });
} else {
  intro?.remove();
  wake();
  if (document.readyState === 'complete') begin(); else window.addEventListener('load', begin);
}
(window as unknown as { __fse?: boolean }).__fse = true;
if (new URLSearchParams(location.search).has('shot')) Object.defineProperty(window, '__lag', { get: () => lag });
if (import.meta.env.DEV || new URLSearchParams(location.search).has('shot')) void loadStory().then((s) => { (window as unknown as { __story?: unknown }).__story = s; });   // screenshots jump to a scene
