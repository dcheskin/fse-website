// Home page choreography: the 3D stage (hero + exploded view), the horizontal
// service bays, the brake-making steps and the garage work light.
import { gsap, ScrollTrigger, motion, hasMouse, introDone, countUp, scramble } from './site';
import type { WheelScene, WheelState, PartName } from './wheel3d';

const $ = <T extends HTMLElement = HTMLElement>(sel: string, scope: ParentNode = document) => scope.querySelector<T>(sel);
const $$ = <T extends HTMLElement = HTMLElement>(sel: string, scope: ParentNode = document) => Array.from(scope.querySelectorAll<T>(sel));

// ───────────────────────── 3D stage ─────────────────────────

type KF = WheelState;
const lit = { wTire: 1, wWheel: 1, wBrake: 1, wHub: 1 };
const apart = { zTire: 1.55, zWheel: 0.62, zBrake: -0.62, zHub: -1.5, lift: 0.34, yTire: 0, yWheel: 0 };
const together = { zTire: 0, zWheel: 0, zBrake: 0, zHub: 0, lift: 0, yTire: 0, yWheel: 0 };

/** One keyframe per scene: 0 hero, 1 everything apart (tire), 2 tire lifted away (wheel),
 *  3 wheel lifted away (brakes, hot), 4 back together and rolling. */
const WIDE: KF[] = [
  { ...together, ...lit, yaw: -0.62, pitch: 0.1, zoom: 1, focusZ: 0, tx: 0.22, ty: -0.02, heat: 0, spin: 0.5 },
  { ...apart, yaw: -1.0, pitch: 0.16, zoom: 0.62, focusZ: 0.45, tx: 0.14, ty: 0, heat: 0, spin: 0.9, wTire: 1, wWheel: 0.3, wBrake: 0.3, wHub: 0.3 },
  { ...apart, zTire: 2.3, yTire: 3.9, yaw: -0.5, pitch: 0.1, zoom: 0.96, focusZ: 0.5, tx: 0.2, ty: 0, heat: 0, spin: 0.7, wTire: 0.3, wWheel: 1, wBrake: 0.3, wHub: 0.25 },
  { ...apart, zTire: 2.3, yTire: 3.9, zWheel: 1.3, yWheel: 3.6, zHub: -1.05, lift: 0, yaw: -0.5, pitch: 0.08, zoom: 1.16, focusZ: -0.75, tx: 0.2, ty: 0, heat: 1, spin: 5, wTire: 0.3, wWheel: 0.3, wBrake: 1, wHub: 0.45 },
  { ...together, ...lit, yaw: 0.55, pitch: 0.06, zoom: 0.95, focusZ: 0, tx: 0.22, ty: 0, heat: 0, spin: 7 },
];
const TALL: KF[] = [
  { ...together, ...lit, yaw: -0.5, pitch: 0.1, zoom: 0.9, focusZ: 0, tx: 0.3, ty: 0.07, heat: 0, spin: 0.5 },
  { ...apart, yaw: -0.3, pitch: -0.95, zoom: 0.5, focusZ: -0.35, tx: 0, ty: 0.22, heat: 0, spin: 0.9, wTire: 1, wWheel: 0.3, wBrake: 0.3, wHub: 0.3 },
  { ...apart, zTire: 2.3, yTire: 6, yaw: -0.45, pitch: -0.25, zoom: 0.9, focusZ: 0.5, tx: 0, ty: 0.19, heat: 0, spin: 0.7, wTire: 0.3, wWheel: 1, wBrake: 0.3, wHub: 0.25 },
  { ...apart, zTire: 2.3, yTire: 6, zWheel: 1.3, yWheel: 6, zHub: -1.05, lift: 0, yaw: -0.45, pitch: -0.15, zoom: 1.2, focusZ: -0.75, tx: 0, ty: 0.19, heat: 1, spin: 5, wTire: 0.3, wWheel: 0.3, wBrake: 1, wHub: 0.45 },
  { ...together, ...lit, yaw: 0.5, pitch: 0.08, zoom: 0.92, focusZ: 0, tx: 0, ty: 0.16, heat: 0, spin: 7 },
];
const HOTSPOT: (PartName | null)[] = [null, 'tire', 'wheel', 'brake', null];

// Timing inside each chapter (1 unit = one chapter of scrolling).
const MOVE_AT = 0.05, MOVE_FOR = 0.52; // the 3D parts travel
const TEXT_IN = 0.4, TEXT_OUT = 0.0; // then the words arrive and hold until the next chapter starts

function initStage() {
  const stage = $('[data-stage]');
  if (!stage) return;
  const pin = $('.stage-pin', stage)!;
  const canvas = $<HTMLCanvasElement>('.stage-canvas', stage)!;
  const scenes = $$('.scene', stage);
  const hotspot = $('.hotspot', stage)!;
  const leader = stage.querySelector<SVGPathElement>('.leader path')!;
  const rail = $$('.hud-rail li', stage);
  const outYaw = $('[data-out="yaw"]', stage), outSplit = $('[data-out="split"]', stage), outRpm = $('[data-out="rpm"]', stage);
  const outScene = $('[data-out="scene"]', stage);
  const heroLines = $$('.hero-type .line-i', stage);

  const state: WheelState = { ...WIDE[0] };
  const entrance = { yaw: -2.4, zoom: -0.45, spin: 9, ty: -0.08 }; // added on top of the scripted state while the wheel rolls in
  const view = { hot: 0, scene: 0 };
  let wheel: WheelScene | null = null;
  let timeline: gsap.core.Timeline | null = null;

  // Hero text starts hidden; the intro plays it in.
  const heroItems = $$('[data-s]', scenes[0]);
  gsap.set(heroItems, { opacity: 0, y: 36 });
  gsap.set(heroLines, { yPercent: 110 });
  gsap.set($$('.stage-hud', stage), { opacity: 0 });

  const mm = gsap.matchMedia();
  mm.add({ wide: '(min-aspect-ratio: 1/1) and (min-width: 1024px)', tall: '(max-aspect-ratio: 1/1), (max-width: 1023.98px)' }, (ctx) => {
    const kf = ctx.conditions!.wide ? WIDE : TALL;
    Object.assign(state, kf[0]);

    const tl = gsap.timeline({
      defaults: { ease: 'power2.inOut' },
      scrollTrigger: { trigger: stage, start: 'top top', end: 'bottom bottom', scrub: 0.8 },
    });
    timeline = tl;

    for (let i = 1; i < kf.length; i++) tl.to(state, { ...kf[i], duration: MOVE_FOR }, i - 1 + MOVE_AT);

    tl.to(heroLines, { xPercent: -18, opacity: 0, duration: 0.3, stagger: 0.04, ease: 'power2.in' }, 0.02);
    scenes.forEach((el, i) => {
      const items = $$('[data-s]', el);
      if (i > 0) {
        tl.set(el, { autoAlpha: 1 }, i - 1 + TEXT_IN - 0.01);
        tl.fromTo(items, { y: 44, opacity: 0 }, { y: 0, opacity: 1, duration: 0.2, stagger: 0.03, ease: 'power3.out' }, i - 1 + TEXT_IN);
      }
      if (i < scenes.length - 1) {
        tl.to(items, { y: -32, opacity: 0, duration: 0.14, stagger: 0.015, ease: 'power2.in', immediateRender: false }, i + TEXT_OUT + (i === 0 ? 0.02 : 0));
        tl.set(el, { autoAlpha: 0 }, i + TEXT_OUT + 0.3);
      }
      if (HOTSPOT[i]) {
        tl.to(view, { hot: 1, duration: 0.12, ease: 'none' }, i - 1 + MOVE_AT + MOVE_FOR);
        tl.to(view, { hot: 0, duration: 0.06, ease: 'none' }, i + TEXT_OUT);
      }
    });
    // The closing scene counts its numbers up as it arrives.
    const last = scenes[scenes.length - 1];
    let counted = false;
    tl.call(() => {
      if (counted) return;
      counted = true;
      $$('[data-count]', last).forEach((el) => countUp(el, 1.8));
      $$('[data-scramble]', last).forEach((el) => scramble(el, 1.4));
    }, [], scenes.length - 2 + TEXT_IN + 0.1);
    tl.to({}, { duration: 0.55 });

    return () => {
      timeline = null;
      gsap.set(scenes, { clearProps: 'visibility,opacity' });
    };
  });

  // Per-frame: push the animated state into the 3D scene and move the callout.
  let frame = 0;
  gsap.ticker.add(() => {
    pin.style.setProperty('--heat', state.heat.toFixed(3));
    pin.style.setProperty('--glow-x', `${(50 + state.tx * 100).toFixed(1)}%`);
    pin.style.setProperty('--glow-y', `${(50 - state.ty * 100).toFixed(1)}%`);
    // Which chapter is on screen (drives the side rail, the figure number and the callout).
    const idx = timeline ? gsap.utils.clamp(0, scenes.length - 1, Math.floor(timeline.time() + 1 - TEXT_IN)) : 0;
    if (idx !== view.scene) {
      view.scene = idx;
      rail.forEach((li, i) => li.classList.toggle('on', i === idx));
      if (outScene) outScene.textContent = `0${idx + 1}`;
    }
    if (!wheel) return;
    const s = wheel.state;
    Object.assign(s, state);
    s.yaw += entrance.yaw;
    s.zoom += entrance.zoom;
    s.spin += entrance.spin;
    s.ty += entrance.ty;

    const part = HOTSPOT[view.scene];
    if (part && view.hot > 0.01) {
      const a = wheel.anchor(part);
      hotspot.style.opacity = String(view.hot);
      hotspot.style.transform = `translate3d(${a.x}px,${a.y}px,0)`;
      const target = $('.scene-anchor', scenes[view.scene]);
      if (target) {
        const pr = pin.getBoundingClientRect(), tr = target.getBoundingClientRect();
        const tx = tr.left - pr.left + tr.width, ty = tr.top - pr.top + tr.height / 2;
        // 45° down from the part, then a short level run into the end of the label (never across it)
        const midX = Math.max(a.x - Math.abs(a.y - ty), tx + 18);
        leader.setAttribute('d', `M${a.x.toFixed(1)} ${a.y.toFixed(1)} L${midX.toFixed(1)} ${ty.toFixed(1)} L${tx.toFixed(1)} ${ty.toFixed(1)}`);
        leader.style.opacity = String(view.hot);
      }
    } else {
      hotspot.style.opacity = '0';
      leader.style.opacity = '0';
    }

    if (++frame % 6 === 0) {
      const r = wheel.readout();
      const split = gsap.utils.clamp(0, 1, (state.zWheel - state.zBrake) / 1.24);
      if (outYaw) outYaw.textContent = String(Math.round(r.yaw)).padStart(3, '0');
      if (outSplit) outSplit.textContent = String(Math.round(split * 100)).padStart(3, '0');
      if (outRpm) outRpm.textContent = String(Math.round(r.rpm)).padStart(3, '0');
    }
  });

  // Load the 3D engine after first paint so the page text never waits for it.
  const load = async () => {
    try {
      const { createWheelScene } = await import('./wheel3d');
      wheel = createWheelScene(canvas, stage.dataset.brand ?? '');
      canvas.classList.add('is-ready');
      new IntersectionObserver(([e]) => wheel?.setActive(e.isIntersecting), { rootMargin: '10%' }).observe(stage);
      let t = 0;
      window.addEventListener('resize', () => { clearTimeout(t); t = window.setTimeout(() => wheel?.resize(), 120); });
      introDone.then(() => gsap.to(entrance, { yaw: 0, zoom: 0, spin: 0, ty: 0, duration: 2.6, ease: 'expo.out' }));
    } catch (err) {
      console.warn('3D stage unavailable', err);
      stage.classList.add('no-3d');
    }
  };
  load();

  introDone.then(() => {
    gsap.to(heroLines, { yPercent: 0, duration: 1.4, ease: 'expo.out', stagger: 0.09, delay: 0.15 });
    gsap.to(heroItems, { opacity: 1, y: 0, duration: 1.1, ease: 'expo.out', stagger: 0.08, delay: 0.55 });
    gsap.to($$('.stage-hud', stage), { opacity: 1, duration: 1, delay: 1.1 });
  });
}

// ───────────────────────── service bays: sideways scroll on desktop ─────────────────────────
function initBays() {
  const bays = $('.bays');
  if (!bays) return;
  const track = $('.bays-track', bays)!;
  const bar = $('.bays-bar i', bays);
  const num = $('[data-out="bay"]', bays);
  const panels = $$('.bay', bays);
  const imgs = panels.map((p) => $('img', p));
  const mm = gsap.matchMedia();
  mm.add('(min-width: 1024px)', () => {
    const dist = () => Math.max(0, track.scrollWidth - window.innerWidth);
    const setHeight = () => { bays.style.height = `${window.innerHeight + dist()}px`; };
    setHeight();
    ScrollTrigger.addEventListener('refreshInit', setHeight);
    const tween = gsap.to(track, {
      x: () => -dist(), ease: 'none',
      scrollTrigger: {
        trigger: bays, start: 'top top', end: 'bottom bottom', scrub: 0.7, invalidateOnRefresh: true,
        onUpdate: (self) => {
          if (bar) bar.style.transform = `scaleX(${self.progress})`;
          const vw = window.innerWidth;
          let nearest = 0, best = Infinity;
          panels.forEach((p, i) => {
            const r = p.getBoundingClientRect();
            const off = (r.left + r.width / 2 - vw / 2) / vw;
            if (Math.abs(off) < best) { best = Math.abs(off); nearest = i; }
            const img = imgs[i];
            if (img) img.style.transform = `translate3d(${(-off * 6).toFixed(2)}%,0,0)`;
          });
          if (num) num.textContent = `0${nearest + 1}`;
        },
      },
    });
    return () => {
      ScrollTrigger.removeEventListener('refreshInit', setHeight);
      tween.kill();
      bays.style.height = '';
      imgs.forEach((img) => img && (img.style.transform = ''));
    };
  });
}

// ───────────────────────── brake-making steps ─────────────────────────
function initProcess() {
  const section = $('.process');
  if (!section) return;
  const steps = $$('.step-list li', section);
  const figs = $$('.fig', section);
  const bar = $('.step-bar i', section);
  figs.forEach((fig, i) => {
    ScrollTrigger.create({
      trigger: fig, start: 'top 62%', end: 'bottom 62%',
      onToggle: (self) => { if (self.isActive) steps.forEach((li, j) => li.classList.toggle('on', j === i)); },
    });
  });
  if (bar) gsap.to(bar, { scaleX: 1, ease: 'none', scrollTrigger: { trigger: $('.process-figs', section), start: 'top 62%', end: 'bottom 62%', scrub: true } });
}

// ───────────────────────── garage: the pointer is a work light ─────────────────────────
function initGarage() {
  const g = $('.garage');
  if (!g) return;
  const pos = { x: 0.5, y: 0.45, r: 0 };
  const apply = () => {
    g.style.setProperty('--lx', `${(pos.x * 100).toFixed(2)}%`);
    g.style.setProperty('--ly', `${(pos.y * 100).toFixed(2)}%`);
    g.style.setProperty('--lr', `${pos.r.toFixed(0)}px`);
  };
  apply();
  const radius = () => Math.max(200, Math.min(window.innerWidth, window.innerHeight) * 0.42);
  ScrollTrigger.create({
    trigger: g, start: 'top 65%', once: true,
    onEnter: () => gsap.to(pos, { r: radius(), duration: 1.6, ease: 'expo.out', onUpdate: apply }),
  });
  // Without a mouse the light sweeps the shop on its own.
  const sweep = gsap.timeline({ repeat: -1, yoyo: true, paused: true, defaults: { ease: 'sine.inOut', onUpdate: apply } })
    .to(pos, { x: 0.82, y: 0.6, duration: 3.2 })
    .to(pos, { x: 0.2, y: 0.55, duration: 4 })
    .to(pos, { x: 0.5, y: 0.35, duration: 2.6 });
  ScrollTrigger.create({ trigger: g, start: 'top bottom', end: 'bottom top', onToggle: (self) => (self.isActive ? sweep.play() : sweep.pause()) });
  if (hasMouse) {
    const xTo = gsap.quickTo(pos, 'x', { duration: 0.6, ease: 'power3', onUpdate: apply });
    const yTo = gsap.quickTo(pos, 'y', { duration: 0.6, ease: 'power3', onUpdate: apply });
    g.addEventListener('pointermove', (e) => {
      sweep.pause();
      const r = g.getBoundingClientRect();
      xTo((e.clientX - r.left) / r.width);
      yTo((e.clientY - r.top) / r.height);
    });
    g.addEventListener('pointerleave', () => sweep.play());
  }
}

if (motion) {
  initStage();
  initBays();
  initProcess();
  initGarage();
}
