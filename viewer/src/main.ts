/** The viewer starts here. It only draws what Python wrote into runs/. */
import * as THREE from 'three';
import { drawPanel } from './panel/panel';
import { createWatchedButtons } from './panel/watched';
import { createRanking } from './panel/ranking';
import { createClock } from './playback/clock';
import { describe } from './playback/describe';
import { listFlights, loadFlight, type Flight } from './playback/flight';
import { drawCorridor } from './scene/corridor';
import { drawDrones } from './scene/drones';
import { drawLasers } from './scene/lasers';
import { drawObstacles } from './scene/obstacles';
import { createStage } from './scene/stage';

const element = <T extends HTMLElement>(id: string) => document.querySelector<T>(`#${id}`)!;
const message = element('message');
const alive = element('alive');
const picker = element<HTMLSelectElement>('flight');

const stage = createStage(element<HTMLCanvasElement>('stage'));
const clock = createClock();
const panel = drawPanel();
const ranking = createRanking();
const watchedButtons = createWatchedButtons((choice) => (watched = choice));

let watched = 0; // the place in flight.watched
let flight: Flight | undefined;
let world = new THREE.Group();
let drones: ReturnType<typeof drawDrones>;
let lasers: ReturnType<typeof drawLasers>;

/** Replaces everything on the stage with another flight. */
async function open(name: string) {
  const next = await loadFlight(name);

  stage.scene.remove(world);
  drones = drawDrones(next);
  lasers = drawLasers(next);
  world = new THREE.Group().add(
    drawCorridor(next.corridor),
    drawObstacles(next.course.boxes),
    drones.object,
    lasers.object,
  );
  stage.scene.add(world);
  watchedButtons.open(next);
  stage.lookAt(drones.positionOf(0, 0), next.drones > 1 ? 11 : 6);
  clock.restart(next.moments, next.moments_per_second);
  flight = next;
}

/** Draws one picture. The browser calls this about 60 times per second. */
function draw(seconds: number) {
  if (!flight) return;
  const moment = clock.tick(seconds);
  const { number, label } = flight.watched[watched];
  const result = flight.results[number];
  const position = drones.positionOf(number, moment);

  drones.show(moment, number);
  lasers.show(watched, moment, position, moment < result.moment);
  panel.show(flight, watched, Math.min(Math.floor(moment), result.moment));
  ranking.show(flight, Math.floor(moment), number);
  stage.follow(position);

  const flying = flight.results.filter((one) => moment < one.moment).length;
  alive.textContent = flight.drones > 1 ? `Flying: ${flying} of ${flight.drones}` : '';
  message.textContent = `${label}: ${moment < result.moment ? 'flying' : describe(result, flight)}`;
}

window.addEventListener('unhandledrejection', (event) => {
  message.textContent = String(event.reason.message ?? event.reason);
});

stage.start(draw);
const names = await listFlights();
picker.replaceChildren(...names.map((name) => new Option(name)));
picker.addEventListener('change', () => open(picker.value));
if (names.length > 0) await open(names[0]);
else message.textContent = 'No flights yet. Run: python -m storm_pilot fly';
