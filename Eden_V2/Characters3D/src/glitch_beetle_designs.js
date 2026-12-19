// The Glitch Beetle: a regular enemy that patrols the 3D world. If it sees the player, a question starts.
// Smaller than the mini-bosses and with ONE red eye, like the Byte Spider (Spider 1 eye, mini-boss 2, Overlord 3).
// Four low-poly design options.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';

export { marker };

export const META = {
  title: 'The Glitch Beetle: design options (low-poly 3D)',
  heading: 'The Glitch Beetle',
  intro: 'A regular enemy that walks a path in the 3D world. If it catches the player, or sees him, a question starts. Smaller than the mini-bosses, with one red eye like the Byte Spider. Drag a figure to turn it. The size check below shows the Coder as a grey figure. Chosen on 18 December 2026: design 2, The Pixel Beetle.',
  chosen: 2,
  camera: { dist: 5.8, targetY: 0.85 },
  foot: 'Chosen: design 2, The Pixel Beetle.',
};

const RED = 0xff4a5c;

// One big red eye on the front (+z) with an angry brow. Returns the eye mesh.
function eye(g, pos, r = 0.17) {
  const e = part(g, ico(r, 1), RED, pos, [0, 0, 0], [1, 1.1, 0.6], { emissive: RED, emissiveIntensity: 0.7 });
  part(g, ico(r * 0.3, 0), C.white, [pos[0] + r * 0.35, pos[1] + r * 0.4, pos[2] + r * 0.45]);
  part(g, new THREE.BoxGeometry(r * 2.2, 0.06, 0.06), C.violetDark, [pos[0], pos[1] + r * 1.2, pos[2] - 0.02], [0, 0, 0.12]);
  g.userData.anim.push((t) => { e.material.emissiveIntensity = 0.65 + Math.sin(t * 4) * 0.25; });
  return e;
}

// Six legs that walk: hip groups swing in turns.
function legs(g, { y = 0.5, spread = 0.45, color = C.violetDark, z0 = -0.4, dz = 0.4 } = {}) {
  const hips = [];
  for (const s of [-1, 1]) {
    for (let i = 0; i < 3; i++) {
      const h = new THREE.Group();
      h.position.set(s * spread * 0.7, y, z0 + i * dz);
      limb(h, [0, 0, 0], [s * 0.35, 0.1, 0], 0.06, 0.05, color, 5);
      limb(h, [s * 0.35, 0.1, 0], [s * 0.55, -y + 0.05, 0.05], 0.05, 0.035, color, 5);
      part(h, ico(0.06, 0), C.gold, [s * 0.55, -y + 0.04, 0.05]);
      g.add(h);
      hips.push({ h, ph: (i + (s > 0 ? 1 : 0)) % 2 });
    }
  }
  g.userData.anim.push((t) => { hips.forEach(({ h, ph }) => { h.rotation.y = Math.sin(t * 8 + ph * Math.PI) * 0.35; h.position.y = y + Math.max(0, Math.sin(t * 8 + ph * Math.PI)) * 0.05; }); });
}

function head(g, z = 0.62, y = 0.62) {
  part(g, ico(0.3, 1), C.violet, [0, y, z], [0, 0, 0], [1.1, 0.9, 1]);
  for (const s of [-1, 1]) {
    limb(g, [s * 0.12, y - 0.14, z + 0.22], [s * 0.3, y - 0.2, z + 0.5], 0.05, 0.03, C.cream, 4);
    limb(g, [s * 0.3, y - 0.2, z + 0.5], [s * 0.12, y - 0.24, z + 0.66], 0.03, 0.02, C.cream, 4);
    limb(g, [s * 0.12, y + 0.22, z + 0.05], [s * 0.3, y + 0.55, z + 0.15], 0.025, 0.02, C.goldDark, 4);
    part(g, ico(0.045, 0), C.gold, [s * 0.3, y + 0.57, z + 0.15]);
  }
}

// ---- 1. The Scarab Patrol: a glitchy double image of the shell
function scarab() {
  const g = newFigure();
  legs(g);
  part(g, ico(0.62, 1), C.violet, [0, 0.82, -0.05], [0, 0, 0], [1, 0.78, 1.25]);
  part(g, new THREE.BoxGeometry(0.04, 0.02, 1.4), C.gold, [0, 1.3, -0.05], [0.0, 0, 0], [1, 1, 1]);
  for (const [x, z] of [[0.3, -0.35], [-0.3, -0.35], [0.38, 0.1], [-0.38, 0.1]]) {
    part(g, new THREE.BoxGeometry(0.28, 0.025, 0.04), C.gold, [x, 1.18 - Math.abs(x) * 0.25, z]);
    part(g, ico(0.04, 0), C.gold, [x * 1.5, 1.14 - Math.abs(x) * 0.3, z]);
  }
  part(g, new THREE.TorusGeometry(0.58, 0.03, 4, 12), C.gold, [0, 0.8, 0.12], [0, 0, 0], [1, 0.8, 1]);
  head(g);
  eye(g, [0, 0.7, 0.92]);
  // glitch: a translucent copy of the shell that flickers to one side
  const ghost = part(g, ico(0.62, 1), 0x7f93ff, [0.12, 0.86, -0.05], [0, 0, 0], [1, 0.78, 1.25], { transparent: true, opacity: 0.3, emissive: 0x7f93ff, emissiveIntensity: 0.5 });
  g.userData.anim.push((t) => { const on = Math.sin(t * 13) > 0.55 || Math.sin(t * 5.3) > 0.9; ghost.visible = on; ghost.position.x = 0.12 * Math.sign(Math.sin(t * 3)); });
  return g;
}

// ---- 2. The Pixel Beetle: built from cubes, a few of them flicker out of place
function pixelBeetle() {
  const g = newFigure();
  const u = 0.2;
  const loose = [];
  let seed = 11;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  for (let x = -3; x <= 3; x++) for (let z = -4; z <= 3; z++) for (let y = 0; y <= 3; y++) {
    const inside = (x / 3.2) ** 2 + (z / 4.2) ** 2 + (y / 3.2) ** 2 <= 1;
    const edge = (x / 3.2) ** 2 + (z / 4.2) ** 2 + (y / 3.2) ** 2 > 0.62;
    if (!inside || !edge) continue;
    const col = y === 3 && x === 0 ? C.gold : rnd() < 0.18 ? C.violetLight : rnd() < 0.08 ? C.gold : C.violet;
    const m = part(g, new THREE.BoxGeometry(u * 0.95, u * 0.95, u * 0.95), col, [x * u, 0.55 + y * u, z * u - 0.05]);
    if (rnd() < 0.08) loose.push({ m, p: m.position.clone(), ph: rnd() * 6 });
  }
  for (let x = -1; x <= 1; x++) for (let y = 0; y <= 1; y++) part(g, new THREE.BoxGeometry(u * 0.95, u * 0.95, u * 0.95), C.violet, [x * u, 0.62 + y * u, 0.78]);
  for (const s of [-1, 1]) for (let k = 0; k < 3; k++) part(g, new THREE.BoxGeometry(u * 0.8, u * 0.8, u * 0.8), C.cream, [s * (0.12 + k * 0.1), 0.52, 1.05 + k * 0.08]);
  const e = part(g, new THREE.BoxGeometry(0.26, 0.26, 0.12), RED, [0, 0.82, 0.92], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.8 });
  part(g, new THREE.BoxGeometry(0.08, 0.08, 0.06), C.white, [0.06, 0.88, 0.99]);
  // cube legs
  const hips = [];
  for (const s of [-1, 1]) for (let i = 0; i < 3; i++) {
    const h = new THREE.Group();
    h.position.set(s * 0.5, 0.5, -0.45 + i * 0.4);
    for (let k = 0; k < 3; k++) part(h, new THREE.BoxGeometry(u * 0.8, u * 0.8, u * 0.8), C.violetDark, [s * k * u, -k * u * 0.8, 0]);
    part(h, new THREE.BoxGeometry(u * 0.8, u * 0.8, u * 0.8), C.gold, [s * 3 * u, -0.55 + 0.1, 0]);
    g.add(h);
    hips.push({ h, ph: (i + (s > 0 ? 1 : 0)) % 2 });
  }
  g.userData.anim.push((t) => {
    hips.forEach(({ h, ph }) => { h.rotation.y = Math.sin(t * 8 + ph * Math.PI) * 0.35; });
    loose.forEach(({ m, p, ph }) => { m.position.set(p.x + Math.sin(t * 3 + ph) * 0.1, p.y + Math.cos(t * 2.4 + ph) * 0.1 + 0.05, p.z); m.visible = Math.sin(t * 7 + ph) > -0.7; });
    e.material.emissiveIntensity = 0.7 + Math.sin(t * 4) * 0.3;
  });
  return g;
}

// ---- 3. The Beacon Beetle: a siren on its back and a red beam showing where it can see
function beacon() {
  const g = newFigure();
  legs(g);
  part(g, ico(0.6, 1), C.violetLight, [0, 0.8, -0.05], [0, 0, 0], [1, 0.75, 1.25]);
  part(g, new THREE.TorusGeometry(0.56, 0.035, 4, 12), C.gold, [0, 0.78, 0.05], [0, 0, 0], [1, 0.8, 1]);
  head(g);
  eye(g, [0, 0.7, 0.92]);
  // siren
  part(g, new THREE.CylinderGeometry(0.2, 0.28, 0.12, 8), C.goldDark, [0, 1.3, -0.15]);
  const dome = part(g, new THREE.SphereGeometry(0.2, 8, 5, 0, Math.PI * 2, 0, Math.PI / 2), RED, [0, 1.36, -0.15], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 1, transparent: true, opacity: 0.9 });
  const spin = new THREE.Group();
  spin.position.set(0, 1.42, -0.15);
  part(spin, new THREE.BoxGeometry(0.5, 0.03, 0.06), 0xffe0e4, [0, 0, 0], [0, 0, 0], [1, 1, 1], { emissive: 0xffffff, emissiveIntensity: 0.8 });
  g.add(spin);
  // the beam: a flat red wedge on the ground showing where the beetle sees
  const shape = new THREE.Shape([new THREE.Vector2(0, 0.9), new THREE.Vector2(-1.3, 3.6), new THREE.Vector2(1.3, 3.6)]);
  const beam = new THREE.Mesh(new THREE.ShapeGeometry(shape), new THREE.MeshBasicMaterial({ color: RED, transparent: true, opacity: 0.28, side: THREE.DoubleSide, depthWrite: false }));
  beam.rotation.x = -Math.PI / 2;
  beam.position.y = 0.03;
  g.add(beam);
  g.userData.anim.push((t) => {
    spin.rotation.y = t * 7;
    dome.material.emissiveIntensity = 0.6 + (Math.sin(t * 7) > 0 ? 0.6 : 0);
    beam.rotation.z = Math.sin(t * 0.9) * 0.35;
    beam.material.opacity = 0.2 + Math.abs(Math.sin(t * 2)) * 0.12;
  });
  return g;
}

// ---- 4. The Roller: curls into a ball and rolls along its path
function roller() {
  const g = newFigure();
  const ball = new THREE.Group();
  ball.position.set(0, 0.72, 0);
  part(ball, ico(0.7, 1), C.violet);
  for (let k = -2; k <= 2; k++) {
    const r = Math.sqrt(Math.max(0.01, 0.7 * 0.7 - (k * 0.26) ** 2));
    part(ball, new THREE.TorusGeometry(r * 1.0, 0.04, 4, 14), k % 2 ? C.gold : C.goldDark, [0, 0, k * 0.26]);
  }
  g.add(ball);
  // the face opens at the front: a dark gap with the eye in it, and two small hands
  part(g, ico(0.3, 1), C.violetDark, [0, 0.75, 0.55], [0, 0, 0], [1.1, 0.9, 0.8]);
  eye(g, [0, 0.78, 0.8], 0.15);
  for (const s of [-1, 1]) {
    part(g, ico(0.09, 1), C.violetLight, [s * 0.45, 0.35, 0.5]);
    part(g, new THREE.ConeGeometry(0.04, 0.16, 4), C.cream, [s * 0.18, 0.55, 0.78], [Math.PI, 0, 0]);
  }
  // dust behind it
  const dust = [0, 1, 2, 3, 4].map(() => part(g, ico(0.06, 0), C.cream, [0, 0, 0], [0, 0, 0], [1, 1, 1], { transparent: true, opacity: 0.6 }));
  g.userData.anim.push((t) => {
    ball.rotation.x = Math.sin(t * 3) * 0.5;
    dust.forEach((d, k) => { const f = (t * 1.4 + k / 5) % 1; d.position.set((k % 2 ? 1 : -1) * 0.25 * f, 0.1 + f * 0.4, -0.7 - f * 0.8); d.material.opacity = 0.6 * (1 - f); });
  });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Scarab Patrol',
    text: 'A round violet shell with gold circuit lines, six walking legs and one big red eye. A pale blue copy of the shell flickers beside it: the "glitch". The simplest and most readable, and cheap to animate.',
    build: scarab,
  },
  {
    name: 'The Pixel Beetle',
    text: 'The whole beetle is built from small cubes, with a few cubes that jump out of place and blink. Square red eye. It matches the pixel wings of the Glitch Moth, so the two share one look.',
    build: pixelBeetle,
  },
  {
    name: 'The Beacon Beetle',
    text: 'A light-violet beetle with a red siren spinning on its back, and a red beam on the ground that sweeps from side to side. The beam shows exactly where it can see, which is useful for the game: the player can sneak round it.',
    build: beacon,
  },
  {
    name: 'The Roller',
    text: 'A beetle that curls up into a striped ball with a gold band round it, with its eye and two small hands peeking out of the front, and a little dust cloud behind it. It rocks as if it is rolling. The cutest, and it moves differently from the other enemies.',
    build: roller,
  },
];
