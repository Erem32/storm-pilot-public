/** Draws the obstacles. Each one is made of boxes, exactly the boxes that Python uses for its crash checks. */
import * as THREE from 'three';
import type { Box } from '../playback/flight';

export function drawObstacles(boxes: Box[]): THREE.Group {
  const group = new THREE.Group();
  const shape = new THREE.BoxGeometry(1, 1, 1);
  const edges = new THREE.EdgesGeometry(shape);
  // A little see-through, so a drone behind an obstacle doesn't disappear.
  const surface = new THREE.MeshLambertMaterial({ color: '#d8beb6', transparent: true, opacity: 0.4 });
  const line = new THREE.LineBasicMaterial({ color: '#f3e8e3' });

  for (const [x1, y1, z1, x2, y2, z2] of boxes) {
    const box = new THREE.Mesh(shape, surface);
    box.position.set((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2);
    box.scale.set(x2 - x1, y2 - y1, z2 - z1);
    box.add(new THREE.LineSegments(edges, line));
    group.add(box);
  }
  return group;
}
