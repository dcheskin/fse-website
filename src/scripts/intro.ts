// Opening sequence for the home page.
//   1. A pre-rendered clip: the brake rotor at speed, braking, glowing hot.
//   2. The hot ring collapses into the red "S" of the logo; F and E slide out of it.
//   3. The lockup settles, then flies into the header as the page appears.
// The clip is an enhancement: if it cannot play (slow network, autoplay blocked, Low Power
// Mode on iPhone) the sequence starts from the glowing ring instead. "Skip", Esc or a scroll
// ends it at any moment.
import gsap from 'gsap';

type Opts = { onReveal: () => void };

const S_CENTER = { x: 95.45, y: 47.1 };   // centre of the red S, in logo units (viewBox 639 x 96)
const MARK_W = 210;                        // width of the "FSE" mark, in logo units
const S_HALF = 46;                         // half height of the S
const ARC_A = 40.1;                        // % of each draw path that is the bowl (rest is the bar)
const ARC_B = 54.5;
// Radius of the glowing friction ring in the last frame of the clip (frame = 1000 units; see Intro.astro).
const RING_R = 243;

export function runIntro(intro: HTMLElement, { onReveal }: Opts): Promise<void> {
  return new Promise((done) => {
    const q = <T extends Element = HTMLElement>(sel: string) => intro.querySelector<T>(sel)!;
    const stage = q('.intro-stage');
    const video = q<HTMLVideoElement>('.intro-video');
    const ring = q<SVGSVGElement>('.intro-ring');
    const flash = q('.intro-flash');
    const logo = q<SVGSVGElement>('.intro-logo');
    const sMark = q<SVGGElement>('.intro-s');
    const draws = Array.from(intro.querySelectorAll<SVGPathElement>('.intro-draw'));
    const fMark = q<SVGGElement>('.intro-f');
    const eMark = q<SVGPathElement>('.intro-e');
    const divider = q<SVGPathElement>('.intro-div');
    const word = Array.from(q<SVGGElement>('.intro-word').children);
    const skipBtn = q<HTMLButtonElement>('.intro-skip');
    const headerLogo = document.querySelector<HTMLElement>('.site-header .logo');

    const css = getComputedStyle(document.documentElement);
    const token = (name: string) => css.getPropertyValue(name).trim();
    const EMBER = token('--color-ember'), HEAT = token('--color-heat'), BRAND = token('--color-brand');

    // ── layout numbers ──
    const vw = window.innerWidth, vh = window.innerHeight;
    const lockW = logo.getBoundingClientRect().width;       // final lockup width on screen
    const unit = lockW / 639;                               // px per logo unit in the lockup
    const markUnit = Math.min((vw * 0.8) / MARK_W, (vh * 0.24) / 96, 3.1);   // px per unit while only "FSE" shows
    const k0 = markUnit / unit;
    const stageSide = stage.getBoundingClientRect().width;
    // Park the logo so the S sits dead centre, enlarged.
    gsap.set(logo, {
      transformOrigin: `${S_CENTER.x * unit}px ${S_CENTER.y * unit}px`,
      x: lockW / 2 - S_CENTER.x * unit, y: (48 - S_CENTER.y) * unit, scale: k0,
    });
    gsap.set(draws, { strokeDasharray: 100, strokeDashoffset: 100 });
    gsap.set(sMark, { fill: EMBER, autoAlpha: 0 });
    gsap.set(fMark, { clipPath: 'inset(0 0 0 100%)', x: 26 });
    gsap.set(eMark, { clipPath: 'inset(0 100% 0 0)', x: -26 });
    gsap.set(divider, { scaleY: 0, transformOrigin: '50% 50%' });
    gsap.set(word, { opacity: 0, x: 18 });
    gsap.set(logo, { visibility: 'visible' });
    if (headerLogo) gsap.set(headerLogo, { autoAlpha: 0 });

    let finished = false, ignited = false, revealed = false;
    let tl: gsap.core.Timeline | null = null;
    const reveal = () => { if (!revealed) { revealed = true; onReveal(); } };
    const cleanup = () => {
      gsap.ticker.remove(watch);
      window.removeEventListener('keydown', onKey);
      window.removeEventListener('wheel', skip);
      window.removeEventListener('touchmove', skip);
      video.pause();
      if (headerLogo) gsap.set(headerLogo, { autoAlpha: 1 });
      intro.remove();
      done();
    };

    // ── the logo sequence ──
    const ignite = (fromVideo: boolean) => {
      if (ignited || finished) return;
      ignited = true;
      gsap.ticker.remove(watch);
      // The ring only ever scales (cheap for phones): from the rotor's size down to the size of the S.
      const ringScale = (S_HALF * markUnit) / ((RING_R / 1000) * stageSide);
      tl = gsap.timeline({ onComplete: () => { finished = true; cleanup(); } });
      tl
        // the hot ring takes over from the clip
        .to(ring, { opacity: 1, duration: fromVideo ? 0.16 : 0.5, ease: 'power2.out' }, 0)
        .to(flash, { opacity: 0.6, duration: 0.18, ease: 'power2.out' }, 0)
        .to(flash, { opacity: 0, duration: 0.7, ease: 'power2.out' }, 0.18)
        .to(video, { opacity: 0, scale: 1.05, duration: 0.3, ease: 'power2.in' }, 0.04)
        .addLabel('collapse', fromVideo ? 0.1 : 0.45)
        // …and collapses to the size of the S
        .to(ring, { scale: ringScale, rotation: 90, duration: 0.5, ease: 'power4.inOut' }, 'collapse')
        .addLabel('form', 'collapse+=0.36')
        // the ring breaks into the two hooks of the S: bowls first, then the bars shoot out
        .to(ring, { opacity: 0, duration: 0.22, ease: 'power2.in' }, 'form+=0.04')
        .set(sMark, { autoAlpha: 1 }, 'form')
        .to(flash, { opacity: 0.5, duration: 0.12, ease: 'power2.out' }, 'form')
        .to(flash, { opacity: 0, duration: 0.9, ease: 'power2.out' }, 'form+=0.12')
        .to(draws[0], { strokeDashoffset: 100 - ARC_A, duration: 0.3, ease: 'power2.inOut' }, 'form')
        .to(draws[1], { strokeDashoffset: 100 - ARC_B, duration: 0.3, ease: 'power2.inOut' }, 'form')
        .to(draws, { strokeDashoffset: 0, duration: 0.5, ease: 'expo.out' }, 'form+=0.26')
        // glowing yellow → orange → FSE red, as it cools
        .to(sMark, { fill: HEAT, duration: 0.32, ease: 'none' }, 'form+=0.2')
        .to(sMark, { fill: BRAND, duration: 0.55, ease: 'power1.out' }, 'form+=0.52')
        // F and E slide out from behind the S
        .to(fMark, { clipPath: 'inset(0 0 0 0%)', x: 0, duration: 0.55, ease: 'expo.out' }, 'form+=0.34')
        .to(eMark, { clipPath: 'inset(0 0% 0 0)', x: 0, duration: 0.55, ease: 'expo.out' }, 'form+=0.40')
        // pull back to the full lockup: divider and the thin wordmark arrive
        .addLabel('lockup', 'form+=0.92')
        .to(logo, { x: 0, y: 0, scale: 1, duration: 0.7, ease: 'power3.inOut' }, 'lockup')
        .to(divider, { scaleY: 1, duration: 0.45, ease: 'expo.out' }, 'lockup+=0.28')
        .to(word, { opacity: 1, x: 0, duration: 0.5, ease: 'expo.out', stagger: 0.045 }, 'lockup+=0.34')
        // hand over to the page: the logo flies into the header
        .addLabel('exit', 'lockup+=1.25')
        .add(() => {
          reveal();
          intro.style.pointerEvents = 'none';
          gsap.set(logo, { transformOrigin: '0px 0px' });
          const from = logo.getBoundingClientRect();
          const to = headerLogo?.getBoundingClientRect();
          if (to && to.width > 0) {
            gsap.to(logo, { x: to.left - from.left, y: to.top - from.top, scale: to.width / from.width, duration: 0.85, ease: 'expo.inOut' });
          } else {
            gsap.to(logo, { opacity: 0, y: -24, duration: 0.5, ease: 'power2.in' });
          }
        }, 'exit')
        .to(skipBtn, { opacity: 0, duration: 0.2 }, 'exit')
        .to(intro, { backgroundColor: 'rgba(0,0,0,0)', duration: 0.75, ease: 'power2.inOut' }, 'exit+=0.05')
        .to({}, { duration: 0.12 }, 'exit+=0.85');
    };

    // ── the clip ──
    const watch = () => {
      if (video.duration && video.currentTime >= video.duration - 0.3) ignite(true);
    };
    gsap.ticker.add(watch);
    video.addEventListener('ended', () => ignite(true));
    video.addEventListener('error', () => ignite(false));
    let started = false;
    video.addEventListener('playing', () => { started = true; gsap.to(video, { opacity: 1, duration: 0.25 }); });
    const play = video.play();
    if (play) play.catch(() => ignite(false));
    // Not moving after 2.5 s? Don't keep people staring at black.
    window.setTimeout(() => { if (!started) { video.pause(); ignite(false); } }, 2500);
    gsap.to(skipBtn, { opacity: 1, duration: 0.6, delay: 0.5 });

    // ── skip ──
    function skip() {
      if (finished) return;
      finished = true;
      tl?.kill();
      reveal();
      intro.style.pointerEvents = 'none';
      gsap.to(intro, { opacity: 0, duration: 0.4, ease: 'power2.out', onComplete: cleanup });
    }
    function onKey(e: KeyboardEvent) { if (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ') skip(); }
    skipBtn.addEventListener('click', skip);
    window.addEventListener('keydown', onKey);
    window.addEventListener('wheel', skip, { passive: true });
    window.addEventListener('touchmove', skip, { passive: true });
  });
}
