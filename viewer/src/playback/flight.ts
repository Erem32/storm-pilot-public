/** Loads a flight that Python saved. */
import { unpack, type PackedArray } from './unpack';

export interface Corridor {
  length: number;
  width: number;
  height: number;
  room_length: number;
}

/** The lowest x, y, z and the highest x, y, z. */
export type Box = [number, number, number, number, number, number];

export interface Course {
  seed: number;
  gap: number;
  obstacles: string[];
  wind?: number; // metres per second on average. Older flights don't have it
  boxes: Box[];
}

export interface Result {
  ending: 'finished' | 'crashed' | 'stuck' | 'too slow';
  moment: number;
  metres: number;
  into?: string;
  room?: number;
}

interface Header {
  name: string;
  pilot: string;
  moments_per_second: number;
  corridor: Corridor;
  course: Course;
  results: Result[]; // one for every drone
  watched: { number: number; label: string; brain?: boolean }[]; // the drones you can look inside. In a race, some have no brain
  lasers: { range: number; directions: [number, number, number][]; blindfolded: boolean };
  arrays: PackedArray[];
}

/** The numbers of all drones at all moments, one after the other: moment 0 of every drone, then moment 1, and so on. */
export interface Flight extends Header {
  moments: number;
  drones: number;
  wind?: Float32Array; // 3 numbers for every place along the corridor. wind.ts reads them
  position: Float32Array; // 3 numbers: x, y, z
  rotation: Float32Array; // 4 numbers: w, x, y, z
  // The rest is only saved for the watched drones.
  laserMetres: Float32Array; // one number per laser
  feels: Float32Array; // 6 numbers: speed forward, left, up in m/s, lean in degrees, metres left of the middle, height
  airPush?: Float32Array; // 3 numbers: forward, left, up. Only for drones that feel the air
  cells?: Float32Array; // one number from -1 to 1 per cell, only for pilots with a brain
  wish: Float32Array; // 3 numbers: how fast it wants to go forward, left, up in m/s
}

/** Most lasers form a grid, seen from the drone. Only the last two are extra: they look up and down. */
export function laserGrid({ directions }: Flight['lasers']): { rows: number; columns: number } {
  const inGrid = directions.slice(0, -2);
  const rows = new Set(inGrid.map(([, , up]) => up.toFixed(2))).size;
  return { rows, columns: inGrid.length / rows };
}

/** Something you can choose to watch: one flight, or a training run with a flight for some of its generations. */
export interface Entry {
  name: string;
  generations: number[]; // empty for a single flight
}

/** Everything in runs/, the newest first. A training run is saved as <run>/generation-0001 and so on. */
export async function listEntries(): Promise<Entry[]> {
  const answer = await fetch('/runs/index.json');
  const names: string[] = answer.ok ? (await answer.json()).flights : [];
  const entries = new Map<string, Entry>();
  for (const name of names) {
    const [run, generation] = name.split('/generation-');
    const entry = entries.get(run) ?? { name: run, generations: [] };
    if (generation) entry.generations.push(Number(generation));
    entries.set(run, entry);
  }
  for (const entry of entries.values()) entry.generations.sort((a, b) => a - b);
  return [...entries.values()];
}

export function flightName(entry: Entry, generation?: number): string {
  return generation ? `${entry.name}/generation-${String(generation).padStart(4, '0')}` : entry.name;
}

/** folder is an address, for example /runs/ladder/generation-0001. */
export async function loadFlight(folder: string): Promise<Flight> {
  const [headerAnswer, numbersAnswer] = await Promise.all([
    fetch(`${folder}/flight.json`),
    fetch(`${folder}/flight.pack`),
  ]);
  if (!headerAnswer.ok || !numbersAnswer.ok) throw new Error(`The flight ${folder} could not be loaded`);
  const header: Header = await headerAnswer.json();
  const arrays = await unpack(numbersAnswer, header.arrays);
  const [moments, drones] = header.arrays[0].shape;
  return {
    ...header,
    moments,
    drones,
    wind: arrays.wind,
    position: arrays.position,
    rotation: arrays.rotation,
    laserMetres: arrays.lasers,
    feels: arrays.feels,
    airPush: arrays.air_push,
    cells: arrays.cells,
    wish: arrays.wish,
  };
}
