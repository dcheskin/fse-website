// Purchase, on the showcase and in the store: opens the two shop pages under the word. The letters roll in roll.ts.
import { roll } from './roll';

export function purchase(root: HTMLElement) {
  const $ = <T extends HTMLElement = HTMLElement>(s: string) => root.querySelector<T>(s)!;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const buy = $<HTMLButtonElement>('[data-buy]'), veil = $('.veil'), sheet = $('.sh');
  const open = () => buy.getAttribute('aria-expanded') === 'true';
  let closing = 0, words: ReturnType<typeof roll> | undefined;
  function set(on: boolean) {
    if (on === open()) return;
    clearTimeout(closing);
    buy.setAttribute('aria-expanded', String(on));
    veil.classList.toggle('out', !on);
    sheet.inert = !on;
    if (on) veil.hidden = sheet.hidden = false;
    words?.menu(on);
    if (!on) closing = window.setTimeout(() => { veil.hidden = sheet.hidden = true; }, still ? 0 : words?.out ?? 200);
  }
  buy.addEventListener('click', () => set(!open()));
  veil.addEventListener('click', () => set(false));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && open()) { set(false); buy.focus(); } });
  window.addEventListener('pageshow', (e) => { if (e.persisted) set(false); });      // back button: the page returns as it was left, with the menu open
  return {
    open,
    /** The word rolls in once the page is up. */
    async arrive() {
      try {
        if (!still) { await document.fonts.load('600 38px "Inter Tight"', 'Purchase'); words = roll($('.pk')); if (open()) words.menu(true); else words.greet(); }
      } catch (err) { console.error('roll failed', err); }
      root.classList.add('ready');
    },
  };
}
