/** The wind at the watched drone: an arrow that points the same way as the streaks in the picture, and its speed. */
import type * as THREE from 'three';

export function showWind() {
  const parent = document.querySelector<HTMLElement>('#wind')!;
  parent.innerHTML = `
    <svg viewBox="-12 -12 24 24" aria-hidden="true"><path d="M-9 0H8M2 -6L8 0L2 6" /></svg>
    <span></span><small>The drones can't see it</small>`;
  const arrow = parent.querySelector('path')!;
  const text = parent.querySelector('span')!;

  return (blows: boolean, wind: THREE.Vector3, angleOnScreen: number) => {
    parent.hidden = !blows;
    if (!blows) return;
    text.textContent = `Wind ${wind.length().toFixed(0)} m/s`;
    arrow.setAttribute('transform', `rotate(${(angleOnScreen * 180) / Math.PI})`);
  };
}
