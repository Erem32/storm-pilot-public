/** Chooses what to watch: a flight or a training run, and which generation of it. Looks for new ones all the time. */
import { flightName, listEntries, type Entry } from './flight';

const LOOK_AGAIN = 2000; // milliseconds
const WATCH_AT_LEAST = 8000; // milliseconds before it goes on to a newer generation

export function createPicker(open: (flight: string) => Promise<void>, flightIsOver: () => boolean) {
  const select = document.querySelector<HTMLSelectElement>('#flight')!;
  const buttons = document.querySelector<HTMLElement>('#generations')!;

  let entries: Entry[] = [];
  let chosen = ''; // name of the entry
  let generation: number | undefined;
  let followNewest = true; // until somebody clicks on an older generation
  let openedAt = 0;

  const entry = () => entries.find(({ name }) => name === chosen);

  async function watch(name: string, newGeneration?: number) {
    chosen = name;
    generation = newGeneration ?? entry()?.generations.at(-1);
    openedAt = performance.now();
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

  /** While a training is running, new runs and new generations open by themselves. */
  async function lookForNew() {
    const before = entries;
    entries = await listEntries();
    if (JSON.stringify(entries) !== JSON.stringify(before)) drawButtons();
    if (!followNewest || entries.length === 0) return;

    const isNew = !before.some(({ name }) => name === entries[0].name);
    if (isNew) return watch(entries[0].name);
    const newest = entry()?.generations.at(-1);
    const seenEnough = flightIsOver() || performance.now() - openedAt > WATCH_AT_LEAST;
    if (newest !== generation && seenEnough) await watch(chosen, newest);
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
