// The Zero-Day Scorpion: mini-boss of chapter 6 (The Bug Fortress). Four low-poly design options.
// A zero-day is a flaw nobody knows about yet: he strikes with a hidden weakness. His twist: the player must fix a
// whole program. He is the strongest general before the Overlord.
// Family of the Byte Spider (violet, gold, red eyes), two red eyes like every mini-boss.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';

export { marker };

export const META = {
  title: 'The Zero-Day Scorpion: design options (low-poly 3D)',
  heading: 'The Zero-Day Scorpion',
  intro: 'The last general of the Overlord, guarding the Bug Fortress (chapter 6). A "zero-day" is a flaw nobody has found yet, so he strikes where you are not looking. His twist: the player must fix a whole program. Drag a figure to turn it. Same palette as the Byte Spider, two red eyes. Chosen on 18 December 2026: design 4, The Countdown Scorpion.',
  chosen: 4,
  camera: { dist: 12.5, targetY: 2.1 },
  floor: 3.1,
  foot: 'Chosen: design 4, The Countdown Scorpion. All six mini-bosses are done.',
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
function claw(g, s, anim = true) {
  const c = new THREE.Group();
  c.position.set(s * 1.2, 1.55, 0.7);
  part(c, ico(0.2, 1), C.violetDark);
  part(c, new THREE.TorusGeometry(0.2, 0.035, 4, 8), C.gold, [0, 0, 0], [0, Math.PI / 2, 0]);
  const fixed = part(c, new THREE.ConeGeometry(0.13, 0.7, 4), C.violetDark, [s * 0.04, -0.04, 0.4], [Math.PI / 2, 0, 0]);
  const tip = part(c, new THREE.ConeGeometry(0.05, 0.16, 4), C.gold, [s * 0.04, -0.04, 0.8], [Math.PI / 2, 0, 0]);
  const arm = new THREE.Group();
  arm.position.set(0, 0.12, 0.05);
  part(arm, new THREE.ConeGeometry(0.12, 0.7, 4), C.violet, [0, 0, 0.36], [Math.PI / 2, 0, 0]);
  part(arm, new THREE.ConeGeometry(0.05, 0.16, 4), C.gold, [0, 0, 0.76], [Math.PI / 2, 0, 0]);
  c.add(arm);
  g.add(c);
  limb(g, [s * 0.65, 1.85, 0], [s * 1.0, 1.6, 0.4], 0.15, 0.12, C.violet);
  limb(g, [s * 1.0, 1.6, 0.4], [s * 1.2, 1.55, 0.65], 0.12, 0.1, C.violetLight);
  if (anim) g.userData.anim.push((t) => { arm.rotation.x = -0.1 - (0.35 + Math.sin(t * 1.8 + s) * 0.3); });
}

function scorpionBody(g) {
  for (const s of [-1, 1]) {
    limb(g, [s * 0.3, 0.9, 0], [s * 0.4, 0.1, 0.12], 0.14, 0.1, C.violetDark);
    part(g, ico(0.16, 1), C.gold, [s * 0.4, 0.06, 0.26], [0, 0, 0], [1.2, 0.5, 1.6]);
    // three thin side legs on each side
    for (let k = 0; k < 3; k++) {
      limb(g, [s * 0.55, 1.1 - k * 0.12, -0.05 - k * 0.1], [s * (1.15 + k * 0.1), 0.62 - k * 0.1, 0.1 + k * 0.3], 0.05, 0.03, C.violetDark, 4);
      limb(g, [s * (1.15 + k * 0.1), 0.62 - k * 0.1, 0.1 + k * 0.3], [s * (1.3 + k * 0.15), 0.06, 0.2 + k * 0.4], 0.03, 0.025, C.violetDark, 4);
      part(g, ico(0.04, 0), C.gold, [s * (1.15 + k * 0.1), 0.62 - k * 0.1, 0.1 + k * 0.3]);
    }
  }
  part(g, ico(0.74, 1), C.violet, [0, 1.3, 0], [0, 0, 0], [1.05, 1.25, 0.95]);
  part(g, ico(0.55, 1), C.violetLight, [0, 1.2, 0.3], [0, 0, 0], [1, 1.1, 0.55]);
  for (const [y, r] of [[0.85, 0.66], [1.15, 0.74], [1.45, 0.7]]) part(g, new THREE.TorusGeometry(r, 0.045, 4, 12), C.gold, [0, y, 0], [Math.PI / 2, 0, 0], [1.05, 0.95, 1]);
  part(g, ico(0.52, 1), C.violet, [0, 2.55, 0.15], [0, 0, 0], [1.1, 0.95, 1]);
  part(g, new THREE.TorusGeometry(0.46, 0.035, 4, 12), C.gold, [0, 2.2, 0.15], [Math.PI / 2, 0, 0]);
  const eyes = [];
  for (const s of [-1, 1]) {
    eyes.push(part(g, ico(0.15, 1), RED, [s * 0.22, 2.6, 0.62], [0, 0, 0], [1, 1.2, 0.6], { emissive: RED, emissiveIntensity: 0.7 }));
    part(g, ico(0.045, 0), C.white, [s * 0.22 + 0.05, 2.67, 0.69]);
    part(g, new THREE.BoxGeometry(0.32, 0.08, 0.07), C.violetDark, [s * 0.22, 2.84, 0.64], [0, 0, s * 0.4]);
    part(g, new THREE.ConeGeometry(0.05, 0.22, 4), C.cream, [s * 0.1, 2.28, 0.64], [Math.PI, 0, 0]);
    part(g, new THREE.ConeGeometry(0.05, 0.3, 4), C.goldDark, [s * 0.3, 3.02, 0.1], [0, 0, -s * 0.5]);
  }
  part(g, new THREE.ConeGeometry(0.1, 0.4, 4), C.gold, [0, 3.0, 0.2], [0.2, 0, 0]);
  claw(g, -1);
  claw(g, 1);
  g.userData.anim.push((t) => { eyes.forEach((e) => { e.material.emissiveIntensity = 0.65 + Math.sin(t * 3) * 0.2; }); });
}

// The tail rises behind him, curves over his head and points forward and down. Returns the tip and its direction.
function tail(g, { n = 11, bands = true, ledge = false } = {}) {
  const cy = 2.3, cz = -0.45, ry = 1.5, rz = 0.95;
  const at = (a) => new THREE.Vector3(0, cy + ry * Math.sin(a), cz - rz * Math.cos(a));
  const a0 = -0.55, a1 = 2.0;
  let tip = null, dir = null;
  const segs = [];
  for (let k = 0; k < n; k++) {
    const a = a0 + ((a1 - a0) * k) / (n - 1);
    const p = at(a), q = at(a + 0.02);
    const tan = q.clone().sub(p).normalize();
    const r = 0.34 - 0.15 * (k / (n - 1));
    const m = part(g, ico(r, 1), k % 2 ? C.violetLight : C.violet, p.toArray());
    segs.push(m);
    if (bands && k % 2 === 0) {
      const b = part(g, new THREE.TorusGeometry(r * 0.95, 0.035, 4, 10), C.gold, p.toArray());
      b.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), tan);
    }
    if (ledge && k % 2) {
      const l = part(g, new THREE.BoxGeometry(0.05, 0.05, 0.3), C.gold, p.toArray(), [0, 0, 0], [1, 1, 1], { emissive: C.gold, emissiveIntensity: 1 });
      l.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), tan);
    }
    tip = p; dir = tan;
  }
  g.userData.anim.push((t) => { segs.forEach((m, k) => { m.scale.setScalar(1 + 0.05 * Math.sin(t * 3 - k * 0.7)); }); });
  return { tip, dir };
}

function tipGroup(g, tip, dir) {
  const t = new THREE.Group();
  t.position.copy(tip);
  t.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
  g.add(t);
  return t;
}

// ---- 1. The Glowing-Tail Scorpion
function glowTail() {
  const g = newFigure();
  scorpionBody(g);
  const { tip, dir } = tail(g);
  const t = tipGroup(g, tip, dir);
  const bulb = part(t, ico(0.3, 1), RED, [0, 0.3, 0], [0, 0, 0], [1, 1.2, 1], { emissive: RED, emissiveIntensity: 1 });
  part(t, new THREE.ConeGeometry(0.14, 0.7, 5), C.gold, [0, 0.85, 0]);
  const drops = [0, 1, 2, 3].map(() => part(g, ico(0.05, 0), RED, [0, 0, 0], [0, 0, 0], [1, 1.4, 1], { emissive: RED, emissiveIntensity: 1 }));
  const tipEnd = tip.clone().add(dir.clone().multiplyScalar(1.1));
  g.userData.anim.push((time) => {
    bulb.material.emissiveIntensity = 0.8 + Math.sin(time * 4) * 0.5;
    drops.forEach((d, k) => { const f = (time * 0.7 + k / 4) % 1; d.position.set(0, tipEnd.y - f * 1.2, tipEnd.z + 0.05); d.visible = f < 0.9; });
  });
  for (const s of [-1, 1]) {
    part(g, ico(0.3, 1), C.gold, [s * 0.75, 1.95, 0.0], [0, 0, 0], [1, 0.7, 1]);
    part(g, new THREE.ConeGeometry(0.09, 0.4, 5), C.goldDark, [s * 0.9, 2.2, 0.0], [0, 0, -s * 0.4]);
  }
  return g;
}

// ---- 2. The Exploit Scorpion: the stinger is a skeleton key, broken padlocks float around him
function exploit() {
  const g = newFigure();
  scorpionBody(g);
  const { tip, dir } = tail(g);
  const t = tipGroup(g, tip, dir);
  part(t, new THREE.TorusGeometry(0.25, 0.07, 5, 12), C.gold, [0, 0.25, 0], [0, Math.PI / 2, 0]);
  part(t, ico(0.1, 1), RED, [0, 0.25, 0], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 1 });
  part(t, new THREE.CylinderGeometry(0.06, 0.06, 0.9, 6), C.gold, [0, 0.9, 0]);
  for (const [y, w] of [[1.25, 0.28], [1.05, 0.2], [1.35, 0.14]]) part(t, new THREE.BoxGeometry(w, 0.1, 0.07), C.gold, [w / 2, y, 0]);
  const locks = [0, 1, 2, 3].map((k) => {
    const l = new THREE.Group();
    part(l, new THREE.BoxGeometry(0.4, 0.34, 0.14), C.gold, [0, 0, 0]);
    part(l, new THREE.TorusGeometry(0.14, 0.04, 4, 8, Math.PI * 1.3), C.cream, [0.0, 0.26, 0], [0, 0, 0.5]);
    part(l, new THREE.BoxGeometry(0.06, 0.12, 0.16), C.navy, [0, 0, 0]);
    part(l, new THREE.BoxGeometry(0.4, 0.03, 0.15), RED, [0, 0.0, 0.0], [0, 0, 0.5], [1, 1, 1], { emissive: RED, emissiveIntensity: 1 });
    g.add(l);
    return l;
  });
  g.userData.anim.push((time) => {
    locks.forEach((l, k) => {
      const a = time * 0.7 + (k * Math.PI * 2) / 4;
      l.position.set(Math.cos(a) * 2.0, 1.4 + Math.sin(time * 1.3 + k) * 0.35 + (k % 2) * 0.5, Math.sin(a) * 1.3);
      l.rotation.y = -a + Math.PI / 2;
      l.rotation.z = Math.sin(time * 2 + k) * 0.25;
    });
  });
  const sign = canvasTex(128, 128, (c, w, h) => {
    c.fillStyle = '#c9a24b'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#14182b'; c.font = 'bold 50px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('0day', w / 2, h / 2 + 2);
  });
  const plate = new THREE.Mesh(new THREE.BoxGeometry(0.66, 0.5, 0.1), new THREE.MeshStandardMaterial({ map: sign, flatShading: true }));
  plate.position.set(0, 1.4, 0.72);
  plate.rotation.x = -0.12;
  plate.castShadow = true;
  g.add(plate);
  return g;
}

// ---- 3. The Fortress Scorpion: castle walls on his back, towers on his shoulders
function fortress() {
  const g = newFigure();
  scorpionBody(g);
  const { tip, dir } = tail(g, { bands: false });
  const t = tipGroup(g, tip, dir);
  part(t, ico(0.28, 1), C.gold, [0, 0.25, 0]);
  part(t, new THREE.ConeGeometry(0.14, 0.7, 5), RED, [0, 0.8, 0], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.8 });
  // the wall on his back, with battlements
  part(g, new THREE.BoxGeometry(2.4, 1.0, 0.5), C.violetLight, [0, 1.7, -0.85]);
  part(g, new THREE.BoxGeometry(2.5, 0.1, 0.56), C.gold, [0, 2.2, -0.85]);
  for (let k = -2; k <= 2; k++) part(g, new THREE.BoxGeometry(0.34, 0.3, 0.5), C.violetLight, [k * 0.5, 2.4, -0.85]);
  for (const x of [-0.6, 0.6]) part(g, new THREE.BoxGeometry(0.2, 0.34, 0.06), 0xffd36b, [x, 1.75, -0.58], [0, 0, 0], [1, 1, 1], { emissive: 0xffc24a, emissiveIntensity: 0.7 });
  // a tower on each shoulder
  for (const s of [-1, 1]) {
    part(g, new THREE.CylinderGeometry(0.28, 0.32, 0.8, 8), C.violetLight, [s * 0.85, 2.1, -0.1]);
    part(g, new THREE.CylinderGeometry(0.36, 0.3, 0.12, 8), C.gold, [s * 0.85, 2.55, -0.1]);
    for (let k = 0; k < 4; k++) {
      const a = (k / 4) * Math.PI * 2 + 0.4;
      part(g, new THREE.BoxGeometry(0.12, 0.14, 0.12), C.gold, [s * 0.85 + Math.cos(a) * 0.3, 2.68, -0.1 + Math.sin(a) * 0.3]);
    }
  }
  // flag with a bug sign on the wall
  part(g, new THREE.CylinderGeometry(0.03, 0.03, 0.9, 5), C.goldDark, [0, 2.95, -0.85]);
  const flag = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.38), new THREE.MeshStandardMaterial({ color: C.violetDark, side: THREE.DoubleSide, flatShading: true }));
  flag.position.set(0.3, 3.2, -0.85);
  g.add(flag);
  part(g, ico(0.09, 1), RED, [0.3, 3.2, -0.82], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.9 });
  g.userData.anim.push((time) => { flag.rotation.y = Math.sin(time * 3) * 0.25; });
  return g;
}

// ---- 4. The Countdown Scorpion: the stinger is a screen counting down to zero
function countdown() {
  const g = newFigure();
  scorpionBody(g);
  const { tip, dir } = tail(g, { ledge: true });
  const t = tipGroup(g, tip, dir);
  const canvas = document.createElement('canvas');
  canvas.width = 128; canvas.height = 128;
  const ctx = canvas.getContext('2d');
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  let last = -1;
  const draw = (n) => {
    ctx.fillStyle = '#14182b'; ctx.fillRect(0, 0, 128, 128);
    ctx.strokeStyle = '#d1495b'; ctx.lineWidth = 8; ctx.strokeRect(4, 4, 120, 120);
    ctx.fillStyle = n === 0 ? '#ff4a5c' : '#ffd36b';
    ctx.font = 'bold 96px Consolas, monospace'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(String(n), 64, 70);
    tex.needsUpdate = true;
  };
  draw(3);
  const screen = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.7, 0.2), new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: 0.6 }));
  screen.position.set(0, 0.35, 0);
  screen.rotation.y = 0;
  t.add(screen);
  part(t, new THREE.ConeGeometry(0.14, 0.7, 5), C.gold, [0, 0.95, 0]);
  const warn = part(g, ico(0.14, 1), RED, [0.0, 3.95, -0.45], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 1 });
  part(g, new THREE.CylinderGeometry(0.1, 0.16, 0.14, 8), C.goldDark, [0, 3.78, -0.45]);
  g.userData.anim.push((time) => {
    const n = 3 - (Math.floor(time) % 4);
    if (n !== last) { last = n; draw(n); }
    screen.lookAt(screen.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 0, 1)));
    warn.material.emissiveIntensity = (time % 1) < 0.5 ? 1.2 : 0.15;
  });
  const sign = canvasTex(128, 96, (c, w, h) => {
    c.fillStyle = '#14182b'; c.fillRect(0, 0, w, h);
    c.strokeStyle = '#d1495b'; c.lineWidth = 6; c.strokeRect(3, 3, w - 6, h - 6);
    c.fillStyle = '#ff4a5c'; c.font = 'bold 30px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillText('DAY 0', w / 2, h / 2 + 2);
  });
  const plate = new THREE.Mesh(new THREE.BoxGeometry(0.76, 0.5, 0.08), new THREE.MeshStandardMaterial({ map: sign, flatShading: true }));
  plate.position.set(0, 1.4, 0.72);
  plate.rotation.x = -0.12;
  plate.castShadow = true;
  g.add(plate);
  return g;
}

export const DESIGNS = [
  {
    name: 'The Glowing-Tail Scorpion',
    text: 'A big armoured scorpion with gold shoulder plates and large snapping claws. His tail curls over his head and ends in a glowing red stinger that drips. Classic, powerful and the easiest to read from far away.',
    build: glowTail,
  },
  {
    name: 'The Exploit Scorpion',
    text: 'His stinger is a gold skeleton key with a red jewel, and four broken padlocks float around him. A "0day" plate on his chest. It shows what a zero-day is: a key that opens a door nobody knew was weak.',
    build: exploit,
  },
  {
    name: 'The Fortress Scorpion',
    text: 'Castle walls with lit windows and battlements grow on his back, with a tower on each shoulder and a flag with a red bug sign. He is the Bug Fortress itself, so the chapter and the boss are one picture.',
    build: fortress,
  },
  {
    name: 'The Countdown Scorpion',
    text: 'His stinger is a small screen counting 3, 2, 1, 0 with a blinking red warning light above him and a "DAY 0" plate on his chest. Gold light runs along the tail. It feels like a bomb about to go off, the most tense of the four.',
    build: countdown,
  },
];
