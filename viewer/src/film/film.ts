/** The film studio. It draws one picture after the other, however long each takes, and sends them to FFmpeg. */
import { loadFlight } from '../playback/flight';
import { createStage } from '../scene/stage';
import { drawWorld } from '../scene/world';
import { drawCaptions } from './captions';
import { FILMS, type Shot } from './films';

const SIZE = { width: 1920, height: 1080 };
const PICTURES_PER_SECOND = 60;

const status = document.querySelector<HTMLParagraphElement>('#status')!;
const canvas = document.querySelector<HTMLCanvasElement>('#film')!;
Object.assign(canvas, SIZE);
const paint = canvas.getContext('2d')!;
const stage = createStage(document.createElement('canvas'), { size: SIZE });

async function filmShot(shot: Shot) {
  const flight = await loadFlight(`/runs/${shot.flight}`);
  const world = drawWorld(flight);
  const watched = Math.max(0, flight.watched.findIndex(({ label }) => label === (shot.watched ?? 'Best')));
  const start = shot.from * flight.moments_per_second;
  const momentsPerPicture = ((shot.speed ?? 1) * flight.moments_per_second) / PICTURES_PER_SECOND;
  stage.scene.add(world.object);
  stage.lookAt(world.positionOf(watched, start), 10);

  for (let picture = 0; picture < shot.seconds * PICTURES_PER_SECOND; picture++) {
    const moment = Math.min(start + picture * momentsPerPicture, flight.moments - 1);
    world.show(watched, moment);
    stage.follow(world.positionOf(watched, moment));
    stage.render();
    paint.drawImage(stage.canvas, 0, 0);
    drawCaptions(paint, shot, flight, watched, moment);

    const image = await new Promise<Blob | null>((done) => canvas.toBlob(done, 'image/jpeg', 0.95));
    await send('picture', image!);
    if (picture % 30 === 0) status.textContent = `${shot.flight}: ${(picture / PICTURES_PER_SECOND).toFixed(0)} s`;
  }
  world.remove();
}

async function send(what: string, body?: Blob) {
  const answer = await fetch(`/film-server/${what}`, { method: 'POST', body });
  if (!answer.ok) throw new Error(await answer.text());
  return answer.text();
}

const name = new URLSearchParams(location.search).get('film') ?? '';
const shots = FILMS[name];
if (!shots) {
  status.textContent = `Choose a film: ${Object.keys(FILMS).map((film) => `/film.html?film=${film}`).join(', ')}`;
} else {
  try {
    await send(`start?name=${name}&speed=${PICTURES_PER_SECOND}`);
    for (const shot of shots) await filmShot(shot);
    status.textContent = `Done: ${await send('stop')}`;
  } catch (error) {
    status.textContent = `Failed: ${error}`;
  }
}
