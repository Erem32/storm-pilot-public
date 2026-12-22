/** Chooses what to watch: a flight or a training run, and which generation of it. Looks for new ones all the time. */
import { flightName, listEntries, type Entry } from './flight';

const LOOK_AGAIN = 2000; // milliseconds

export function createPicker(open: (flight: string) => Promise<void>, flightIsOver: () => boolean) {
  const select = document.querySelector<HTMLSelectElement>('#flight')!;
  const buttons = document.querySelector<HTMLElement>('#generations')!;

  let entries: Entry[] = [];
  let chosen = ''; // name of the entry
  let generation: number | undefined;
  let followNewest = true; // until somebody clicks on a generation

  const entry = () => entries.find(({ name }) => name === chosen);

  async function watch(name: string, newGeneration?: number) {
    chosen = name;
    generation = newGeneration ?? entry()?.generations.at(-1);
    drawButtons();
    await open(flightName(entry()!, generation));
  }

  function drawButtons() {
    select.replaceChildren(...entries.map(({ name }) => new Option(name, name, false, name === chosen)));
    const generations = entry()?.generations ?? [];
    const numbers = generations.map((number) => {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = String(number);
      button.setAttribute('aria-pressed', String(number === generation));
      button.addEventListener('click', () => {
        followNewest = number === generations.at(-1);
        watch(chosen, number);
      });
      return button;
    });
    buttons.replaceChildren(...(numbers.length ? ['Generation', ...numbers] : []));
  }

  /** While a training is running, new generations appear by themselves. */
  async function lookForNew() {
    const before = JSON.stringify(entries);
    entries = await listEntries();
    if (JSON.stringify(entries) !== before) drawButtons();
    const newest = entry()?.generations.at(-1);
    if (followNewest && newest !== generation && flightIsOver()) await watch(chosen, newest);
  }

  select.addEventListener('change', () => {
    followNewest = true;
    watch(select.value);
  });

  return {
    /** Opens the newest entry. Returns false if there is nothing to watch yet. */
    async start(): Promise<boolean> {
      entries = await listEntries();
      setInterval(() => lookForNew().catch(() => {}), LOOK_AGAIN); // a failed look is simply tried again
      if (entries.length === 0) return false;
      await watch(entries[0].name);
      return true;
    },
  };
}
