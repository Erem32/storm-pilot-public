/** The panel "Inside this drone": what one drone sees, feels and decides at one moment. */
import type { Flight } from '../playback/flight';
import { showCells } from './cells';
import { showDecision } from './decides';
import { showFeelings } from './feels';
import { showSight } from './sees';

const MARKUP = `
  <h2>Inside this drone</h2>
  <div id="watched" role="group" aria-label="Which drone"></div>

  <h3><b></b> What it sees</h3>
  <div id="sees"></div>
  <p class="hint" id="sees-hint"></p>

  <h3><b></b> What it feels</h3>
  <dl id="feels"></dl>

  <section id="brain">
    <h3><b></b> Its whole brain: <span id="cell-count"></span> cells</h3>
    <div id="cells"></div>
    <p class="hint">Bright white or bright red means active. Dark means silent.</p>
  </section>

  <h3><b></b> What it decides</h3>
  <div id="decides"></div>
`;

export function drawPanel() {
  document.querySelector('#panel')!.innerHTML = MARKUP;
  const element = (id: string) => document.querySelector<HTMLElement>(`#${id}`)!;
  let sees: ReturnType<typeof showSight>;
  const feels = showFeelings(element('feels'));
  const brain = element('brain');
  let cells: ReturnType<typeof showCells>;
  let cellCount = 0;
  const decides = showDecision(element('decides'));

  return {
    /** Drones can have a different number of lasers and cells, so both are built again for every flight. */
    open(flight: Flight) {
      sees = showSight(element('sees'), flight.lasers);
      cellCount = flight.cells ? flight.cells.length / (flight.moments * flight.watched.length) : 0;
      cells = showCells(element('cells'), cellCount);
      element('cell-count').textContent = String(cellCount);
      element('sees-hint').textContent = flight.lasers.blindfolded
        ? 'This drone is blindfolded. It feels its speed and height, but it sees nothing.'
        : 'Metres to the next surface. Green is free, red is close.';
    },
    /** watched is the place in flight.watched, not the number of the drone. */
    show(flight: Flight, watched: number, moment: number) {
      const row = moment * flight.watched.length + watched;
      const part = (numbers: Float32Array, size: number) => numbers.subarray(row * size, (row + 1) * size);
      sees(part(flight.laserMetres, flight.lasers.directions.length));
      feels(part(flight.feels, 6), flight.airPush && part(flight.airPush, 3));
      brain.hidden = !flight.cells || flight.watched[watched].brain === false;
      if (flight.cells) cells(part(flight.cells, cellCount));
      decides(part(flight.wish, 3));
    },
  };
}
