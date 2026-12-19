// The Keeper of Eden: four low-poly design options.
// Chibi proportions like the Coder: a big round head on a short body. Units are arbitrary; feet at y = 0.
import * as THREE from 'three';
import { C, part, wheel, ico, newFigure, marker } from './lowpoly.js';
import { HEAD_Y, HEAD_R, fp, addFace, addBody, addArm } from './human.js';

export const META = {
  title: 'The Keeper of Eden: design options (low-poly 3D)',
  heading: 'The Keeper of Eden',
  intro: 'The old guardian who gives the Coder his quest. Drag a figure to turn it. Four designs, same size and same palette as the Coder. Chosen on 18 December 2026: design 1 and subtitle style A.',
  chosen: 1,
  chosenStyle: 'bar',
  foot: 'Chosen: design 1, The Gold-Robed Sage, with subtitle Style A (cinematic bar).',
  dialogue: {
    left: { name: 'The Keeper', letter: 'K', color: '#c9a24b' },
    right: { name: 'The Coder', letter: 'C', color: '#7f93ff' },
    lines: [
      { who: 'left', text: 'Welcome to Eden Village, young Coder. I am the Keeper of the Cipher.' },
      { who: 'right', text: 'Keeper, the Overlord has locked the girl I love in a cell on the Firewall. I must reach her.' },
      { who: 'left', text: 'Then listen carefully. Each gate between you and the Firewall is sealed by a question.' },
      { who: 'right', text: 'I understand. A correct answer will open each gate.' },
      { who: 'left', text: 'That is so. A wrong answer lets a Byte Spider enter her cell. Five of them will end the quest.' },
      { who: 'right', text: 'Then I will answer with care. Please show me the first gate.' },
      { who: 'left', text: 'Follow the path to the garden. My light, Nibble, will go with you.' },
    ],
  },
};

function addStaff(g, x = 0.98, z = 0.35, top = 'wheel') {
  part(g, new THREE.CylinderGeometry(0.05, 0.06, 3.2, 6), C.goldDark, [x, 1.6, z]);
  if (top === 'wheel') {
    const w = wheel(g, [x, 3.35, z], 0.38, 0.055);
    g.userData.anim.push((t) => { w.rotation.z = t * 0.5; });
  }
}

// 1. The Gold-Robed Sage
function sage() {
  const g = newFigure();
  addBody(g, { robe: C.cream, trim: C.gold, belt: C.blue });
  addFace(g, { brow: C.white, browW: 0.3 });
  for (const s of [-1, 1]) part(g, ico(0.2, 1), C.hair, [s * 0.64, HEAD_Y - 0.05, -0.1], [0, 0, 0], [0.8, 1.5, 1]);
  part(g, new THREE.ConeGeometry(0.46, 1.15, 6), C.white, [0, 1.72, 0.27], [Math.PI, 0, 0], [1, 1, 0.7]);
  for (const s of [-1, 1]) {
    part(g, new THREE.ConeGeometry(0.1, 0.42, 5), C.white, [s * 0.17, HEAD_Y - 0.26, 0.58], [0, 0, -s * (Math.PI / 2 + 0.3)], [1, 1, 0.8]);
  }
  addArm(g, 1, [0.96, 1.25, 0.35], C.cream);
  addStaff(g);
  addArm(g, -1, [-0.8, 1.05, 0.3], C.cream);
  return g;
}

// 2. The Hooded Hermit
function hermit() {
  const g = newFigure();
  addBody(g, { robe: C.blue, trim: C.gold, belt: C.goldDark, shoulders: 0x3b4678 });
  addFace(g, { brow: C.hair, browW: 0.34 });
  part(g, new THREE.SphereGeometry(0.8, 8, 6, Math.PI / 2 + 0.8, Math.PI * 2 - 1.6, 0, Math.PI * 0.8),
    C.blue, [0, HEAD_Y + 0.03, -0.1], [0, 0, 0], [1, 1, 1], { side: THREE.DoubleSide });
  part(g, new THREE.ConeGeometry(0.3, 0.7, 5), C.blue, [0, HEAD_Y + 0.72, -0.5], [-1.0, 0, 0]);
  part(g, new THREE.TorusGeometry(0.62, 0.14, 4, 8), 0x3b4678, [0, 1.95, 0], [Math.PI / 2, 0, 0]);
  part(g, new THREE.ConeGeometry(0.34, 0.65, 6), C.hair, [0, 2.0, 0.27], [Math.PI, 0, 0], [1, 1, 0.7]);
  for (const s of [-1, 1]) {
    part(g, new THREE.ConeGeometry(0.08, 0.3, 5), C.hair, [s * 0.14, HEAD_Y - 0.27, 0.58], [0, 0, -s * (Math.PI / 2 + 0.3)], [1, 1, 0.8]);
  }
  const pendant = wheel(g, [0, 1.38, 0.64], 0.2, 0.035);
  g.userData.anim.push((t) => { pendant.rotation.z = -t * 0.6; });
  // staff with a hanging lantern
  const x = 1.0, z = 0.35;
  part(g, new THREE.CylinderGeometry(0.05, 0.06, 3.2, 6), C.goldDark, [x, 1.6, z]);
  part(g, new THREE.ConeGeometry(0.1, 0.22, 5), C.gold, [x, 3.3, z]);
  part(g, new THREE.BoxGeometry(0.36, 0.05, 0.05), C.goldDark, [x + 0.18, 3.18, z]);
  const lamp = new THREE.Group();
  lamp.position.set(x + 0.36, 3.18, z);
  part(lamp, new THREE.BoxGeometry(0.03, 0.2, 0.03), C.goldDark, [0, -0.1, 0]);
  part(lamp, new THREE.BoxGeometry(0.3, 0.38, 0.3), 0xffd36b, [0, -0.4, 0], [0, 0, 0], [1, 1, 1],
    { emissive: 0xffc24a, emissiveIntensity: 0.9 });
  part(lamp, new THREE.ConeGeometry(0.24, 0.16, 4), C.navy, [0, -0.13, 0], [0, Math.PI / 4, 0]);
  part(lamp, new THREE.BoxGeometry(0.34, 0.06, 0.34), C.navy, [0, -0.62, 0]);
  g.add(lamp);
  g.userData.anim.push((t) => { lamp.rotation.z = Math.sin(t * 1.4) * 0.08; });
  addArm(g, 1, [0.98, 1.25, 0.35], C.blue);
  addArm(g, -1, [-0.8, 1.05, 0.3], C.blue);
  return g;
}

// 3. The Gardener of Eden
function gardener() {
  const g = newFigure();
  addBody(g, { robe: 0x232a4a, trim: C.gold, belt: C.goldDark });
  addFace(g, { brow: C.white, browW: 0.24 });
  part(g, new THREE.BoxGeometry(0.66, 1.1, 0.06), C.cream, [0, 0.95, 0.67], [-0.2, 0, 0]);
  part(g, new THREE.BoxGeometry(0.3, 0.26, 0.05), C.blue, [0, 0.8, 0.71], [-0.2, 0, 0]);
  // hat
  part(g, new THREE.CylinderGeometry(1.0, 1.0, 0.06, 10), C.cream, [0, 3.0, 0], [0.04, 0, 0.03]);
  part(g, new THREE.CylinderGeometry(0.46, 0.54, 0.4, 8), C.cream, [0, 3.22, 0]);
  part(g, new THREE.CylinderGeometry(0.555, 0.565, 0.12, 8), C.gold, [0, 3.06, 0]);
  part(g, ico(0.11, 1), C.red, [0.28, 3.07, 0.5]);
  part(g, new THREE.ConeGeometry(0.05, 0.14, 4), C.goldDark, [0.28, 3.19, 0.5], [0.3, 0, 0.4]);
  for (const s of [-1, 1]) {
    part(g, ico(0.17, 1), C.hair, [s * 0.64, 2.7, 0]);
    part(g, ico(0.15, 1), C.hair, [s * 0.66, 2.46, -0.1]);
    part(g, new THREE.ConeGeometry(0.15, 0.55, 5), C.white, [s * 0.22, HEAD_Y - 0.28, 0.6], [0, 0, -s * (Math.PI / 2 + 0.55)], [1, 1, 0.8]);
  }
  addArm(g, 1, [0.96, 1.25, 0.35], C.cream);
  addStaff(g);
  addArm(g, -1, [-0.62, 1.3, 0.5], C.cream);
  part(g, ico(0.13, 1), C.red, [-0.62, 1.5, 0.52]);
  part(g, new THREE.CylinderGeometry(0.012, 0.012, 0.1, 4), C.goldDark, [-0.62, 1.64, 0.52]);
  return g;
}

// 4. The Cipher Monk
function monk() {
  const g = newFigure();
  addBody(g, { robe: C.gold, trim: C.cream, belt: C.navy });
  addFace(g, { brow: C.white, browW: 0.3 });
  part(g, new THREE.BoxGeometry(0.2, 1.4, 0.07), C.blue, [0.05, 1.2, 0.7], [-0.2, 0, 0.5]);
  for (const s of [-1, 1]) {
    // long eyebrows that hang to the cheeks, and a thin long moustache
    const b = fp(s * 0.5, 0.2);
    part(g, new THREE.ConeGeometry(0.06, 0.55, 4), C.white, [b[0] + s * 0.06, b[1] - 0.2, b[2]], [0, 0, s * 0.12]);
    part(g, new THREE.ConeGeometry(0.07, 0.95, 4), C.white, [s * 0.14, HEAD_Y - 0.65, 0.58], [Math.PI, 0, s * 0.1], [1, 1, 0.8]);
  }
  part(g, ico(0.07, 1), C.white, [0, HEAD_Y - 0.3, 0.6]);
  // prayer hands
  addArm(g, 1, [0.09, 1.5, 0.55], C.gold);
  addArm(g, -1, [-0.09, 1.5, 0.55], C.gold);
  // floating Cipher Wheel behind the head, and three orbiting lights
  const halo = wheel(g, [0, HEAD_Y + 0.1, -0.7], 1.0, 0.06);
  const orbs = [0, 1, 2].map((k) => part(g, ico(0.1, 1), C.cream, [0, 0, 0], [0, 0, 0], [1, 1, 1],
    { emissive: 0xffe9a8, emissiveIntensity: 0.8 }));
  g.userData.anim.push((t) => {
    halo.rotation.z = t * 0.35;
    orbs.forEach((o, k) => {
      const a = t * 0.9 + (k * Math.PI * 2) / 3;
      o.position.set(Math.cos(a) * 1.35, HEAD_Y + 0.1 + Math.sin(a) * 1.35, -0.7);
    });
  });
  return g;
}

export { marker };

export const DESIGNS = [
  {
    name: 'The Gold-Robed Sage',
    text: 'Cream robe with a gold hem, a long white beard and bushy white brows. His staff carries the Cipher Wheel from the logo. The classic wise mentor, closest to a storybook elder.',
    build: sage,
  },
  {
    name: 'The Hooded Hermit',
    text: 'Deep blue hooded robe, a short grey beard and a small Cipher Wheel pendant on his chest. His staff holds a glowing lantern. A quiet, mysterious guide, good for dark places.',
    build: hermit,
  },
  {
    name: 'The Gardener of Eden',
    text: 'A wide straw hat with a gold band and a red apple, a navy tunic with a cream apron, a white walrus moustache and an apple in his hand. Warm and friendly, linked to the garden of Eden.',
    build: gardener,
  },
  {
    name: 'The Cipher Monk',
    text: 'Bald head, long white eyebrows and moustache, a gold robe with a blue sash and praying hands. A big Cipher Wheel turns behind his head with three small lights around it. The most magical option.',
    build: monk,
  },
];
