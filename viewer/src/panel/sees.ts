/** The lasers as a small picture, seen from the drone: 3 rows of 5, and one box each for up and down. */
import { distanceColor } from '../scene/lasers';

export function showSight(parent: HTMLElement) {
  // Where laser 0 to 16 is in the grid: 15 to the front, then up, then down.
  const places = Array.from({ length: 15 }, (_, laser) => [Math.floor(laser / 5) + 1, (laser % 5) + 1]);
  places.push([1, 7], [3, 7]);

  const boxes = places.map(([row, column]) => {
    const box = document.createElement('span');
    box.style.gridArea = `${row} / ${column}`;
    parent.append(box);
    return box;
  });
  boxes[15].title = 'Up';
  boxes[16].title = 'Down';

  return (metres: Float32Array, range: number) => {
    boxes.forEach((box, laser) => {
      const arrow = laser === 15 ? '↑' : laser === 16 ? '↓' : '';
      box.textContent = arrow + metres[laser].toFixed(1);
      box.style.background = distanceColor(metres[laser], range).getStyle();
    });
  };
}
