// "Cyberlag": how the logo arrives and how Purchase opens (specs/09-cyberlag.md). A word is a solid body that flips like a
// coin while bands of it lag behind, change material and tear. It always lands exactly on the real text of the page, which
// takes over again: between animations nothing runs, and without WebGL2 the text simply appears.
import { BANDS, PAD, Pass, project, renderer, shape, turn, type Band, type Look, type Palette, type Pose, type Renderer, type Rgb, type Shape } from './lag-gl';

const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const span = (v: number, a: number, b: number) => clamp((v - a) / (b - a));
const soft = (x: number) => x * x * (3 - 2 * x);
const out = (x: number, k = 3) => 1 - (1 - x) ** k;
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const hash = (n: number) => { const s = Math.sin(n * 91.7) * 43758.5453; return s - Math.floor(s); };
const PI = Math.PI;

// ───────── shapes ─────────
/** Text exactly as the page sets it: every letter is placed where the browser put it, so kerning and spacing are the same. */
function wordShape(el: HTMLElement): { shape: Shape; x: number; y: number } {
  const css = getComputedStyle(el), size = parseFloat(css.fontSize), node = el.firstChild as Text, text = node.data, box = el.getBoundingClientRect(), r = document.createRange();
  const xs = Array.from(text, (_, i) => { r.setStart(node, i); r.setEnd(node, i + 1); return r.getBoundingClientRect(); });
  const w = Math.ceil(xs[xs.length - 1].right - box.left + 1), top = xs[0].top - box.top, h = Math.ceil(size * 1.24), scale = size > 34 ? 4 : 5;
  const s = shape(w, h, (c) => {
    c.font = `${css.fontWeight} ${size}px ${css.fontFamily}`; c.textBaseline = 'alphabetic';
    const m = c.measureText('H'), lines = m.fontBoundingBoxAscent + m.fontBoundingBoxDescent, base = m.fontBoundingBoxAscent + (xs[0].height - lines) / 2;
    [...text].forEach((ch, i) => c.fillText(ch, xs[i].left - box.left, base));
  }, { scale, depth: size * 0.3, bevel: size * 0.028 });
  return { shape: s, x: box.left + w / 2, y: box.top + top + h / 2 };
}
function markShape(svg: SVGSVGElement): { shape: Shape; x: number; y: number } {
  const box = svg.getBoundingClientRect(), v = svg.viewBox.baseVal, k = Math.min(box.width / v.width, box.height / v.height), w = Math.ceil(v.width * k), h = Math.ceil(v.height * k);
  const s = shape(w, h, (c) => { c.scale(k, k); c.translate(-v.x, -v.y); c.lineWidth = 7; svg.querySelectorAll('path').forEach((p) => c.stroke(new Path2D(p.getAttribute('d')!))); }, { scale: 7, depth: 6, bevel: 0.35 });
  return { shape: s, x: box.left + (box.width - v.width * k) / 2 + w / 2, y: box.top + (box.height - v.height * k) / 2 + h / 2 };
}
/** A drilled, vented brake disc with its hat: what the shop is known for, and round like a coin. */
function rotorShape(d: number): Shape {
  const n = Math.round(d);
  return shape(n, n, (c) => {
    const u = n / 100; c.translate(n / 2, n / 2); c.scale(u, u);
    const dot = (a: number, r: number, s: number) => { c.moveTo(Math.cos(a) * r + s, Math.sin(a) * r); c.arc(Math.cos(a) * r, Math.sin(a) * r, s, 0, 7); };
    c.beginPath(); c.arc(0, 0, 49, 0, 7); c.arc(0, 0, 28.5, 0, 7, true); c.fill();
    c.beginPath(); c.arc(0, 0, 25.5, 0, 7); c.fill();
    c.lineWidth = 3.4; c.beginPath(); for (let i = 0; i < 10; i++) { const a = (i * PI) / 5; c.moveTo(Math.cos(a) * 24, Math.sin(a) * 24); c.lineTo(Math.cos(a) * 31, Math.sin(a) * 31); } c.stroke();
    c.globalCompositeOperation = 'destination-out'; c.beginPath();
    for (let i = 0; i < 12; i++) for (let j = 0; j < 4; j++) dot((i * PI) / 6 + j * 0.13, 32.6 + j * 4.3, 1.35);
    for (let i = 0; i < 5; i++) dot((i * 2 * PI) / 5, 16.4, 2.7);
    dot(0, 0, 8); c.fill();
  }, { scale: 5, depth: n * 0.115, bevel: n * 0.009, groove: n * 0.017 });
}

// ───────── time ─────────
/** The lag itself: the picture freezes for a few frames and then jumps to where it should be. */
type Freeze = [number, number][];
const held = (t: number, f: Freeze) => { for (const [a, b] of f) if (t > a && t < b) return a; return t; };

type Act = {
  time: number;
  /** the solid at a moment */
  pose(t: number): Omit<Pose, 'thick'>;
  /** it starts as the plain word on the page */
  printed: boolean;
  freeze: Freeze;
  /** 0…1: how disturbed the picture is */
  noise(t: number): number;
  /** 0…1: how far down the word is already the plain ink of the page */
  ink(t: number): number;
  base(t: number): Pass;
  menu: Pass[];
  /** marks that follow the letters */
  track: number;
  /** how many of them carry a readout */
  labels: number;
  done(): void;
  box: [number, number];      // left and right end of the solid bar
  seed: number;
};

const FLAT = { scale: 1, yaw: 0, pitch: 0, roll: 0, grow: 0 };

class Stage {
  readonly cv = document.createElement('canvas');
  private ctx = this.cv.getContext('2d')!;
  private acts = new Map<string, { a: Act; t0: number }>();
  private raf = 0; private w = 0; private h = 0; private dpr = 1; private frozen?: number;
  constructor(private gl: Renderer, private host: HTMLElement, private area: () => { x: number; y: number; w: number; h: number }) { this.cv.className = 'lag'; this.cv.setAttribute('aria-hidden', 'true'); host.append(this.cv); }
  /** top left corner of the canvas on the page */
  origin = { x: 0, y: 0 };
  fit() {
    const a = this.area(), r = this.host.getBoundingClientRect();
    this.origin = { x: a.x, y: a.y }; this.w = a.w; this.h = a.h; this.dpr = clamp(devicePixelRatio || 1, 2, 2.5);
    const W = Math.round(a.w * this.dpr), H = Math.round(a.h * this.dpr);
    if (this.cv.width !== W || this.cv.height !== H) { this.cv.width = W; this.cv.height = H; }
    this.cv.style.cssText = `left:${a.x - r.left}px;top:${a.y - r.top}px;width:${a.w}px;height:${a.h}px`;
  }
  busy(id: string) { return this.acts.has(id); }
  play(id: string, a: Act, delay = 0) { this.cv.hidden = false; this.acts.set(id, { a, t0: performance.now() + delay }); if (!this.raf) this.raf = requestAnimationFrame(this.tick); }
  /** for screenshots: hold every act at one moment */
  hold(t?: number) { this.frozen = t; if (t !== undefined && !this.raf) this.raf = requestAnimationFrame(this.tick); }
  private tick = (now: number) => {
    this.raf = 0;
    const c = this.ctx, looks: Look[] = [], marks: { l: Look; a: Act; t: number }[] = [], end: Act[] = [], colors = palette(this.host);
    for (const [id, { a, t0 }] of this.acts) {
      const t = this.frozen ?? (now - t0) / 1000;
      if (t < 0) continue;
      if (t >= a.time && this.frozen === undefined) { this.acts.delete(id); end.push(a); continue; }
      const l = this.look(a, t); looks.push(l); if (a.track) marks.push({ l, a, t });
    }
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, this.cv.width, this.cv.height);
    try { this.gl.draw(this.w, this.h, this.dpr, looks, colors, (x, y, w, h) => c.drawImage(this.gl.canvas, x, y, w, h, x, y, w, h)); } catch (e) { console.error('cyberlag', e); }
    c.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    for (const m of marks) track(c, m.l, m.a, m.t, colors);
    end.forEach((a) => a.done());
    if (!this.acts.size) this.cv.hidden = true;
    if (this.acts.size && this.frozen === undefined) this.raf = requestAnimationFrame(this.tick);
  };
  private look(a: Act, t: number): Look {
    const T = held(t, a.freeze), n = clamp(a.noise(t)), beat = Math.floor(t / 0.066), s = a.seed + beat * 7.3, line = a.ink(t), thick = (1 - line) * (a.printed ? span(t, 0, 0.08) : 1);
    const now: Pose = { ...a.pose(T), thick }, late: Pose = { ...a.pose(Math.max(0, held(Math.max(0, t - 0.12), a.freeze) - 0.02)), thick };
    const H = now.shape.h * now.scale, bands: Band[] = [], count = Math.min(BANDS, Math.round(n * 3.4 + hash(s) * n));
    // each band lives for two or three beats and creeps while it lives
    for (let i = 0; i < count; i++) {
      const life = 2 + Math.floor(hash(a.seed + i * 5.1) * 3), k = Math.floor((beat + i * 1.7) / life), q = a.seed + i * 17.7 + k * 3.9, h = H * mix(0.1, 0.46, hash(q + 1) ** 1.5), y = mix(-0.56, 0.4, hash(q + 2)) * H + (t * 60 - k * life * 4) * (hash(q + 4) - 0.5) * 0.5;
      bands.push({ y0: y, y1: y + h, pass: a.menu[Math.floor(hash(q + 3) * a.menu.length)], late: hash(q + 5) < 0.62 });
    }
    const top = now.y - (H / 2) * 1.1;
    return { now, late, bands, base: a.base(t), ink: line <= 0 ? -1e4 : line >= 1 ? 1e4 : mix(top, now.y + (H / 2) * 1.1, line), tear: n ** 1.4 * (hash(s + 9) < 0.3 ? 0.95 : 0.4), split: n * (hash(s + 4) < 0.35 ? 3.4 : 1), seed: Math.floor(s) % 97, box: [a.box[0], now.y - H / 2, a.box[1], now.y + H / 2], glow: n };
  }
}

// ───────── tracking marks: they follow real points of the letters through the turn, and say where those are ─────────
function track(c: CanvasRenderingContext2D, l: Look, a: Act, t: number, colors: Palette) {
  const on = span(t, 0.06, 0.16) * (1 - span(t, a.time - 0.42, a.time - 0.22)); if (on <= 0) return;
  const p = l.now, ink = colors.ink.map((v) => Math.round(v * 255)).join(' '), beat = Math.floor(t / 0.26), pts: [number, number][] = [];
  for (let i = 0; i < a.track; i++) { const s = a.seed + i * 11.3 + Math.floor((beat + i) / 2) * 5.7, q = anchor(p.shape, s); pts.push(project(p, q[0], q[1])); }
  c.lineWidth = 0.75; c.strokeStyle = `rgb(${ink} / ${0.55 * on})`; c.beginPath(); pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.stroke();
  c.font = '500 6.5px ui-monospace, "SF Mono", Menlo, Consolas, monospace'; c.textBaseline = 'middle';
  const taken: [number, number, number][] = [], wide = p.shape.w * p.scale > 120;
  pts.forEach(([x, y], i) => {
    const s = i % 3 === 0 ? 6.5 : i % 3 === 1 ? 3 : 4.5, m = s * 0.45; c.strokeStyle = `rgb(${ink} / ${0.95 * on})`; c.beginPath();
    if (i % 3 === 1) c.rect(x - s, y - s, s * 2, s * 2); else for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { c.moveTo(x + u * s, y + v * (s - m)); c.lineTo(x + u * s, y + v * s); c.lineTo(x + u * (s - m), y + v * s); }
    c.stroke();
    if (i >= a.labels) return;
    const m3 = turn(p), deg = Math.round((Math.atan2(m3[6], m3[8]) * 180) / PI), label = i === 0 ? `ROT ${deg < 0 ? '−' : '+'}${String(Math.abs(deg)).padStart(3, '0')}°` : `X${String(Math.round(x)).padStart(3, '0')} Y${String(Math.round(y)).padStart(3, '0')}`;
    const w = c.measureText(label).width + 5, ly = y - s - 2; let lx = x + s + 3;
    if (!wide) lx = x < p.x ? Math.min(x - s - 3 - w, p.x - w - 12) : Math.max(lx, p.x + 12);      // beside the disc, not on it
    if (lx < 2) lx = x + s + 3;
    if (taken.some(([u, v, m]) => Math.abs(v - ly) < 11 && lx < u + m + 2 && u < lx + w + 2)) return;
    taken.push([lx, ly, w]);
    c.fillStyle = `rgb(${ink} / ${0.9 * on})`; c.fillRect(lx, ly - 4.5, w, 9); c.fillStyle = `rgb(${colors.on.map((v) => Math.round(v * 255)).join(' ')} / ${on})`; c.fillText(label, lx + 2.5, ly + 0.3);
  });
}
/** A point on the outline of a shape. */
function anchor(s: Shape, seed: number): [number, number] {
  let best: [number, number] = [0, 0], d = 1e9;
  for (let i = 0; i < 60; i++) { const x = Math.floor(hash(seed + i * 1.31) * s.tw), y = Math.floor(hash(seed + i * 2.77 + 5) * s.th), v = Math.abs(s.field[y * s.tw + x]); if (v < d) { d = v; best = [(x / s.tw - 0.5) * (s.w + PAD * 2), (y / s.th - 0.5) * (s.h + PAD * 2)]; } }
  return best;
}

// ───────── colours of the page, read live: the logo changes with the scene behind it ─────────
const probe = document.createElement('canvas').getContext('2d', { willReadFrequently: true })!, known = new Map<string, Rgb>();
function rgb(v: string): Rgb { let c = known.get(v); if (!c) { probe.clearRect(0, 0, 1, 1); probe.fillStyle = v; probe.fillRect(0, 0, 1, 1); const d = probe.getImageData(0, 0, 1, 1).data; c = [d[0] / 255, d[1] / 255, d[2] / 255]; if (known.size > 200) known.clear(); known.set(v, c); } return c; }
function palette(el: HTMLElement): Palette { const s = getComputedStyle(el), v = (n: string) => rgb(s.getPropertyValue(n).trim()); return { ink: rgb(s.color), on: v('--color-on'), heat: v('--color-heat'), ember: v('--color-ember'), red: v('--color-brand'), ice: v('--color-ice') }; }

// ───────── the choreography ─────────
type Placed = { shape: Shape; x: number; y: number };
const local = (p: Placed, o: { x: number; y: number }): Placed => ({ shape: p.shape, x: p.x - o.x, y: p.y - o.y });
let runs = 1;

/** The disc spins in, lags, and one flip later it is the mark. */
function arrival(rotor: Shape, m: Placed, done: () => void): Act {
  const T = 2.5, big = 2.15, x1 = m.x + (m.shape.w * (big - 1)) / 2, y1 = m.y + 34, cut = 0.5;
  const yaw = (u: number) => -3 * PI * (1 - u) ** 2.6 * 0.97;
  let half = 0; for (let i = 0; i <= 400; i++) if (yaw(i / 400) < -PI / 2) half = i / 400;
  return {
    time: T, printed: false, seed: 41, track: 5, labels: 3, done, menu: [Pass.Heat, Pass.Type, Pass.Lines, Pass.Bar, Pass.Heat, Pass.Ink], box: [m.x - m.shape.w / 2, m.x + m.shape.w * (big - 0.5)],
    freeze: [[0.3, 0.38], [0.74, 0.86], [1.12, 1.2], [1.62, 1.72]],
    noise: (t) => Math.max(1 - span(t, 0.02, 0.26), 0.42 * Math.max(0, Math.sin(t * 7.5)) * (1 - span(t, 1.7, 2)), 1 - Math.abs(t - half * T) / 0.3, 0.8 * (1 - Math.abs(t - 1.92) / 0.13)),
    base: (t) => (t < 2.36 ? Pass.Metal : Pass.Ink), ink: (t) => soft(span(t, 2.0, 2.34)),
    pose(t) {
      const u = t / T, near = out(span(t, 0, 0.42), 4);
      if (u < half) return { shape: rotor, x: mix(x1 - 10, x1, near), y: y1, scale: mix(0.35, 1, near), yaw: yaw(u), pitch: 0.24, roll: t * 1.5, grow: 0 };
      const k = soft(span(t, 1.5, 2.12)), s = mix(big, 1, k);
      return { shape: m.shape, x: mix(x1, m.x, k), y: mix(y1, m.y, k), scale: s, yaw: yaw(u) * (1 - span(u, 0.8, 0.86)), pitch: 0.24 * (1 - soft(span(u, cut, 0.78))), roll: 0, grow: 0.55 * (1 - soft(span(t, 1.7, 2.2))) };
    },
  };
}
/** The mark flips once, like a coin. */
function flip(m: Placed, done: () => void): Act {
  const T = 0.95;
  return {
    time: T, printed: true, seed: runs++ * 13, track: 4, labels: 1, done, menu: [Pass.Heat, Pass.Lines, Pass.Type, Pass.Ink], box: [m.x - m.shape.w / 2, m.x + m.shape.w / 2], freeze: [[0.2, 0.27], [0.46, 0.53]],
    noise: (t) => 0.85 * Math.sin(PI * span(t, 0, 0.72)) ** 0.7, base: (t) => (t < 0.05 ? Pass.Ink : Pass.Metal), ink: (t) => soft(span(t, 0.66, 0.9)),
    pose(t) { const u = soft(out(span(t, 0, 0.74), 1.5)), a = u * PI, up = Math.sin(PI * span(t, 0, 0.8)); return { ...FLAT, shape: m.shape, x: m.x + 14 * up, y: m.y + 7 * up, scale: 1 + 0.42 * up, yaw: a < PI / 2 ? a : a - PI, pitch: 0.2 * up, grow: 0.3 * up }; },
  };
}
/** One word turns over and its other side is another word. Without `from` it turns in from nothing, without `to` it turns away. */
function over(from: Placed | undefined, to: Placed | undefined, T: number, done: () => void): Act {
  const any = (to ?? from)!, left = any.x - any.shape.w / 2, dir = to ? 1 : -1;
  return {
    time: T, printed: !!from, seed: runs++ * 13 + 3, track: 3, labels: 1, done, menu: [Pass.Heat, Pass.Bar, Pass.Type, Pass.Lines, Pass.Metal, Pass.Ink], box: [left - 1, left + Math.max(from?.shape.w ?? 0, to?.shape.w ?? 0)],
    freeze: [[T * 0.22, T * 0.32], [T * 0.52, T * 0.62]],
    noise: (t) => { const u = t / T; return from && to ? Math.min(1, 1.25 * Math.sin(PI * span(u, 0, 0.8)) ** 0.8) : to ? 1 - soft(span(u, 0.2, 0.8)) : 1; },
    base: (t) => (t < T * 0.07 && from ? Pass.Ink : Pass.Metal), ink: (t) => (to ? soft(span(t / T, 0.68, 0.94)) : 0),
    pose(t) {
      const u = t / T, a = from && to ? out(span(u, 0, 0.8), 2.4) * PI : to ? PI / 2 + out(span(u, 0, 0.8), 2.8) * (PI / 2) : (u * u * PI) / 2, w = a < PI / 2 ? (from ?? any) : (to ?? any), lift = Math.sin(a);
      return { ...FLAT, shape: w.shape, x: w.x, y: w.y, scale: 1 + 0.1 * lift, pitch: dir * (a < PI / 2 ? a : a - PI), yaw: 0.16 * lift, grow: 0 };
    },
  };
}
/** Pointed at: the word leans, slips and settles. */
function slip(w: Placed, done: () => void): Act {
  const T = 0.46;
  return {
    time: T, printed: true, seed: runs++ * 13 + 7, track: 0, labels: 0, done, menu: [Pass.Heat, Pass.Lines, Pass.Type, Pass.Ink], box: [w.x - w.shape.w / 2, w.x + w.shape.w / 2], freeze: [[0.1, 0.16]],
    noise: (t) => 0.75 * (1 - span(t, 0.05, 0.36)), base: (t) => (t < 0.03 ? Pass.Ink : Pass.Metal), ink: (t) => soft(span(t, 0.2, 0.42)),
    pose(t) { const k = Math.sin(PI * out(span(t, 0, 0.42), 2)); return { ...FLAT, shape: w.shape, x: w.x, y: w.y, pitch: -0.6 * k, yaw: 0.14 * k }; },
  };
}

// ───────── wiring ─────────
export type Lag = ReturnType<typeof cyberlag>;
export function cyberlag(root: HTMLElement) {
  const gl = renderer(); if (!gl) return undefined;
  const $ = (s: string) => root.querySelector<HTMLElement>(s)!;
  const logo = $('.sb'), svg = logo.querySelector('svg')!, menu = $('.pk'), on = $('.lz .on'), off = $('.lz .off'), items = Array.from(root.querySelectorAll<HTMLElement>('.sh .wd'));
  const at = (el: Element) => el.getBoundingClientRect();
  let disc: Shape | undefined, mark: Placed | undefined, key = '';
  const words = new Map<HTMLElement, Shape>();
  // the mark leans toward the pointer; measure it without that
  const rest = () => ({ x: logo.offsetLeft, y: logo.offsetTop });
  const left = new Stage(gl, logo, () => { const r = at(logo); return { x: r.left - Math.min(20, rest().x), y: r.top - rest().y, w: 250, h: 190 }; });
  const right = new Stage(gl, menu, () => { const r = at(menu), x = r.left - 44; return { x, y: 0, w: innerWidth - x, h: r.top + 210 }; });
  /** shapes are made once per size, in place, and only again when the text size changes */
  const check = () => { const k = `${getComputedStyle(on).fontSize} ${at(svg).width}`; if (k !== key) { key = k; words.clear(); mark = undefined; disc = undefined; } };
  const theMark = (): Placed => { check(); const m = markShapeCached(); return local(m, left.origin); };
  const markShapeCached = () => { if (!mark) mark = markShape(svg); const b = at(svg); return { shape: mark.shape, x: b.left + b.width / 2, y: b.top + b.height / 2 }; };
  const word = (el: HTMLElement): Placed => {
    check(); let s = words.get(el), p: Placed;
    if (!s) { p = wordShape(el); words.set(el, (s = p.shape)); } else { const b = at(el), r = document.createRange(); r.selectNodeContents(el); p = { shape: s, x: b.left + s.w / 2, y: r.getBoundingClientRect().top + s.h / 2 }; }
    return local(p, right.origin);
  };
  const cover = (el: Element, yes: boolean) => el.classList.toggle('lagging', yes);

  return {
    /** make every shape now, so nothing is computed when the user clicks; needs the menu laid out for a moment */
    warm() { right.fit(); const nav = $('.sh'), was = nav.hidden; nav.hidden = false; [on, off, ...items].forEach(word); nav.hidden = was; },
    arrive(done: () => void) {
      left.fit(); const m = theMark(); disc ??= rotorShape(100); cover(logo, true);
      left.play('mark', arrival(disc, m, () => { cover(logo, false); done(); }));
    },
    flip() { if (left.busy('mark')) return; left.fit(); cover(logo, true); left.play('mark', flip(theMark(), () => cover(logo, false))); },
    /** Purchase turns in when the page starts */
    greet(delay: number, done: () => void) { right.fit(); cover(on, true); right.play('buy', over(undefined, word(on), 0.8, () => { cover(on, false); done(); }), delay); },
    /** Purchase ⇄ Close, and the choices under it */
    menu(open: boolean) {
      right.fit(); const a = open ? on : off, b = open ? off : on;
      cover(on, true); cover(off, true);
      right.play('buy', over(word(a), word(b), 0.72, () => { cover(on, false); cover(off, false); }));
      items.forEach((el, i) => {
        cover(el, true);
        right.play(`item${i}`, open ? over(undefined, word(el), 0.62, () => cover(el, false)) : over(word(el), undefined, 0.26, () => {}), open ? 90 + i * 80 : (items.length - 1 - i) * 40);
      });
    },
    point(el: HTMLElement) { const id = el === on || el === off ? 'buy' : `item${items.indexOf(el)}`; if (right.busy(id)) return; right.fit(); cover(el, true); right.play(id, slip(word(el), () => cover(el, false))); },
    /** for screenshots: freeze both sides at a moment (seconds), or let go */
    hold(t?: number) { left.hold(t); right.hold(t); },
  };
}
