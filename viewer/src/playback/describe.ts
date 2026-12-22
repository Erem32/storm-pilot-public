/** Says in plain words how a flight ended. */
import type { Flight, Result } from './flight';

export function describe(result: Result, flight: Flight): string {
  const seconds = (result.moment / flight.moments_per_second).toFixed(1);
  switch (result.ending) {
    case 'finished':
      return `Finished the whole course in ${seconds} s`;
    case 'crashed':
      return `Crashed into the ${result.into} in room ${result.room} after ${seconds} s`;
    case 'stuck':
      return `Stopped getting further after ${Math.round(result.metres)} m`;
    default:
      return `Ran out of time after ${Math.round(result.metres)} m`;
  }
}
