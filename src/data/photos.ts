// Every photo on the site, with its description for screen readers and Google.
// All are FSE LA's own pictures (from the live site) plus three stills of the intro rotor render.
import garage from '../assets/img/garage.jpg';
import hero from '../assets/img/hero.jpg';
import bayCollision from '../assets/img/bay-collision.jpg';
import bayDetailing from '../assets/img/bay-detailing.jpg';
import bayMechanical from '../assets/img/bay-mechanical.jpg';
import bayMotorsport from '../assets/img/bay-motorsport.jpg';
import brakeCmm from '../assets/img/brake-cmm.jpg';
import brakeCnc from '../assets/img/brake-cnc.jpg';
import brakeFurnace from '../assets/img/brake-furnace.jpg';
import wheel1 from '../assets/img/wheel-1.jpg';
import wheel2 from '../assets/img/wheel-2.jpg';
import wheel3 from '../assets/img/wheel-3.jpg';
import rotorCold from '../assets/img/rotor-cold.jpg';
import rotorRed from '../assets/img/rotor-red.jpg';
import rotorGlow from '../assets/img/rotor-glow.jpg';
import gt3Cup from '../assets/img/gt3-cup.webp';
import gt3 from '../assets/img/gt3.webp';
import caliper from '../assets/img/caliper.webp';
import exhaust from '../assets/img/exhaust.webp';
import wheelCut from '../assets/img/wheel-cut.webp';

export type Photo = { src: ImageMetadata; alt: string };

export const photos = {
  garage: { src: garage, alt: 'Inside the FSE LA workshop in Irvine, cars on lifts' },
  track: { src: hero, alt: 'View from inside a race car on track, driver in a helmet' },
  collision: { src: bayCollision, alt: 'FSE LA technician working on the body of a yellow sports car' },
  detailing: { src: bayDetailing, alt: 'Steam cleaning the rear of a McLaren with an FSE LA wing' },
  mechanical: { src: bayMechanical, alt: 'Two McLaren P1 GTR cars in the FSE LA workshop' },
  motorsport: { src: bayMotorsport, alt: 'FSE crew pushing a formula car in the paddock' },
  brakeCmm: { src: brakeCmm, alt: 'Carbon-ceramic brake rotor on a coordinate measuring machine' },
  brakeCnc: { src: brakeCnc, alt: 'CNC machine cutting a carbon-ceramic brake rotor' },
  brakeFurnace: { src: brakeFurnace, alt: 'Furnace used to make carbon-ceramic brake rotors' },
  wheelRoad: { src: wheel1, alt: 'Black forged wheel on a dark sedan' },
  wheelShop: { src: wheel2, alt: 'Forged wheel being machined in the shop' },
  wheelOffroad: { src: wheel3, alt: 'Black forged wheel with a red brake caliper on an SUV' },
  rotorCold: { src: rotorCold, alt: 'FSE carbon-ceramic brake rotor spinning in the dark' },
  rotorRed: { src: rotorRed, alt: 'FSE carbon-ceramic brake rotor glowing red under braking' },
  rotorGlow: { src: rotorGlow, alt: 'FSE carbon-ceramic brake rotor glowing orange at full heat' },
  gt3Cup: { src: gt3Cup, alt: 'Porsche 911 race car with an FSE LA windshield banner on track' },
  gt3: { src: gt3, alt: 'Silver Porsche 911 GT3 RS at speed on a race track' },
  caliper: { src: caliper, alt: 'Red McLaren brake caliper on a drilled carbon-ceramic rotor' },
  exhaust: { src: exhaust, alt: 'Performance exhaust system' },
  wheelCut: { src: wheelCut, alt: 'Forged wheel being cut in the machine' },
} satisfies Record<string, Photo>;
export type PhotoKey = keyof typeof photos;
