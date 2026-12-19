// Mira the Merchant: four low-poly design options.
// She runs the shop (costumes and power-ups) in Eden Village and at each chapter's camp.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';
import { HEAD_Y, HEAD_R, fp, addFace, addBody, addArm } from './human.js';

export { marker };

export const META = {
  title: 'Mira the Merchant: design options (low-poly 3D)',
  heading: 'Mira the Merchant',
  intro: 'She runs the shop where the Coder buys costumes and power-ups with the coins he earns. Drag a figure to turn it. Four designs, same size and palette as the Coder. Chosen on 18 December 2026: design 3, The Stall Keeper.',
  chosen: 3,
  camera: { dist: 12, targetY: 1.75 },
  foot: 'Chosen: design 3, The Stall Keeper.',
};

// ---- small helpers
function coin(g, pos, r = 0.09) {
  part(g, new THREE.CylinderGeometry(r, r, 0.03, 10), C.gold, pos, [Math.PI / 2, 0, 0]);
  part(g, new THREE.CylinderGeometry(r * 0.6, r * 0.6, 0.035, 10), C.goldDark, pos, [Math.PI / 2, 0, 0]);
}

function coinBelt(g, y = 1.15, r = 0.69) {
  for (let k = -3; k <= 3; k++) {
    const a = k * 0.3;
    coin(g, [Math.sin(a) * r, y, Math.cos(a) * r], 0.085);
  }
}

// Hair: a cap on top, an optional back part. The front stays open so the face is visible.
function hairCap(g, color) {
  part(g, new THREE.SphereGeometry(0.69, 8, 6, 0, Math.PI * 2, 0, Math.PI * 0.34), color, [0, HEAD_Y + 0.02, 0], [0, 0, 0], [1.05, 1.02, 1.03]);
  for (const s of [-1, 1]) part(g, ico(0.17, 1), color, [s * 0.2, HEAD_Y + 0.55, 0.42], [0, 0, 0], [1.2, 0.8, 0.8]);
}
function hairBack(g, color, depth = 0.8) {
  part(g, new THREE.SphereGeometry(0.72, 8, 6, Math.PI / 2 + 1.4, Math.PI * 2 - 2.8, 0, Math.PI * depth), color,
    [0, HEAD_Y + 0.02, -0.08], [0, 0, 0], [1.04, 1, 1], { side: THREE.DoubleSide });
}

function shiftX(g, dx) {
  const inner = new THREE.Group();
  [...g.children].forEach((c) => inner.add(c));
  inner.position.x = dx;
  g.add(inner);
}

// ---- 1. The Cart Merchant
function cartMerchant() {
  const g = newFigure();
  addBody(g, { robe: C.cream, trim: C.gold, belt: C.gold });
  addFace(g, { brow: C.brownDark, browW: 0.2 });
  hairCap(g, C.brown);
  hairBack(g, C.brown, 0.78);
  for (const s of [-1, 1]) {
    part(g, ico(0.22, 1), C.brown, [s * 0.5, HEAD_Y + 0.55, -0.15]);
    part(g, new THREE.TorusGeometry(0.12, 0.035, 4, 8), C.red, [s * 0.34, HEAD_Y + 0.52, 0.0], [0.3, s * 0.6, 0]);
  }
  // blue apron
  part(g, new THREE.BoxGeometry(0.7, 1.15, 0.06), C.blue, [0, 0.98, 0.67], [-0.2, 0, 0]);
  part(g, new THREE.BoxGeometry(0.72, 0.08, 0.07), C.gold, [0, 0.42, 0.74], [-0.2, 0, 0]);
  part(g, new THREE.BoxGeometry(0.28, 0.24, 0.05), C.navy, [0, 0.82, 0.71], [-0.2, 0, 0]);
  coinBelt(g);
  // the cart on the right
  const cx = 1.75;
  part(g, new THREE.BoxGeometry(1.0, 0.12, 1.5), C.brown, [cx, 0.72, -0.1]);
  for (const s of [-1, 1]) part(g, new THREE.BoxGeometry(0.08, 0.4, 1.5), C.brownDark, [cx + s * 0.5, 0.95, -0.1]);
  part(g, new THREE.BoxGeometry(1.0, 0.4, 0.08), C.brownDark, [cx, 0.95, -0.85]);
  for (const s of [-1, 1]) {
    part(g, new THREE.CylinderGeometry(0.38, 0.38, 0.09, 10), C.goldDark, [cx + s * 0.58, 0.38, -0.1], [0, 0, Math.PI / 2]);
    part(g, new THREE.CylinderGeometry(0.07, 0.07, 0.14, 6), C.gold, [cx + s * 0.58, 0.38, -0.1], [0, 0, Math.PI / 2]);
  }
  part(g, new THREE.BoxGeometry(0.5, 0.4, 0.5), C.cream, [cx - 0.12, 1.15, -0.45], [0, 0.2, 0]);
  part(g, new THREE.BoxGeometry(0.36, 0.3, 0.36), C.gold, [cx + 0.18, 1.1, -0.5], [0, -0.3, 0]);
  part(g, ico(0.3, 1), C.navy, [cx - 0.1, 1.2, 0.1], [0, 0, 0], [1, 0.9, 1]);
  part(g, ico(0.22, 1), C.cream, [cx + 0.2, 1.1, 0.2]);
  for (const [dx, dz] of [[0.05, 0.5], [0.3, 0.45], [-0.15, 0.45]]) part(g, ico(0.1, 1), C.red, [cx + dx, 1.0, dz]);
  // flag pole with a Cipher Wheel banner
  part(g, new THREE.CylinderGeometry(0.03, 0.03, 2.2, 5), C.goldDark, [cx + 0.45, 1.8, -0.8]);
  part(g, new THREE.BoxGeometry(0.5, 0.36, 0.04), C.blue, [cx + 0.7, 2.7, -0.8]);
  part(g, new THREE.TorusGeometry(0.12, 0.025, 4, 10), C.gold, [cx + 0.7, 2.7, -0.76]);
  // handle to her hand
  limb(g, [cx - 0.35, 0.95, 0.6], [0.95, 1.0, 0.5], 0.04, 0.04, C.goldDark);
  addArm(g, 1, [0.95, 1.0, 0.5], C.cream);
  addArm(g, -1, [-0.75, 1.1, 0.35], C.cream);
  g.userData.anim.push((t) => { g.rotation.z = Math.sin(t * 2) * 0.004; });
  shiftX(g, -0.85);
  return g;
}

// ---- 2. The Traveller Trader
function traveller() {
  const g = newFigure();
  addBody(g, { robe: C.navy, trim: C.gold, belt: C.brown });
  addFace(g, { brow: C.brownDark, browW: 0.2 });
  hairCap(g, C.brownDark);
  for (const s of [-1, 1]) part(g, ico(0.3, 1), C.brownDark, [s * 0.58, HEAD_Y - 0.12, 0.0], [0, 0, 0], [0.8, 1.4, 1]);
  part(g, ico(0.4, 1), C.brownDark, [0, HEAD_Y - 0.1, -0.5], [0, 0, 0], [1.3, 1.5, 0.8]);
  // goggles on her forehead
  part(g, new THREE.CylinderGeometry(0.7, 0.7, 0.1, 10, 1, true), C.brown, [0, HEAD_Y + 0.36, 0.0], [0.15, 0, 0], [1.02, 1, 0.97], { side: THREE.DoubleSide });
  for (const s of [-1, 1]) {
    part(g, new THREE.TorusGeometry(0.15, 0.04, 4, 10), C.gold, [s * 0.22, HEAD_Y + 0.4, 0.62], [0.15, 0, 0]);
    part(g, new THREE.CylinderGeometry(0.12, 0.12, 0.03, 10), 0x9fb4ff, [s * 0.22, HEAD_Y + 0.4, 0.62], [Math.PI / 2 + 0.15, 0, 0],
      [1, 1, 1], { transparent: true, opacity: 0.6 });
  }
  // red scarf
  part(g, new THREE.TorusGeometry(0.52, 0.13, 4, 8), C.red, [0, 1.9, 0], [Math.PI / 2, 0, 0]);
  part(g, new THREE.BoxGeometry(0.2, 0.75, 0.06), C.red, [0.25, 1.5, 0.52], [-0.15, 0, 0.1]);
  part(g, new THREE.BoxGeometry(0.2, 0.18, 0.06), C.cream, [0.25, 1.15, 0.52], [-0.15, 0, 0.1]);
  for (const y of [1.6, 1.35, 1.1]) for (const s of [-1, 1]) part(g, ico(0.045, 0), C.gold, [s * 0.1, y, 0.64]);
  coinBelt(g, 1.0);
  // the big backpack
  part(g, new THREE.BoxGeometry(1.1, 1.3, 0.55), C.brown, [0, 1.35, -0.72]);
  part(g, new THREE.BoxGeometry(1.14, 0.3, 0.6), C.brownDark, [0, 1.85, -0.72]);
  part(g, new THREE.BoxGeometry(0.5, 0.45, 0.2), C.brownDark, [0, 1.15, -1.08]);
  part(g, new THREE.CylinderGeometry(0.16, 0.16, 1.2, 8), C.cream, [0, 2.2, -0.7], [0, 0, Math.PI / 2]);
  part(g, new THREE.CylinderGeometry(0.17, 0.17, 0.1, 8), C.red, [0.3, 2.2, -0.7], [0, 0, Math.PI / 2]);
  part(g, new THREE.CylinderGeometry(0.2, 0.26, 0.4, 8), C.navy, [-0.4, 2.2, -0.9]);
  part(g, new THREE.BoxGeometry(0.28, 0.34, 0.28), 0xffd36b, [0.62, 1.35, -0.72], [0, 0, 0], [1, 1, 1], { emissive: 0xffc24a, emissiveIntensity: 0.8 });
  part(g, ico(0.2, 1), C.gold, [-0.65, 1.0, -0.72]);
  for (const s of [-1, 1]) limb(g, [s * 0.42, 1.7, 0.1], [s * 0.45, 1.7, -0.6], 0.06, 0.06, C.brownDark);
  addArm(g, 1, [0.8, 1.15, 0.45], C.navy);
  addArm(g, -1, [-0.8, 1.15, 0.45], C.navy);
  coin(g, [0.8, 1.35, 0.5], 0.18);
  return g;
}

// ---- 3. The Stall Keeper
function stallKeeper() {
  const g = newFigure();
  addBody(g, { robe: C.cream, trim: C.gold, belt: C.blue });
  addFace(g, { brow: C.brownDark, browW: 0.2 });
  // blue headscarf
  part(g, new THREE.SphereGeometry(0.7, 8, 6, 0, Math.PI * 2, 0, Math.PI * 0.4), C.blue, [0, HEAD_Y + 0.02, -0.02], [0, 0, 0], [1.06, 1.02, 1.04]);
  part(g, new THREE.TorusGeometry(0.62, 0.07, 4, 10, Math.PI), C.gold, [0, HEAD_Y + 0.28, 0.02], [0.2, 0, 0]);
  part(g, ico(0.2, 1), C.blue, [0.55, HEAD_Y + 0.4, -0.25]);
  part(g, new THREE.ConeGeometry(0.1, 0.4, 4), C.blue, [0.72, HEAD_Y + 0.12, -0.28], [0, 0, 0.5]);
  part(g, ico(0.3, 1), C.brown, [-0.58, HEAD_Y - 0.28, -0.05], [0, 0, 0], [0.7, 1.5, 0.8]);
  part(g, ico(0.3, 1), C.brown, [0.58, HEAD_Y - 0.28, -0.05], [0, 0, 0], [0.7, 1.5, 0.8]);
  // the stall
  part(g, new THREE.BoxGeometry(3.0, 0.95, 0.9), C.brown, [0, 0.48, 1.05]);
  part(g, new THREE.BoxGeometry(3.15, 0.1, 1.05), C.cream, [0, 0.99, 1.05]);
  for (const x of [-1.4, 1.4]) {
    part(g, new THREE.CylinderGeometry(0.06, 0.06, 3.4, 6), C.goldDark, [x, 1.7, 1.45]);
    part(g, new THREE.CylinderGeometry(0.06, 0.06, 3.4, 6), C.goldDark, [x, 1.7, -0.5]);
  }
  for (let k = 0; k < 8; k++) {
    part(g, new THREE.BoxGeometry(0.4, 0.07, 2.2), k % 2 ? C.cream : C.red, [-1.4 + k * 0.4, 3.42 - 0.0, 0.5], [0.22, 0, 0]);
    part(g, new THREE.BoxGeometry(0.4, 0.05, 0.14), k % 2 ? C.cream : C.red, [-1.4 + k * 0.4, 3.32, 1.55], [0.22, 0, 0]);
  }
  part(g, new THREE.BoxGeometry(0.9, 0.3, 0.05), C.blue, [0, 0.55, 1.52]);
  coin(g, [0, 0.55, 1.56], 0.1);
  // goods on the counter
  const potion = (x, color, h = 0.3) => {
    part(g, new THREE.CylinderGeometry(0.15, 0.18, h, 7), color, [x, 1.04 + 0.05 + h / 2, 1.05], [0, 0, 0], [1, 1, 1], { emissive: color, emissiveIntensity: 0.45, transparent: true, opacity: 0.9 });
    part(g, new THREE.CylinderGeometry(0.05, 0.08, 0.1, 6), C.cream, [x, 1.09 + h + 0.05, 1.05]);
  };
  potion(-1.2, 0x7f93ff); potion(-0.85, C.red, 0.36); potion(0.9, 0x7f93ff, 0.26); potion(1.25, C.gold, 0.34);
  part(g, new THREE.CylinderGeometry(0.2, 0.2, 0.05, 10), C.gold, [-0.4, 1.07, 1.1], [0, 0, 0]);
  part(g, new THREE.CylinderGeometry(0.2, 0.2, 0.05, 10), C.gold, [-0.4, 1.12, 1.1]);
  part(g, new THREE.CylinderGeometry(0.2, 0.2, 0.05, 10), C.gold, [-0.4, 1.17, 1.1]);
  part(g, new THREE.CylinderGeometry(0.07, 0.07, 0.8, 6), C.cream, [0.35, 1.2, 1.1], [0, 0, Math.PI / 2]);
  part(g, ico(0.13, 1), C.red, [0.0, 1.17, 1.15]);
  addArm(g, 1, [0.6, 1.1, 0.85], C.cream);
  addArm(g, -1, [-0.6, 1.1, 0.85], C.cream);
  return g;
}

// ---- 4. The Tinker Merchant
function tinker() {
  const g = newFigure();
  addBody(g, { robe: C.gold, trim: C.cream, belt: C.brown });
  addFace(g, { brow: C.brownDark, browW: 0.2 });
  // curly hair and a blue headband with goggles
  for (let k = 0; k < 9; k++) {
    const a = (k / 9) * Math.PI * 2;
    part(g, ico(0.24, 1), C.brownDark, [Math.cos(a) * 0.55, HEAD_Y + 0.35 + Math.sin(a * 2) * 0.05, Math.sin(a) * 0.5 - 0.08]);
  }
  part(g, ico(0.5, 1), C.brownDark, [0, HEAD_Y + 0.45, -0.05], [0, 0, 0], [1.2, 0.8, 1]);
  part(g, new THREE.TorusGeometry(0.66, 0.07, 4, 12, Math.PI * 1.2), C.blue, [0, HEAD_Y + 0.3, 0.02], [0.45, 0, Math.PI * 0.4]);
  for (const s of [-1, 1]) {
    part(g, new THREE.TorusGeometry(0.15, 0.04, 4, 10), C.gold, [s * 0.2, HEAD_Y + 0.68, 0.34], [-0.5, 0, 0]);
    part(g, new THREE.CylinderGeometry(0.12, 0.12, 0.03, 10), 0x9fb4ff, [s * 0.2, HEAD_Y + 0.68, 0.34], [Math.PI / 2 - 0.5, 0, 0], [1, 1, 1], { transparent: true, opacity: 0.6 });
  }
  // brown apron with pockets and a tool belt
  part(g, new THREE.BoxGeometry(0.74, 1.15, 0.06), C.brown, [0, 0.98, 0.67], [-0.2, 0, 0]);
  for (const x of [-0.18, 0.18]) part(g, new THREE.BoxGeometry(0.26, 0.28, 0.05), C.brownDark, [x, 0.78, 0.71], [-0.2, 0, 0]);
  part(g, new THREE.BoxGeometry(0.06, 0.34, 0.04), C.cream, [-0.18, 1.0, 0.72], [-0.2, 0, 0.1]);
  part(g, ico(0.05, 0), C.red, [0.18, 0.96, 0.74]);
  coinBelt(g, 1.15);
  // a big wrench in the right hand
  limb(g, [0.95, 1.15, 0.45], [1.15, 2.1, 0.4], 0.06, 0.06, C.goldDark);
  part(g, new THREE.TorusGeometry(0.17, 0.06, 4, 8, Math.PI * 1.5), C.goldDark, [1.15, 2.25, 0.4], [0, 0, 0.8]);
  addArm(g, 1, [0.95, 1.15, 0.45], C.gold);
  addArm(g, -1, [-0.75, 1.15, 0.5], C.gold);
  // toolbox at her feet
  part(g, new THREE.BoxGeometry(0.7, 0.4, 0.4), C.red, [-1.2, 0.2, 0.5]);
  part(g, new THREE.BoxGeometry(0.72, 0.06, 0.42), C.goldDark, [-1.2, 0.42, 0.5]);
  part(g, new THREE.TorusGeometry(0.15, 0.03, 4, 8, Math.PI), C.goldDark, [-1.2, 0.46, 0.5], [0, 0, 0]);
  // a spinning gear and three orbiting coins
  const gear = new THREE.Group();
  gear.position.set(1.5, 2.9, 0.1);
  part(gear, new THREE.CylinderGeometry(0.32, 0.32, 0.12, 10), C.gold, [0, 0, 0], [Math.PI / 2, 0, 0]);
  for (let k = 0; k < 8; k++) {
    const a = (k / 8) * Math.PI * 2;
    part(gear, new THREE.BoxGeometry(0.14, 0.14, 0.12), C.gold, [Math.cos(a) * 0.38, Math.sin(a) * 0.38, 0], [0, 0, a]);
  }
  part(gear, new THREE.CylinderGeometry(0.1, 0.1, 0.14, 8), C.navy, [0, 0, 0], [Math.PI / 2, 0, 0]);
  g.add(gear);
  const orbit = [0, 1, 2].map(() => {
    const c = new THREE.Group();
    coin(c, [0, 0, 0], 0.11);
    g.add(c);
    return c;
  });
  g.userData.anim.push((t) => {
    gear.rotation.z = t * 0.9;
    orbit.forEach((c, k) => {
      const a = t * 1.1 + (k * Math.PI * 2) / 3;
      c.position.set(1.5 + Math.cos(a) * 0.75, 2.9 + Math.sin(a) * 0.5, 0.1 + Math.sin(a) * 0.4);
      c.rotation.y = a;
    });
  });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Cart Merchant',
    text: 'Cream dress, blue apron and a belt of gold coins; brown hair in two buns with red ribbons. She pulls a wooden cart full of crates, sacks and apples, with a blue banner showing the Cipher Wheel. A travelling shop that can follow the Coder from camp to camp.',
    build: cartMerchant,
  },
  {
    name: 'The Traveller Trader',
    text: 'Navy coat, red scarf, goggles on her forehead and a short bob. A huge backpack carries a rolled map, a lantern, a pot and a coin pouch. Adventurous and quick; the shop is her backpack, which is cheap to build.',
    build: traveller,
  },
  {
    name: 'The Stall Keeper',
    text: 'A blue headscarf with a gold edge and two brown braids. She stands behind a market stall with a red and cream awning, potions, a stack of coins and a scroll. The clearest "shop" picture and a ready place for the shop screen.',
    build: stallKeeper,
  },
  {
    name: 'The Tinker Merchant',
    text: 'Curly dark hair, a blue headband with goggles, a gold shirt and a brown apron with pockets. She holds a big wrench, a red toolbox sits at her feet, and a gear and three gold coins float around her. Best for selling power-ups and gadgets.',
    build: tinker,
  },
];
