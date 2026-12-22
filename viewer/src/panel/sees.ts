/** The lasers as a small picture, seen from the drone: a grid of 3 to 7 rows, and one box each for up and down. */
import { laserGrid, type Flight } from '../playback/flight';
import { distanceColor } from '../scene/lasers';

const ROOM_FOR_NUMBERS = 9; // with more columns, the colours have to be enough

export function showSight(parent: HTMLElement, lasers: Flight['lasers']) {
  const { directions, range, blindfolded } = lasers;
  const { rows, columns } = laserGrid(lasers);
  const inGrid = rows * columns;
  parent.style.gridTemplateColumns = `repeat(${columns}, 1fr) 6px 1.2fr`;

  const boxes = directions.map((_, laser) => {
    const [row, column] =
      laser < inGrid ? [Math.floor(laser / columns) + 1, (laser % columns) + 1] : [laser === inGrid ? 1 : rows, columns + 2];
    const box = document.createElement('span');
    box.style.gridArea = `${row} / ${column}`;
    return box;
  });
  parent.replaceChildren(...boxes);
  const [up, down] = boxes.slice(inGrid);
  parent.classList.toggle('many', columns > ROOM_FOR_NUMBERS);
  up.title = 'Up';
  down.title = 'Down';

  return (metres: Float32Array) => {
    boxes.forEach((box, laser) => {
      const arrow = box === up ? '↑' : box === down ? '↓' : '';
      if (columns > ROOM_FOR_NUMBERS) box.textContent = arrow;
      else box.textContent = arrow + (blindfolded ? '?' : metres[laser].toFixed(columns > 5 ? 0 : 1));
      box.style.background = blindfolded ? 'var(--line)' : distanceColor(metres[laser], range).getStyle();
    });
  };
}
