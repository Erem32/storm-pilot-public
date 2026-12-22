/** The viewer starts here. It only draws what Python wrote into runs/. */
import { drawPanel } from './panel/panel';
import { createWatchedButtons } from './panel/watched';
import { createRanking } from './panel/ranking';
import { createClock } from './playback/clock';
import { describe } from './playback/describe';
import { loadFlight, type Flight } from './playback/flight';
import { createPicker } from './playback/picker';
import { createStage } from './scene/stage';
import { drawWorld, type World } from './scene/world';

const element = <T extends HTMLElement>(id: string) => document.querySelector<T>(`#${id}`)!;
const message = element('message');
const alive = element('alive');

const stage = createStage(element<HTMLCanvasElement>('stage'));
const clock = createClock();
const panel = drawPanel();
const ranking = createRanking();
const watchedButtons = createWatchedButtons((choice) => (watched = choice));

let watched = 0; // the place in flight.watched
let flight: Flight | undefined;
let world: World | undefined;

/** Replaces everything on the stage with another flight. */
async function open(name: string) {
  flight = undefined; // nothing is drawn while it loads. If that fails, the error stays on the screen
  const next = await loadFlight(name);

  world?.remove();
  world = drawWorld(next);
  stage.scene.add(world.object);
  panel.open(next);
  watchedButtons.open(next);
  stage.lookAt(world.positionOf(0, 0), next.drones > 1 ? 11 : 6);
  clock.restart(next.moments, next.moments_per_second);
  flight = next;
}

/** Draws one picture. The browser calls this about 60 times per second. */
function draw(seconds: number) {
  if (!flight || !world) return;
  const moment = clock.tick(seconds);
  const { number, label } = flight.watched[watched];
  const result = flight.results[number];

  world.show(watched, moment);
  stage.follow(world.positionOf(watched, moment));
  panel.show(flight, watched, Math.min(Math.floor(moment), result.moment));
  ranking.show(flight, Math.floor(moment), number);

  const flying = flight.results.filter((one) => moment < one.moment).length;
  alive.textContent = flight.drones > 1 ? `Flying: ${flying} of ${flight.drones}` : '';
  message.textContent = `${label}: ${moment < result.moment ? 'flying' : describe(result, flight)}`;
}

window.addEventListener('unhandledrejection', (event) => {
  message.textContent = String(event.reason.message ?? event.reason);
});

stage.start(draw);
const found = await createPicker(open, clock.finished).start();
if (!found) message.textContent = 'No flights yet. Run: python -m storm_pilot train first';
