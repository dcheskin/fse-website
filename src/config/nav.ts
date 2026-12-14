// Top navigation. Every item is a page of this site; `match` lists the pages that light the item up.
export type NavItem = { label: string; href: string; match: string[] };

export const nav: NavItem[] = [
  { label: 'Service', href: '/tune-up-mechanical-services', match: ['/tune-up-mechanical-services', '/automotivecollisionrepair', '/detailing-vehicle-protection'] },
  { label: 'Specialists', href: '/mclaren', match: ['/mclaren', '/porsche', '/european-exotics'] },
  { label: 'Motorsport', href: '/motorsport', match: ['/motorsport'] },
  { label: 'Store', href: '/fse-performance-shop', match: ['/fse-performance-shop'] },
  { label: 'Journal', href: '/blog', match: ['/blog'] },
];
