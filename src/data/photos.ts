// Photos are OFF for now (owner, 2026-12-21): the site is drawn in dots only, so nothing here loads a picture.
// The files stay in src/assets/img and the list below keeps their descriptions; to bring photos back, restore the
// imports and `src` fields from Git history (commit before this note).
// Every photo of the site, with its description for screen readers and Google.
// All are FSE LA's own pictures (from the live site) plus three stills of the intro rotor render.

export type Photo = { alt: string };

export const photos = {
  garage: { alt: 'Inside the FSE LA workshop in Irvine, cars on lifts' },
  track: { alt: 'View from inside a race car on track, driver in a helmet' },
  collision: { alt: 'FSE LA technician working on the body of a yellow sports car' },
  detailing: { alt: 'Steam cleaning the rear of a McLaren with an FSE LA wing' },
  mechanical: { alt: 'Two McLaren P1 GTR cars in the FSE LA workshop' },
  motorsport: { alt: 'FSE crew pushing a formula car in the paddock' },
  brakeCmm: { alt: 'Carbon-ceramic brake rotor on a coordinate measuring machine' },
  brakeCnc: { alt: 'CNC machine cutting a carbon-ceramic brake rotor' },
  brakeFurnace: { alt: 'Furnace used to make carbon-ceramic brake rotors' },
  wheelRoad: { alt: 'Black forged wheel on a dark sedan' },
  wheelShop: { alt: 'Forged wheel being machined in the shop' },
  wheelOffroad: { alt: 'Black forged wheel with a red brake caliper on an SUV' },
  rotorCold: { alt: 'FSE carbon-ceramic brake rotor spinning in the dark' },
  rotorRed: { alt: 'FSE carbon-ceramic brake rotor glowing red under braking' },
  rotorGlow: { alt: 'FSE carbon-ceramic brake rotor glowing orange at full heat' },
  gt3Cup: { alt: 'Porsche 911 race car with an FSE LA windshield banner on track' },
  gt3: { alt: 'Silver Porsche 911 GT3 RS at speed on a race track' },
  caliper: { alt: 'Red McLaren brake caliper on a drilled carbon-ceramic rotor' },
  exhaust: { alt: 'Performance exhaust system' },
  wheelCut: { alt: 'Forged wheel being cut in the machine' },
} satisfies Record<string, Photo>;
export type PhotoKey = keyof typeof photos;
