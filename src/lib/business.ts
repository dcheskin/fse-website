import { site } from '../config/site';

// Structured data so Google understands this is a local auto repair business.
export const localBusiness = {
  '@context': 'https://schema.org',
  '@type': 'AutoRepair',
  name: site.name,
  legalName: site.legalName,
  description: site.description,
  url: site.liveUrl,
  telephone: `+1-${site.phone}`,
  email: site.emailService,
  address: {
    '@type': 'PostalAddress',
    streetAddress: site.address.street,
    addressLocality: site.address.city,
    addressRegion: site.address.region,
    postalCode: site.address.postalCode,
    addressCountry: site.address.country,
  },
  openingHoursSpecification: [
    {
      '@type': 'OpeningHoursSpecification',
      dayOfWeek: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'],
      opens: '10:00',
      closes: '18:00',
    },
  ],
  sameAs: [site.instagram],
};
