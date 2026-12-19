// The Coder (hero): the low-poly 3D version of the approved 2D design "The Coder" (boy.svg).
// The design is NOT changed: gold hoodie with the cipher-wheel emblem, headphones round his neck, a laptop under
// his arm, navy trousers, cream sneakers with a gold sole, spiky dark hair.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';
import { HEAD_Y, HEAD_R, fp, addFace, addHoodie, addArm } from './human.js';

export { marker };

export const META = {
  title: 'The Coder: 3D version of the approved design',
  heading: 'The Coder',
  intro: 'The hero. This is the same design as the 2D Coder, made in low-poly 3D (the 2D picture is in the corner). Nothing was redesigned. Drag the figure to turn it and check that every detail is right.',
  camera: { dist: 9.8, targetY: 1.85 },
  reference: 'boy.svg',
  chosen: 1,
  foot: 'Faithful copy of the approved 2D Coder. Tell me if any detail differs from the 2D design.',
};

const HAIR = 0x2a1d17;
const GOLD_DARK = 0xb08a3a;

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function coder() {
  const g = newFigure();
  addHoodie(g, { top: C.gold, trim: C.gold, pants: 0x2e3763, pants2: 0x262d52, shoe: C.cream, hem: GOLD_DARK, hood: 0xa8853a });
  addFace(g, { brow: HAIR, browW: 0.24, mouth: 0x7a3b2e, ears: true });

  // spiky dark hair: a cap, side locks, and the two taller tufts at the front
  part(g, new THREE.SphereGeometry(0.69, 8, 6, 0, Math.PI * 2, 0, Math.PI * 0.36), HAIR, [0, HEAD_Y + 0.02, -0.02], [0, 0, 0], [1.05, 1.02, 1.03]);
  for (const s of [-1, 1]) part(g, ico(0.2, 1), HAIR, [s * 0.58, HEAD_Y + 0.2, -0.1], [0, 0, 0], [0.7, 1.2, 1]);
  for (const [x, h, r] of [[-0.12, 0.58, 0.1], [0.16, 0.62, -0.1]]) part(g, new THREE.ConeGeometry(0.15, h, 4), HAIR, [x, HEAD_Y + 0.78, 0.12], [0.1, 0, r]);
  for (const [x, r] of [[-0.42, 0.5], [0.42, -0.5], [-0.25, 0.25], [0.28, -0.25]]) part(g, new THREE.ConeGeometry(0.11, 0.3, 4), HAIR, [x, HEAD_Y + 0.62, 0.05], [0.1, 0, r]);

  // the cipher-wheel emblem on the chest: a navy disc with two gold rings and an E
  const emblem = canvasTex(128, 128, (c, w, h) => {
    c.clearRect(0, 0, w, h);
    c.fillStyle = '#14182b'; c.beginPath(); c.arc(64, 64, 62, 0, 7); c.fill();
    c.strokeStyle = '#c9a24b'; c.lineWidth = 6; c.beginPath(); c.arc(64, 64, 44, 0, 7); c.stroke();
    c.lineWidth = 3.5; c.beginPath(); c.arc(64, 64, 25, 0, 7); c.stroke();
    c.fillStyle = '#c9a24b'; c.font = 'bold 36px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('E', 64, 68);
  });
  const e = new THREE.Mesh(new THREE.CircleGeometry(0.22, 20), new THREE.MeshStandardMaterial({ map: emblem, transparent: true, roughness: 1 }));
  e.position.set(0, 1.62, 0.575);
  e.rotation.x = -0.05;
  g.add(e);
  // the kangaroo pocket
  part(g, new THREE.BoxGeometry(0.62, 0.34, 0.06), GOLD_DARK, [0, 1.08, 0.6], [-0.12, 0, 0]);
  part(g, new THREE.BoxGeometry(0.03, 0.34, 0.07), 0x9c7a31, [0, 1.08, 0.6], [-0.12, 0, 0]);

  // headphones round his neck: a band and two navy ear cups with a gold rim
  part(g, new THREE.TorusGeometry(0.55, 0.05, 4, 12), C.navy, [0, 1.99, 0.05], [Math.PI / 2, 0, 0], [1, 0.95, 1]);
  for (const s of [-1, 1]) {
    part(g, new THREE.CylinderGeometry(0.17, 0.17, 0.14, 10), C.navy, [s * 0.52, 1.93, 0.32], [Math.PI / 2, 0, s * 0.45]);
    part(g, new THREE.TorusGeometry(0.17, 0.03, 4, 10), C.gold, [s * 0.52, 1.93, 0.4], [0, s * 0.45, 0]);
  }

  // right arm (his left, on the viewer's left) hangs down; the other arm holds the laptop
  limb(g, [-0.52, 1.8, 0], [-0.78, 1.15, 0.18], 0.18, 0.13, GOLD_DARK);
  part(g, ico(0.14, 1), C.skin, [-0.8, 1.08, 0.2]);
  limb(g, [0.52, 1.8, 0], [0.78, 1.2, 0.35], 0.18, 0.13, C.gold);
  part(g, ico(0.14, 1), C.skin, [0.78, 1.12, 0.4]);
  // the laptop under the arm, with the </> sign
  const sign = canvasTex(160, 110, (c, w, h) => {
    c.fillStyle = '#14182b'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#8a8fa8'; c.lineWidth = 6; c.strokeRect(3, 3, w - 6, h - 6);
    c.fillStyle = '#c9a24b'; c.font = 'bold 44px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('</>', w / 2, h / 2 + 2);
  });
  const laptop = new THREE.Group();
  laptop.position.set(0.88, 1.4, 0.18);
  laptop.rotation.set(0, -0.55, 0.2);
  part(laptop, new THREE.BoxGeometry(0.66, 0.46, 0.06), C.navy);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.43), new THREE.MeshStandardMaterial({ map: sign, roughness: 0.8 }));
  face.position.z = 0.035;
  laptop.add(face);
  g.add(laptop);
  g.userData.anim.push((t) => { g.rotation.y = Math.sin(t * 0.8) * 0.02; });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Coder (same design, now in 3D)',
    text: 'A gold hoodie with the cipher-wheel emblem and a pocket, headphones round his neck, a laptop with the </> sign under his arm, navy trousers in two shades, cream sneakers with a gold sole and spiky dark hair with two taller tufts. Same face: brown eyes with a white highlight, red blush, a small smile.',
    build: coder,
  },
];
