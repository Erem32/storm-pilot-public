/** The empty 3D stage: camera and light. */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// Same directions as in Python: x is forward, y is left, z is up.
THREE.Object3D.DEFAULT_UP.set(0, 0, 1);

const PANEL_WIDTH = 290; // pixels, the same as in style.css

/** Fills the window, or keeps a fixed size for films. */
export function createStage(canvas: HTMLCanvasElement, fixedSize?: { width: number; height: number }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#140a0b');
  scene.add(new THREE.HemisphereLight('#f3e8e3', '#3d2226', 2));

  const sun = new THREE.DirectionalLight('#ffffff', 1.5);
  sun.position.set(-3, -4, 8);
  scene.add(sun);

  const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 300);
  const controls = new OrbitControls(camera, canvas);
  controls.maxPolarAngle = Math.PI * 0.48; // never below the floor

  function resize(width: number, height: number, covered: number) {
    renderer.setSize(width, height, false);
    camera.aspect = width / height;
    // The panel covers the right side, so the middle of the picture moves to the left.
    camera.setViewOffset(width, height, covered / 2, 0, width, height);
    camera.updateProjectionMatrix();
  }
  if (fixedSize) {
    renderer.setPixelRatio(1);
    resize(fixedSize.width, fixedSize.height, 0);
  } else {
    const fitWindow = () => resize(window.innerWidth, window.innerHeight, PANEL_WIDTH);
    window.addEventListener('resize', fitWindow);
    fitWindow();
  }

  function render() {
    controls.update();
    renderer.render(scene, camera);
  }

  /** Puts the camera behind a drone, a little to the right and above. */
  function lookAt(position: THREE.Vector3, distance: number) {
    controls.target.copy(position);
    camera.position.set(-0.65, -0.55, 0.42).multiplyScalar(distance).add(position);
  }

  /** Moves the camera together with a drone. You can still turn and zoom. */
  function follow(position: THREE.Vector3) {
    const step = position.clone().sub(controls.target);
    controls.target.add(step);
    camera.position.add(step);
  }

  /** Calls draw before every picture, with the seconds since the last one. */
  function start(draw: (seconds: number) => void) {
    let before = performance.now();
    renderer.setAnimationLoop(() => {
      const now = performance.now();
      draw(Math.min((now - before) / 1000, 0.1));
      before = now;
      render();
    });
  }

  return { canvas, scene, lookAt, follow, render, start };
}
