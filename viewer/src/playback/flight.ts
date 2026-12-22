/** Loads a flight that Python saved in runs/. */

export interface Corridor {
  length: number;
  width: number;
  height: number;
  room_length: number;
}

export interface Flight {
  name: string;
  corridor: Corridor;
}

/** The names of all saved flights, the newest first. */
export async function listFlights(): Promise<string[]> {
  const answer = await fetch('/runs/index.json');
  return answer.ok ? (await answer.json()).flights : [];
}

export async function loadFlight(name: string): Promise<Flight> {
  const answer = await fetch(`/runs/${name}/flight.json`);
  if (!answer.ok) throw new Error(`The flight "${name}" could not be loaded`);
  return answer.json();
}
