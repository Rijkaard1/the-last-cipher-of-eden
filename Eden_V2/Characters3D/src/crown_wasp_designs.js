// The Crown Wasp: mini-boss of chapter 4 (The Tower of Objects). Four low-poly design options.
// A royal wasp: classes and inheritance are like a royal family, each child receives from its parent.
// His twist: no hints are allowed. Family of the Byte Spider (violet, gold, red eyes), two red eyes.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';

export { marker };

export const META = {
  title: 'The Crown Wasp: design options (low-poly 3D)',
  heading: 'The Crown Wasp',
  intro: 'The fourth general of the Overlord, guarding the Tower of Objects (chapter 4). The crown stands for classes and inheritance: a child receives what its parent has. His twist: no hints are allowed. Drag a figure to turn it. Same palette as the Byte Spider, two red eyes. Chosen on 18 December 2026: design 4, The Knight Wasp.',
  chosen: 4,
  camera: { dist: 11.5, targetY: 1.8 },
  floor: 2.9,
  foot: 'Chosen: design 4, The Knight Wasp.',
};

const RED = 0xff4a5c;

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ---- shared parts
function crown(parent, [x, y, z], r = 0.46, h = 0.5, spikes = 7) {
  const c = new THREE.Group();
  c.position.set(x, y, z);
  part(c, new THREE.CylinderGeometry(r, r * 0.9, h * 0.38, 12, 1, true), C.gold, [0, 0, 0], [0, 0, 0], [1, 1, 1], { side: THREE.DoubleSide });
  part(c, new THREE.TorusGeometry(r * 0.95, h * 0.06, 4, 12), C.goldDark, [0, -h * 0.19, 0], [Math.PI / 2, 0, 0]);
  for (let k = 0; k < spikes; k++) {
    const a = (k / spikes) * Math.PI * 2;
    const tall = k % 2 ? 0.7 : 1;
    part(c, new THREE.ConeGeometry(r * 0.17, h * tall, 4), C.gold, [Math.cos(a) * r * 0.92, h * 0.19 + h * tall * 0.5, Math.sin(a) * r * 0.92]);
    part(c, ico(r * 0.1, 0), RED, [Math.cos(a) * r * 0.92, h * 0.19 + h * tall, Math.sin(a) * r * 0.92], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.6 });
  }
  parent.add(c);
  return c;
}

function wings(g, [x, y, z], scale = 1, color = C.cream) {
  const out = [];
  for (const s of [-1, 1]) {
    const w = new THREE.Group();
    w.position.set(x * s, y, z);
    part(w, ico(0.8 * scale, 1), color, [s * 0.4 * scale, 0.5 * scale, 0], [0, 0, s * -0.4], [0.42, 1.0, 0.03], { transparent: true, opacity: 0.55 });
    part(w, ico(0.55 * scale, 1), color, [s * 0.35 * scale, -0.3 * scale, 0], [0, 0, s * 0.5], [0.4, 0.9, 0.03], { transparent: true, opacity: 0.5 });
    g.add(w);
    out.push({ w, s });
  }
  g.userData.anim.push((t) => { out.forEach(({ w, s }) => { w.rotation.y = s * (0.35 + Math.sin(t * 22) * 0.25); }); });
}

// A wasp standing upright like the other mini-bosses. withHead lets a design draw its own head gear.
function waspBody(g, { stripes = C.gold, armsDown = true } = {}) {
  for (const s of [-1, 1]) {
    limb(g, [s * 0.22, 0.85, 0], [s * 0.3, 0.1, 0.12], 0.1, 0.07, C.violetDark);
    part(g, ico(0.12, 1), C.gold, [s * 0.3, 0.06, 0.22], [0, 0, 0], [1.2, 0.5, 1.6]);
  }
  part(g, ico(0.62, 1), C.violet, [0, 0.98, -0.05], [0, 0, 0], [0.95, 1.3, 0.95]);
  for (const [y, r] of [[0.62, 0.42], [0.9, 0.56], [1.18, 0.5]]) part(g, new THREE.TorusGeometry(r, 0.06, 4, 12), stripes, [0, y, -0.05], [Math.PI / 2, 0, 0]);
  part(g, new THREE.ConeGeometry(0.1, 0.55, 5), C.gold, [0, 0.3, -0.5], [-2.2, 0, 0]);
  part(g, ico(0.2, 1), C.violetDark, [0, 1.62, 0]);
  part(g, ico(0.58, 1), C.violetLight, [0, 2.0, 0], [0, 0, 0], [1.05, 1, 0.95]);
  for (const s of [-1, 1]) {
    limb(g, [s * 0.55, 2.05, 0], [s * 0.8, 1.55, 0.45], 0.13, 0.1, C.violetLight);
    part(g, ico(0.13, 1), C.violetDark, [s * 0.8, 1.5, 0.47]);
  }
  part(g, ico(0.52, 1), C.violet, [0, 2.72, 0.1], [0, 0, 0], [1.1, 0.95, 1]);
  const eyes = [];
  for (const s of [-1, 1]) {
    eyes.push(part(g, ico(0.15, 1), RED, [s * 0.22, 2.77, 0.55], [0, 0, 0], [1, 1.2, 0.6], { emissive: RED, emissiveIntensity: 0.7 }));
    part(g, ico(0.045, 0), C.white, [s * 0.22 + 0.05, 2.84, 0.62]);
    part(g, new THREE.BoxGeometry(0.3, 0.07, 0.07), C.violetDark, [s * 0.22, 3.0, 0.57], [0, 0, s * 0.35]);
    part(g, new THREE.ConeGeometry(0.05, 0.22, 4), C.cream, [s * 0.1, 2.4, 0.5], [Math.PI, 0, 0]);
    limb(g, [s * 0.18, 3.1, 0.15], [s * 0.42, 3.5, 0.3], 0.03, 0.025, C.gold, 4);
  }
  g.userData.anim.push((t) => { eyes.forEach((e) => { e.material.emissiveIntensity = 0.65 + Math.sin(t * 3) * 0.2; }); });
  return eyes;
}

// ---- 1. The Queen Wasp
function queenWasp() {
  const g = newFigure();
  waspBody(g);
  wings(g, [0.35, 2.3, -0.3]);
  crown(g, [0, 3.2, 0.1], 0.5, 0.62, 7);
  // royal cape, a necklace and a sceptre
  const cape = part(g, new THREE.BoxGeometry(1.5, 1.7, 0.06), C.red, [0, 1.25, -0.5], [0.12, 0, 0]);
  part(g, new THREE.BoxGeometry(1.6, 0.12, 0.08), C.cream, [0, 2.07, -0.48], [0.12, 0, 0]);
  for (let k = -3; k <= 3; k++) part(g, ico(0.07, 0), k === 0 ? RED : C.gold, [k * 0.14, 1.62 - Math.abs(k) * 0.03, 0.5]);
  limb(g, [0.8, 1.5, 0.45], [0.95, 2.9, 0.5], 0.05, 0.05, C.goldDark);
  part(g, ico(0.2, 1), C.gold, [0.95, 3.0, 0.5]);
  part(g, ico(0.1, 1), RED, [0.95, 3.0, 0.62], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.6 });
  part(g, new THREE.TorusGeometry(0.24, 0.03, 4, 10), C.gold, [0.95, 3.0, 0.5], [Math.PI / 2, 0, 0]);
  g.userData.anim.push((t) => { cape.rotation.x = 0.12 + Math.sin(t * 1.8) * 0.04; });
  return g;
}

// ---- 2. The Hive Mother: three small crowned wasps are her "children"
function hiveMother() {
  const g = newFigure();
  waspBody(g, { stripes: C.gold });
  wings(g, [0.35, 2.3, -0.3]);
  crown(g, [0, 3.18, 0.1], 0.46, 0.5, 7);
  const kids = [0, 1, 2].map((k) => {
    const c = new THREE.Group();
    part(c, ico(0.22, 1), C.violet, [0, 0, 0], [0, 0, 0], [0.9, 1.2, 0.9]);
    part(c, new THREE.TorusGeometry(0.19, 0.03, 4, 10), C.gold, [0, 0, 0], [Math.PI / 2, 0, 0]);
    part(c, ico(0.15, 1), C.violetLight, [0, 0.27, 0.02]);
    for (const s of [-1, 1]) part(c, ico(0.045, 0), RED, [s * 0.06, 0.3, 0.13], [0, 0, 0], [1, 1.2, 0.6], { emissive: RED, emissiveIntensity: 0.8 });
    for (const s of [-1, 1]) part(c, ico(0.14, 1), C.cream, [s * 0.2, 0.28, -0.05], [0, 0, s * -0.4], [0.5, 1, 0.1], { transparent: true, opacity: 0.55 });
    crown(c, [0, 0.45, 0.02], 0.12, 0.17, 5);
    g.add(c);
    return c;
  });
  const lines = kids.map(() => {
    const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]);
    const l = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: C.gold }));
    l.frustumCulled = false;
    g.add(l);
    return l;
  });
  g.userData.anim.push((t) => {
    kids.forEach((c, k) => {
      const a = t * 0.8 + (k * Math.PI * 2) / 3;
      c.position.set(Math.cos(a) * 1.7, 1.2 + Math.sin(t * 1.5 + k) * 0.15 + k * 0.45, Math.sin(a) * 1.3);
      c.rotation.y = -a + Math.PI / 2;
      const pos = lines[k].geometry.attributes.position;
      pos.setXYZ(0, 0, 1.9, 0);
      pos.setXYZ(1, c.position.x, c.position.y + 0.1, c.position.z);
      pos.needsUpdate = true;
    });
  });
  return g;
}

// ---- 3. The Tower Wasp: a tower of honeycomb cells behind her, a castle crown on her head
function towerWasp() {
  const g = newFigure();
  waspBody(g);
  wings(g, [0.35, 2.3, -0.3]);
  // crown made of castle battlements
  const c = new THREE.Group();
  c.position.set(0, 3.18, 0.1);
  part(c, new THREE.CylinderGeometry(0.5, 0.45, 0.28, 8), C.gold);
  for (let k = 0; k < 8; k++) {
    const a = (k / 8) * Math.PI * 2;
    if (k % 2 === 0) part(c, new THREE.BoxGeometry(0.17, 0.2, 0.17), C.gold, [Math.cos(a) * 0.46, 0.24, Math.sin(a) * 0.46], [0, -a, 0]);
  }
  part(c, ico(0.07, 0), RED, [0, 0.14, 0.48], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.7 });
  g.add(c);
  // the tower of hexagonal cells (each one is an object)
  const tiers = [[1.6, 0.9, 0.0], [1.4, 1.7, 0.0], [1.2, 2.5, 0.0], [1.0, 3.3, 0.0]];
  tiers.forEach(([r, y], k) => {
    part(g, new THREE.CylinderGeometry(r, r * 1.05, 0.75, 6), k % 2 ? 0x7a68a8 : C.violetLight, [0, y - 0.5, -1.6], [0, 0.3, 0]);
    part(g, new THREE.CylinderGeometry(r * 1.07, r * 1.07, 0.07, 6), C.gold, [0, y - 0.1, -1.6], [0, 0.3, 0]);
    for (const dx of [-0.8, -0.45, 0.45, 0.8]) part(g, new THREE.BoxGeometry(0.2, 0.28, 0.05), 0xffd36b, [dx, y - 0.45, -1.6 + r * 0.8], [0, 0, 0], [1, 1, 1], { emissive: 0xffc24a, emissiveIntensity: 0.7 });
  });
  for (let k = 0; k < 6; k++) {
    const a = (k / 6) * Math.PI * 2;
    part(g, new THREE.BoxGeometry(0.22, 0.25, 0.22), C.gold, [Math.cos(a) * 0.8, 3.82, -1.6 + Math.sin(a) * 0.8]);
  }
  part(g, new THREE.CylinderGeometry(0.03, 0.03, 0.7, 5), C.goldDark, [0, 4.1, -1.6]);
  part(g, new THREE.BoxGeometry(0.45, 0.28, 0.03), C.red, [0.25, 4.3, -1.6]);
  return g;
}

// ---- 4. The Knight Wasp: helmet, lance and a shield showing "no hints"
function knightWasp() {
  const g = newFigure();
  waspBody(g);
  wings(g, [0.35, 2.3, -0.3]);
  // helmet over the head, visor open so the eyes show
  part(g, new THREE.SphereGeometry(0.6, 10, 6, 0, Math.PI * 2, 0, Math.PI * 0.5), C.goldDark, [0, 2.8, 0.08], [0, 0, 0], [1.1, 1, 1.05]);
  part(g, new THREE.TorusGeometry(0.62, 0.05, 4, 12), C.gold, [0, 2.8, 0.08], [Math.PI / 2, 0, 0], [1.1, 1.05, 1]);
  for (const s of [-1, 1]) part(g, new THREE.BoxGeometry(0.1, 0.55, 0.1), C.goldDark, [s * 0.62, 2.55, 0.1]);
  crown(g, [0, 3.35, 0.08], 0.3, 0.42, 5);
  // gold armour with a crown emblem
  const emblem = canvasTex(128, 128, (c, w, h) => {
    c.fillStyle = '#c9a24b'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#14182b';
    c.beginPath(); c.moveTo(20, 90); c.lineTo(20, 40); c.lineTo(45, 62); c.lineTo(64, 28); c.lineTo(83, 62); c.lineTo(108, 40); c.lineTo(108, 90); c.closePath(); c.fill();
    c.fillRect(20, 96, 88, 12);
  });
  const plate = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.8, 0.14), new THREE.MeshStandardMaterial({ map: emblem, flatShading: true }));
  plate.position.set(0, 1.98, 0.5);
  plate.rotation.x = -0.15;
  plate.castShadow = true;
  g.add(plate);
  for (const s of [-1, 1]) {
    part(g, ico(0.3, 1), C.gold, [s * 0.68, 2.25, 0.0], [0, 0, 0], [1, 0.7, 1]);
    part(g, new THREE.ConeGeometry(0.09, 0.42, 5), C.goldDark, [s * 0.8, 2.52, 0.0], [0, 0, -s * 0.4]);
  }
  // shield with a crossed-out light bulb: no hints
  const shieldTex = canvasTex(256, 256, (c, w, h) => {
    c.fillStyle = '#3a2d52'; c.beginPath(); c.arc(128, 128, 124, 0, 7); c.fill();
    c.strokeStyle = '#c9a24b'; c.lineWidth = 14; c.beginPath(); c.arc(128, 128, 116, 0, 7); c.stroke();
    c.fillStyle = '#ffd36b'; c.beginPath(); c.arc(128, 105, 46, 0, 7); c.fill();
    c.fillStyle = '#e8e2cf'; c.fillRect(106, 146, 44, 14); c.fillRect(110, 164, 36, 12);
    c.strokeStyle = '#d1495b'; c.lineWidth = 16; c.beginPath(); c.arc(128, 128, 84, 0, 7); c.moveTo(74, 74); c.lineTo(182, 182); c.stroke();
  });
  const shield = new THREE.Group();
  shield.position.set(-1.0, 1.3, 0.6);
  shield.rotation.y = 0.35;
  part(shield, new THREE.CylinderGeometry(0.72, 0.72, 0.1, 16), C.goldDark, [0, 0, 0], [Math.PI / 2, 0, 0]);
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.66, 20), new THREE.MeshStandardMaterial({ map: shieldTex }));
  face.position.z = 0.06;
  shield.add(face);
  g.add(shield);
  // lance with a pennant
  limb(g, [0.85, 1.4, 0.5], [1.05, 3.5, 0.5], 0.05, 0.04, C.goldDark);
  part(g, new THREE.ConeGeometry(0.1, 0.5, 5), C.gold, [1.06, 3.75, 0.5]);
  const flag = part(g, new THREE.BoxGeometry(0.5, 0.3, 0.03), C.red, [1.35, 3.35, 0.5]);
  g.userData.anim.push((t) => { flag.rotation.y = Math.sin(t * 3) * 0.2; });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Queen Wasp',
    text: 'A royal wasp with a tall gold crown set with red jewels, a red cape, a gold necklace and a sceptre. Violet and gold stripes, glassy wings. The classic "crown" picture and the easiest to read from far away.',
    build: queenWasp,
  },
  {
    name: 'The Hive Mother',
    text: 'A crowned wasp with three small crowned wasps circling her, each joined to her by a thin gold line. It shows inheritance, the key idea of the chapter: children receive what the parent has.',
    build: hiveMother,
  },
  {
    name: 'The Tower Wasp',
    text: 'She wears a crown shaped like castle battlements and stands in front of a tower built from stacked hexagon cells, each cell an object, with lit windows and a red flag on top. Ties the boss to the chapter name, the Tower of Objects.',
    build: towerWasp,
  },
  {
    name: 'The Knight Wasp',
    text: 'A knight in a gold helmet with a small crown, a gold breastplate with a crown emblem, a lance with a red pennant and a shield showing a light bulb crossed out in red, which means "no hints". The most menacing and the only one that shows the chapter twist.',
    build: knightWasp,
  },
];
