/** The five drones that are furthest right now. */
import type { Flight } from '../playback/flight';

const PLACES = 5;

export function createRanking() {
  const parent = document.querySelector<HTMLOListElement>('#ranking')!;
  const rows = Array.from({ length: PLACES }, () => {
    const row = document.createElement('li');
    row.append(document.createElement('span'), document.createElement('span'));
    parent.append(row);
    return row;
  });

  return {
    show(flight: Flight, moment: number, chosen: number) {
      parent.hidden = flight.drones < PLACES;
      if (parent.hidden) return;
      // A drone that is out keeps the distance it reached.
      const metres = flight.results.map((result, drone) =>
        moment >= result.moment ? result.metres : flight.position[(moment * flight.drones + drone) * 3],
      );
      const order = metres.map((_, drone) => drone);
      // At the same distance, the one that got there first is ahead. Only finished drones are at the same distance.
      order.sort((a, b) => metres[b] - metres[a] || flight.results[a].moment - flight.results[b].moment);
      rows.forEach((row, place) => {
        const drone = order[place];
        row.children[0].textContent = `${place + 1}. Drone ${drone}`;
        row.children[1].textContent = `${metres[drone].toFixed(1)} m`;
        row.classList.toggle('chosen', drone === chosen);
      });
    },
  };
}
