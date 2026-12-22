/** Reads the wind that Python saved: one arrow every few metres along the corridor, for every moment. */
import * as THREE from 'three';
import type { Flight } from './flight';

/** The wind at one place, in metres per second. Between two saved places and moments it is a mix of them. */
export function windAt(flight: Flight, moment: number, x: number, target = new THREE.Vector3()): THREE.Vector3 {
  target.set(0, 0, 0);
  if (!flight.wind) return target;
  const places = flight.wind.length / flight.moments / 3;
  const place = THREE.MathUtils.clamp((x / flight.corridor.length) * (places - 1), 0, places - 1);
  for (const [m, momentPart] of neighbours(moment, flight.moments)) {
    for (const [p, placePart] of neighbours(place, places)) {
      const i = (m * places + p) * 3;
      const part = momentPart * placePart;
      target.x += flight.wind[i] * part;
      target.y += flight.wind[i + 1] * part;
      target.z += flight.wind[i + 2] * part;
    }
  }
  return target;
}

/** 2.25 lies between 2 and 3, and is made of 75% of 2 and 25% of 3. */
function neighbours(value: number, count: number): [number, number][] {
  const before = Math.floor(value);
  const part = value - before;
  return [
    [before, 1 - part],
    [Math.min(before + 1, count - 1), part],
  ];
}
