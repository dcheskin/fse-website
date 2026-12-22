// The dot background of the app. One canvas, one fixed grid of dots; each page has a "picture" (the circuit,
// a brake rotor, the coast around the shop, a car) and a dot lights up where its picture is bright. Because the grid
// never moves, zooming or turning a picture makes the dots flicker over it like a split-flap board.
//
// A picture is two small grey maps: "line" holds the distance to the nearest outline (track edges, coastline,
// rims), so outlines stay one dot thick at any zoom; "tone" holds how densely an area is filled (hills, the
// friction ring). Labels and dashed lines are ordinary page elements (AppLayout.astro) that this script keeps
// in place over the dots.
import { lap, lapPath } from '../lib/circuit';
import { body, glass, seams, wheels } from '../lib/car';

type Map8 = { d: Uint8Array; w: number; h: number; x: number; y: number; r: number };   // r = picture units per map point
type Cam = { s: number; x: number; y: number };
type Box = { x: number; y: number; w: number; h: number };
type Scene = {
  line?: Map8; tone?: Map8; lut: Uint8Array;
  view: (phone: boolean) => number[]; focus?: number[]; align: number; least: number; fixed?: (phone: boolean, w: number, h: number) => Cam;
  cam: Cam; to: Cam; turn: number; spin: number; set: boolean;
  layer: HTMLElement | null; group: SVGGElement | null; pins: HTMLElement[];
};
export type Field = { go(name: string, dir: number): void; focus(box: number[] | null): void; hot(id: string | null): void; kick(): void; resize(): void };

const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map((v) => (v + 0.5) * 16);
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const ease = (x: number) => (x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2);
const sheet = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d', { willReadFrequently: true })!] as const; };
const red = (ctx: CanvasRenderingContext2D) => { const { data, width, height } = ctx.getImageData(0, 0, ctx.canvas.width, ctx.canvas.height), out = new Uint8Array(width * height); for (let i = 0; i < out.length; i++) out[i] = data[i * 4]; return out; };

/** Distance from every point to the nearest marked point, in sixteenths of a point (two sweeps, "chamfer" method). */
function distance(mark: Uint8Array, w: number, h: number): Uint8Array {
  const d = new Uint16Array(w * h).fill(60000);
  for (let i = 0; i < d.length; i++) if (mark[i] > 127) d[i] = 0;
  const A = 16, B = 23;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x; let v = d[i];
    if (x) v = Math.min(v, d[i - 1] + A);
    if (y) { v = Math.min(v, d[i - w] + A); if (x) v = Math.min(v, d[i - w - 1] + B); if (x < w - 1) v = Math.min(v, d[i - w + 1] + B); }
    d[i] = v;
  }
  for (let y = h - 1; y >= 0; y--) for (let x = w - 1; x >= 0; x--) {
    const i = y * w + x; let v = d[i];
    if (x < w - 1) v = Math.min(v, d[i + 1] + A);
    if (y < h - 1) { v = Math.min(v, d[i + w] + A); if (x) v = Math.min(v, d[i + w - 1] + B); if (x < w - 1) v = Math.min(v, d[i + w + 1] + B); }
    d[i] = v;
  }
  return Uint8Array.from(d, (v) => Math.min(255, v));
}

// ───────── the four pictures ─────────
const ROAD = 30;                                   // width of the track, in lap units
function circuit(): Pick<Scene, 'line' | 'tone'> {
  // outlines: both edges of the track and the start line
  const X = -70, Y = -60, [, c] = sheet(1140, 540), road = new Path2D(lapPath);
  c.translate(-X, -Y); c.lineJoin = 'round';
  c.strokeStyle = '#fff'; c.lineWidth = ROAD; c.stroke(road);
  c.strokeStyle = '#000'; c.lineWidth = ROAD - 2.6; c.stroke(road);
  c.fillStyle = '#fff'; c.fillRect(lap[0][0] - 0.7, lap[0][1] - ROAD / 2 - 9, 1.4, ROAD + 18);
  const line = { d: distance(red(c), 1140, 540), w: 1140, h: 540, x: X, y: Y, r: 1 };

  // ground: invented hills as bands of dots (like contour lines) and flat fields as a thin regular sprinkle
  const R = 4, TX = -1500, TY = -1300, tw = 1000, th = 760, [, t] = sheet(tw, th), img = t.createImageData(tw, th);
  const hash = (x: number, y: number) => { const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return n - Math.floor(n); };
  const noise = (x: number, y: number) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return (hash(i, j) * (1 - a) + hash(i + 1, j) * a) * (1 - b) + (hash(i, j + 1) * (1 - a) + hash(i + 1, j + 1) * a) * b; };
  const hills = (x: number, y: number) => noise(x, y) * 0.58 + noise(x * 2.1 + 7, y * 2.1 + 3) * 0.29 + noise(x * 4.3 + 1, y * 4.3 + 9) * 0.13;
  for (let j = 0; j < th; j++) for (let i = 0; i < tw; i++) {
    const x = TX + i * R, y = TY + j * R, h = hills(x / 330, y / 330), f = noise(x / 210 + 40, y / 210 + 17);
    img.data[(j * tw + i) * 4] = h > 0.5 ? ((h * 21) % 1 < 0.5 ? 255 : 0) : f > 0.7 && h < 0.42 ? 70 : 0;
    img.data[(j * tw + i) * 4 + 3] = 255;
  }
  t.putImageData(img, 0, 0);
  t.setTransform(1 / R, 0, 0, 1 / R, -TX / R, -TY / R);
  t.lineJoin = 'round'; t.strokeStyle = '#000'; t.lineWidth = ROAD + 76; t.stroke(road);   // clear ground beside the track
  return { line, tone: { d: red(t), w: tw, h: th, x: TX, y: TY, r: R } };
}

function rotor(): Pick<Scene, 'line' | 'tone'> {
  const N = 560, R = 0.5, O = -140, k = 1 / R, ring = (c: CanvasRenderingContext2D, r: number) => { c.beginPath(); c.arc(0, 0, r, 0, 7); };
  const [, t] = sheet(N, N), [, l] = sheet(N, N);
  for (const c of [t, l]) { c.setTransform(k, 0, 0, k, -O * k, -O * k); c.lineWidth = 0.7; c.strokeStyle = '#fff'; }
  // friction ring, filled; the bell in the middle, thinly filled; the bore, empty
  t.fillStyle = '#fff'; ring(t, 100); t.fill();
  t.fillStyle = '#000'; ring(t, 47); t.fill();
  t.fillStyle = 'rgb(70 70 70)'; ring(t, 40); t.fill();
  t.fillStyle = '#000'; ring(t, 15); t.fill();
  // drilled holes in curved rows
  for (let a = 0; a < 24; a++) for (let n = 0; n < 4; n++) {
    const r = 57 + n * 11.5, at = (a / 24) * Math.PI * 2 + n * 0.085;
    t.beginPath(); t.arc(Math.cos(at) * r, Math.sin(at) * r, 3.5, 0, 7); t.fill();
  }
  for (const r of [100, 47, 40, 15]) { ring(l, r); l.stroke(); }
  for (let a = 0; a < 10; a++) { const at = (a / 10) * Math.PI * 2; l.beginPath(); l.arc(Math.cos(at) * 43.5, Math.sin(at) * 43.5, 2.2, 0, 7); l.stroke(); l.beginPath(); l.arc(Math.cos(at + 0.31) * 27, Math.sin(at + 0.31) * 27, 3.2, 0, 7); l.stroke(); }
  return { line: { d: distance(red(l), N, N), w: N, h: N, x: O, y: O, r: R }, tone: { d: red(t), w: N, h: N, x: O, y: O, r: R } };
}

function car(small: boolean): Pick<Scene, 'line' | 'tone'> {
  const R = 0.5, X = -20, Y = -140, w = 1000, h = 320, k = 1 / R;
  const [, t] = sheet(w, h), [, l] = sheet(w, h), shape = new Path2D(body), window = new Path2D(glass);
  for (const c of [t, l]) { c.setTransform(k, 0, 0, k, -X * k, -Y * k); c.strokeStyle = '#fff'; c.lineWidth = 0.7; c.lineJoin = 'round'; }
  // paint: light catches the upper surfaces and the sill, the flank between them stays darker
  const shade = t.createLinearGradient(0, -120, 0, -10);
  for (const [at, v] of [[0, 150], [0.28, 120], [0.42, 40], [0.62, 26], [0.74, 95], [1, 20]]) shade.addColorStop(at, `rgb(${v} ${v} ${v})`);
  t.fillStyle = shade; t.fill(shape);
  t.fillStyle = '#000'; t.fill(window); 
  l.stroke(shape); l.stroke(window); (small ? seams.slice(0, 4) : seams).forEach((s) => l.stroke(new Path2D(s)));
  const disc = (c: CanvasRenderingContext2D, x: number, y: number, r: number) => { c.beginPath(); c.arc(x, y, r, 0, 7); };
  for (const { x, r } of wheels) {
    // tyre dark, brake rotor behind five spokes (a phone has too few dots for spokes)
    t.fillStyle = 'rgb(75 75 75)'; disc(t, x, -r, r - 9); t.fill();
    t.fillStyle = '#000'; disc(t, x, -r, 6); t.fill();
    disc(l, x, -r, r); l.stroke();
    if (small) continue;
    disc(l, x, -r, r - 7); l.stroke();
    for (let a = 0; a < 5; a++) { const g = (a / 5) * Math.PI * 2 - Math.PI / 2; l.beginPath(); l.moveTo(x + Math.cos(g) * 4, -r + Math.sin(g) * 4); l.lineTo(x + Math.cos(g) * (r - 7), -r + Math.sin(g) * (r - 7)); l.stroke(); }
  }
  // the ground: a thin shadow
  const ground = t.createLinearGradient(-10, 0, 470, 0);
  for (const [at, v] of [[0, 0], [0.2, 120], [0.8, 120], [1, 0]]) ground.addColorStop(at, `rgb(${v} ${v} ${v})`);
  t.fillStyle = ground; t.fillRect(-10, 1, 480, 7);
  return { line: { d: distance(red(l), w, h), w, h, x: X, y: Y, r: R }, tone: { d: red(t), w, h, x: X, y: Y, r: R } };
}

/** The coast, from the baked height map (0 = sea). The coastline is traced at twice the size so it stays smooth. */
function coastFrom(img: HTMLImageElement): Pick<Scene, 'line' | 'tone'> {
  const w = img.naturalWidth, h = img.naturalHeight, [, t] = sheet(w, h), [, b] = sheet(w * 2, h * 2);
  t.drawImage(img, 0, 0);
  // relief: the steeper the ground and the more it faces the light (from the north-west), the denser the dots; flat land stays empty
  const high = red(t), tone = new Uint8Array(w * h), m = (i: number) => ((high[i] - 1) / 254) ** 2 * 2600;
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) {
    const i = y * w + x;
    if (!high[i]) continue;
    const gx = (m(i + 1) - m(i - 1)) / 680, gy = (m(i + w) - m(i - w)) / 680, steep = Math.hypot(gx, gy), light = (gx + gy) / (steep || 1);
    tone[i] = Math.min(255, Math.max(0, steep - 0.012) * 2300 * (0.62 + 0.38 * light));
  }
  b.imageSmoothingQuality = 'high'; b.drawImage(img, 0, 0, w * 2, h * 2);
  const big = red(b), W = w * 2, H = h * 2, edge = new Uint8Array(W * H);
  for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const i = y * W + x; if (big[i] > 0 && (!big[i - 1] || !big[i + 1] || !big[i - W] || !big[i + W])) edge[i] = 255; }
  return { line: { d: distance(edge, W, H), w: W, h: H, x: 0, y: 0, r: 0.5 }, tone: { d: tone, w, h, x: 0, y: 0, r: 1 } };
}

// ───────── the field ─────────
export function createField(host: HTMLElement, stage: () => Box): Field {
  const canvas = host.querySelector('canvas')!, ctx = canvas.getContext('2d')!;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // colours of the dots: --dot-line for outlines, --dot-tone for filled areas; --dot-heat (a list, cold to hot)
  // colours every dot by how close it is to something hot in the picture (brakes, corners, the shop)
  let ink = '#fff', tint = '#fff', heat: string[] = [], toneAlpha = 0.62, big = 1;
  const css = (n: string) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  function colours() { ink = css('--dot-line') || css('--color-paper'); tint = css('--dot-tone') || ink; heat = css('--dot-heat').split(/\s+/).filter(Boolean); toneAlpha = Number(css('--dot-tone-alpha')) || 0.62; big = Number(css('--dot-size')) || 1; }
  const warm: Record<string, (x: number, y: number) => number> = {
    track: (x, y) => Math.max(...scenes.track.pins.map((p) => 1 - Math.hypot(x - Number(p.dataset.x), y - Number(p.dataset.y)) / 260)),
    rotor: (x, y) => { const r = Math.hypot(x, y); return r < 47 ? r / 90 : 1.05 - Math.abs(r - 74) / 60; },
    car: (x, y) => Math.max(...wheels.map((w) => 1.1 - Math.hypot(x - w.x, y + w.r) / 95), 0.8 - Math.hypot(x - 335, y + 70) / 150),
    coast: (x, y) => { const p = scenes.coast.pins.at(-1)!; return 1.05 - Math.hypot(x - Number(p.dataset.x), y - Number(p.dataset.y)) / 120; },
  };
  const plain = Uint8Array.from({ length: 256 }, (_, v) => v);

  const scenes: Record<string, Scene> = {};
  const add = (name: string, s: Pick<Scene, 'view'> & Partial<Scene>) => {
    const layer = host.parentElement!.querySelector<HTMLElement>(`.an[data-scene="${name}"]`);
    scenes[name] = { lut: plain, align: 0.5, least: 0, cam: { s: 1, x: 0, y: 0 }, to: { s: 1, x: 0, y: 0 }, turn: 0, spin: 0, set: false,
      layer, group: layer?.querySelector<SVGGElement>('.cam') ?? null, pins: Array.from(layer?.querySelectorAll<HTMLElement>('[data-x]') ?? []), ...s };
  };
  add('track', { ...circuit(), view: (phone) => (phone ? [-12, -40, 1024, 500] : [-40, -40, 1080, 500]) });
  add('rotor', { ...rotor(), view: () => [-112, -112, 224, 224], spin: 0.09, fixed: (phone, w, h) => (phone ? { s: w * 0.0062, x: w * 0.6, y: h * 0.27 } : { s: h * 0.0036, x: Math.min(w * 0.47, w - 470 - h * 0.36), y: h * 0.31 }) });
  add('car', { ...car(innerWidth < 700), view: (phone) => (phone ? [-8, -190, 476, 200] : [-8, -150, 476, 162]) });
  add('coast', { view: (phone) => (phone ? host.dataset.coastPhone! : host.dataset.coastWide!).split(',').map(Number) });
  const heights = new Image();
  heights.onload = () => { Object.assign(scenes.coast, coastFrom(heights)); wake(); };
  heights.src = host.dataset.heights!;

  let W = 0, H = 0, P = 6, dpr = 1, phone = false;
  let now = '', before = '', mixAt = 0, mixDir = 1, hotId: string | null = null;
  let mx = -999, my = -999, raf = 0, last = 0;

  /** Where a picture should sit: its view (or the part in focus) fitted into the free space above the text. */
  function aim(sc: Scene) {
    const st = stage(), v = sc.focus ?? sc.view(phone);
    const s = Math.max(Math.min(st.w / v[2], st.h / v[3]), sc.focus ? 0 : sc.least);
    sc.to = sc.fixed && !sc.focus ? sc.fixed(phone, W, H) : { s, x: st.x + (st.w - v[2] * s) * (sc.focus || phone ? 0.5 : sc.align) - v[0] * s, y: st.y + (st.h - v[3] * s) / 2 - v[1] * s };
    if (!sc.set) { sc.cam = { ...sc.to }; sc.set = true; }
  }

  /** 0 = dark, 1 = filled area, 2 = outline, for the dot at (sx, sy) of the grid cell (i, j). */
  function level(sc: Scene, wx: number, wy: number, i: number, j: number): number {
    const L = sc.line, T = sc.tone;
    if (L) {
      const x = ((wx - L.x) / L.r) | 0, y = ((wy - L.y) / L.r) | 0;
      if (x >= 0 && y >= 0 && x < L.w && y < L.h && L.d[y * L.w + x] * L.r * sc.cam.s < P * 0.56 * 16) return 2;
    }
    if (T) {
      const x = ((wx - T.x) / T.r) | 0, y = ((wy - T.y) / T.r) | 0;
      if (x >= 0 && y >= 0 && x < T.w && y < T.h && sc.lut[T.d[y * T.w + x]] > BAYER[(i & 3) | ((j & 3) << 2)]) return 1;
    }
    return 0;
  }

  function place(sc: Scene) {
    const { s, x, y } = sc.cam, cos = Math.cos(sc.turn), sin = Math.sin(sc.turn);
    sc.group?.setAttribute('transform', `matrix(${(s * cos).toFixed(4)} ${(s * sin).toFixed(4)} ${(-s * sin).toFixed(4)} ${(s * cos).toFixed(4)} ${x.toFixed(1)} ${y.toFixed(1)})`);
    for (const p of sc.pins) p.style.transform = `translate(${(x + Number(p.dataset.x) * s).toFixed(1)}px,${(y + Number(p.dataset.y) * s).toFixed(1)}px)`;
    sc.layer?.style.setProperty('--s', s.toFixed(3));
  }

  let calm = false;                                  // nothing moves but the slow turn of the rotor: half the frame rate is enough
  function frame(dt: number): boolean {
    let live = false, moving = false;
    const A = scenes[now], B = scenes[before], t = B ? clamp((performance.now() - mixAt) / 1000, 0, 1) : 1;
    if (t >= 1) before = '';
    for (const sc of [A, t < 1 ? B : undefined]) {
      if (!sc) continue;
      const k = still ? 1 : 1 - Math.exp(-dt * 6.5), c = sc.cam, to = sc.to;
      c.s += (to.s - c.s) * k; c.x += (to.x - c.x) * k; c.y += (to.y - c.y) * k;
      if (Math.abs(to.s / c.s - 1) > 0.0015 || Math.abs(to.x - c.x) + Math.abs(to.y - c.y) > 0.4) live = moving = true; else sc.cam = { ...to };
      if (sc.spin && !still) { sc.turn += sc.spin * dt; sc.spin += (0.09 - sc.spin) * (1 - Math.exp(-dt * 1.6)); live = true; }
      place(sc);
    }
    if (t < 1) live = moving = true;
    calm = live && !moving;

    // every dot of the grid: which picture it belongs to right now, and how bright
    const cols = Math.ceil(W / P), rows = Math.ceil(H / P), e = ease(t), dim: number[] = [], lit: number[] = [], faint: number[] = [];
    const hotLit = heat.map((): number[] => []), hotDim = heat.map((): number[] => []);
    const near = mx > -900, reach = 130;
    const cA = A ? Math.cos(A.turn) : 1, sA = A ? Math.sin(A.turn) : 0, cB = B ? Math.cos(B.turn) : 1, sB = B ? Math.sin(B.turn) : 0;
    for (let j = 0; j < rows; j++) {
      const sy = j * P + P / 2;
      for (let i = 0; i < cols; i++) {
        const sx = i * P + P / 2;
        let sc = A;
        if (t < 1 && B) {
          // the new picture sweeps in from the side you are driving to, a little ragged
          const n = Math.sin(i * 12.9898 + j * 78.233) * 43758.5453, order = (mixDir > 0 ? 1 - sx / W : sx / W) * 0.72 + (n - Math.floor(n)) * 0.28;
          if (e < order) sc = B;
        }
        if (!sc) continue;
        const c = sc.cam, dx = (sx - c.x) / c.s, dy = (sy - c.y) / c.s;
        const cos = sc === A ? cA : cB, sin = sc === A ? sA : sB;
        const px = dx * cos + dy * sin, py = dy * cos - dx * sin;
        let v = level(sc, px, py, i, j);
        if (near) {
          const q = (sx - mx) ** 2 + (sy - my) ** 2;
          if (q < reach * reach) { if (v === 1) v = 2; else if (v === 0 && q < reach * reach * 0.42) { faint.push(sx, sy); continue; } }
        }
        if (v && heat.length) { const g = clamp(Math.floor(warm[sc === A ? now : before || now](px, py) * heat.length), 0, heat.length - 1); (v === 2 ? hotLit : hotDim)[g].push(sx, sy); continue; }
        if (v === 2) lit.push(sx, sy); else if (v === 1) dim.push(sx, sy);
      }
    }
    ctx.clearRect(0, 0, W, H);
    const dots = (list: number[], r: number, alpha: number) => {
      if (!list.length) return;
      ctx.globalAlpha = alpha; ctx.beginPath();
      for (let n = 0; n < list.length; n += 2) { ctx.moveTo(list[n] + r, list[n + 1]); ctx.arc(list[n], list[n + 1], r, 0, 6.2832); }
      ctx.fill();
    };
    ctx.fillStyle = ink; dots(faint, 0.9, 0.16);
    heat.forEach((c, g) => { ctx.fillStyle = c; dots(hotDim[g], P * 0.2, 0.85); dots(hotLit[g], P * 0.24, 1); });
    ctx.fillStyle = tint; dots(dim, P * 0.18 * big, toneAlpha);
    ctx.fillStyle = ink; dots(lit, P * 0.21 * big, 0.95);
    return live;
  }

  function tick(time: number) {
    raf = 0;
    if (calm && time - last < 30) { raf = requestAnimationFrame(tick); return; }
    const dt = clamp((time - last) / 1000, 0.001, 0.05); last = time;
    if (frame(dt) && !document.hidden) raf = requestAnimationFrame(tick);
  }
  function wake() { if (!raf && W) { last = performance.now(); raf = requestAnimationFrame(tick); } }

  function resize() {
    W = host.clientWidth; H = host.clientHeight; phone = W < 700; P = phone ? 5 : 6;
    dpr = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    host.style.setProperty('--p', `${P}px`);
    host.parentElement!.querySelectorAll<SVGSVGElement>('.an > svg').forEach((s) => s.setAttribute('viewBox', `0 0 ${W} ${H}`));
    for (const n of [now, before]) if (scenes[n]) aim(scenes[n]);
    wake();
  }

  // the dashed line on the circuit: bright from the start line to the area you point at; on the car only the point lights up
  const hotLine = scenes.track.layer?.querySelector<SVGPathElement>('.hot'), pin = scenes.track.layer?.querySelector<HTMLElement>('.pin');
  function hot(id: string | null) {
    if (id === hotId) return;
    hotId = id;
    let at: HTMLElement | undefined;
    for (const s of [scenes.car, scenes.track]) {
      at = s.pins.find((p) => p.dataset.id === id);
      s.pins.forEach((p) => p.classList.toggle('hot', p === at));
      s.layer?.classList.toggle('has-hot', !!at);
    }
    const sc = scenes.track;
    if (at && hotLine && pin) {
      const k = Number(at.dataset.at);
      hotLine.setAttribute('d', `M${lap.slice(0, k + 1).map((p) => `${p[0]} ${p[1]}`).join('L')}`);
      pin.dataset.x = at.dataset.x; pin.dataset.y = at.dataset.y;
      place(sc);
    }
  }

  colours();
  document.addEventListener('fse-look', () => { colours(); wake(); });

  addEventListener('pointermove', (e) => { if (e.pointerType === 'touch') return; mx = e.clientX; my = e.clientY; calm = false; wake(); }, { passive: true });
  document.addEventListener('pointerleave', () => { mx = -999; wake(); });
  document.addEventListener('visibilitychange', wake);

  return {
    go(name, dir) {
      if (name === now || !scenes[name]) return;
      if (now) { before = now; mixAt = still ? -1e9 : performance.now(); mixDir = dir; }
      now = name;
      Object.entries(scenes).forEach(([n, sc]) => sc.layer?.classList.toggle('on', n === name));
      const sc = scenes[name];
      sc.set = false; aim(sc);
      wake();
    },
    /** Zoom the current picture into one part of it (null = back to the whole picture). */
    focus(box) { const sc = scenes[now]; if (!sc) return; sc.focus = box ?? undefined; sc.layer?.classList.toggle('near', !!box); aim(sc); wake(); },
    hot,
    kick() { const sc = scenes[now]; if (sc?.spin) { sc.spin = 0.9; wake(); } },
    resize,
  };
}
