// Top navigation. Links not built yet point to the live Wix site so nothing is a dead end.
import { site } from './site';

export type NavItem = { label: string; href: string; external?: boolean };

export const nav: NavItem[] = [
  { label: 'Service', href: `${site.liveUrl}/tune-up-mechanical-services`, external: true },
  { label: 'Collision', href: `${site.liveUrl}/automotivecollisionrepair`, external: true },
  { label: 'Specialists', href: `${site.liveUrl}/mclaren`, external: true },
  { label: 'Motorsport', href: `${site.liveUrl}/motorsport`, external: true },
  { label: 'Store', href: `${site.liveUrl}/fse-performance-shop`, external: true },
  { label: 'Blog', href: `${site.liveUrl}/blog`, external: true },
  { label: 'Contact', href: '/contact-us' },
];
