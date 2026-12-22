/** Buttons to choose which drone to look inside: the best, an average one, or one that crashed. */
import type { Flight } from '../playback/flight';

export function createWatchedButtons(onChoose: (watched: number) => void) {
  const parent = document.querySelector<HTMLElement>('#watched')!;

  function choose(watched: number) {
    [...parent.children].forEach((button, i) => button.setAttribute('aria-pressed', String(i === watched)));
    onChoose(watched);
  }

  return {
    open(flight: Flight) {
      const buttons = flight.watched.map(({ label }, i) => {
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = label;
        button.addEventListener('click', () => choose(i));
        return button;
      });
      parent.replaceChildren(...buttons);
      parent.hidden = buttons.length < 2;
      choose(0);
    },
  };
}
