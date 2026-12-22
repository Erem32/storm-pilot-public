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
  const rotation = new THREE.Quaternion();
  const size = new THREE.Vector3(1, 1, 1);

  function show(moment: number) {
    for (let drone = 0; drone < flight.drones; drone++) {
      const i = moment * flight.drones + drone;
      const [w, x, y, z] = flight.rotation.subarray(i * 4, i * 4 + 4);
      position.fromArray(flight.position, i * 3);
      rotation.set(x, y, z, w);
      mesh.setMatrixAt(drone, place.compose(position, rotation, size));
    }
    mesh.instanceMatrix.needsUpdate = true;
  }

  return { object: mesh, show };
}
