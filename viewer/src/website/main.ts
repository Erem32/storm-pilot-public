/** The public page starts here. It plays recorded flights and shows measured results. */
import { createPlayer } from '../playback/player';
import { drawBars, drawTable } from './bars';
import { GAPS, loadResults, middle, type Finished, type Results } from './results';
import { createStory } from './story';

const element = <T extends HTMLElement>(id: string) => document.querySelector<T>(`#${id}`)!;

function showResults(results: Results) {
  const middleOf = (runs: Finished[]) => Object.fromEntries(GAPS.map((gap) => [gap, middle(runs, gap)])) as Finished;
  const { blindfold, normal, more } = results.sights;
  const storm = results.final.storm;
  document.querySelector('.courses')!.textContent = String(results.courses);
  drawBars(element('against-rules'), results, [
    { name: 'Trained drone', finished: results.ai, ours: true },
    { name: 'Rules', finished: results.rules },
  ]);
  drawBars(element('against-blindfold'), results, [
    { name: 'Lasers', finished: middleOf(normal), ours: true },
    { name: 'Blindfold', finished: middleOf(blindfold) },
  ]);
  drawBars(element('in-the-storm'), results, [
    { name: 'Champion', finished: middleOf(storm.champion), ours: true },
    { name: 'Deep learning', finished: middleOf(storm['deep learning']) },
    { name: 'Evolution', finished: middleOf(storm.evolution) },
    { name: 'Rules', finished: middleOf(storm.rules) },
  ]);
  drawTable(element<HTMLTableElement>('table'), results, [
    ['Trained drone, 150 generations', results.ai],
    ['Rules written by hand', results.rules],
    ['17 lasers, 60 generations, middle of 5', middleOf(normal)],
    ['29 lasers, 60 generations, middle of 5', middleOf(more)],
    ['Blindfold, 60 generations, middle of 5', middleOf(blindfold)],
    ['Storm: champion', middleOf(storm.champion)],
    ['Storm: deep learning, middle of 5', middleOf(storm['deep learning'])],
    ['Storm: evolution, middle of 5', middleOf(storm.evolution)],
    ['Storm: rules', middleOf(storm.rules)],
  ]);
}

/** For devices that can't show 3D: the same flights as a video. */
function showVideo() {
  const video = Object.assign(document.createElement('video'), { src: 'data/learning.mp4', controls: true });
  document.querySelector('.show')!.replaceChildren(video);
  for (const id of ['story', 'story-label', 'colours']) element(id).hidden = true;
}

function showReplay(results: Results) {
  const player = createPlayer({
    scrolls: true,
    onPicture(flight, moment) {
      const finished = flight.results.filter((one) => one.ending === 'finished' && moment >= one.moment).length;
      const flying = flight.results.filter((one) => moment < one.moment).length;
      element('flying').textContent = `Flying: ${flying} of ${flight.drones}`;
      element('finished').textContent = finished ? `Finished: ${finished}` : '';
    },
  });
  player.start();
  return createStory(results, player.open).tour(0);
}

const has3D = document.createElement('canvas').getContext('webgl2') !== null;
const results = await loadResults();
showResults(results);
if (has3D) await showReplay(results);
else showVideo();
