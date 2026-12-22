// The scroll story (specs/08-showcase.md). One number, `q`, says where we are: 0 sky, 1 the car stands on the track,
// 2…7 the six rotor scenes. The film canvas composites a painted sky, a painted track and pre-rendered frames of our own
// 3D car; the art canvas draws the rotor live as line art. Between 1 and 2 the picture of the wheel hands over to the drawing.
import boxes from '../data/showcase-frames.json';
import skyUrl from '../assets/showcase/sky.avif?url';
import groundUrl from '../assets/showcase/ground.avif?url';
import rotorUrl from '../assets/showcase/rotor.pack?url';
import { rotorArt, type RotorState } from './rotor-art';

const frameUrls = import.meta.glob<string>('../assets/showcase/car/*.avif', { eager: true, query: '?url', import: 'default' });
const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const span = (v: number, a: number, b: number) => clamp((v - a) / (b - a));
const soft = (x: number) => x * x * (3 - 2 * x);
const ez = (u: number) => u * u * u * (u * (u * 6 - 15) + 10);
const mix = (a: number, b: number, t: number) => a + (b - a) * t;

// ───────── the camera of the renders (same numbers as state() in tools/senna/scene.py) ─────────
const ND = 32, NZ = 40, F = 960 / Math.tan((43 * Math.PI) / 360), SIDE = 0.85;   // SIDE: the near side of the car, metres from its middle
const driveX = (u: number) => 9.6 * (1 - u) ** 1.75;
function camera(u: number) {
  const k = ez(clamp(u)), dist = Math.exp(mix(Math.log(9.6), Math.log(2.35), k)), f = (dist - 2.35) / (9.6 - 2.35), g = f ** 0.85;
  const px = mix(-0.02, 1.36, f) - 0.3 * Math.sin(Math.PI * k), py = mix(-2.35, -9.6, f), pz = mix(0.345, 1.02, f);
  const tx = mix(0, 1.36, g), ty = mix(-0.8, 0, g), tz = mix(0.327, 0.93, g), d = ty - py;
  const vx = 960 - (F * (tx - px)) / d, hz = 540 + (F * (tz - pz)) / d, near = -SIDE - py;
  // horizon row, vanishing column, distance to the near side of the car, and the front wheel on screen
  return { px, py, pz, vx, hz, near, wx: vx + (F * (0 - px)) / near, wy: hz - (F * (0.327 - pz)) / near, ppm: F / near };
}
// ───────── the painting: covers x −300…2220 and y −1700…1700 in frame pixels ─────────
const PX = -300, PY = -1700, PW = 2520, PH = 3400, GROUND = 380, HZ = 517, CAM = 1.02;

type Box = [number, number, number, number];
type Frames = Record<string, Box>;
type View = { s: number; x: number; y: number };
export type Tone = 'light' | 'dark';
type Hooks = { progress: (part: number) => void; tone: (top: Tone, low: Tone) => void };

export const LAST = 7;
/** scroll distance between two scenes, px */
const LENGTH = [1500, 1700, 900, 900, 900, 900, 900];
/** fastest change per second while catching up: the drive and the dive need time to be seen */
const PACE = [0.62, 0.6, 1.5, 1.5, 1.5, 1.5, 1.5];

export function showcase(root: HTMLElement, still: boolean, hooks: Hooks) {
  const film = root.querySelector<HTMLCanvasElement>('.sc-film')!, art = root.querySelector<HTMLCanvasElement>('.sc-art')!, ctx = film.getContext('2d', { alpha: false })!;
  const grid = root.querySelector<HTMLElement>('.sc-grid')!, count = root.querySelector<HTMLElement>('.sc-count')!, name = root.querySelector<HTMLElement>('.sc-name')!;
  const texts = Array.from(root.querySelectorAll<HTMLElement>('[data-at]')), dots = Array.from(count.querySelectorAll('i')), number = count.querySelector('b')!;
  const css = getComputedStyle(document.documentElement);
  const rgb = (n: string) => { const h = css.getPropertyValue(n).trim(); return [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255) as [number, number, number]; };
  const colors = { ink: rgb('--color-night'), line: rgb('--color-bone'), hot: rgb('--color-heat'), glow: rgb('--color-ember') };
  const night = `${colors.ink.map((v) => Math.round(v * 255)).join(' ')}`;

  let W = 1, H = 1, q = 0, to = 0, live = false, raf = 0, last = 0, clock = 0, heading = 1, quiet = 0, gate: [number, number] = [0, LAST], pointer = [0, 0], lean = [0, 0], pinned = 0;
  const size = () => {
    W = root.clientWidth || innerWidth; H = root.clientHeight || innerHeight;
    const dpr = Math.min(devicePixelRatio || 1, 2); film.width = Math.round(W * dpr); film.height = Math.round(H * dpr); rotor?.resize(W, H);
  };

  // ───────── pictures ─────────
  const picture = async (src: string) => createImageBitmap(await (await fetch(src)).blob());
  let sky: ImageBitmap | undefined, ground: ImageBitmap | undefined;
  const files = new Map<string, Blob>(), ready = new Map<string, ImageBitmap>(), busy = new Set<string>();
  const id = (kind: 'd' | 'z', i: number) => kind + String(i).padStart(2, '0');
  const order = () => {                                   // coarse first, so the story works long before everything is here
    const all: string[] = ['z00', 'd16', 'z39', 'z20'];
    for (const step of [8, 4, 2, 1]) { for (let i = 0; i < ND; i += step) all.push(id('d', i)); for (let i = 0; i < NZ; i += step) all.push(id('z', i)); }
    return [...new Set(all)];
  };
  async function load() {
    const [a, b] = await Promise.all([picture(skyUrl), picture(groundUrl)]);
    sky = a; ground = b; wake();
    rotorArt(art, rotorUrl).then((r) => { rotor = r; r.resize(W, H); wake(); }).catch((e) => console.error('rotor', e));
    const queue = order(), worker = async () => {
      for (let n = queue.shift(); n; n = queue.shift()) { const src = frameUrls[`../assets/showcase/car/${n}.avif`]; if (!src) continue; try { files.set(n, await (await fetch(src)).blob()); if (live) wake(); } catch { /* a neighbour stands in */ } }
    };
    await Promise.all(Array.from({ length: 5 }, worker));
  }
  let rotor: Awaited<ReturnType<typeof rotorArt>> | undefined;
  /** the closest decoded frame; asks for the ones around it and drops the far ones, so memory stays small */
  function frame(kind: 'd' | 'z', at: number, n: number): [number, ImageBitmap] | undefined {
    const i = Math.round(at), want: string[] = [];
    for (let k = 0; k <= 7; k++) for (const j of k ? [i + k * heading, i - k * heading] : [i]) if (j >= 0 && j < n && (k < 5 || (j - i) * heading > 0)) want.push(id(kind, j));
    for (const w of want) if (!ready.has(w) && !busy.has(w) && files.has(w) && busy.size < 4) { busy.add(w); createImageBitmap(files.get(w)!).then((b) => { ready.set(w, b); }).catch(() => files.delete(w)).finally(() => { busy.delete(w); if (live) wake(); }); }
    for (const [key, bitmap] of ready) if ((key[0] !== kind && key !== 'z00' && !(kind === 'z' && Number(key.slice(1)) > ND - 4)) || (key[0] === kind && Math.abs(Number(key.slice(1)) - i) > 9 && key !== 'z00')) { bitmap.close(); ready.delete(key); }
    for (let k = 0; k < n; k++) for (const j of [i - k, i + k]) { const b = j >= 0 && j < n ? ready.get(id(kind, j)) : undefined; if (b) return [j, b]; }
    return undefined;
  }

  // ───────── film ─────────
  function views(): [View, View, View] {
    const cover = Math.max(W / 1920, H / 1080), sB = Math.max(W / 1920, Math.min(H / 1080, W / 1340)), hB = H / sB, hold = (y: number, h: number) => clamp(y, PY + h / 2, PY + PH - h / 2);
    const sA = Math.max(sB * 1.12, H / 1500, W / 2200), hA = H / sA;
    return [{ s: sA, x: 960, y: hold((hA > 1300 ? -1420 : -1010) + hA / 2, hA) }, { s: sB, x: 925, y: hold(700 - 0.08 * hB, hB) }, { s: cover, x: 960, y: 540 }];
  }
  const between = (a: View, b: View, t: number): View => ({ s: Math.exp(mix(Math.log(a.s), Math.log(b.s), t)), x: mix(a.x, b.x, t), y: mix(a.y, b.y, t) });
  function paint(): { x: number; y: number; ppm: number } {
    const [A, B, C] = views(), dpr = film.width / W, pan = ez(span(q, 0, 0.62)), u = span(q, 0.3, 1), zu = span(q, 1, 1.86), v = q < 1 ? between(A, B, pan) : between(B, C, soft(span(zu, 0, 0.72))), c = camera(zu);
    if (zu > 0) { const half = W / 2 / v.s, x = mix(B.x, c.wx, soft(span(zu, 0, 0.45))); v.x = mix(x, half < 960 ? clamp(x, half, 1920 - half) : 960, soft(span(zu, 0, 0.4))); }     // tall screens follow the wheel
    const X = (x: number) => (x - v.x) * v.s + W / 2, Y = (y: number) => (y - v.y) * v.s + H / 2;
    const wheel = { x: X(c.wx), y: Y(c.wy), ppm: c.ppm * v.s };
    film.style.visibility = q > 1.995 ? 'hidden' : 'visible';
    if (q > 1.995) return wheel;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.imageSmoothingQuality = 'high';
    ctx.fillStyle = `rgb(${night})`; ctx.fillRect(0, 0, W, H);
    if (!sky || !ground) return wheel;
    const shift = [c.vx - 960, c.hz - HZ];
    ctx.drawImage(sky, X(PX + shift[0]), Y(PY + shift[1]), PW * v.s, PH * v.s);
    const rows = ground.height / (PY + PH - GROUND);        // picture rows per frame pixel
    if (zu <= 0) { const lag = 150 * (1 - pan); ctx.drawImage(ground, X(PX), Y(GROUND + lag), PW * v.s, (PY + PH - GROUND) * v.s); }
    else {
      // the ground in true perspective, strip by strip, as the camera moves in; what stands far away barely grows
      const adv = c.py + 9.6, part = (y0: number, y1: number, top: number, bottom: number, k: number, d: number) => {
        const left = c.vx + (PX - 960) * k + (F * (1.36 - c.px)) / d; ctx.drawImage(ground!, 0, (y0 - GROUND) * rows, ground!.width, (y1 - y0) * rows, X(left), Y(top), PW * k * v.s, (bottom - top) * v.s + 1);
      };
      const far = (CAM * F) / (553 - HZ), k0 = far / (far - adv), y553 = c.hz + (c.pz * F) / (far - adv); part(GROUND, 553, c.hz - (HZ - GROUND) * k0, y553, k0, far - adv);
      let y0 = 553, at = y553;
      while (y0 < 1700) {
        const y1 = Math.min(1700, y0 + Math.max(4, (y0 - HZ) * 0.16)), d = (CAM * F) / (y1 - HZ) - adv; if (d < 0.35) break;
        const bottom = c.hz + (c.pz * F) / d, k = (d + adv) / d; part(y0, y1, at, bottom, k, d); at = bottom; y0 = y1; if (Y(at) > H) break;
      }
    }
    if (u > 0) {
      const kind = zu > 0 ? 'z' : 'd', n = kind === 'z' ? NZ : ND, pos = (kind === 'z' ? zu : u) * (n - 1), hit = frame(kind, pos, n) ?? (kind === 'd' && u > 0.97 ? frame('z', 0, NZ) : undefined);
      if (hit) {
        const [i, b] = hit, [x0, y0, x1, y1] = (boxes as unknown as Frames)[id(kind, i)]; let k = 1, ox = 0, oy = 0;
        if (kind === 'd') ox = ((driveX(u) - driveX(i / (ND - 1))) * F) / 8.75;       // between two frames the car simply keeps rolling
        else { const e = camera(i / (NZ - 1)); k = e.near / c.near; ox = c.wx - e.wx * k; oy = c.wy - e.wy * k; }
        ctx.drawImage(b, X(x0 * k + ox), Y(y0 * k + oy), (x1 - x0) * k * v.s, (y1 - y0) * k * v.s);
      }
    }
    const dark = soft(span(q, 1.5, 1.93));
    // a quiet edge at the top and bottom, where the logo and the menu lie
    const g = ctx.createLinearGradient(0, H * 0.66, 0, H); g.addColorStop(0, `rgb(${night} / 0)`); g.addColorStop(1, `rgb(${night} / ${0.62 * soft(span(q, 0, 0.5)) + 0.3})`); ctx.fillStyle = g; ctx.fillRect(0, H * 0.66, W, H);
    if (dark > 0) { ctx.fillStyle = `rgb(${night} / ${dark})`; ctx.fillRect(0, 0, W, H); }
    return wheel;
  }

  // ───────── rotor ─────────
  type Pose = Omit<RotorState, 'scale' | 'time' | 'spin' | 'x' | 'y'> & { x: number; y: number; k: number };
  const base = { roll: 0, apart: 0, fiber: 0, air: 0, sheen: 0, heat: 0, rest: 0 };
  // k: diameter of the disc as a share of the free height (wide) or of the width (tall)
  const WIDE: Pose[] = [
    { ...base, x: 0.52, y: 0.47, k: 0.58, yaw: 0.86, pitch: 0.56, roll: 0.3, apart: 1, rest: 1 },
    { ...base, x: 0.585, y: 0.455, k: 0.76, yaw: 0.62, pitch: 0.5, fiber: 1 },
    { ...base, x: 0.585, y: 0.46, k: 0.8, yaw: -1.08, pitch: 0.24, roll: 0.1, air: 1 },
    { ...base, x: 0.585, y: 0.455, k: 0.76, yaw: 0.3, pitch: -0.42, roll: -0.12, sheen: 1 },
    { ...base, x: 0.585, y: 0.455, k: 0.76, yaw: 0.66, pitch: 0.46, heat: 1 },
    { ...base, x: 0.575, y: 0.455, k: 0.7, yaw: 0.5, pitch: 0.3, rest: 1 },
  ];
  const TALL: Pose[] = [{ x: 0.45, y: 0.365, k: 0.54 }, { x: 0.52, y: 0.365, k: 0.84 }, { x: 0.52, y: 0.365, k: 0.84 }, { x: 0.52, y: 0.365, k: 0.82 }, { x: 0.52, y: 0.365, k: 0.82 }, { x: 0.46, y: 0.365, k: 0.74 }].map((p, i) => ({ ...WIDE[i], ...p }));
  let spin = 0, spun = false;
  function drawing(wheel: { x: number; y: number; ppm: number }, dt: number) {
    const show = soft(span(q, 1.56, 1.74));
    art.style.opacity = show.toFixed(3); grid.style.opacity = soft(span(q, 1.6, 1.95)).toFixed(3);
    if (!rotor) return;
    if (show <= 0) { if (spun) { rotor.clear(); spun = false; spin = 0; } return; }
    spun = true;
    const P = W > H * 0.9 ? WIDE : TALL, unit = W > H * 0.9 ? Math.min(H, W * 0.62) : Math.min(W, Math.max(200, H * 0.73 - 236)), i = clamp(Math.floor(q - 2), 0, P.length - 2), a = P[i], b = P[i + 1], t = ez(clamp(q - 2 - i));
    const m = (k: keyof Pose) => mix(a[k], b[k], t), s: RotorState = { x: m('x') * W, y: m('y') * H, scale: (m('k') * unit) / 380, yaw: m('yaw'), pitch: m('pitch'), roll: m('roll'), spin: 0, apart: m('apart'), fiber: m('fiber'), air: m('air'), sheen: m('sheen'), heat: m('heat'), rest: m('rest'), time: clock };
    const go = ez(span(q, 1.7, 2));                      // from the wheel in the picture to the first scene
    if (go < 1) { s.x = mix(wheel.x, s.x, go); s.y = mix(wheel.y, s.y, go); s.scale = Math.exp(mix(Math.log(wheel.ppm / 1000), Math.log(s.scale), go)); s.yaw *= go; s.pitch *= go; s.roll *= go; s.apart *= soft(span(q, 1.78, 2)); }
    if (!still) spin -= dt * 0.16 * go; s.spin = spin;
    lean[0] += (pointer[0] - lean[0]) * (1 - Math.exp(-dt * 4)); lean[1] += (pointer[1] - lean[1]) * (1 - Math.exp(-dt * 4));
    s.yaw += lean[0] * 0.16 * go; s.pitch -= lean[1] * 0.12 * go;
    rotor.draw(s, colors);
  }

  // ───────── words ─────────
  let scene = -1, tones = '';
  function words() {
    for (const el of texts) {
      const at = Number(el.dataset.at), away = Math.abs(q - at) - (at === 0 ? 0 : 0.06), o = 1 - soft(span(away, at === 0 ? 0.04 : 0.1, at === 0 ? 0.24 : at === 2 && q < 2 ? 0.22 : 0.4)), y = (q - at) * (at === 0 ? -260 : -90);
      el.style.opacity = o.toFixed(3); el.style.visibility = o > 0.004 ? 'visible' : 'hidden'; el.style.setProperty('--y', `${y.toFixed(1)}px`); el.style.setProperty('--o', o.toFixed(3));
    }
    const frameOn = soft(span(q, 1.75, 2)); count.style.opacity = name.style.opacity = frameOn.toFixed(3);
    const n = clamp(Math.round(q) - 2, 0, dots.length - 1);
    if (n !== scene) { scene = n; number.textContent = String(n + 1).padStart(2, '0'); dots.forEach((d, i) => d.classList.toggle('on', i === n)); }
    // the logo lies on deep blue, then on peach, then on black; the menu is always on something dark
    const top: Tone = q > 0.36 && q < 1.62 && W > H * 0.9 ? 'dark' : 'light';
    if (top !== tones) { tones = top; hooks.tone(top, 'light'); }
  }

  // ───────── frame ─────────
  function wake() { if (live && !raf) { last = performance.now(); raf = requestAnimationFrame(tick); } }
  function tick(now: number) {
    raf = 0; if (!live) return;
    if (pinned && --pinned < 1) { pinned = 1; if (!busy.size && q === to) { drawing(paint(), 0); words(); return; } }
    const dt = clamp((now - last) / 1000, 0.001, 0.05); last = now; clock += dt;
    if (quiet && now > quiet) { quiet = 0; const r = Math.round(to), d = to - r; to = clamp(Math.abs(d) < 0.02 ? r : heading > 0 ? Math.ceil(to - 0.14) : Math.floor(to + 0.14), 0, LAST); }   // the scroll settles on a scene
    const seg = clamp(Math.floor(q === LAST || to < q ? q - 1e-6 : q), 0, LAST - 1), rush = 1 + 1.6 * clamp(Math.abs(to - q) - 1.2, 0, 3), step = (to - q) * (1 - Math.exp(-dt * 5.5)), most = PACE[seg] * rush * dt;
    if (still) q = to; else { q += clamp(step, -most, most); if (Math.abs(to - q) < 0.0006) q = to; }
    drawing(paint(), dt); words(); hooks.progress(q / LAST);
    if (q !== to || quiet || (!still && q > 1.56 && !document.hidden) || busy.size) raf = requestAnimationFrame(tick);
  }
  const push = (delta: number) => { if (!delta) return; heading = delta > 0 ? 1 : -1; to = clamp(to + delta / LENGTH[clamp(Math.floor(delta > 0 ? to : to - 1e-6), 0, LAST - 1)], Math.max(gate[0], q - 1.6), Math.min(gate[1], q + 1.6)); quiet = performance.now() + 170; wake(); };

  addEventListener('resize', () => { size(); wake(); });
  addEventListener('pointermove', (e) => { if (e.pointerType !== 'touch') pointer = [(e.clientX / W) * 2 - 1, (e.clientY / H) * 2 - 1]; }, { passive: true });
  document.addEventListener('visibilitychange', () => wake());
  size();
  const loaded = load().catch((e) => console.error('showcase', e));
  return {
    loaded,
    /** at either end, with nothing left to play in that direction */
    done: (dir: number) => (dir > 0 ? to >= LAST && q > LAST - 0.02 : to <= 0 && q < 0.02),
    push,
    /** a finger went down (true): this swipe may move by one scene at most; a wheel is free (false) */
    grip(on: boolean) { const at = Math.round(to); gate = on ? [Math.max(0, at - 1), Math.min(LAST, at + 1)] : [0, LAST]; },
    step(dir: number) { heading = dir; quiet = 0; to = clamp(Math.round(to) + dir, 0, LAST); wake(); },
    enter(atEnd: boolean) { live = true; q = to = atEnd ? LAST : 0; tones = ''; size(); wake(); },
    rewind() { heading = -1; quiet = 0; to = 0; if (q > 1.5) q = 0; wake(); },
    leave() { live = false; cancelAnimationFrame(raf); raf = 0; },
    /** for tests: where we are and where we are going */
    at: () => [q, to],
    /** for tests and screenshots: jump straight to a place */
    seek(v: number) { q = to = clamp(v, 0, LAST); quiet = 0; pinned = 4; wake(); },
  };
}
