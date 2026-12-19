// Shared parts for the spiders: eight jointed legs that walk or sway, and eyes.
import * as THREE from 'three';
import { C, part, limb, ico } from './lowpoly.js';

export const RED = 0xff4a5c;

// Eight legs: four on each side. Each hip group swings a little. y = height of the hips, rx = how far from the
// middle the hips are, reach = how far the foot lands, up = how high the knee rises, thick = leg thickness.
export function spiderLegs(g, { y = 0.9, rx = 0.45, zs = [-0.45, -0.15, 0.15, 0.45], reach = 1.3, up = 0.8, floor = 0.04, thick = 0.07,
  color = C.violetDark, joint = C.gold, spread = 0.35, swing = 0.12, spikes = false } = {}) {
  const hips = [];
  for (const s of [-1, 1]) {
    zs.forEach((z, i) => {
      const h = new THREE.Group();
      h.position.set(s * rx, y, z);
      const fan = (i - (zs.length - 1) / 2) * spread;
      const kx = s * reach * 0.5, ky = up, kz = fan * 0.8;
      const fx = s * reach, fy = floor - y, fz = fan * 1.6;
      limb(h, [0, 0, 0], [kx, ky, kz], thick, thick * 0.85, color, 5);
      limb(h, [kx, ky, kz], [fx, fy, fz], thick * 0.85, thick * 0.45, color, 5);
      part(h, ico(thick * 1.5, 0), joint, [kx, ky, kz]);
      part(h, ico(thick * 1.3, 0), joint, [fx, fy + 0.02, fz], [0, 0, 0], [1.2, 0.7, 1.2]);
      if (spikes) part(h, new THREE.ConeGeometry(thick * 0.9, thick * 4, 4), C.goldDark, [kx, ky + thick * 2.2, kz]);
      g.add(h);
      hips.push({ h, ph: (i + (s > 0 ? 1 : 0)) % 2, base: h.rotation.y });
    });
  }
  g.userData.anim.push((t) => { hips.forEach(({ h, ph }) => { h.rotation.y = Math.sin(t * 5 + ph * Math.PI) * swing; }); });
  return hips;
}

// One red eye with a highlight, optionally in a cream socket.
export function redEye(g, [x, y, z], r = 0.2, { socket = true, tilt = 0 } = {}) {
  if (socket) part(g, ico(r * 1.45, 1), C.cream, [x, y, z - r * 0.1], [0, 0, 0], [1, 1, 0.5]);
  const e = part(g, ico(r, 1), RED, [x, y, z + r * 0.15], [0, 0, 0], [1, 1.05, 0.6], { emissive: RED, emissiveIntensity: 0.8 });
  part(g, ico(r * 0.4, 1), C.navy, [x - r * 0.05, y - r * 0.05, z + r * 0.45], [0, 0, 0], [1, 1.1, 0.5]);
  part(g, ico(r * 0.22, 0), C.white, [x + r * 0.3, y + r * 0.32, z + r * 0.55]);
  g.userData.anim.push((t) => { e.material.emissiveIntensity = 0.7 + Math.sin(t * 3 + x * 4) * 0.25; });
  return e;
}

export function fangs(g, [x, y, z], size = 0.12, gap = 0.1) {
  for (const s of [-1, 1]) part(g, new THREE.ConeGeometry(size * 0.45, size * 2.4, 4), C.cream, [x + s * gap, y, z], [Math.PI, 0, 0]);
}
