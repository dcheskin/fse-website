// The three pages of the app: Motorsport, Store, Social. Each is one full-screen photo with a title,
// a line of text and a list. Same addresses as the live site, so Google rankings carry over.
import { site } from '../config/site';
import { motorsport } from './motorsport';
import { categories } from './store';
import type { PhotoKey } from './photos';

export type AppItem = { name: string; href: string; photo: PhotoKey; note?: string; external?: boolean };
export type AppStop = { id: string; name: string; slug: string; docTitle: string; description: string; title: string; text: string; photo: PhotoKey; items: AppItem[]; big?: boolean };

const areaPhoto: Record<string, PhotoKey> = {
  'race-preparation': 'gt3Cup', 'trackside-support': 'motorsport', 'driver-development': 'track',
  transportation: 'motorsport', maintenance: 'mechanical', fabrication: 'brakeCnc',
};
const categoryPhoto: Record<string, PhotoKey> = {
  'FSE Exclusive': 'brakeCmm', Brakes: 'caliper', Wheels: 'wheelCut', Exhaust: 'exhaust', 'Suspension & Alignment': 'wheelShop',
  'Body & Exterior': 'gt3', 'Skid Plates': 'garage', 'Pakelo Lubricants': 'mechanical', 'New Arrivals': 'wheelRoad', 'All Products': 'caliper',
};

export const stops: AppStop[] = [
  {
    id: 'motorsport', name: 'Motorsport', slug: '/motorsport', docTitle: 'Motorsport Services | FSE LA',
    description: 'Track preparation, race support and FSE-developed parts. FSE LA motorsport services, Irvine, CA.',
    title: 'Performance without compromise', text: 'From race car preparation and performance upgrades to trackside support and vehicle transportation.',
    photo: 'gt3Cup', items: motorsport.areas.map((a) => ({ name: a.name, href: `/motorsport#${a.id}`, photo: areaPhoto[a.id] })),
  },
  {
    id: 'store', name: 'Store', slug: '/fse-performance-shop', docTitle: 'FSE Performance Shop | FSE LA',
    description: 'FSE carbon-ceramic brakes, forged wheels, exhaust, suspension and more from FSE LA in Irvine, CA.',
    title: 'Parts we fit in our own shop', text: 'Carbon-ceramic rotors developed in-house, plus wheels, exhaust and suspension.',
    photo: 'caliper', items: categories.map((c) => ({ name: c.name, href: c.href, photo: categoryPhoto[c.name], external: true })),
  },
  {
    id: 'social', name: 'Social', slug: '/social', docTitle: 'Social | FSE LA',
    description: 'Follow FSE LA: Instagram, Facebook and Yelp.',
    title: 'Follow the cars through the shop', text: 'New builds, race days and parts, posted from our shop in Irvine.',
    photo: 'mechanical', big: true, items: [
      { name: 'Instagram', note: '@fse_la', href: site.instagram, photo: 'detailing', external: true },
      { name: 'Facebook', note: 'FSE LA', href: site.facebook, photo: 'motorsport', external: true },
      { name: 'Yelp', note: 'Reviews', href: site.yelp, photo: 'garage', external: true },
    ],
  },
];
export const areas = motorsport.areas.map((a) => ({ ...a, photo: areaPhoto[a.id] }));
