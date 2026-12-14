// Copy for the three specialist pages. Text is taken from the live www.fse-la.com pages (2026-12-14).
import { photos, type Photo } from './photos';
import { site } from '../config/site';

export type Fact = { value: string; label: string };
export type SpecialistPage = {
  slug: string;
  name: string;
  metaTitle: string;
  metaDescription: string;
  photo: Photo;
  eyebrow: string;
  title: string;
  sub: string;
  facts: Fact[];
  aboutEyebrow: string;
  aboutTitle: string;
  paragraphs: string[];
  list?: { label: string; items: string[] };
  features?: { title: string; body: string }[];
  cta: { title: string; text: string };
  /** One line shown on links to this page. */
  teaser: string;
};

const shopFacts: Fact[] = [
  { value: '20+', label: 'Years of experience' },
  { value: `${site.address.city}, ${site.address.region}`, label: 'Orange County shop' },
  { value: '12 mo', label: '/ 10,000 mi repair warranty' },
  { value: 'BAR', label: `Licensed · ${site.barLicense}` },
];

export const mclaren: SpecialistPage = {
  slug: '/mclaren',
  name: 'McLaren',
  metaTitle: 'McLaren Service & Repair in Irvine, CA | FSE LA',
  metaDescription: 'Factory-trained McLaren specialists, OEM parts and FSE-engineered upgrades in Irvine, CA. Call us or request a free quote.',
  photo: photos.mechanical,
  eyebrow: "Irvine's performance experts",
  title: 'McLaren performance, perfected.',
  sub: 'Racing DNA. Expert care.',
  facts: [
    { value: '20+', label: 'Years of experience' },
    { value: 'P1 · W1', label: 'Certified technicians' },
    { value: '12 mo', label: '/ 10,000 mi repair warranty' },
    { value: 'BAR', label: `Licensed · ${site.barLicense}` },
  ],
  aboutEyebrow: 'McLaren specialist in Orange County',
  aboutTitle: 'We approach every McLaren as a complete, integrated system.',
  paragraphs: [
    'At FSE LA, our McLaren expertise goes far beyond routine maintenance. It is built through high-mileage ownership, intensive track use, and years of hands-on experience across the entire McLaren range—from early road cars to the latest models, including the Senna GTR.',
    'Our team includes P1- and W1-certified technicians with more than 20 years of professional automotive repair experience and over a decade dedicated specifically to McLaren vehicles.',
    'Our goal is not simply to return your McLaren in “good condition.” We restore and prepare every vehicle to factory-level, road- and track-ready condition—reliable, precise, and performing exactly as it was designed to perform.',
  ],
  list: { label: 'What we do on McLarens', items: ['Annual maintenance', 'Driver-specific track alignment', 'Hydraulic suspension rebuilding', 'P1 high-voltage battery modernization', 'Advanced BCM, ECU, and TCU programming'] },
  cta: { title: 'Book your McLaren service in Irvine', text: 'Factory-trained McLaren specialists, OEM parts and FSE-engineered upgrades. Call us or request a free quote.' },
  teaser: 'Racing DNA. Expert care.',
};

export const porsche: SpecialistPage = {
  slug: '/porsche',
  name: 'Porsche',
  metaTitle: 'Porsche Service Center in Irvine | FSE LA',
  metaDescription: 'From routine service to track preparation, our Porsche specialists in Orange County are ready to help. Call us or request a free quote.',
  photo: photos.garage,
  eyebrow: "Irvine's premier Porsche service center",
  title: 'There is no substitute.',
  sub: 'Street | Luxury | Race | Modern | Classic',
  facts: shopFacts,
  aboutEyebrow: 'Your Porsche specialists',
  aboutTitle: 'Your Porsche deserves better than generic treatment. It deserves us.',
  paragraphs: [
    'Passion for Porsche runs through our veins at FSE. From routine service to building complete track weapons, we treat every Porsche that enters our garage with care and pride.',
    "Our team doesn't just fix Porsches—we live and breathe them. Armed with dealer-level PIWIS diagnostic equipment and decades of hands-on expertise, we deliver the precision your Stuttgart masterpiece demands without the dealership premium.",
    "Whether you're tracking a GT3 on weekends or commuting in your Macan, we speak your language. Because Porsche ownership isn't just about transportation—it's about the experience. And that experience deserves nothing less than obsessive attention to detail.",
  ],
  features: [
    { title: 'Transparent pricing', body: 'No surprises, no hidden fees, and no unnecessary upsells. Before any work begins, we provide a clear and detailed estimate outlining all recommended services and associated costs. You will know exactly what to expect, allowing you to make informed decisions with confidence.' },
    { title: 'Repair warranty', body: 'We stand behind the quality of our workmanship. All qualifying repairs are backed by our 12-Month / 10,000-Mile Limited Warranty (whichever comes first), providing peace of mind long after your vehicle leaves our facility.' },
    { title: 'Complimentary multi-point vehicle health inspection', body: "Every service includes a comprehensive vehicle health assessment performed by our experienced technicians. We inspect critical mechanical, electrical, suspension, braking, and safety-related systems and provide a detailed report on your vehicle's overall condition." },
  ],
  cta: { title: 'Book your Porsche service in Irvine', text: 'From routine service to track preparation, our Porsche specialists in Orange County are ready to help. Call us or request a free quote.' },
  teaser: 'There is no substitute.',
};

export const europeanExotics: SpecialistPage = {
  slug: '/european-exotics',
  name: 'European exotics',
  metaTitle: 'European Exotic Car Specialists in Orange County | FSE LA',
  metaDescription: 'Ferrari, Lamborghini, Audi, BMW, Mercedes-AMG and more, serviced by specialists in Irvine, CA. Call us or request a free quote.',
  photo: photos.detailing,
  eyebrow: 'Orange County’s premier European luxury & exotic specialists',
  title: 'Expert care for exceptional automobiles',
  sub: 'Ferrari, Lamborghini, Aston Martin, Bentley, and beyond.',
  facts: shopFacts,
  aboutEyebrow: 'Your European exotic specialists',
  aboutTitle: 'From scheduled maintenance to full track builds.',
  paragraphs: [
    'European exotics demand more than routine service—they demand specialists who understand what these machines were built to do. At FSE, our team brings track-tested expertise to Ferrari, Lamborghini, Aston Martin, Bentley, and beyond, combining factory-level diagnostics with hands-on performance experience. From scheduled maintenance to full track builds, we deliver the precision your European masterpiece deserves, at a fair price.',
    'European performance vehicles demand specialized knowledge, advanced equipment, and meticulous workmanship. At FSE LA, we combine experienced technicians, premium materials, and transparent communication to provide maintenance, collision repair, performance upgrades, and vehicle protection you can trust.',
  ],
  list: { label: 'Why choose FSE LA', items: ['Specialized European Vehicle Experience', 'Advanced Diagnostic Equipment', 'OEM Parts Whenever Available', 'Premium PPG & Glasurit Paint Systems', 'Performance & Track Preparation Expertise', 'Honest Communication & Customer Care'] },
  cta: { title: 'Book your European exotic service', text: 'Ferrari, Lamborghini, Audi, BMW, Mercedes-AMG and more, serviced by specialists in Irvine, CA. Call us or request a free quote.' },
  teaser: 'Expert care for exceptional automobiles.',
};

export const specialistPages = [mclaren, porsche, europeanExotics];
