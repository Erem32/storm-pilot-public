/** Plays a flight: the 3D scene, the time bar and the panel. The viewer and the public page both use it. */
import { drawPanel } from '../panel/panel';
import { createWatchedButtons } from '../panel/watched';
import { createStage } from '../scene/stage';
import { drawWorld, type World } from '../scene/world';
import { createClock } from './clock';
import { loadFlight, type Flight } from './flight';

interface Options {
  covered?: number; // pixels of the stage that are hidden behind something on the right
  scrolls?: boolean; // the stage is part of a longer page
  onPicture: (flight: Flight, moment: number, watched: number) => void; // for everything else on the page
}

export function createPlayer({ covered, scrolls, onPicture }: Options) {
  const stage = createStage(document.querySelector<HTMLCanvasElement>('#stage')!, { covered, scrolls });
  const clock = createClock();
  const panel = drawPanel();
  const watchedButtons = createWatchedButtons((choice) => (watched = choice));

  let watched = 0; // the place in flight.watched
  let flight: Flight | undefined;
  let world: World | undefined;
  let newest = ''; // the folder that was asked for last

  /** Replaces everything on the stage with another flight. */
  async function open(folder: string) {
    newest = folder;
    flight = undefined; // nothing is drawn while it loads. If that fails, the error stays on the screen
    const next = await loadFlight(folder);
    if (folder !== newest) return; // somebody clicked on another one in the meantime

    world?.remove();
    world = drawWorld(next);
    stage.scene.add(world.object);
    panel.open(next);
    watchedButtons.open(next);
    stage.lookAt(world.positionOf(0, 0), next.drones > 1 ? 11 : 6);
    clock.restart(next.moments, next.moments_per_second);
    flight = next;
  }

  /** Draws one picture. The browser calls this about 60 times per second. */
  function draw(seconds: number) {
    if (!flight || !world) return;
    const moment = clock.tick(seconds);
    world.show(watched, moment);
    stage.follow(world.positionOf(watched, moment));
    const end = flight.results[flight.watched[watched].number].moment;
    panel.show(flight, watched, Math.min(Math.floor(moment), end));
    onPicture(flight, moment, watched);
  }

  return { open, start: () => stage.start(draw), finished: clock.finished };
}
