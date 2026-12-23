// @ts-check
import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';
import sitemap from '@astrojs/sitemap';

// Where the site lives. Defaults = GitHub Pages draft (dcheskin.github.io/fse-website).
// At launch on fse-la.com: SITE_URL=https://www.fse-la.com SITE_BASE=/ SITE_ENV=production
const SITE_URL = process.env.SITE_URL ?? 'https://dcheskin.github.io';
const SITE_BASE = process.env.SITE_BASE ?? '/fse-website';

// https://astro.build/config
export default defineConfig({
  site: SITE_URL,
  base: SITE_BASE,
  // Match Wix URL style exactly: /contact-us (no trailing slash) — keeps SEO URLs identical.
  trailingSlash: 'never',
  build: { format: 'file' },
  // Draft address that never existed on the live site; its place in the track menu is taken by Motorsport.
  redirects: { '/about': `${SITE_BASE.replace(/\/$/, '')}/` },
  integrations: [sitemap()],
  vite: {
    plugins: [tailwindcss()],
  },
});
