// The blank store pages: only Purchase works.
import { purchase } from './purchase';
void purchase(document.querySelector<HTMLElement>('[data-shop]')!).arrive();
(window as unknown as { __fse?: boolean }).__fse = true;
