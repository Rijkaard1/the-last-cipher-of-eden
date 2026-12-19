// Rook: the Coder's rival, the face of Duel mode. Four low-poly design options.
// He is the Coder's mirror: where the Coder wears gold, Rook wears red and charcoal, with a chess-rook emblem.
// Proud and competitive at first, a friend at the end. Same size and chibi proportions as the Coder.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';
import { HEAD_Y, HEAD_R, fp, addFace, addHoodie, addArm } from './human.js';

export { marker };

export const META = {
  title: 'Rook, the rival: design options (low-poly 3D)',
  heading: 'Rook',
  intro: 'The Coder\'s rival and the opponent in Duel mode. Proud and competitive at first, a friend at the end. He mirrors the Coder: red and charcoal instead of gold, and a chess rook as his emblem. Drag a figure to turn it. Same size as the Coder. Chosen on 18 December 2026: design 3, The Hacker Rival.',
  chosen: 3,
  camera: { dist: 9.8, targetY: 1.85 },
  foot: 'Chosen: design 3, The Hacker Rival.',
};

const CHAR = 0x3a3f55;
const CHAR_DARK = 0x262a3d;
const RED_DARK = 0xb83a4b;

function canvasTex(w, h, draw, transparent = false) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// The chess rook: a tower with a crenellated top. Drawn on a chest decal.
function rookDecal(color = '#e8e2cf', size = 0.5) {
  const tex = canvasTex(128, 128, (c, w, h) => {
    c.fillStyle = color;
    c.beginPath();
    c.moveTo(30, 108); c.lineTo(98, 108); c.lineTo(98, 92); c.lineTo(88, 92); c.lineTo(84, 52); c.lineTo(94, 46);
    c.lineTo(94, 22); c.lineTo(80, 22); c.lineTo(80, 34); c.lineTo(70, 34); c.lineTo(70, 22); c.lineTo(58, 22);
    c.lineTo(58, 34); c.lineTo(48, 34); c.lineTo(48, 22); c.lineTo(34, 22); c.lineTo(34, 46); c.lineTo(44, 52);
    c.lineTo(40, 92); c.lineTo(30, 92); c.closePath(); c.fill();
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 1 }));
  return m;
}

function spikyHair(g, color, n = 7, tall = 0.5) {
  part(g, new THREE.SphereGeometry(0.69, 8, 6, 0, Math.PI * 2, 0, Math.PI * 0.36), color, [0, HEAD_Y + 0.02, -0.02], [0, 0, 0], [1.05, 1.02, 1.03]);
  for (let k = 0; k < n; k++) {
    const a = ((k - (n - 1) / 2) / n) * Math.PI * 1.3;
    part(g, new THREE.ConeGeometry(0.14, tall, 4), color, [Math.sin(a) * 0.48, HEAD_Y + 0.6, Math.cos(a) * 0.3 - 0.05], [0.25, 0, -Math.sin(a) * 0.9]);
  }
  for (const s of [-1, 1]) part(g, ico(0.2, 1), color, [s * 0.58, HEAD_Y + 0.15, -0.1], [0, 0, 0], [0.7, 1.3, 1]);
}

function headphones(g, color = CHAR_DARK, accent = C.red, onHead = false) {
  if (onHead) {
    part(g, new THREE.TorusGeometry(0.72, 0.045, 4, 14, Math.PI), color, [0, HEAD_Y + 0.05, 0], [0, 0, 0]);
    for (const s of [-1, 1]) {
      part(g, new THREE.CylinderGeometry(0.2, 0.2, 0.14, 10), color, [s * 0.7, HEAD_Y + 0.05, 0], [0, 0, Math.PI / 2]);
      part(g, new THREE.CylinderGeometry(0.12, 0.12, 0.16, 10), accent, [s * 0.7, HEAD_Y + 0.05, 0], [0, 0, Math.PI / 2]);
    }
  } else {
    part(g, new THREE.TorusGeometry(0.55, 0.05, 4, 12), color, [0, 1.98, 0], [Math.PI / 2, 0, 0], [1, 0.95, 1]);
    for (const s of [-1, 1]) {
      part(g, new THREE.CylinderGeometry(0.18, 0.18, 0.12, 10), color, [s * 0.5, 1.9, 0.3], [Math.PI / 2, 0, 0.5 * s]);
      part(g, new THREE.CylinderGeometry(0.1, 0.1, 0.14, 10), accent, [s * 0.5, 1.9, 0.3], [Math.PI / 2, 0, 0.5 * s]);
    }
  }
}

function laptop(g, pos, rotY = 0) {
  const l = new THREE.Group();
  l.position.set(...pos);
  l.rotation.y = rotY;
  part(l, new THREE.BoxGeometry(0.8, 0.06, 0.55), CHAR, [0, 0, 0]);
  part(l, new THREE.BoxGeometry(0.16, 0.01, 0.12), C.red, [0, 0.04, 0], [0, 0, 0], [1, 1, 1], { emissive: C.red, emissiveIntensity: 0.8 });
  g.add(l);
  return l;
}

// ---- 1. The Red Hoodie Rival: the Coder's mirror
function redHoodie() {
  const g = newFigure();
  addHoodie(g, { top: C.red, trim: CHAR_DARK, pants: CHAR, shoe: C.white, hem: RED_DARK });
  addFace(g, { brow: CHAR_DARK, browW: 0.24 });
  spikyHair(g, CHAR_DARK, 7, 0.55);
  part(g, new THREE.ConeGeometry(0.1, 0.4, 4), C.red, [0.1, HEAD_Y + 0.72, 0.0], [0.3, 0, -0.5]);
  headphones(g);
  const e = rookDecal();
  e.position.set(0, 1.5, 0.585);
  e.rotation.x = -0.05;
  g.add(e);
  addArm(g, -1, [-0.72, 1.12, 0.3], C.red);
  addArm(g, 1, [0.92, 1.15, 0.3], C.red);
  laptop(g, [0.78, 1.0, 0.1], -0.4);
  // a raised eyebrow and a smirk
  const b = fp(0.36, 0.5);
  part(g, new THREE.BoxGeometry(0.26, 0.07, 0.07), CHAR_DARK, [b[0], b[1] + 0.02, b[2] + 0.01], [0, 0, -0.35]);
  return g;
}

// ---- 2. The Cap Rival: backwards cap, sunglasses, and he points straight at you
function capRival() {
  const g = newFigure();
  addHoodie(g, { top: CHAR, trim: C.red, pants: CHAR_DARK, shoe: C.red, hem: C.red });
  addFace(g, { brow: CHAR_DARK, browW: 0.24 });
  // jacket stripes and the rook emblem
  for (const s of [-1, 1]) part(g, new THREE.BoxGeometry(0.06, 1.05, 0.04), C.red, [s * 0.3, 1.45, 0.55], [-0.08, 0, s * 0.05]);
  const e = rookDecal('#d1495b', 0.4);
  e.position.set(0.0, 1.55, 0.585);
  g.add(e);
  // cap worn backwards
  part(g, new THREE.SphereGeometry(0.7, 8, 6, 0, Math.PI * 2, 0, Math.PI * 0.42), C.red, [0, HEAD_Y + 0.05, -0.02], [0, 0, 0], [1.06, 1.04, 1.04]);
  part(g, new THREE.BoxGeometry(0.7, 0.05, 0.5), RED_DARK, [0, HEAD_Y + 0.24, -0.75], [0.15, 0, 0]);
  part(g, ico(0.06, 0), C.cream, [0, HEAD_Y + 0.72, -0.02]);
  part(g, new THREE.BoxGeometry(0.3, 0.1, 0.02), C.cream, [0, HEAD_Y + 0.36, 0.7], [-0.3, 0, 0]);
  // sunglasses pushed up on the front of the cap
  for (const s of [-1, 1]) part(g, new THREE.BoxGeometry(0.32, 0.18, 0.04), C.ink, [s * 0.2, HEAD_Y + 0.5, 0.64], [-0.45, 0, 0]);
  part(g, new THREE.BoxGeometry(0.12, 0.04, 0.04), C.ink, [0, HEAD_Y + 0.52, 0.65], [-0.45, 0, 0]);
  // right arm points forward ("I will beat you"), left hand in the pocket
  limb(g, [0.52, 1.78, 0], [0.95, 1.95, 0.85], 0.17, 0.12, CHAR);
  part(g, ico(0.13, 1), C.skin, [0.95, 1.95, 0.85]);
  part(g, new THREE.CylinderGeometry(0.04, 0.04, 0.3, 5), C.skin, [0.95, 1.95, 1.05], [Math.PI / 2, 0, 0]);
  limb(g, [-0.52, 1.78, 0], [-0.7, 1.2, 0.3], 0.17, 0.12, CHAR);
  part(g, ico(0.12, 1), C.skin, [-0.55, 1.05, 0.5]);
  g.userData.anim.push((t) => { g.rotation.y = Math.sin(t * 0.8) * 0.04; });
  return g;
}

// ---- 3. The Hacker Rival: hood up, red visor, a floating screen
function hackerRival() {
  const g = newFigure();
  addHoodie(g, { top: CHAR_DARK, trim: C.red, pants: CHAR_DARK, shoe: C.red, hem: C.red });
  addFace(g, { brow: CHAR_DARK, browW: 0.24, smile: false });
  part(g, new THREE.SphereGeometry(0.82, 8, 6, Math.PI / 2 + 0.85, Math.PI * 2 - 1.7, 0, Math.PI * 0.82), CHAR_DARK, [0, HEAD_Y + 0.04, -0.1], [0, 0, 0], [1, 1, 1], { side: THREE.DoubleSide });
  part(g, new THREE.TorusGeometry(0.66, 0.1, 4, 10, Math.PI * 1.15), CHAR_DARK, [0, HEAD_Y + 0.35, 0.1], [0.2, 0, Math.PI * 0.42]);
  // glowing red visor over the eyes, and a small smirk
  part(g, new THREE.BoxGeometry(1.06, 0.2, 0.08), C.red, [0, HEAD_Y + 0.05, 0.6], [0, 0, 0], [1, 1, 1], { emissive: C.red, emissiveIntensity: 0.8, transparent: true, opacity: 0.75 });
  part(g, new THREE.TorusGeometry(0.09, 0.02, 4, 8, Math.PI), C.ink, [0.14, HEAD_Y - 0.28, 0.58], [0, 0, Math.PI + 0.3]);
  const e = rookDecal('#d1495b', 0.42);
  e.position.set(0, 1.5, 0.585);
  g.add(e);
  addArm(g, 1, [0.8, 1.25, 0.55], CHAR_DARK);
  addArm(g, -1, [-0.8, 1.25, 0.55], CHAR_DARK);
  for (const s of [-1, 1]) part(g, ico(0.15, 1), C.red, [s * 0.8, 1.25, 0.55]);
  // floating screen
  const tex = canvasTex(256, 160, (c, w, h) => {
    c.fillStyle = 'rgba(20,24,43,0.85)'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#d1495b'; c.lineWidth = 6; c.strokeRect(3, 3, w - 6, h - 6);
    c.font = 'bold 22px Consolas, monospace'; c.fillStyle = '#ff6a7a';
    ['while (rival) {', '  win();', '  learn();', '}'].forEach((t, k) => c.fillText(t, 18, 40 + k * 32));
  });
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.94), new THREE.MeshBasicMaterial({ map: tex, transparent: true, side: THREE.DoubleSide }));
  screen.position.set(-1.3, 2.1, 0.9);
  screen.rotation.y = 0.5;
  g.add(screen);
  g.userData.anim.push((t) => { screen.position.y = 2.1 + Math.sin(t * 1.5) * 0.06; });
  return g;
}

// ---- 4. The Champion Rival: silver spiky hair, red scarf, a trophy held high
function champion() {
  const g = newFigure();
  addHoodie(g, { top: CHAR, trim: C.gold, pants: CHAR_DARK, shoe: C.white, hem: C.gold });
  addFace(g, { brow: C.cream, browW: 0.24 });
  spikyHair(g, 0xcfd2de, 9, 0.7);
  for (const s of [-1, 1]) {
    part(g, ico(0.3, 1), C.gold, [s * 0.66, 1.98, 0.0], [0, 0, 0], [1, 0.65, 1]);
  }
  // long red scarf that waves behind him
  part(g, new THREE.TorusGeometry(0.52, 0.14, 4, 10), C.red, [0, 1.95, 0.0], [Math.PI / 2, 0, 0]);
  const tail = new THREE.Group();
  tail.position.set(-0.1, 1.9, -0.45);
  part(tail, new THREE.BoxGeometry(0.28, 1.1, 0.05), C.red, [0, -0.5, 0]);
  part(tail, new THREE.BoxGeometry(0.28, 0.1, 0.06), C.cream, [0, -0.95, 0.0]);
  g.add(tail);
  const front = part(g, new THREE.BoxGeometry(0.24, 0.8, 0.05), C.red, [0.28, 1.55, 0.52], [-0.12, 0, 0.1]);
  // the "1" medal
  const medal = canvasTex(64, 64, (c, w, h) => {
    c.fillStyle = '#c9a24b'; c.beginPath(); c.arc(32, 32, 30, 0, 7); c.fill();
    c.fillStyle = '#14182b'; c.font = 'bold 40px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('1', 32, 35);
  });
  const m = new THREE.Mesh(new THREE.CircleGeometry(0.17, 14), new THREE.MeshStandardMaterial({ map: medal }));
  m.position.set(-0.2, 1.4, 0.58);
  g.add(m);
  // trophy held high in the right hand
  limb(g, [0.52, 1.8, 0], [0.85, 2.85, 0.3], 0.16, 0.12, CHAR);
  part(g, ico(0.13, 1), C.skin, [0.85, 2.88, 0.3]);
  const cup = new THREE.Group();
  cup.position.set(0.85, 3.2, 0.3);
  part(cup, new THREE.CylinderGeometry(0.3, 0.14, 0.42, 8), C.gold, [0, 0.12, 0]);
  part(cup, new THREE.CylinderGeometry(0.05, 0.05, 0.2, 6), C.goldDark, [0, -0.2, 0]);
  part(cup, new THREE.CylinderGeometry(0.2, 0.22, 0.08, 8), C.goldDark, [0, -0.33, 0]);
  for (const s of [-1, 1]) part(cup, new THREE.TorusGeometry(0.13, 0.03, 4, 8, Math.PI), C.gold, [s * 0.32, 0.12, 0], [0, 0, s * -Math.PI / 2]);
  part(cup, ico(0.08, 1), C.red, [0, 0.12, 0.28], [0, 0, 0], [1, 1, 0.5], { emissive: C.red, emissiveIntensity: 0.6 });
  g.add(cup);
  addArm(g, -1, [-0.75, 1.15, 0.35], CHAR);
  g.userData.anim.push((t) => {
    tail.rotation.x = Math.sin(t * 2.2) * 0.12;
    tail.rotation.z = Math.sin(t * 1.7) * 0.1;
    cup.rotation.y = t * 1.2;
  });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Red Hoodie Rival',
    text: 'The Coder\'s mirror: a red hoodie with a white chess-rook emblem, dark spiky hair with a red streak, headphones round his neck and a laptop under his arm. One eyebrow is raised in a smirk. Recognisably the same kind of student, in the opposite colours.',
    build: redHoodie,
  },
  {
    name: 'The Cap Rival',
    text: 'A red cap worn backwards with sunglasses pushed up on it, a charcoal jacket with red stripes and a rook emblem. One hand is in his pocket and the other points straight at the player. Confident and cheeky; the pose is the "I challenge you" of Duel mode.',
    build: capRival,
  },
  {
    name: 'The Hacker Rival',
    text: 'Hood up, with a glowing red visor across his eyes and a red rook emblem. A holographic screen with code floats beside him. Mysterious and a little threatening at first, which makes his turn into a friend stronger.',
    build: hackerRival,
  },
  {
    name: 'The Champion Rival',
    text: 'Silver spiky hair, a long red scarf that waves behind him, gold shoulder plates and a "1" medal. He holds a gold trophy high above his head. The proudest and most colourful, a rival who always wants to be first.',
    build: champion,
  },
];
