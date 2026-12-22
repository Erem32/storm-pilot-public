/** Everything flat in a film: title, counter, and what the yellow drone sees. Drawn over the 3D picture. */
import { laserGrid, type Flight } from '../playback/flight';
import { distanceColor } from '../scene/lasers';
import type { Shot } from './films';

const FONT = 'Archivo, "Segoe UI", system-ui, sans-serif';

export function drawCaptions(paint: CanvasRenderingContext2D, shot: Shot, flight: Flight, watched: number, moment: number) {
  const { width, height } = paint.canvas;
  const write = (text: string, x: number, y: number, size: number, color: string, weight = 400) => {
    paint.font = `${weight} ${size}px ${FONT}`;
    paint.fillStyle = color;
    paint.fillText(text, x, y);
  };

  if (shot.caption) {
    const shade = paint.createLinearGradient(0, height - 320, 0, height);
    shade.addColorStop(0, 'rgb(20 10 11 / 0%)');
    shade.addColorStop(1, 'rgb(20 10 11 / 90%)');
    paint.fillStyle = shade;
    paint.fillRect(0, height - 320, width, 320);

    const willFinish = flight.results.filter(({ ending }) => ending === 'finished').length;
    write(shot.caption.title, 80, height - 172, 72, '#f3e8e3', 700);
    write(shot.caption.text, 80, height - 116, 34, '#dccac4');
    write(`${willFinish} of ${flight.drones} reach the end of this course.`, 80, height - 64, 34, '#ffc14d', 600);
  }
  if (shot.speed) write(`${shot.speed}× speed`, width - 230, height - 64, 34, '#dccac4');

  const flying = flight.results.filter((result) => moment < result.moment).length;
  const finished = flight.results.filter((result) => result.ending === 'finished' && moment >= result.moment).length;
  const size = shot.caption ? 44 : 72;
  write(`Flying: ${flying} of ${flight.drones}`, 80, 56 + size, size, '#f3e8e3', 600);
  if (finished > 0) write(`Finished: ${finished}`, 80, 66 + 2 * size, size, '#8fd19e', 600);

  drawSight(paint, flight, watched, Math.min(Math.floor(moment), flight.results[flight.watched[watched].number].moment));
}

/** The same grid as in the panel of the viewer. */
function drawSight(paint: CanvasRenderingContext2D, flight: Flight, watched: number, moment: number) {
  const { directions, range } = flight.lasers;
  const { rows, columns } = laserGrid(flight.lasers);
  const box = 330 / columns;
  const space = columns > 9 ? 2 : 4; // between the boxes
  const left = paint.canvas.width - 410;
  paint.fillStyle = 'rgb(29 16 18 / 85%)';
  paint.fillRect(left - 24, 48, 330 + 48, box * rows + 96);
  paint.font = `600 24px ${FONT}`;
  paint.fillStyle = '#ffc14d';
  paint.fillText('What the yellow drone sees', left, 90);

  const row = (moment * flight.watched.length + watched) * directions.length;
  for (let laser = 0; laser < columns * rows; laser++) {
    const metres = flight.laserMetres[row + laser];
    paint.fillStyle = distanceColor(metres, range).getStyle();
    paint.fillRect(left + (laser % columns) * box, 114 + Math.floor(laser / columns) * box, box - space, box - space);
  }
}
