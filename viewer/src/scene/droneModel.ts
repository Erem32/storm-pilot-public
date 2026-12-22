/** The shape of one drone, made of simple parts. It is as wide as the drone in the simulation: 0.4 m. */
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const ARM = 0.13; // metres from the middle to a rotor, forward and sideways

/** One geometry for the whole drone, so the graphics card can draw 500 of them in one go. */
export function droneShape(): THREE.BufferGeometry {
  const parts: THREE.BufferGeometry[] = [];
  const add = (part: THREE.BufferGeometry, color: string, x = 0, y = 0, z = 0) => {
    part.translate(x, y, z);
    paint(part, color);
    parts.push(part);
  };

  add(new THREE.BoxGeometry(0.16, 0.09, 0.05), '#ffffff'); // body
  add(new THREE.BoxGeometry(0.03, 0.05, 0.03), '#222222', 0.09, 0, 0); // camera, shows where the front is
  for (const turn of [Math.PI / 4, -Math.PI / 4]) {
    add(new THREE.BoxGeometry(2.8 * ARM, 0.02, 0.015).rotateZ(turn), '#999999'); // two crossed arms
  }
  for (const x of [-ARM, ARM]) {
    for (const y of [-ARM, ARM]) {
      add(new THREE.CylinderGeometry(0.014, 0.014, 0.05, 8).rotateX(Math.PI / 2), '#999999', x, y, 0.01); // motor
      add(new THREE.CylinderGeometry(0.065, 0.065, 0.006, 16).rotateX(Math.PI / 2), '#dddddd', x, y, 0.038); // rotor
    }
  }
  return mergeGeometries(parts);
}

function paint(part: THREE.BufferGeometry, color: string): void {
  const { r, g, b } = new THREE.Color(color);
  const count = part.getAttribute('position').count;
  const colors = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) colors.set([r, g, b], i * 3);
  part.setAttribute('color', new THREE.BufferAttribute(colors, 3));
}
