/** Name tags above the drones of a race. In a swarm of 500 nobody has a name. */
import * as THREE from 'three';
import type { Flight } from '../playback/flight';

const HEIGHT = 0.3; // metres
const CHOSEN = '#ffc14d';
const OTHERS = '#ffffff';

export function drawTags(flight: Flight, positionOf: (drone: number, moment: number) => THREE.Vector3) {
  const named = flight.pilot === 'race' ? flight.watched : [];
  const tags = named.map(({ label }) => {
    const { picture, shape } = write(label);
    const material = new THREE.SpriteMaterial({ map: picture, depthTest: false, transparent: true });
    const tag = new THREE.Sprite(material);
    tag.scale.set(HEIGHT * shape, HEIGHT, 1);
    tag.renderOrder = 1; // on top of everything, also behind a wall
    return tag;
  });

  const object = new THREE.Group();
  tags.forEach((tag) => object.add(tag));

  return {
    object,
    show(moment: number, chosen: number) {
      tags.forEach((tag, place) => {
        const { number } = named[place];
        // One above the other, because all drones start at the same place.
        tag.position.copy(positionOf(number, moment)).add(new THREE.Vector3(0, 0, 0.55 + place * HEIGHT));
        tag.material.color.set(number === chosen ? CHOSEN : OTHERS);
      });
    },
    remove: () => tags.forEach((tag) => (tag.material.map?.dispose(), tag.material.dispose())),
  };
}

/** Writes a name on a picture. shape is how many times wider than high it is. */
function write(name: string) {
  const canvas = document.createElement('canvas');
  const pen = canvas.getContext('2d')!;
  const font = '600 52px system-ui, sans-serif';
  pen.font = font;
  canvas.width = Math.ceil(pen.measureText(name).width) + 32;
  canvas.height = 72;
  pen.font = font; // a canvas forgets its font when its size changes
  pen.textBaseline = 'middle';
  pen.lineWidth = 10;
  pen.lineJoin = 'round';
  pen.strokeStyle = '#140a0b';
  pen.strokeText(name, 16, 38);
  pen.fillStyle = '#ffffff';
  pen.fillText(name, 16, 38);
  const picture = new THREE.CanvasTexture(canvas);
  picture.colorSpace = THREE.SRGBColorSpace;
  return { picture, shape: canvas.width / canvas.height };
}
