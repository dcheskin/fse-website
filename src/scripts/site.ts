// Motion layer shared by every page: smooth scrolling, scroll reveals, custom cursor,
// shift-light progress bar, magnetic buttons, marquees and the intro curtain.
// If the visitor prefers reduced motion (or JavaScript is off) none of this runs and
// the site is a normal static page.
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';
import 'lenis/dist/lenis.css';

gsap.registerPlugin(ScrollTrigger);

const root = document.documentElement;
export const motion = root.classList.contains('motion');
export const hasMouse = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
export { gsap, ScrollTrigger };

const $$ = <T extends HTMLElement = HTMLElement>(sel: string, scope: ParentNode = document) => Array.from(scope.querySelectorAll<T>(sel));

// ───────────────────────── smooth scroll ─────────────────────────
export let lenis: Lenis | null = null;
if (motion) {
  ScrollTrigger.config({ ignoreMobileResize: true });
  lenis = new Lenis({ lerp: 0.11, anchors: true });
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add((t) => lenis!.raf(t * 1000));
  gsap.ticker.lagSmoothing(0);
  if (hasMouse) root.classList.add('has-mouse');
}

// ───────────────────────── text splitting ─────────────────────────
/** Wrap every word in a mask so lines can slide up into view. Keeps <br> and inline tags. */
export function splitWords(el: HTMLElement) {
  if (el.dataset.splitDone) return $$('.split-i', el);
  const walk = (node: Node, out: Node) => {
    node.childNodes.forEach((child) => {
      if (child.nodeType === Node.TEXT_NODE) {
        for (const part of (child.textContent ?? '').split(/(\s+)/)) {
          if (!part) continue;
          if (/^\s+$/.test(part)) {
            out.appendChild(document.createTextNode(' '));
            continue;
          }
          const w = document.createElement('span');
          w.className = 'split-w';
          const i = document.createElement('span');
          i.className = 'split-i';
          i.textContent = part;
          w.appendChild(i);
          out.appendChild(w);
        }
      } else if (child.nodeType === Node.ELEMENT_NODE) {
        const clone = child.cloneNode(false);
        walk(child, clone);
        out.appendChild(clone);
      }
    });
  };
  const frag = document.createDocumentFragment();
  walk(el, frag);
  el.replaceChildren(frag);
  el.dataset.splitDone = '1';
  el.style.visibility = 'visible';
  return $$('.split-i', el);
}

const SCRAMBLE_CHARS = 'ABCDEFGHJKLMNPRSTUVWXYZ0123456789';
export function scramble(el: HTMLElement, duration = 1.1) {
  const final = el.dataset.final ?? el.textContent ?? '';
  el.dataset.final = final;
  const o = { p: 0 };
  gsap.to(o, {
    p: 1, duration, ease: 'power2.out',
    onUpdate() {
      const done = Math.floor(o.p * final.length);
      let out = final.slice(0, done);
      for (let i = done; i < final.length; i++) out += /[\s·\/#-]/.test(final[i]) ? final[i] : SCRAMBLE_CHARS[(Math.random() * SCRAMBLE_CHARS.length) | 0];
      el.textContent = out;
    },
    onComplete() { el.textContent = final; },
  });
}

export function countUp(el: HTMLElement, duration = 1.6) {
  const target = Number(el.dataset.count);
  const o = { v: 0 };
  gsap.to(o, { v: target, duration, ease: 'expo.out', onUpdate: () => { el.textContent = Math.round(o.v).toLocaleString('en-US'); } });
}

// ───────────────────────── intro curtain ─────────────────────────
/** Resolves when the page is revealed (immediately on pages without an intro). */
export const introDone: Promise<void> = new Promise((resolve) => {
  const intro = document.querySelector<HTMLElement>('.intro');
  if (!motion || !intro) return resolve();
  const count = intro.querySelector<HTMLElement>('.intro-count')!;
  const bar = intro.querySelector<HTMLElement>('.intro-bar')!;
  const seen = sessionStorage.getItem('fse-intro') === '1';
  sessionStorage.setItem('fse-intro', '1');
  lenis?.stop();
  window.scrollTo(0, 0);
  const o = { v: 0 };
  gsap.timeline({ onComplete: () => intro.remove() })
    .to(o, { v: 100, duration: seen ? 0.5 : 1.3, ease: 'power2.inOut', onUpdate: () => { count.textContent = String(Math.round(o.v)).padStart(3, '0'); } })
    .to(bar, { scaleX: 1, duration: seen ? 0.5 : 1.3, ease: 'power2.inOut' }, 0)
    .add(() => { lenis?.start(); resolve(); }, '+=0.1')
    .to(intro.querySelectorAll('.intro-count, .intro-meta'), { yPercent: -40, opacity: 0, duration: 0.5, ease: 'power2.in' }, '<')
    .to(intro, { yPercent: -100, duration: 0.9, ease: 'expo.inOut' }, '<0.1');
});

// ───────────────────────── everything else ─────────────────────────
function initReveals() {
  $$('[data-split]').forEach((el) => {
    const words = splitWords(el);
    if (el.dataset.split === 'manual') return;
    gsap.set(words, { yPercent: 115 });
    ScrollTrigger.create({
      trigger: el, start: 'top 88%', once: true,
      onEnter: () => gsap.to(words, { yPercent: 0, duration: 1.1, ease: 'expo.out', stagger: 0.035 }),
    });
  });

  gsap.set('[data-reveal]', { y: 32 });
  ScrollTrigger.batch('[data-reveal]', {
    start: 'top 90%', once: true,
    onEnter: (els) => gsap.to(els, { opacity: 1, y: 0, duration: 1, ease: 'expo.out', stagger: 0.08, overwrite: true }),
  });

  $$('[data-clip]').forEach((el) => {
    const img = el.querySelector('img');
    ScrollTrigger.create({
      trigger: el, start: 'top 85%', once: true,
      onEnter: () => {
        gsap.to(el, { clipPath: 'inset(0% 0% 0% 0%)', duration: 1.4, ease: 'expo.inOut' });
        if (img) gsap.from(img, { scale: 1.3, duration: 1.8, ease: 'expo.out' });
      },
    });
  });

  $$('[data-parallax]').forEach((el) => {
    const v = Number(el.dataset.parallax) || 0.1;
    gsap.fromTo(el, { y: () => v * 140 }, { y: () => -v * 140, ease: 'none', scrollTrigger: { trigger: el.parentElement, start: 'top bottom', end: 'bottom top', scrub: true, invalidateOnRefresh: true } });
  });

  $$('[data-count]').forEach((el) => {
    if (el.closest('[data-stage]')) return; // the stage drives its own counters
    ScrollTrigger.create({ trigger: el, start: 'top 90%', once: true, onEnter: () => countUp(el) });
  });
  $$('[data-scramble]').forEach((el) => {
    if (el.closest('[data-stage]')) return;
    ScrollTrigger.create({ trigger: el, start: 'top 90%', once: true, onEnter: () => scramble(el) });
  });
}

/** Endless text strips. They speed up with the scroll and follow its direction. */
function initMarquees() {
  $$('[data-marquee]').forEach((el) => {
    const track = el.querySelector<HTMLElement>('.marquee-track')!;
    const unit = track.innerHTML;
    const originals = track.children.length;
    let unitW = track.scrollWidth;
    if (!unitW) return;
    const copies = Math.ceil((window.innerWidth * 2) / unitW) + 1;
    track.innerHTML = unit.repeat(copies);
    Array.from(track.children).slice(originals).forEach((n) => n.setAttribute('aria-hidden', 'true'));
    unitW = track.scrollWidth / copies;
    const base = Number(el.dataset.marquee) || 60;
    let x = 0, dir = base < 0 ? -1 : 1, visible = false;
    new IntersectionObserver(([e]) => { visible = e.isIntersecting; }).observe(el);
    gsap.ticker.add((_t, dms) => {
      if (!visible) return;
      const v = lenis?.velocity ?? 0;
      if (el.dataset.reactive !== undefined && Math.abs(v) > 0.5) dir = (v > 0 ? 1 : -1) * (base < 0 ? -1 : 1);
      x -= dir * (Math.abs(base) + Math.abs(v) * 14) * (dms / 1000);
      x = ((x % unitW) - unitW) % unitW;
      track.style.transform = `translate3d(${x}px,0,0) skewX(${gsap.utils.clamp(-8, 8, v * -0.25)}deg)`;
    });
  });
}

function initCursor() {
  const cursor = document.querySelector<HTMLElement>('.cursor');
  if (!cursor || !hasMouse) return;
  const label = cursor.querySelector<HTMLElement>('.cursor-label')!;
  const xTo = gsap.quickTo(cursor, 'x', { duration: 0.35, ease: 'power3' });
  const yTo = gsap.quickTo(cursor, 'y', { duration: 0.35, ease: 'power3' });
  let shown = false;
  window.addEventListener('pointermove', (e) => {
    xTo(e.clientX);
    yTo(e.clientY);
    if (!shown) { shown = true; gsap.set(cursor, { x: e.clientX, y: e.clientY }); gsap.to(cursor, { opacity: 1, duration: 0.3 }); }
  }, { passive: true });
  document.addEventListener('pointerover', (e) => {
    const t = e.target as HTMLElement;
    const labelled = t.closest<HTMLElement>('[data-cursor]');
    const link = t.closest('a, button, summary');
    cursor.classList.toggle('is-label', !!labelled);
    cursor.classList.toggle('is-link', !labelled && !!link);
    if (labelled) label.textContent = labelled.dataset.cursor ?? '';
  });
  document.addEventListener('pointerleave', () => gsap.to(cursor, { opacity: 0, duration: 0.2 }));
  document.addEventListener('pointerenter', () => gsap.to(cursor, { opacity: 1, duration: 0.2 }));
}

function initMagnetic() {
  if (!hasMouse) return;
  $$('[data-magnetic]').forEach((el) => {
    const xTo = gsap.quickTo(el, 'x', { duration: 0.5, ease: 'power3' });
    const yTo = gsap.quickTo(el, 'y', { duration: 0.5, ease: 'power3' });
    el.addEventListener('pointermove', (e) => {
      const r = el.getBoundingClientRect();
      xTo((e.clientX - (r.left + r.width / 2)) * 0.3);
      yTo((e.clientY - (r.top + r.height / 2)) * 0.4);
    });
    el.addEventListener('pointerleave', () => gsap.to(el, { x: 0, y: 0, duration: 0.9, ease: 'elastic.out(1, 0.4)' }));
  });
}

function initTilt() {
  if (!hasMouse) return;
  $$('[data-tilt]').forEach((el) => {
    el.addEventListener('pointermove', (e) => {
      const r = el.getBoundingClientRect();
      const px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
      el.classList.add('is-tilting');
      el.style.setProperty('--ry', `${(px - 0.5) * 12}deg`);
      el.style.setProperty('--rx', `${(0.5 - py) * 10}deg`);
      el.style.setProperty('--sx', `${px * 100}%`);
      el.style.setProperty('--sy', `${py * 100}%`);
    });
    el.addEventListener('pointerleave', () => {
      el.classList.remove('is-tilting');
      el.style.setProperty('--ry', '0deg');
      el.style.setProperty('--rx', '0deg');
    });
  });
}

function initShiftLights() {
  const bar = document.querySelector<HTMLElement>('.shift');
  if (!bar) return;
  const N = 16;
  bar.innerHTML = '<i></i>'.repeat(N);
  const leds = $$('i', bar);
  ScrollTrigger.create({
    start: 0, end: 'max',
    onUpdate: (self) => {
      const lit = Math.round(self.progress * N);
      leds.forEach((led, i) => {
        led.classList.toggle('on', i < lit);
        led.classList.toggle('hot', i >= N - 4);
      });
    },
  });
}

function initHeader() {
  const header = document.querySelector<HTMLElement>('.site-header');
  if (!header) return;
  ScrollTrigger.create({
    start: 0, end: 'max',
    onUpdate: (self) => {
      const y = self.scroll();
      header.classList.toggle('is-top', y < 40);
      header.classList.toggle('is-hidden', self.direction === 1 && y > 300 && !header.querySelector('details[open]'));
    },
  });
}

/** Big words that drift sideways as the page scrolls. */
function initDrift() {
  $$('[data-drift]').forEach((el) => {
    const v = Number(el.dataset.drift) || -20;
    gsap.fromTo(el, { xPercent: -v / 2 }, { xPercent: v / 2, ease: 'none', scrollTrigger: { trigger: el.parentElement, start: 'top bottom', end: 'bottom top', scrub: 0.6 } });
  });
}

if (motion) {
  initReveals();
  initDrift();
  initMarquees();
  initCursor();
  initMagnetic();
  initTilt();
  initShiftLights();
  initHeader();
  document.fonts.ready.then(() => ScrollTrigger.refresh());
  window.addEventListener('load', () => ScrollTrigger.refresh());
}
// Tell the failsafe in <head> that the motion layer started correctly.
(window as unknown as { __fse?: boolean }).__fse = true;
