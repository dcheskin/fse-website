// The three stops of the showcase (who FSE is, what it does). Motorsport is the home page and tells the scroll story;
// About and Social are still an empty stage. The store behind Purchase is separate: src/data/shop.ts, specs/10-store.md.
import { site } from '../config/site';
export type AppStop = { id: 'motorsport' | 'about' | 'social'; name: string; slug: string; docTitle: string; description: string };

export const stops: AppStop[] = [
  { id: 'motorsport', name: 'Motorsport', slug: '/', docTitle: 'FSE LA | Exotic Car Service & Repair in Irvine, CA', description: site.description },
  { id: 'about', name: 'About', slug: '/about', docTitle: 'About | FSE LA', description: 'Who we are and what we do. FSE LA, Irvine, CA.' },
  { id: 'social', name: 'Social', slug: '/social', docTitle: 'Social | FSE LA', description: 'Follow FSE LA: Instagram, Facebook and Yelp.' },
];
