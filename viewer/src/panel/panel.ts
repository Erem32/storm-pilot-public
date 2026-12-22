/** The panel "Inside this drone": what one drone sees, feels and decides at one moment. */
import type { Flight } from '../playback/flight';
import { showCells } from './cells';
import { showDecision } from './decides';
import { showFeelings } from './feels';
import { showSight } from './sees';

export function drawPanel() {
  const element = (id: string) => document.querySelector<HTMLElement>(`#${id}`)!;
  let sees: ReturnType<typeof showSight>;
  const feels = showFeelings(element('feels'));
  const brain = element('brain');
  const cells = showCells(element('cells'));
  const decides = showDecision(element('decides'));

  return {
    /** Different drones can have a different number of lasers, so the grid is built again for every flight. */
    open(flight: Flight) {
      sees = showSight(element('sees'), flight.lasers);
      element('sees-hint').textContent = flight.lasers.blindfolded
        ? 'This drone is blindfolded. It feels its speed and height, but it sees nothing.'
        : 'Metres to the next surface. Green is free, red is close.';
    },
    /** watched is the place in flight.watched, not the number of the drone. */
    show(flight: Flight, watched: number, moment: number) {
      const row = moment * flight.watched.length + watched;
      const part = (numbers: Float32Array, size: number) => numbers.subarray(row * size, (row + 1) * size);
      sees(part(flight.laserMetres, flight.lasers.directions.length));
      feels(part(flight.feels, 6));
      brain.hidden = !flight.cells;
      if (flight.cells) cells(part(flight.cells, 8));
      decides(part(flight.wish, 3));
    },
  };
}
