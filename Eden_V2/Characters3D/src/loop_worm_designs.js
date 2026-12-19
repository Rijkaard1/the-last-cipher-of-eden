// The Loop Worm: mini-boss of chapter 2 (The River of Loops). Four low-poly design options.
// A worm whose body forms a loop: it never stops going round. Family of the Byte Spider (violet, gold, red eyes),
// two red eyes like every mini-boss.
import * as THREE from 'three';
import { C, part, ico, newFigure, marker } from './lowpoly.js';

export { marker };

export const META = {
  title: 'The Loop Worm: design options (low-poly 3D)',
  heading: 'The Loop Worm',
  intro: 'The second general of the Overlord, guarding the River of Loops (chapter 2). His twist: the questions are about loops that repeat, and the timer restarts once. Drag a figure to turn it. Same palette as the Byte Spider, two red eyes. Chosen on 18 December 2026: design 2, The Coil Serpent.',
  chosen: 2,
  camera: { dist: 11.5, targetY: 1.9 },
  floor: 2.9,
  foot: 'Chosen: design 2, The Coil Serpent.',
};

const RED = 0xff4a5c;
const Z = new THREE.Vector3(0, 0, 1);

// ---- shared parts
// A chain of round segments along a list of points. Radius comes from fr(t), t = 0 head ... 1 tail.
function chain(g, pts, fr, { band = true } = {}) {
  const segs = [];
  pts.forEach((p, k) => {
    const t = k / (pts.length - 1);
    const r = fr(t);
    const m = part(g, ico(r, 1), k % 2 ? C.violetLight : C.violet, p.pos.toArray());
    segs.push({ m, k });
    if (band) {
      const b = part(g, new THREE.TorusGeometry(r * 0.92, 0.03, 4, 10), C.gold, p.pos.toArray());
      b.quaternion.setFromUnitVectors(Z, p.tan);
      b.userData.follow = m;
    }
  });
  return segs;
}

function ringPoints(n, R, cx, cy, a0, span) {
  const pts = [];
  for (let k = 0; k < n; k++) {
    const a = ((a0 + (span * k) / (n - 1)) * Math.PI) / 180;
    pts.push({ pos: new THREE.Vector3(cx + R * Math.cos(a), cy + R * Math.sin(a), 0), tan: new THREE.Vector3(-Math.sin(a), Math.cos(a), 0) });
  }
  return pts;
}

// Head seen from the side, looking right (+x). Both red eyes are on the side we see.
function sideHead(g, pos, rot = 0) {
  const h = new THREE.Group();
  h.position.copy(pos);
  h.rotation.z = rot;
  part(h, ico(0.56, 1), C.violet, [0, 0.05, 0], [0, 0, 0], [1.2, 1, 1]);
  part(h, ico(0.4, 1), C.violetDark, [0.35, -0.22, 0], [0, 0, 0], [1.3, 0.55, 0.9]);
  part(h, new THREE.TorusGeometry(0.5, 0.035, 4, 10), C.gold, [-0.25, 0.05, 0], [0, Math.PI / 2, 0]);
  const eyes = [[0.3, 0.2, 0.4, 0.14], [0.0, 0.33, 0.44, 0.11]].map(([x, y, z, r]) => {
    const e = part(h, ico(r, 1), RED, [x, y, z], [0, 0, 0], [1, 1.2, 0.6], { emissive: RED, emissiveIntensity: 0.7 });
    part(h, ico(r * 0.3, 0), C.white, [x + r * 0.35, y + r * 0.4, z + r * 0.5]);
    return e;
  });
  part(h, new THREE.BoxGeometry(0.38, 0.07, 0.07), C.violetDark, [0.18, 0.52, 0.42], [0, 0, -0.25]);
  for (const x of [0.55, 0.78]) part(h, new THREE.ConeGeometry(0.05, 0.2, 4), C.cream, [x, -0.04, 0.12], [0, 0, 0]);
  for (const x of [0.55, 0.78]) part(h, new THREE.ConeGeometry(0.05, 0.2, 4), C.cream, [x, -0.04, -0.12], [0, 0, 0]);
  g.add(h);
  g.userData.anim.push((t) => { eyes.forEach((e) => { e.material.emissiveIntensity = 0.65 + Math.sin(t * 3) * 0.2; }); });
  return h;
}

// Head seen from the front.
function frontHead(g, pos) {
  const h = new THREE.Group();
  h.position.copy(pos);
  part(h, ico(0.58, 1), C.violet, [0, 0, 0], [0, 0, 0], [1.1, 1, 1]);
  part(h, new THREE.TorusGeometry(0.5, 0.035, 4, 10), C.gold, [0, 0.0, 0], [Math.PI / 2, 0, 0]);
  const eyes = [-1, 1].map((s) => {
    const e = part(h, ico(0.15, 1), RED, [s * 0.25, 0.14, 0.46], [0, 0, 0], [1, 1.2, 0.6], { emissive: RED, emissiveIntensity: 0.7 });
    part(h, ico(0.045, 0), C.white, [s * 0.25 + 0.05, 0.22, 0.53]);
    part(h, new THREE.BoxGeometry(0.3, 0.07, 0.07), C.violetDark, [s * 0.25, 0.37, 0.48], [0, 0, s * 0.35]);
    part(h, new THREE.ConeGeometry(0.06, 0.25, 4), C.cream, [s * 0.15, -0.38, 0.4], [Math.PI, 0, 0]);
    return e;
  });
  part(h, ico(0.25, 1), C.violetDark, [0, -0.28, 0.35], [0, 0, 0], [1.3, 0.5, 0.7]);
  g.add(h);
  g.userData.anim.push((t) => { eyes.forEach((e) => { e.material.emissiveIntensity = 0.65 + Math.sin(t * 3) * 0.2; }); });
  return h;
}

function tailTip(g, pos, dir) {
  const c = part(g, new THREE.ConeGeometry(0.16, 0.5, 6), C.gold, pos.toArray());
  c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().normalize());
}

function ripple(g, segs, speed = 3, k0 = 0.55) {
  const base = segs.map((s) => s.m.scale.clone());
  g.userData.anim.push((t) => {
    segs.forEach((s, i) => { s.m.scale.copy(base[i]).multiplyScalar(1 + 0.1 * Math.sin(t * speed - i * k0)); });
  });
}

// ---- 1. The Ouroboros Worm
function ouroboros() {
  const g = newFigure();
  const R = 1.4, cx = 0, cy = 1.95;
  const pts = ringPoints(20, R, cx, cy, 90, 338);
  const segs = chain(g, pts, (t) => 0.44 - 0.26 * t);
  sideHead(g, new THREE.Vector3(pts[0].pos.x - 0.1, pts[0].pos.y + 0.05, 0));
  const last = pts[pts.length - 1];
  tailTip(g, last.pos.clone().add(new THREE.Vector3(0.18, 0.12, 0)), new THREE.Vector3(0.7, 0.6, 0));
  // arrow marks showing the direction of the loop
  for (const a of [210, 330]) {
    const r = (a * Math.PI) / 180;
    const m = part(g, new THREE.ConeGeometry(0.1, 0.24, 3), C.gold, [Math.cos(r) * (R - 0.62), cy + Math.sin(r) * (R - 0.62), 0]);
    m.rotation.z = r + Math.PI;
  }
  ripple(g, segs);
  return g;
}

// ---- 2. The Coil Serpent
function coilSerpent() {
  const g = newFigure();
  const n = 60;
  const pts = [];
  for (let k = 0; k < n; k++) {
    const a = k * 0.3;
    const R = 0.95;
    const y = 0.4 + k * 0.042;
    pts.push({
      pos: new THREE.Vector3(Math.sin(a) * R, y, Math.cos(a) * R),
      tan: new THREE.Vector3(Math.cos(a) * R, 0.042 / 0.3, -Math.sin(a) * R).normalize(),
    });
  }
  const segs = chain(g, pts, (t) => 0.1 + 0.2 * Math.sin(Math.PI * Math.min(1, t * 1.1)), { band: false });
  // reverse so the thick middle is wide; tail thin at the bottom, neck rising into the head
  const top = pts[n - 1].pos;
  const neck = [new THREE.Vector3(top.x * 0.6, top.y + 0.3, top.z * 0.6 + 0.2), new THREE.Vector3(0, top.y + 0.6, 0.75)];
  neck.forEach((p, i) => part(g, ico(0.36 - i * 0.02, 1), i % 2 ? C.violetLight : C.violet, p.toArray()));
  frontHead(g, new THREE.Vector3(0, top.y + 0.95, 0.85));
  part(g, new THREE.ConeGeometry(0.1, 0.4, 5), C.gold, [pts[0].pos.x + 0.1, 0.3, pts[0].pos.z], [0.6, 0, 0.6]);
  // a golden loop symbol floating above the coil
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.04, 4, 12, Math.PI * 1.6), new THREE.MeshStandardMaterial({ color: C.gold, flatShading: true, emissive: C.gold, emissiveIntensity: 0.4 }));
  ring.position.set(1.5, 2.6, 0);
  g.add(ring);
  const tri = part(ring, new THREE.ConeGeometry(0.1, 0.2, 3), C.gold, [0.22, 0, 0], [0, 0, -Math.PI / 2 + 0.3]);
  g.userData.anim.push((t) => { ring.rotation.z = -t * 1.2; });
  ripple(g, segs, 3, 0.5);
  return g;
}

// ---- 3. The Infinity Worm
function infinityWorm() {
  const g = newFigure();
  const n = 34, a = 2.15, cy = 2.0;
  const pts = [];
  const at = (t) => {
    const d = 1 + Math.sin(t) ** 2;
    return new THREE.Vector3((a * Math.cos(t)) / d, cy + (a * Math.sin(t) * Math.cos(t)) / d * 1.1, 0.32 * Math.sin(t));
  };
  const t0 = 0.45, t1 = Math.PI * 2 - 0.35;
  for (let k = 0; k < n; k++) {
    const t = t0 + ((t1 - t0) * k) / (n - 1);
    const p = at(t), q = at(t + 0.01);
    pts.push({ pos: p, tan: q.clone().sub(p).normalize() });
  }
  const segs = chain(g, pts, (t) => 0.4 - 0.2 * t);
  const hd = pts[0];
  const h = sideHead(g, hd.pos.clone().add(new THREE.Vector3(0.15, 0.1, 0.1)), 0.7);
  h.scale.setScalar(0.95);
  tailTip(g, pts[n - 1].pos.clone().add(new THREE.Vector3(0.3, -0.05, 0)), new THREE.Vector3(1, 0.3, 0));
  // glowing infinity trail behind him
  const glow = [];
  for (let k = 0; k < 40; k++) {
    glow.push(part(g, ico(0.045, 0), C.gold, [0, 0, -0.35], [0, 0, 0], [1, 1, 1], { emissive: C.gold, emissiveIntensity: 1, transparent: true, opacity: 0.8 }));
  }
  g.userData.anim.push((t) => {
    glow.forEach((m, k) => {
      const q = at(((k / 40) * Math.PI * 2 + t * 0.8) % (Math.PI * 2));
      m.position.set(q.x, q.y, -0.3 - 0.1);
    });
  });
  ripple(g, segs, 3, 0.45);
  // a small stand so he does not float
  part(g, new THREE.CylinderGeometry(0.15, 0.35, 0.9, 6), C.goldDark, [0, 0.45, 0]);
  part(g, new THREE.CylinderGeometry(0.45, 0.5, 0.1, 8), C.gold, [0, 0.05, 0]);
  return g;
}

// ---- 4. The Clockwork Worm
function clockwork() {
  const g = newFigure();
  const R = 1.4, cx = 0, cy = 1.95;
  const pts = ringPoints(18, R, cx, cy, 90, 335);
  pts.forEach((p, k) => {
    const t = k / (pts.length - 1);
    const r = 0.42 - 0.2 * t;
    const m = part(g, new THREE.CylinderGeometry(r, r, 0.44, 10), k % 2 ? C.gold : C.violet, p.pos.toArray());
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), p.tan);
    for (let q = 0; q < 6; q++) {
      const a = (q / 6) * Math.PI * 2;
      const tooth = part(g, new THREE.BoxGeometry(0.09, 0.1, 0.1), k % 2 ? C.goldDark : C.violetLight, [0, 0, 0]);
      const local = new THREE.Vector3(Math.cos(a) * (r + 0.03), 0, Math.sin(a) * (r + 0.03));
      local.applyQuaternion(m.quaternion);
      tooth.position.copy(p.pos).add(local);
      tooth.quaternion.copy(m.quaternion);
    }
  });
  sideHead(g, new THREE.Vector3(pts[0].pos.x - 0.1, pts[0].pos.y + 0.05, 0));
  const last = pts[pts.length - 1];
  tailTip(g, last.pos.clone().add(new THREE.Vector3(0.18, 0.12, 0)), new THREE.Vector3(0.7, 0.6, 0));
  // a wind-up key on his back
  part(g, new THREE.CylinderGeometry(0.04, 0.04, 0.5, 5), C.goldDark, [-0.2, cy + R + 0.25, 0]);
  part(g, new THREE.TorusGeometry(0.16, 0.04, 4, 8), C.gold, [-0.2, cy + R + 0.58, 0]);
  // the clock inside the loop: the timer that restarts once
  part(g, new THREE.CylinderGeometry(0.95, 0.95, 0.08, 24), C.navy, [0, cy, -0.12], [Math.PI / 2, 0, 0]);
  part(g, new THREE.TorusGeometry(0.95, 0.04, 4, 24), C.gold, [0, cy, -0.08]);
  for (let k = 0; k < 12; k++) {
    const a = (k / 12) * Math.PI * 2;
    part(g, new THREE.BoxGeometry(0.05, k % 3 ? 0.1 : 0.18, 0.04), C.cream, [Math.sin(a) * 0.82, cy + Math.cos(a) * 0.82, -0.06], [0, 0, -a]);
  }
  const minute = new THREE.Group(), hour = new THREE.Group();
  minute.position.set(0, cy, -0.03); hour.position.set(0, cy, -0.02);
  part(minute, new THREE.BoxGeometry(0.07, 0.72, 0.04), C.gold, [0, 0.33, 0]);
  part(hour, new THREE.BoxGeometry(0.1, 0.48, 0.04), C.cream, [0, 0.22, 0]);
  g.add(minute, hour);
  part(g, ico(0.1, 1), RED, [0, cy, 0.0], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.6 });
  g.userData.anim.push((t) => { minute.rotation.z = -t * 1.5; hour.rotation.z = -t * 0.125; });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Ouroboros Worm',
    text: 'A segmented violet worm bent into a ring, biting its own tail. Gold bands on every segment, red eyes, and a wave of movement that runs round the ring. The clearest picture of "a loop" and the simplest to model.',
    build: ouroboros,
  },
  {
    name: 'The Coil Serpent',
    text: 'A serpent coiled like a spring, thick in the middle, with a head that looks down at you from the top. A small golden "repeat" arrow circles beside him. Good height and a strong outline from far away.',
    build: coilSerpent,
  },
  {
    name: 'The Infinity Worm',
    text: 'A worm that forms a figure eight, the infinity sign, with golden light running round the path behind him. It shows the "never ends" idea of an endless loop and looks the most magical.',
    build: infinityWorm,
  },
  {
    name: 'The Clockwork Worm',
    text: 'A ring of gear-shaped segments with a wind-up key on his back and a clock face inside the loop, its hands turning. The clock is the chapter twist, "the timer restarts once", made visible.',
    build: clockwork,
  },
];
