/** The lasers as a small picture, seen from the drone: 3 rows, and one box each for up and down. */
import type { Flight } from '../playback/flight';
import { distanceColor } from '../scene/lasers';

const ROWS = 3;

export function showSight(parent: HTMLElement, { directions, range, blindfolded }: Flight['lasers']) {
  const inGrid = directions.length - 2; // the last two look up and down
  const columns = inGrid / ROWS;
  parent.style.gridTemplateColumns = `repeat(${columns}, 1fr) 6px 1.2fr`;

  const boxes = directions.map((_, laser) => {
    const [row, column] =
      laser < inGrid ? [Math.floor(laser / columns) + 1, (laser % columns) + 1] : [laser === inGrid ? 1 : ROWS, columns + 2];
    const box = document.createElement('span');
    box.style.gridArea = `${row} / ${column}`;
    return box;
  });
  parent.replaceChildren(...boxes);
  const [up, down] = boxes.slice(inGrid);
  up.title = 'Up';
  down.title = 'Down';

  return (metres: Float32Array) => {
    boxes.forEach((box, laser) => {
      const arrow = box === up ? '↑' : box === down ? '↓' : '';
      box.textContent = arrow + (blindfolded ? '?' : metres[laser].toFixed(columns > 5 ? 0 : 1));
      box.style.background = blindfolded ? 'var(--line)' : distanceColor(metres[laser], range).getStyle();
    });
  };
}
