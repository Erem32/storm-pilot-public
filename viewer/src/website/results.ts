/** The measured results. Python wrote them into data/results.json, so no number is typed into the page. */

export const GAPS = ['easy', 'medium', 'tight'] as const;
export type Finished = Record<(typeof GAPS)[number], number>; // part of the courses, 0 to 1

export interface Results {
  generations: { flight: string; number: number; drones: number; finished: number }[];
  champion: { flight: string; drones: number; finished: number }; // its swarm in the storm
  courses: number; // how many courses each number below comes from
  gaps: Record<(typeof GAPS)[number], number>; // metres
  ai: Finished;
  rules: Finished;
  final: Record<'calm' | 'storm', Record<'champion' | 'deep learning' | 'evolution' | 'rules', Finished[]>>; // one for every training run
  sights: Record<'blindfold' | 'normal' | 'more', Finished[]>; // one for every training run
}

export async function loadResults(): Promise<Results> {
  const answer = await fetch('data/results.json');
  if (!answer.ok) throw new Error('No results yet. Run: python -m storm_pilot publish <name of a training>');
  return answer.json();
}

/** The middle one of several training runs. */
export function middle(runs: Finished[], gap: (typeof GAPS)[number]): number {
  const sorted = runs.map((run) => run[gap]).sort((a, b) => a - b);
  return sorted[Math.floor(sorted.length / 2)];
}
