// Builds links that work both on GitHub Pages (/fse-website/...) and on fse-la.com (/...).
// Always use url('/contact-us') instead of writing href="/contact-us" by hand.
export function url(path = '/'): string {
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  if (/^(https?:|mailto:|tel:|#)/.test(path)) return path;
  const clean = path.startsWith('/') ? path : `/${path}`;
  return `${base}${clean}` || '/';
}
