/** The buttons "Generation 1, 10, 50, 150" and "The champion". Until the visitor touches something, the page goes through them by itself. */
import type { Results } from './results';

const SHOW_EACH = 10_000; // milliseconds

export function createStory({ generations, champion }: Results, open: (folder: string) => Promise<void>) {
  const flights = [
    ...generations.map(({ flight, number, finished, drones }) => ({
      flight,
      title: `Generation ${number}`,
      text: `${finished} of ${drones} finish`,
    })),
    {
      flight: champion.flight,
      title: 'Champion, in a storm',
      text: `${champion.finished} of ${champion.drones} finish`,
    },
  ];

  const parent = document.querySelector<HTMLElement>('#story')!;
  let next: ReturnType<typeof setTimeout> | undefined;

  const buttons = flights.map((flight, place) => {
    const button = document.createElement('button');
    button.type = 'button';
    const [title, result] = [document.createElement('b'), document.createElement('span')];
    title.textContent = flight.title;
    result.textContent = flight.text;
    button.append(title, result);
    button.addEventListener('click', () => show(place));
    return button;
  });
  parent.replaceChildren(...buttons);

  async function show(place: number) {
    buttons.forEach((button, i) => button.setAttribute('aria-pressed', String(i === place)));
    await open(`data/${flights[place].flight}`);
  }

  async function tour(place: number) {
    await show(place);
    if (place + 1 < buttons.length) next = setTimeout(() => tour(place + 1), SHOW_EACH);
  }

  for (const event of ['pointerdown', 'keydown']) window.addEventListener(event, () => clearTimeout(next));
  return { tour };
}
