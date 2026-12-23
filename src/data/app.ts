// The three stops of the showcase (who FSE is, what it does). Products is the home page and tells the scroll story
// (the McLaren and our rotors);
// Motorsport and Social are still an empty stage. The store behind Purchase is separate: src/data/shop.ts, specs/10-store.md.
import { site } from '../config/site';
export type AppStop = { id: 'products' | 'motorsport' | 'social'; name: string; slug: string; docTitle: string; description: string };

export const stops: AppStop[] = [
  { id: 'products', name: 'Products', slug: '/', docTitle: 'FSE LA | Exotic Car Service & Repair in Irvine, CA', description: site.description },
  { id: 'motorsport', name: 'Motorsport', slug: '/motorsport-showcase', docTitle: 'Motorsport | FSE LA', description: 'Motorsport at FSE LA, Irvine, CA.' },
  { id: 'social', name: 'Social', slug: '/social', docTitle: 'Social | FSE LA', description: 'Follow FSE LA: Instagram, Facebook and Yelp.' },
];
