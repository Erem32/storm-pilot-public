/** The viewer starts here. It only draws what Python wrote into runs/. */
import { listFlights, loadFlight } from './playback/flight';
import { drawCorridor } from './scene/corridor';
import { drawDrones } from './scene/drones';
import { createStage } from './scene/stage';

const stage = createStage(document.querySelector<HTMLCanvasElement>('#stage')!);
const message = document.querySelector<HTMLParagraphElement>('#message')!;

const names = await listFlights();
if (names.length === 0) {
  message.textContent = 'No flights yet. Run: python -m storm_pilot fly';
} else {
  const flight = await loadFlight(names[0]);
  const { length, width, height } = flight.corridor;
  message.textContent = `Corridor: ${width} m wide, ${height} m high, ${length} m long`;

  const drones = drawDrones(flight);
  stage.scene.add(drawCorridor(flight.corridor), drones.object);
  drones.show(0);
}

stage.start();
