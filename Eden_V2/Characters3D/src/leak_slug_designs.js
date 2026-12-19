// The Leak Slug: mini-boss of chapter 5 (The Data Tunnels). Four low-poly design options.
// A memory leak: he leaves a trail of lost data behind him. His twist: the timer shrinks as you answer.
// Family of the Byte Spider (violet, gold, red eyes), two red eyes (on stalks).
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';

export { marker };

export const META = {
  title: 'The Leak Slug: design options (low-poly 3D)',
  heading: 'The Leak Slug',
  intro: 'The fifth general of the Overlord, guarding the Data Tunnels (chapter 5). He stands for a memory leak: bits of data drip from him and are lost. His twist: the timer gets shorter with every answer. Drag a figure to turn it. Same palette as the Byte Spider, two red eyes. Chosen on 18 December 2026: design 4, The RAM Slug.',
  chosen: 4,
  camera: { dist: 11.5, targetY: 1.8 },
  floor: 2.9,
  foot: 'Chosen: design 4, The RAM Slug.',
};

const RED = 0xff4a5c;
const BLUE = 0x7f93ff;

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// Little 0 and 1 signs that leave the slug and fall into the puddle (the lost data).
function leakingBits(g, { from = [0, 1.4, 0.3], count = 14, spread = 0.9, color = '#ffd36b' } = {}) {
  const textures = ['0', '1'].map((d) => canvasTex(64, 64, (c) => {
    c.fillStyle = color; c.font = 'bold 54px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText(d, 32, 34);
  }));
  const bits = [];
  for (let k = 0; k < count; k++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: textures[k % 2], transparent: true, depthWrite: false }));
    s.scale.set(0.3, 0.3, 1);
    g.add(s);
    bits.push({ s, ph: k / count, dx: ((k * 0.618) % 1 - 0.5) * 2 * spread, dz: ((k * 0.37) % 1 - 0.3) * spread });
  }
  g.userData.anim.push((t) => {
    bits.forEach(({ s, ph, dx, dz }) => {
      const f = (t * 0.35 + ph) % 1;
      s.position.set(from[0] + dx * (0.4 + f), from[1] - f * (from[1] - 0.15), from[2] + dz * (0.4 + f));
      s.material.opacity = f < 0.1 ? f * 10 : 1 - f * 0.9;
    });
  });
}

// ---- the slug himself: stands tall on a wide foot, with eyes on two stalks
function slugBody(g, { puddle = 0x6f5ca0 } = {}) {
  part(g, ico(1.7, 1), puddle, [0, 0.02, 0.1], [0, 0, 0], [1, 0.03, 0.8], { transparent: true, opacity: 0.65, emissive: puddle, emissiveIntensity: 0.25 });
  for (const [x, z, r] of [[-1.2, 0.5, 0.18], [1.1, 0.7, 0.12], [0.5, 1.2, 0.14]]) part(g, ico(r, 1), puddle, [x, 0.08, z], [0, 0, 0], [1, 0.4, 1], { transparent: true, opacity: 0.7 });
  part(g, ico(1.0, 1), C.violetLight, [0, 0.42, 0], [0, 0, 0], [1.3, 0.45, 1.1]);
  part(g, ico(0.85, 1), C.violet, [0, 1.3, 0], [0, 0, 0], [0.95, 1.3, 0.9]);
  part(g, ico(0.6, 1), C.violetLight, [0, 1.2, 0.35], [0, 0, 0], [1, 1.1, 0.5]);
  for (const [y, r] of [[0.85, 0.82], [1.35, 0.88]]) part(g, new THREE.TorusGeometry(r * 0.92, 0.04, 4, 12), C.gold, [0, y, 0], [Math.PI / 2, 0, 0], [1, 0.9, 1]);
  for (const s of [-1, 1]) {
    limb(g, [s * 0.7, 1.7, 0.1], [s * 0.95, 1.2, 0.5], 0.14, 0.1, C.violet);
    part(g, ico(0.14, 1), C.violetDark, [s * 0.95, 1.18, 0.52]);
  }
  part(g, ico(0.62, 1), 0x5b4a80, [0, 2.45, 0.1], [0, 0, 0], [1.1, 0.95, 1]);
  part(g, new THREE.TorusGeometry(0.56, 0.035, 4, 12), C.gold, [0, 2.15, 0.1], [Math.PI / 2, 0, 0]);
  part(g, ico(0.3, 1), 0x2a0f1c, [0, 2.25, 0.52], [0, 0, 0], [1.5, 0.6, 0.6], { emissive: RED, emissiveIntensity: 0.15 });
  for (const s of [-1, 1]) part(g, new THREE.ConeGeometry(0.07, 0.28, 4), C.cream, [s * 0.15, 2.17, 0.68], [Math.PI, 0, 0]);
  const eyes = [];
  for (const s of [-1, 1]) {
    limb(g, [s * 0.22, 2.85, 0.15], [s * 0.5, 3.5, 0.3], 0.07, 0.06, C.violetLight, 5);
    eyes.push(part(g, ico(0.2, 1), RED, [s * 0.5, 3.6, 0.32], [0, 0, 0], [1, 1.1, 1], { emissive: RED, emissiveIntensity: 0.7 }));
    part(g, ico(0.06, 0), C.white, [s * 0.5 + 0.07, 3.68, 0.48]);
    part(g, new THREE.BoxGeometry(0.34, 0.07, 0.07), C.violetDark, [s * 0.5, 3.85, 0.4], [0, 0, s * 0.3]);
  }
  g.userData.anim.push((t) => {
    eyes.forEach((e, i) => {
      e.material.emissiveIntensity = 0.65 + Math.sin(t * 3) * 0.2;
      e.position.y = 3.6 + Math.sin(t * 2 + i * 1.5) * 0.05;
    });
  });
  return eyes;
}

// ---- 1. The Ooze Slug: melting, dripping, bits of data pour out of him
function oozeSlug() {
  const g = newFigure();
  slugBody(g);
  for (const [x, y, z, r, h] of [[-0.6, 1.0, 0.55, 0.14, 0.6], [0.55, 0.8, 0.6, 0.12, 0.7], [0.1, 1.9, 0.62, 0.1, 0.5], [-0.75, 1.55, 0.2, 0.1, 0.5], [0.8, 1.45, 0.25, 0.11, 0.55]]) {
    part(g, new THREE.ConeGeometry(r, h, 5), C.violetLight, [x, y - h * 0.5, z], [Math.PI, 0, 0]);
    part(g, ico(r * 1.1, 1), C.violetLight, [x, y - h, z]);
  }
  for (const s of [-1, 1]) part(g, ico(0.25, 1), C.gold, [s * 0.35, 1.5, 0.74], [0, 0, 0], [1, 1, 0.4], { emissive: C.gold, emissiveIntensity: 0.5 });
  leakingBits(g, { from: [0, 1.7, 0.7], count: 18, spread: 1.1 });
  return g;
}

// ---- 2. The Hourglass Slug: he holds an hourglass; the sand runs out faster each time
function hourglassSlug() {
  const g = newFigure();
  slugBody(g);
  const hg = new THREE.Group();
  hg.position.set(0, 1.55, 0.95);
  for (const y of [-0.7, 0.7]) part(hg, new THREE.CylinderGeometry(0.42, 0.42, 0.1, 10), C.gold, [0, y, 0]);
  for (const a of [0, 1, 2]) {
    const ang = (a / 3) * Math.PI * 2;
    part(hg, new THREE.CylinderGeometry(0.035, 0.035, 1.4, 5), C.goldDark, [Math.cos(ang) * 0.36, 0, Math.sin(ang) * 0.36]);
  }
  const glass = { transparent: true, opacity: 0.28, roughness: 0.1 };
  part(hg, new THREE.ConeGeometry(0.38, 0.64, 10), 0x9fb4ff, [0, 0.36, 0], [Math.PI, 0, 0], [1, 1, 1], glass);
  part(hg, new THREE.ConeGeometry(0.38, 0.64, 10), 0x9fb4ff, [0, -0.36, 0], [0, 0, 0], [1, 1, 1], glass);
  const top = part(hg, new THREE.ConeGeometry(0.3, 0.5, 10), C.gold, [0, 0.4, 0], [Math.PI, 0, 0], [1, 1, 1], { emissive: C.gold, emissiveIntensity: 0.3 });
  const bottom = part(hg, new THREE.ConeGeometry(0.3, 0.5, 10), C.gold, [0, -0.65, 0], [0, 0, 0], [1, 0.05, 1], { emissive: C.gold, emissiveIntensity: 0.3 });
  const stream = part(hg, new THREE.CylinderGeometry(0.018, 0.018, 0.6, 4), C.gold, [0, -0.05, 0], [0, 0, 0], [1, 1, 1], { emissive: C.gold, emissiveIntensity: 0.6 });
  g.add(hg);
  limb(g, [0.95, 1.2, 0.5], [0.45, 1.5, 0.95], 0.1, 0.08, C.violet);
  limb(g, [-0.95, 1.2, 0.5], [-0.45, 1.5, 0.95], 0.1, 0.08, C.violet);
  g.userData.anim.push((t) => {
    const f = (t % 6) / 6;
    top.scale.set(1 - f * 0.9, Math.max(0.05, 1 - f), 1 - f * 0.9);
    top.position.y = 0.15 + 0.25 * (1 - f);
    bottom.scale.set(1, 0.05 + f * 0.95, 1);
    bottom.position.y = -0.9 + 0.25 * f;
    stream.visible = f < 0.97;
    hg.rotation.z = Math.sin(t * 1.3) * 0.03;
  });
  leakingBits(g, { from: [0, 1.2, 0.3], count: 12, spread: 1.4 });
  return g;
}

// ---- 3. The Pipe Slug: tunnel pipes, a pressure gauge and leaking spouts
function pipeSlug() {
  const g = newFigure();
  slugBody(g);
  // the tunnel mouth behind him
  part(g, new THREE.TorusGeometry(2.1, 0.2, 6, 20, Math.PI), C.violetDark, [0, 0.2, -1.4]);
  part(g, new THREE.TorusGeometry(2.1, 0.06, 4, 20, Math.PI), C.gold, [0, 0.2, -1.2]);
  for (let k = 0; k <= 6; k++) {
    const a = (k / 6) * Math.PI;
    part(g, ico(0.1, 0), C.gold, [Math.cos(a) * 2.1, 0.2 + Math.sin(a) * 2.1, -1.2]);
  }
  // pipes round his body with a valve wheel on each side
  for (const y of [0.95, 1.55]) part(g, new THREE.TorusGeometry(0.92, 0.1, 5, 14), C.goldDark, [0, y, 0], [Math.PI / 2, 0, 0], [1, 0.92, 1]);
  const wheels = [];
  for (const s of [-1, 1]) {
    const w = new THREE.Group();
    w.position.set(s * 0.95, 1.25, 0.2);
    w.rotation.y = s * Math.PI / 2;
    part(w, new THREE.TorusGeometry(0.2, 0.035, 4, 10), C.red);
    part(w, new THREE.BoxGeometry(0.4, 0.04, 0.04), C.red);
    part(w, new THREE.BoxGeometry(0.04, 0.4, 0.04), C.red);
    g.add(w);
    wheels.push(w);
  }
  // pressure gauge on his belly
  const gaugeTex = canvasTex(128, 128, (c, w, h) => {
    c.fillStyle = '#e8e2cf'; c.beginPath(); c.arc(64, 64, 60, 0, 7); c.fill();
    c.strokeStyle = '#14182b'; c.lineWidth = 4;
    for (let k = 0; k <= 8; k++) { const a = Math.PI * (0.75 + 1.5 * k / 8); c.beginPath(); c.moveTo(64 + Math.cos(a) * 46, 64 + Math.sin(a) * 46); c.lineTo(64 + Math.cos(a) * 56, 64 + Math.sin(a) * 56); c.stroke(); }
    c.fillStyle = '#d1495b'; c.beginPath(); c.arc(64, 64, 60, Math.PI * 1.75, Math.PI * 2.25); c.lineTo(64, 64); c.fill();
  });
  const gauge = new THREE.Group();
  gauge.position.set(0, 1.35, 0.76);
  gauge.rotation.x = -0.1;
  part(gauge, new THREE.CylinderGeometry(0.34, 0.34, 0.08, 14), C.gold, [0, 0, 0], [Math.PI / 2, 0, 0]);
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.29, 16), new THREE.MeshStandardMaterial({ map: gaugeTex }));
  face.position.z = 0.05;
  gauge.add(face);
  const needle = new THREE.Group();
  needle.position.z = 0.07;
  part(needle, new THREE.BoxGeometry(0.03, 0.26, 0.02), C.navy, [0, 0.12, 0]);
  gauge.add(needle);
  g.add(gauge);
  // leaking spouts on both sides with falling droplets
  const drops = [];
  for (const s of [-1, 1]) {
    part(g, new THREE.CylinderGeometry(0.09, 0.09, 0.4, 6), C.goldDark, [s * 1.0, 0.75, 0.1], [0, 0, Math.PI / 2]);
    for (let k = 0; k < 5; k++) drops.push({ m: part(g, ico(0.06, 0), BLUE, [0, 0, 0], [0, 0, 0], [1, 1.4, 1], { emissive: BLUE, emissiveIntensity: 0.8 }), s, ph: k / 5 });
  }
  g.userData.anim.push((t) => {
    wheels.forEach((w, i) => { w.rotation.x = t * (i ? 1 : -1); });
    needle.rotation.z = -1.1 + Math.abs(Math.sin(t * 0.8)) * 2.2;
    drops.forEach(({ m, s, ph }) => {
      const f = (t * 0.9 + ph) % 1;
      m.position.set(s * (1.2 + f * 0.25), 0.75 - f * 0.65, 0.1);
      m.visible = true;
    });
  });
  leakingBits(g, { from: [0, 1.0, 0.7], count: 10, spread: 1.2, color: '#9fb4ff' });
  return g;
}

// ---- 4. The RAM Slug: a cracked memory module on his back, data pouring out
function ramSlug() {
  const g = newFigure();
  slugBody(g);
  // the memory module standing behind him
  const ram = new THREE.Group();
  ram.position.set(0, 1.9, -0.9);
  ram.rotation.z = 0.08;
  ram.scale.setScalar(1.4);
  part(ram, new THREE.BoxGeometry(2.4, 1.0, 0.1), C.blue);
  part(ram, new THREE.BoxGeometry(2.46, 0.06, 0.12), C.gold, [0, 0.5, 0]);
  for (let k = 0; k < 12; k++) part(ram, new THREE.BoxGeometry(0.1, 0.22, 0.08), C.gold, [-1.1 + k * 0.2, -0.6, 0]);
  for (let k = 0; k < 4; k++) {
    part(ram, new THREE.BoxGeometry(0.42, 0.34, 0.08), C.navy, [-0.85 + k * 0.58, 0.05, 0.08]);
    part(ram, new THREE.BoxGeometry(0.3, 0.02, 0.02), C.gold, [-0.85 + k * 0.58, 0.05, 0.13]);
  }
  const crack = [[0.3, 0.45, 0.0, 0.1], [0.0, 0.1, -0.15, -0.2], [-0.15, -0.2, 0.1, -0.5]];
  crack.forEach(([x1, y1, x2, y2]) => {
    const len = Math.hypot(x2 - x1, y2 - y1);
    part(ram, new THREE.BoxGeometry(len, 0.045, 0.04), RED, [(x1 + x2) / 2, (y1 + y2) / 2, 0.1], [0, 0, Math.atan2(y2 - y1, x2 - x1)], [1, 1, 1], { emissive: RED, emissiveIntensity: 1 });
  });
  g.add(ram);
  // label on his chest plate
  const lab = canvasTex(128, 64, (c, w, h) => {
    c.fillStyle = '#14182b'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#c9a24b'; c.lineWidth = 5; c.strokeRect(3, 3, w - 6, h - 6);
    c.fillStyle = '#c9a24b'; c.font = 'bold 34px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('RAM', w / 2, h / 2 + 2);
  });
  const plate = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.36, 0.08), new THREE.MeshStandardMaterial({ map: lab, flatShading: true }));
  plate.position.set(0, 1.3, 0.78);
  plate.rotation.x = -0.1;
  plate.castShadow = true;
  g.add(plate);
  // a gold memory-cell badge on each shoulder
  for (const s of [-1, 1]) part(g, ico(0.22, 1), C.gold, [s * 0.72, 1.85, 0.2], [0, 0, 0], [1, 0.7, 1]);
  leakingBits(g, { from: [0, 1.7, -0.7], count: 20, spread: 1.2 });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Ooze Slug',
    text: 'A melting slug with slime drips hanging from his body, gold glowing patches and a big puddle. Little 0 and 1 signs pour out of him and fall into the puddle: the lost data. The simplest picture of a leak.',
    build: oozeSlug,
  },
  {
    name: 'The Hourglass Slug',
    text: 'He holds a glass hourglass whose sand runs from the top to the bottom, then starts again. It shows the chapter twist, "the timer gets shorter", and is a clear sign for the player to watch the clock.',
    build: hourglassSlug,
  },
  {
    name: 'The Pipe Slug',
    text: 'A slug with gold pipes round his body, red valve wheels, a pressure gauge on his belly and two spouts that leak blue drops. A tunnel arch stands behind him. Ties him to the chapter name, the Data Tunnels.',
    build: pipeSlug,
  },
  {
    name: 'The RAM Slug',
    text: 'A large memory module with gold pins and chips stands on his back, with a glowing red crack through it, and a "RAM" label on his chest. Data signs pour from the crack. It is the exact meaning of a memory leak.',
    build: ramSlug,
  },
];
