// Nibble, the Coder's companion: four low-poly design options.
// A small floating robot that follows the player and gives hints. One big blue eye, gold body, same palette.
import * as THREE from 'three';
import { C, part, ico, newFigure, marker } from './lowpoly.js';

export { marker };

export const META = {
  title: 'Nibble: design options (low-poly 3D)',
  heading: 'Nibble',
  intro: 'The small floating companion that follows the Coder and gives hints. Drag a figure to turn it. Four designs, all with one friendly blue eye and the project palette. Chosen on 18 December 2026: design 1, The Lantern Bot.',
  chosen: 1,
  camera: { dist: 6.6, targetY: 1.35 },
  foot: 'Chosen: design 1, The Lantern Bot.',
};

const EYE = 0x7f93ff;

// One big eye on a dark face plate, looking towards +z. It blinks now and then.
function addEye(g, pos, r, owner = g) {
  const eye = new THREE.Group();
  eye.position.set(...pos);
  part(eye, new THREE.CylinderGeometry(r * 1.45, r * 1.45, 0.06, 10), C.navy, [0, 0, 0], [Math.PI / 2, 0, 0]);
  const ball = part(eye, ico(r, 1), EYE, [0, 0, 0.05], [0, 0, 0], [1, 1, 0.55], { emissive: EYE, emissiveIntensity: 0.55 });
  part(eye, ico(r * 0.42, 0), C.navy, [0, 0, r * 0.38]);
  part(eye, ico(r * 0.22, 0), C.white, [r * 0.32, r * 0.34, r * 0.4]);
  g.add(eye);
  owner.userData.anim.push((t) => {
    const k = (t % 4.2) < 0.14 ? 0.1 : 1;
    ball.scale.y = k;
  });
  return eye;
}

// A blue thruster flame under the body.
function addThruster(g, y, r = 0.16) {
  part(g, new THREE.CylinderGeometry(r, r * 0.5, 0.16, 6), C.navy, [0, y, 0]);
  const flame = part(g, new THREE.ConeGeometry(r * 0.8, 0.4, 6), EYE, [0, y - 0.26, 0], [Math.PI, 0, 0], [1, 1, 1],
    { emissive: EYE, emissiveIntensity: 1, transparent: true, opacity: 0.85 });
  g.userData.anim.push((t) => { flame.scale.set(1, 0.8 + Math.sin(t * 14) * 0.2, 1); });
}

// 1. The Lantern Bot
function lanternBot() {
  const g = newFigure();
  part(g, ico(0.5, 1), C.gold, [0, 1.3, 0], [0, 0, 0], [1, 0.95, 1]);
  part(g, new THREE.TorusGeometry(0.5, 0.05, 4, 10), C.goldDark, [0, 1.3, 0], [Math.PI / 2, 0, 0]);
  addEye(g, [0, 1.32, 0.42], 0.2);
  for (const s of [-1, 1]) {
    part(g, new THREE.BoxGeometry(0.34, 0.07, 0.24), C.goldDark, [s * 0.66, 1.3, 0], [0, 0, s * 0.45]);
    part(g, ico(0.07, 0), C.cream, [s * 0.82, 1.38, 0]);
  }
  // the lantern on top
  part(g, new THREE.CylinderGeometry(0.2, 0.27, 0.12, 6), C.navy, [0, 1.84, 0]);
  const glass = part(g, new THREE.CylinderGeometry(0.2, 0.2, 0.36, 6), 0xffd36b, [0, 2.08, 0], [0, 0, 0], [1, 1, 1],
    { emissive: 0xffc24a, emissiveIntensity: 1, transparent: true, opacity: 0.9 });
  for (let k = 0; k < 6; k++) {
    const a = (k * Math.PI) / 3;
    part(g, new THREE.BoxGeometry(0.03, 0.38, 0.03), C.navy, [Math.cos(a) * 0.2, 2.08, Math.sin(a) * 0.2]);
  }
  part(g, new THREE.ConeGeometry(0.27, 0.2, 6), C.navy, [0, 2.36, 0]);
  part(g, new THREE.TorusGeometry(0.07, 0.015, 4, 8), C.gold, [0, 2.52, 0]);
  addThruster(g, 0.74);
  g.userData.anim.push((t) => { glass.material.emissiveIntensity = 0.8 + Math.sin(t * 3) * 0.25; });
  return g;
}

// 2. The Cipher Cube
function cipherCube() {
  const g = newFigure();
  const body = new THREE.Group();
  body.position.set(0, 1.3, 0);
  body.rotation.y = 0.35;
  g.add(body);
  part(body, new THREE.BoxGeometry(0.9, 0.9, 0.9), C.gold);
  for (const s of [-1, 1]) for (const v of [-1, 1]) part(body, ico(0.07, 0), C.cream, [s * 0.4, v * 0.4, 0.46]);
  part(body, new THREE.BoxGeometry(0.9, 0.06, 0.92), C.goldDark, [0, 0, 0]);
  for (const s of [-1, 1]) part(body, ico(0.1, 1), C.red, [s * 0.38, -0.2, 0.46], [0, 0, 0], [1, 0.7, 0.4], { transparent: true, opacity: 0.45 });
  addEye(body, [0, 0.12, 0.45], 0.2, g);
  // the small Cipher Wheel that spins on top like a propeller
  const prop = new THREE.Group();
  prop.position.set(0, 1.95, 0);
  part(prop, new THREE.CylinderGeometry(0.04, 0.04, 0.2, 5), C.goldDark, [0, -0.15, 0]);
  const ring = new THREE.Group();
  ring.rotation.x = Math.PI / 2;
  part(ring, new THREE.TorusGeometry(0.34, 0.05, 4, 12), C.gold);
  for (let k = 0; k < 3; k++) part(ring, new THREE.BoxGeometry(0.07, 0.68, 0.07), C.gold, [0, 0, 0], [0, 0, (k * Math.PI) / 3]);
  part(ring, ico(0.09, 1), C.red);
  prop.add(ring);
  g.add(prop);
  g.userData.anim.push((t) => { ring.rotation.z = t * 4; });
  addThruster(g, 0.7, 0.14);
  return g;
}

// 3. The Firefly Drone
function firefly() {
  const g = newFigure();
  part(g, ico(0.4, 1), C.gold, [0, 1.3, 0.05], [0, 0, 0], [0.95, 0.95, 1.25]);
  for (const z of [-0.2, 0.2]) part(g, new THREE.TorusGeometry(0.38, 0.04, 4, 10), C.navy, [0, 1.3, z]);
  addEye(g, [0, 1.36, 0.5], 0.18);
  const tail = part(g, ico(0.3, 1), 0xffd36b, [0, 1.22, -0.58], [0, 0, 0], [1, 1, 1],
    { emissive: 0xffc24a, emissiveIntensity: 1.2 });
  const wings = [-1, 1].map((s) => {
    const w = new THREE.Group();
    w.position.set(s * 0.26, 1.64, 0);
    part(w, ico(0.3, 1), C.cream, [s * 0.34, 0, 0], [0, 0, 0], [1.2, 0.07, 0.75], { transparent: true, opacity: 0.65 });
    g.add(w);
    return { w, s };
  });
  for (const s of [-1, 1]) {
    part(g, new THREE.CylinderGeometry(0.015, 0.015, 0.5, 4), C.goldDark, [s * 0.14, 1.78, 0.38], [0.5, 0, -s * 0.25]);
    part(g, ico(0.06, 0), C.gold, [s * 0.2, 2.0, 0.5]);
  }
  g.userData.anim.push((t) => {
    wings.forEach(({ w, s }) => { w.rotation.z = s * (0.35 + Math.sin(t * 20) * 0.3); });
    tail.material.emissiveIntensity = 0.9 + Math.sin(t * 2.5) * 0.4;
  });
  return g;
}

// 4. The Wheel Wisp
function wheelWisp() {
  const g = newFigure();
  const ring = new THREE.Group();
  ring.position.set(0, 1.35, 0);
  part(ring, new THREE.TorusGeometry(0.58, 0.1, 5, 14), C.gold);
  for (let k = 0; k < 3; k++) part(ring, new THREE.BoxGeometry(0.1, 1.16, 0.1), C.goldDark, [0, 0, 0], [0, 0, (k * Math.PI) / 3]);
  for (let k = 0; k < 6; k++) {
    const a = (k * Math.PI) / 3 + Math.PI / 6;
    part(ring, ico(0.09, 0), C.cream, [Math.cos(a) * 0.58, Math.sin(a) * 0.58, 0]);
  }
  g.add(ring);
  part(g, ico(0.36, 1), C.gold, [0, 1.35, 0], [0, 0, 0], [1, 1, 0.7]);
  addEye(g, [0, 1.35, 0.22], 0.2);
  const orbs = [0, 1, 2].map(() => part(g, ico(0.07, 1), C.cream, [0, 0, 0], [0, 0, 0], [1, 1, 1],
    { emissive: 0xffe9a8, emissiveIntensity: 0.9 }));
  g.userData.anim.push((t) => {
    ring.rotation.z = t * 0.5;
    orbs.forEach((o, k) => {
      const a = t * 1.2 + (k * Math.PI * 2) / 3;
      o.position.set(Math.cos(a) * 0.9, 1.35 + Math.sin(a) * 0.9, Math.sin(a * 2) * 0.12);
    });
  });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Lantern Bot',
    text: 'A round gold body with one big blue eye and a glowing lantern on top, small fins on the sides and a blue thruster below. Friendly and easy to read from far away. The lantern fits the Keeper\'s "light".',
    build: lanternBot,
  },
  {
    name: 'The Cipher Cube',
    text: 'A gold cube with rounded blush cheeks and one blue eye. A small Cipher Wheel spins on top like a propeller. Looks more like a machine, and the cube shape is simple to model and animate.',
    build: cipherCube,
  },
  {
    name: 'The Firefly Drone',
    text: 'An oval gold body with navy stripes, glassy flapping wings, two antennae and a glowing tail. It lights the path in dark places. The most alive and playful option.',
    build: firefly,
  },
  {
    name: 'The Wheel Wisp',
    text: 'The Cipher Wheel from the logo as a floating ring with a small gold core and one blue eye. Three tiny lights orbit it. It ties directly to the logo and to the Keeper\'s staff.',
    build: wheelWisp,
  },
];
