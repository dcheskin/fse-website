// The car behind the Services page, drawn from the side: a generic low mid-engined shape, not a specific make.
// 100 units = 1 metre, nose to the right, ground at y = 0 (up is negative).
export const wheels = [{ x: 88, r: 35 }, { x: 353, r: 34 }];
const arch = (x: number, r: number, lift: number) => `L${x + r} ${-lift}A${r} ${r} 0 1 0 ${x - r} ${-lift}`;
/** Outline of the body, with the wheel arches cut out. */
export const body = `M16 -30C9 -42 9 -58 17 -72L3 -89C38 -90 68 -92 98 -98C130 -108 162 -118 204 -118C246 -118 276 -101 308 -83C324 -81 336 -84 354 -83C396 -80 432 -58 452 -33L459 -19L440 -12L416 -12${arch(353, 41, 18)}L300 -11L140 -11${arch(88, 42, 18)}L30 -22Z`;
/** Side window. */
export const glass = 'M146 -91C164 -103 184 -109 208 -109C238 -108 262 -97 288 -82C252 -79 200 -80 146 -91Z';
/** Lines on the body. The first four are enough on a phone. */
export const seams = [
  'M290 -79C300 -58 297 -34 284 -13', 'M188 -81C176 -60 178 -36 194 -13',
  'M300 -56C256 -42 212 -40 158 -52', 'M396 -66C414 -62 430 -52 440 -42C422 -44 406 -52 396 -66Z',
  'M184 -66C170 -72 156 -72 146 -66C154 -58 158 -50 158 -40C168 -40 176 -44 180 -48',
  'M20 -78C60 -84 104 -84 146 -91', 'M12 -66L40 -68', 'M414 -30C428 -33 444 -31 456 -26',
];
/** The three services on the car: point and the part to zoom into. Order as in src/data/app.ts. */
export const carPoints: { x: number; y: number; focus: number[] }[] = [
  { x: 84, y: -95, focus: [-20, -160, 250, 170] },
  { x: 418, y: -62, focus: [262, -150, 215, 160] },
  { x: 240, y: -114, focus: [105, -160, 250, 170] },
];
