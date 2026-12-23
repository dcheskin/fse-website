// The store pages: Purchase, and on Motorsport the list of picked services that goes into an e-mail to the shop.
import { purchase } from './purchase';

const root = document.querySelector<HTMLElement>('[data-shop]')!;
const list = root.querySelector<HTMLElement>('[data-list]');
if (list) {
  const picks = Array.from(root.querySelectorAll<HTMLInputElement>('[data-pick]'));
  const count = list.querySelector('[data-count]')!, send = list.querySelector<HTMLAnchorElement>('[data-send]')!;
  const update = () => {
    const names = picks.filter((p) => p.checked).map((p) => p.value);
    list.hidden = !names.length;
    root.classList.toggle('picked', !!names.length);
    count.textContent = String(names.length);
    send.href = `mailto:${list.dataset.to}?subject=${encodeURIComponent('Motorsport request')}&body=${encodeURIComponent(`Hi FSE,\n\nI need:\n${names.map((n) => `- ${n}`).join('\n')}\n\nMy car:\nTrack and date:\nPhone:\n`)}`;
  };
  root.addEventListener('change', update);
  window.addEventListener('pageshow', update);      // the browser may bring back earlier picks
  update();
}
void purchase(root).arrive();
(window as unknown as { __fse?: boolean }).__fse = true;
