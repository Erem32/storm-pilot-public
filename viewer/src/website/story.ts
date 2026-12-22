/** The buttons "Generation 1, 10, 50, 150". Until the visitor touches something, the page goes through them by itself. */
import type { Results } from './results';

const SHOW_EACH = 10_000; // milliseconds

export function createStory(generations: Results['generations'], open: (folder: string) => Promise<void>) {
  const parent = document.querySelector<HTMLElement>('#story')!;
  let next: ReturnType<typeof setTimeout> | undefined;

  const buttons = generations.map(({ number, finished, drones }, place) => {
    const button = document.createElement('button');
    button.type = 'button';
    const [title, result] = [document.createElement('b'), document.createElement('span')];
    title.textContent = `Generation ${number}`;
    result.textContent = `${finished} of ${drones} finish`;
    button.append(title, result);
    button.addEventListener('click', () => show(place));
    return button;
  });
  parent.replaceChildren(...buttons);

  async function show(place: number) {
    buttons.forEach((button, i) => button.setAttribute('aria-pressed', String(i === place)));
    await open(`data/${generations[place].flight}`);
  }

  async function tour(place: number) {
    await show(place);
    if (place + 1 < buttons.length) next = setTimeout(() => tour(place + 1), SHOW_EACH);
  }

  for (const event of ['pointerdown', 'keydown']) window.addEventListener(event, () => clearTimeout(next));
  return { tour };
}
