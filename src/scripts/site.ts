// The small amount of script every page shares: the header turning to glass on scroll, the big
// menu, sections fading in once, and (home page) the opening sequence.
// Without JavaScript the site is a normal static page: all content visible, menu button jumps
// to the links in the footer.
const root = document.documentElement;
const motion = root.classList.contains('motion');
const $$ = <T extends HTMLElement = HTMLElement>(sel: string, scope: ParentNode = document) => Array.from(scope.querySelectorAll<T>(sel));

// ───────────────────────── header ─────────────────────────
const header = document.querySelector<HTMLElement>('.site-header');
if (header) {
  const onScroll = () => header.classList.toggle('is-top', window.scrollY < 24);
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
}

// ───────────────────────── big menu ─────────────────────────
const menu = document.querySelector<HTMLDialogElement>('#site-menu');
if (menu && typeof menu.showModal === 'function') {
  const tabs = $$<HTMLButtonElement>('[data-menu-tab]', menu);
  const panels = $$('[role="tabpanel"]', menu);
  const select = (i: number, focus = false) => {
    tabs.forEach((tab, n) => {
      tab.setAttribute('aria-selected', String(n === i));
      tab.tabIndex = n === i ? 0 : -1;
    });
    panels.forEach((panel, n) => { panel.hidden = n !== i; });
    if (focus) tabs[i].focus();
    tabs[i].scrollIntoView({ block: 'nearest', inline: 'nearest' });
  };
  tabs.forEach((tab, i) => {
    tab.addEventListener('click', () => select(i));
    tab.addEventListener('keydown', (e) => {
      const step = e.key === 'ArrowDown' || e.key === 'ArrowRight' ? 1 : e.key === 'ArrowUp' || e.key === 'ArrowLeft' ? -1 : 0;
      if (!step) return;
      e.preventDefault();
      select((i + step + tabs.length) % tabs.length, true);
    });
  });
  $$('[data-menu-open]').forEach((btn) => btn.addEventListener('click', (e) => {
    e.preventDefault();
    // Open on the section the visitor is already in.
    const current = document.querySelector('.nav-link[aria-current="page"]')?.textContent?.trim();
    const at = tabs.findIndex((tab) => tab.textContent?.trim() === current);
    select(at < 0 ? 0 : at);
    menu.showModal();
  }));
  $$('[data-menu-close]', menu).forEach((btn) => btn.addEventListener('click', () => menu.close()));
  // A click on the dimmed page around the panel closes it; so does following a link to a part of this page.
  menu.addEventListener('click', (e) => {
    if (e.target === menu || (e.target as HTMLElement).closest('a')) menu.close();
  });
}

// ───────────────────────── sections fade in once ─────────────────────────
if (motion && 'IntersectionObserver' in window) {
  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('is-in');
      io.unobserve(entry.target);
    });
  }, { rootMargin: '0px 0px -8% 0px' });
  $$('[data-reveal]').forEach((el) => io.observe(el));
} else {
  $$('[data-reveal]').forEach((el) => el.classList.add('is-in'));
}

// ───────────────────────── opening sequence (home page) ─────────────────────────
const intro = document.querySelector<HTMLElement>('[data-intro]');
if (intro) {
  if (!motion || getComputedStyle(intro).display === 'none') {
    intro.remove();
  } else {
    try { sessionStorage.setItem('fse-intro', '1'); } catch { /* private mode: the intro simply plays again */ }
    root.classList.add('intro-lock');
    window.scrollTo(0, 0);
    const unlock = () => root.classList.remove('intro-lock');
    import('./intro')
      .then(({ runIntro }) => runIntro(intro, { onReveal: unlock }))
      .catch((err) => { console.error('intro failed', err); intro.remove(); unlock(); });
  }
}

// Tell the failsafe in <head> that the script started correctly.
(window as unknown as { __fse?: boolean }).__fse = true;
