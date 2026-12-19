// The Typo Moth: mini-boss of chapter 1 (The Garden Gate). Four low-poly design options.
// Family of the Byte Spider: violet body, gold circuit lines, red eyes. The Spider has one red eye,
// a mini-boss has two, the Overlord has three.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';

export { marker };

export const META = {
  title: 'The Typo Moth: design options (low-poly 3D)',
  heading: 'The Typo Moth',
  intro: 'The first general of the Overlord, guarding the Garden Gate (chapter 1). His twist: the answers look almost the same, with small spelling differences. Drag a figure to turn it. Same palette as the Byte Spider; two red eyes show that he is stronger than a Spider. Chosen on 18 December 2026: design 3, The Glitch Moth.',
  chosen: 3,
  camera: { dist: 11.5, targetY: 1.8 },
  floor: 3.3,
  foot: 'Chosen: design 3, The Glitch Moth.',
};

const RED = 0xff4a5c;

// ---- shared parts
function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function mothBody(g, { plated = false } = {}) {
  for (const s of [-1, 1]) {
    limb(g, [s * 0.25, 0.9, 0.1], [s * 0.6, 0.12, 0.35], 0.09, 0.06, C.violetDark);
    part(g, ico(0.11, 1), C.gold, [s * 0.62, 0.08, 0.38], [0, 0, 0], [1.3, 0.6, 1.5]);
  }
  part(g, ico(0.62, 1), C.violet, [0, 1.25, 0], [0, 0, 0], [1, 1.35, 0.95]);
  for (const [y, r] of [[0.9, 0.5], [1.25, 0.6], [1.6, 0.5]]) {
    part(g, new THREE.TorusGeometry(r, 0.035, 4, 12), C.gold, [0, y, 0], [Math.PI / 2, 0, 0]);
  }
  // fluffy ruff around the neck
  for (let k = 0; k < 10; k++) {
    const a = (k / 10) * Math.PI * 2;
    part(g, ico(0.2, 1), C.violetLight, [Math.cos(a) * 0.42, 1.95, Math.sin(a) * 0.38]);
  }
  part(g, ico(0.5, 1), C.violet, [0, 2.4, 0.05], [0, 0, 0], [1.05, 0.95, 1]);
  const eyes = [];
  for (const s of [-1, 1]) {
    eyes.push(part(g, ico(0.16, 1), RED, [s * 0.21, 2.45, 0.43], [0, 0, 0], [1, 1.2, 0.6], { emissive: RED, emissiveIntensity: 0.7 }));
    part(g, ico(0.045, 0), C.white, [s * 0.21 + 0.05, 2.52, 0.5]);
    part(g, new THREE.BoxGeometry(0.3, 0.07, 0.07), C.violetDark, [s * 0.22, 2.68, 0.45], [0, 0, s * 0.35]);
    part(g, new THREE.ConeGeometry(0.05, 0.2, 4), C.cream, [s * 0.1, 2.12, 0.46], [Math.PI, 0, 0]);
    // antennae with a feathery comb
    limb(g, [s * 0.15, 2.8, 0.1], [s * 0.5, 3.3, 0.25], 0.04, 0.03, C.violetDark, 4);
    limb(g, [s * 0.5, 3.3, 0.25], [s * 0.75, 3.6, 0.15], 0.03, 0.02, C.gold, 4);
    for (let k = 0; k < 5; k++) {
      const t = k / 5;
      part(g, new THREE.BoxGeometry(0.22, 0.025, 0.025), C.violetLight,
        [s * (0.18 + 0.32 * t) + s * 0.1, 2.9 + 0.4 * t, 0.12 + 0.13 * t], [0, 0, s * 0.6]);
    }
  }
  g.userData.anim.push((t) => { eyes.forEach((e) => { e.material.emissiveIntensity = 0.65 + Math.sin(t * 3) * 0.2; }); });
  if (!plated) part(g, new THREE.BoxGeometry(0.3, 0.5, 0.05), C.gold, [0, 1.25, 0.6], [-0.2, 0, 0], [1, 1, 1], { transparent: true, opacity: 0 });
}

const ROUND = [[0, 0.1], [0.5, 0.95], [1.3, 1.45], [2.1, 1.3], [2.55, 0.7], [2.45, -0.05], [2.05, -0.6], [1.5, -1.35], [0.8, -1.65], [0.35, -1.0], [0.1, -0.4]];
const SHARP = [[0, 0.1], [0.7, 1.2], [1.6, 1.9], [2.7, 1.6], [2.3, 0.9], [2.9, 0.4], [2.2, 0.0], [2.5, -0.7], [1.7, -0.7], [1.5, -1.5], [0.8, -1.0], [0.2, -0.4]];

function wingMesh(sign, pts, color) {
  const arr = pts.map(([x, y]) => new THREE.Vector2(x * sign, y));
  if (sign < 0) arr.reverse();
  const geo = new THREE.ExtrudeGeometry(new THREE.Shape(arr), { depth: 0.08, bevelEnabled: false });
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color, flatShading: true, roughness: 0.9 }));
  m.castShadow = true;
  return m;
}

// A wing as its own group with its pivot at the shoulder; swept back a little and flapping slowly.
function addWings(g, pts, color, decorate) {
  const wings = [-1, 1].map((s) => {
    const w = new THREE.Group();
    w.position.set(s * 0.4, 1.75, -0.3);
    w.rotation.y = s * 0.45;
    w.add(wingMesh(s, pts, color));
    decorate(w, s);
    g.add(w);
    return { w, s };
  });
  g.userData.anim.push((t) => {
    const f = Math.sin(t * 1.6) * 0.12;
    wings.forEach(({ w, s }) => { w.rotation.y = s * (0.45 + f); });
  });
  return wings;
}

// Gold circuit lines in right-wing coordinates, mirrored for the left wing.
function circuit(w, s, lines, z = 0.1, color = C.gold) {
  for (const [x1, y1, x2, y2] of lines) {
    const dx = (x2 - x1) * s, dy = y2 - y1;
    const len = Math.hypot(dx, dy);
    part(w, new THREE.BoxGeometry(len, 0.05, 0.04), color, [((x1 + x2) / 2) * s, (y1 + y2) / 2, z], [0, 0, Math.atan2(dy, dx)]);
    part(w, ico(0.06, 0), color, [x2 * s, y2, z]);
  }
}

function eyespot(w, s, x, y, r = 0.3) {
  const rings = [[r, RED], [r * 0.66, C.cream], [r * 0.36, C.navy]];
  rings.forEach(([rr, col], k) => part(w, new THREE.CylinderGeometry(rr, rr, 0.03, 10), col, [x * s, y, 0.1 + k * 0.012], [Math.PI / 2, 0, 0]));
}

// ---- 1. The Dust Moth
function dustMoth() {
  const g = newFigure();
  mothBody(g);
  addWings(g, ROUND, C.violet, (w, s) => {
    circuit(w, s, [[0.4, 0.3, 1.1, 0.8], [1.1, 0.8, 1.9, 0.8], [1.9, 0.8, 2.1, 0.3], [1.0, -0.2, 1.5, -0.7], [1.5, -0.7, 1.5, -1.1], [0.5, -0.5, 0.9, -1.0]]);
    eyespot(w, s, 1.75, 0.2, 0.34);
    eyespot(w, s, 1.2, -1.0, 0.2);
  });
  const dust = [];
  for (let k = 0; k < 16; k++) {
    dust.push(part(g, ico(0.05 + (k % 3) * 0.02, 0), C.cream, [0, 0, 0], [0, 0, 0], [1, 1, 1], { transparent: true, opacity: 0.8 }));
  }
  g.userData.anim.push((t) => {
    dust.forEach((d, k) => {
      const a = k * 2.399;
      const f = (t * 0.25 + k * 0.137) % 1;
      d.position.set(Math.cos(a) * (1.6 + (k % 4) * 0.5), 2.6 - f * 2.4, Math.sin(a) * 0.5 - 0.2);
      d.material.opacity = 0.9 * (1 - f);
    });
  });
  return g;
}

// ---- 2. The Typewriter Moth
function typewriterMoth() {
  const g = newFigure();
  mothBody(g);
  const page = canvasTex(256, 320, (c, w, h) => {
    c.fillStyle = '#e8e2cf'; c.fillRect(0, 0, w, h);
    c.font = '20px Consolas, monospace';
    const lines = [['def ', 'fucntion', '():'], ['  ', 'prnit', "('hi')"], ['  ', 'retrun', ' 5'], ['for i in ', 'rnage', '(3):'], ['  x = 1 +', '', ''], ['if x ', '=', ' 2:'], ['  ', 'pritn', '(x)']];
    lines.forEach((l, k) => {
      let x = 16; const y = 40 + k * 38;
      l.forEach((part, j) => {
        c.fillStyle = j === 1 ? '#d1495b' : '#14182b';
        c.fillText(part, x, y);
        const wd = c.measureText(part).width;
        if (j === 1 && part) { c.strokeStyle = '#d1495b'; c.lineWidth = 2; c.beginPath(); c.moveTo(x, y + 5); for (let q = 0; q < wd; q += 6) c.lineTo(x + q + 3, y + (q % 12 ? 8 : 4)); c.stroke(); }
        x += wd;
      });
    });
  });
  addWings(g, ROUND, C.violet, (w, s) => {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.9), new THREE.MeshStandardMaterial({ map: page, roughness: 1 }));
    p.position.set(s * 1.3, 0.1, 0.1);
    p.rotation.z = -s * 0.12;
    p.castShadow = true;
    w.add(p);
    circuit(w, s, [[0.3, 0.2, 0.5, 0.9], [2.3, 1.0, 2.3, -0.4]], 0.11);
  });
  // ink stains on the body and quill antennae tips
  for (const [x, y] of [[0.2, 1.0], [-0.25, 1.45], [0.1, 1.7]]) part(g, ico(0.09, 1), C.navy, [x, y, 0.55], [0, 0, 0], [1.3, 1, 0.4]);
  for (const s of [-1, 1]) part(g, new THREE.ConeGeometry(0.07, 0.35, 5), C.cream, [s * 0.8, 3.7, 0.12], [0, 0, -s * 0.5]);
  return g;
}

// ---- 3. The Glitch Moth
function glitchMoth() {
  const g = newFigure();
  mothBody(g);
  const rows = [
    '....####....',
    '..#########.',
    '.####oo#####',
    '#####oo#o###',
    '######o#####',
    '#####o####..',
    '.####o###...',
    '..######....',
    '...####.....',
  ];
  const cell = 0.22;
  const loose = [];
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const wings = [-1, 1].map((s) => {
    const w = new THREE.Group();
    w.position.set(s * 0.4, 1.75, -0.3);
    w.rotation.y = s * 0.45;
    rows.forEach((row, r) => [...row].forEach((ch, c) => {
      if (ch === '.') return;
      const col = ch === 'o' ? C.gold : rnd() < 0.3 ? C.violetLight : C.violet;
      const x = (0.15 + c * cell) * s, y = 1.0 - r * cell;
      if (rnd() < 0.07) {
        const b = part(w, new THREE.BoxGeometry(cell * 0.9, cell * 0.9, 0.12), col, [x, y, 0], [0, 0, 0], [1, 1, 1], { transparent: true, opacity: 0.9 });
        loose.push({ b, x, y, ph: rnd() * 6 });
      } else part(w, new THREE.BoxGeometry(cell * 0.92, cell * 0.92, 0.12), col, [x, y, 0]);
    }));
    g.add(w);
    return { w, s };
  });
  g.userData.anim.push((t) => {
    const f = Math.sin(t * 1.6) * 0.12;
    wings.forEach(({ w, s }) => { w.rotation.y = s * (0.45 + f); });
    loose.forEach(({ b, x, y, ph }) => {
      b.position.set(x + Math.sin(t * 2 + ph) * 0.15, y + Math.cos(t * 1.7 + ph) * 0.15, 0.1 + Math.sin(t * 3 + ph) * 0.1);
      b.material.opacity = Math.sin(t * 6 + ph) > 0.7 ? 0.2 : 0.9;
    });
  });
  return g;
}

// ---- 4. The Armoured Moth
function armouredMoth() {
  const g = newFigure();
  mothBody(g, { plated: true });
  addWings(g, SHARP, C.violetDark, (w, s) => {
    circuit(w, s, [[0.5, 0.2, 1.4, 1.3], [1.4, 1.3, 2.3, 1.3], [1.2, 0.2, 2.2, 0.6], [1.0, -0.3, 1.9, -0.9]], 0.1, RED);
    w.children.slice(-8).forEach((m) => { if (m.material) { m.material.emissive = new THREE.Color(RED); m.material.emissiveIntensity = 0.8; } });
  });
  // gold chest plate with the </> sign, shoulder plates with spikes, a crest and a stinger tail
  const sign = canvasTex(128, 128, (c, w, h) => {
    c.fillStyle = '#c9a24b'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#14182b'; c.font = 'bold 44px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('</>', w / 2, h / 2);
  });
  const plate = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.8, 0.12), new THREE.MeshStandardMaterial({ map: sign, flatShading: true }));
  plate.position.set(0, 1.4, 0.6);
  plate.rotation.x = -0.2;
  plate.castShadow = true;
  g.add(plate);
  part(g, new THREE.BoxGeometry(0.7, 0.12, 0.2), C.goldDark, [0, 1.02, 0.55], [-0.2, 0, 0]);
  for (const s of [-1, 1]) {
    part(g, ico(0.3, 1), C.gold, [s * 0.62, 1.9, 0.0], [0, 0, 0], [1, 0.7, 1]);
    part(g, new THREE.ConeGeometry(0.1, 0.5, 5), C.goldDark, [s * 0.75, 2.2, 0.0], [0, 0, -s * 0.4]);
    part(g, new THREE.ConeGeometry(0.07, 0.3, 5), C.goldDark, [s * 0.85, 1.95, 0.15], [0, 0, -s * 1.1]);
  }
  for (let k = -1; k <= 1; k++) part(g, new THREE.ConeGeometry(0.07, 0.4 - Math.abs(k) * 0.1, 4), C.gold, [k * 0.17, 2.95, 0.0], [0, 0, -k * 0.2]);
  part(g, new THREE.TorusGeometry(0.45, 0.04, 4, 10), C.gold, [0, 2.7, 0.0], [Math.PI / 2 - 0.2, 0, 0]);
  limb(g, [0, 0.85, -0.45], [0, 0.55, -0.95], 0.2, 0.14, C.violet);
  limb(g, [0, 0.55, -0.95], [0, 0.9, -1.4], 0.14, 0.08, C.violet);
  part(g, new THREE.ConeGeometry(0.1, 0.4, 5), RED, [0, 1.2, -1.55], [-0.9, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.8 });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Dust Moth',
    text: 'A fluffy violet moth with big round wings, gold circuit lines and red-and-cream eye spots. Soft dust falls from his wings. The classic moth and the friendliest looking of the four, a first boss that is not too frightening.',
    build: dustMoth,
  },
  {
    name: 'The Typewriter Moth',
    text: 'His wings carry pages of code full of spelling mistakes underlined in red (fucntion, prnit, retrun). Ink stains on his body and quill tips on his antennae. It explains the boss rule "the answers differ by one letter" at a glance.',
    build: typewriterMoth,
  },
  {
    name: 'The Glitch Moth',
    text: 'Wings built from square pixels in violet and gold; a few pixels flicker and drift away. It feels digital and broken, like a program with a bug, and it matches the pixel style of code.',
    build: glitchMoth,
  },
  {
    name: 'The Armoured Moth',
    text: 'A general in gold armour: chest plate with the </> sign, shoulder spikes, a crest and a stinger tail. Sharp wings with glowing red veins. The most menacing, closest to the Overlord\'s own style.',
    build: armouredMoth,
  },
];
