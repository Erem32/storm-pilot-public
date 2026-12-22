/** Draws the empty corridor. You look in from outside, because walls that face away from you stay hidden. */
import * as THREE from 'three';
import type { Corridor } from '../playback/flight';

export function drawCorridor({ length, width, height, room_length }: Corridor): THREE.Group {
  const group = new THREE.Group();

  const walls = new THREE.Mesh(
    new THREE.BoxGeometry(length, width, height),
    new THREE.MeshLambertMaterial({ color: '#3d2226', side: THREE.BackSide }),
  );
  walls.position.set(length / 2, 0, height / 2);
  group.add(walls);

  // One frame where each room begins, so you can see how far a drone got.
  const points: number[] = [];
  const left = width / 2 - 0.01;
  const top = height - 0.01;
  for (let x = 0; x <= length; x += room_length) {
    const corners = [[-left, 0.01], [left, 0.01], [left, top], [-left, top]];
    corners.forEach(([y, z], i) => {
      const [nextY, nextZ] = corners[(i + 1) % 4];
      points.push(x, y, z, x, nextY, nextZ);
    });
  }
  // The four long edges.
  for (const y of [-left, left]) for (const z of [0.01, top]) points.push(0, y, z, length, y, z);

  const lines = new THREE.BufferGeometry();
  lines.setAttribute('position', new THREE.Float32BufferAttribute(points, 3));
  group.add(new THREE.LineSegments(lines, new THREE.LineBasicMaterial({ color: '#7a4a50' })));
  return group;
}
