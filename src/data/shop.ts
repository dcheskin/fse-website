// The two words under Purchase. Empty on purpose (owner, 2026-12-23): the buttons do nothing yet and the pages are blank.
// The first version of the pages (service list, rotor list) is in Git: commit 3e8d184. See specs/10-store.md.
export type ShopPage = { name: string; slug: string; docTitle: string; description: string };

export const products: ShopPage = { name: 'Products', slug: '/fse-performance-shop', docTitle: 'FSE Performance Shop | FSE LA', description: 'FSE carbon-ceramic brakes, forged wheels, exhaust, suspension and more from FSE LA in Irvine, CA.' };
export const motorsport: ShopPage = { name: 'Motorsport', slug: '/motorsport', docTitle: 'Motorsport Services | FSE LA', description: 'Track preparation, race support and driver coaching. FSE LA motorsport services, Irvine, CA.' };
export const shop: ShopPage[] = [products, motorsport];
