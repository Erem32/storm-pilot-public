/** The viewer starts here. It only draws what Python wrote into runs/. */
import * as THREE from 'three';
import { drawPanel } from './panel/panel';
import { createClock } from './playback/clock';
import { describe } from './playback/describe';
import { listFlights, loadFlight, type Flight } from './playback/flight';
import { drawCorridor } from './scene/corridor';
import { drawDrones } from './scene/drones';
import { drawLasers } from './scene/lasers';
import { drawObstacles } from './scene/obstacles';
import { createStage } from './scene/stage';

const stage = createStage(document.querySelector<HTMLCanvasElement>('#stage')!);
const message = document.querySelector<HTMLParagraphElement>('#message')!;
const picker = document.querySelector<HTMLSelectElement>('#flight')!;
const clock = createClock();
const panel = drawPanel();

let world = new THREE.Group();
let flight: Flight | undefined;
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
  clock.restart(next.moments, next.moments_per_second);
  flight = next;
}

stage.start((seconds) => {
  if (!flight) return;
  const moment = clock.tick(seconds);
  drones.show(moment);
  const position = drones.positionOf(0, moment);
  const result = flight.results[0];
  stage.follow(position);
  lasers.show(0, moment, position, moment < result.moment);
  panel.show(flight, 0, Math.min(Math.floor(moment), result.moment));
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
