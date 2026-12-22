/** Draws the wind as streaks that fly with it. Long streaks mean strong wind, so you can see a gust coming. */
import * as THREE from 'three';
import type { Flight } from '../playback/flight';
import { windAt } from '../playback/wind';

const STREAKS = 1600;
const SECONDS_LONG = 0.09; // a streak is as long as the way the wind goes in this time
const COLOR = '#9fd0ff';

export function drawWind(flight: Flight) {
  const { length, width, height } = flight.corridor;
  const size = [length, width, height];
  const lowest = [0, -width / 2, 0];

  // Spreads the streaks evenly over the corridor. These steps never line up, and they are the same every time.
  const places = Float32Array.from({ length: STREAKS * 3 }, (_, i) => {
    const step = [0.8191725, 0.6710436, 0.5497005][i % 3];
    return lowest[i % 3] + ((Math.floor(i / 3) * step) % 1) * size[i % 3];
  });
  const ends = new Float32Array(STREAKS * 6);
  const shape = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(ends, 3));
  const object = new THREE.LineSegments(
    shape,
    new THREE.LineBasicMaterial({ color: COLOR, transparent: true, opacity: 0.55 }),
  );
  object.frustumCulled = false;
  object.visible = flight.wind !== undefined;

  const wind = new THREE.Vector3();
  let before = 0;

  return {
    object,
    show(moment: number) {
      if (!object.visible) return;
      // After a jump on the time bar, the streaks just go on from where they are.
      const seconds = THREE.MathUtils.clamp((moment - before) / flight.moments_per_second, -0.3, 0.3);
      before = moment;
      for (let streak = 0; streak < STREAKS; streak++) {
        windAt(flight, moment, places[streak * 3], wind);
        const speed = [wind.x, wind.y, wind.z];
        for (let axis = 0; axis < 3; axis++) {
          const i = streak * 3 + axis;
          const moved = places[i] + speed[axis] * seconds - lowest[axis];
          places[i] = lowest[axis] + THREE.MathUtils.euclideanModulo(moved, size[axis]); // out on one side, in on the other
          ends[streak * 6 + axis] = places[i];
          ends[streak * 6 + 3 + axis] = places[i] - speed[axis] * SECONDS_LONG;
        }
      }
      shape.attributes.position.needsUpdate = true;
    },
  };
}
