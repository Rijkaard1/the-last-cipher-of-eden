// The Scroll Beetle: mini-boss of chapter 3 (The Library of Functions). Four low-poly design options.
// His twist: the lines of a program are mixed up and must be put in the right order.
// Family of the Byte Spider (violet, gold, red eyes), two red eyes like every mini-boss.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';

export { marker };

export const META = {
  title: 'The Scroll Beetle: design options (low-poly 3D)',
  heading: 'The Scroll Beetle',
  intro: 'The third general of the Overlord, guarding the Library of Functions (chapter 3). His twist: the lines of a program are mixed up and the player must put them in order. Drag a figure to turn it. Same palette as the Byte Spider, two red eyes. Chosen on 18 December 2026: design 4, The Stack Beetle.',
  chosen: 4,
  camera: { dist: 11.5, targetY: 1.8 },
  floor: 2.9,
  foot: 'Chosen: design 4, The Stack Beetle.',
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

// ---- the beetle himself: stands upright like the Typo Moth. Shell and gear are added by each design.
function beetleBody(g, { horn = true } = {}) {
  for (const s of [-1, 1]) {
    limb(g, [s * 0.32, 0.85, 0], [s * 0.42, 0.12, 0.15], 0.17, 0.13, C.violetDark);
    part(g, ico(0.19, 1), C.gold, [s * 0.42, 0.08, 0.3], [0, 0, 0], [1.2, 0.5, 1.6]);
  }
  part(g, ico(0.78, 1), C.violet, [0, 1.35, 0], [0, 0, 0], [1, 1.15, 0.9]);
  part(g, ico(0.6, 1), C.violetLight, [0, 1.22, 0.3], [0, 0, 0], [1, 1.1, 0.55]);
  for (const [y, r] of [[1.0, 0.62], [1.45, 0.7]]) part(g, new THREE.TorusGeometry(r, 0.035, 4, 12), C.gold, [0, y, 0.0], [Math.PI / 2, 0, 0], [1, 0.85, 1]);
  for (const s of [-1, 1]) {
    limb(g, [s * 0.7, 1.75, 0], [s * 0.95, 1.3, 0.45], 0.15, 0.11, C.violet);
    part(g, ico(0.15, 1), C.violetDark, [s * 0.95, 1.28, 0.47]);
    for (const k of [-1, 1]) part(g, new THREE.ConeGeometry(0.035, 0.14, 4), C.gold, [s * 0.95 + k * 0.07, 1.2, 0.58], [0.9, 0, 0]);
  }
  part(g, ico(0.55, 1), C.violet, [0, 2.5, 0.15], [0, 0, 0], [1.15, 0.95, 1]);
  part(g, new THREE.TorusGeometry(0.5, 0.035, 4, 12), C.gold, [0, 2.2, 0.1], [Math.PI / 2, 0, 0]);
  const eyes = [];
  for (const s of [-1, 1]) {
    eyes.push(part(g, ico(0.15, 1), RED, [s * 0.22, 2.55, 0.64], [0, 0, 0], [1, 1.2, 0.6], { emissive: RED, emissiveIntensity: 0.7 }));
    part(g, ico(0.045, 0), C.white, [s * 0.22 + 0.05, 2.62, 0.71]);
    part(g, new THREE.BoxGeometry(0.3, 0.07, 0.07), C.violetDark, [s * 0.22, 2.78, 0.66], [0, 0, s * 0.35]);
    limb(g, [s * 0.18, 2.25, 0.6], [s * 0.5, 2.1, 0.95], 0.07, 0.05, C.cream, 5);
    limb(g, [s * 0.5, 2.1, 0.95], [s * 0.22, 1.95, 1.2], 0.05, 0.025, C.cream, 5);
    limb(g, [s * 0.25, 2.95, 0.2], [s * 0.45, 3.3, 0.3], 0.04, 0.03, C.violetDark, 4);
    part(g, ico(0.07, 1), C.gold, [s * 0.46, 3.34, 0.31]);
  }
  if (horn) part(g, new THREE.ConeGeometry(0.12, 0.55, 5), C.gold, [0, 3.0, 0.4], [0.5, 0, 0]);
  g.userData.anim.push((t) => { eyes.forEach((e) => { e.material.emissiveIntensity = 0.65 + Math.sin(t * 3) * 0.2; }); });
  return eyes;
}

// ---- 1. The Book Beetle: the shell is an open book
function bookBeetle() {
  const g = newFigure();
  beetleBody(g);
  const covers = [-1, 1].map((s) => {
    const p = new THREE.Group();
    p.position.set(0, 1.5, -0.5);
    p.rotation.y = s * 0.5;
    part(p, new THREE.BoxGeometry(1.7, 2.1, 0.09), C.violetDark, [s * 0.88, 0, 0]);
        for (const [x, y] of [[0.05, 1.0], [1.7, 1.0], [0.05, -1.0], [1.7, -1.0]]) part(p, new THREE.BoxGeometry(0.16, 0.16, 0.11), C.gold, [s * x, y, 0]);
    for (let k = 0; k < 5; k++) part(p, new THREE.BoxGeometry(1.5, 1.9, 0.02), C.cream, [s * 0.85, 0, 0.07 + k * 0.025], [0, 0, s * k * 0.015]);
    for (let r = 0; r < 7; r++) part(p, new THREE.BoxGeometry(1.1 - (r % 3) * 0.2, 0.05, 0.01), C.navy, [s * (0.75 - (r % 3) * 0.1), 0.75 - r * 0.22, 0.22]);
    g.add(p);
    return { p, s };
  });
  part(g, new THREE.CylinderGeometry(0.08, 0.08, 2.15, 6), C.gold, [0, 1.5, -0.5]);
  // a loose page that floats and a feather quill in his right hand
  const page = part(g, new THREE.BoxGeometry(0.5, 0.65, 0.02), C.cream, [1.3, 2.4, 0.3]);
  limb(g, [0.95, 1.3, 0.5], [1.15, 2.1, 0.55], 0.04, 0.03, C.goldDark, 4);
  part(g, new THREE.ConeGeometry(0.1, 0.6, 4), C.cream, [1.2, 2.4, 0.55], [0, 0, -0.3], [1, 1, 0.3]);
  g.userData.anim.push((t) => {
    covers.forEach(({ p, s }) => { p.rotation.y = s * (0.5 + Math.sin(t * 1.4) * 0.08); });
    page.position.y = 2.4 + Math.sin(t * 1.8) * 0.1;
    page.rotation.set(0.3 * Math.sin(t * 1.2), t * 0.6, 0.2);
  });
  return g;
}

// ---- 2. The Scroll Carrier: a bundle of scrolls on the back and a mixed-up program in his hands
function scrollCarrier() {
  const g = newFigure();
  beetleBody(g);
  for (let k = 0; k < 5; k++) {
    const y = 0.7 + k * 0.4, x = (k % 2) * 0.08 - 0.04;
    part(g, new THREE.CylinderGeometry(0.2, 0.2, 1.6, 8), C.cream, [x, y, -0.8], [0, 0, Math.PI / 2]);
    for (const s of [-1, 1]) {
      part(g, new THREE.CylinderGeometry(0.15, 0.15, 0.06, 8), C.red, [x + s * 0.82, y, -0.8], [0, 0, Math.PI / 2]);
      part(g, new THREE.CylinderGeometry(0.06, 0.06, 0.12, 6), C.goldDark, [x + s * 0.88, y, -0.8], [0, 0, Math.PI / 2]);
    }
    part(g, new THREE.TorusGeometry(0.205, 0.03, 4, 10), C.gold, [x, y, -0.8], [0, Math.PI / 2, 0]);
  }
  part(g, new THREE.BoxGeometry(0.1, 1.9, 0.08), C.gold, [-0.3, 1.5, -0.2], [0, 0, 0]);
  part(g, new THREE.BoxGeometry(0.1, 1.9, 0.08), C.gold, [0.3, 1.5, -0.2], [0, 0, 0]);
  const tex = canvasTex(320, 256, (c, w, h) => {
    c.fillStyle = '#e8e2cf'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#14182b'; c.font = 'bold 19px Consolas, monospace';
    const rows = [['3', 'print(total)'], ['1', 'a = 2'], ['4', 'return total'], ['2', 'total = a + 3']];
    rows.forEach(([n, t], k) => {
      const y = 50 + k * 52;
      c.fillStyle = '#d1495b'; c.beginPath(); c.arc(34, y - 6, 15, 0, 7); c.fill();
      c.fillStyle = '#e8e2cf'; c.fillText(n, 28, y);
      c.fillStyle = '#14182b'; c.fillText(t, 66, y);
    });
  });
  const sheet = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.2), new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  sheet.position.set(0, 1.35, 0.78);
  sheet.rotation.x = -0.15;
  sheet.castShadow = true;
  g.add(sheet);
  for (const y of [0.74, 1.96]) part(g, new THREE.CylinderGeometry(0.07, 0.07, 1.7, 6), C.goldDark, [0, y - 0.0 + (y > 1 ? -0.02 : 0.62), 0.78], [0, 0, Math.PI / 2]);
  g.userData.anim.push((t) => { sheet.rotation.z = Math.sin(t * 1.5) * 0.03; });
  return g;
}

// ---- 3. The Librarian Beetle: glasses, a graduation cap, a tower of books
function librarianBeetle() {
  const g = newFigure();
  beetleBody(g, { horn: false });
  for (const s of [-1, 1]) {
    part(g, new THREE.TorusGeometry(0.2, 0.035, 4, 10), C.gold, [s * 0.22, 2.55, 0.73]);
    part(g, new THREE.CylinderGeometry(0.19, 0.19, 0.03, 10), 0x9fb4ff, [s * 0.22, 2.55, 0.73], [Math.PI / 2, 0, 0], [1, 1, 1], { transparent: true, opacity: 0.35 });
  }
  part(g, new THREE.BoxGeometry(0.14, 0.04, 0.04), C.gold, [0, 2.6, 0.74]);
  // graduation cap with a swinging tassel
  part(g, new THREE.CylinderGeometry(0.4, 0.48, 0.22, 8), C.navy, [0, 3.0, 0.15]);
  part(g, new THREE.BoxGeometry(1.25, 0.06, 1.25), C.navy, [0, 3.14, 0.15], [0, 0.78, 0]);
  const tassel = new THREE.Group();
  tassel.position.set(0, 3.17, 0.15);
  part(tassel, new THREE.CylinderGeometry(0.012, 0.012, 0.5, 4), C.gold, [0.45, -0.22, 0.45]);
  part(tassel, ico(0.08, 1), C.gold, [0.45, -0.5, 0.45]);
  g.add(tassel);
  // a tower of books on the back
  const cols = [C.red, C.blue, C.cream, C.gold, C.violetLight];
  cols.forEach((col, k) => {
    part(g, new THREE.BoxGeometry(1.35 - k * 0.12, 0.3, 0.9), col, [(k % 2) * 0.1 - 0.05, 0.75 + k * 0.32, -0.75], [0, (k - 2) * 0.08, 0]);
    part(g, new THREE.BoxGeometry(1.2 - k * 0.12, 0.2, 0.02), C.white, [(k % 2) * 0.1 - 0.05, 0.75 + k * 0.32, -0.28], [0, (k - 2) * 0.08, 0]);
  });
  part(g, new THREE.BoxGeometry(0.12, 1.9, 0.06), C.goldDark, [0.45, 1.4, -0.32]);
  part(g, new THREE.BoxGeometry(0.12, 1.9, 0.06), C.goldDark, [-0.45, 1.4, -0.32]);
  // an open book in his hands and a red bookmark ribbon
  for (const s of [-1, 1]) {
    part(g, new THREE.BoxGeometry(0.62, 0.8, 0.05), C.cream, [s * 0.33, 1.35, 0.85], [-0.2, -s * 0.4, 0]);
    part(g, new THREE.BoxGeometry(0.66, 0.84, 0.03), C.navy, [s * 0.35, 1.35, 0.82], [-0.2, -s * 0.4, 0]);
  }
  part(g, new THREE.BoxGeometry(0.12, 0.7, 0.03), C.red, [0.0, 0.95, 0.9], [-0.15, 0, 0]);
  g.userData.anim.push((t) => { tassel.rotation.z = Math.sin(t * 2) * 0.12; tassel.rotation.x = Math.cos(t * 1.7) * 0.08; });
  return g;
}

// ---- 4. The Stack Beetle: armoured, four numbered code blocks stacked on his back in the wrong order
function stackBeetle() {
  const g = newFigure();
  beetleBody(g);
  for (const s of [-1, 1]) {
    part(g, ico(0.3, 1), C.gold, [s * 0.78, 1.82, 0.0], [0, 0, 0], [1, 0.7, 1]);
    part(g, new THREE.ConeGeometry(0.09, 0.45, 5), C.goldDark, [s * 0.92, 2.1, 0.0], [0, 0, -s * 0.4]);
  }
  const sign = canvasTex(128, 128, (c, w, h) => {
    c.fillStyle = '#c9a24b'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#14182b'; c.font = 'bold 50px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('f()', w / 2, h / 2);
  });
  const plate = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.72, 0.12), new THREE.MeshStandardMaterial({ map: sign, flatShading: true }));
  plate.position.set(0, 1.35, 0.55);
  plate.rotation.x = -0.15;
  plate.castShadow = true;
  g.add(plate);
  const order = [3, 1, 4, 2];
  const blocks = order.map((n, k) => {
    const tex = canvasTex(384, 96, (c, w, h) => {
      c.fillStyle = '#3a2d52'; c.fillRect(0, 0, w, h);
      c.strokeStyle = '#c9a24b'; c.lineWidth = 8; c.strokeRect(4, 4, w - 8, h - 8);
      c.fillStyle = '#c9a24b'; c.font = 'bold 62px Consolas, monospace'; c.textBaseline = 'middle';
      c.fillText(String(n), 22, h / 2 + 2);
      c.fillText(String(n), w - 52, h / 2 + 2);
      c.fillStyle = '#e8e2cf';
      for (let r = 0; r < 3; r++) c.fillRect(96, 24 + r * 20, 40 + ((r * 37 + n * 23) % 60), 8);
    });
    const b = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.42, 0.7), new THREE.MeshStandardMaterial({ map: tex, flatShading: true }));
    b.position.set(0, 1.0 + k * 0.5, -0.7);
    b.castShadow = true;
    g.add(b);
    return b;
  });
  g.userData.anim.push((t) => {
    blocks.forEach((b, k) => {
      b.position.x = Math.sin(t * 0.9 + k * 1.7) * 0.2;
      b.rotation.y = Math.sin(t * 0.7 + k) * 0.12;
    });
  });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Book Beetle',
    text: 'The shell is a big open book: two violet covers with gold corners and fanned white pages, and a loose page that floats and turns. He holds a feather quill. The clearest "library" picture and a friendly start to the chapter.',
    build: bookBeetle,
  },
  {
    name: 'The Scroll Carrier',
    text: 'Five rolled scrolls are tied to his back, and in his hands he holds a program whose lines are numbered 3, 1, 4, 2. It shows the boss rule, "put the lines in order", before a word is said.',
    build: scrollCarrier,
  },
  {
    name: 'The Librarian Beetle',
    text: 'Round glasses, a graduation cap with a swinging tassel, a red bookmark and a tower of colourful books on his back. He reads an open book. The most characterful and funny, but the least threatening.',
    build: librarianBeetle,
  },
  {
    name: 'The Stack Beetle',
    text: 'An armoured beetle with gold shoulder plates, a gold f() chest plate and a horn. Four numbered code blocks are stacked on his back and slide around: 3, 1, 4, 2. The most menacing and closest to the Overlord\'s style.',
    build: stackBeetle,
  },
];
