/** The empty 3D stage: camera, light and floor. */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// Same directions as in Python: x is forward, y is left, z is up.
THREE.Object3D.DEFAULT_UP.set(0, 0, 1);

export function createStage(canvas: HTMLCanvasElement) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#140a0b');
  scene.add(new THREE.HemisphereLight('#f3e8e3', '#3d2226', 2));

  const floor = new THREE.GridHelper(40, 40, '#e5383b', '#3d2226');
  floor.rotation.x = Math.PI / 2; // the grid is made for "y is up"
  scene.add(floor);

  const camera = new THREE.PerspectiveCamera(50, 1, 0.1, 300);
  camera.position.set(-8, -8, 6);
  const controls = new OrbitControls(camera, canvas);

  function fitWindow() {
    renderer.setSize(window.innerWidth, window.innerHeight, false);
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
  }
  window.addEventListener('resize', fitWindow);
  fitWindow();

  function start() {
    renderer.setAnimationLoop(() => {
      controls.update();
      renderer.render(scene, camera);
    });
  }

  return { scene, camera, controls, start };
}
