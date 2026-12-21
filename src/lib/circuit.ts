// The little race circuit at the bottom of the app pages: straights joined by round corners,
// cut into 400 equal steps so "how far round the lap" is simply a number from 0 to 400.
// It runs clockwise from the start line. Drawn in a 1000 x 420 box. Not a real circuit.
export const STEPS = 400;
export type Pt = [number, number];
const corners: [number, number, number][] = [ // x, y, corner radius
  [40, 404, 78], [16, 232, 60], [150, 168, 46], [318, 262, 52], [404, 66, 62], [628, 14, 56],
  [566, 206, 50], [742, 266, 50], [812, 96, 54], [968, 50, 62], [992, 262, 70], [880, 404, 90],
];
const START: Pt = [742, 404];
const dist = (a: Pt, b: Pt) => Math.hypot(a[0] - b[0], a[1] - b[1]);

function outline(): Pt[] {
  const out: Pt[] = [];
  corners.forEach(([bx, by, r], i) => {
    const a = corners[(i + corners.length - 1) % corners.length], c = corners[(i + 1) % corners.length];
    const dir = (x: number, y: number) => { const d = Math.hypot(x - bx, y - by); return [(x - bx) / d, (y - by) / d, d]; };
    const ua = dir(a[0], a[1]), uc = dir(c[0], c[1]);
    const half = Math.acos(Math.max(-1, Math.min(1, ua[0] * uc[0] + ua[1] * uc[1]))) / 2;
    const t = Math.min(r / Math.tan(half), ua[2] * 0.48, uc[2] * 0.48), w = Math.sin(half);
    for (let k = 0; k <= 40; k++) {
      const s = k / 40, q0 = (1 - s) ** 2, q1 = 2 * s * (1 - s) * w, q2 = s * s, d = q0 + q1 + q2;
      out.push([(q0 * (bx + ua[0] * t) + q1 * bx + q2 * (bx + uc[0] * t)) / d, (q0 * (by + ua[1] * t) + q1 * by + q2 * (by + uc[1] * t)) / d]);
    }
  });
  return out;
}
function resample(pts: Pt[]): Pt[] {
  const len = [0];
  pts.forEach((p, i) => len.push(len[i] + dist(p, pts[(i + 1) % pts.length])));
  const total = len[pts.length];
  let i = 0;
  return Array.from({ length: STEPS }, (_, k) => {
    const s = (total * k) / STEPS;
    while (len[i + 1] < s) i++;
    const f = (s - len[i]) / (len[i + 1] - len[i] || 1), a = pts[i], b = pts[(i + 1) % pts.length];
    return [+(a[0] + (b[0] - a[0]) * f).toFixed(1), +(a[1] + (b[1] - a[1]) * f).toFixed(1)] as Pt;
  });
}
const nearest = (pts: Pt[], p: Pt) => pts.reduce((best, q, k) => (dist(q, p) < dist(pts[best], p) ? k : best), 0);
const raw = resample(outline());
const s0 = nearest(raw, START);
export const lap: Pt[] = [...raw.slice(s0), ...raw.slice(0, s0)];
/** Where each page sits on the lap, in the order of src/data/app.ts: Motorsport on the start line, then Store, Social, Services. */
export const stopsAt: number[] = [0, nearest(lap, [318, 240]), nearest(lap, [812, 110]), nearest(lap, [992, 262])];
export const lapPath = `M${lap.map(([x, y]) => `${x} ${y}`).join('L')}Z`;
