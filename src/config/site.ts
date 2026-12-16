// Single source of truth for business facts.
// Change a phone number or hours HERE, and every page updates.
// Source: live www.fse-la.com, verified 2026-12-14.

export const site = {
  name: 'FSE LA',
  legalName: 'Fancy Speed Distribution Inc. dba FSE LA',
  tagline: 'Passion in every detail · Professionalism in every mile',
  description:
    'Exotic car service and performance repair in Irvine, CA. McLaren, Porsche, Ferrari and Lamborghini maintenance, collision repair, detailing and track prep.',
  phone: '949-304-6950',
  phoneHref: 'tel:+19493046950',
  emailService: 'info@fse-la.com',
  emailSales: 'sales@fse-la.com',
  address: {
    street: '16751 Noyes Ave',
    city: 'Irvine',
    region: 'CA',
    postalCode: '92606',
    country: 'US',
  },
  hours: [
    { days: 'Mon – Fri', time: '10am – 6pm' },
    { days: 'Sat – Sun', time: 'Closed' },
  ],
  barLicense: 'ARD 297767',
  warranty: '12 months / 10,000 miles',
  instagram: 'https://www.instagram.com/fse_la/',
  facebook: 'https://www.facebook.com/profile.php?id=100086965931567',
  yelp: 'https://www.yelp.com/biz/fse-la-complete-auto-center-irvine-2',
  // Live site that this draft will eventually replace.
  liveUrl: 'https://www.fse-la.com',
} as const;

// Draft mode = everything except the real production launch.
// Draft pages carry "noindex" so Google never confuses them with the live site.
export const isProduction = import.meta.env.SITE_ENV === 'production';
