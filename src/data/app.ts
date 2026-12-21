// The three pages of the app: Motorsport, Store, Social. Each is a title, a line of text and a list over
// a background drawn in dots (src/data/field.ts). Same addresses as the live site, so Google rankings carry over.
import { site } from '../config/site';
import { motorsport } from './motorsport';
import { categories } from './store';

export type AppItem = { name: string; href: string; id?: string; note?: string; external?: boolean };
export type AppStop = { id: string; name: string; slug: string; docTitle: string; description: string; title: string; text: string; scene: 'track' | 'rotor' | 'coast'; items: AppItem[]; big?: boolean };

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
];
export const areas = motorsport.areas;
