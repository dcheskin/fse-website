// The store behind Purchase: three pages. Service is still empty (owner, 2026-12-23: do not fill it until asked). Motorsport = services you pick and ask a quote for.
// Products = links to the live store. What each service covers comes from www.fse-la.com/motorsport and speed-rebel.com
// (2026-12-23), six headings merged into three; the short lines are shortened by an agent. No prices: none are published.
import { site } from '../config/site';
import { categories } from './store';

/** `href` = opens elsewhere; without it the row is something you pick. `id` keeps old links like /motorsport#fabrication working. */
export type Item = { name: string; text?: string; href?: string; id?: string };
export type Group = { name: string; items: Item[] };
export type ShopPage = { name: string; slug: string; docTitle: string; description: string; lead?: string; groups: Group[] };

const product = (slug: string) => `${site.liveUrl}/product-page/${slug}`;
const covered = ['FSE Exclusive', 'Brakes', 'New Arrivals'];

export const products: ShopPage = {
  name: 'Products', slug: '/fse-performance-shop', docTitle: 'FSE Performance Shop | FSE LA',
  description: 'FSE carbon-ceramic brakes, forged wheels, exhaust, suspension and more from FSE LA in Irvine, CA.',
  lead: 'Each one opens in our online store.',
  groups: [
    { name: 'Rotors', items: [
      { name: 'McLaren 600LT, 720S, 750S, 765LT', text: 'F1X carbon-ceramic, with hubs', href: product('mclaren-600lt-720s-750s-765lt-f1x-carbon-ceramic-rotors') },
      { name: 'McLaren 600LT, 720S, 750S, 765LT', text: 'Ultimate Racing ceramic', href: product('mclaren-720s-750s-765lt-600lt-ultimate-racing-ceramic-rotor') },
      { name: 'McLaren Senna, 620R', text: 'F1X carbon-ceramic, with hubs', href: product('mclaren-p14-f1x-rotor-ring') },
      { name: 'Porsche 992.1 GT3, GT3 RS', text: 'Ultimate Track upgrade kit', href: product('porsche-992-1-gt3-gt3rs-ultimate-track-rotor-upgrade-kit') },
      { name: 'Porsche 991.2 GT3, GT3 RS', text: 'Ultimate Track upgrade kit', href: product('porsche-991-2-gt3-gt3rs-ultimate-track-rotor-upgrade-kit') },
      { name: 'Mercedes G-Class W464, front', text: 'Carbon-ceramic upgrade kit', href: product('mercedes-benz-w464-fse-carbon-ceramic-rotor-upgrade-kit-front-axle') },
      { name: 'Mercedes G-Class W464, rear', text: 'Carbon-ceramic upgrade kit', href: product('copy-of-mercedes-benz-w464-fse-carbon-ceramic-rotor-upgrade-kit-rear-axle') },
      { name: 'Pads, hubs and all brakes', href: categories.find((c) => c.name === 'Brakes')!.href },
    ] },
    { name: 'More parts', items: categories.filter((c) => !covered.includes(c.name)) },
  ],
};

export const motorsport: ShopPage = {
  name: 'Motorsport', slug: '/motorsport', docTitle: 'Motorsport Services | FSE LA',
  description: 'Track preparation, race support and driver coaching. FSE LA motorsport services, Irvine, CA.',
  lead: 'Pick what you need and send us the list.',
  groups: [
    { name: 'Car', items: [
      { id: 'race-preparation', name: 'Race preparation', text: 'For a track day or a full season' },
      { name: 'Performance upgrades', text: 'Suspension, brakes, exhaust, cooling, wheels and tires' },
      { name: 'Track alignment', text: 'Set for your car and the way you drive' },
      { id: 'maintenance', name: 'Maintenance and inspection', text: 'Before and after every event' },
      { id: 'fabrication', name: 'Custom fabrication', text: 'Mounts, cooling, airflow, chassis' },
    ] },
    { name: 'Track support', items: [
      { id: 'trackside-support', name: 'Trackside crew', text: 'Setup, tire pressures, repairs, all weekend' },
      { id: 'transportation', name: 'Race car transport', text: 'To the track and back' },
    ] },
    { name: 'Driver', items: [
      { id: 'driver-development', name: 'Coaching', text: 'From a first track day to racing' },
      { name: 'Data review', text: 'Your laps, read with you' },
      { name: 'Private test day', text: 'The track without the traffic' },
      { name: 'Speed Rebel', text: 'Our own track day series, very few cars', href: 'https://www.speed-rebel.com' },
    ] },
  ],
};

export const service: ShopPage = {
  name: 'Service', slug: '/services', docTitle: 'Service | FSE LA',
  description: 'Service at FSE LA, Irvine, CA.',
  groups: [],
};

export const shop: ShopPage[] = [products, motorsport, service];
