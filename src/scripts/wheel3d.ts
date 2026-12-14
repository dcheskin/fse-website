// The 3D wheel-and-brake assembly on the home page.
// Everything is built from code (no model file to download): tire, forged wheel,
// caliper, vented carbon-ceramic rotor and hub. Colors come from the CSS design tokens.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/** Values the scroll timeline animates. The render loop just reads them. */
export type WheelState = {
  zTire: number; // how far each part has slid along the axle (0 = assembled)
  zWheel: number;
  zBrake: number;
  zHub: number;
  lift: number; // caliper lifted off the rotor
  yTire: number; // tire / wheel hoisted up and out of the way
  yWheel: number;
  yaw: number;
  pitch: number;
  zoom: number;
  focusZ: number; // which point along the axle sits at the stage target
  tx: number; // stage target, as a fraction of the visible width / height
  ty: number;
  heat: number; // 0..1 rotor glow
  spin: number; // radians per second
  wTire: number; // brightness of each part (1 = lit, 0 = dimmed)
  wWheel: number;
  wBrake: number;
  wHub: number;
};

export type PartName = 'tire' | 'wheel' | 'brake' | 'hub';

export type WheelScene = {
  state: WheelState;
  /** Screen position (px, relative to the canvas) of a part's callout anchor. */
  anchor(part: PartName): { x: number; y: number; visible: boolean };
  /** Total rotation of the rig in degrees, for the HUD readout. */
  readout(): { yaw: number; rpm: number };
  setActive(active: boolean): void;
  resize(): void;
  dispose(): void;
};

const TAU = Math.PI * 2;
const token = (name: string) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();


// ───────────────────────── geometry helpers ─────────────────────────

/** Revolve a profile of [radius, axial] points around the axle (Z axis). */
function lathe(profile: [number, number][], segments = 96) {
  const g = new THREE.LatheGeometry(profile.map(([r, a]) => new THREE.Vector2(r, a)), segments);
  g.rotateX(Math.PI / 2);
  return g;
}

/** Cylinder whose axis is the axle (Z), spanning z0..z1. */
function disc(radius: number, z0: number, z1: number, segments = 48, radiusFront = radius) {
  const g = new THREE.CylinderGeometry(radiusFront, radius, z1 - z0, segments);
  g.rotateX(Math.PI / 2);
  g.translate(0, 0, (z0 + z1) / 2);
  return g;
}

/** Ring segment (like a slice of a washer), extruded along the axle. Centered on angle 0. */
function sector(ri: number, ro: number, a0: number, a1: number, z0: number, z1: number, bevel = 0.012) {
  const s = new THREE.Shape();
  s.absarc(0, 0, ro, a0, a1, false);
  s.absarc(0, 0, ri, a1, a0, true);
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: z1 - z0 - bevel * 2, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 2, curveSegments: 20 });
  g.translate(0, 0, z0 + bevel);
  return g;
}

function buildTire() {
  return lathe([
    [0.745, -0.36], [0.76, -0.41], [0.82, -0.445], [0.9, -0.45], [0.955, -0.43], [0.985, -0.39], [1.0, -0.33],
    [1.0, -0.24], [0.972, -0.235], [0.972, -0.2], [1.0, -0.195],
    [1.0, -0.03], [0.972, -0.025], [0.972, 0.025], [1.0, 0.03],
    [1.0, 0.195], [0.972, 0.2], [0.972, 0.235], [1.0, 0.24],
    [1.0, 0.33], [0.985, 0.39], [0.955, 0.43], [0.9, 0.45], [0.82, 0.445], [0.76, 0.41], [0.745, 0.36],
    [0.78, 0.33], [0.9, 0.37], [0.95, 0.3], [0.95, -0.3], [0.9, -0.37], [0.78, -0.33], [0.745, -0.36],
  ], 128);
}

/** Sidewall bands: thin raised rings that catch the light like tire lettering lines. */
function buildSidewallRings() {
  const rings = [0.8, 0.93].map((r) => {
    const g = new THREE.TorusGeometry(r, 0.006, 6, 128);
    g.translate(0, 0, r > 0.9 ? 0.437 : 0.44);
    return g;
  });
  return mergeGeometries(rings)!;
}

function buildBarrel() {
  return lathe([
    [0.775, 0.405], [0.785, 0.375], [0.75, 0.35], [0.735, 0.3], [0.705, 0.22], [0.695, 0.0],
    [0.705, -0.25], [0.735, -0.33], [0.75, -0.36], [0.785, -0.385], [0.775, -0.41],
  ], 128);
}

/** Five Y-shaped spokes with a concave (dished) profile, like a forged motorsport wheel. */
function buildSpokes() {
  const r0 = 0.13, r1 = 0.34, r2 = 0.752;
  const w0 = 0.125, w1 = 0.1, wa = 0.058;
  const alpha = (18 * Math.PI) / 180;
  const depth = 0.05, bevel = 0.012;

  const lc = new THREE.Vector2(r2 * Math.cos(alpha), r2 * Math.sin(alpha)); // arm end, center
  const d = lc.clone().sub(new THREE.Vector2(r1, 0)).normalize();
  const n = new THREE.Vector2(-d.y, d.x);
  const outer = lc.clone().addScaledVector(n, wa / 2);
  const inner = lc.clone().addScaledVector(n, -wa / 2);
  const t = -inner.y / d.y; // where the inner edge meets the spoke's center line
  const crotch = new THREE.Vector2(inner.x + t * d.x, 0);

  const s = new THREE.Shape();
  s.moveTo(r0, w0 / 2);
  s.lineTo(r1, w1 / 2);
  s.lineTo(outer.x, outer.y);
  s.lineTo(inner.x, inner.y);
  s.lineTo(crotch.x, 0);
  s.lineTo(inner.x, -inner.y);
  s.lineTo(outer.x, -outer.y);
  s.lineTo(r1, -w1 / 2);
  s.lineTo(r0, -w0 / 2);
  s.closePath();

  const one = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 1 });
  const all: THREE.BufferGeometry[] = [];
  for (let i = 0; i < 5; i++) {
    const g = one.clone();
    g.rotateZ((i / 5) * TAU + Math.PI / 2);
    all.push(g);
  }
  const merged = mergeGeometries(all)!;

  // Dish the spokes: the further from the center, the further outboard.
  const pos = merged.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const r = Math.hypot(pos.getX(i), pos.getY(i));
    const k = THREE.MathUtils.clamp((r - r0) / (r2 - r0), 0, 1);
    pos.setZ(i, pos.getZ(i) + 0.15 + 0.17 * Math.pow(k, 1.5));
  }
  merged.computeVertexNormals();
  return merged;
}

function buildLugs() {
  const lugs: THREE.BufferGeometry[] = [];
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * TAU + Math.PI / 2 + TAU / 10;
    const g = disc(0.024, 0.2, 0.245, 6);
    g.translate(Math.cos(a) * 0.105, Math.sin(a) * 0.105, 0);
    lugs.push(g);
  }
  return mergeGeometries(lugs)!;
}

/** One friction plate of the rotor, cross-drilled. */
function buildRotorPlate(z0: number, thickness: number) {
  const ring = (target: THREE.Path, r: number, clockwise: boolean) => {
    const n = 120;
    for (let i = 0; i <= n; i++) {
      const a = ((clockwise ? -i : i) / n) * TAU;
      if (i === 0) target.moveTo(r, 0);
      else target.lineTo(Math.cos(a) * r, Math.sin(a) * r);
    }
  };
  const s = new THREE.Shape();
  ring(s, 0.58, false);
  const bore = new THREE.Path();
  ring(bore, 0.335, true);
  s.holes.push(bore);
  for (let a = 0; a < 36; a++) {
    const base = (a / 36) * TAU;
    for (let k = 0; k < 5; k++) {
      const r = 0.378 + k * 0.042;
      const ang = base + k * 0.062 + (k % 2) * 0.03;
      const h = new THREE.Path();
      h.absarc(Math.cos(ang) * r, Math.sin(ang) * r, 0.0095, 0, TAU, true);
      s.holes.push(h);
    }
  }
  const g = new THREE.ExtrudeGeometry(s, { depth: thickness, bevelEnabled: false, curveSegments: 4 });
  g.translate(0, 0, z0);
  return g;
}

/** Cooling vanes between the two rotor plates (they glow when the brake is hot). */
function buildVanes() {
  const vanes: THREE.BufferGeometry[] = [];
  const count = 48;
  for (let i = 0; i < count; i++) {
    const a = (i / count) * TAU;
    const g = new THREE.BoxGeometry(0.235, 0.01, 0.036);
    g.rotateZ(0.42); // swept-back vanes
    g.translate(0.46, 0, 0);
    g.rotateZ(a);
    vanes.push(g);
  }
  return mergeGeometries(vanes)!;
}

function buildHat() {
  return lathe([[0.345, -0.012], [0.345, 0.04], [0.3, 0.048], [0.225, 0.12], [0.215, 0.165], [0.075, 0.165], [0.075, 0.14]], 64);
}

function buildBobbins() {
  const out: THREE.BufferGeometry[] = [];
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * TAU;
    const g = disc(0.014, 0.037, 0.058, 6);
    g.translate(Math.cos(a) * 0.355, Math.sin(a) * 0.355, 0);
    out.push(g);
  }
  return mergeGeometries(out)!;
}

const deg = (v: number) => (v * Math.PI) / 180;

function buildCaliperBody() {
  const b = deg(30);
  const parts: THREE.BufferGeometry[] = [
    sector(0.375, 0.668, -b, b, 0.047, 0.15), // outboard half
    sector(0.375, 0.668, -b, b, -0.15, -0.047), // inboard half
    sector(0.602, 0.668, -b, deg(-17), -0.15, 0.15), // bridge, left
    sector(0.602, 0.668, deg(-6.5), deg(6.5), -0.15, 0.15), // bridge, middle
    sector(0.602, 0.668, deg(17), b, -0.15, 0.15), // bridge, right
  ];
  for (const a of [-19, 0, 19]) {
    // piston housings
    const g = disc(0.052, 0.15, 0.172, 28, 0.045);
    g.translate(Math.cos(deg(a)) * 0.5, Math.sin(deg(a)) * 0.5, 0);
    parts.push(g);
  }
  return mergeGeometries(parts.map((g) => (g.index ? g.toNonIndexed() : g)))!;
}

function buildPads() {
  const b = deg(24);
  return mergeGeometries([sector(0.4, 0.585, -b, b, 0.037, 0.05, 0.002), sector(0.4, 0.585, -b, b, -0.05, -0.037, 0.002)])!;
}

function buildPins() {
  const out: THREE.BufferGeometry[] = [];
  for (const a of [-11.7, 11.7]) {
    const g = disc(0.007, -0.15, 0.15, 8);
    g.translate(Math.cos(deg(a)) * 0.635, Math.sin(deg(a)) * 0.635, 0);
    out.push(g);
  }
  return mergeGeometries(out)!;
}

function buildHub() {
  const flange = disc(0.2, -0.04, 0.0, 40);
  const bearing = disc(0.15, -0.3, -0.04, 40);
  const carrier = lathe([[0.15, -0.16], [0.3, -0.18], [0.31, -0.22], [0.16, -0.25]], 48);
  const parts: THREE.BufferGeometry[] = [flange, bearing, carrier];
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * TAU + Math.PI / 2 + TAU / 10;
    const stud = disc(0.012, 0.0, 0.16, 8);
    stud.translate(Math.cos(a) * 0.105, Math.sin(a) * 0.105, 0);
    parts.push(stud);
  }
  return mergeGeometries(parts.map((g) => (g.index ? g.toNonIndexed() : g)))!;
}

/** Driveshaft with a ribbed rubber boot. */
function buildAxle() {
  const boot: [number, number][] = [[0.07, -0.3]];
  for (let i = 0; i < 7; i++) {
    const z = -0.32 - i * 0.045;
    const r = 0.135 - i * 0.008;
    boot.push([r, z], [r - 0.03, z - 0.0225]);
  }
  boot.push([0.055, -0.66]);
  return { boot: lathe(boot, 40), shaft: disc(0.05, -1.15, -0.64, 24) };
}

/** Glow pattern for the rotor: hottest in the middle of the swept band, cooler at the edges. */
function heatTexture(red: THREE.Color, orange: THREE.Color) {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = 'black';
  ctx.fillRect(0, 0, 256, 256);
  const g = ctx.createRadialGradient(128, 128, 0, 128, 128, 128);
  const css = (col: THREE.Color, k = 1) => `#${col.clone().multiplyScalar(k).getHexString()}`;
  g.addColorStop(0.6, 'black');
  g.addColorStop(0.7, css(red, 0.35));
  g.addColorStop(0.78, css(red));
  g.addColorStop(0.84, css(orange));
  g.addColorStop(0.865, css(orange.clone().lerp(new THREE.Color('white'), 0.45)));
  g.addColorStop(0.89, css(orange));
  g.addColorStop(0.95, css(red, 0.6));
  g.addColorStop(1, css(red, 0.12));
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 256, 256);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  // The rotor's texture coordinates are its x/y positions (±0.58), so map them onto 0..1.
  tex.repeat.set(1 / 1.16, 1 / 1.16);
  tex.offset.set(0.5, 0.5);
  return tex;
}

function decalTexture(text: string) {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 256;
  const ctx = c.getContext('2d')!;
  ctx.fillStyle = 'white';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = 'italic 800 190px "Archivo Variable", system-ui, sans-serif';
  ctx.fillText(text, 256, 138);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

// ───────────────────────── scene ─────────────────────────

type Dimmable = { mat: THREE.MeshStandardMaterial; base: THREE.Color; env: number };

export function createWheelScene(canvas: HTMLCanvasElement, brandText: string): WheelScene {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

  const camera = new THREE.PerspectiveCamera(28, 1, 0.1, 100);
  const cBrand = new THREE.Color(token('--color-brand'));
  const cHeat = new THREE.Color(token('--color-heat'));

  const key = new THREE.DirectionalLight('white', 2.4);
  key.position.set(-3, 4, 6);
  const rim = new THREE.PointLight(cBrand, 60, 14);
  rim.position.set(3.5, 1.2, -2.5);
  const fill = new THREE.PointLight('white', 14, 12);
  fill.position.set(-4, -2, 3);
  scene.add(key, rim, fill);

  const dimmables: Record<PartName, Dimmable[]> = { tire: [], wheel: [], brake: [], hub: [] };
  const std = (part: PartName, opts: THREE.MeshStandardMaterialParameters, env = 1) => {
    const mat = new THREE.MeshStandardMaterial(opts);
    dimmables[part].push({ mat, base: mat.color.clone(), env });
    return mat;
  };
  const phys = (part: PartName, opts: THREE.MeshPhysicalMaterialParameters, env = 1) => {
    const mat = new THREE.MeshPhysicalMaterial(opts);
    dimmables[part].push({ mat, base: mat.color.clone(), env });
    return mat;
  };

  const steel = new THREE.Color(token('--color-steel'));
  const rig = new THREE.Group();
  scene.add(rig);

  // Each part = a group that slides along the axle, holding a child that spins.
  const mk = () => {
    const slide = new THREE.Group();
    const spin = new THREE.Group();
    slide.add(spin);
    rig.add(slide);
    return { slide, spin };
  };
  const tire = mk(), wheel = mk(), brake = mk(), hub = mk();
  const caliper = new THREE.Group(); // does not spin
  brake.slide.add(caliper);
  const add = (parent: THREE.Object3D, geo: THREE.BufferGeometry, mat: THREE.Material) => {
    const m = new THREE.Mesh(geo, mat);
    parent.add(m);
    return m;
  };

  // Tire
  add(tire.spin, buildTire(), std('tire', { color: token('--color-rubber'), roughness: 0.82, metalness: 0, side: THREE.DoubleSide }, 0.9));
  add(tire.spin, buildSidewallRings(), std('tire', { color: token('--color-rubber'), roughness: 0.5, metalness: 0 }, 1.4));

  // Forged wheel
  const mWheel = std('wheel', { color: steel, roughness: 0.3, metalness: 1 });
  add(wheel.spin, buildSpokes(), mWheel);
  add(wheel.spin, buildBarrel(), std('wheel', { color: steel.clone().multiplyScalar(0.75), roughness: 0.38, metalness: 1, side: THREE.DoubleSide }));
  add(wheel.spin, disc(0.172, 0.1, 0.2, 48), mWheel);
  add(wheel.spin, disc(0.07, 0.2, 0.232, 32, 0.062), std('wheel', { color: token('--color-ink'), roughness: 0.35, metalness: 0.8 }));
  const capRing = new THREE.TorusGeometry(0.066, 0.006, 8, 40);
  capRing.translate(0, 0, 0.234);
  add(wheel.spin, capRing, std('wheel', { color: cBrand, roughness: 0.4, metalness: 0.5 }));
  add(wheel.spin, buildLugs(), std('wheel', { color: cBrand, roughness: 0.35, metalness: 0.9 }));

  // Carbon-ceramic rotor (two drilled plates + vanes) and its aluminum hat
  const mRotor = std('brake', { color: token('--color-carbon'), roughness: 0.62, metalness: 0.35, emissive: 'white', emissiveMap: heatTexture(cBrand, cHeat), emissiveIntensity: 0 });
  const mVanes = std('brake', { color: token('--color-carbon'), roughness: 0.8, metalness: 0.2, emissive: cHeat, emissiveIntensity: 0 });
  add(brake.spin, buildRotorPlate(0.017, 0.02), mRotor);
  add(brake.spin, buildRotorPlate(-0.037, 0.02), mRotor);
  add(brake.spin, buildVanes(), mVanes);
  add(brake.spin, buildHat(), std('brake', { color: token('--color-panel'), roughness: 0.42, metalness: 0.9, side: THREE.DoubleSide }));
  add(brake.spin, buildBobbins(), std('brake', { color: steel, roughness: 0.3, metalness: 1 }));

  // Caliper (brand red, clear-coated), pads and retaining pins
  const mCaliper = phys('brake', { color: token('--color-brand-dark'), roughness: 0.42, metalness: 0.1, clearcoat: 1, clearcoatRoughness: 0.2 }, 0.55);
  const body = buildCaliperBody();
  body.computeVertexNormals();
  add(caliper, body, mCaliper);
  add(caliper, buildPads(), std('brake', { color: token('--color-ink'), roughness: 0.9, metalness: 0.1 }));
  add(caliper, buildPins(), std('brake', { color: steel, roughness: 0.25, metalness: 1 }));
  const decalMat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, toneMapped: false });
  const decal = new THREE.Mesh(new THREE.PlaneGeometry(0.19, 0.085), decalMat);
  decal.position.set(0.607, 0, 0.1535);
  decal.rotation.z = -Math.PI / 2;
  decal.visible = false;
  caliper.add(decal);
  document.fonts.ready.then(() => {
    decalMat.map = decalTexture(brandText);
    decalMat.needsUpdate = true;
    decal.visible = true;
  });
  const CALIPER_ANGLE = deg(25);
  caliper.rotation.z = CALIPER_ANGLE;
  brake.slide.position.z = -0.13;

  // Hub, studs, driveshaft
  add(hub.spin, buildHub(), std('hub', { color: steel.clone().multiplyScalar(0.6), roughness: 0.45, metalness: 1 }));
  const axle = buildAxle();
  add(hub.spin, axle.boot, std('hub', { color: token('--color-rubber'), roughness: 0.7, metalness: 0 }, 1.2));
  add(hub.spin, axle.shaft, std('hub', { color: steel.clone().multiplyScalar(0.5), roughness: 0.35, metalness: 1 }));
  hub.slide.position.z = -0.13;

  // Heat: a light inside the rotor + sparks thrown off the trailing edge of the caliper
  const heatLight = new THREE.PointLight(cHeat, 0, 3.2);
  heatLight.position.set(0, 0, 0.7);
  brake.slide.add(heatLight);

  const SPARKS = 140;
  const sPos = new Float32Array(SPARKS * 3);
  const sCol = new Float32Array(SPARKS * 3);
  const sVel = new Float32Array(SPARKS * 3);
  const sLife = new Float32Array(SPARKS);
  const sparkGeo = new THREE.BufferGeometry();
  sparkGeo.setAttribute('position', new THREE.BufferAttribute(sPos, 3));
  sparkGeo.setAttribute('color', new THREE.BufferAttribute(sCol, 3));
  const sparks = new THREE.Points(sparkGeo, new THREE.PointsMaterial({ size: 0.028, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
  sparks.frustumCulled = false;
  brake.slide.add(sparks);
  let sparkCursor = 0;
  const emitAngle = CALIPER_ANGLE + deg(31);

  function stepSparks(dt: number, heat: number, spin: number) {
    const rate = heat > 0.3 ? (heat - 0.3) * 150 * Math.min(1, Math.abs(spin) / 2) : 0;
    let n = Math.floor(rate * dt + Math.random());
    while (n-- > 0) {
      const i = sparkCursor++ % SPARKS;
      const r = 0.52 + Math.random() * 0.06;
      sPos[i * 3] = Math.cos(emitAngle) * r;
      sPos[i * 3 + 1] = Math.sin(emitAngle) * r;
      sPos[i * 3 + 2] = (Math.random() - 0.5) * 0.08;
      const speed = 1.1 + Math.random() * 1.6;
      const dir = Math.sign(spin) || 1;
      sVel[i * 3] = -Math.sin(emitAngle) * speed * dir + (Math.random() - 0.5) * 0.5;
      sVel[i * 3 + 1] = Math.cos(emitAngle) * speed * dir + (Math.random() - 0.5) * 0.5;
      sVel[i * 3 + 2] = (Math.random() - 0.5) * 0.7;
      sLife[i] = 0.35 + Math.random() * 0.45;
    }
    for (let i = 0; i < SPARKS; i++) {
      if (sLife[i] <= 0) {
        sCol[i * 3] = sCol[i * 3 + 1] = sCol[i * 3 + 2] = 0;
        continue;
      }
      sLife[i] -= dt;
      sVel[i * 3 + 1] -= 2.6 * dt;
      sPos[i * 3] += sVel[i * 3] * dt;
      sPos[i * 3 + 1] += sVel[i * 3 + 1] * dt;
      sPos[i * 3 + 2] += sVel[i * 3 + 2] * dt;
      const k = Math.max(0, sLife[i] / 0.6);
      sCol[i * 3] = cHeat.r * k * 1.6;
      sCol[i * 3 + 1] = cHeat.g * k * 1.3;
      sCol[i * 3 + 2] = cHeat.b * k;
    }
    sparkGeo.attributes.position.needsUpdate = true;
    sparkGeo.attributes.color.needsUpdate = true;
  }

  const state: WheelState = {
    zTire: 0, zWheel: 0, zBrake: 0, zHub: 0, lift: 0, yTire: 0, yWheel: 0, yaw: -0.62, pitch: 0.1, zoom: 1, focusZ: 0, tx: 0, ty: 0, heat: 0, spin: 0.5,
    wTire: 1, wWheel: 1, wBrake: 1, wHub: 1,
  };

  // ── pointer: drag to turn (with inertia), plus a gentle lean toward the mouse ──
  let dragYaw = 0, dragVel = 0, dragging = false, lastX = 0, lastMoveT = 0, idleSince = 0;
  let mouseX = 0, mouseY = 0, leanX = 0, leanY = 0;
  const onDown = (e: PointerEvent) => {
    dragging = true;
    lastX = e.clientX;
    dragVel = 0;
    canvas.classList.add('is-dragging');
    if (e.pointerType === 'mouse') canvas.setPointerCapture(e.pointerId);
  };
  const onMove = (e: PointerEvent) => {
    mouseX = (e.clientX / window.innerWidth) * 2 - 1;
    mouseY = (e.clientY / window.innerHeight) * 2 - 1;
    if (!dragging) return;
    const dx = e.clientX - lastX;
    lastX = e.clientX;
    const now = performance.now();
    const dt = Math.max(8, now - lastMoveT);
    lastMoveT = now;
    dragYaw += dx * 0.008;
    dragVel = (dx * 0.008) / (dt / 1000);
  };
  const onUp = () => {
    if (!dragging) return;
    dragging = false;
    idleSince = performance.now();
    canvas.classList.remove('is-dragging');
  };
  canvas.addEventListener('pointerdown', onDown);
  window.addEventListener('pointermove', onMove, { passive: true });
  window.addEventListener('pointerup', onUp);
  window.addEventListener('pointercancel', onUp);

  // ── sizing ──
  let viewW = 1, viewH = 1, baseDist = 6.5, cssW = 1, cssH = 1;
  function resize() {
    cssW = canvas.clientWidth || 1;
    cssH = canvas.clientHeight || 1;
    const coarse = window.matchMedia('(pointer: coarse)').matches;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, coarse ? 1.75 : 2));
    renderer.setSize(cssW, cssH, false);
    camera.aspect = cssW / cssH;
    camera.updateProjectionMatrix();
    const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * 2;
    // Fit the wheel (diameter 2): by height on wide screens, by width on phones.
    baseDist = Math.max(2 / 0.6 / tan, 2 / 0.92 / (tan * camera.aspect));
  }
  resize();

  const tmp = new THREE.Vector3();
  const euler = new THREE.Euler();
  let spinAngle = 0, last = performance.now(), active = true, raf = 0, rpm = 0;

  function applyDim(part: PartName, w: number) {
    const k = 0.2 + 0.8 * w;
    for (const dm of dimmables[part]) {
      dm.mat.color.copy(dm.base).multiplyScalar(k);
      dm.mat.envMapIntensity = dm.env * (0.12 + 0.88 * w);
    }
  }

  function frame(now: number) {
    raf = requestAnimationFrame(frame);
    const dt = Math.min(0.05, (now - last) / 1000);
    last = now;
    if (!active) return;
    const s = state;

    // drag inertia, then ease back to the scripted angle after a pause
    if (!dragging) {
      dragYaw += dragVel * dt;
      dragVel *= Math.pow(0.04, dt);
      if (now - idleSince > 1400) dragYaw *= Math.pow(0.12, dt);
    }
    leanX += (mouseX * 0.09 - leanX) * Math.min(1, dt * 3);
    leanY += (mouseY * 0.06 - leanY) * Math.min(1, dt * 3);

    const dist = baseDist / s.zoom;
    camera.position.set(0, 0, dist);
    const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * 2;
    viewH = tan * dist;
    viewW = viewH * camera.aspect;

    euler.set(s.pitch + leanY, s.yaw + dragYaw + leanX, 0, 'YXZ');
    rig.rotation.copy(euler);
    tmp.set(0, 0, s.focusZ).applyEuler(euler);
    rig.position.set(s.tx * viewW - tmp.x, s.ty * viewH - tmp.y, -tmp.z);

    tire.slide.position.set(0, s.yTire, s.zTire);
    wheel.slide.position.set(0, s.yWheel, s.zWheel);
    brake.slide.position.z = -0.13 + s.zBrake;
    hub.slide.position.z = -0.13 + s.zHub;
    // the caliper lifts off the rotor as things come apart
    caliper.position.set(Math.cos(CALIPER_ANGLE) * s.lift, Math.sin(CALIPER_ANGLE) * s.lift, 0);

    spinAngle += s.spin * dt;
    rpm = (s.spin / TAU) * 60;
    tire.spin.rotation.z = wheel.spin.rotation.z = brake.spin.rotation.z = hub.spin.rotation.z = -spinAngle;

    applyDim('tire', s.wTire);
    applyDim('wheel', s.wWheel);
    applyDim('brake', s.wBrake);
    applyDim('hub', s.wHub);

    mRotor.emissiveIntensity = s.heat * s.heat * 2.4;
    mVanes.emissiveIntensity = s.heat * 2.2;
    heatLight.intensity = s.heat * 0.5;
    stepSparks(dt, s.lift < 0.02 ? s.heat : 0, s.spin);

    renderer.render(scene, camera);
  }
  raf = requestAnimationFrame(frame);

  const anchors: Record<PartName, { obj: THREE.Object3D; p: THREE.Vector3 }> = {
    tire: { obj: tire.slide, p: new THREE.Vector3(0, 0.99, 0.1) },
    wheel: { obj: wheel.slide, p: new THREE.Vector3(0, 0.5, 0.27) },
    brake: { obj: caliper, p: new THREE.Vector3(0.5, 0, 0.17) },
    hub: { obj: hub.slide, p: new THREE.Vector3(0, 0.16, -0.3) },
  };

  return {
    state,
    anchor(part) {
      const a = anchors[part];
      a.obj.updateWorldMatrix(true, false);
      tmp.copy(a.p).applyMatrix4(a.obj.matrixWorld).project(camera);
      return { x: (tmp.x * 0.5 + 0.5) * cssW, y: (-tmp.y * 0.5 + 0.5) * cssH, visible: tmp.z < 1 };
    },
    readout() {
      const yaw = (((THREE.MathUtils.radToDeg(state.yaw + dragYaw) % 360) + 360) % 360);
      return { yaw, rpm };
    },
    setActive(v) {
      active = v;
      if (v) last = performance.now();
    },
    resize,
    dispose() {
      cancelAnimationFrame(raf);
      canvas.removeEventListener('pointerdown', onDown);
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
      window.removeEventListener('pointercancel', onUp);
      pmrem.dispose();
      renderer.dispose();
    },
  };
}
