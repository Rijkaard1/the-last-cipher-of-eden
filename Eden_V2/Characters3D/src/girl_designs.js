// The Girl of Eden: the low-poly 3D version of the approved 2D design (girl.svg).
// The design is NOT changed: long wavy brown hair, a gold headband with a small apple, a cream dress with puffed
// sleeves, a gold belt and a red hem, red flat shoes, and a red apple in her hand.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';
import { HEAD_Y, HEAD_R, fp, addFace } from './human.js';

export { marker };

export const META = {
  title: 'The Girl of Eden: 3D version of the approved design',
  heading: 'The Girl of Eden',
  intro: 'The girl locked in the Cipher Cage. This is the same design as the 2D Girl of Eden, made in low-poly 3D (the 2D picture is in the corner). Nothing was redesigned. Drag the figure to turn it and check every detail.',
  camera: { dist: 9.8, targetY: 1.85 },
  reference: 'girl.svg',
  chosen: 1,
  foot: 'Faithful copy of the approved 2D Girl of Eden. Tell me if any detail differs from the 2D design.',
};

const HAIR = 0x4a2c20;

function girl() {
  const g = newFigure();
  // legs and red flat shoes
  part(g, new THREE.CylinderGeometry(0.1, 0.09, 0.9, 7), 0xe0ad80, [-0.2, 0.42, 0.0]);
  part(g, new THREE.CylinderGeometry(0.1, 0.09, 0.9, 7), 0xd9a678, [0.2, 0.42, 0.0]);
  part(g, ico(0.18, 1), C.red, [-0.2, 0.07, 0.1], [0, 0, 0], [1, 0.5, 1.4]);
  part(g, ico(0.18, 1), 0xb83d4e, [0.2, 0.07, 0.1], [0, 0, 0], [1, 0.5, 1.4]);

  // the dress: cream skirt, red hem, gold belt with a red button, bodice and puffed sleeves
  part(g, new THREE.CylinderGeometry(0.46, 0.88, 0.8, 10), C.cream, [0, 1.15, 0]);
  part(g, new THREE.CylinderGeometry(0.885, 0.9, 0.14, 10), C.red, [0, 0.78, 0]);
  part(g, new THREE.CylinderGeometry(0.46, 0.5, 0.13, 10), C.gold, [0, 1.52, 0]);
  part(g, ico(0.07, 1), C.red, [0, 1.52, 0.5]);
  part(g, new THREE.CylinderGeometry(0.38, 0.46, 0.5, 10), C.cream, [0, 1.84, 0]);
  for (const s of [-1, 1]) part(g, ico(0.25, 1), C.cream, [s * 0.5, 1.96, 0], [0, 0, 0], [1, 0.85, 1]);
  part(g, new THREE.TorusGeometry(0.2, 0.025, 4, 10, Math.PI), C.gold, [0, 2.05, 0.28], [0, 0, Math.PI], [1, 0.8, 1]);
  part(g, new THREE.CylinderGeometry(0.12, 0.12, 0.2, 8), 0xd9a678, [0, 2.12, 0]);

  // right arm hangs down (viewer's right); left arm holds the apple in front
  limb(g, [0.52, 1.88, 0], [0.7, 1.25, 0.1], 0.1, 0.085, C.skin);
  part(g, ico(0.1, 1), C.skin, [0.71, 1.2, 0.1]);
  limb(g, [-0.52, 1.88, 0], [-0.62, 1.55, 0.3], 0.1, 0.085, C.skin);
  limb(g, [-0.62, 1.55, 0.3], [-0.3, 1.35, 0.55], 0.085, 0.08, C.skin);
  part(g, ico(0.1, 1), C.skin, [-0.25, 1.35, 0.58]);
  part(g, ico(0.2, 1), C.red, [-0.18, 1.42, 0.7]);
  part(g, ico(0.05, 0), 0xe8798a, [-0.24, 1.48, 0.84], [0, 0, 0], [1, 1, 0.6], { transparent: true, opacity: 0.7 });
  limb(g, [-0.18, 1.6, 0.7], [-0.14, 1.72, 0.7], 0.015, 0.015, 0x5a3b26, 4);
  part(g, ico(0.05, 0), C.gold, [-0.1, 1.72, 0.7], [0, 0, 0], [1.6, 0.6, 0.6]);

  // head with the face of the 2D design: eyelashes at the corners, rosy cheeks, a small smile
  addFace(g, { brow: HAIR, browW: 0.2, mouth: 0x7a3b2e, lashes: true });

  // long wavy hair: a cap with a middle parting, the back and two side locks that reach the chest
  part(g, new THREE.SphereGeometry(0.69, 8, 6, 0, Math.PI * 2, 0, Math.PI * 0.38), HAIR, [0, HEAD_Y + 0.02, -0.02], [0, 0, 0], [1.05, 1.02, 1.03]);
  for (const s of [-1, 1]) {
    part(g, ico(0.28, 1), HAIR, [s * 0.32, HEAD_Y + 0.4, 0.4], [0, 0, 0], [1.2, 0.8, 0.8]);
    part(g, ico(0.2, 1), HAIR, [s * 0.58, HEAD_Y + 0.05, 0.3], [0, 0, 0], [0.7, 1.4, 0.9]);
  }
  part(g, new THREE.SphereGeometry(0.74, 8, 6, Math.PI / 2 + 1.4, Math.PI * 2 - 2.8, 0, Math.PI * 0.8), HAIR, [0, HEAD_Y + 0.02, -0.06], [0, 0, 0], [1.06, 1, 1.02], { side: THREE.DoubleSide });
  part(g, new THREE.BoxGeometry(1.5, 1.35, 0.3), HAIR, [0, 1.75, -0.55]);
  for (const s of [-1, 1]) {
    [[0.78, 2.15, 0.14], [0.8, 1.75, 0.2], [0.76, 1.4, 0.15]].forEach(([x, y, r]) => part(g, ico(r + 0.1, 1), HAIR, [s * x, y, -0.1], [0, 0, 0], [0.8, 1.3, 1]));
  }
  // the gold headband with a small apple on top
  part(g, new THREE.TorusGeometry(0.76, 0.05, 4, 16, Math.PI), C.gold, [0, HEAD_Y - 0.06, 0.12], [0.18, 0, 0], [1.0, 1.0, 1]);
  part(g, ico(0.1, 1), C.red, [0, HEAD_Y + 0.78, 0.2]);
  part(g, new THREE.TorusGeometry(0.05, 0.015, 4, 6, Math.PI * 0.8), C.gold, [0.04, HEAD_Y + 0.9, 0.2], [0, 0, 0.5]);
  g.userData.anim.push((t) => { g.rotation.y = Math.sin(t * 0.8) * 0.02; });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Girl of Eden (same design, now in 3D)',
    text: 'Long wavy brown hair parted in the middle, a gold headband with a small red apple, a cream dress with puffed sleeves, a gold belt with a red button and a red hem, red flat shoes, and a red apple with a gold leaf in her hand. Same face: dark eyes with lashes and a white highlight, rosy cheeks, a gentle smile.',
    build: girl,
  },
];
