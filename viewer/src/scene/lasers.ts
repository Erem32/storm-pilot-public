/** Draws the lasers of one drone: green where the way is free, red where something is close. */
import * as THREE from 'three';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { LineSegments2 } from 'three/addons/lines/LineSegments2.js';
import { LineSegmentsGeometry } from 'three/addons/lines/LineSegmentsGeometry.js';
import type { Flight } from '../playback/flight';

const NEAR = new THREE.Color('#ff3b3b');
const MIDDLE = new THREE.Color('#d9a55b');
const FAR = new THREE.Color('#8fd19e');

/** Red at 0, yellow in the middle, green at the full range. */
export function distanceColor(metres: number, range: number): THREE.Color {
  const part = metres / range;
  return part < 0.5 ? NEAR.clone().lerp(MIDDLE, part * 2) : MIDDLE.clone().lerp(FAR, part * 2 - 1);
}

export function drawLasers(flight: Flight) {
  const { directions, range } = flight.lasers;
  const arrows = directions.map((direction) => new THREE.Vector3(...direction));
  const ends = arrows.map(() => new THREE.Vector3());

  const lines = new LineSegments2(
    new LineSegmentsGeometry(),
    new LineMaterial({ vertexColors: true, linewidth: 2, transparent: true, opacity: 0.8 }),
  );
  lines.frustumCulled = false;
  const dots = new THREE.InstancedMesh(new THREE.SphereGeometry(0.05, 10, 8), new THREE.MeshBasicMaterial(), arrows.length);
  dots.frustumCulled = false;
  const object = new THREE.Group().add(lines, dots);
  const place = new THREE.Matrix4();

  /** Python measured the metres. Between two saved moments, the length changes evenly from one to the next. */
  function metres(watched: number, moment: number, laser: number): number {
    const before = Math.floor(moment);
    const after = Math.min(before + 1, flight.moments - 1);
    const read = (at: number) => flight.laserMetres[(at * flight.watched.length + watched) * arrows.length + laser];
    return read(before) + (read(after) - read(before)) * (moment - before);
  }

  /** watched is the place in flight.watched, not the number of the drone. */
  function show(watched: number, moment: number, from: THREE.Vector3, visible: boolean) {
    object.visible = visible && !flight.lasers.blindfolded;
    if (!object.visible) return;
    const points: number[] = [];
    const colors: number[] = [];
    arrows.forEach((arrow, laser) => {
      const length = metres(watched, moment, laser);
      const color = distanceColor(length, range);
      ends[laser].copy(from).addScaledVector(arrow, length);
      points.push(...from.toArray(), ...ends[laser].toArray());
      colors.push(...color.toArray(), ...color.toArray());
      dots.setMatrixAt(laser, place.makeTranslation(ends[laser]));
      dots.setColorAt(laser, color);
    });
    lines.geometry.setPositions(points);
    lines.geometry.setColors(colors);
    dots.instanceMatrix.needsUpdate = true;
    dots.instanceColor!.needsUpdate = true;
  }

  return { object, show };
}
