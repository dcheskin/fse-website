// The big menu: five sections on the left, each opens groups of photo cards on the right.
import { photos, type Photo } from './photos';
import { tuneUp, collision, detailing } from './services';
import { mclaren, porsche, europeanExotics } from './specialists';
import { posts } from './journal';
import { categories, storeLinks } from './store';

export type MenuCard = { title: string; pill: string; href: string; photo: Photo };
export type MenuGroup = { title: string; cards: MenuCard[] };
export type MenuSection = { label: string; href: string; groups: MenuGroup[] };

const catHref = (name: string) => categories.find((c) => c.name === name)!.href;

export const menu: MenuSection[] = [
  { label: 'Service', href: tuneUp.slug, groups: [
    { title: tuneUp.title, cards: [
      { title: 'Routine maintenance', pill: 'Scheduled Factory Maintenance', href: `${tuneUp.slug}#routine-maintenance`, photo: photos.mechanical },
      { title: 'Brake & mechanical repair', pill: 'Brake Pads & Rotors', href: `${tuneUp.slug}#brake-mechanical-repair`, photo: photos.brakeCmm },
      { title: 'Tire services', pill: 'New Tire Installation', href: `${tuneUp.slug}#tire-services`, photo: photos.wheelRoad },
    ] },
    { title: 'Collision center', cards: [
      { title: 'Frame & structural repair', pill: 'Computerized Frame Measuring', href: `${collision.slug}#frame-structural-repair`, photo: photos.collision },
      { title: 'Premium paint & refinishing', pill: 'PPG · Glasurit', href: `${collision.slug}#paint-refinishing`, photo: photos.detailing },
    ] },
    { title: 'Detailing & vehicle protection', cards: [
      { title: 'Paint correction', pill: 'Multi-Stage Paint Correction', href: `${detailing.slug}#paint-correction`, photo: photos.detailing },
      { title: 'Ceramic coating', pill: 'Long-Term Paint Protection', href: `${detailing.slug}#ceramic-coating`, photo: photos.wheelRoad },
    ] },
  ] },
  { label: 'Specialists', href: mclaren.slug, groups: [
    { title: 'McLaren', cards: [{ title: mclaren.title, pill: 'P1 · W1 certified technicians', href: mclaren.slug, photo: photos.mechanical }] },
    { title: 'Porsche', cards: [{ title: 'Porsche service center', pill: 'Dealer-level PIWIS diagnostics', href: porsche.slug, photo: photos.garage }] },
    { title: 'European exotics', cards: [{ title: 'European luxury & exotic specialists', pill: 'Ferrari · Lamborghini · Aston Martin · Bentley', href: europeanExotics.slug, photo: photos.detailing }] },
  ] },
  { label: 'Motorsport', href: '/motorsport', groups: [
    { title: 'Race preparation', cards: [
      { title: 'Performance upgrades & race preparation', pill: 'Track-Day Vehicle Preparation', href: '/motorsport#race-preparation', photo: photos.motorsport },
      { title: 'Trackside support', pill: 'Race Weekend Technical Support', href: '/motorsport#trackside-support', photo: photos.track },
    ] },
    { title: 'Driver development', cards: [{ title: 'Driver development', pill: 'Performance Driving Techniques', href: '/motorsport#driver-development', photo: photos.track }] },
    { title: 'Transportation, maintenance, fabrication', cards: [
      { title: 'Race car transportation', pill: 'Track Transportation', href: '/motorsport#transportation', photo: photos.motorsport },
      { title: 'Custom fabrication', pill: 'Custom Performance Solutions', href: '/motorsport#fabrication', photo: photos.wheelShop },
    ] },
  ] },
  { label: 'Store', href: '/fse-performance-shop', groups: [
    { title: 'FSE Exclusive', cards: [
      { title: 'Carbon-ceramic brakes', pill: 'In-house manufacturing', href: storeLinks.brakes, photo: photos.rotorRed },
      { title: 'Forged wheel shop', pill: 'Factory direct', href: storeLinks.wheels, photo: photos.wheelShop },
    ] },
    { title: 'Exhaust, suspension & alignment', cards: [
      { title: 'Exhaust', pill: 'Shop now', href: catHref('Exhaust'), photo: photos.mechanical },
      { title: 'Suspension & Alignment', pill: 'Shop now', href: catHref('Suspension & Alignment'), photo: photos.wheelOffroad },
    ] },
    { title: 'All products', cards: [{ title: 'FSE performance shop', pill: 'All Products', href: '/fse-performance-shop', photo: photos.brakeCnc }] },
  ] },
  { label: 'Journal', href: '/blog', groups: [
    { title: 'Shop news', cards: posts.slice(0, 2).map((p) => ({ title: p.title, pill: p.meta, href: p.href, photo: p.photo })) },
    { title: 'All stories', cards: [{ title: 'Journal', pill: 'From the shop', href: '/blog', photo: photos.garage }] },
  ] },
];
