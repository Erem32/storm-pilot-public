/** Everything you see of one flight. The viewer and the film studio both use it, so they always look the same. */
import * as THREE from 'three';
import type { Flight } from '../playback/flight';
import { drawCorridor } from './corridor';
import { drawDrones } from './drones';
import { drawLasers } from './lasers';
import { drawObstacles } from './obstacles';
import { drawTags } from './tags';
import { drawWind } from './wind';

export function drawWorld(flight: Flight) {
  const drones = drawDrones(flight);
  const lasers = drawLasers(flight);
  const wind = drawWind(flight);
  const tags = drawTags(flight, drones.positionOf);
  const object = new THREE.Group().add(
    drawCorridor(flight.corridor),
    drawObstacles(flight.course.boxes),
    drones.object,
    lasers.object,
    wind.object,
    tags.object,
  );

  return {
    object,
    /** Where a watched drone is. watched is the place in flight.watched. */
    positionOf: (watched: number, moment: number) => drones.positionOf(flight.watched[watched].number, moment),
    show(watched: number, moment: number) {
      const { number } = flight.watched[watched];
      drones.show(moment, number);
      wind.show(moment);
      tags.show(moment, number);
      lasers.show(watched, moment, drones.positionOf(number, moment), moment < flight.results[number].moment);
    },
    /** Takes it off the stage and frees the memory of the graphics card. */
    remove() {
      object.removeFromParent();
      tags.remove();
      object.traverse((part) => {
        if (part instanceof THREE.InstancedMesh) part.dispose();
        if (part instanceof THREE.Mesh || part instanceof THREE.LineSegments) {
          part.geometry.dispose();
          for (const material of [part.material].flat()) material.dispose();
        }
      });
    },
  };
}

export type World = ReturnType<typeof drawWorld>;
