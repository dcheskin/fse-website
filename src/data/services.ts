// Copy for the three service pages. Text is taken from the live www.fse-la.com pages (2026-12-14).
import { photos, type Photo } from './photos';

export type ServiceBlock = { id: string; title: string; tagline: string; body: string; items: string[] };
export type ServicePage = {
  slug: string;
  metaTitle: string;
  metaDescription: string;
  photo: Photo;
  eyebrow: string;
  title: string;
  sub: string;
  intro: string;
  listLabel: string;
  blocks: ServiceBlock[];
  why: { title: string; paragraphs: string[] };
  cta: { title: string; text: string };
  /** Short line under the page name on tiles that link here. */
  tileSub: string;
  tilePill: string;
  tileTitle: string;
};

export const tuneUp: ServicePage = {
  slug: '/tune-up-mechanical-services',
  metaTitle: 'Car Maintenance & Mechanical Repair in Irvine | FSE LA',
  metaDescription: 'Diagnostics, maintenance and mechanical repair for exotic and European cars in Irvine, CA. Call us or request a free quote.',
  photo: photos.mechanical,
  eyebrow: 'Service',
  title: 'Tune-up & mechanical services',
  sub: 'Keep your vehicle running at its best.',
  intro: 'Routine maintenance is the key to extending the life of your vehicle and preventing costly repairs. At FSE LA, we provide comprehensive maintenance and mechanical repair services for all makes and models. Whether you need a simple oil change, new tires, brake service, or more complex mechanical repairs, our experienced technicians are committed to keeping your vehicle safe, reliable, and performing at its best.',
  listLabel: 'Our services',
  blocks: [
    { id: 'routine-maintenance', title: 'Routine maintenance', tagline: 'Regular maintenance for long-lasting performance.',
      body: 'Staying on top of routine maintenance helps improve fuel efficiency, reduce unexpected breakdowns, and extend the life of your vehicle. We follow manufacturer-recommended service intervals and use quality parts and fluids to keep your vehicle operating at peak performance.',
      items: ['Oil & Filter Change', 'Air & Cabin Filter Replacement', 'Battery Testing', 'Fluid Inspection & Replacement', 'Multi-Point Vehicle Inspection', 'Scheduled Factory Maintenance'] },
    { id: 'tire-services', title: 'Tire services', tagline: 'Professional tire services for safety, comfort, and performance.',
      body: "Your tires are your vehicle's only contact with the road. Our technicians provide complete tire services to help maximize traction, improve handling, and extend tire life. Whether you need new tires, balancing, or rotation, we'll make sure your vehicle is ready for every drive.",
      items: ['New Tire Installation', 'Tire Replacement', 'Tire Rotation', 'Wheel Balancing', 'Flat Tire Repair', 'Tire Pressure Inspection'] },
    { id: 'brake-mechanical-repair', title: 'Brake & mechanical repair', tagline: 'Reliable mechanical repairs performed by experienced technicians.',
      body: 'From worn brake pads to suspension components and engine-related repairs, our team provides dependable mechanical services using quality replacement parts and proven repair procedures. We carefully inspect every vehicle to identify the root cause of the problem and recommend the most effective solution.',
      items: ['Brake Pads & Rotors', 'Suspension Repair', 'Engine Repair', 'Steering System Repair', 'Cooling System Service', 'Belt & Hose Replacement'] },
    { id: 'engine-diagnostics', title: 'Engine diagnostics & electrical repair', tagline: 'Accurate diagnostics to identify problems quickly.',
      body: 'Modern vehicles rely on advanced electronics and onboard computer systems. Using professional diagnostic equipment, we accurately identify engine, electrical, and performance issues to ensure efficient and reliable repairs while minimizing unnecessary costs.',
      items: ['Check Engine Light Diagnosis', 'Computer Diagnostics', 'Electrical System Repair', 'Battery & Charging System', 'Sensor & Module Diagnostics', 'Starter & Alternator Replacement'] },
    { id: 'preventive-maintenance', title: 'Preventive maintenance', tagline: 'Prevent problems before they become expensive repairs.',
      body: "Preventive maintenance helps reduce the risk of unexpected breakdowns and keeps your vehicle running smoothly for years to come. Our technicians inspect critical systems during every service visit and recommend maintenance based on your vehicle's condition and manufacturer guidelines.",
      items: ['Improved Reliability', 'Better Fuel Economy', 'Extended Vehicle Life', 'Reduced Repair Costs', 'Enhanced Driving Safety'] },
  ],
  why: {
    title: 'Reliable maintenance & mechanical repair you can trust.',
    paragraphs: [
      'Keeping your vehicle in top condition requires more than routine maintenance. It requires experienced technicians who understand every aspect of your vehicle. At FSE LA, we provide comprehensive maintenance and mechanical repair services with a focus on quality workmanship, honest recommendations, and long-term reliability.',
      'Whether you need a routine oil change, new tires, brake service, engine diagnostics, or more extensive mechanical repairs, our team takes the time to properly inspect your vehicle and recommend the services that truly matter. We use quality parts, advanced diagnostic equipment, and proven repair procedures, and our commitment is simple: professional service, transparent communication, and repairs you can trust.',
    ],
  },
  cta: { title: 'Schedule your tune-up or repair', text: 'Diagnostics, maintenance and mechanical repair for exotic and European cars. Call us or request a free quote.' },
  tileTitle: 'Tune-up & mechanical services', tilePill: 'Service', tileSub: 'Routine maintenance · Brake & mechanical repair',
};

export const collision: ServicePage = {
  slug: '/automotivecollisionrepair',
  metaTitle: 'Collision Repair & Auto Body Shop in Irvine, CA | FSE LA',
  metaDescription: 'Frame, body and paint repair with OEM parts and help with your insurance claim. FSE LA Collision Center, Irvine, CA.',
  photo: photos.collision,
  eyebrow: 'FSE LA Collision Center',
  title: 'Professional collision repair services',
  sub: 'Frame, body and paint repair with OEM parts and help with your insurance claim.',
  intro: 'Whether your vehicle has minor cosmetic damage or major structural repairs, FSE LA provides professional collision repair services using industry-leading equipment, OEM replacement parts, and premium refinishing systems. Our goal is to restore your vehicle to factory specifications with safety, precision, and long-lasting quality.',
  listLabel: 'Our collision services',
  blocks: [
    { id: 'auto-body-repair', title: 'Auto body repair', tagline: "Restore your vehicle's appearance with expert auto body repair.",
      body: 'From dents and damaged panels to complete body restoration, our technicians repair both steel and aluminum body components using professional repair techniques. Every repair is carefully completed to restore the original shape, alignment, and appearance of your vehicle while maintaining factory-quality standards.',
      items: ['Fender & Bumper Repair', 'Dent Repair', 'Body Panel Alignment', 'Panel Replacement', 'Aluminum & Steel Body Repair'] },
    { id: 'frame-structural-repair', title: 'Frame & structural repair', tagline: "Precision frame repair to restore your vehicle's structural integrity.",
      body: "Even a minor collision can affect your vehicle's frame and safety systems. Using computerized frame measuring and precision straightening equipment, we repair unibody and full-frame vehicles back to manufacturer specifications, helping ensure proper alignment, handling, and occupant safety.",
      items: ['Frame Straightening', 'Structural Damage Repair', 'Unibody Repair', 'Computerized Frame Measuring', 'Chassis Alignment'] },
    { id: 'oem-parts', title: 'OEM parts replacement', tagline: 'Quality repairs using Genuine OEM replacement parts whenever available.',
      body: "We believe proper repairs begin with quality components. Whenever applicable, we use Original Equipment Manufacturer (OEM) parts to ensure the best fit, factory performance, and long-term reliability. OEM parts help maintain your vehicle's safety systems, appearance, and resale value after a collision.",
      items: ['Genuine OEM Parts', 'Factory Fit & Finish', 'Improved Safety', 'Long-Term Reliability', 'Manufacturer Specifications'] },
    { id: 'paint-refinishing', title: 'Premium paint & refinishing', tagline: 'Factory-quality paint matching with premium automotive refinishing systems.',
      body: "A quality repair isn't complete without a flawless finish. We use industry-leading PPG and Glasurit automotive paint systems with computerized color matching technology to deliver accurate color reproduction, durable finishes, and factory-quality results. Every vehicle receives careful preparation and professional refinishing for a finish that looks as good as new.",
      items: ['PPG Automotive Refinish', 'Glasurit Automotive Paint', 'Clear Coat Protection', 'Factory Finish Restoration', 'Computerized Color Matching'] },
    { id: 'insurance-claims', title: 'Insurance claims assistance', tagline: 'We work directly with your insurance company.',
      body: "Dealing with an accident is stressful enough—you shouldn't have to manage the repair process on your own. Our team works directly with your insurance company to coordinate estimates, approvals, documentation, and repair updates, making the entire process as simple and hassle-free as possible.",
      items: ['Insurance Claim Assistance', 'OEM Parts Coordination', 'Repair Estimates & Documentation', 'Repair Status Updates', 'Hassle-Free Collision Repair Process', 'Direct Communication with Insurance Adjusters'] },
  ],
  why: {
    title: 'Trusted collision repair with quality you can count on',
    paragraphs: [
      "Choosing the right collision repair shop is about more than fixing visible damage—it's about restoring your vehicle's safety, performance, and value. At FSE LA, we are committed to delivering high-quality repairs using industry-leading equipment, genuine OEM parts whenever available, and premium refinishing systems from PPG and Glasurit.",
      "Whether you've been involved in a minor accident or a major collision, you can trust FSE LA to provide reliable repairs, honest communication, and exceptional customer service from start to finish.",
    ],
  },
  cta: { title: 'Start your collision repair in Irvine', text: 'Frame, body and paint repair with OEM parts and help with your insurance claim. Call us or request a free quote.' },
  tileTitle: 'Collision repair', tilePill: 'Collision', tileSub: 'Frame & structural repair · Premium paint & refinishing',
};

export const detailing: ServicePage = {
  slug: '/detailing-vehicle-protection',
  metaTitle: 'Detailing, PPF & Ceramic Coating in Irvine | FSE LA',
  metaDescription: 'Paint correction, ceramic coating and protection for exotic cars in Irvine, CA. Call us or request a free quote.',
  photo: photos.detailing,
  eyebrow: 'Detailing & vehicle protection',
  title: 'Protect, enhance, and preserve your vehicle',
  sub: 'Paint correction, ceramic coating and protection for exotic cars.',
  intro: "At FSE LA, we offer professional detailing and vehicle protection services designed to keep your vehicle looking its best while protecting its value for years to come. Whether you're looking to restore your paint, install premium paint protection film, apply ceramic coating, or wrap your vehicle, our experienced team delivers precision workmanship using high-quality materials and industry-leading techniques.",
  listLabel: 'Our services',
  blocks: [
    { id: 'paint-correction', title: 'Paint correction', tagline: "Restore your vehicle's finish with professional paint correction.",
      body: "Over time, your vehicle's paint can develop swirl marks, light scratches, oxidation, and other imperfections. Our multi-stage paint correction process carefully removes surface defects and restores depth, clarity, and gloss without unnecessary removal of clear coat, bringing your paint back to a like-new appearance.",
      items: ['Single-Stage Paint Correction', 'Multi-Stage Paint Correction', 'Scratch & Swirl Mark Removal', 'Oxidation Removal', 'Gloss Enhancement', 'Surface Preparation'] },
    { id: 'ceramic-coating', title: 'Ceramic coating', tagline: 'Long-lasting protection with premium ceramic coating.',
      body: "Ceramic coating creates a durable, hydrophobic layer that protects your vehicle's paint from UV rays, dirt, water spots, and environmental contaminants. The result is a deep, glossy finish that's easier to clean and maintain while helping preserve your vehicle's appearance.",
      items: ['Long-Term Paint Protection', 'Hydrophobic Water Repellency', 'UV & Oxidation Protection', 'Easier Cleaning', 'Enhanced Gloss & Shine', 'Chemical Resistance'] },
    { id: 'paint-protection-film', title: 'Paint protection film (PPF)', tagline: 'Invisible protection against rock chips, scratches, and road debris.',
      body: "Paint Protection Film (PPF) is a virtually invisible urethane film that helps protect your vehicle's paint from everyday damage. Ideal for high-impact areas or full-vehicle coverage, PPF provides long-lasting protection while maintaining your vehicle's original finish.",
      items: ['Full Front Protection', 'Full Vehicle PPF', 'Hood & Fender Coverage', 'Bumper Protection', 'Mirror Protection', 'Self-Healing Film Technology'] },
    { id: 'vinyl-wrap', title: 'Vinyl wrap', tagline: 'Transform your vehicle with a custom vinyl wrap.',
      body: "Whether you're looking for a bold new appearance, custom branding, or paint protection, vinyl wraps offer a versatile and reversible solution. Our professional installation ensures clean edges, precise fitment, and a premium finish that reflects your personal style or business identity.",
      items: ['Full Vehicle Wrap', 'Partial Wrap', 'Color Change Wrap', 'Satin, Matte & Gloss Finishes', 'Commercial Graphics', 'Custom Design Consultation'] },
    { id: 'detailing', title: 'Interior & exterior detailing', tagline: 'Complete detailing services for a showroom-quality finish.',
      body: "Whether you're preparing for a special event or maintaining your daily driver, our professional detailing services restore cleanliness and enhance every surface inside and out. We pay attention to every detail so your vehicle leaves looking its absolute best.",
      items: ['Interior Deep Cleaning', 'Leather Cleaning & Conditioning', 'Carpet & Upholstery Shampoo', 'Exterior Hand Wash', 'Clay Bar Treatment', 'Wheel & Tire Detailing', 'Engine Bay Cleaning'] },
  ],
  why: {
    title: 'Why choose FSE LA',
    paragraphs: [
      "Your vehicle deserves more than just a wash—it deserves professional care and long-term protection. At FSE LA, we combine premium products, skilled craftsmanship, and meticulous attention to detail to deliver results that exceed expectations. Whether you're protecting a brand-new vehicle or restoring the finish of a cherished car, we're committed to providing lasting quality and exceptional service.",
    ],
  },
  cta: { title: 'Book a detailing appointment', text: 'Paint correction, ceramic coating and protection for exotic cars. Call us or request a free quote.' },
  tileTitle: 'Detailing & vehicle protection', tilePill: 'Protection', tileSub: 'Paint correction · Ceramic coating · PPF',
};

export const servicePages = [tuneUp, collision, detailing];
