// Shared parts for the human-shaped characters: the round head with its face, the robe-shaped body and the arms.
import * as THREE from 'three';
import { C, part, limb, ico } from './lowpoly.js';

export const HEAD_Y = 2.5;
export const HEAD_R = 0.64;

// A point on the face: dx and dy are from -1 to 1 across the head, z follows the curve.
export function fp(dx, dy, r = HEAD_R * 0.97) {
  const dz = Math.sqrt(Math.max(0, 1 - dx * dx - dy * dy));
  return [dx * r * 1.04, HEAD_Y + dy * r, dz * r];
}

export function addFace(g, { brow = C.white, browW = 0.26, smile = true, eyeDX = 0.36, mouth = C.ink, ears = false, lashes = false } = {}) {
  part(g, ico(HEAD_R, 1), C.skin, [0, HEAD_Y, 0], [0, 0, 0], [1.04, 0.97, 1]);
  for (const s of [-1, 1]) {
    const e = fp(s * eyeDX, 0.04);
    part(g, ico(0.075, 1), C.ink, e, [0, 0, 0], [1, 1.25, 0.6]);
    part(g, ico(0.026, 0), C.white, [e[0] + 0.02, e[1] + 0.04, e[2] + 0.04]);
    const b = fp(s * 0.62, -0.2);
    part(g, ico(0.09, 0), C.red, b, [0, 0, 0], [1, 0.7, 0.35], { transparent: true, opacity: 0.4 });
    const br = fp(s * eyeDX, 0.36);
    part(g, new THREE.BoxGeometry(browW, 0.065, 0.07), brow, [br[0], br[1], br[2] + 0.01], [0, 0, s * -0.12]);
  }
  if (ears) for (const s of [-1, 1]) part(g, ico(0.14, 1), 0xe0ad80, [s * HEAD_R * 1.04, HEAD_Y - 0.02, 0.0], [0, 0, 0], [0.7, 1, 0.8]);
  if (lashes) for (const s of [-1, 1]) {
    const e = fp(s * eyeDX, 0.04);
    part(g, new THREE.BoxGeometry(0.14, 0.025, 0.03), C.ink, [e[0] + s * 0.09, e[1] + 0.09, e[2] + 0.02], [0, 0, s * -0.7]);
  }
  const n = fp(0, -0.14);
  part(g, ico(0.075, 1), C.skinDark, [n[0], n[1], n[2] + 0.03]);
  if (smile) {
    const m = fp(0, -0.42);
    part(g, new THREE.TorusGeometry(0.09, 0.02, 4, 8, Math.PI), mouth, [m[0], m[1], m[2] + 0.01], [0, 0, Math.PI]);
  }
}

export function addBody(g, { robe, trim, belt, shoulders = robe }) {
  part(g, new THREE.CylinderGeometry(0.5, 0.85, 1.8, 8), robe, [0, 1.05, 0]);
  part(g, new THREE.CylinderGeometry(0.845, 0.86, 0.2, 8), trim, [0, 0.25, 0]);
  part(g, new THREE.CylinderGeometry(0.665, 0.68, 0.16, 8), belt, [0, 1.15, 0]);
  part(g, new THREE.TorusGeometry(0.52, 0.1, 4, 8), trim, [0, 1.93, 0], [Math.PI / 2, 0, 0]);
  part(g, ico(0.62, 1), shoulders, [0, 1.8, 0], [0, 0, 0], [1.1, 0.55, 0.9]);
  for (const s of [-1, 1]) part(g, ico(0.2, 1), C.navy, [s * 0.3, 0.1, 0.55], [0, 0, 0], [1, 0.55, 1.4]);
}

export function addArm(g, side, hand, color) {
  limb(g, [side * 0.52, 1.78, 0], hand, 0.17, 0.12, color);
  part(g, ico(0.12, 1), C.skin, hand);
}


// A boy or girl in a hooded top and trousers (the Coder's build): torso, hood ring, legs and shoes.
export function addHoodie(g, { top, trim, pants, pants2 = pants, shoe = C.white, hem = trim, hood = top }) {
  part(g, new THREE.CylinderGeometry(0.5, 0.6, 1.15, 8), top, [0, 1.45, 0]);
  part(g, new THREE.CylinderGeometry(0.605, 0.62, 0.12, 8), hem, [0, 0.93, 0]);
  part(g, new THREE.TorusGeometry(0.5, 0.13, 4, 8), hood, [0, 1.98, 0], [Math.PI / 2, 0, 0]);
  part(g, ico(0.56, 1), top, [0, 1.85, 0], [0, 0, 0], [1.1, 0.55, 0.9]);
  for (const s of [-1, 1]) {
    part(g, new THREE.CylinderGeometry(0.02, 0.02, 0.45, 4), C.cream, [s * 0.12, 1.65, 0.54]);
    part(g, new THREE.CylinderGeometry(0.17, 0.15, 0.85, 7), s < 0 ? pants : pants2, [s * 0.22, 0.52, 0]);
    part(g, ico(0.2, 1), shoe, [s * 0.22, 0.1, 0.1], [0, 0, 0], [1, 0.6, 1.5]);
    part(g, new THREE.BoxGeometry(0.4, 0.05, 0.5), trim, [s * 0.22, 0.03, 0.12]);
  }
}
