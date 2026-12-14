// Journal posts. Until the blog moves over, each one opens the article on the live site.
// Titles and excerpts are taken from www.fse-la.com/blog (2026-12-14).
import { photos, type Photo } from './photos';
import { site } from '../config/site';

export type Post = { title: string; excerpt: string; meta: string; href: string; photo: Photo };

export const posts: Post[] = [
  { title: 'Why We Developed Front and Rear Carbon-Ceramic Rotors for the Mercedes-AMG G 63', meta: '2 min read', photo: photos.rotorCold,
    excerpt: 'This project started with a request from a G 63 owner who wanted to upgrade the brakes at all four corners while keeping the factory calipers.',
    href: `${site.liveUrl}/post/why-we-developed-front-and-rear-carbon-ceramic-rotors-for-the-mercedes-amg-g-63` },
  { title: 'The story behind our Aero Racing wheels', meta: 'Dec 1', photo: photos.wheelShop,
    excerpt: 'Our philosophy is simple. Build something that people who know what they’re doing will want to use.',
    href: `${site.liveUrl}/post/the-story-behind-our-aero-racing-wheels` },
  { title: 'Why We Tested Two Rows of Cooling Vents in a Carbon-Ceramic Rotor', meta: 'Shop news', photo: photos.brakeCmm,
    excerpt: 'Take a look at the edge of the rotor in the photo. See those two rows of openings? Those are the cooling passages.',
    href: `${site.liveUrl}/post/why-we-tested-two-rows-of-cooling-vents-in-a-carbon-ceramic-rotor` },
  { title: 'FSE Carbon-Ceramic Brake Development for McLaren 720S, 750S and 765LT: Testing Near 1,470°F (800°C)', meta: 'Sep 10 · 3 min read', photo: photos.rotorRed,
    excerpt: 'How we developed and track-tested FSE carbon-ceramic rotors for the McLaren 720S, 750S and 765LT, with temperature data from sessions near 1,470°F (800°C).',
    href: `${site.liveUrl}/post/fse-carbon-ceramic-brake-development-for-mclaren-720s-750s-and-765lt-testing-near-1-470-f-800-c` },
];
