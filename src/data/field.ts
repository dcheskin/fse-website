// What the dot background shows behind each page of the app, and the labels drawn on it.
// Three pictures: the circuit (Motorsport), a brake rotor (Store), the coast around the shop (Social).
// The dots themselves are drawn by src/scripts/field.ts.
import { lap } from '../lib/circuit';
import { motorsport } from './motorsport';

/** Where the six motorsport areas sit on the lap (nearest point to x, y; in lap order from the start line) and which side the name goes. */
const places: [number, number, 'r' | 'l' | 't' | 'b'][] = [[330, 404, 't'], [24, 300, 'l'], [150, 180, 't'], [520, 34, 't'], [655, 236, 'b'], [986, 170, 'r']];
const nearest = (x: number, y: number) => lap.reduce((best, p, k) => (Math.hypot(p[0] - x, p[1] - y) < Math.hypot(lap[best][0] - x, lap[best][1] - y) ? k : best), 0);
export const waypoints = motorsport.areas.map((a, i) => { const at = nearest(places[i][0], places[i][1]); return { id: a.id, name: a.name, at, side: places[i][2], x: lap[at][0], y: lap[at][1] }; });

// ── The coast. The height map (src/assets/img/socal-height.png) is baked by tools/dot-map/bake.py; these are its corners.
export const coast = { west: -118.8501, east: -116.90002, north: 34.25041, south: 32.5005, w: 532, h: 572 };
const merc = (lat: number) => Math.asinh(Math.tan((lat * Math.PI) / 180));
/** Longitude/latitude to a point on the height map. */
export const onCoast = (lon: number, lat: number): [number, number] => [
  +(((lon - coast.west) / (coast.east - coast.west)) * coast.w).toFixed(2),
  +(((merc(coast.north) - merc(lat)) / (merc(coast.north) - merc(coast.south))) * coast.h).toFixed(2),
];
/** Kilometres per point of the height map, at the latitude of the shop. */
export const kmPerPoint = ((coast.east - coast.west) * 111.32 * Math.cos((33.7 * Math.PI) / 180)) / coast.w;

/** The shop: 16751 Noyes Ave, Irvine (placed to the nearest few hundred metres, which is finer than one dot). */
export const shop = onCoast(-117.851, 33.699);
/** `wide` = shown on wide screens only (no room on a phone). */
const town = (name: string, lon: number, lat: number, side: 'r' | 'l' | 't' | 'b' = 'r', wide = false) => { const [x, y] = onCoast(lon, lat); return { name, x, y, side, wide }; };
export const towns = [
  town('Long Beach', -118.19, 33.77, 't'),
  town('Huntington Beach', -118.0, 33.66, 'l'),
  town('Newport Beach', -117.93, 33.615, 'l'),
  town('Laguna Beach', -117.783, 33.542, 'l'),
  town('Santa Ana Mountains', -117.56, 33.72, 't', true),
  town('Catalina', -118.42, 33.39, 'b'),
];
/** The part of the coast that must fit on screen: wide screens, phones. [west, north] to [east, south]. */
const box = (w: number, n: number, e: number, s: number) => { const a = onCoast(w, n), b = onCoast(e, s); return [a[0], a[1], b[0] - a[0], b[1] - a[1]]; };
export const coastView = { wide: box(-118.3, 33.92, -117.48, 33.45), phone: box(-118.06, 33.84, -117.66, 33.5) };
