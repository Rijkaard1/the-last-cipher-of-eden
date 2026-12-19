// The Byte Spider (the common Bug): four NEW low-poly design options. The 2D design is shown in the corner for
// comparison. One red eye (the family rule), violet and gold, eight legs, a menacing but formal voice.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';
import { spiderLegs, redEye, fangs, RED } from './spider.js';

export { marker };

export const META = {
  title: 'The Byte Spider: new design options (low-poly 3D)',
  heading: 'The Byte Spider',
  intro: 'The common Bug: it hangs on gates, drops on its web when the player answers wrongly, and crawls into the cage. These are four new designs, different from the round 2D spider (shown in the corner). All have one red eye, violet and gold, and eight legs. Drag a figure to turn it. Chosen on 18 December 2026: design 2, The Web Weaver.',
  chosen: 2,
  camera: { dist: 9.6, targetY: 1.55 },
  floor: 2.8,
  reference: 'bug.svg',
  foot: 'Chosen: design 2, The Web Weaver.',
};

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ---- 1. The Chip Spider: a processor chip with pins, a single eye lens in the middle
function chipSpider() {
  const g = newFigure();
  const body = new THREE.Group();
  body.position.set(0, 0.95, 0);
  body.rotation.x = 0.45;
  part(body, new THREE.BoxGeometry(1.05, 0.26, 1.05), C.violetDark);
  part(body, new THREE.BoxGeometry(0.88, 0.05, 0.88), C.violet, [0, 0.15, 0]);
  for (const [w, d, x, z] of [[0.92, 0.04, 0, 0.46], [0.92, 0.04, 0, -0.46], [0.04, 0.92, 0.46, 0], [0.04, 0.92, -0.46, 0]]) part(body, new THREE.BoxGeometry(w, 0.03, d), C.gold, [x, 0.18, z]);
  for (const [x1, z1, x2, z2] of [[-0.4, -0.3, -0.18, -0.3], [-0.18, -0.3, -0.18, -0.12], [0.4, -0.3, 0.18, -0.3], [0.18, -0.3, 0.18, -0.12], [-0.4, 0.3, -0.2, 0.3], [0.4, 0.3, 0.2, 0.3]]) {
    const len = Math.hypot(x2 - x1, z2 - z1);
    part(body, new THREE.BoxGeometry(Math.abs(x2 - x1) || 0.03, 0.02, Math.abs(z2 - z1) || 0.03), C.gold, [(x1 + x2) / 2, 0.185, (z1 + z2) / 2]);
  }
  for (let k = 0; k < 6; k++) for (const s of [-1, 1]) part(body, new THREE.BoxGeometry(0.16, 0.05, 0.07), C.gold, [s * 0.6, -0.04, -0.4 + k * 0.16]);
  part(body, new THREE.CylinderGeometry(0.26, 0.26, 0.06, 14), C.cream, [0, 0.2, 0]);
  const eye = part(body, ico(0.18, 1), RED, [0, 0.28, 0], [0, 0, 0], [1, 0.7, 1], { emissive: RED, emissiveIntensity: 0.9 });
  part(body, ico(0.05, 0), C.white, [0.07, 0.36, 0.03]);
  const tex = canvasTex(64, 32, (c, w, h) => { c.fillStyle = '#c9a24b'; c.font = 'bold 22px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('</>', w / 2, h / 2); });
  const label = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.15), new THREE.MeshBasicMaterial({ map: tex, transparent: true }));
  label.rotation.x = -Math.PI / 2; label.position.set(0.0, 0.19, -0.33);
  body.add(label);
  fangs(body, [0, -0.1, 0.55], 0.14, 0.12);
  g.add(body);
  spiderLegs(g, { y: 0.9, rx: 0.5, reach: 1.25, up: 0.6, thick: 0.055, color: C.violetDark });
  g.userData.anim.push((t) => { eye.material.emissiveIntensity = 0.7 + Math.sin(t * 3) * 0.3; });
  return g;
}

// ---- 2. The Web Weaver: hangs on a gold thread and sways, long thin legs, an hourglass mark
function webWeaver() {
  const outer = newFigure();
  const pivot = new THREE.Group();
  pivot.position.set(0, 4.6, 0);
  const inner = newFigure();
  inner.position.set(0, -2.7, 0);
  pivot.add(inner);
  outer.add(pivot);
  part(inner, new THREE.CylinderGeometry(0.018, 0.018, 2.6, 4), C.gold, [0, 1.45, -0.3]);
  part(inner, ico(0.5, 1), C.violet, [0, 0.0, -0.5], [0, 0, 0], [0.9, 0.9, 1.4]);
  const hour = new THREE.Shape([new THREE.Vector2(-0.2, 0.22), new THREE.Vector2(0.2, 0.22), new THREE.Vector2(0, 0), new THREE.Vector2(0.2, -0.22), new THREE.Vector2(-0.2, -0.22), new THREE.Vector2(0, 0)]);
  const mark = new THREE.Mesh(new THREE.ShapeGeometry(hour), new THREE.MeshStandardMaterial({ color: C.gold, emissive: C.gold, emissiveIntensity: 0.5, side: THREE.DoubleSide }));
  mark.rotation.x = -Math.PI / 2; mark.position.set(0, 0.46, -0.5);
  inner.add(mark);
  for (const z of [-0.2, -0.5, -0.8]) part(inner, new THREE.TorusGeometry(0.36 - Math.abs(z + 0.5) * 0.2, 0.02, 4, 10), C.gold, [0, 0, z], [0, 0, 0], [1, 1, 1]);
  part(inner, ico(0.32, 1), C.violetDark, [0, 0.02, 0.22], [0, 0, 0], [1.05, 1, 1]);
  redEye(inner, [0, 0.08, 0.5], 0.17);
  fangs(inner, [0, -0.17, 0.5], 0.1, 0.09);
  for (const s of [-1, 1]) limb(inner, [s * 0.1, -0.1, 0.45], [s * 0.2, -0.3, 0.62], 0.04, 0.03, C.cream, 4);
  spiderLegs(inner, { y: 0.0, rx: 0.3, zs: [-0.5, -0.2, 0.1, 0.4], reach: 1.9, up: 0.95, floor: -1.35, thick: 0.045, spread: 0.3, swing: 0.08 });
  outer.userData.anim.push((t) => { inner.userData.anim.forEach((a) => a(t)); pivot.rotation.z = Math.sin(t * 1.3) * 0.09; pivot.rotation.x = Math.sin(t * 0.9) * 0.04; });
  return outer;
}

// ---- 3. The Bulb Spider: a glowing glass bulb for a body, with a circuit inside
function bulbSpider() {
  const g = newFigure();
  const bulb = part(g, ico(0.62, 2), 0xffc24a, [0, 1.0, -0.4], [0, 0, 0], [1, 1, 1.05], { transparent: true, opacity: 0.7, emissive: 0xffb020, emissiveIntensity: 1.1 });
  for (const [dx, dz] of [[-0.25, -0.1], [0.2, -0.3], [0, 0.1]]) {
    part(g, new THREE.BoxGeometry(0.34, 0.03, 0.03), C.violetDark, [dx, 1.0 + dz * 0.4, -0.4 + dz], [0, 0, dx * 2]);
    part(g, ico(0.04, 0), C.violetDark, [dx + 0.17, 1.0 + dz * 0.4, -0.4 + dz]);
  }
  part(g, ico(0.12, 1), C.red, [0, 1.0, -0.4], [0, 0, 0], [1, 1, 1], { emissive: RED, emissiveIntensity: 0.6, transparent: true, opacity: 0.8 });
  for (const [r, y] of [[0.5, 0.65], [0.3, 0.45]]) part(g, new THREE.TorusGeometry(r, 0.05, 4, 12), C.violetDark, [0, y, -0.4], [Math.PI / 2, 0, 0]);
  part(g, new THREE.CylinderGeometry(0.2, 0.3, 0.2, 8), C.violetDark, [0, 0.5, -0.4]);
  part(g, ico(0.34, 1), C.violet, [0, 0.8, 0.32], [0, 0, 0], [1.05, 0.95, 1]);
  redEye(g, [0, 0.86, 0.6], 0.19);
  part(g, new THREE.BoxGeometry(0.34, 0.07, 0.07), C.violetDark, [0, 1.07, 0.58], [0, 0, 0.1]);
  fangs(g, [0, 0.63, 0.62], 0.11, 0.1);
  spiderLegs(g, { y: 0.8, rx: 0.4, reach: 1.3, up: 0.75, thick: 0.065, color: C.violetDark });
  g.userData.anim.push((t) => { bulb.material.emissiveIntensity = 0.7 + Math.sin(t * 2.4) * 0.25 + (Math.sin(t * 17) > 0.96 ? 0.5 : 0); });
  return g;
}

// ---- 4. The Cable Spider: a small router for a body, cables with plugs for legs, one camera-lens eye
function cableSpider() {
  const g = newFigure();
  part(g, new THREE.BoxGeometry(0.95, 0.4, 0.8), C.violetDark, [0, 0.95, 0]);
  part(g, new THREE.BoxGeometry(0.97, 0.06, 0.82), C.gold, [0, 1.05, 0]);
  for (let k = 0; k < 5; k++) part(g, new THREE.BoxGeometry(0.06, 0.06, 0.04), k % 2 ? 0xffd36b : RED, [-0.3 + k * 0.15, 0.88, 0.41], [0, 0, 0], [1, 1, 1], { emissive: k % 2 ? 0xffd36b : RED, emissiveIntensity: 0.9 });
  for (const s of [-1, 1]) {
    limb(g, [s * 0.35, 1.15, -0.2], [s * 0.5, 1.7, -0.3], 0.03, 0.03, C.gold, 4);
    part(g, ico(0.06, 0), C.cream, [s * 0.5, 1.72, -0.3]);
  }
  part(g, new THREE.CylinderGeometry(0.27, 0.27, 0.16, 12), C.navy, [0, 1.0, 0.42], [Math.PI / 2, 0, 0]);
  part(g, new THREE.TorusGeometry(0.27, 0.035, 4, 12), C.cream, [0, 1.0, 0.5]);
  const lens = part(g, ico(0.17, 1), RED, [0, 1.0, 0.5], [0, 0, 0], [1, 1, 0.6], { emissive: RED, emissiveIntensity: 0.9 });
  part(g, ico(0.05, 0), C.white, [0.07, 1.07, 0.6]);
  fangs(g, [0, 0.77, 0.45], 0.11, 0.11);
  // eight cable legs with plugs; the plugs sparkle
  const plugs = [];
  for (const s of [-1, 1]) [-0.3, -0.1, 0.1, 0.3].forEach((z, i) => {
    const fan = (i - 1.5) * 0.45;
    const P = [[s * 0.48, 0.95, z], [s * 0.95, 1.3, z + fan * 0.3], [s * 1.35, 0.55, z + fan * 0.9], [s * 1.5, 0.12, z + fan * 1.5]];
    for (let k = 0; k < 3; k++) limb(g, P[k], P[k + 1], 0.045, 0.04, C.navy, 5);
    const plug = new THREE.Group();
    plug.position.set(...P[3]);
    part(plug, new THREE.BoxGeometry(0.14, 0.1, 0.2), C.gold, [0, 0.02, 0.0]);
    part(plug, new THREE.BoxGeometry(0.09, 0.05, 0.12), C.cream, [0, 0.0, 0.14]);
    g.add(plug);
    plugs.push(plug);
  });
  // a loose cable tail ending in a spark
  const tail = [[0, 0.95, -0.4], [0, 1.0, -0.8], [0, 0.7, -1.1], [0, 0.35, -1.25]];
  for (let k = 0; k < 3; k++) limb(g, tail[k], tail[k + 1], 0.04, 0.035, C.navy, 5);
  const spark = part(g, ico(0.08, 1), 0xffd36b, tail[3], [0, 0, 0], [1, 1, 1], { emissive: 0xffd36b, emissiveIntensity: 1 });
  g.userData.anim.push((t) => {
    spark.scale.setScalar(0.6 + Math.abs(Math.sin(t * 12)) * 0.9);
    plugs.forEach((p, k) => { p.rotation.y = Math.sin(t * 5 + k) * 0.25; });
    lens.material.emissiveIntensity = 0.7 + Math.sin(t * 3) * 0.3;
  });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Chip Spider',
    text: 'A processor chip for a body: a gold frame, circuit lines, rows of gold pins on both sides and a single red eye in a cream socket in the middle, with a small </> sign. Eight thin wire legs. Square and mechanical, very different from the round 2D spider.',
    build: chipSpider,
  },
  {
    name: 'The Web Weaver',
    text: 'A slim spider that hangs from a gold thread and sways, with very long legs, a gold hourglass mark on its back and one big red eye. It is the clearest picture of the spider that "drops down on its web" when you answer wrongly.',
    build: webWeaver,
  },
  {
    name: 'The Bulb Spider',
    text: 'A glowing glass bulb is its body, with a circuit and a red core inside, and a small violet head with one red eye. It lights up and flickers. It is a creature that lures the player, and it matches the light theme of Nibble.',
    build: bulbSpider,
  },
  {
    name: 'The Cable Spider',
    text: 'A small router for a body with blinking lights and two antennae, one red camera-lens eye, eight cables for legs that end in gold plugs and a loose tail cable that sparks. It looks like a bug that crawled out of a computer.',
    build: cableSpider,
  },
];
