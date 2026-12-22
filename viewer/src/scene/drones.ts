/** Draws all drones of a flight at one moment. */
import * as THREE from 'three';
import type { Flight } from '../playback/flight';
import { droneShape } from './droneModel';

export function drawDrones(flight: Flight) {
  const material = new THREE.MeshLambertMaterial({ vertexColors: true, color: '#ff8a80' });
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

  /** Between two saved moments, the drones are drawn on the straight line from one to the next. */
  function show(moment: number) {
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
    }
    mesh.instanceMatrix.needsUpdate = true;
  }

  return { object: mesh, show };
}
