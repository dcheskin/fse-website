// Store categories. The shop itself still runs on the live site, so each one opens there.
// Names and links are taken from the store menu on www.fse-la.com (2026-12-14).
import { site } from '../config/site';

const cat = (slug: string) => `${site.liveUrl}/category/${slug}`;

export const storeLinks = {
  all: cat('all-products'),
  brakes: cat('braking-system'),
  wheels: cat('wheels'),
};

export const categories: { name: string; href: string }[] = [
  { name: 'FSE Exclusive', href: cat('fse-exclusive') },
  { name: 'Brakes', href: cat('braking-system') },
  { name: 'Wheels', href: cat('wheels') },
  { name: 'Exhaust', href: cat('ipe-exhaust') },
  { name: 'Suspension & Alignment', href: cat('suspension-components') },
  { name: 'Body & Exterior', href: cat('body-exterior') },
  { name: 'Skid Plates', href: cat('skid-plates') },
  { name: 'Pakelo Lubricants', href: cat('oil') },
  { name: 'New Arrivals', href: cat('new-arrivals') },
  { name: 'All Products', href: cat('all-products') },
];
