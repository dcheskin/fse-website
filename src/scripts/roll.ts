// Purchase and the words it opens: the letters roll over one after another, like a counter, with a soft blur
// (specs/09-purchase.md). The browser runs the animation; this file only says which letter goes where, and when.
const clamp = (v: number) => Math.max(0, Math.min(1, v));
const STEPS = 16, STAGGER = 34;

/** One letter on its way: `turn` 1 = one row below, 0 = in place, -1 = one row above. */
const frame = (turn: number, blur: number, opacity: number): Keyframe => ({ transform: `translateY(${(turn * 0.65).toFixed(4)}em) perspective(5em) rotateX(${(turn * -85).toFixed(2)}deg)`, filter: `blur(${(blur * 0.117).toFixed(4)}em)`, opacity });
const steps = (f: (t: number) => Keyframe) => Array.from({ length: STEPS + 1 }, (_, i) => f(i / STEPS));
const IN = { time: 520, frames: steps((x) => { const left = (1 - x) ** 3.4; return frame(left, left ** 1.1, clamp((x * 0.52 - 0.02) / 0.28)); }) };
const OUT = { time: 400, frames: steps((x) => { const gone = x ** 1.7; return frame(-gone, gone, 1 - clamp((x * 0.4 - 0.08) / 0.28)); }) };

/** Give every letter its own box, exactly where the browser had set it (boxes alone would lose the kerning). */
function split(word: HTMLElement): HTMLElement[] {
  const text = word.textContent!, node = word.firstChild as Text, r = document.createRange(), size = parseFloat(getComputedStyle(word).fontSize);
  const lefts = Array.from(text, (_, i) => { r.setStart(node, i); r.setEnd(node, i + 1); return r.getBoundingClientRect().left; });
  const letters = Array.from(text, (c) => { const s = document.createElement('span'); s.className = 'lt'; s.textContent = c; return s; });
  word.replaceChildren(...letters);
  // compared with the first letter: the menu hangs on its right edge, so the whole word shifts while it changes
  letters.forEach((s, i) => { const off = lefts[i] - lefts[0] - (s.getBoundingClientRect().left - letters[0].getBoundingClientRect().left); if (Math.abs(off) > 0.01) s.style.marginLeft = `${(off / size).toFixed(4)}em`; });
  return letters;
}

export function roll(menu: HTMLElement) {
  const buy = menu.querySelector<HTMLElement>('.lz')!, sheet = menu.querySelector<HTMLElement>('.sh')!;
  const was = sheet.hidden; sheet.hidden = false;      // laid out for a moment, to measure
  const [on, off, ...items] = Array.from(menu.querySelectorAll<HTMLElement>('.wd'), split);
  sheet.hidden = was;
  const running = new Map<HTMLElement, Animation>();
  const move = (s: HTMLElement, way: typeof IN, delay: number) => {
    const old = running.get(s); let frames = way.frames;
    if (old?.playState === 'running' && way.frames.length) {      // clicked again halfway: go on from where the letter is
      const { transform, filter, opacity } = getComputedStyle(s);
      if (Number(opacity) > 0) frames = [{ transform, filter, opacity }, way.frames[STEPS]];
    }
    old?.cancel();
    running.set(s, s.animate(frames, { duration: way.time, delay, fill: 'both', easing: frames === way.frames ? 'linear' : 'ease-out' }));
  };
  const word = (w: HTMLElement[], way: typeof IN, delay: number, gap = STAGGER) => w.forEach((s, j) => move(s, way, delay + j * gap));
  const name = (open: boolean) => buy.setAttribute('aria-label', open ? 'Close' : 'Purchase');
  menu.classList.add('rolls'); name(false);
  [off, ...items].flat().forEach((s) => { s.style.opacity = '0'; });
  return {
    /** Purchase rolls in when the page starts */
    greet() { word(on, IN, 0); },
    menu(open: boolean) {
      name(open);
      word(open ? on : off, OUT, 0); word(open ? off : on, IN, 70);
      items.forEach((w, i) => (open ? word(w, IN, 160 + i * 90) : word(w, OUT, (items.length - 1 - i) * 60, STAGGER / 2)));
    },
    /** how long closing takes, until the last letter has left */
    out: 600,
  };
}
