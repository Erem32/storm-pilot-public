/** The viewer starts here. It only draws what Python wrote into runs/. */
import { createRanking } from './panel/ranking';
import { describe } from './playback/describe';
import { createPicker } from './playback/picker';
import { createPlayer } from './playback/player';

const element = (id: string) => document.querySelector<HTMLElement>(`#${id}`)!;
const message = element('message');
const alive = element('alive');
const ranking = createRanking();

const player = createPlayer({
  covered: 290, // the width of the panel, the same as in style.css
  onPicture(flight, moment, watched) {
    const { number, label } = flight.watched[watched];
    const result = flight.results[number];
    ranking.show(flight, Math.floor(moment), number);

    const flying = flight.results.filter((one) => moment < one.moment).length;
    alive.textContent = flight.drones > 1 ? `Flying: ${flying} of ${flight.drones}` : '';
    message.textContent = `${label}: ${moment < result.moment ? 'flying' : describe(result, flight)}`;
  },
});

window.addEventListener('unhandledrejection', (event) => {
  message.textContent = String(event.reason.message ?? event.reason);
});

player.start();
const open = (name: string) => player.open(`/runs/${name}`);
const found = await createPicker(open, player.finished).start();
if (!found) message.textContent = 'No flights yet. Run: python -m storm_pilot train first';
