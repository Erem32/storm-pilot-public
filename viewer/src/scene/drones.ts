/** Draws all drones of a flight at one moment. */
import * as THREE from 'three';
import type { Flight } from '../playback/flight';
import { droneShape } from './droneModel';

const FLYING = new THREE.Color('#ffffff');
const CHOSEN = new THREE.Color('#ffc14d');
const OUT = new THREE.Color('#d8322f');
const FINISHED = new THREE.Color('#8fd19e');

export function drawDrones(flight: Flight) {
  const material = new THREE.MeshLambertMaterial({ vertexColors: true });
  const mesh = new THREE.InstancedMesh(droneShape(), material, flight.drones);
  mesh.frustumCulled = false; // the drones move, so three.js can't know in advance where they are

  const place = new THREE.Matrix4();
  const position = new THREE.Vector3();
  const nextPosition = new THREE.Vector3();
  const rotation = new THREE.Quaternion();
  const nextRotation = new THREE.Quaternion();
  const size = new THREE.Vector3(1, 1, 1);

  function readPosition(target: THREE.Vector3, moment: number, drone: number) {
    target.fromArray(flight.position, (moment * flight.drones + drone) * 3);
  }

  function readRotation(target: THREE.Quaternion, moment: number, drone: number) {
    const i = (moment * flight.drones + drone) * 4;
    target.set(flight.rotation[i + 1], flight.rotation[i + 2], flight.rotation[i + 3], flight.rotation[i]);
  }

  function colorOf(drone: number, moment: number, chosen: number): THREE.Color {
    if (drone === chosen && flight.drones > 1) return CHOSEN;
    const result = flight.results[drone];
    if (moment < result.moment) return FLYING;
    return result.ending === 'finished' ? FINISHED : OUT;
  }

  /** Where one drone is. Between two saved moments, it is on the straight line from one to the next. */
  function positionOf(drone: number, moment: number): THREE.Vector3 {
    const before = Math.floor(moment);
    readPosition(position, before, drone);
    readPosition(nextPosition, Math.min(before + 1, flight.moments - 1), drone);
    return position.lerp(nextPosition, moment - before).clone();
  }

  function show(moment: number, chosen: number) {
    const before = Math.floor(moment);
    const after = Math.min(before + 1, flight.moments - 1);
    const part = moment - before;
    for (let drone = 0; drone < flight.drones; drone++) {
      readPosition(position, before, drone);
      readPosition(nextPosition, after, drone);
      readRotation(rotation, before, drone);
      readRotation(nextRotation, after, drone);
      position.lerp(nextPosition, part);
      rotation.slerp(nextRotation, part);
      mesh.setMatrixAt(drone, place.compose(position, rotation, size));
      mesh.setColorAt(drone, colorOf(drone, moment, chosen));
    }
    mesh.instanceMatrix.needsUpdate = true;
    mesh.instanceColor!.needsUpdate = true;
  }

  return { object: mesh, show, positionOf };
}
