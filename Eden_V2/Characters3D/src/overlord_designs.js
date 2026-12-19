// The Overlord (final boss): four NEW low-poly design options. The 2D design is shown in the corner for comparison.
// Three red eyes (the family rule), violet and gold, a crown, eight legs. Calm, proud and cold; he never shouts.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';
import { spiderLegs, redEye, fangs, RED } from './spider.js';

export { marker };

export const META = {
  title: 'The Overlord: new design options (low-poly 3D)',
  heading: 'The Overlord',
  intro: 'The master of every Bug and the final boss. He wrote the broken program that guards the cage. These are four new designs, different from the 2D Overlord (shown in the corner). All have three red eyes, a crown, violet and gold, and eight legs, and all are much larger than a Byte Spider. Drag a figure to turn it. Chosen on 18 December 2026: design 1, The Spider King.',
  chosen: 1,
  camera: { dist: 19.5, targetY: 2.6 },
  floor: 5.2,
  reference: 'boss.svg',
  foot: 'Chosen: design 1, The Spider King.',
};

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// Three red eyes in a row: a big one in the middle and two angry ones at the sides, with heavy brows.
function threeEyes(g, [x, y, z], k = 1, socket = true) {
  redEye(g, [x, y, z], 0.3 * k, { socket });
  for (const s of [-1, 1]) {
    redEye(g, [x + s * 0.72 * k, y - 0.08 * k, z - 0.12 * k], 0.19 * k, { socket });
    part(g, new THREE.BoxGeometry(0.62 * k, 0.1 * k, 0.1 * k), 0x1a1230, [x + s * 0.72 * k, y + 0.2 * k, z - 0.02 * k], [0, 0, s * -0.4]);
  }
  part(g, new THREE.BoxGeometry(0.62 * k, 0.09 * k, 0.1 * k), 0x1a1230, [x, y + 0.42 * k, z + 0.02 * k]);
}

function crown(g, [x, y, z], r = 0.9, h = 1.1, n = 7) {
  const c = new THREE.Group();
  c.position.set(x, y, z);
  part(c, new THREE.CylinderGeometry(r, r * 0.9, h * 0.35, 14, 1, true), C.gold, [0, 0, 0], [0, 0, 0], [1, 1, 1], { side: THREE.DoubleSide });
  part(c, new THREE.TorusGeometry(r * 0.95, h * 0.05, 4, 14), C.goldDark, [0, -h * 0.17, 0], [Math.PI / 2, 0, 0]);
  for (let k = 0; k < n; k++) {
    const a = (k / n) * Math.PI * 2, tall = k % 2 ? 0.7 : 1;
    part(c, new THREE.ConeGeometry(r * 0.15, h * tall, 4), C.gold, [Math.cos(a) * r * 0.92, h * 0.18 + h * tall * 0.5, Math.sin(a) * r * 0.92]);
    part(c, ico(r * 0.09, 0), RED, [Math.cos(a) * r * 0.92, h * 0.18 + h * tall, Math.sin(a) * r * 0.92], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.7 });
  }
  g.add(c);
  return c;
}

const BIG_LEGS = { y: 1.6, rx: 0.95, zs: [-0.85, -0.28, 0.28, 0.85], reach: 3.2, up: 1.7, thick: 0.16, spread: 0.45, swing: 0.08 };

// ---- 1. The Spider King: dome abdomen with gold stripes, a tall crown, a halo of circuits
function king() {
  const g = newFigure();
  part(g, ico(1.5, 1), 0x2a2040, [0, 2.2, -1.2], [0, 0, 0], [1.1, 0.9, 1.05]);
  for (const [y, r, col] of [[3.15, 1.0, C.gold], [2.95, 1.3, RED], [2.6, 1.55, C.gold]]) part(g, new THREE.TorusGeometry(r, 0.05, 4, 16), col, [0, y, -1.2], [Math.PI / 2 - 0.35, 0, 0]);
  part(g, ico(1.05, 1), C.violet, [0, 1.8, 0.6], [0, 0, 0], [1.15, 0.95, 1]);
  part(g, new THREE.TorusGeometry(1.05, 0.08, 4, 14), C.gold, [0, 1.3, 0.6], [Math.PI / 2, 0, 0], [1.1, 1, 1]);
  threeEyes(g, [0, 1.95, 1.55]);
  fangs(g, [0, 1.15, 1.45], 0.28, 0.3);
  crown(g, [0, 3.15, 0.55], 0.85, 1.15, 7);
  // the halo: a big ring of circuits behind him
  const halo = new THREE.Group();
  halo.position.set(0, 2.6, -2.4);
  part(halo, new THREE.TorusGeometry(3.0, 0.09, 5, 28), C.gold);
  part(halo, new THREE.TorusGeometry(2.4, 0.04, 4, 28), C.goldDark);
  for (let k = 0; k < 12; k++) {
    const a = (k / 12) * Math.PI * 2;
    part(halo, new THREE.ConeGeometry(0.12, k % 2 ? 0.5 : 0.8, 4), C.gold, [Math.cos(a) * 3.1, Math.sin(a) * 3.1, 0], [0, 0, a - Math.PI / 2]);
    part(halo, ico(0.07, 0), RED, [Math.cos(a) * 2.4, Math.sin(a) * 2.4, 0], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.8 });
  }
  g.add(halo);
  spiderLegs(g, { ...BIG_LEGS, spikes: true });
  g.userData.anim.push((t) => { halo.rotation.z = t * 0.15; });
  return g;
}

// ---- 2. The Server Tyrant: a rack of servers with three screens for eyes and an antenna crown
function tyrant() {
  const g = newFigure();
  const body = new THREE.Group();
  body.position.set(0, 2.6, 0);
  part(body, new THREE.BoxGeometry(2.6, 3.0, 1.9), 0x1d1733);
  part(body, new THREE.BoxGeometry(2.7, 0.14, 2.0), C.gold, [0, 1.5, 0]);
  part(body, new THREE.BoxGeometry(2.7, 0.14, 2.0), C.gold, [0, -1.5, 0]);
  // front: drive bays and lights
  for (let r = 0; r < 4; r++) {
    part(body, new THREE.BoxGeometry(2.2, 0.3, 0.06), 0x2e3763, [0, -0.2 - r * 0.38, 0.97]);
    for (let k = 0; k < 6; k++) part(body, new THREE.BoxGeometry(0.1, 0.1, 0.05), (k + r) % 3 === 0 ? RED : 0xffd36b, [-0.9 + k * 0.18, -0.2 - r * 0.38, 1.0], [0, 0, 0], [1, 1, 1], { emissive: (k + r) % 3 === 0 ? RED : 0xffd36b, emissiveIntensity: 0.9 });
  }
  // the three eyes are three round screens
  const eyes = [];
  for (const [x, y, rr] of [[0, 0.75, 0.42], [-0.8, 0.7, 0.28], [0.8, 0.7, 0.28]]) {
    part(body, new THREE.CylinderGeometry(rr * 1.3, rr * 1.3, 0.1, 16), C.cream, [x, y, 0.98], [Math.PI / 2, 0, 0]);
    part(body, new THREE.CylinderGeometry(rr, rr, 0.12, 16), C.navy, [x, y, 1.0], [Math.PI / 2, 0, 0]);
    eyes.push(part(body, ico(rr * 0.7, 1), RED, [x, y, 1.08], [0, 0, 0], [1, 1, 0.5], { emissive: RED, emissiveIntensity: 0.9 }));
    part(body, ico(rr * 0.2, 0), C.white, [x + rr * 0.25, y + rr * 0.3, 1.18]);
  }
  for (const s of [-1, 1]) part(body, new THREE.BoxGeometry(0.7, 0.09, 0.09), 0x1a1230, [s * 0.8, 1.05, 1.0], [0, 0, s * -0.4]);
  // a grin of keyboard keys
  for (let k = 0; k < 9; k++) part(body, new THREE.BoxGeometry(0.2, 0.16, 0.12), C.cream, [-0.88 + k * 0.22, -1.25 + (k % 2) * 0.04, 1.0]);
  // fans on the sides
  const fans = [];
  for (const s of [-1, 1]) {
    const f = new THREE.Group();
    f.position.set(s * 1.32, 0.1, 0.1);
    f.rotation.y = s * Math.PI / 2;
    part(f, new THREE.TorusGeometry(0.62, 0.06, 4, 14), C.gold);
    for (let k = 0; k < 4; k++) part(f, new THREE.BoxGeometry(0.5, 0.16, 0.03), C.violetLight, [0, 0, 0.02], [0, 0, (k * Math.PI) / 4]);
    part(f, ico(0.12, 1), C.gold);
    body.add(f);
    fans.push(f);
  }
  // antenna crown
  for (let k = -3; k <= 3; k++) {
    const h = 0.9 + (3 - Math.abs(k)) * 0.35;
    part(body, new THREE.CylinderGeometry(0.04, 0.05, h, 5), C.gold, [k * 0.33, 1.6 + h / 2, -0.1]);
    part(body, ico(0.1, 1), RED, [k * 0.33, 1.65 + h, -0.1], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.9 });
  }
  part(body, new THREE.TorusGeometry(0.7, 0.05, 4, 14, Math.PI), C.gold, [0, 2.9, -0.1], [0.3, 0, 0]);
  g.add(body);
  // cables hang from the back
  for (const [x, ph] of [[-0.8, 0], [0, 1], [0.8, 2]]) {
    for (let k = 0; k < 4; k++) limb(g, [x + Math.sin(ph + k) * 0.12, 1.4 - k * 0.3, -1.05 - k * 0.12], [x + Math.sin(ph + k + 1) * 0.12, 1.1 - k * 0.3, -1.17 - k * 0.12], 0.07, 0.07, C.navy, 5);
  }
  spiderLegs(g, { y: 1.4, rx: 1.3, zs: [-0.6, -0.2, 0.2, 0.6], reach: 3.1, up: 1.5, thick: 0.19, spread: 0.45, swing: 0.07, color: 0x2a2040, spikes: true });
  g.userData.anim.push((t) => { fans.forEach((f) => { f.children.forEach((c, i) => { if (i > 0 && i < 5) c.rotation.z = (i - 1) * Math.PI / 4 + t * 6; }); }); eyes.forEach((e) => { e.material.emissiveIntensity = 0.7 + Math.sin(t * 3) * 0.3; }); });
  return g;
}

// ---- 3. The Warlord: gold plate armour, a horned helm with a crown crest, a war banner
function warlord() {
  const g = newFigure();
  // armoured abdomen: stacked plates
  for (let k = 0; k < 5; k++) {
    const y = 1.6 + k * 0.45, r = 1.55 - Math.abs(k - 1.5) * 0.28;
    part(g, new THREE.CylinderGeometry(r * 0.85, r, 0.5, 12), k % 2 ? C.goldDark : C.violetDark, [0, y, -1.4], [0.5, 0, 0], [1.1, 1, 1.3]);
    part(g, new THREE.TorusGeometry(r * 0.95, 0.05, 4, 14), C.gold, [0, y + 0.2, -1.4], [Math.PI / 2 + 0.5, 0, 0], [1.1, 1.3, 1]);
  }
  part(g, ico(1.1, 1), C.violet, [0, 1.8, 0.4], [0, 0, 0], [1.2, 0.95, 1]);
  // the helm: a gold dome with a dark visor that holds three glowing eyes
  part(g, new THREE.SphereGeometry(1.0, 12, 8, 0, Math.PI * 2, 0, Math.PI * 0.6), C.goldDark, [0, 2.1, 0.75], [0, 0, 0], [1.1, 1, 1.1]);
  part(g, new THREE.BoxGeometry(1.9, 0.5, 0.2), 0x120c20, [0, 1.95, 1.62]);
  const eyes = [];
  for (const x of [-0.6, 0, 0.6]) eyes.push(part(g, new THREE.BoxGeometry(x === 0 ? 0.4 : 0.3, 0.2, 0.1), RED, [x, 1.95, 1.74], [0, 0, x * -0.3], [1, 1, 1], { emissive: RED, emissiveIntensity: 1 }));
  for (const s of [-1, 1]) {
    part(g, new THREE.ConeGeometry(0.2, 1.3, 5), C.cream, [s * 1.0, 2.85, 0.6], [0, 0, -s * 0.5]);
    part(g, new THREE.ConeGeometry(0.1, 0.5, 4), C.cream, [s * 1.45, 3.45, 0.6], [0, 0, -s * 0.9]);
  }
  crown(g, [0, 3.1, 0.75], 0.55, 0.95, 5);
  fangs(g, [0, 1.35, 1.5], 0.3, 0.32);
  // shoulder plates and a war banner
  for (const s of [-1, 1]) {
    part(g, ico(0.62, 1), C.gold, [s * 1.25, 1.95, 0.2], [0, 0, 0], [1, 0.75, 1]);
    for (const dz of [-0.2, 0.2]) part(g, new THREE.ConeGeometry(0.12, 0.6, 5), C.goldDark, [s * 1.45, 2.4, 0.2 + dz], [0, 0, -s * 0.5]);
  }
  part(g, new THREE.CylinderGeometry(0.06, 0.06, 5.2, 6), C.goldDark, [1.9, 3.0, -1.6]);
  const flagTex = canvasTex(128, 96, (c, w, h) => {
    c.fillStyle = '#3a2d52'; c.fillRect(0, 0, w, h); c.strokeStyle = '#c9a24b'; c.lineWidth = 8; c.strokeRect(4, 4, w - 8, h - 8);
    c.fillStyle = '#e8e2cf'; c.beginPath(); c.arc(64, 48, 24, 0, 7); c.fill(); c.fillStyle = '#d1495b'; c.beginPath(); c.arc(64, 48, 14, 0, 7); c.fill(); c.fillStyle = '#14182b'; c.beginPath(); c.arc(64, 48, 6, 0, 7); c.fill();
  });
  const flag = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 1.35), new THREE.MeshStandardMaterial({ map: flagTex, side: THREE.DoubleSide }));
  flag.position.set(2.75, 4.7, -1.6);
  g.add(flag);
  spiderLegs(g, { ...BIG_LEGS, spikes: true, joint: C.gold, color: 0x2a2040 });
  g.userData.anim.push((t) => { flag.rotation.y = Math.sin(t * 2.4) * 0.22; eyes.forEach((e) => { e.material.emissiveIntensity = 0.8 + Math.sin(t * 3) * 0.3; }); });
  return g;
}

// ---- 4. The Broken Program: a cracked golden body that glows red from inside, a floating crown, code fragments
function broken() {
  const g = newFigure();
  const core = part(g, ico(0.9, 1), RED, [0, 2.2, 0], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 1.2 });
  // the body is made of separate shards with a gap between them, so the red light shows through
  const shards = [];
  const dirs = [[0, 1, 0], [1, 0.4, 0.4], [-1, 0.4, 0.4], [0.5, -0.3, 1], [-0.5, -0.3, 1], [0, 0.4, -1], [1, -0.3, -0.5], [-1, -0.3, -0.5]];
  dirs.forEach((d, k) => {
    const v = new THREE.Vector3(...d).normalize();
    const m = part(g, new THREE.IcosahedronGeometry(0.95, 0), k % 2 ? C.gold : C.goldDark, v.clone().multiplyScalar(0.55).add(new THREE.Vector3(0, 2.2, 0)).toArray(), [k, k * 0.7, 0], [1.0, 0.75, 0.9]);
    m.userData.base = m.position.clone(); m.userData.dir = v;
    shards.push(m);
  });
  const head = new THREE.Group();
  head.position.set(0, 2.7, 1.4);
  part(head, ico(0.8, 1), C.violet, [0, 0, 0], [0, 0, 0], [1.2, 0.95, 1]);
  g.add(head);
  threeEyes(g, [0, 2.78, 2.14], 1.0);
  fangs(g, [0, 2.15, 2.0], 0.26, 0.28);
  // a crown that floats above him, no longer on his head
  const cr = crown(g, [0, 4.4, 0.9], 0.8, 1.0, 7);
  cr.rotation.z = 0.12;
  // crack lines on the head
  for (const [x, y, a] of [[0.3, 3.2, 0.5], [-0.35, 3.0, -0.6]]) part(g, new THREE.BoxGeometry(0.05, 0.6, 0.03), RED, [x, y, 1.7], [0, 0, a], [1, 1, 1], { emissive: RED, emissiveIntensity: 1 });
  spiderLegs(g, { ...BIG_LEGS, y: 1.7, color: 0x2a2040, joint: C.goldDark });
  // pixels rise from the feet
  const px = [];
  for (let k = 0; k < 26; k++) px.push(part(g, new THREE.BoxGeometry(0.14, 0.14, 0.14), k % 3 ? C.violetLight : C.gold, [0, 0, 0], [0, 0, 0], [1, 1, 1], { transparent: true, opacity: 0.9 }));
  // floating words of broken code
  const words = ['null', 'NaN', 'undefined', 'error', '???', 'void'].map((w) => {
    const tex = canvasTex(256, 64, (c, W, H) => { c.fillStyle = '#ff6a7a'; c.shadowColor = '#ff4a5c'; c.shadowBlur = 10; c.font = 'bold 40px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(w, W / 2, H / 2); });
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
    s.scale.set(1.5, 0.38, 1);
    g.add(s);
    return s;
  });
  g.userData.anim.push((t) => {
    core.material.emissiveIntensity = 1.0 + Math.sin(t * 2.2) * 0.4;
    shards.forEach((m, k) => { m.position.copy(m.userData.base).addScaledVector(m.userData.dir, 0.12 + Math.sin(t * 1.4 + k) * 0.1); m.rotation.x += 0.003; });
    cr.position.y = 4.4 + Math.sin(t * 1.6) * 0.15; cr.rotation.y = t * 0.5;
    words.forEach((w, k) => { const a = t * 0.5 + (k * Math.PI * 2) / 6; w.position.set(Math.cos(a) * 3.8, 3.4 + Math.sin(t + k) * 0.4, Math.sin(a) * 2.6); });
    px.forEach((p, k) => { const f = (t * 0.3 + k / 26) % 1; const side = k % 2 ? 1 : -1; p.position.set(side * (2.4 + (k % 5) * 0.25), 0.1 + f * 2.2, (k % 4 - 1.5) * 0.7); p.material.opacity = 0.9 * (1 - f); p.rotation.set(f * 6, f * 4, 0); });
  });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Spider King',
    text: 'A king of spiders: a dark dome back with gold and red stripes, a violet armoured head with a tall gold crown set with red jewels, three red eyes, big fangs and spiked legs. A huge slowly turning ring of gold circuits stands behind him like a halo. Regal and the closest to the 2D Overlord.',
    build: king,
  },
  {
    name: 'The Server Tyrant',
    text: 'His body is a tall rack of servers with drive bays and blinking lights. Three round screens with red pupils are his eyes, a row of keyboard keys is his grin, fans turn on his sides and a crown of gold antennae rises from the top. Mechanical legs, cables hanging behind. The coldest and most technical.',
    build: tyrant,
  },
  {
    name: 'The Warlord',
    text: 'A spider general in gold plate armour: a stack of armoured back plates, a horned helm with a crown on top, a dark visor with three glowing red eye slits, gold shoulder plates with spikes and a war banner with a red eye. The most warlike.',
    build: warlord,
  },
  {
    name: 'The Broken Program',
    text: 'A body of golden shards with a glowing red core showing through the gaps, three red eyes, a crown floating above his head, and broken words (null, NaN, undefined, error, ???, void) circling round him. Pixels rise from his feet. It suits a boss who "wrote a broken program", and it supports the optional First Bug twist.',
    build: broken,
  },
];
