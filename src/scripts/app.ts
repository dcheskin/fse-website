// Drives the app: scroll, drag, swipe, arrow keys or a tap on a name takes the red dot round the lap to the
// next page. At rest you see only the piece of track around you; point at it (or drag it) and the view zooms
// out to the whole lap. Physics: two springs, one for the position on the lap, one for the zoom.
import { lap, stopsAt, STEPS, lapPath } from '../lib/circuit';
import { createField } from './field';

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
const main = $('main'), mapWindow = $('.mw'), map = $<SVGSVGElement>('.mv'), dark = $('.dk');
const core = $<SVGPathElement>('.core'), fades = $$<SVGPathElement>('.fd'), strokes = $$<SVGPathElement>('.rd'), tail = $<SVGPathElement>('.tl');
const startLine = $<SVGPathElement>('.sf'), dots = $$<SVGCircleElement>('.sd'), car = $<SVGCircleElement>('.cr');

let W = 0, H = 0, phone = false, gap = 150;
const size = () => { W = root.clientWidth; H = root.clientHeight; phone = W < 700; gap = phone ? 122 : 150; widths.clear(); };
const widths = new Map<HTMLElement, number>();

let cur = Number(root.dataset.start);       // page shown now
let open = '';                              // area or service shown now ('' = the page itself)
let target = cur, pos = cur, vel = 0;       // place on the lap, in pages (0 = Motorsport, 1 = Store…)
let zoomTo = 0, zoom = 0, zoomVel = 0;      // 0 = piece of track, 1 = whole lap
let zoomSpring = 150;
let hover = -1, locked = html.classList.contains('opening');
let camX: number | undefined, camY = 0;
const grow = dots.map(() => 0);

// ───────── background of dots ─────────
// The picture is fitted into the free space between the top bar and the text of the page on show.
let shownView: HTMLElement | undefined;
const field = createField($('.fd'), () => {
  // (an area page on a wide screen keeps its long text on the right, so there the picture gets the left part)
  const view = shownView ?? views[cur], wide = view.classList.contains('area') && !phone;
  const text = view.querySelector(wide ? '.tx > div' : '.tx')!.getBoundingClientRect(), top = phone ? 84 : 112, side = phone ? 10 : 56;
  root.style.setProperty('--tx', `${Math.round(text.top)}px`);
  return { x: side, y: top, w: W - side * 2 - (wide ? 500 : 0), h: Math.max(130, text.top - (phone ? 30 : 48) - top) };
});
function backdrop(view: HTMLElement, dir: number) {
  shownView = view;
  field.go(view.dataset.scene!, dir);
  field.focus(view.dataset.focus ? view.dataset.focus.split(',').map(Number) : null);
  field.hot(view.dataset.view || null);
}

// ───────── headline ─────────
const split = new WeakSet<Element>();
function type(view: HTMLElement) {
  const h = view.querySelector<HTMLElement>('.ttl')!;
  if (still) return;
  if (!split.has(h)) {
    split.add(h);
    const text = h.textContent!.trim(), step = Math.min(64, 700 / text.length);
    let d = 200;
    h.setAttribute('aria-label', text);
    h.replaceChildren(...text.split(' ').map((word) => {
      const w = document.createElement('span');
      w.className = 'tw'; w.ariaHidden = 'true';
      w.append(...Array.from(word, (ch) => {
        const c = document.createElement('span'), n = Math.round(step * (0.6 + Math.random() * 0.9));
        c.className = 'c'; c.textContent = ch; c.style.cssText = `--d:${Math.round(d)}ms;--n:${n}ms`; d += n;
        return c;
      }));
      d += step * 0.7;
      return w;
    }));
  }
  h.classList.remove('typing'); void h.offsetWidth; h.classList.add('typing');
}

// ───────── pages ─────────
type Url = 'push' | 'replace' | 'none';
function show(stop: number, area: string, dir: number, how: Url) {
  const view = views.find((v) => Number(v.dataset.stop) === stop && v.dataset.view === area)!;
  const changed = !view.classList.contains('on');
  cur = stop; open = area; html.dataset.stop = String(stop);
  names.forEach((n, i) => (i === stop ? n.setAttribute('aria-current', 'page') : n.removeAttribute('aria-current')));
  if (changed) { views.forEach((v) => v.classList.toggle('on', v === view)); type(view); backdrop(view, dir); document.title = view.dataset.title!; }
  if (how !== 'none') history[how === 'push' ? 'pushState' : 'replaceState'](null, '', view.dataset.href!);
}
/** Drive to a place on the lap. `live` = still dragging. */
function drive(to: number, how: Url = 'replace', live = false) {
  if (!live) target = to;
  const i = wrap(Math.round(to));
  wake();
  if (i === cur && !(open && !live)) return;
  const dir = i === cur ? -1 : (((i - cur + N * 1.5) % N) - N / 2 > 0 ? 1 : -1);
  show(i, '', dir, how);
}
const go = (i: number, how: Url = 'push') => { const c = Math.round(target); drive(c + ((((i - c) % N) + N * 2 + 1) % N) - 1, how); };

// ───────── frame ─────────
const lapAt = (f: number) => { const a = ((f % N) + N) % N, i = Math.floor(a); return marks[i] + (marks[i + 1] - marks[i]) * (a - i); };
const point = (k: number) => { const i = Math.floor(k), a = lap[((i % STEPS) + STEPS) % STEPS], b = lap[(((i + 1) % STEPS) + STEPS) % STEPS], t = k - i; return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; };
const line = (from: number, to: number) => { let p = ''; for (let j = Math.ceil(from); j <= to; j++) { const g = lap[((j % STEPS) + STEPS) % STEPS]; p += `${p ? 'L' : 'M'}${g[0]} ${g[1]}`; } return p || 'M0 0'; };
const scaleAt = (w: number) => (phone ? 0.56 * (0.31 / 0.56) ** w : 0.66 * (0.43 / 0.66) ** w);

let raf = 0, last = 0;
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
  dark.style.opacity = e.toFixed(2);
  const text = clamp(1 - zoom * 2, 0, 1);
  main.style.opacity = text.toFixed(2);
  main.style.transform = `translateY(${(-16 * zoom).toFixed(1)}px)`;
  main.style.visibility = text < 0.02 ? 'hidden' : '';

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
let closing = 0;
function panel(on: boolean) {
  if (on === buying()) return;
  clearTimeout(closing);
  buy.setAttribute('aria-expanded', String(on));
  [veil, sheet].forEach((el) => el.classList.toggle('out', !on));
  if (on) veil.hidden = sheet.hidden = false;
  else closing = window.setTimeout(() => { veil.hidden = sheet.hidden = true; }, still ? 0 : 420);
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

// ───────── input ─────────
type Drag = { x: number; y: number; far: number; from: number; nav: boolean; track: boolean; moved: boolean; v: number; t: number; lx: number };
let drag: Drag | null = null, swallow = false;
const inPanel = (e: Event) => (e.target as Element).closest('.sh,.veil,.lz');

root.addEventListener('pointerdown', (e) => {
  swallow = false;
  if (locked || inPanel(e) || !e.isPrimary || e.button) return;
  const nav = e.clientY > H - (zoom > 0.5 ? 74 : 184);
  drag = { x: e.clientX, y: e.clientY, far: 0, from: target, nav, track: zoom > 0.9 && under(e.clientX, e.clientY, 80)[1] < 34, moved: false, v: 0, t: performance.now(), lx: e.clientX };
  if (nav && e.pointerType === 'touch') zoomTo = 1;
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
  d.v = d.v * 0.6 + ((e.clientX - d.lx) / Math.max(6, now - d.t)) * 0.4; d.t = now; d.lx = e.clientX;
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
  if (e.type === 'pointercancel') return;
  const dx = e.clientX - d.x, dy = e.clientY - d.y, v = Math.abs(dx) > Math.abs(dy) ? dx : dy;
  if (Math.abs(v) > 40) drive(Math.round(target) + (v < 0 ? 1 : -1));
};
window.addEventListener('pointerup', release);
window.addEventListener('pointercancel', release);

root.addEventListener('click', (e) => {
  const a = (e.target as Element).closest('a');
  if (!a || inPanel(e)) return;
  if (swallow) { e.preventDefault(); return; }       // the end of a drag is not a click
  if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  if (a.dataset.go) { e.preventDefault(); if (open && Number(a.dataset.go) === cur) show(cur, '', -1, 'push'); else go(Number(a.dataset.go)); }
  else if (a.dataset.open) { e.preventDefault(); show(cur, a.dataset.open, 1, 'push'); views.find((v) => v.dataset.view === open)?.querySelector<HTMLElement>('[data-back]')?.focus({ preventScroll: true }); }
  else if (a.dataset.back !== undefined) { e.preventDefault(); show(cur, '', -1, 'push'); }
  else if (a.dataset.logo !== undefined) { e.preventDefault(); if (open && cur === 0) show(0, '', -1, 'none'); go(0, 'none'); history.pushState(null, '', root.dataset.home!); document.title = root.dataset.homeTitle!; }
});

let sum = 0, quiet = 0, lastWheel = 0;
root.addEventListener('wheel', (e) => {
  if (e.ctrlKey) return;                              // pinch zoom on a trackpad
  e.preventDefault();
  if (locked || buying()) return;
  const now = performance.now();
  if (now - lastWheel > 180) sum = 0;
  lastWheel = now;
  if (now < quiet) return;
  sum += Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.deltaY;
  if (Math.abs(sum) > 50) { drive(Math.round(target) + (sum > 0 ? 1 : -1)); sum = 0; quiet = now + 900; }
}, { passive: false });

document.addEventListener('keydown', (e) => {
  if (locked) return;
  if (e.key === 'Escape') { if (buying()) { panel(false); buy.focus(); } else if (open) show(cur, '', -1, 'push'); return; }
  if (buying() || e.metaKey || e.ctrlKey || e.altKey || (e.target as Element).closest('input')) return;
  const step = { ArrowRight: 1, ArrowDown: 1, PageDown: 1, ArrowLeft: -1, ArrowUp: -1, PageUp: -1 }[e.key];
  if (step) { e.preventDefault(); drive(Math.round(target) + step); }
});
root.addEventListener('focusin', (e) => {
  const t = e.target as Element;
  if (locked || !t.matches(':focus-visible')) return;
  zoomTo = t.closest('.nm') ? 1 : 0; wake();
});
root.addEventListener('pointerover', (e) => {
  if (locked || e.pointerType === 'touch') return;
  // pointing at an area (in the list or on the circuit) marks it on the circuit; pointing at a part spins the rotor
  const a = (e.target as Element).closest<HTMLElement>('.il a, a.pt');
  if (open) return;
  if (a?.dataset.open) field.hot(a.dataset.open); else if (!a) field.hot(null);
  if (a && !a.dataset.open && a !== spun) field.kick();
  spun = a;
});
let spun: HTMLElement | null = null;

function fromAddress(how: 'jump' | 'drive') {
  const path = location.pathname.replace(/\.html$/, '').replace(/\/$/, ''), hash = location.hash.slice(1);
  const area = views.find((v) => v.dataset.view && v.dataset.view === hash);
  const i = area ? Number(area.dataset.stop) : Math.max(0, names.findIndex((n) => new URL(n.href).pathname === path));
  if (how === 'drive' && i !== cur) go(i, 'none');
  if (area || open) show(i, area ? hash : '', area ? 1 : -1, 'none');
}
window.addEventListener('popstate', () => fromAddress('drive'));
window.addEventListener('resize', () => { size(); field.resize(); wake(); });

// ───────── the mark: the lines of "FSE" draw themselves once the page is up, and again when pointed at; near the pointer the mark leans toward it ─────────
function scanS() {
  const box = $('.sb');
  box.classList.add('on');
  if (still) return;
  const play = () => { box.classList.remove('draw'); void box.offsetWidth; box.classList.add('draw'); };
  if (matchMedia('(hover: hover)').matches) {
    box.addEventListener('pointerenter', play);
    addEventListener('pointermove', (e) => {
      const r = box.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2), near = Math.hypot(dx, dy) < 140;
      box.style.setProperty('--mx', near ? `${(dx * 0.12).toFixed(1)}px` : '0px'); box.style.setProperty('--my', near ? `${(dy * 0.12).toFixed(1)}px` : '0px');
    }, { passive: true });
  }
  play();
}

// ───────── start ─────────
html.dataset.stop = String(cur);
size();
field.resize();
backdrop(views.find((v) => v.classList.contains('on'))!, 1);
document.fonts?.ready.then(() => { widths.clear(); field.resize(); wake(); });
const begin = () => { setTimeout(scanS, 300); };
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
    setTimeout(() => { zoomSpring = 34; zoomTo = 0; wake(); setTimeout(() => type(views.find((v) => v.classList.contains('on'))!), 180); begin(); }, hold);
  };
  const lapOnScreen = () => { const r = map.getBoundingClientRect(), s = r.width / 1000; return lap.map(([x, y]) => [r.left + x * s, r.top + y * s] as [number, number]); };
  import('./opening')
    .then(({ runOpening }) => runOpening(intro, { lapOnScreen, land }))
    .catch((err) => { console.error('opening failed', err); intro.remove(); land(0); });
} else {
  intro?.remove();
  if (location.hash) fromAddress('jump');
  else type(views.find((v) => v.classList.contains('on'))!);
  wake();
  if (document.readyState === 'complete') begin(); else window.addEventListener('load', begin);
}
(window as unknown as { __fse?: boolean }).__fse = true;
