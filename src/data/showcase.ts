// The scroll story on Motorsport (the home page): sky → the car drives onto the track → its front wheel → the rotor in
// six scenes. Facts come from FSE LA's own posts on fse-la.com; the headline words are drafted by an agent (specs/08-showcase.md).
export const opening = { title: 'Track preparation, race support and FSE‑developed parts.', hint: 'Scroll' };
export const section = 'FSE Rotors';
export type RotorScene = { word: string; label: string; text: string };
export const scenes: RotorScene[] = [
  { word: 'F1X', label: 'Carbon‑ceramic rotors', text: 'We’ve launched the FSE F1X for select McLaren applications.' },
  { word: 'Fiber', label: 'Continuous‑fiber preform', text: 'The carbon‑fiber preform is the structure the rotor is built around. The latest FSE F1X uses a continuous‑fiber preform.' },
  { word: 'Air', label: 'Two rows of cooling vents', text: 'An uncoated rotor we built with double‑row vents came in about 1.5 pounds lighter than the factory short‑fiber carbon‑ceramic rotor we compared it with.' },
  { word: 'Mirror', label: 'Ground, left uncoated', text: 'The friction surface gets a mirror‑like finish. It comes from how we grind the rotor itself, and it stays uncoated.' },
  { word: 'Heat', label: 'μ 0.511 at 1,468°F', text: 'Recorded on the brake dyno with a 430 × 40 mm development rotor and its pad. Our development work has included more than 1,000 brake dyno tests.' },
  { word: 'Direct', label: 'Straight to the factory', text: 'We’re the direct U.S. factory representatives for the carbon material factory. When we learn something at the track, we take the data to the people who make the preform.' },
];
