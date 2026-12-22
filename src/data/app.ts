// The four stops of the app. The pages are empty on purpose (owner, 2026-12-21): the showcase and the shop pages come
// next, see specs/07-nardo-stage.md. Same addresses as the live site, so Google rankings carry over.
export type AppStop = { id: 'motorsport' | 'store' | 'social' | 'services'; name: string; slug: string; docTitle: string; description: string };

export const stops: AppStop[] = [
  { id: 'motorsport', name: 'Motorsport', slug: '/motorsport', docTitle: 'Motorsport Services | FSE LA', description: 'Track preparation, race support and FSE-developed parts. FSE LA motorsport services, Irvine, CA.' },
  { id: 'store', name: 'Store', slug: '/fse-performance-shop', docTitle: 'FSE Performance Shop | FSE LA', description: 'FSE carbon-ceramic brakes, forged wheels, exhaust, suspension and more from FSE LA in Irvine, CA.' },
  { id: 'social', name: 'Social', slug: '/social', docTitle: 'Social | FSE LA', description: 'Follow FSE LA: Instagram, Facebook and Yelp.' },
  { id: 'services', name: 'Services', slug: '/services', docTitle: 'Car Repair, Collision & Detailing in Irvine | FSE LA', description: 'Maintenance, mechanical repair, collision repair, detailing and paint protection at FSE LA in Irvine, CA.' },
];
export const stopIndex = (id: AppStop['id']) => stops.findIndex((s) => s.id === id);
