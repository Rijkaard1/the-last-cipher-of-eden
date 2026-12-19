// The Pop-up Fly: a small flying enemy that appears for a few seconds in Time Attack and Survival.
// Shooting or touching it gives a quick extra question. The name comes from the pop-up windows of a web page.
// Smaller than the mini-bosses and with ONE red eye, like the Byte Spider. Four low-poly design options.
import * as THREE from 'three';
import { C, part, limb, ico, newFigure, marker } from './lowpoly.js';

export { marker };

export const META = {
  title: 'The Pop-up Fly: design options (low-poly 3D)',
  heading: 'The Pop-up Fly',
  intro: 'A small flying enemy that "pops up" for a few seconds in Time Attack and Survival. Catch it for a quick extra question. The name comes from the pop-up windows of a web page. One red eye like the Byte Spider. Drag a figure to turn it. The size check below shows the Coder as a grey figure. Chosen on 18 December 2026: design 3, The Bubble Fly.',
  chosen: 3,
  camera: { dist: 7.0, targetY: 1.5 },
  foot: 'Chosen: design 3, The Bubble Fly.',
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

// Head with one big red eye and the fast glassy wings.
function flyHead(g, [x, y, z], { wings = true, wingY = 0.35, size = 1 } = {}) {
  part(g, ico(0.3 * size, 1), C.violet, [x, y, z], [0, 0, 0], [1.1, 0.95, 1]);
  const e = part(g, ico(0.15 * size, 1), RED, [x, y + 0.02, z + 0.26 * size], [0, 0, 0], [1, 1.1, 0.6], { emissive: RED, emissiveIntensity: 0.8 });
  part(g, ico(0.045 * size, 0), C.white, [x + 0.05 * size, y + 0.08 * size, z + 0.33 * size]);
  part(g, new THREE.BoxGeometry(0.32 * size, 0.06, 0.06), C.violetDark, [x, y + 0.2 * size, z + 0.22 * size], [0, 0, 0.12]);
  for (const s of [-1, 1]) {
    limb(g, [x + s * 0.1, y + 0.25 * size, z], [x + s * 0.25, y + 0.55 * size, z + 0.1], 0.02, 0.015, C.goldDark, 4);
    part(g, ico(0.035, 0), C.gold, [x + s * 0.25, y + 0.57 * size, z + 0.1]);
  }
  g.userData.anim.push((t) => { e.material.emissiveIntensity = 0.7 + Math.sin(t * 4) * 0.3; });
  if (wings) {
    const ws = [-1, 1].map((s) => {
      const w = new THREE.Group();
      w.position.set(x + s * 0.12, y - 0.3 * size + wingY, z - 0.25);
      part(w, ico(0.42 * size, 1), C.cream, [s * 0.38, 0.1, 0], [0, 0, s * -0.45], [0.5, 1.0, 0.04], { transparent: true, opacity: 0.55 });
      g.add(w);
      return { w, s };
    });
    g.userData.anim.push((t) => { ws.forEach(({ w, s }) => { w.rotation.y = s * (0.3 + Math.sin(t * 30) * 0.45); }); });
  }
  return e;
}

// ---- 1. The Window Fly: a browser window for a body
function windowFly() {
  const g = newFigure();
  const win = new THREE.Group();
  win.position.set(0, 1.25, -0.1);
  part(win, new THREE.BoxGeometry(1.2, 0.9, 0.08), C.cream);
  part(win, new THREE.BoxGeometry(1.2, 0.18, 0.1), C.blue, [0, 0.36, 0.01]);
  [C.red, C.gold, 0x7f93ff].forEach((col, k) => part(win, ico(0.04, 0), col, [-0.5 + k * 0.1, 0.36, 0.07]));
  const close = part(win, new THREE.BoxGeometry(0.14, 0.12, 0.04), C.red, [0.5, 0.36, 0.07]);
  const mark = canvasTex(128, 96, (c, w, h) => {
    c.fillStyle = '#e8e2cf'; c.fillRect(0, 0, w, h);
    c.fillStyle = '#c9a24b'; c.font = 'bold 76px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('?', w / 2, h / 2 + 4);
  });
  const body = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.62), new THREE.MeshStandardMaterial({ map: mark }));
  body.position.set(0, -0.1, 0.045);
  win.add(body);
  g.add(win);
  flyHead(g, [0, 1.95, 0.05], { wingY: 0.1 });
  for (const s of [-1, 1]) {
    limb(g, [s * 0.35, 0.8, 0.0], [s * 0.45, 0.35, 0.15], 0.04, 0.03, C.violetDark, 4);
    part(g, ico(0.06, 0), C.gold, [s * 0.45, 0.32, 0.17]);
  }
  g.userData.anim.push((t) => { win.rotation.z = Math.sin(t * 2) * 0.05; close.material.emissive = new THREE.Color(RED); close.material.emissiveIntensity = (t % 1.2) < 0.2 ? 0.9 : 0; });
  return g;
}

// ---- 2. The Banner Fly: carries a flashing "star" sign, like an advertisement
function bannerFly() {
  const g = newFigure();
  part(g, ico(0.34, 1), C.violet, [0, 1.15, 0], [0, 0, 0], [0.9, 1.15, 0.9]);
  for (const y of [1.05, 1.2]) part(g, new THREE.TorusGeometry(0.3, 0.03, 4, 10), C.gold, [0, y, 0], [Math.PI / 2, 0, 0]);
  flyHead(g, [0, 1.65, 0.05]);
  for (const s of [-1, 1]) limb(g, [s * 0.3, 1.3, 0.05], [s * 0.55, 1.65, 0.25], 0.05, 0.04, C.violetLight);
  const star = canvasTex(256, 256, (c, w, h) => {
    c.translate(128, 128);
    c.fillStyle = '#c9a24b'; c.beginPath();
    for (let k = 0; k < 20; k++) { const r = k % 2 ? 78 : 122, a = (k / 20) * Math.PI * 2 - Math.PI / 2; c.lineTo(Math.cos(a) * r, Math.sin(a) * r); }
    c.closePath(); c.fill();
    c.fillStyle = '#d1495b'; c.beginPath(); c.arc(0, 0, 66, 0, 7); c.fill();
    c.fillStyle = '#e8e2cf'; c.font = 'bold 100px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('?', 0, 6);
  });
  const sign = new THREE.Group();
  sign.position.set(0, 2.55, 0.25);
  part(sign, new THREE.CylinderGeometry(0.025, 0.025, 0.7, 5), C.goldDark, [0, -0.6, 0]);
  const board = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.1), new THREE.MeshBasicMaterial({ map: star, transparent: true, side: THREE.DoubleSide }));
  sign.add(board);
  g.add(sign);
  limb(g, [0.55, 1.65, 0.25], [0.02, 1.95, 0.25], 0.03, 0.03, C.violetLight);
  g.userData.anim.push((t) => { const k = 1 + Math.sin(t * 6) * 0.08; sign.scale.set(k, k, 1); sign.rotation.z = Math.sin(t * 3) * 0.06; });
  return g;
}

// ---- 3. The Bubble Fly: a fly inside a soap bubble that pops and comes back
function bubbleFly() {
  const g = newFigure();
  part(g, ico(0.3, 1), C.violet, [0, 1.35, 0], [0, 0, 0], [0.9, 1.15, 0.9]);
  part(g, new THREE.TorusGeometry(0.27, 0.03, 4, 10), C.gold, [0, 1.35, 0], [Math.PI / 2, 0, 0]);
  flyHead(g, [0, 1.8, 0.05], { wingY: 0.12 });
  const bubble = part(g, ico(0.95, 2), 0xbfd0ff, [0, 1.5, 0], [0, 0, 0], [1, 1, 1], { transparent: true, opacity: 0.22, emissive: 0x7f93ff, emissiveIntensity: 0.25 });
  const shine = part(g, ico(0.12, 1), C.white, [-0.5, 1.95, 0.55], [0, 0, 0], [1.4, 0.7, 0.5], { transparent: true, opacity: 0.8 });
  const q = canvasTex(96, 96, (c) => { c.fillStyle = '#ffd36b'; c.font = 'bold 80px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.shadowColor = '#ffd36b'; c.shadowBlur = 12; c.fillText('?', 48, 52); });
  const mark = new THREE.Sprite(new THREE.SpriteMaterial({ map: q, transparent: true, depthWrite: false }));
  mark.scale.set(0.38, 0.38, 1);
  mark.position.set(0.55, 2.2, 0.3);
  g.add(mark);
  const shards = [];
  for (let k = 0; k < 14; k++) shards.push({ m: part(g, ico(0.05, 0), 0xbfd0ff, [0, 1.5, 0], [0, 0, 0], [1, 1, 1], { transparent: true, opacity: 0.8 }), a: (k / 14) * Math.PI * 2, e: (k % 3) * 0.5 - 0.5 });
  g.userData.anim.push((t) => {
    const f = (t % 4) / 4;
    const popped = f > 0.8 && f < 0.92;
    bubble.visible = !popped && f < 0.92 || f >= 0.92;
    bubble.scale.setScalar(f >= 0.92 ? 0.3 + (f - 0.92) / 0.08 * 0.7 : 1 + Math.sin(t * 3) * 0.03);
    shine.visible = bubble.visible;
    const pf = (f - 0.8) / 0.12;
    shards.forEach(({ m, a, e }) => {
      m.visible = popped;
      if (popped) { m.position.set(Math.cos(a) * (0.9 + pf * 0.7), 1.5 + e * (0.5 + pf * 0.5), Math.sin(a) * (0.9 + pf * 0.7)); m.material.opacity = 0.9 * (1 - pf); }
    });
  });
  return g;
}

// ---- 4. The Notification Fly: a golden bell body with a red "1" badge
function notificationFly() {
  const g = newFigure();
  const bell = new THREE.Group();
  bell.position.set(0, 1.9, 0);
  const prof = [[0.08, 0], [0.18, -0.1], [0.34, -0.4], [0.46, -0.8], [0.58, -0.95], [0.6, -1.05]].map(([r, y]) => new THREE.Vector2(r, y));
  const lathe = new THREE.Mesh(new THREE.LatheGeometry(prof, 10), new THREE.MeshStandardMaterial({ color: C.gold, flatShading: true, roughness: 0.6, side: THREE.DoubleSide }));
  lathe.castShadow = true;
  bell.add(lathe);
  part(bell, new THREE.TorusGeometry(0.6, 0.05, 4, 12), C.goldDark, [0, -1.05, 0], [Math.PI / 2, 0, 0]);
  const clapper = part(bell, ico(0.12, 1), C.goldDark, [0, -1.1, 0]);
  part(bell, new THREE.TorusGeometry(0.1, 0.025, 4, 8), C.goldDark, [0, 0.1, 0]);
  g.add(bell);
  // the notification badge
  const badge = canvasTex(96, 96, (c, w, h) => {
    c.fillStyle = '#d1495b'; c.beginPath(); c.arc(48, 48, 44, 0, 7); c.fill();
    c.strokeStyle = '#e8e2cf'; c.lineWidth = 6; c.stroke();
    c.fillStyle = '#e8e2cf'; c.font = 'bold 64px Consolas, monospace'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('1', 48, 52);
  });
  const b = new THREE.Mesh(new THREE.CircleGeometry(0.22, 16), new THREE.MeshBasicMaterial({ map: badge, transparent: true }));
  b.position.set(0.5, 2.1, 0.45);
  g.add(b);
  // the fly sits on top of the bell
  part(g, ico(0.26, 1), C.violet, [0, 2.0, 0.0], [0, 0, 0], [0.9, 0.7, 0.9]);
  flyHead(g, [0, 2.4, 0.1], { wingY: 0.15, size: 0.9 });
  const rings = [0, 1].map(() => part(g, new THREE.TorusGeometry(0.4, 0.02, 4, 16, Math.PI * 0.6), C.gold, [0, 0, 0], [0, 0, 0], [1, 1, 1], { transparent: true, opacity: 0.8 }));
  g.userData.anim.push((t) => {
    bell.rotation.z = Math.sin(t * 9) * 0.22;
    clapper.position.x = Math.sin(t * 9 + 1) * 0.15;
    b.scale.setScalar(1 + Math.max(0, Math.sin(t * 4)) * 0.25);
    rings.forEach((r, k) => { const f = (t * 1.1 + k * 0.5) % 1; r.position.set(0.6 + f * 0.5, 1.4, 0.2); r.rotation.z = -0.3 - k * 0.5; r.scale.setScalar(0.6 + f * 0.8); r.material.opacity = 0.8 * (1 - f); });
  });
  return g;
}

export const DESIGNS = [
  {
    name: 'The Window Fly',
    text: 'A fly whose body is a small browser window: blue title bar, three coloured dots, a red close button that blinks, and a big "?" inside. It is the exact picture of a pop-up window, with a head and wings added.',
    build: windowFly,
  },
  {
    name: 'The Banner Fly',
    text: 'A small violet fly carrying a flashing gold starburst sign with a red "?" on a stick, like an advertisement. It looks the loudest and the easiest to spot in a busy scene, which suits something that appears for only a few seconds.',
    build: bannerFly,
  },
  {
    name: 'The Bubble Fly',
    text: 'A fly inside a shiny soap bubble with a floating "?". Every few seconds the bubble pops into little pieces and forms again. It suggests "pop" in a gentle way, and shooting the bubble is a natural game action.',
    build: bubbleFly,
  },
  {
    name: 'The Notification Fly',
    text: 'A fly sitting on a swinging golden bell with a red "1" badge that pulses, and sound waves rising from it. It is the picture of a notification, and the bell also suggests a sound cue for the game.',
    build: notificationFly,
  },
];
