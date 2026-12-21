// The four pages of the app: Motorsport, Store, Social, Services. Each is a title, a line of text and a list over
// a background drawn in dots (src/data/field.ts). Same addresses as the live site, so Google rankings carry over.
import { site } from '../config/site';
import { motorsport } from './motorsport';
import { categories } from './store';
import { tuneUp, collision, detailing } from './services';
import { waypoints } from './field';
import { carPoints } from '../lib/car';

export type AppItem = { name: string; href: string; id?: string; note?: string; external?: boolean };
export type AppStop = { id: string; name: string; slug: string; docTitle: string; description: string; title: string; text: string; scene: 'track' | 'rotor' | 'coast' | 'car'; items: AppItem[]; big?: boolean };

export const stops: AppStop[] = [
  {
    id: 'motorsport', name: 'Motorsport', slug: '/motorsport', docTitle: 'Motorsport Services | FSE LA',
    description: 'Track preparation, race support and FSE-developed parts. FSE LA motorsport services, Irvine, CA.',
    title: 'Performance without compromise', text: 'From race car preparation and performance upgrades to trackside support and vehicle transportation.',
    scene: 'track', items: motorsport.areas.map((a) => ({ name: a.name, href: `/motorsport#${a.id}`, id: a.id })),
  },
  {
    id: 'store', name: 'Store', slug: '/fse-performance-shop', docTitle: 'FSE Performance Shop | FSE LA',
    description: 'FSE carbon-ceramic brakes, forged wheels, exhaust, suspension and more from FSE LA in Irvine, CA.',
    title: 'Parts we fit in our own shop', text: 'Carbon-ceramic rotors developed in-house, plus wheels, exhaust and suspension.',
    scene: 'rotor', items: categories.map((c) => ({ name: c.name, href: c.href, external: true })),
  },
  {
    id: 'social', name: 'Social', slug: '/social', docTitle: 'Social | FSE LA',
    description: 'Follow FSE LA: Instagram, Facebook and Yelp.',
    title: 'Follow the cars through the shop', text: 'New builds, race days and parts, posted from our shop in Irvine.',
    scene: 'coast', big: true, items: [
      { name: 'Instagram', note: '@fse_la', href: site.instagram, external: true },
      { name: 'Facebook', note: 'FSE LA', href: site.facebook, external: true },
      { name: 'Yelp', note: 'Reviews', href: site.yelp, external: true },
    ],
  },
  {
    id: 'services', name: 'Services', slug: '/services', docTitle: 'Car Repair, Collision & Detailing in Irvine | FSE LA',
    description: 'Maintenance, mechanical repair, collision repair, detailing and paint protection at FSE LA in Irvine, CA.',
    title: 'Service, repair and protection', text: 'Maintenance and mechanical repair, collision work, detailing and paint protection, all in our Irvine shop.',
    scene: 'car', big: true, items: [
      { name: 'Tune-up & mechanical', href: '/services#tune-up', id: 'tune-up' },
      { name: 'Collision repair', href: '/services#collision', id: 'collision' },
      { name: 'Detailing & protection', href: '/services#detailing', id: 'detailing' },
    ],
  },
];
export const stopIndex = (id: string) => stops.findIndex((s) => s.id === id);

/** The pages one level down: the six motorsport areas and the three services. `focus` = the part of the picture to zoom into. */
export type AppArea = { id: string; stop: number; name: string; title: string; body: string; items: { name: string; href?: string }[]; focus: number[]; quote?: boolean };
const service = (id: string, page: typeof tuneUp, n: number): AppArea => ({
  id, stop: stopIndex('services'), name: page.tileTitle, title: page.tileTitle, body: page.sub, quote: true, focus: carPoints[n].focus,
  items: page.blocks.map((b) => ({ name: b.title, href: `${page.slug}#${b.id}` })),
});
export const areas: AppArea[] = [
  ...motorsport.areas.map((a, i) => ({ id: a.id, stop: 0, name: a.name, title: a.title, body: a.body, items: a.items.map((name) => ({ name })), focus: [waypoints[i].x - 215, waypoints[i].y - 125, 430, 250] })),
  service('tune-up', tuneUp, 0), service('collision', collision, 1), service('detailing', detailing, 2),
];
