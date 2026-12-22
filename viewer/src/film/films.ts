/** The list of films. Open /film.html?film=<name> to make one. */

export interface Shot {
  flight: string; // a folder in runs/
  watched?: string; // the drone the camera follows, by its label. Without it: Best, or the first one
  from: number; // seconds into the flight
  seconds: number; // how long the shot is in the film
  speed?: number; // 2 plays it twice as fast, and the film says so
  title: string;
  text: string;
}

export const FILMS: Record<string, Shot[]> = {
  learning: [
    {
      flight: 'ladder/generation-0001',
      from: 0,
      seconds: 7,
      title: 'Generation 1',
      text: '500 drones with random brains. Nobody tells them how to fly.',
    },
    {
      flight: 'ladder/generation-0010',
      from: 2,
      seconds: 6,
      title: 'Generation 10',
      text: 'The best ones are copied with small changes. The others are gone.',
    },
    {
      flight: 'ladder/generation-0050',
      from: 5,
      seconds: 6,
      title: 'Generation 50',
      text: 'Same course. They have never practised on it.',
    },
    {
      flight: 'ladder/generation-0150',
      from: 7,
      seconds: 13,
      speed: 2,
      title: 'Generation 150',
      text: 'They learned it by crashing.',
    },
  ],
  // The two recordings for the portfolio: the same course, the same storm and the same 500 starting places.
  before: [
    {
      flight: 'before',
      from: 0,
      seconds: 9,
      title: 'Before: 500 random brains',
      text: 'Nobody told them how to fly. The blue lines are the wind.',
    },
  ],
  after: [
    {
      flight: 'after',
      from: 0,
      seconds: 18,
      speed: 1.5,
      title: 'After: 500 copies of the best drone',
      text: 'The same course and the same storm. It has never practised here.',
    },
  ],
  storm: [
    {
      flight: 'storm/generation-0001',
      from: 0,
      seconds: 5,
      title: 'A storm, generation 1',
      text: 'The blue lines are the wind. The drones cannot see it, they only feel that they drift.',
    },
    {
      flight: 'storm/generation-0100',
      from: 4,
      seconds: 9,
      title: 'Generation 100',
      text: 'All of them lean against the wind.',
    },
    {
      flight: 'race',
      from: 0,
      seconds: 14,
      speed: 2,
      title: 'The race',
      text: 'Rules written by hand, evolution and deep learning, in the same storm.',
    },
  ],
};
