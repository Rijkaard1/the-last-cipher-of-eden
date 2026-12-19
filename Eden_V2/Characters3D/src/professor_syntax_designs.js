// Professor Syntax: the teacher who hosts Practice mode and Class Mode. Four low-poly design options.
// "Syntax" is the grammar of code: the small marks and rules that must be exactly right.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';
import { HEAD_Y, HEAD_R, fp, addFace, addBody, addArm } from './human.js';

export { marker };

export const META = {
  title: 'Professor Syntax: design options (low-poly 3D)',
  heading: 'Professor Syntax',
  intro: 'The patient teacher who hosts Practice mode and Class Mode, and explains every answer. "Syntax" is the grammar of code: the small marks that must be exactly right. Drag a figure to turn it. Same size and palette as the Coder. Chosen on 18 December 2026: design 4, The Wizard Teacher.',
  chosen: 4,
  camera: { dist: 11, targetY: 1.9 },
  floor: 2.7,
  foot: 'Chosen: design 4, The Wizard Teacher.',
};

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function glasses(g, { r = 0.19, color = C.gold, big = false } = {}) {
  const rr = big ? 0.24 : r;
  for (const s of [-1, 1]) {
    part(g, new THREE.TorusGeometry(rr, 0.035, 4, 12), color, [s * 0.24, HEAD_Y + 0.04, 0.66]);
    part(g, new THREE.CylinderGeometry(rr * 0.95, rr * 0.95, 0.02, 12), 0x9fb4ff, [s * 0.24, HEAD_Y + 0.04, 0.66], [Math.PI / 2, 0, 0], [1, 1, 1], { transparent: true, opacity: 0.3 });
    part(g, new THREE.BoxGeometry(0.05, 0.04, 0.5), color, [s * 0.5, HEAD_Y + 0.05, 0.4], [0, s * 0.2, 0]);
  }
  part(g, new THREE.BoxGeometry(0.1, 0.035, 0.035), color, [0, HEAD_Y + 0.07, 0.67]);
}

// Small floating punctuation marks that circle the figure: the "syntax" itself.
function marks(g, symbols, { radius = 1.6, y = 2.3, color = '#ffd36b', size = 0.42, speed = 0.7 } = {}) {
  const sprites = symbols.map((ch) => {
    const tex = canvasTex(96, 96, (c) => {
      c.fillStyle = color; c.font = 'bold 80px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.shadowColor = color; c.shadowBlur = 14;
      c.fillText(ch, 48, 52);
    });
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
    s.scale.set(size, size, 1);
    g.add(s);
    return s;
  });
  g.userData.anim.push((t) => {
    sprites.forEach((s, k) => {
      const a = t * speed + (k * Math.PI * 2) / sprites.length;
      s.position.set(Math.cos(a) * radius, y + Math.sin(t * 1.3 + k * 1.1) * 0.15, Math.sin(a) * radius * 0.8);
    });
  });
}

// ---- 1. The Lecturer: blazer, bow tie, pointer and a blackboard that says Hello World
function lecturer() {
  const g = newFigure();
  addBody(g, { robe: 0x232a4a, trim: C.gold, belt: C.goldDark });
  addFace(g, { brow: C.hair, browW: 0.28 });
  glasses(g);
  // messy grey hair, moustache, bow tie, shirt front
  part(g, new THREE.SphereGeometry(0.69, 8, 6, 0, Math.PI * 2, 0, Math.PI * 0.34), C.hair, [0, HEAD_Y + 0.03, -0.02], [0, 0, 0], [1.05, 1.02, 1.03]);
  for (const s of [-1, 1]) {
    part(g, ico(0.22, 1), C.hair, [s * 0.6, HEAD_Y + 0.12, -0.05], [0, 0, 0], [0.8, 1.2, 1]);
    part(g, ico(0.16, 1), C.hair, [s * 0.28, HEAD_Y + 0.62, 0.1]);
    part(g, new THREE.ConeGeometry(0.1, 0.3, 4), C.hair, [s * 0.08, HEAD_Y + 0.66, 0.0], [0.2, 0, -s * 0.4]);
    part(g, new THREE.ConeGeometry(0.08, 0.3, 5), C.hair, [s * 0.15, HEAD_Y - 0.24, 0.62], [0, 0, -s * (Math.PI / 2 + 0.3)]);
  }
  part(g, new THREE.ConeGeometry(0.34, 0.9, 4), C.cream, [0, 1.5, 0.47], [Math.PI, Math.PI / 4, 0], [1, 1, 0.3]);
  part(g, ico(0.07, 1), C.red, [0, 1.93, 0.55]);
  for (const s of [-1, 1]) part(g, new THREE.ConeGeometry(0.11, 0.22, 3), C.red, [s * 0.14, 1.93, 0.55], [0, 0, -s * Math.PI / 2]);
  for (const s of [-1, 1]) part(g, ico(0.05, 0), C.gold, [s * 0.1, 1.4 - s * 0.1, 0.6]);
  addArm(g, 1, [0.9, 1.25, 0.4], 0x232a4a);
  part(g, new THREE.BoxGeometry(0.15, 0.2, 0.05), C.brown, [0.76, 1.55, 0.18], [0, 0, 0.5]);
  limb(g, [0.9, 1.25, 0.4], [1.25, 2.9, 0.7], 0.035, 0.03, C.goldDark);
  part(g, new THREE.ConeGeometry(0.06, 0.2, 5), C.red, [1.27, 3.0, 0.72], [0, 0, -0.2]);
  addArm(g, -1, [-0.7, 1.25, 0.5], 0x232a4a);
  part(g, new THREE.BoxGeometry(0.55, 0.12, 0.42), C.cream, [-0.7, 1.17, 0.55], [0.2, 0.2, 0.1]);
  part(g, new THREE.BoxGeometry(0.58, 0.04, 0.45), C.gold, [-0.7, 1.1, 0.55], [0.2, 0.2, 0.1]);
  // blackboard on an easel
  const board = canvasTex(256, 176, (c, w, h) => {
    c.fillStyle = '#1f3a32'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#8a6a3c'; c.lineWidth = 10; c.strokeRect(5, 5, w - 10, h - 10);
    c.fillStyle = '#f4f1e6'; c.font = 'bold 26px Consolas, monospace';
    c.fillText('print("Hello,', 20, 62);
    c.fillText('   World");', 20, 100);
    c.fillStyle = '#ffd36b'; c.font = 'bold 22px Consolas, monospace'; c.fillText('rules first!', 20, 144);
  });
  const e = new THREE.Group();
  e.position.set(-1.75, 0, -0.5);
  e.rotation.y = 0.4;
  part(e, new THREE.BoxGeometry(1.6, 1.1, 0.07), C.brown, [0, 1.7, 0]);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(1.45, 0.98), new THREE.MeshStandardMaterial({ map: board, roughness: 1 }));
  face.position.set(0, 1.7, 0.045);
  e.add(face);
  for (const x of [-0.55, 0.55]) part(e, new THREE.CylinderGeometry(0.04, 0.04, 1.7, 5), C.brownDark, [x, 0.85, -0.1], [0, 0, x * 0.1]);
  g.add(e);
  return g;
}

// ---- 2. The Scholar in a Gown: doctor's gown, a tablet that projects a class
function scholar() {
  const g = newFigure();
  addBody(g, { robe: C.blue, trim: C.gold, belt: C.gold });
  addFace(g, { brow: C.brownDark, browW: 0.22 });
  glasses(g, { color: C.gold });
  // brown hair in a bun with a pencil through it, glasses chain
  part(g, new THREE.SphereGeometry(0.69, 8, 6, 0, Math.PI * 2, 0, Math.PI * 0.34), C.brown, [0, HEAD_Y + 0.03, -0.02], [0, 0, 0], [1.05, 1.02, 1.03]);
  part(g, new THREE.SphereGeometry(0.72, 8, 6, Math.PI / 2 + 1.4, Math.PI * 2 - 2.8, 0, Math.PI * 0.75), C.brown, [0, HEAD_Y + 0.02, -0.08], [0, 0, 0], [1.04, 1, 1], { side: THREE.DoubleSide });
  part(g, ico(0.3, 1), C.brown, [0, HEAD_Y + 0.62, -0.3]);
  limb(g, [-0.4, HEAD_Y + 0.5, -0.45], [0.45, HEAD_Y + 0.8, -0.25], 0.025, 0.025, C.gold, 4);
  part(g, new THREE.ConeGeometry(0.03, 0.1, 4), C.red, [0.47, HEAD_Y + 0.82, -0.24], [0, 0, -1.2]);
  part(g, ico(0.16, 1), C.brown, [-0.55, HEAD_Y + 0.3, 0.2], [0, 0, 0], [0.8, 1, 0.8]);
  // doctor's gown: gold stripes on the sleeves, a red hood panel on the back
  part(g, new THREE.BoxGeometry(0.9, 1.4, 0.05), C.red, [0, 1.35, -0.62], [0.12, 0, 0]);
  part(g, new THREE.BoxGeometry(0.92, 0.1, 0.07), C.gold, [0, 2.0, -0.6], [0.12, 0, 0]);
  for (const s of [-1, 1]) part(g, new THREE.BoxGeometry(0.1, 1.2, 0.04), C.gold, [s * 0.3, 1.3, 0.6], [-0.14, 0, s * 0.05]);
  part(g, ico(0.08, 1), C.red, [0, 1.95, 0.55]);
  addArm(g, 1, [0.85, 1.2, 0.5], C.blue);
  addArm(g, -1, [-0.85, 1.2, 0.5], C.blue);
  for (const s of [-1, 1]) {
    part(g, new THREE.TorusGeometry(0.14, 0.04, 4, 8), C.gold, [s * 0.85, 1.2, 0.5], [Math.PI / 2, 0, 0]);
  }
  // a tablet and a projected class
  const tablet = new THREE.Group();
  tablet.position.set(0, 1.0, 0.85);
  tablet.rotation.x = -0.5;
  part(tablet, new THREE.BoxGeometry(0.95, 0.07, 0.65), C.navy);
  part(tablet, new THREE.BoxGeometry(0.85, 0.02, 0.55), 0x7f93ff, [0, 0.045, 0], [0, 0, 0], [1, 1, 1], { emissive: 0x7f93ff, emissiveIntensity: 0.8 });
  g.add(tablet);
  const holo = canvasTex(256, 200, (c, w, h) => {
    c.fillStyle = 'rgba(20,24,43,0.8)'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#7f93ff'; c.lineWidth = 5; c.strokeRect(3, 3, w - 6, h - 6);
    c.font = 'bold 22px Consolas, monospace';
    [['class Student {', '#ffd36b'], ['  name;', '#e8e2cf'], ['  study() { }', '#e8e2cf'], ['}', '#ffd36b'], ['Practice mode', '#7f93ff']].forEach(([t, col], k) => { c.fillStyle = col; c.fillText(t, 18, 40 + k * 34); });
  });
  const panel = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.25), new THREE.MeshBasicMaterial({ map: holo, transparent: true, side: THREE.DoubleSide }));
  panel.position.set(1.5, 2.3, 0.5);
  panel.rotation.y = -0.45;
  g.add(panel);
  g.userData.anim.push((t) => { panel.position.y = 2.3 + Math.sin(t * 1.4) * 0.07; });
  return g;
}

// ---- 3. The Chalkboard Professor: wild white hair, a lab coat full of pens, a big board
function chalkboard() {
  const g = newFigure();
  addBody(g, { robe: C.white, trim: C.cream, belt: C.hair });
  addFace(g, { brow: C.white, browW: 0.32 });
  glasses(g, { big: true, color: C.navy });
  // wild hair
  for (let k = 0; k < 11; k++) {
    const a = (k / 11) * Math.PI * 2;
    part(g, new THREE.ConeGeometry(0.17, 0.55, 4), C.white, [Math.cos(a) * 0.62, HEAD_Y + 0.15 + Math.sin(a * 3) * 0.1 + (Math.sin(a) > 0 ? 0.25 : 0), Math.sin(a) * 0.45 - 0.05], [Math.sin(a) * 0.5, 0, -Math.cos(a) * 1.3]);
  }
  part(g, new THREE.SphereGeometry(0.69, 8, 6, 0, Math.PI * 2, 0, Math.PI * 0.36), C.white, [0, HEAD_Y + 0.03, -0.02], [0, 0, 0], [1.05, 1.02, 1.03]);
  for (const s of [-1, 1]) part(g, new THREE.ConeGeometry(0.12, 0.6, 5), C.white, [s * 0.24, HEAD_Y - 0.28, 0.6], [0, 0, -s * (Math.PI / 2 + 0.45)]);
  // coat pockets and pens
  for (const s of [-1, 1]) {
    part(g, new THREE.BoxGeometry(0.3, 0.3, 0.05), C.cream, [s * 0.3, 0.9, 0.7], [-0.2, 0, 0]);
  }
  [[-0.3, C.red], [-0.22, 0x7f93ff], [0.3, C.gold]].forEach(([x, col], k) => part(g, new THREE.CylinderGeometry(0.025, 0.025, 0.28, 5), col, [x, 1.1 + (k % 2) * 0.02, 0.7], [-0.2, 0, 0]));
  part(g, new THREE.BoxGeometry(0.2, 0.24, 0.04), C.cream, [0.0, 1.5, 0.62], [-0.1, 0, 0]);
  // chalk in the raised right hand
  limb(g, [0.52, 1.78, 0], [0.95, 2.4, 0.35], 0.17, 0.12, C.white);
  part(g, ico(0.12, 1), C.skin, [0.95, 2.42, 0.35]);
  part(g, new THREE.CylinderGeometry(0.035, 0.035, 0.22, 5), C.cream, [1.0, 2.5, 0.4], [0.3, 0, 0.5]);
  addArm(g, -1, [-0.75, 1.15, 0.4], C.white);
  // the big board behind him
  const board = canvasTex(384, 256, (c, w, h) => {
    c.fillStyle = '#1f3a32'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#8a6a3c'; c.lineWidth = 12; c.strokeRect(6, 6, w - 12, h - 12);
    c.fillStyle = '#ffd36b'; c.font = 'bold 34px Consolas, monospace'; c.fillText('Syntax', 28, 56);
    c.fillStyle = '#f4f1e6'; c.font = 'bold 30px Consolas, monospace'; c.fillText('print("Hi"', 28, 130);
    c.strokeStyle = '#ff6a7a'; c.lineWidth = 5; c.beginPath(); c.arc(266, 120, 22, 0, 7); c.stroke();
    c.fillStyle = '#ff6a7a'; c.fillText('?', 252, 132);
    c.beginPath(); c.moveTo(150, 190); c.lineTo(250, 150); c.lineTo(236, 170); c.moveTo(250, 150); c.lineTo(236, 138); c.stroke();
    c.fillStyle = '#ff6a7a'; c.font = 'bold 22px Consolas, monospace'; c.fillText('one ) is missing', 28, 215);
  });
  part(g, new THREE.BoxGeometry(3.4, 2.3, 0.1), C.brown, [0, 2.0, -1.5]);
  const face = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 2.1), new THREE.MeshStandardMaterial({ map: board, roughness: 1 }));
  face.position.set(0, 2.0, -1.44);
  g.add(face);
  const dust = [0, 1, 2, 3, 4, 5].map(() => part(g, ico(0.03, 0), C.white, [0, 0, 0], [0, 0, 0], [1, 1, 1], { transparent: true, opacity: 0.8 }));
  g.userData.anim.push((t) => {
    dust.forEach((d, k) => { const f = (t * 0.6 + k / 6) % 1; d.position.set(1.0 + Math.sin(k * 2) * 0.1, 2.4 - f * 1.2, 0.4); d.material.opacity = 0.8 * (1 - f); });
  });
  return g;
}

// ---- 4. The Wizard Teacher: starry hat, cape and a wand; punctuation marks circle him
function wizard() {
  const g = newFigure();
  addBody(g, { robe: C.blue, trim: C.gold, belt: C.gold });
  addFace(g, { brow: C.hair, browW: 0.26 });
  glasses(g, { color: C.gold });
  // pointed hat with a band and glowing gold stars
  part(g, new THREE.CylinderGeometry(0.95, 0.95, 0.06, 12), C.navy, [0, HEAD_Y + 0.5, 0.0], [0.08, 0, 0]);
  part(g, new THREE.CylinderGeometry(0.55, 0.62, 0.35, 10), C.navy, [0, HEAD_Y + 0.7, 0.0]);
  const cone = part(g, new THREE.ConeGeometry(0.55, 1.3, 10), C.navy, [0, HEAD_Y + 1.5, 0.0], [0.12, 0, 0.08]);
  part(g, new THREE.CylinderGeometry(0.625, 0.64, 0.12, 10), C.gold, [0, HEAD_Y + 0.62, 0.0]);
  for (const [x, y, z] of [[0.3, HEAD_Y + 1.0, 0.3], [-0.2, HEAD_Y + 1.35, 0.28], [0.1, HEAD_Y + 1.7, 0.1]]) {
    part(g, ico(0.07, 1), C.gold, [x, y, z], [0, 0, 0], [1, 1, 1], { emissive: C.gold, emissiveIntensity: 1 });
  }
  part(g, ico(0.09, 1), C.red, [0.22, HEAD_Y + 0.63, 0.6]);
  // grey moustache and a short goatee
  for (const s of [-1, 1]) part(g, new THREE.ConeGeometry(0.08, 0.34, 5), C.hair, [s * 0.15, HEAD_Y - 0.26, 0.62], [0, 0, -s * (Math.PI / 2 + 0.35)]);
  part(g, new THREE.ConeGeometry(0.15, 0.4, 5), C.hair, [0, HEAD_Y - 0.55, 0.45], [Math.PI, 0, 0], [1, 1, 0.7]);
  for (const s of [-1, 1]) part(g, ico(0.22, 1), C.hair, [s * 0.62, HEAD_Y - 0.1, -0.05], [0, 0, 0], [0.7, 1.3, 1]);
  // starry cape and clasp
  part(g, new THREE.BoxGeometry(1.5, 1.7, 0.05), C.navy, [0, 1.2, -0.6], [0.1, 0, 0]);
  for (const [x, y] of [[-0.4, 1.7], [0.3, 1.2], [-0.1, 0.8], [0.5, 1.8], [-0.5, 1.0]]) part(g, ico(0.045, 0), C.gold, [x, y, -0.56], [0, 0, 0], [1, 1, 1], { emissive: C.gold, emissiveIntensity: 0.8 });
  part(g, ico(0.12, 1), C.gold, [0, 1.95, 0.5]);
  part(g, ico(0.07, 1), C.red, [0, 1.95, 0.6]);
  // a wand with a glowing semicolon, and a floating open book
  addArm(g, 1, [0.95, 1.4, 0.5], C.blue);
  limb(g, [0.95, 1.4, 0.5], [1.25, 2.5, 0.6], 0.04, 0.035, C.goldDark);
  part(g, ico(0.1, 1), C.gold, [1.27, 2.58, 0.6], [0, 0, 0], [1, 1, 1], { emissive: C.gold, emissiveIntensity: 1 });
  addArm(g, -1, [-0.85, 1.2, 0.45], C.blue);
  const book = new THREE.Group();
  book.position.set(-1.2, 1.9, 0.5);
  for (const s of [-1, 1]) {
    part(book, new THREE.BoxGeometry(0.55, 0.7, 0.04), C.cream, [s * 0.27, 0, 0], [0, -s * 0.5, 0]);
    part(book, new THREE.BoxGeometry(0.58, 0.74, 0.03), C.gold, [s * 0.28, 0, -0.03], [0, -s * 0.5, 0]);
  }
  part(book, ico(0.08, 1), C.gold, [0, 0.25, 0.05], [0, 0, 0], [1, 1, 1], { emissive: C.gold, emissiveIntensity: 1 });
  g.add(book);
  g.userData.anim.push((t) => { book.position.y = 1.9 + Math.sin(t * 1.5) * 0.1; book.rotation.y = 0.4 + Math.sin(t * 0.8) * 0.1; });
  marks(g, [';', '{', '}', '(', ')', '"'], { radius: 1.9, y: 2.2, size: 0.4 });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Lecturer',
    text: 'A grey-haired teacher in a navy blazer with a red bow tie, round glasses and elbow patches. He holds a pointer and a book, with a small blackboard on an easel beside him that says print("Hello, World"). Familiar and friendly, the classic school teacher.',
    build: lecturer,
  },
  {
    name: 'The Scholar in a Gown',
    text: 'A professor in a blue doctor\'s gown with gold sleeve stripes and a red hood, brown hair in a bun with a pencil, round glasses. She holds a tablet that projects a "class Student" lesson into the air. Modern and academic, a good host for Class Mode.',
    build: scholar,
  },
  {
    name: 'The Chalkboard Professor',
    text: 'Wild white hair, thick glasses and a white lab coat with pens in the pocket. He raises a piece of chalk and stands in front of a large board that shows print("Hi" with a circled question mark and an arrow: "one ) is missing". It teaches syntax errors on sight.',
    build: chalkboard,
  },
  {
    name: 'The Wizard Teacher',
    text: 'A starry navy hat, a cape, a short goatee and a wand that glows with a gold semicolon. A magic book floats beside him, and the marks ; { } ( ) " circle round him. The most magical, and it makes "syntax" itself the star.',
    build: wizard,
  },
];
