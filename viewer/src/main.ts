/** The viewer starts here. It only draws what Python wrote into runs/. */
import * as THREE from 'three';
import { createClock } from './playback/clock';
import { describe } from './playback/describe';
import { listFlights, loadFlight, type Flight } from './playback/flight';
import { drawCorridor } from './scene/corridor';
import { drawDrones } from './scene/drones';
import { drawObstacles } from './scene/obstacles';
import { createStage } from './scene/stage';

const stage = createStage(document.querySelector<HTMLCanvasElement>('#stage')!);
const message = document.querySelector<HTMLParagraphElement>('#message')!;
const picker = document.querySelector<HTMLSelectElement>('#flight')!;
const clock = createClock();

let world = new THREE.Group();
let flight: Flight | undefined;
let drones: ReturnType<typeof drawDrones>;

/** Replaces everything on the stage with another flight. */
async function open(name: string) {
  flight = await loadFlight(name);

  stage.scene.remove(world);
  drones = drawDrones(flight);
  world = new THREE.Group().add(drawCorridor(flight.corridor), drawObstacles(flight.course.boxes), drones.object);
  stage.scene.add(world);
  clock.restart(flight.moments, flight.moments_per_second);
}

stage.start((seconds) => {
  if (!flight) return;
  const moment = clock.tick(seconds);
  drones.show(moment);
  stage.follow(drones.positionOf(0, moment));

  const result = flight.results[0];
  message.textContent = `Pilot: ${flight.pilot}. ${moment >= result.moment ? describe(result, flight) : 'Flying'}`;
});

window.addEventListener('unhandledrejection', (event) => {
  message.textContent = String(event.reason.message ?? event.reason);
});

const names = await listFlights();
picker.replaceChildren(...names.map((name) => new Option(name)));
picker.addEventListener('change', () => open(picker.value));
if (names.length > 0) await open(names[0]);
else message.textContent = 'No flights yet. Run: python -m storm_pilot fly';
